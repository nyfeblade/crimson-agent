"""Source capture works only when the operator enables it. Never echo previous responses."""
import json,subprocess,sys,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
body='<html>\r\n<link rel="stylesheet" href="/missing.css"><p id="a">A &amp; B ☃</p><!-- original -->\n</html>'
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type","text/html; charset=utf-8")
        self.send_header("Content-Length",str(len(body.encode())))
        self.end_headers()
        self.wfile.write(body.encode())
    def log_message(self,*args):pass
exe=sys.argv[1]
with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
    t=threading.Thread(target=server.serve_forever,daemon=True)
    t.start()
    origin='http://127.0.0.1:'+str(server.server_port)
    q=dict(op='text',mode='static',url=origin+'/',selector='p')
    batch=[q,dict(op='text',selector='p'),dict(q,selector='strong'),dict(q,mode='live'),dict(q,url='https://invalid.invalid/'),dict(op='reset')]
    batch.extend([dict(q, requireSettled=True, visible=True),dict(op='text',selector='p'),
                  dict(q,requireSettled=True,visible=False),dict(q,requireSettled=True)])
    raw=''.join(json.dumps(r)+'\n' for r in batch).encode()
    def ask(flags):
        proc=subprocess.run([exe,*flags,'--origin',origin],input=raw,check=True,capture_output=True,timeout=10)
        rows=[json.loads(x) for x in proc.stdout.splitlines()]
        assert len(rows)==len(batch)
        return rows
    try:
        plain=ask([])
        seen=ask(['--with-source'])
        assert plain[0]['result']=='A & B ☃' and 'error' in plain[2]
        assert seen[6]['error']=='stylesheet_unavailable' and 'result' not in seen[6]
        assert seen[9]['error']=='stylesheet_unavailable' and 'result' not in seen[9]
        assert seen[7]['result']==seen[8]['result']==seen[0]['result']
        for index in (0,2,8):assert seen[index].pop('source')==body
        assert plain==seen and not any('source' in row for row in plain)
        assert subprocess.run([exe,'mcp','--with-source','--origin',origin],capture_output=True,input=b'').returncode!=0
    finally:server.shutdown();t.join()
print('PASS static response source, missing selector, isolation and retention checks')
