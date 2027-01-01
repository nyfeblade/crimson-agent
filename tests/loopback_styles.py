"""Exercise local CSS grants and refusals with two disposable loopback origins."""
import json
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def link(path):
    return f'<link rel="stylesheet" href="{path}">'


class App(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.log.append((self.path, self.headers.get('Cookie')))
        self.send_response(302 if self.path == '/moved.css' else 200)
        mime = 'text/html'
        if self.path.endswith('.css'):
            if self.path != '/html.css':
                mime = 'text/css; charset=utf-8'
            if self.path == '/moved.css':
                self.send_header('Location', other_url + '/never.css')
            self.send_header('Set-Cookie', 'app=wrong; Path=/')
            data = '.old{display:none}'
            if self.path == '/import.css':
                data = '@import url(/never.css);' + data
            if self.path == '/large.css':
                data = ' ' * (2097152 + 1)
        elif self.path == '/session':
            data = '<main>session</main>'
        else:
            self.send_header('Set-Cookie', 'app=demo; Path=/; HttpOnly')
            policy = policies.get(self.path, "style-src 'self'")
            self.send_header('Content-Security-Policy', policy)
            data = pages.get(self.path, link('/app.css')) + '<main><s class="old">$90</s>$24</main>'
        body = data.encode()
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def ask(*records, args=()):
    app.log.clear()
    payload = ''.join(json.dumps(r) + '\n' for r in records)
    result = subprocess.run([sys.argv[1], '--origin', origin, *args], input=payload,
                            text=True, capture_output=True, check=True, timeout=10)
    rows = [json.loads(line) for line in result.stdout.splitlines()]
    assert len(rows) == len(records), rows
    return rows


def read(path, **options):
    return dict(query, url=origin + path, **options)


def refused(row):
    assert row.get('error') == 'stylesheet_unavailable' and 'result' not in row, row


with ThreadingHTTPServer(('127.0.0.1', 0), App) as app, ThreadingHTTPServer(('127.0.0.1', 0), App) as other:
    origin = f'http://127.0.0.1:{app.server_port}'
    other_url = f'http://127.0.0.1:{other.server_port}'
    query = dict(op='text', mode='live', visible=True, requireSettled=True, selector='main')
    policies = {'/csp': "style-src 'none'", '/default': "default-src 'none'",
                '/upgrade': "upgrade-insecure-requests", '/other': 'style-src *',
                '/base': 'style-src *'}
    pages = {'/other': link(other_url + '/never.css'),
             '/base': f'<base href="{other_url}/">' + link('never.css'),
             '/order': link('/app.css') + '<style>.old{display:inline}</style>' + link('/app.css'),
             '/two': link('/app.css') + link('/extra.css'),
             '/limit': ''.join(link(f'/{i}.css') for i in range(9))}
    for case in ('html', 'moved', 'import', 'large'):
        pages['/' + case] = link('/' + case + '.css')
    for server in (app, other):
        server.log = []
        threading.Thread(target=server.serve_forever, args=(.01,), daemon=True).start()
    try:
        first, again, _ = ask(read('/two'), query, read('/session'))
        assert first.get('result') == again.get('result') == '$24', (first, again)
        assert app.log == [('/two', None), ('/app.css', None), ('/extra.css', None),
                           ('/session', 'app=demo')], app.log
        ordered, = ask(read('/order'))
        assert ordered.get('result') == '$24' and len(app.log) == 2, (ordered, app.log)

        for path in ('/csp', '/default', '/upgrade', '/base', '/other'):
            denied, = ask(read(path))
            refused(denied)
            assert app.log == [(path, None)], app.log
        for path in ('/html', '/moved', '/import', '/large'):
            denied, = ask(read(path))
            refused(denied)
            assert app.log == [(path, None), (path + '.css', None)], app.log
        denied, = ask(read('/limit'))
        refused(denied)
        assert len(app.log) == 9 and all(path != '/8.css' for path, _ in app.log), app.log

        # Only a network-backed live tab carries the local app's style grant.
        inline, = ask(dict(query, base=origin + '/', html=link('/app.css') + '<main>inline</main>'))
        refused(inline)
        assert not app.log, app.log
        for mode in ('static', 'document'):
            denied, = ask(read('/', mode=mode))
            refused(denied)
            assert app.log == [('/', None)], app.log
        explicit, = ask(read('/'), args=('--style-origin', 'https://cdn.example.org'))
        refused(explicit)
        assert app.log == [('/', None)] and not other.log, (app.log, other.log)
    finally:
        app.shutdown()
        other.shutdown()

print('PASS anonymous same-origin app CSS, cascade, CSP, resource limits and isolation')
