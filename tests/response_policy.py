"""Offline checks for the single-origin agent. Every request goes to the disposable server."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from session_checks import session
import driver
import json
import sys
import time

PAGE = b"""<p>uninitialized</p><script>
document.querySelector("p").textContent = [
  navigator.userAgent, navigator.webdriver, document.visibilityState, document.hidden,
  innerWidth, innerHeight, visualViewport.width, visualViewport.height,
  document.documentElement.clientWidth
].join("|");
</script>"""


class Site(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.visits.append((self.path, self.headers.get_all('User-Agent')))
        if self.path == '/moved':
            self.send_response(301)
            self.send_header('Location', '/unexpected')
            self.end_headers()
            return
        self.send_response({'/deny': 403, '/busy': 503, '/slow': 429}.get(self.path, 200))
        if self.path != '/ok':
            self.send_header('Retry-After', '1' if self.path == '/slow' else '120')
        self.send_header('Content-Type', 'text/html')
        self.send_header('Content-Length', str(len(PAGE)))
        self.end_headers()
        self.wfile.write(PAGE)

    def log_message(self, *_):
        pass


def check(binary):
    with ThreadingHTTPServer(('127.0.0.1', 0), Site) as site:
        site.visits = []
        origin = f'http://127.0.0.1:{site.server_port}'
        thread = Thread(target=site.serve_forever, args=(0.01,), daemon=True)
        thread.start()
        try:
            with session(binary, origin) as send:
                assert send('/moved')['error'] == 'redirect_blocked'
                denial = send('/deny')
                assert denial['error'] == 'http_403' and 'retryAfterSeconds' not in denial
                default = send('/ok')['result']
                agent = site.visits[-1][1]
                assert agent == ['Crimson-Agent/0.4.6-dev']
                assert default == agent[0] + '|true|visible|false|1280|720|1280|720|1280', default
                resized = send('/ok', width=731, height=419)['result']
                assert resized.endswith('|731|419|731|419|731'), resized
                busy = send('/busy')
                assert busy['error'] == 'http_503' and busy['retryAfterSeconds'] == 120
                assert 'retryAfterSeconds' not in send(op='reset')
                blocked = send('/ok')
                assert blocked['error'] == 'http_503' and 0 < blocked['retryAfterSeconds'] <= 120
                other = send(op='open', url='https://example.invalid/')
                assert other['error'] == 'origin_denied' and 'retryAfterSeconds' not in other
            with session(binary, origin) as send:
                limited = send('/slow')
                assert limited['error'] == 'http_429' and limited['retryAfterSeconds'] == 1
                assert send('/ok')['error'] == 'http_429'
                time.sleep(1.1)
                assert send('/ok')['result'] == default
            driver.CB = binary
            with driver.Client('crimson', origin) as client:
                for path in ('/busy', '/ok'):
                    result = client.send('tools/call', dict(name='browse', arguments=dict(op='open', url=origin+path)))
                    assert result['isError']
                    reply = json.loads(result['content'][0]['text'])
                    assert reply['error'] == 'http_503' and 0 < reply['retryAfterSeconds'] <= 120
            paths = [path for path, headers in site.visits]
            assert paths == ['/moved', '/deny', '/ok', '/ok', '/busy', '/slow', '/ok', '/busy'], paths
            assert all(headers == agent for path, headers in site.visits)
        finally:
            site.shutdown()
            thread.join()
    print('PASS HTTP and DOM identity, viewport, denial, scoped backoff and expiry')


if __name__ == '__main__':
    check(sys.argv[1])
