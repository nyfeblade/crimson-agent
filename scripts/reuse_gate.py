"""Run the 20-process, 40-cycle React memory check on macOS with local assets."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, contextmanager
import ctypes
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import socket
from statistics import median
import subprocess
import sys
import threading

from crimson_sessions import _Wire, _pack

WORKERS, CYCLES, EDITS = 20, 40, 8
MIB = 1 << 20
LIMIT = 20 * MIB
# Exact files from demo.playwright.dev/todomvc, served only over loopback.
ASSETS = {
    "todos.html": "d84724f9a3b5de3a6cf87b79d3efda1156663e964bba4e43f18b3755fee2ff36",
    "js/director.js": "14865b5da5286e38fee44584f0eaa228f16e66d34829e1d53ab593c61fe98cac",
    "js/bundle.js": "0e639b342c23262b71c7f41d353aa7d16a69ea0563ceeda1ab7f04beb870b07b",
    "base.css": "5c67ddc771b558bc07b58695c9c4b7f663d2ba813edb4810341799c47ba0822d",
    "index.css": "d7ebcb5a6adfe097c9c355e9a2548eacf000e3c70b061346b5550617dfacc3fe",
}


def load_assets(folder):
    files = {}
    for name, digest in ASSETS.items():
        path = folder / digest
        data = (path if path.is_file() else folder / name).read_bytes()
        if sha256(data).hexdigest() != digest:
            raise ValueError(f"React asset changed: {name}")
        files["/playwright/" + name] = data
    return files


@contextmanager
def serve(files):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_GET(self):
            path = self.path.partition("?")[0]
            if path not in files:
                self.send_error(404)
                return
            body = files[path]
            mime = {".html": "text/html", ".js": "application/javascript", ".css": "text/css"}
            self.send_response(200)
            self.send_header("Content-Type", mime[Path(path).suffix] + "; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; connect-src 'self'; form-action 'self'; base-uri 'self'")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    class Server(ThreadingHTTPServer):
        request_queue_size = 64

    with Server(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, args=(0.05,))
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()


def launch(stack, binary, origin):
    # Match the native benchmark even when the client sets allocator hints.
    env = dict(os.environ, BLOOD_RT_SCRUB="1", BLOOD_RT_NOCACHE="1")
    for key in ("MallocSpaceEfficient", "MallocNanoZone", "MallocLargeCache"):
        env.pop(key, None)
    host, child = socket.socketpair()
    stack.callback(host.close)
    with child:
        process = subprocess.Popen([binary, "mcp", "--origin", origin],
                                   stdin=child, stdout=child, env=env)
    wire = _Wire(host, 10, process)
    stack.callback(wire.close)
    seq = 0

    def rpc(method, **params):
        nonlocal seq
        seq += 1
        reply = wire.send(_pack(dict(jsonrpc="2.0", method=method, params=params, id=seq)))
        if reply.get("id") != seq or "error" in reply:
            raise RuntimeError(f"MCP request {seq} failed")
        return reply["result"]

    rpc("initialize", protocolVersion="2025-03-26", capabilities={},
        clientInfo=dict(name="reuse-check", version="1"))
    host.sendall(_pack(dict(jsonrpc="2.0", method="notifications/initialized", params={})) + b"\n")
    revision = 0

    def browse(op, **fields):
        nonlocal revision
        if op in ("fill", "press"):
            fields["revision"] = revision
        result = rpc("tools/call", name="browse", arguments=dict(op=op, **fields))
        if result.get("isError"):
            raise RuntimeError(f"browser rejected {op}")
        answer = json.loads(result["content"][0]["text"])
        revision = answer["revision"]
        return answer["result"]

    return process, browse


def edits(call, session):
    labels = []
    for step in range(1, EDITS + 1):
        labels.append(f"Session {session:03d} task {step:02d}")
        call("fill", target=".new-todo", value=labels[-1])
        call("press", target=".new-todo", value="Enter")
        actual = call("extract", selector=".todo-list li label", fields=[{"name": "label"}], flat=True)
        if actual != labels:
            raise ValueError(f"incorrect ordered labels at session {session}, edit {step}")


def measure(binary, assets):
    usage = ctypes.CDLL(None).proc_pid_rusage
    usage.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_void_p]
    usage.restype = ctypes.c_int
    rows = []
    with ExitStack() as stack:
        origin = stack.enter_context(serve(load_assets(assets)))
        workers = [launch(stack, binary, origin) for _ in range(WORKERS)]
        pool = stack.enter_context(ThreadPoolExecutor(max_workers=WORKERS))

        def load(item):
            _, call = item
            call("open", url=origin + "/playwright/todos.html", mode="live")
            call("wait", wait=".new-todo")

        def sample(cycle, phase):
            values = []
            for process, _ in workers:
                # Darwin rusage_info_v4, in bytes. The high-water mark includes
                # transient allocations even between synchronized observations.
                buf = (ctypes.c_uint64 * 37)()
                if process.poll() is not None or usage(process.pid, 4, ctypes.byref(buf)):
                    raise RuntimeError("worker exited or lost memory accounting")
                rss, footprint, peak = buf[8], buf[9], buf[30]
                if not (0 < footprint <= peak and rss > 0):
                    raise ValueError("invalid memory counters")
                values.append((footprint, peak, rss))
            rows.append(dict(cycle=cycle, phase=phase, workers=values))

        for cycle in range(1, CYCLES + 1):
            list(pool.map(load, workers))
            sample(cycle, "loaded")
            first = (cycle - 1) * WORKERS + 1
            list(pool.map(edits, [call for _, call in workers], range(first, first + WORKERS)))
            sample(cycle, "edited")
            list(pool.map(lambda item: item[1]("reset"), workers))
            sample(cycle, "reset")
    return rows


def summarize(rows):
    expected = [(i, p) for i in range(1, CYCLES + 1) for p in ("loaded", "edited", "reset")]
    if [(r["cycle"], r["phase"]) for r in rows] != expected:
        raise ValueError("incomplete cycle measurements")
    peaks = [0] * WORKERS
    for row in rows:
        if len(row["workers"]) != WORKERS:
            raise ValueError("incomplete worker measurements")
        for i, (physical, peak, rss) in enumerate(row["workers"]):
            if not (0 < physical <= peak and peaks[i] <= peak and rss > 0):
                raise ValueError("invalid footprint or decreasing lifetime peak")
            peaks[i] = peak
    end = rows[-2]["workers"]
    return dict(passed=max(peaks) < LIMIT, peak_bytes=max(peaks),
                workers_at_limit=sum(p >= LIMIT for p in peaks),
                last_edited_median_bytes=median(w[0] for w in end),
                last_edited_median_rss_bytes=median(w[2] for w in end))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("assets", type=Path)
    args = parser.parse_args()
    if sys.platform != "darwin":
        parser.error("this native footprint check requires macOS")
    binary = args.binary.resolve(strict=True)
    digest = sha256(binary.read_bytes()).hexdigest()
    rows = measure(binary, args.assets)
    if sha256(binary.read_bytes()).hexdigest() != digest:
        raise RuntimeError("binary changed during measurement")
    summary = summarize(rows)
    print(json.dumps(dict(summary=summary, sha256=digest, verified=WORKERS * CYCLES * EDITS,
                          columns=["footprint_bytes", "peak_bytes", "rss_bytes"], rows=rows)))
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
