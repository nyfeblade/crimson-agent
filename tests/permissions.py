"""Local only. Verify a launch-time one-use POST capability and offline confinement."""
import json,subprocess,sys,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer

exe=sys.argv[1]
class Site(BaseHTTPRequestHandler):
    def send(self,body,cookie=None):
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        if cookie:self.send_header('Set-Cookie',cookie+'; HttpOnly; Path=/')
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path=='/inbox':
            self.send(b'<p>inbox</p>' if self.headers.get('Cookie')=='test=logged' else b'<p>guest</p>')
            return
        target='/wrong' if self.path=='/denied' else '/session'
        cred='omit' if self.path=='/omit' else 'same-origin'
        size='x'*262145 if self.path=='/big' else '{"action":"demo"}'
        method='PUT' if self.path=='/put' else 'POST'
        script="fetch('"+target+"',{method:'"+method+"',headers:{'Content-Type':'application/json'},credentials:'"+cred+"',body:'"+size+"'}).then(r=>r.text()).then(s=>{document.querySelector('p').textContent=s})"
        self.send(('<p>waiting</p><script>'+script+'</script>').encode(),'test=started')
    def do_POST(self):
        data=self.rfile.read(int(self.headers['Content-Length']))
        received.append([self.path,data,self.headers.get('Cookie'),self.headers.get('Content-Type'),self.headers.get('Origin')])
        self.send(b'accepted','test=logged')
    def log_message(self,*args):pass

def request(args,records):
    p=subprocess.run([exe]+args,input=''.join(json.dumps(x)+'\n' for x in records),text=True,capture_output=True,timeout=10)
    assert p.returncode==0,(p.returncode,p.stderr,p.stdout)
    rows=[json.loads(x) for x in p.stdout.splitlines()]
    assert len(records)==len(rows),rows
    return rows

received=[]
with ThreadingHTTPServer(('127.0.0.1',0),Site) as http:
    origin='http://127.0.0.1:'+str(http.server_port)
    th=threading.Thread(target=http.serve_forever,args=(.02,),daemon=True)
    th.start()
    def go(path):return dict(op='text',mode='live',url=origin+path,selector='p')
    args=['--origin',origin]
    allowed=args+['--allow-post',origin+'/session']
    assert 'error' in request(args,[go('/')])[0]
    for path in ['/put','/denied','/big']:
        assert 'error' in request(allowed,[go(path)])[0]
    assert 'error' in request(allowed,[dict(op='open',mode='live',html="<script>fetch('/session',{method:'POST'})</script>",base=origin+'/')])[0]
    assert not received,received
    rows=request(allowed,[go('/'),go('/inbox'),dict(op='reset'),go('/')])
    assert rows[0].get('result')=='accepted' and rows[1].get('result')=='inbox' and 'error' in rows[3],(rows,received)
    assert received==[['/session',b'{"action":"demo"}','test=started','application/json',origin]],received
    rows=request(allowed,[go('/omit'),go('/inbox')])
    assert rows[0].get('result')=='accepted' and rows[1].get('result')=='guest' and received[1][2] is None,(rows,received)
    for args in [args+['--allow-post','https://example.com/app'],allowed+['--allow-post',origin+'/again'],['--worker']+allowed,['--offline-sandbox','--origin',origin]]:
        assert subprocess.run([exe]+args,input=b'',capture_output=True,timeout=5).returncode!=0
    http.shutdown()
print('PASS exact one-use POST, defaults, inert base, method/URL/body limits, session cookie, reset and omitted credentials')
if sys.platform=='darwin':
    rows=request(['--offline-sandbox'],[dict(op='text',mode='static',selector='p',html='<p>local</p>'),dict(op='text',mode='live',selector='p',html='<p>1</p><script>document.querySelector("p").textContent="2"</script>'),go('/')])
    assert rows[0].get('result')=='local' and rows[1].get('result')=='2' and 'error' in rows[2],rows
    print('PASS offline sandbox static HTML, JS and denied navigation')
