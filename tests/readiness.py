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
# CSS-aware labels preserve every anchor, including non-HTTP destinations,
# repeated URLs, inline word boundaries and hidden containers.
cards = """<style>.off{display:none}.price{display:flex}</style>
<a href="/a"><b>Part</b>ner<span class="price"><span>$5</span><s>$8</s></span></a>
<a href="/a"><span class="off">Count</span>2</a>
<a href="mailto:help@example.org"><span hidden>Contact</span></a>
<nav hidden><a href="#extra"><span hidden>Extra</span>3</a></nav>"""
links = dict(op='links', base='https://example.org/', html=cards)
raw, shown, limited, empty = send(links, dict(links, visible=True),
                                 dict(links, visible=True, limit=3),
                                 dict(links, visible=True, html='<a>No href</a>'))
assert [i['text'] for i in raw['result']] == ['Partner$5$8', 'Count2', 'Contact', 'Extra3'], raw
assert [i['text'] for i in shown['result']] == ['Partner $5 $8', '2', '', 'Extra3'], shown
assert len(raw['result']) == 4 and [i['href'] for i in raw['result']] == [i['href'] for i in shown['result']]
assert shown['verified'] is False and shown['visibility'] == 'css_projection', shown
assert limited['error'] == 'row_limit' and empty['result'] == []
cli_links = invoke(['links', '-', '--visible'], cards)
cli_links.check_returncode()
assert [i['text'] for i in json.loads(cli_links.stdout)] == ['Partner $5 $8', '2', '', 'Extra3']

# Reuse the document with no mode hint. The active tab controls whether
# fallback markup and its CSS participate in projected reads.
fallback = """<!doctype html><head><title>Omit</title>
<noscript><style>.scripted{display:none}</style></noscript></head>
<body><main><p class="scripted">Interactive</p>
<noscript><p>Alternative<span hidden> wrong</span></p></noscript></main></body>"""
for mode, expected in [('static', 'Alternative'), ('live', 'Interactive')]:
    first, rows, md_result, reuse = send(
        dict(op='text', html=fallback, mode=mode, selector='html', visible=True),
        dict(op='extract', selector='main', fields=[dict(name='label')], flat=True, visible=True),
        dict(op='markdown'),
        dict(op='text', selector='body', mode='static' if mode == 'live' else 'live', visible=True))
    assert first['result'] == reuse['result'] == expected, (first, reuse)
    assert rows['result'] == [expected] and md_result['result'].strip() == expected, (rows, md_result)
    assert all(x['verified'] is False for x in (first, rows, md_result, reuse))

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
