"""Exercise the real loader against loopback only, including its failure paths."""
import json
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

seen = []
scripts = {
    "/assets/abort.js": 'document.title = "partial"; while (true) {}',
    "/assets/start.js": 'import {name} from "./common.js"; window.label = name; import("./ready.js");',
    "/assets/common.js": 'export const name = "Demo";',
    "/assets/ready.js": 'import "./common.js"; window.app = {ready:true, route:"/ok"}; document.title = window.label;',
}
entries = {
    "/abort": '<script type="module">import "./assets/abort.js";</script>',
    "/": '<script type="module" src="/assets/start.js"></script>',
    "/denied": '<script type="module">import "https://example.invalid/x.js";</script>',
    "/mime": '<script type="module">import "./bad.js";</script>',
    "/redir": '<script type="module">import "./moved.js";</script>',
    "/limit": '<script type="module">' + ''.join(f'import "./{i}.js";' for i in range(65)) + '</script>',
}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        seen.append(self.path)
        text = scripts.get(self.path)
        if self.path in entries:
            text = "<title>initial</title>" + entries[self.path]
        if self.path == "/bad.js":
            text = "window.app = true"
        self.send_response(302 if self.path == "/moved.js" else 200 if text else 404)
        if self.path == "/moved.js":
            self.send_header("Location", "/never.js")
        self.send_header("Content-Type", "text/javascript" if self.path in scripts else "text/html")
        data = (text or "").encode()
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    origin = f"http://127.0.0.1:{server.server_port}"
    try:
        with subprocess.Popen([sys.argv[1], "--origin", origin], text=True,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
            def send(**data):
                print(json.dumps(data), file=proc.stdin, flush=True)
                return json.loads(proc.stdout.readline())

            def load(path):
                return send(op="text", selector="title", mode="live", url=origin + path)

            first = load("/")
            assert first.get("result") == "Demo", first
            assert seen.count("/assets/common.js") == 1
            ready = send(op="check", revision=first["revision"], target="app.ready")
            assert ready.get("result") is True, ready
            assert send(op="check", revision=first["revision"], target="app.ready")["error"] == "stale_revision"
            for path in ("constructor", "app.__proto__", "app.ready()", "app..ready"):
                assert send(op="check", revision=ready["revision"], target=path)["error"] == "invalid_path"
            route = send(op="check", revision=ready["revision"], target="app.route", value="/ok")
            assert route.get("result") is True, route
            assert send(op="check", revision=route["revision"], target="app.route", value="/other")["error"] == "not_ready"
            for path, reason in [("/denied", "module_denied"), ("/mime", "module_unavailable"),
                                 ("/redir", "module_unavailable"), ("/limit", "script_limit")]:
                result = load(path)
                assert result.get("error") == reason, (path, result)
            assert load("/abort").get("error") == "script_limit"
            assert send(op="text", selector="title").get("error") == "no_document"
            assert "/never.js" not in seen and "/0.js" not in seen
            proc.stdin.close()
    finally:
        server.shutdown()
        worker.join()
print("PASS module imports, shared dependency, app state, stale revision, grants, MIME, redirect and limit")
