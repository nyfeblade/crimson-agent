"""Exercise only disposable worker processes and a temporary loopback fixture."""
import concurrent.futures
import contextlib
import http.client
import http.server
import json
import os
import signal
import socket
import subprocess
import sys
import threading
import time
from urllib.parse import urlsplit

def children(pid):
    listing = subprocess.check_output(["ps", "-ax", "-o", "pid=,ppid="], text=True)
    return {int(c) for c,p in (line.split() for line in listing.splitlines()) if int(p)==pid}

def wait_for(pred, timeout=3):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        if pred(): return
        time.sleep(.02)
    raise AssertionError("timeout")

@contextlib.contextmanager
def server(exe, workers, origin):
    cmd = [exe, "serve", "--port", "0", "--workers", str(workers), "--timeout-ms", "750", "--origin", origin]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True)
    confirmed=set()
    try:
        url=urlsplit(p.stdout.readline().strip())
        assert url.hostname=="127.0.0.1" and url.port
        assert len(children(p.pid))==workers
        yield p, url.port
    finally:
        confirmed |= children(p.pid)
        p.terminate()
        try: assert p.wait(timeout=3)==0
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            raise
        p.stdout.close()
        for pid in confirmed:
            try: os.kill(pid,0)
            except ProcessLookupError: continue
            raise AssertionError("orphan worker")

def req(port, obj=None, path="/browse", headers=None, method=None):
    c=http.client.HTTPConnection("127.0.0.1", port, timeout=6)
    h={"Content-Type":"application/json"}
    h.update(headers or {})
    try:
        payload=obj if isinstance(obj,bytes) else json.dumps(obj, indent=2) if obj is not None else None
        c.request(method or ("GET" if obj is None else "POST"),path,payload,h)
        r=c.getresponse()
        return r.status,json.loads(r.read())
    finally:
        c.close()

def data(text): return {"op":"text","html":"<p>"+str(text)+"</p>","mode":"static","selector":"p"}
def check(port, item):
    code, val=req(port,data(item))
    assert code==200 and val.get("result")==str(item), (code,str(val)[:80])

def host_tests(exe):
    entered=threading.Event()
    released=threading.Event()
    rendezvous=threading.Barrier(4, timeout=.65)
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.startswith("/parallel/"):
                # No response can complete until four distinct GETs are outstanding.
                rendezvous.wait()
                doc=("<p>"+self.path.split("/")[-1]+"</p>").encode()
                self.send_response(200)
                self.send_header("Content-Type","text/html")
                self.send_header("Content-Length",str(len(doc)))
                self.end_headers()
                self.wfile.write(doc)
                return
            entered.set()
            released.wait(3)
            self.close_connection=True
        def log_message(self,*args): pass
    httpd=http.server.ThreadingHTTPServer(("127.0.0.1",0),Handler)
    threading.Thread(target=httpd.serve_forever,daemon=True).start()
    origin="http://127.0.0.1:"+str(httpd.server_port)
    slow={"op":"text","url":origin+"/stall","selector":"p","mode":"static"}
    with concurrent.futures.ThreadPoolExecutor(12) as clients:
        with server(exe, 4, origin) as (p,port):
            initial=children(p.pid)
            assert req(port,path="/health")[1]["workers"]==4
            version = req(port, path="/json/version")[1]
            assert version["webSocketDebuggerUrl"].endswith("/devtools/browser/crimson")
            assert version["User-Agent"] == "Crimson-Agent/0.4.6-dev"
            assert version["Browser"] == "Crimson/0.4.6-dev"
            check(port,"first")
            denied=dict(slow,url="https://example.invalid/")
            assert req(port,denied)[1]["error"]=="origin_denied"
            assert req(port,{"op":"text","selector":"p"})[1]["error"]=="no_document"
            assert req(port,data("forbidden"),headers={"Origin":"http://example.invalid"})[0]==403
            assert req(port,data("forbidden"),headers={"Host":"example.invalid"})[0]==403
            assert req(port,data("reject"),headers={"Content-Type":"text/plain"})[0]==415
            assert req(port,b'{"html":"bad\nline"}')[0]==400
            assert req(port,path="/missing")[0]==404
            check(port,"x"*(1<<19))
            def parallel(i):
                status,obj=req(port, dict(slow,url=origin+"/parallel/"+str(i)))
                assert status==200 and obj.get("result")==str(i), (status,obj)
            list(clients.map(parallel,range(4)))
            start=time.monotonic()
            list(clients.map(lambda i: check(port,i),range(400)))
            elapsed=time.monotonic()-start
            assert children(p.pid)==initial
            future=clients.submit(req,port,slow)
            assert entered.wait(2)
            check(port,"concurrent")
            assert not future.done()
            assert future.result()==(504,{"error":"worker_timeout"})
            check(port,"after-timeout")
            assert len(children(p.pid)-initial)==1
            print(f"400/400 reads with 12 clients and 4 workers in {elapsed:.3f}s")
        with server(exe, 1, origin) as (p,port):
            pid=next(iter(children(p.pid)))
            entered.clear()
            future=clients.submit(req,port,slow)
            assert entered.wait(2)
            assert pid in children(p.pid)
            os.kill(pid,signal.SIGKILL)
            assert future.result()==(502,{"error":"worker_failed"})
            check(port,"after-kill")
            assert children(p.pid)!={pid}
            entered.clear()
            with socket.create_connection(("127.0.0.1",port)) as s:
                body=json.dumps(slow).encode()
                s.sendall((f"POST /browse HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nContent-Type: application/json\r\nContent-Length: {len(body)}\r\n\r\n").encode()+body)
                assert entered.wait(2)
                old=children(p.pid)
            wait_for(lambda:bool(children(p.pid)-old),.65)
            check(port,"after-disconnect")
            latest=next(iter(children(p.pid)))
            os.kill(latest,signal.SIGKILL)
            wait_for(lambda:bool(children(p.pid)-{latest}))
            check(port,"after-idle-crash")
            # A blocked request write must respect the same absolute deadline.
            stopped=next(iter(children(p.pid)))
            os.kill(stopped,signal.SIGSTOP)
            assert req(port,data("x"*(1<<20)))==(504,{"error":"worker_timeout"})
            check(port,"after-blocked-write")
            print("Passed timeout, live SIGKILL, disconnect, idle crash and blocked write recovery")
    released.set()
    httpd.shutdown()
    httpd.server_close()

if __name__=="__main__": host_tests(sys.argv[1])
