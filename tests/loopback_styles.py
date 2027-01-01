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
    pages['/events'] = link('/app.css') + """
    <input id="q"><div class="old" id="offer">offer</div>
    <script>
    document.querySelector('#q').addEventListener('input', () => {
        const offer = document.querySelector('#offer');
        if (window.getComputedStyle(offer).display === 'none') {
            offer.style.display = 'block';
            offer.textContent = 'sale';
        }
    });
    </script>"""
    pages['/indirect'] = pages['/events'].replace(
        '<script>', """<script>
        const computed = window['get' + 'ComputedStyle'];
        computed(document.querySelector('#q'));
        """).replace('window.getComputedStyle(offer)', 'computed(offer)')
    # A later stylesheet cannot repair a script that already consumed a value.
    startup = """
    <input id="q"><aside class="old">old</aside><main id="out">pending</main>
    <script>
    const update = () => {
        const offer = document.querySelector('aside');
        document.querySelector('#out').textContent =
            window.getComputedStyle(offer).display === 'none' ? 'current' : 'stale';
    };
    update();
    </script>"""
    pages['/startup'] = link('/app.css') + startup
    pages['/dynamic'] = pages['/startup'].replace(
        'window.getComputedStyle', "window['get' + 'ComputedStyle']").replace(
        'update();', "document.querySelector('#q').addEventListener('input', update);")
    pages['/cascade'] = link('/app.css') + '<style>.old{display:inline}</style>' + startup
    pages['/plain'] = link('/app.css') + """
    <input id="q">
    <script>/* getComputedStyle */const info = "getComputedStyle is unused";</script>"""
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

        # First action may need computed styles, before inspect or a visible read.
        edit = dict(op='fill', target='#q', value='new', revision=1)
        start = dict(op='open', mode='live')
        for path in ('/events', '/indirect'):
            _, changed, visible = ask(dict(start, url=origin + path), edit, dict(query, selector='#offer'))
            assert visible.get('result') == 'sale', (changed, visible)
            assert app.log == [(path, None), ('/app.css', None)], app.log
        # A projected navigation supplies the cascade before the first script.
        current, = ask(read('/startup', selector="#out"))
        assert current.get('result') == 'current', current
        overridden, = ask(read('/cascade', selector="#out"))
        assert overridden.get('result') == 'stale', overridden
        for path in ('/startup', '/dynamic'):
            for op in ('inspect', 'open'):
                _, changed, answer = ask(dict(start, op=op, url=origin + path), edit, dict(query, selector="#out"))
                assert 'error' not in changed, changed
                if op == 'inspect':
                    assert answer.get('result') == 'current', answer
                else:
                    refused(answer)
                assert app.log == [(path, None), ('/app.css', None)], app.log
        _, changed = ask(dict(start, url=origin + '/plain'), edit)
        assert 'error' not in changed and app.log == [('/plain', None)], (changed, app.log)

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

        # A late link must be discovered after actions and after the read's own
        # timers. Repeated URLs and failed attempts consume only one slot each.
        def change(revision):
            return dict(op='click', target='button', revision=revision)
        def swap(paths):
            links = json.dumps([link(path) if path else '' for path in paths])
            return f"""<button>Change</button><script>
                const links = {links}
                let i=0
                document.querySelector('button').onclick=()=>{{
                    document.head.innerHTML=links[i++]
                }}
            </script>"""
        pages['/late'] = swap(['/late.css', '', '/late.css'])
        initial, _, added, _, removed, _, reused = ask(
            read('/late'), change(1), query, change(2), query, change(3), query)
        assert initial.get('result') == removed.get('result') == '$90$24', (initial, removed)
        assert added.get('result') == reused.get('result') == '$24', (added, reused)
        assert app.log == [('/late', None), ('/late.css', None)], app.log

        pages['/failed'] = swap(['/html.css', '', '/html.css'])
        _, _, bad, _, _, _, still_bad = ask(read('/failed'), change(1), query, change(2), query, change(3), query)
        refused(bad)
        refused(still_bad)
        assert app.log == [('/failed', None), ('/html.css', None)], app.log

        pages['/budget'] = swap([f'/lazy{i}.css' for i in range(9)])
        sequence = [part for i in range(9) for part in (change(i + 1), query)]
        answers = ask(read('/budget'), *sequence)
        assert all(x.get('result') == '$24' for x in answers[2:-1:2]), answers
        refused(answers[-1])
        assert app.log == [('/budget', None)] + [(f'/lazy{i}.css', None) for i in range(8)], app.log
        pages['/timer'] = """<script>setTimeout(()=>{
            document.head.innerHTML='<link rel="stylesheet" href="/clock.css">'
            document.querySelector('main').className='ready'
        }, 450)</script>"""
        timed, = ask(read('/timer', wait='main.ready'))
        assert timed.get('result') == '$24', timed
        assert app.log == [('/timer', None), ('/clock.css', None)], app.log
        pages['/moved'] = swap([other_url + '/never.css'])
        policies['/moved'] = "style-src *"
        _, _, denied = ask(read('/moved'), change(1), query)
        refused(denied)
        assert app.log == [('/moved', None)] and not other.log, (app.log, other.log)
    finally:
        app.shutdown()
        other.shutdown()

print('PASS anonymous same-origin app CSS, cascade, CSP, resource limits and isolation')
