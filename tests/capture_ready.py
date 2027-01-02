"""Exercise one-shot render checkpoints without an external site or a wall clock wait."""
import base64
import json
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def render(html, *flags, pdf=False, warning=None, error=None):
    with tempfile.TemporaryDirectory() as d:
        dest = Path(d) / 'frame'
        url = html.startswith('http://')
        run = subprocess.run([sys.argv[1], 'pdf' if pdf else 'screenshot', html if url else '-',
                              '--width', '100', '--height', '80', '-o', str(dest), *flags],
                             input='' if url else html, text=True, capture_output=True, timeout=5)
        if error:
            assert run.returncode and error in run.stderr and not dest.exists(), run
            return
        assert not run.returncode and not run.stdout, run
        if warning:
            for message in warning.split(','):
                assert message in run.stderr, run
        else:
            assert not run.stderr, run.stderr
        return dest.read_bytes()


def page(script):
    return '<body style="background:red"><script>' + script + '</script>'


blue = "document.body.style.background='blue'"
before = render(page(''))
after = render(page(blue))
assert before != after
# A frame nested inside another frame must see a different virtual timestamp.
ordered = page("""
let trace = '';
const skip = requestAnimationFrame(() => trace += 'cancelled');
setTimeout(() => {cancelAnimationFrame(skip); trace += 't'}, 8);
requestAnimationFrame(t => {
    trace += t;
    Promise.resolve().then(() => requestAnimationFrame(u => {
        if (trace === 't16' && u === 32) document.body.style.background='blue';
    }));
});
""")
assert render(ordered) == after
assert render(ordered, '--strict', pdf=True) == render(page(blue), pdf=True)
assert render(page(f"setTimeout(() => {blue}, 500)"), '--strict') == after

# An unrelated throw cannot erase a sibling's work, even at the same deadline.
for broken in [
    f"setTimeout(() => {blue}, 5); throw new Error('unrelated')",
    f"setTimeout(() => {{throw new Error('unrelated')}}, 5); setTimeout(() => {blue}, 5)",
    f"requestAnimationFrame(() => {{throw new Error('unrelated')}}); requestAnimationFrame(() => {blue})",
    f"Promise.resolve().then(() => {blue}); throw new Error('unrelated')",
    "let done=false; setTimeout(() => {queueMicrotask(() => {throw new Error('unrelated')});"
    "queueMicrotask(() => {done=true})}, 5);"
    f"setTimeout(() => {{if(done) {blue}}}, 5)",
]:
    assert render(page(broken), warning='script_error') == after
    render(page(broken), '--strict', error='script_error')

# A callback with a distant deadline, a repeating timer or an infinite frame
# sequence must leave a visible warning, and strict mode must withhold output.
for pending in [f"setTimeout(() => {blue}, 60000)", "setInterval(() => {}, 1)",
                "function again(){requestAnimationFrame(again)} again()"]:
    assert render(page(pending), warning='pending timers') == before
    render(page(pending), '--strict', error='not_ready')
render(page("setTimeout(() => {while(true){}}, 16)"), error='script_limit')

# Intrinsic sizing after image decode can produce a new observer notification.
# An observer-created frame should settle before the display list is reused.
resize = f"""<body style="margin:0;background:red">
<img id="p" style="display:block;opacity:0" src="/old.png">
<script>
const observer = new ResizeObserver(entries => {{
    if (entries[0].contentRect.height === 80) requestAnimationFrame(() => {{{blue}}});
}});
observer.observe(document.getElementById('p'));
</script>"""


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        writes.append(self.path)
        self.send_error(405)

    def do_GET(self):
        if self.path == '/favicon.ico':
            self.send_response(204)
            self.end_headers()
            return
        seen.append(self.path)
        body = '' if self.path.startswith('/trace/') else pages[self.path]
        if isinstance(body, str):
            body = body.encode()
        self.send_response(200)
        self.send_header('Content-Type', 'text/css' if self.path.endswith('.css') else
                         'image/png' if self.path.endswith('.png') else 'text/html')
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


# A fetch continuation creates a frame and inserts a new stylesheet link.
seen = []
writes = []
post = "fetch('/never', {method:'POST', body:'x'}).catch(() => {" + blue + "})"
pages = {
    '/': """<body><script>
        setTimeout(() => fetch('/load').then(r => r.text()).then(t =>
            requestAnimationFrame(() => {document.head.innerHTML = t})), 15);
        </script>""",
    '/exact': page("fetch('/load');" * 16 + blue),
    '/over': page("fetch('/load');" * 16 + "fetch('/skipped').then(() => {" + blue + "});"
                  "window.addEventListener('load', () => fetch('/later'));"),
    '/over-late': page("fetch('/load');" * 16 + "window.addEventListener('load', () => {"
                       + blue + ";fetch('/later');});"),
    '/skipped': 'never requested',
    '/later': 'never requested',
    '/load': '<link rel="stylesheet" href="/blue.css">',
    '/blue.css': 'body {background:blue}',
    '/old.png': after,
    '/resize': resize,
    '/late': resize.replace(blue, "document.body.innerHTML = '<img src=/new.png>'"),
    '/new.png': after,
    '/denied': page(f"fetch('https://unapproved.invalid/').catch(() => requestAnimationFrame(() => {{{blue}}}))"),
    '/write': page(post),
    '/mixed': page("setTimeout(() => {" + post + "}, 4); throw new Error('prior')"),
}

# Report only fixture state to our loopback server. A blue screenshot by
# itself cannot prove which callbacks ran or what geometry they observed.
def lifecycle(body, rule='', path='/old.png'):
    return ('<!doctype html><body style="margin:0;background:red">'
            '<img id="p" style="display:block;opacity:0;' + rule + '" src="' + path + '">'
            '<script>const p=document.getElementById("p");let trace="";'
            'document.addEventListener("DOMContentLoaded",()=>{trace+="D"});'
            + body +
            'window.addEventListener("load",()=>{trace+="W";'
            'fetch("/trace/"+trace+"/"+document.readyState+"/"+p.complete+"/"+p.naturalWidth+'
            '"/"+p.naturalHeight+"/"+p.getBoundingClientRect().height+"/"+getComputedStyle(p).display);'
            'document.body.style.background="blue"});</script>')


# A small initial JS registry must not hide elements later in the page.
# No IDs on the container or its image. The listener reaches it by scope.
late = lifecycle('p.onload=()=>{trace+="L"};')
late = late.replace('<img id="p"', '<i></i>' * 2000 + '<article data-card><img class="art"')
late = late.replace('<script>const p=document.getElementById("p");',
                    '</article><script>const card=document.querySelector("[data-card]");'
                    'const p=card.querySelector("img.art");')

fixtures = {
    '/deep': (late, 'DLW/complete/true/100/80/80/block', ['/old.png']),
    '/image-load': (lifecycle('p.onload=()=>{trace+="L"};'), 'DLW/complete/true/100/80/80/block', ['/old.png']),
    '/load-geometry': (lifecycle(''), 'DW/complete/true/100/80/80/block', ['/old.png']),
    '/change-source': (lifecycle('let n=1;p.onload=()=>{trace+="L";if(n<4){n++;p.src="/pic"+n+".png"}};'),
                       'DLLLLW/complete/true/100/80/80/block', ['/old.png', '/pic2.png', '/pic3.png', '/pic4.png']),
    '/fixed': (lifecycle('p.addEventListener("load",()=>{trace+="L"});',
                         'width:40px;height:32px;position:absolute;top:280px'),
               'DLW/complete/true/100/80/32/block', ['/old.png']),
    '/error': (lifecycle('p.onerror=()=>{trace+="E"};', 'width:20px;height:12px', '/bad.png'),
               'DEW/complete/true/0/0/12/block', ['/bad.png']),
}
pages.update({key: value[0] for key, value in fixtures.items()})
pages.update({'/pic2.png': after, '/pic3.png': after, '/pic4.png': after, '/bad.png': b'broken'})

with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
    origin = f'http://127.0.0.1:{server.server_port}'
    threading.Thread(target=server.serve_forever, args=(.01,), daemon=True).start()
    try:
        assert render(origin + '/', '--strict') == after
        assert seen == ['/', '/load', '/blue.css'], seen
        for flags in [(), ('--strict',)]:
            seen.clear()
            assert render(origin + '/resize', *flags) == after
            assert seen == ['/resize', '/old.png'], seen
            seen.clear()
            assert render(origin + '/late', *flags) == after
            assert seen == ['/late', '/old.png', '/new.png'], seen
        assert render(origin + '/denied', warning='fetch_unavailable') == after
        render(origin + '/denied', '--strict', error='fetch_unavailable')
        seen.clear()
        assert render(origin + '/write', warning='post_denied') == after
        assert render(origin + '/mixed', warning='script_error,post_denied') == after
        render(origin + '/write', '--strict', error='post_denied')
        assert seen == ['/write', '/mixed', '/write'], seen
        # The cap covers the whole capture, including window.load. Default
        # mode warns, strict mode withholds the file, and neither sends #17.
        for path, expected in [('/exact', after), ('/over', before), ('/over-late', after)]:
            for strict in (False, True):
                seen.clear()
                if strict and path != '/exact':
                    render(origin + path, '--strict', error='request_limit')
                else:
                    flags = ['--strict'] if strict else []
                    warning = None if path == '/exact' else 'partial frame, request_limit'
                    assert render(origin + path, *flags, warning=warning) == expected, path
                assert seen == [path] + ['/load'] * 16, seen
        # A source-changing listener cannot reset the page budget. Even
        # alternating cached images must end in a diagnostic, never a hang.
        pages['/churn'] = lifecycle('let a=false;p.onload=()=>{a=!a;p.src=a?"/pic2.png":"/old.png"};')
        seen.clear()
        render(origin + '/churn', warning='not_ready')
        assert seen == ['/churn', '/old.png', '/pic2.png'], seen
        render(origin + '/churn', '--strict', error='not_ready')
        # Resources introduced during window.load still affect the frame.
        pages['/load-sheet'] = """<head></head><body><script>
            window.addEventListener("load", () => {
                document.head.innerHTML = '<link rel="stylesheet" href="/blue.css">';
            });
        </script>"""
        seen.clear()
        assert render(origin + '/load-sheet', '--strict') == after, seen
        assert seen == ['/load-sheet', '/blue.css'], seen
        comparisons = []
        for route, (_, trace, images) in fixtures.items():
            expected = [route, *images, '/trace/' + trace]
            for flags in [(), ('--strict',)]:
                seen.clear()
                if route == '/error' and flags:
                    render(origin + route, *flags, error='image_unavailable')
                    continue
                capture = render(origin + route, *flags, warning='image_unavailable' if route == '/error' else None)
                assert seen == expected, (route, seen, expected)
                assert capture == after, route
                if not flags:
                    comparisons.append(dict(path=route, trace=trace, images=images,
                                            png=base64.b64encode(capture).decode()))
        if '--chromium' in sys.argv[2:]:
            subprocess.run(['node', str(Path(__file__).with_name('capture_lifecycle.cjs'))],
                           input=json.dumps(dict(origin=origin, pages=comparisons)), text=True, check=True, timeout=45)
        assert writes == [], writes
    finally:
        server.shutdown()
print('PASS capture timers, microtasks, animation frames, observers, fetch and strict limits')
