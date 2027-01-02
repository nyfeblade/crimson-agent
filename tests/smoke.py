"""Offline release checks. Optionally pass an emulator before the executable."""
import base64
import subprocess as sp,sys,tempfile,json,struct,os,hashlib
from pathlib import Path
cmd=sys.argv[1:]
assert cmd
html="""<!doctype html><html><head><title>Studio</title><style>body{background:#dc1f3a}h1{color:white}</style></head><body><h1>New arrivals</h1><p>Tea <b>and</b> coffee</p><a href="https://example.org/a">Café</a><script>document.querySelector('h1').textContent='Results'</script></body></html>"""
def call(*args,source=html,ok=True):
    res=sp.run(cmd+list(args),input=source.encode(),capture_output=True,timeout=20)
    assert (res.returncode==0)==ok,(args,res.returncode,res.stderr[:500],res.stdout[:120])
    return res.stdout.decode().strip()
def lines(requests,*args):
    return [json.loads(v) for v in call(*args,source=''.join(json.dumps(x)+'\n' for x in requests)).splitlines()]
version = call('--version')
assert version == 'crimson 0.4.6-dev'
assert 'New arrivals' in call('markdown','-')
assert '<h1>New arrivals</h1>' in call('html','-')
assert call('text','-','--selector','h1')=='New arrivals'
assert call('text','-','--selector','h1','--live')=='Results'
assert 'Tea and coffee' in call('text','-')
assert json.loads(call('links','-'))==[dict(text='Café',href='https://example.org/a')]
assert json.loads(call('extract','-','--selector','a','--fields','[{"name":"url","attr":"href"},{"name":"label"}]'))==[dict(url='https://example.org/a',label='Café')]
call('text','http://127.0.0.1:80',ok=False)
call('extract','-','--fields','[null]',ok=False)
call('serve','--workers','0',ok=False)
call('text','-','--visible','--style-origin','https://example.org',ok=False)
call('text','-','--style-origin','http://127.0.0.1:9001','--visible',ok=False)
call('text','-','--visible','--font-origin','https://fonts.example.org',ok=False)
call('--origin','https://example.org','--font-origin','https://fonts.example.org',ok=False)
call('mcp','--origin','https://example.org','--font-origin','https://fonts.example.org',ok=False)
rows = dict(op='links',html='<a href="/a">A</a><a href="/b">B</a>',base='https://example.org/',limit=1)
limited, ok = lines([rows, dict(rows,limit=2)])
assert limited['error']=='row_limit' and limited['maxLimit']==4096 and len(ok['result'])==2
call('screenshot','-','--width','4096','--height','4096','-o','/dev/null',ok=False)
a,b=lines([dict(op='text',selector='h1',html=html,mode='static'),dict(op='text',selector='h1')],'--worker')
assert a['result']=='New arrivals' and b['error']=='no_document'
def rpc(i,method,**params):
    return dict(jsonrpc='2.0',id=i,method=method,params=params)
m=lines([rpc(1,'initialize'),dict(jsonrpc='2.0',method='notifications/initialized'),rpc(2,'tools/list'),rpc(3,'tools/call',name='browse',arguments=dict(op='text',html=html,mode='static',selector='h1')),rpc(4,'tools/call',name='browse',arguments=dict(op='links')),rpc(5,'tools/call',name='browse',arguments=dict(op='text',url='https://example.org/',selector='h1'))],'mcp')
assert version == 'crimson ' + m[0]['result']['serverInfo']['version']
assert len(m)==5 and m[1]['result']['tools'][0]['name']=='browse'
assert json.loads(m[2]['result']['content'][0]['text'])['result']=='New arrivals'
assert json.loads(m[3]['result']['content'][0]['text'])['result'][0]['text']=='Café'
assert m[4]['result']['isError']
# A text-only navigation can later export the same live document with SVG pixels.
icon = '<p>Ready</p><svg width="40" height="40"><rect width="40" height="40" fill="#308152"/></svg>'
read, capture = lines([dict(op='text', mode='live', html=icon, selector='p'),
                       dict(op='pdf', width=120, height=120)])
assert read['result'] == 'Ready'
assert base64.b64decode(capture['result']).count(bytes.fromhex('308152')) > 1000
with tempfile.TemporaryDirectory() as d:
    for op,suffix in [('screenshot','png'),('pdf','pdf')]:
        dest=Path(d)/('sample.'+suffix)
        call(op,'-','--width','480','--height','240','-o',str(dest))
        data=dest.read_bytes()
        if op=='screenshot':
            assert data.startswith(b'\x89PNG\r\n\x1a\n') and struct.unpack('>II',data[16:24])==(480,240)
        else:
            assert data.startswith(b'%PDF-1.4') and data.endswith(b'%%EOF\n')
            start=int(data.split(b'startxref\n')[-1].splitlines()[0])
            assert data[start:].startswith(b'xref\n')
            for i,row in enumerate(data[start:].splitlines()[3:8],1):
                assert data[int(row[:10]):].startswith(f'{i} 0 obj'.encode())
            assert data.count(bytes.fromhex('dc1f3a'))>80000
print('PASS',Path(cmd[-1]).name,hashlib.sha256(Path(cmd[-1]).read_bytes()).hexdigest())
