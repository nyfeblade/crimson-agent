"""Loopback only. Exercise real JSONL workers and inspect branch isolation."""
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from time import monotonic
import json
import socket
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from crimson_sessions import Client, Refused

EXE = sys.argv[1]
STATIC = '--static-only' in sys.argv
COUNTER = """<button id="step">Add</button><p>0</p><input id="name" />
<script>
let value = 0;
document.querySelector('#step').addEventListener('click', () => {
  document.querySelector('p').textContent = ++value;
});
</script>"""


class Site(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.requests.append(monotonic())
        signed_in = self.headers.get('Cookie') == 'synthetic=one'
        label = 'member' if signed_in else 'guest'
        body = f'<p>{label}</p><a href="./info">More</a><script>fetch("/unexpected")</script>'.encode()
        if self.path == '/cart':
            body = (f'<h1>{label}</h1>' + COUNTER).encode()
        self.send_response(429 if self.path == '/slow' else 200)
        if self.path == '/slow':
            self.send_header('Retry-After','3')
        if self.path == '/session':
            self.send_header('Set-Cookie','synthetic=one; HttpOnly; Path=/')
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class Branches(unittest.TestCase):
    def test_static(self):
        with Client(EXE) as client:
            p = client.document('<p id="private">secret</p>')
            with self.assertRaisesRegex(Refused, 'get_denied'):
                client.fetch('https://example.invalid/')
            pages = [p.fork() for _ in range(50)]
            with ThreadPoolExecutor(6) as pool:
                def run(page):
                    try:
                        return page.call('text', selector='#private')
                    finally:
                        page.close()
                self.assertEqual(list(pool.map(run,pages)), ['secret'] * 50)
            with self.assertRaisesRegex(Refused, 'closed'):
                pages[0].call('text', selector='p')
            with self.assertRaisesRegex(Refused, 'operation_denied'):
                p.call('click', target='p')
            for key in ('html','mode','base','url','revision'):
                with self.assertRaisesRegex(Refused, 'argument_denied'):
                    p.call('text', selector='p', **{key:'ignored'})
            self.assertEqual(p.call('text', selector='#private'), 'secret')
            with self.assertRaisesRegex(Refused, 'no_match'):
                p.call('text', selector='h1')
            log = p.trace()
            self.assertNotIn('secret', json.dumps(log))
            self.assertNotIn('private', json.dumps(log))
            self.assertTrue(log['events'][1]['failed'])
            self.assertEqual(p.replay(), 2)
            self.assertEqual(log, p.trace())
        with self.assertRaisesRegex(Refused, 'closed'):
            p.call('text', selector='p')

    def test_visible_read_requires_projection_acknowledgement(self):
        with Client(EXE) as client:
            page = client.document('<p><i hidden>$98</i>$24</p>')
            self.assertEqual(page.call('text', selector='p'), '$24')
            self.assertEqual(page.call('text', selector='p', visible=False), '$98$24')
            for policy in (None, 'dom'):
                reply = dict(revision=1, result='$98$24')
                if policy:
                    reply['visibility'] = policy
                with patch.object(page._pipe, 'send', return_value=reply):
                    with self.assertRaisesRegex(Refused, 'visibility_unsupported'):
                        page.call('text', selector='p', visible=True)
                    with self.assertRaisesRegex(Refused, 'visibility_unsupported'):
                        page.read_verified('text', selector='p', expected='$98$24', readable=False)
                    self.assertTrue(page.trace()['events'][-1]['failed'])
                    self.assertEqual(page.last_warning, 'visibility_unsupported')
            self.assertEqual(page.call('text', selector='p', visible=True), '$24')
            self.assertIsNone(page.last_warning)

    def test_verification(self):
        with Client(EXE) as client:
            page = client.document('<p>$500<span style="display:none">old</span></p>')
            self.assertEqual(page.read_verified('text',selector='p',expected='$500'),'$500')
            with self.assertRaisesRegex(Refused,'answer_mismatch'):
                page.read_verified('text',selector='p',expected='$600')
            with self.assertRaisesRegex(Refused,'verification_requires_read'):
                page.read_verified('click',target='p',expected=True)
            self.assertEqual(page.replay(),2)
            self.assertNotIn('$500',json.dumps(page.trace()))
            partial = client.document('<link rel="stylesheet" href="/unread.css"><p>$500</p>',base='https://example.invalid/')
            with self.assertRaisesRegex(Refused,'stylesheet_unavailable'):
                partial.read_verified('text',selector='p',expected='$500')

    def test_provisional_answers(self):
        with Client(EXE) as client:
            empty = client.document('<p></p>')
            with self.assertRaisesRegex(Refused, 'empty_result'):
                empty.read_verified('text', selector='p', expected='')
            page = client.document("""<p>Initial</p><script>
                setTimeout(()=>{let el=document.querySelector('p');
                el.textContent='Ready';el.className='ready'},950)
                </script>""", live=True)
            self.assertEqual(page.last_warning, 'pending_work')
            with self.assertRaisesRegex(Refused, 'pending_work'):
                page.read_verified('text', selector='p', expected='Initial')
            self.assertEqual(page.read_verified('text', selector='p', wait='.ready',
                                                expected='Ready'), 'Ready')
            self.assertIsNone(page.last_warning)

    def test_pending_action(self):
        with Client(EXE) as client:
            page = client.document("""<button>Apply</button><p>Initial</p><script>
                document.querySelector('button').addEventListener('click', () => {
                    setTimeout(() => { const p = document.querySelector('p');
                        p.textContent = 'Ready'; p.className = 'ready' }, 450)
                })</script>""", live=True)
            self.assertIsNone(page.last_warning)
            self.assertEqual(page.call('click', target='button', selector='p'), 'Initial')
            self.assertIs(page.last_receipt['settled'], False)
            self.assertEqual(page.last_warning, 'pending_work')
            self.assertEqual(page.call('text', selector='p', wait='.ready'), 'Ready')
            self.assertIsNone(page.last_warning)
            self.assertIsNone(page.last_receipt)

    @unittest.skipIf(STATIC, 'requires native branch support')
    def test_pending_checkpoint(self):
        # Supply the checkpoint document inline. The browser, branch and
        # subsequent reads are real and no HTTP request is sent.
        from crimson_sessions import _Wire
        send = _Wire.send
        origin = 'https://example.invalid'
        url = origin + '/page'
        def inline(wire, request):
            self.assertEqual(json.loads(request), dict(op='open', mode='live', url=url))
            html = """<p>Initial</p><script>setTimeout(()=>{
                document.querySelector('p').className='done'},450)</script>"""
            return send(wire, json.dumps(dict(op='open', mode='live', html=html)).encode())
        with Client(EXE, allow_get=[url], allow_live_fork=True) as client:
            with patch.object(_Wire, 'send', inline):
                seed = client.checkpoint(url, grant_script_origin=origin)
            self.assertEqual(seed.last_warning, 'pending_work')
            child = seed.fork()
            self.assertEqual(child.last_warning, 'pending_work')
            self.assertTrue(child.call('wait', wait='.done'))
            self.assertIsNone(child.last_warning)
            self.assertEqual(seed.last_warning, 'pending_work')

    def test_limit(self):
        with Client(EXE, limit=2) as client:
            p = client.document('<p>demo</p>')
            q = p.fork()
            with self.assertRaisesRegex(Refused, 'session_limit'):
                p.fork()
            q.close()
            self.assertEqual(p.fork().call('text', selector='p'), 'demo')

    def test_capture(self):
        with ThreadingHTTPServer(('127.0.0.1',0), Site) as site:
            site.requests = []
            thread = Thread(target=site.serve_forever, args=(.01,), daemon=True)
            thread.start()
            origin = 'http://127.0.0.1:' + str(site.server_port)
            session, read, slow = [origin+path for path in ('/session','/read','/slow')]
            options = dict(allow_get=(session,read,slow), interval=.08)
            try:
                with Client(EXE, keep_cookies=True, **options) as one, Client(EXE, **options) as other:
                    one.fetch(session).close()
                    other.fetch(session).close()
                    a, b = other.fetch(read), one.fetch(read)
                    self.assertEqual(a.call('text', selector='p'), 'guest')
                    self.assertEqual(b.call('text', selector='p'), 'member')
                    with self.assertRaisesRegex(Refused, 'foreign_page'):
                        other.fork_many(b, 1)
                    copies = one.fork_many(b, 50)
                    child = copies[0]
                    b.close()
                    with ThreadPoolExecutor(6) as pool:
                        def inspect(page):
                            try:
                                return page.call('text', selector='p')
                            finally:
                                if page is not child:
                                    page.close()
                        self.assertEqual(list(pool.map(inspect, copies)), ['member'] * 50)
                    with self.assertRaisesRegex(Refused, 'operation_denied'):
                        child.call('click', target='a')
                    self.assertEqual(child.call('links')[0]['href'], origin+'/info')
                    self.assertNotIn(origin, json.dumps(child.trace()))
                    self.assertEqual(child.replay(), 3)
                    with self.assertRaisesRegex(Refused,'get_denied'):
                        one.fetch(origin + '/purchase')
                    with self.assertRaisesRegex(Refused,'http_429'):
                        one.fetch(slow)
                    with self.assertRaisesRegex(Refused,'retry_after'):
                        other.fetch(read)
                    self.assertEqual(len(site.requests),5)
                    for t,u in zip(site.requests,site.requests[1:]):
                        self.assertGreater(u-t, .045)
            finally:
                site.shutdown()
                thread.join()

    def test_bad_grants(self):
        for urls in [('https://a.example/', 'https://b.example/'),
                     ('http://outside.example/',), ('https://user:pass@example.org/',),
                     ('https://example.org/#fragment',), ('http://127.0.0.1:80/',)]:
            with self.assertRaises(ValueError):
                Client(EXE,allow_get=urls)
        with Client(EXE) as client:
            with self.assertRaisesRegex(Refused,'live_fork_denied'):
                client.document(COUNTER,live=True).fork()

    @unittest.skipIf(STATIC,'requires native branch support')
    def test_authenticated_checkpoint(self):
        with ThreadingHTTPServer(('127.0.0.1',0), Site) as site:
            site.requests = []
            Thread(target=site.serve_forever, args=(.02,), daemon=True).start()
            origin = 'http://127.0.0.1:' + str(site.server_port)
            auth, cart = origin+'/session', origin+'/cart'
            try:
                with Client(EXE, allow_live_fork=True, keep_cookies=True,
                            allow_get=[auth,cart], interval=.06) as client:
                    with self.assertRaisesRegex(Refused,'live_fork_denied'):
                        client.checkpoint(cart,grant_script_origin='https://other.invalid')
                    seed = client.checkpoint(cart,session_url=auth,grant_script_origin=origin)
                    with self.assertRaisesRegex(Refused,'checkpoint_sealed'):
                        seed.call('click',target='#step')
                    start = monotonic()
                    pages = client.fork_many(seed,50)
                    elapsed = 1000*(monotonic()-start)
                    def check(pair):
                        index,page = pair
                        self.assertEqual(page.call('text',selector='h1'),'member')
                        for _ in range(index%3 + 1):
                            page.call('click',target='#step',observe='p')
                        self.assertEqual(page.last_receipt['after']['text'],str(index%3+1))
                        self.assertTrue(page.last_receipt['changed'])
                        self.assertNotIn('member',json.dumps(page.trace()))
                    with ThreadPoolExecutor(8) as pool:
                        list(pool.map(check,enumerate(pages)))
                    self.assertEqual(pages[2].replay(),4)
                    self.assertEqual(len(site.requests),2)
                    print(f'50 authenticated live branches {elapsed:.2f} ms. 2 GETs, independent edits and offline replay.')
            finally:
                site.shutdown()

    @unittest.skipIf(STATIC,'requires native branch support')
    def test_branch_handoff(self):
        with Client(EXE, allow_live_fork=True) as client:
            parent = client.document(COUNTER, live=True)
            request = dict(op='branch', revision=parent._revision)
            stream = parent._pipe.sock
            stream.sendall(json.dumps(dict(request, mode='ack')).encode() + b'\n')
            marker, fds, _, _ = socket.recv_fds(stream, 1, 1)
            self.assertEqual(len(fds), 1)
            with socket.socket(fileno=fds[0]) as branch:
                self.assertEqual(marker, b'A')
                branch.sendall(b'!')  # Never return a usable branch on a bad handshake.
                with stream.makefile('rb') as reader:
                    self.assertEqual(json.loads(reader.readline()), {'error':'branch_unavailable'})
            self.assertEqual(parent.fork().call('text', selector='p'), '0')

            # An older client requests a branch without mode and expects no ack.
            legacy = parent._pipe.send(json.dumps(request).encode(), branch=True)
            try:
                self.assertEqual(legacy.send(b'{"op":"text","selector":"p"}')['result'], '0')
            finally:
                legacy.close()

    @unittest.skipIf(STATIC,'requires native branch support')
    def test_native(self):
        with Client(EXE,allow_live_fork=True) as client:
            parent = client.document(COUNTER,live=True)
            parent.call('click', target='#step')
            self.assertEqual(parent.call('text', selector='p'),'1')
            stamp = monotonic()
            copies = client.fork_many(parent, 50)
            fork_ms = 1000*(monotonic()-stamp)
            with self.assertRaisesRegex(Refused,'branch_unavailable'):
                copies[0].fork()
            def explore(pair):
                index, page = pair
                self.assertEqual(page.call('text', selector='p'),'1')
                for _ in range(index % 3 + 1):
                    page.call('click', target='#step')
                self.assertEqual(page.call('text', selector='p'),str(index%3 + 2))
            with ThreadPoolExecutor(8) as pool:
                list(pool.map(explore, enumerate(copies)))
            self.assertEqual(parent.call('text', selector='p'),'1')
            self.assertEqual(copies[2].replay(),7)
            parent.call('click', target='#step')
            self.assertEqual(parent.call('text', selector='p'),'2')
            self.assertEqual(copies[2].call('text', selector='p'),'4')
            print(f'50 live branch handshakes {fork_ms:.2f} ms. Local JS state independently verified.')


if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0]])
