"""Synthetic merchant. Never contact a remote host or use real credentials."""
import json
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

class Site(BaseHTTPRequestHandler):
    def log_message(self, *unused): pass

    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type', 'text/html')
        if self.path == '/blocked':
            self.send_header('Content-Security-Policy',"form-action 'none'")
        self.end_headers()
        if self.path == '/cart':
            self.wfile.write(b'<main>one</main>' if self.headers.get('Cookie') == 'items=1' else b'<main>empty</main>')
        elif self.path == '/store':
            self.wfile.write(b"<script>sessionStorage.setItem('key','one'); localStorage.setItem('key','two')</script>")
        elif self.path == '/next':
            self.wfile.write(b"<p></p><script>document.querySelector('p').textContent=String(sessionStorage.getItem('key'))+String(localStorage.getItem('key'))</script>")
        else:
            self.wfile.write(b"""<main><a href="/second">Choose</a><a href="https://invalid.test/">Leave</a>
             <button hidden>Hide</button><form method="post" action="/cart">
             <input type="hidden" name="item" value="A &amp; B"><button type="submit">Add</button></form></main>""")

    def do_POST(self):
        self.server.received.append((self.path,self.headers.get('Origin'),parse_qs(self.rfile.read(int(self.headers['Content-Length'])).decode())))
        self.send_response(303)
        self.send_header('Set-Cookie','items=1; Path=/; HttpOnly')
        self.send_header('Location','/cart')
        self.end_headers()

def send(op,**kw):
    p.stdin.write(json.dumps(dict(op=op,**kw))+'\n')
    p.stdin.flush()
    return json.loads(p.stdout.readline())

def click(target,rev):return send('click',target=target,revision=rev)

with ThreadingHTTPServer(('127.0.0.1',0),Site) as server:
    server.received=[]
    url=f'http://127.0.0.1:{server.server_port}'
    threading.Thread(target=server.serve_forever,daemon=True).start()
    for allow in (False,True):
        grant=['--allow-form',url+'/cart'] if allow else []
        with subprocess.Popen([sys.argv[1],'--origin',url,*grant],text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
            assert send('open',html='<p>',mode='document')['error']=='invalid_request'
            a=send('inspect',url=url+'/',mode='document')
            assert a['scripts']=='disabled',a
            links=a['result']['controls']
            assert links[2]['hidden'] and len(links)==4,links
            assert click('a',1)['error']=='target_missing_or_ambiguous'
            assert click(links[1]['ref'],1)['error']=='origin_denied'
            assert click(links[2]['ref'],1)['error']=='disabled'
            assert click(links[0]['ref'],1)['receipt']['navigated']
            assert click(links[3]['ref'],2)['error']=='target_missing_or_ambiguous'
            button='form button'
            assert click(button,1)['error']=='stale_revision'
            assert send('open',mode='document',url=url+'/blocked')['result']
            assert click(button,3)['error']=='form_denied'
            assert send('open',mode='document',url=url+'/')['result']
            a=click(button,4)
            if allow:
                assert a.get('receipt',{}).get('status')==303,(a,server.received)
                assert click(button,a['revision'])['error']=='form_denied'
                assert server.received==[('/cart',url,{'item':['A & B']})],server.received
            else:
                assert a['error']=='form_denied' and not server.received
            assert send('text',mode='document',url=url+'/cart',selector='main')['result']==('one' if allow else 'empty')
            assert send('open',mode='live',url=url+'/store')['result']
            a=send('text',mode='live',url=url+'/next',selector='p')
            assert a.get('result')=='onetwo',a
            assert send('reset')['result']
            assert send('text',mode='live',url=url+'/next',selector='p')['result']=='nullnull'
            p.stdin.close()
    server.shutdown()
print('document and storage checks passed')

with subprocess.Popen([sys.argv[1]],text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
    page='''<style>.ghost{display:none}</style>
       <button onclick="setTimeout(()=>{document.querySelector('p').textContent='One'},24)">Add</button>
       <button class="ghost">Remove</button><p>Empty</p><input type=password value="demo-secret">'''
    a=send('inspect',mode='live',html=page)
    assert 'demo-secret' not in str(a)
    controls=a['result']['controls']
    assert controls[1]['hidden'] and not controls[0]['hidden'],controls
    ref=controls[0]['ref']
    action=send('click',target=ref,revision=1,observe='p')
    assert action.get('result') and action['receipt']['settled'],action
    r=action['receipt']
    assert r['changed'] and r['before']['text']=='Empty' and r['after']['text']=='One',r
    assert send('inspect')['result']['controls'][0]['ref']==ref
    assert click(ref,1)['error']=='stale_revision'
    assert send('open',html=page,mode='live')['result']
    assert click(ref,3)['error']=='target_missing_or_ambiguous'
    p.stdin.close()
print('stable controls and timed action receipts passed')
