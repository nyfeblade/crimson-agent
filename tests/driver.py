"""Local clients. Only synthetic pages and one persistent session per process."""
from contextlib import contextmanager
import subprocess, json, os, select
from pathlib import Path
HERE=Path(__file__).resolve().parent
CB=os.getenv("CB",str(HERE.parent/"bin"/"crimson"))
def compact(o):return json.dumps(o,separators=(',',':'),ensure_ascii=False)
@contextmanager
def sites():
    site=subprocess.Popen(['node',str(HERE/'site.mjs')],stdout=subprocess.PIPE)
    try:
        yield json.loads(site.stdout.readline())
    finally:
        site.terminate()
        site.wait(timeout=4)
        site.stdout.close()
class Client:
    def __init__(self,which,origin):
        assert which=='crimson'
        self.revision=0
        self.n=0
        self.text=[]
        self.requests=[]
        self.cmd=[CB,'mcp','--origin',origin]
        self.p=subprocess.Popen(self.cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        try:
            self.send('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='agent-bench',version='1')))
            self.send('notifications/initialized',{},False)
        except BaseException:
            self.close()
            raise
    def send(self,method,params,read=True):
        self.n+=1
        req=dict(jsonrpc='2.0',method=method,params=params)
        if read:req['id']=self.n
        if read and method=='tools/call':self.requests.append(compact(params))
        self.p.stdin.write(compact(req).encode()+b'\n')
        self.p.stdin.flush()
        if not read:return
        if not select.select([self.p.stdout],[],[],10)[0]:raise TimeoutError('MCP request timed out')
        s=self.p.stdout.readline()
        if not s:raise RuntimeError(("crimson",self.p.poll(),'EOF'))
        ans=json.loads(s)
        if ans.get('id')!=self.n or 'error' in ans:raise RuntimeError(ans)
        return ans['result']
    def call(self,op,**opts):
        opts={'op':op,**opts}
        result=self.send('tools/call',dict(name='browse',arguments=opts))
        text=result['content'][0]['text']
        self.text.append(text)
        if result.get('isError'):raise ValueError(text[:180])
        obj=json.loads(text)
        self.revision=obj['revision']
        return obj['result']
    def close(self):
        self.p.stdin.close()
        try:self.p.wait(timeout=2)
        except subprocess.TimeoutExpired:
            self.p.terminate()
            self.p.wait(timeout=2)
        self.p.stdout.close()
    def __enter__(self):return self
    def __exit__(self,*args):self.close()
