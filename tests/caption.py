"""Opt-in caption scoping over CLI, JSONL and a reused MCP session."""
from pathlib import Path
import sys, os, subprocess,json
exe=os.environ['CB']
from driver import Client
doc='<table id="generated"><caption>Trip <strong>ledger</strong></caption><tbody><tr><td>first</td></tr></tbody></table>'
html=doc+'<table><caption>Other</caption><tbody><tr><td>second</td></tr></tbody></table>'
cmd=[exe,'extract','-','--table-caption','Trip ledger']
assert json.loads(subprocess.check_output(cmd,input=html,text=True))==[{'text':'first'}]
def query(caption):
    return dict(op='extract',selector='tbody > tr',tableCaption=caption,fields=[dict(name='text')],flat=True)
batch=[dict(query('Trip ledger'),html=html),query('Other'),query('Trip'),dict(query('Trip ledger'),html=doc+doc)]
a,b,c,d=[json.loads(line) for line in subprocess.check_output([exe],input=''.join(json.dumps(q)+'\n' for q in batch),text=True).splitlines()]
assert a['result']==['first'] and b['result']==['second'] and c['error']=='no_match' and d['error']=='ambiguous'
print('PASS caption scope, CLI and JSONL, different captions, no match and duplicate')
with Client('crimson','http://127.0.0.1:18080') as client:
    info=client.send('tools/list',{})
    assert 'tableCaption' in info['tools'][0]['inputSchema']['properties']
    assert client.call(html=html,mode='static',**query('Trip ledger'))==['first']
    assert client.call(**query('Other'))==['second']
print('PASS MCP tableCaption schema, extraction and cache separation')
