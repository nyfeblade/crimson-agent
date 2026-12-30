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

# Capture the caption and the full first header row together. A changed ID
# alone is harmless. Replaced or reordered columns must fail closed.
stock = """<table id="old"><caption>Warehouse A</caption>
<thead><tr><th>Item</th><th>Unit <b>price</b></th></tr></thead>
<tbody><tr><td>Pen</td><td>$2</td></tr></tbody></table>"""
columns = ['Item', 'Unit  price']
guard = dict(op='extract', tableCaption='Warehouse A', tableHeaders=columns,
             selector='tbody > tr', fields=[dict(name='price', selector='td:nth-child(2)')])
changed_id = stock.replace('id="old"', 'id="new"')
other = stock.replace('Warehouse A', 'Warehouse B').replace('$2', '$5')
wanted = [{'price': '$2'}]
read = [exe, 'extract', '-', '--table-caption', 'Warehouse A', '--table-headers',
        json.dumps(columns), '--fields', json.dumps(guard['fields'])]
assert json.loads(subprocess.check_output(read, input=other + changed_id, text=True)) == wanted
with Client('crimson', 'http://127.0.0.1:18080') as client:
    info = client.send('tools/list', {})
    assert info['tools'][0]['inputSchema']['properties']['tableHeaders']['type'] == 'array'
    assert client.call(html=other + changed_id, mode='static', **guard) == wanted
    try:
        client.call(**dict(guard, tableHeaders=columns[::-1]))
    except ValueError as exc:
        assert 'table_identity_mismatch' in str(exc)
    else:
        raise AssertionError('reused the cached answer after changing header order')

# Rejection paths include stale selectors, conflicting captions, nested
# tables, empty guards and an attempted action with a table scope.
cases = [
    (dict(guard, html=changed_id, selector='#old tbody > tr'), 'no_match'),
    (dict(guard, html=other), 'no_match'),
    (dict(guard, html=stock + changed_id), 'ambiguous'),
    (dict(guard, html=stock.replace('Unit', 'Total')), 'table_identity_mismatch'),
    (dict(guard, html=stock.replace('$2', other)), 'table_identity_mismatch'),
    (dict(guard, html=stock.replace('<th>', '<th colspan="2">')), 'table_identity_mismatch'),
    (dict(guard, html=stock, tableHeaders=['Item']), 'table_identity_mismatch'),
    (dict(guard, html=stock, tableCaption=''), 'invalid_request'),
    (dict(guard, html=stock, tableHeaders=None), 'invalid_request'),
    (dict(guard, html=stock, tableHeaders=[]), 'invalid_request'),
    (dict(guard, html=stock, tableHeaders=[' ']), 'invalid_request'),
    (dict(op='click', target='button', revision=1, tableHeaders=columns), 'invalid_request'),
]
raw = subprocess.check_output([exe], text=True, input=''.join(json.dumps(r)+'\n' for r, _ in cases))
for (_, expected), result in zip(cases, map(json.loads, raw.splitlines()), strict=True):
    assert result.get('error') == expected, (expected, result)
print('PASS guarded caption extraction, changed headers, duplicate tables and invalid requests')
