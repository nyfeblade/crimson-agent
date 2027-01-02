"""Exercise one-shot render checkpoints without an external site or a wall clock wait."""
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
        seen.append(self.path)
        body = pages[self.path]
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
        assert writes == [], writes
    finally:
        server.shutdown()
print('PASS capture timers, microtasks, animation frames, observers, fetch and strict limits')
