"""Verify document negotiation and preservation of application-specific Accept."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
import sys
from session_checks import session
class Server(BaseHTTPRequestHandler):
    def do_GET(self):
        accepts=self.headers.get_all("Accept",[])
        self.server.log.append((self.path,accepts))
        if self.path == "/data":
            mime,body="application/json",b'{"ok":true}'
        elif len(accepts)==1 and accepts[0].startswith('text/html,') and '*/*;q=0.8' in accepts[0] and 'text/css' not in accepts[0]:
            mime="text/html"
            body=b"""<p>HTML</p><script>
            const req=new XMLHttpRequest();req.open('GET','/data');
            req.setRequestHeader('Accept','application/json');req.send();
            </script>"""
        else:
            mime,body="text/markdown",b"# Markdown"
        self.send_response(200)
        self.send_header("Content-Type",mime)
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self,*_):pass

def check(exe):
    with ThreadingHTTPServer(('127.0.0.1',0),Server) as server:
        server.log=[]
        origin='http://127.0.0.1:'+str(server.server_port)
        thread=Thread(target=server.serve_forever,args=(0.01,),daemon=True)
        thread.start()
        try:
            with session(exe,origin) as req:
                assert req(op='text',selector='p',mode='static',url=origin+'/static').get('result')=='HTML',server.log
                assert req('/live').get('result')=='HTML',server.log
            assert [x for x,_ in server.log]==['/static','/live','/data'],server.log
            assert server.log[-1][1]==['application/json'],server.log
        finally:
            server.shutdown()
            thread.join()
        print("PASS negotiated HTML on static and live navigation, retained XHR Accept")
if __name__=='__main__':check(sys.argv[1])
