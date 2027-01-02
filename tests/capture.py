"""Verify raster results against equivalent documents and check HTTP grants."""
import base64
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def capture(doc, *flags, error='', warning='', pdf=False):
    with tempfile.TemporaryDirectory() as folder:
        dest = Path(folder) / 'frame'
        url = doc.startswith('http://')
        args = [sys.argv[1], 'pdf' if pdf else 'screenshot', doc if url else '-',
                '--width', '100', '--height', '80', '-o', str(dest), *flags]
        run = subprocess.run(args, input='' if url else doc, text=True, capture_output=True, timeout=10)
        if error:
            assert run.returncode and error in run.stderr and not dest.exists(), run
            return
        assert not run.returncode and not run.stdout, run
        if warning:
            assert 'partial frame' in run.stderr and warning in run.stderr, run
        else:
            assert not run.stderr, run.stderr
        data = dest.read_bytes()
        assert data.startswith(b'%PDF-' if pdf else b'\x89PNG'), data[:12]
        return data


red = '<style>body{background:red}</style>'
blue = '<style>body{background:blue}</style>'
reference = capture(red)
assert reference != capture(blue)
broken = red + '<script>throw new Error("test")</script>'
assert capture(broken, warning='script_error') == reference
capture(broken, '--strict', error='script_error')
assert capture(broken, warning='script_error', pdf=True) == capture(red, pdf=True)
# A failed dependency graph must not execute even the valid prefix.
blocked = red + """<script>document.body.style.background='blue'</script>
    <script src="https://unapproved.invalid/missing.js"></script>"""
assert capture(blocked, warning='script_unavailable') == reference
capture(blocked, '--strict', error='script_unavailable')
capture(red, '--style-origin', 'http://127.0.0.1:4567', error='expected a public HTTPS')
font_grant = ('--font-origin', 'https://fonts.example.org')
capture(red, *font_grant, error='--font-origin requires a URL')
for invalid in ('http://127.0.0.1:4567', 'https://127.0.0.1', 'https://fonts.example.org/path'):
    capture(red, '--font-origin', invalid, error='expected a public HTTPS font origin')
capture(red, *font_grant, *font_grant, error='invalid option --font-origin')
animated = '''<style>body{margin:0}div{width:100px;height:80px;background:red;
    opacity:0;animation:1s 1s forwards arrive}@keyframes arrive{from{opacity:0}to{opacity:1}}</style><div></div>'''
assert capture(animated) == reference
assert capture(animated, '--animations', 'start') != reference
# Synthetic 8x8 red AVIF. A hidden image can enter the first frame at the
# end of its animation. Compare deferred decoding with strict eager decoding.
avif = ('data:image/avif;base64,'
        'AAAAIGZ0eXBhdmlmAAAAAGF2aWZtaWYxbWlhZk1BMUIAAADrbWV0YQAAAAAAAAAhaGRscgAAAAAAAAAAcGlj'
        'dAAAAAAAAAAAAAAAAAAAAAAOcGl0bQAAAAAAAQAAAB5pbG9jAAAAAEQAAAEAAQAAAAEAAAETAAAAKAAAAChp'
        'aW5mAAAAAAABAAAAGmluZmUCAAAAAAEAAGF2MDFDb2xvcgAAAABqaXBycAAAAEtpcGNvAAAAFGlzcGUAAAAA'
        'AAAACAAAAAgAAAAQcGl4aQAAAAADCAgIAAAADGF2MUOBAAwAAAAAE2NvbHJuY2x4AAEADQAGAAAAABdpcG1h'
        'AAAAAAAAAAEAAQQBAoMEAAAAMG1kYXQSAAoIGAi/aICGgwIyGheHh4YhhJJJJkEAAJA+tbGCzoDZD9IT23QY')
photo = '<img style="display:block;width:100px;height:80px" src="' + avif + '">'
fade = animated.replace('<div></div>', '<div>' + photo + '</div>')
assert capture(fade) == capture(fade, '--strict')
assert capture(fade) != capture(fade, '--animations', 'start')
assert capture(fade, pdf=True) == capture(fade, '--strict', pdf=True)
svg = '<img width="40" height="40" src="data:image/svg+xml,%3Csvg%20xmlns=%27http://www.w3.org/2000/svg%27%20viewBox=%270%200%2040%2040%27%3E%3Crect%20width=%2740%27%20height=%2740%27%20fill=%27red%27/%3E%3C/svg%3E">'
assert capture(svg, '--strict') != capture('<img width="40" height="40">')

# A one-shot capture should spend its bounded batch on the visible slide
# first. Missing offscreen images still produce a warning and fail strict mode.
png = 'data:image/png;base64,' + base64.b64encode(reference).decode()
hero = '<img style="display:block" src="' + png + '">'
offscreen = ''.join(f'<img style="position:absolute;top:500px" src="https://unapproved.invalid/{i}">' for i in range(16))
carousel = '<body style="margin:0">' + offscreen + hero
assert capture(carousel, warning='image_unavailable') == reference
capture(carousel, '--strict', error='image_unavailable')



class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        requests.append((self.path, self.headers.get('Cookie')))
        if self.path == '/redirect.ttf':
            self.send_response(302)
            self.send_header('Location', '/secret.ttf')
            self.end_headers()
            return
        self.send_response(200)
        self.send_header('Content-Type', 'text/css' if self.path.endswith('.css') else
                         'image/png' if self.path.endswith('.png') else
                         'font/ttf' if self.path.endswith('.ttf') else 'text/html')
        if self.path == '/deny-art':
            self.send_header('Content-Security-Policy', "img-src 'none'")
        if self.path == '/no-font':
            self.send_header('Content-Security-Policy', "font-src 'none'")
        self.send_header('Set-Cookie', 'hidden=secret; Path=/')
        if self.path == '/blocked':
            self.send_header('Content-Security-Policy', "img-src 'none'; style-src 'none'")
        self.end_headers()
        data = pages.get(self.path, '')
        self.wfile.write(data if isinstance(data, bytes) else data.encode())

    def log_message(self, *args):
        pass


with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as app, ThreadingHTTPServer(('127.0.0.1', 0), Handler) as other:
    origin = f'http://127.0.0.1:{app.server_port}'
    foreign = f'http://127.0.0.1:{other.server_port}'
    link = '<link rel="stylesheet" href="/a.css">'
    requests = []
    pages = {'/first': link + red, '/last': link + red + link, '/a.css': 'body{background:blue}',
             '/blocked': link + svg, '/denied': f'<img src="{foreign}/secret">',
             '/wrong': f'<link rel="stylesheet" href="{foreign}/a.css">'}
    for server in (app, other):
        threading.Thread(target=server.serve_forever, args=(.01,), daemon=True).start()
    try:
        assert capture(origin + '/first', '--strict') == reference
        assert capture(origin + '/last', '--strict') == capture(blue)
        assert requests == [('/first', None), ('/a.css', None), ('/last', None), ('/a.css', None)], requests
        requests.clear()
        capture(origin + '/blocked', warning='image_unavailable')
        capture(origin + '/blocked', '--strict', error='stylesheet_unavailable')
        capture(origin + '/denied', '--strict', error='image_unavailable')
        capture(origin + '/wrong', '--strict', error='stylesheet_unavailable')
        assert requests == [('/blocked', None), ('/blocked', None), ('/denied', None), ('/wrong', None)], requests
        requests.clear()
        # Nested CSS can name its own images, but it cannot authorize any
        # additional origin, bypass img-src, or start a recursive CSS fetch.
        theme = '<link rel="stylesheet" href="/assets/css/theme.css">'
        pages.update({
            '/shop/page': theme, '/deny-art': theme,
            '/assets/css/theme.css': 'body{background-image:url(../art.png)}',
            '/assets/art.png': reference,
        })
        assert capture(origin + '/shop/page', '--strict') == reference
        assert requests == [('/shop/page', None), ('/assets/css/theme.css', None), ('/assets/art.png', None)], requests
        requests.clear()
        capture(origin + '/deny-art', '--strict', error='image_unavailable')
        pages['/assets/css/theme.css'] = f'body{{background:url({foreign}/secret)}}'
        capture(origin + '/shop/page', '--strict', error='image_unavailable')
        pages['/assets/css/theme.css'] = '@import "secret.css";'
        capture(origin + '/shop/page', '--strict', error='stylesheet_unavailable')
        assert requests == [('/deny-art', None), ('/assets/css/theme.css', None),
                            ('/shop/page', None), ('/assets/css/theme.css', None),
                            ('/shop/page', None), ('/assets/css/theme.css', None)], requests
        requests.clear()
        face = '@font-face{font-family:Test;src:url(type.ttf)}'
        label = '<style>body{font-family:Test}</style><b>iiiii</b>'
        pages.update({
            '/font': '<link rel="stylesheet" href="/assets/file.css">' + label,
            '/assets/file.css': face,
            '/no-font': '<style>' + face + '</style>' + label,
            '/offsite': '<style>' + face.replace('type.ttf', foreign + '/secret.ttf') + '</style>' + label,
            '/hidden': '<style>' + face + '</style><div style="display:none;font-family:Test">X</div>',
            '/corrupt': '<style>' + face + '</style>' + label,
            '/redirect': '<style>' + face.replace('type.ttf', 'redirect.ttf') + '</style>' + label,
            '/type.ttf': b'bad font',
        })
        capture(origin + '/no-font', '--strict', error='font_unavailable')
        capture(origin + '/offsite', '--strict', error='font_unavailable')
        capture(origin + '/hidden', '--strict')
        assert requests == [('/no-font', None), ('/offsite', None), ('/hidden', None)], requests
        requests.clear()
        # The separate grant neither replaces same-origin access nor follows redirects.
        capture(origin + '/redirect', *font_grant, '--strict', error='font_unavailable')
        capture(origin + '/offsite', *font_grant, '--strict', error='font_unavailable', pdf=True)
        assert requests == [('/redirect', None), ('/redirect.ttf', None), ('/offsite', None)], requests
        fallback = capture(label)
        assert capture(origin + '/corrupt', warning='font_unavailable') == fallback
        assert requests[-1] == ('/type.ttf', None)
        # Serve a local test font over loopback without checking in font bytes.
        for path in ('/System/Library/Fonts/Supplemental/Courier New.ttf',
                     '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'):
            if Path(path).is_file():
                requests.clear()
                pages['/assets/type.ttf'] = Path(path).read_bytes()
                own = capture(origin + '/font', '--strict')
                assert own != fallback
                assert capture(origin + '/font', '--strict', *font_grant) == own
                assert requests == [('/font', None), ('/assets/file.css', None), ('/assets/type.ttf', None)] * 2, requests
                break
    finally:
        app.shutdown()
        other.shutdown()

print('PASS capture pixels, CSS ordering, animation, partial frames, strict errors and origin isolation')
