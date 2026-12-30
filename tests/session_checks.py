"""Exercise the agent cookie lifecycle against disposable loopback servers."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import subprocess
import sys
import threading
import time


class Server(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.seen.append((self.path, self.headers.get('Cookie'), self.headers.get('HX-Request')))
        if self.path.startswith('/wire/'):
            types = {
                '/wire/value': ['application/json; charset=utf-8'],
                '/wire/error': ['application/json'],
                '/wire/absent': [],
                '/wire/duplicate': ['', 'text/html'],
                '/wire/combined': ['text/plain, application/json'],
            }[self.path]
            data = b'{"count":7}'
            self.send_response(404 if self.path == '/wire/error' else 200)
            for value in types:
                self.send_header('cOnTeNt-TyPe', value)
            self.send_header('Set-Cookie', 'wire=private; Path=/; HttpOnly')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        script = {
            '/interrupt-batch': """
                fetch('/first').then(() => { while (true) {} });
                fetch('/second');
            """,
            '/typed': """
                fetch('/wire/value').then(function(r) {
                    if (r.headers.get('CONTENT-TYPE') === 'application/json; charset=utf-8'
                            && r.headers.get('Set-Cookie') === null) return r.json();
                }).then(function(d) { document.querySelector('p').textContent = 'count=' + d.count });
            """,
            '/http-error': """
                fetch('/wire/error').then(function(r) {
                    if (r.status === 404 && !r.ok && r.headers.has('content-type')) return r.json();
                }).then(function(d) { document.querySelector('p').textContent = 'missing=' + d.count });
            """,
            '/xhr': """
                var x = new XMLHttpRequest(); x.open('GET','/wire/value');
                x.onload = function() {
                    if (x.getResponseHeader('Set-Cookie') === null)
                        document.querySelector('p').textContent = x.getResponseHeader('Content-Type');
                }; x.send();
            """,
            '/absent': "fetch('/wire/absent').then(r=>{document.querySelector('p').textContent=String(r.headers.has('content-type'))})",
            '/duplicate': "fetch('/wire/duplicate')",
            '/combined': "fetch('/wire/combined')",
            '/omit': "fetch('/ignored',{credentials:'omit'})",
            '/request': "fetch(new Request('/ignored',{credentials:'omit'}))",
            '/fetch': "fetch('/default')",
            '/headers': "var x=new XMLHttpRequest();x.open('GET','/view');x.setRequestHeader('HX-Request','true');x.send();",
            '/forbidden': "var x=new XMLHttpRequest();x.open('GET','/bad');x.setRequestHeader('Cookie','token=fake');x.send();",
            '/reflect': "document.querySelector('p').textContent=String(document.cookie)",
        }.get(self.path, '')
        body = ('<p>ok</p><script>' + script + '</script>').encode()
        self.send_response(200)
        self.send_header('Content-Type','text/html')
        self.send_header('Content-Length', str(len(body)))
        cookie = {
            '/start': 'token=alpha; Path=/; SameSite=Strict; HttpOnly',
            '/ignored': 'token=overwritten; Path=/',
            '/short': 'token=short; Path=/; Max-Age=1; HttpOnly',
            '/expire': 'token=; Path=/; Expires=Tue, 01 Jan 2019 00:00:00 GMT',
            '/rotate': 'token=beta; Path=/; HttpOnly',
        }.get(self.path)
        if cookie:
            self.send_header('Set-Cookie', cookie)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args): pass


@contextmanager
def session(exe, origin, *args):
    with subprocess.Popen([exe, *args, '--origin',origin], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as p:
        def request(path=None, **options):
            if path:
                options.update(op='text', url=origin + path, selector='p', mode='live')
            p.stdin.write(json.dumps(options)+'\n')
            p.stdin.flush()
            return json.loads(p.stdout.readline())
        try:
            yield request
        finally:
            p.stdin.close()
            assert p.wait(timeout=5) == 0


def test(exe):
    with ThreadingHTTPServer(('127.0.0.1', 0), Server) as server:
        server.seen = []
        origin = 'http://127.0.0.1:' + str(server.server_port)
        thread = threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True)
        thread.start()
        try:
            with session(exe, origin) as req:
                start = len(server.seen)
                assert req('/interrupt-batch').get('error') == 'script_limit'
                assert req(op='text', selector='p').get('error') == 'no_document'
                paths = [row[0] for row in server.seen[start:]]
                assert paths == ['/interrupt-batch', '/first'], paths
                for route in ('/duplicate', '/combined'):
                    assert req(route).get('error') == 'fetch_unavailable'
                    req('/read')
                    assert server.seen[-1][1] is None
                assert req('/typed')['result'] == 'count=7'
                assert req('/http-error')['result'] == 'missing=7'
                assert server.seen[-1][1] == 'wire=private'
                assert req('/xhr')['result'] == 'application/json; charset=utf-8'
                assert req('/absent')['result'] == 'false'
            with session(exe, origin) as req, session(exe, origin) as other:
                assert req('/start')['result'] == 'ok'
                assert 'alpha' not in req('/reflect')['result']
                other('/other')
                assert server.seen[-1][1] is None
                for name in ('/omit','/request'):
                    assert req(name)['result'] == 'ok'
                    assert server.seen[-1] == ('/ignored', None, None)
                assert req('/fetch')['result'] == 'ok'
                assert server.seen[-1] == ('/default', 'token=alpha', None)
                assert req('/headers')['result'] == 'ok'
                assert server.seen[-1] == ('/view', 'token=alpha', 'true')
                assert 'error' in req('/forbidden') and server.seen[-1][0] == '/forbidden'
                assert 'error' in req(op='open',url='http://127.0.0.1:3127/')
                count=len(server.seen)
                assert 'error' in req(op='open',mode='live',base=origin+'/',html="<script>fetch('/bad')</script>")
                assert len(server.seen)==count
                req('/rotate')
                req('/read')
                assert server.seen[-1][1] == 'token=beta'
                req(op='reset')
                req('/read')
                assert server.seen[-1][1] is None
                req('/start')
                req('/expire')
                req('/read')
                assert server.seen[-1][1] is None
                req('/short')
                req('/read')
                assert server.seen[-1][1]=='token=short'
                time.sleep(1.02)
                req('/read')
                assert server.seen[-1][1] is None
            with session(exe, origin, '--worker') as worker:
                worker('/start')
                worker('/read')
                assert server.seen[-1][1] is None
            print('PASS per-process and per-job isolation, HttpOnly, omitted credentials, GET metadata, forbidden headers, origin grant, inert base, rotation, reset and expiry')
        finally:
            server.shutdown()
            thread.join()


if __name__=='__main__':
    test(sys.argv[1])
