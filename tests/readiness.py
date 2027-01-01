"""Exercise launch-critical reads and edits with synthetic documents only."""
import json
from pathlib import Path
import subprocess
import sys


binary = Path(sys.argv[1]).resolve(strict=True)
sandbox = ['--offline-sandbox'] if sys.platform == 'darwin' else []


def invoke(args, data):
    return subprocess.run([str(binary), *args], input=data, text=True,
                          capture_output=True, timeout=10)


def send(*requests, mcp=False):
    args = (['mcp'] if mcp else []) + sandbox
    call = invoke(args, ''.join(json.dumps(q) + '\n' for q in requests))
    call.check_returncode()
    return [json.loads(line) for line in call.stdout.splitlines()]


html = """<style>.old{display:none}</style><main>
<h1>Now <span hidden>wrong</span>$24</h1>
<a href="/sale"><span class="old">wrong</span>Sale</a>
<pre><code>literal<b style="display:none">wrong</b></code></pre>
<div style="visibility:hidden">wrong<b style="visibility:visible">shown</b></div>
<table><tr hidden><td>wrong</td></tr><tr><td>Size<span hidden>wrong</span></td></tr></table>
<details><summary>More</summary>wrong</details></main>"""
md = invoke(['markdown', '-'], html)
assert md.returncode == 0 and 'wrong' not in md.stdout, md
for expected in ('# Now $24', '[Sale](/sale)', 'literal', 'shown', '| Size |', 'More'):
    assert expected in md.stdout, md

for op in ('markdown', 'text'):
    empty = invoke([op, '-', '--live'], '<main></main>')
    assert empty.returncode and 'empty_result' in empty.stderr and not empty.stdout, empty
    request = dict(op=op, html='<main></main>', mode='live', selector='main')
    record, = send(request)
    assert record.get('empty') and record['result'] == '', record

page = """<main id="state">Initial</main><script>
setTimeout(()=>{const el=document.querySelector('main');el.textContent='$24';el.className='ready'},200)
</script>"""
read = dict(op='text', mode='live', selector='main', html=page)
for wait in ('', '#state', '.ready'):
    result, = send(dict(read, wait=wait))
    assert result.get('result') == '$24', result

# Later and recurring work stays visible to callers. A second read must not
# reuse the cached result of a request with work still pending.
pending = dict(read, html=page.replace('200)', '950)'))
first, second, done = send(pending, dict(op='text', selector='main'),
                           dict(op='text', selector='main', wait='.ready'))
for result in (first, second):
    assert result.get('settled') is False and result['pendingTimers'] == 1, result
assert done.get('result') == '$24' and done['revision'] == 2, done
repeat = '<main>0</main><script>let n=0;setInterval(()=>document.querySelector("main").textContent=String(++n),10)</script>'
poll = dict(op='text', selector='main')
a, b, c = send(dict(read, html=repeat), poll, poll)
assert all(r.get('settled') is False for r in (a, b, c)), (a, b, c)
assert 0 < int(a['result']) < int(b['result']) < int(c['result']) <= 12, (a, b, c)

bad = [dict(read, visble=True), dict(op='extract', html=html, selector='main',
                                    fields=[dict(name='price', atribute='content')])]
for result in send(*bad):
    assert 'error' in result, result
rpc = [dict(jsonrpc='2.0', id=1, method='initialize', params={}),
       dict(jsonrpc='2.0', method='notifications/initialized')]
for i, q in enumerate([*bad, read], 2):
    rpc.append(dict(jsonrpc='2.0', id=i, method='tools/call',
                    params=dict(name='browse', arguments=q)))
init, bad_read, bad_field, good = send(*rpc, mcp=True)
for result in (bad_read, bad_field):
    assert result['error']['code'] == -32602, result
assert json.loads(good['result']['content'][0]['text'])['result'] == '$24', good

# Waiting cannot remove a hidden stale price. Reading only visible text
# cannot tell us when the app has replaced a placeholder. Check both.
price = """<main><s hidden>$98</s><b id="current">Loading</b></main>"""
script = """<script>setTimeout(()=>{
 const p=document.querySelector('#current')
 p.textContent='$24'
 p.className='ready'
},900)</script>"""
broad = dict(op='text', mode='live', selector='main', visible=True)
exact = dict(op='text', mode='live', selector='#current.ready', wait='#current.ready')
early, ready, direct, missing = send(
    dict(broad, html=price + script), dict(broad, wait='#current.ready'),
    dict(exact, html=price + script), dict(exact, html=price))
assert early.get('settled') is False and early.get('pendingTimers') == 1, early
assert early.get('result') == 'Loading', early
for response in (ready, direct):
    assert response.get('result') == '$24' and 'error' not in response, response
assert missing.get('error') == 'not_ready' and 'result' not in missing, missing

# A focus change does not demonstrate that an observed action succeeded.
start = dict(op='open', mode='live', html='<button>Click</button><p>Same</p>')
_, click = send(start, dict(op='click', revision=1, target='button', observe='p'))
receipt = click['receipt']
assert receipt['changed'] is False and receipt['before'] == receipt['after'], click
assert 'domRevisionChanged' in receipt and 'domChanged' not in receipt, click

for control in ('<input value="old">', '<input type="number" value="5">', '<textarea>old</textarea>'):
    page = control + """<p>before</p><script>
    document.querySelector('input,textarea').addEventListener('input',e=>{
      document.querySelector('p').textContent='after='+e.target.value
    })</script>"""
    fill = dict(op='fill', target='input,textarea', selector='p', revision=1)
    _, missing, cleared, stale = send(dict(start, html=page), fill,
                                      dict(fill, value=''), dict(fill, value='again'))
    assert missing.get('error') == 'invalid_request', missing
    assert cleared.get('result') == 'after=', (control, cleared)
    assert stale.get('error') == 'stale_revision', stale
print('readiness, Markdown, strict fields, receipts and explicit clearing passed')
