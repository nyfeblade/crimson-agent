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


def send(*requests, mcp=False, visible=False, dom=False):
    args = (['mcp'] if mcp else []) + (['--visible'] if visible else ['--dom'] if dom else []) + sandbox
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
raw, shown, limited, empty = send(dict(links, visible=False), links,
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

# Both deadlines fall inside one frame. The nested callback is due at 66,
# before the final price at 79. A frame-rounded clock swaps their order.
updates = """setTimeout(()=>setTimeout(()=>p.textContent='$72',1),65);
setTimeout(()=>{p.textContent='$24';p.className='ready'},79)"""
offer = """<a id="p" href="#sale">$99</a>
<script>const p=document.getElementById("p");""" + updates + "</script>"
for wait in ('', '#p', '.ready'):
    for op in ('text', 'extract', 'links', 'markdown', 'snapshot', 'inspect', 'html'):
        req = dict(op=op, html=offer, wait=wait)
        if op in ('text', 'extract'):
            req.update(selector='#p', visible=True)
        if op == 'extract':
            req.update(fields=[dict(name='price')], flat=True)
        row, = send(req)
        assert row.get('settled') is not False and 'result' in row, (req, row)
        # Exclude literal prices in the inline script from the HTML check.
        content = str(row['result']).split('<script>')[0]
        assert '$24' in content and '$72' not in content and '$99' not in content, (op, row)

# The target already exists, but its listener is installed in a later task.
editor = """<button>Apply</button><p>$99</p><script>
const p=document.querySelector('p');
setTimeout(()=>document.querySelector('button').addEventListener('click',()=>{
""" + updates + """}),65)</script>"""
opened, clicked = send(dict(op='open', html=editor, wait='button'),
                       dict(op='click', revision=1, target='button', observe='p',
                            selector='p', wait='.ready'))
assert opened.get('settled') is not False and clicked.get('result') == '$24', (opened, clicked)
assert clicked['receipt']['settled'] and clicked['receipt']['changed'], clicked

# Timeout ticks do not make an animation frame available early.
frames = """<main></main><script>const p=document.querySelector('main');
const skip=requestAnimationFrame(()=>p.textContent+='cancelled');
requestAnimationFrame(t=>{p.textContent+='f'+t;requestAnimationFrame(u=>p.textContent+='n'+u)});
setTimeout(()=>p.textContent+='a',1);
setTimeout(()=>{cancelAnimationFrame(skip);p.textContent+='b'},8)</script>"""
trace, = send(dict(read, html=frames))
assert trace.get('result') == 'abf16n32' and trace.get('settled') is not False, trace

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
# Observe a matching selector on the final permitted timer tick. A later
# callback remains pending and cannot turn the timeout into a success.
edge, = send(dict(read, html=page.replace('200)', '1280)'), wait='.ready'))
assert edge.get('result') == '$24' and edge.get('settled') is not False, edge
late, = send(dict(read, html=page.replace('200)', '1281)'), wait='.ready'))
assert late.get('error') == 'not_ready' and late.get('pendingTimers') == 1, late

heartbeat = page.replace('<script>', '<script>setInterval(()=>{},10);').replace('200)', '450)')
weak, ready = send(dict(read, html=heartbeat, wait='#state'), dict(poll, wait='.ready'))
assert weak.get('settled') is False and weak['pendingTimers'] == 2, weak
assert ready.get('result') == '$24' and ready.get('settled') is False and ready['pendingTimers'] == 1, ready

fast = heartbeat.replace('{},10)', '{},1)')
limited, = send(dict(read, html=fast, wait='.ready'))
assert limited.get('error') == 'not_ready' and limited.get('settled') is False and limited['pendingTimers'] == 2, limited
finite = """<main></main><script>const p=document.querySelector('main'); let n=0;
const handle=setInterval(()=>{p.textContent+=String(++n);if(n==3)clearInterval(handle)},1);
setTimeout(()=>p.textContent+='!',4)</script>"""
precise, = send(dict(read, html=finite))
assert precise.get('result') == '123!' and precise.get('settled') is not False, precise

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

# A session-level policy must respect explicit overrides and leave actions alone.
price = dict(op='text', mode='static', html=html, selector='h1')
rows = dict(op='extract', selector='h1', fields=[dict(name='label')])
policies = [price, dict(price, visible=False), dict(price, readable=True), rows, links]
expected = send(dict(price, visible=True), policies[1], policies[2], dict(rows, visible=True), dict(links, visible=True))
assert send(*policies) == send(*policies, visible=True) == expected
assert send(price, dom=True) == send(policies[1])
assert invoke(['text', '-', '--selector', 'main'], '<main>a<b style="display:none">b</b>c</main>').stdout.strip() == 'ac'
assert invoke(['text', '-', '--dom', '--selector', 'main'], '<main>a<b style="display:none">b</b>c</main>').stdout.strip() == 'abc'
assert invoke(['text', '-', '--dom', '--visible'], html).returncode != 0
assert expected[0]['result'] == 'Now $24' and 'wrong' in expected[1]['result']
_, *calls = send(*rpc[:2], *[dict(jsonrpc='2.0', id=i, method='tools/call',
    params=dict(name='browse', arguments=q)) for i, q in enumerate(policies, 2)], mcp=True)
assert [json.loads(c['result']['content'][0]['text']) for c in calls] == expected
large = dict(price, html=html + ' ' * 140000)
assert send(large, visible=True) == send(dict(large, visible=True))

# A global can match now and still be scheduled to change.
later = """<p>Staged</p><script>window.app={ready:true};setTimeout(()=>{
window.app.ready=false;document.querySelector('p').className='done'},450)</script>"""
opened, checked, committed, stale = send(
    dict(op='open', html=later), dict(op='check', target='app.ready', revision=1),
    dict(op='wait', wait='.done'), dict(op='check', target='app.ready', revision=3))
assert checked.get('result') is True and checked.get('settled') is False and checked['pendingTimers'] == 1, checked
assert committed.get('result') and stale.get('error') == 'not_ready' and 'pendingTimers' not in stale, (committed, stale)

# Four ready turns are drained at open. The fifth invalidates the predicate
# before the check, including on the MCP path.
flip = """<p>yes</p><script>window.app={ready:true}; let n=0;
function next(){if (++n<5) setTimeout(next,0); else window.app.ready=false}
setTimeout(next,0)</script>"""
open_flip = dict(op='open', html=flip)
check = dict(op='check', target='app.ready', revision=1)
opened, checked = send(open_flip, check)
assert opened.get('pendingTimers') == 1 and checked.get('error') == 'not_ready', (opened, checked)
_, _, rpc_check = send(*rpc[:2], *[
    dict(jsonrpc='2.0', id=i, method='tools/call', params=dict(name='browse', arguments=q))
    for i, q in enumerate((open_flip, check), 2)], mcp=True)
assert json.loads(rpc_check['result']['content'][0]['text']).get('error') == 'not_ready', rpc_check

# A completed timer can still leave a missing linked sheet. A CSS read
# must compare the active sheets with those available before the callback.
late_css = """<main>$99</main><script>
setTimeout(()=>{document.head.innerHTML='<link rel="stylesheet" href="sale.css">'},5)
</script>"""
opts = ['text', '-', '--live', '--require-settled', '--selector', 'main']
blocked = invoke([*opts, '--visible'], late_css)
assert blocked.returncode == 2 and not blocked.stdout and 'stylesheet_unavailable' in blocked.stderr, blocked
guarded = invoke(opts, late_css)
assert guarded.returncode == 2 and not guarded.stdout and 'stylesheet_unavailable' in guarded.stderr, guarded
partial = invoke(['text', '-', '--live'], late_css)
assert partial.stdout.strip() == '$99' and 'stylesheet_unavailable' in partial.stderr, partial
normal = invoke([*opts, '--dom'], late_css)
assert normal.returncode == 0 and normal.stdout.strip() == '$99' and not normal.stderr, normal
ignored = invoke([*opts, '--visible'], late_css.replace('<link ', '<link disabled '))
assert ignored.returncode == 0 and ignored.stdout.strip() == '$99' and not ignored.stderr, ignored
warning = invoke(['markdown', '-', '--live'], late_css)
assert warning.returncode == 0 and '$99' in warning.stdout and 'stylesheet_unavailable' in warning.stderr, warning
blocked = invoke(['markdown', '-', '--live', '--require-settled'], late_css)
assert blocked.returncode == 2 and 'stylesheet_unavailable' in blocked.stderr and not blocked.stdout, blocked
project = dict(op='text', selector='main', visible=True)
late = dict(project, mode='live', html=late_css)
_, call = send(*rpc[:2], dict(jsonrpc='2.0', id=2, method='tools/call',
                              params=dict(name='browse', arguments=late)), mcp=True)
reply = json.loads(call['result']['content'][0]['text'])
assert reply['result'] == '$99' and reply.get('warning') == 'stylesheet_unavailable', reply

# Reusing the projected document after a click must also catch new sheets.
# Restoring the original set clears the warning, even on a repeated read.
toggle = """<button>Toggle</button><main>$99</main><script>
let added=false
document.querySelector('button').onclick=()=>{
  added=!added
  document.head.innerHTML=added?'<link rel="stylesheet" href="sale.css">':''
}
</script>"""
click = dict(op='click', target='button', revision=1)
initial, _, changed, cached, _, restored = send(dict(project, mode='live', html=toggle),
    click, project, project, dict(click, revision=2), project)
assert 'warning' not in initial and 'warning' not in restored and restored['result'] == '$99', (initial, restored)
assert changed.get('warning') == cached.get('warning') == 'stylesheet_unavailable', (changed, cached)

# Opt-in JSONL and MCP reads retain a usable revision and diagnostics
# without returning the provisional answer. A wait can reuse that page.
guard = dict(project, requireSettled=True)
offer = dict(guard, mode='live', html=pending['html'].replace('Initial', '$99'))
early, ready, cached = send(offer, dict(guard, revision=1, wait='.ready'), guard)
assert early['error'] == 'not_ready' and 'result' not in early and early['revision'] == 1, early
assert early['settled'] is False and early['pendingTimers'] == 1, early
assert ready['result'] == cached['result'] == '$24' and ready['revision'] == 2, (ready, cached)
other_reads = [dict(op='extract', selector='main', fields=[dict(name='price')]),
               *(dict(op=k) for k in ('links', 'html', 'markdown', 'inspect'))]
for withheld in send(*(dict(r, mode='live', html=offer['html'], requireSettled=True)
                       for r in other_reads)):
    assert withheld['error'] == 'not_ready' and 'result' not in withheld, withheld

# Explicit application readiness can outlast the last JS timer. A strict
# result must not leak via a repeated read, a broad row or another channel.
busy = '<main><b aria-busy="TRUE">Loading</b></main><aside>$18</aside>'
for req in [dict(guard, selector='b'), guard, *[dict(q, requireSettled=True) for q in other_reads]]:
    first, again = send(dict(req, html=busy), req)
    assert first == again and first.get('error') == 'not_ready' and 'result' not in first, (req, first, again)
inside = '<main aria-busy="true"><b>Loading</b></main><aside>$18</aside>'
permissive, withheld, unrelated = send(dict(project, html=inside), dict(guard, selector='b'),
                                       dict(guard, selector='aside'))
assert permissive['result'] == 'Loading' and withheld['error'] == 'not_ready', (permissive, withheld)
assert unrelated['result'] == '$18', unrelated
inactive, = send(dict(guard, html='<main>$24<template><i aria-busy=true>Busy</i></template></main>', mode='live'))
assert inactive['result'] == '$24', inactive
churn = inside + """<script>setTimeout(()=>{
 const main=document.querySelector('main')
 main.textContent='$24'
 main.setAttribute('aria-busy','false')
},450)</script>"""
held, resumed = send(dict(guard, html=churn, mode='live'), dict(guard, wait='main[aria-busy=false]'))
assert held['error'] == 'not_ready' and held['pendingTimers'] == 1 and 'result' not in held, held
assert resumed['result'] == '$24', resumed
blocked = invoke(['text', '-', '--selector', 'main', '--live', '--require-settled'], busy)
assert blocked.returncode == 2 and 'not_ready' in blocked.stderr and not blocked.stdout, blocked
_, withheld = send(*rpc[:2], dict(jsonrpc='2.0', id=2, method='tools/call',
                                  params=dict(name='browse', arguments=dict(guard, html=busy))), mcp=True)
assert withheld['result']['isError'] and json.loads(withheld['result']['content'][0]['text'])['error'] == 'not_ready'

# A permissive answer in the memo must never satisfy a guarded query.
raw, permissive, missing, again, plain = send(late, project, guard, guard,
                                             dict(guard, visible=False))
assert raw == permissive and raw['result'] == plain['result'] == '$99', (raw, permissive, plain)
assert missing == again and missing['error'] == missing['warning'] == 'stylesheet_unavailable', missing
assert 'result' not in missing and missing['verified'] is False, missing
requests = [offer, dict(guard, wait='.ready'), dict(late, requireSettled=True)]
_, schema, *calls = send(*rpc[:2], dict(jsonrpc='2.0', id=2, method='tools/list'), *[
    dict(jsonrpc='2.0', id=i, method='tools/call', params=dict(name='browse', arguments=q))
    for i, q in enumerate(requests, 3)], mcp=True)
assert schema['result']['tools'][0]['inputSchema']['properties']['requireSettled']['type'] == 'boolean'
assert [r['result']['isError'] for r in calls] == [True, False, True], calls
answers = [json.loads(r['result']['content'][0]['text']) for r in calls]
assert answers == [early, ready, dict(missing, revision=3)], answers

# A guarded action is rejected before dispatch, even when it asks for readback.
open_button = dict(op='open', mode='live', html=toggle)
blocked = dict(op='click', target='button', revision=1, requireSettled=True)
_, rejected, unchanged = send(open_button, blocked, dict(guard, revision=1))
assert rejected['error'] == 'invalid_request' and 'receipt' not in rejected, rejected
assert unchanged['result'] == '$99' and unchanged['revision'] == 1, unchanged
for r in send(dict(op='branch', requireSettled=True), dict(op='reset', requireSettled=True),
              dict(offer, requireSettled='true'), dict(offer, requireSettled=None)):
    assert 'error' in r and 'result' not in r, r

# Imports are not fetched. Evaluate the stylesheet and import media queries
# at the current viewport, including on a later read of the same document.
imports = """<style media="screen">/* sale */@IMPORT url('sale.css') layer(prices)
screen and (min-width:800px);</style><main>$99</main>"""
small, large, blocked, restored = send(
    dict(guard, mode='static', html=imports, width=600), dict(project, width=900),
    dict(guard, width=900), dict(guard, width=600))
assert small == restored and small['result'] == '$99' and 'warning' not in small, small
assert large['result'] == '$99' and large['warning'] == 'stylesheet_unavailable', large
assert 'result' not in blocked and blocked['error'] == large['warning'], blocked
cli = invoke(['text', '-', '--visible', '--selector', 'main'], imports)
assert cli.returncode == 2 and not cli.stdout and 'stylesheet_unavailable' in cli.stderr, cli
for css in ['/* @import "unused.css"; */', '@import "unused.css" print;',
            'b{color:red}@import "too-late.css";', 'p:before{content:"@import"}']:
    clean, = send(dict(guard, html='<style>'+css+'</style><main>$24</main>'))
    assert clean['result'] == '$24' and 'warning' not in clean, clean

# Timer mutations, inert templates and noscript need the same eligibility
# check for missing dependencies as for projected text.
change = """<main>$99</main><script>setTimeout(()=>{
  document.head.innerHTML='<style>@import "sale.css";</style>'
},5)</script>"""
inert = '<template><style>@import "x.css";</style></template>'
fallback_price = inert+'<noscript><style>@import "fallback.css";</style></noscript><main>$99</main>'
live, static, interactive = send(dict(guard, mode='live', html=change),
    dict(op='inspect', mode='static', html=fallback_price, requireSettled=True),
    dict(op='inspect', mode='live', html=fallback_price, requireSettled=True))
assert live['error'] == static['error'] == 'stylesheet_unavailable', (live, static)
assert 'result' in interactive and 'warning' not in interactive, interactive

# A check must not re-read a getter with side effects, or rely on page JSON
# serialization to compare the result.
getter = """<p>unread</p><script>let n=0;
window.app={get ready(){ ++n; setTimeout(()=>document.querySelector('p').textContent=String(n),0); return true }}
</script>"""
_, checked, count = send(dict(op='open', html=getter), check, dict(op='text', selector='p'))
assert checked.get('error') == 'not_ready' and count.get('result') == '1', (checked, count)
fake = "<script>window.app={ready:false}; JSON.stringify=()=> 'true'</script>"
_, checked = send(dict(op='open', html=fake), check)
assert checked.get('error') == 'not_ready', checked

# JS drains jobs before returning to the host, after sampling the getter.
for schedule in ('Promise.resolve().then', 'queueMicrotask'):
    jobs = """<p>unread</p><script>let reads=0, flag=true;
    window.app={get ready(){ ++reads;
      SCHEDULE(()=>{flag=false;document.querySelector('p').textContent=String(reads)});
      return flag
    }}</script>""".replace('SCHEDULE', schedule)
    _, checked, count = send(dict(op='open', html=jobs), check, dict(op='text', selector='p'))
    assert checked.get('error') == 'not_ready' and count.get('result') == '1', (schedule, checked, count)

# A scheduler can keep a zero-delay callback pending indefinitely. The
# observed value is provisional. A missing or false predicate still fails.
polling = """<script>let ticket;
function poll(){ticket=setTimeout(poll,0)}poll();
window.app={get ready(){return true},name:'list',busy:false,
 get replace(){clearTimeout(ticket);setTimeout(()=>window.changed=true,0);return true}}
</script>"""
_, observed, exact, negative, replaced = send(
    dict(op='open', html=polling), check,
    dict(op='check', revision=2, target='app.name', value='list'),
    dict(op='check', revision=3, target='app.busy'),
    dict(op='check', revision=4, target='app.replace'))
for row in (observed, exact):
    assert row.get('result') is True and row.get('settled') is False and row.get('pendingTimers') == 1, row
assert negative.get('error') == 'not_ready' and negative.get('settled') is False, negative
assert replaced.get('error') == 'not_ready', replaced

# An interrupted callback must not appear as successful extraction. A
# subsequent command must not drain jobs belonging to that failed turn.
exhaust = """queueMicrotask(() => document.querySelector('p').textContent = 'late');
for(let i=0; i<1000000; i++) {}"""
for body in [exhaust, "setTimeout(()=>{" + exhaust + "},0)",
             "Promise.resolve().then(()=>{" + exhaust + "})"]:
    partial, stale = send(dict(op='text', mode='live', selector='p',
                               html='<p>partial</p><script>' + body + '</script>'),
                          dict(op='text', selector='p'))
    assert partial.get('error') == 'script_limit' and 'result' not in partial, partial
    assert stale.get('error') == 'no_document', stale
exhaust_getter = '<p>partial</p><script>window.app={ get ready(){' + exhaust + '; return true}}</script>'
_, interrupted, stale = send(dict(op='open', html=exhaust_getter), check, dict(op='text', selector='p'))
assert interrupted.get('error') == 'script_limit' and stale.get('error') == 'no_document', (interrupted, stale)

# Listener errors take priority over a simultaneous action refusal (e.g.
# an intercepted navigation or a listener changing its own input value).
for tag, event, action in [
    ('<a href="/next" id="t">Go</a>', 'click', dict(op='click')),
    ('<input id="t">', 'input', dict(op='fill', value='edit')),
]:
    page = tag + """<script>
    document.getElementById('t').addEventListener('EVENT', function(){
        this.value = 'changed';
        while (true) {}
    })</script>""".replace('EVENT', event)
    _, failed, stale = send(dict(op='open', mode='live', html=page),
                            dict(action, revision=1, target='#t'), dict(op='text', selector='#t'))
    assert failed.get('error') == 'script_limit' and stale.get('error') == 'no_document', (failed, stale)

# The action must not look successful if its callback was silently truncated.
handler = """<button id="run">Waiting</button><script>
const button = document.querySelector('#run');
function descend(n) {
  if (n > 0) return descend(n - 1);
  button.textContent = 'Done';
}
button.addEventListener('click', () => descend(256));
</script>"""
click = dict(op='click', revision=1, target='#run', selector='#run', observe='#run')
_, failed, stale = send(dict(op='open', mode='live', html=handler), click, dict(op='text', selector='#run'))
assert failed.get('error') == 'script_error' and 'result' not in failed, failed
assert stale.get('error') == 'no_document', stale
_, done = send(dict(op='open', mode='live', html=handler.replace('descend(256)', 'descend(8)')), click)
assert done.get('result') == 'Done' and done['receipt']['changed'], done

# A child frame that exceeded its budget cannot certify the parent.
framed = '<p>Ready</p><iframe srcdoc="<script>while(true){}</script>"></iframe>'
failed, stale = send(dict(op='text', selector='p', mode='live', html=framed), dict(op='text',selector='p'))
assert failed.get('error') == 'script_limit' and 'result' not in failed, failed
assert stale.get('error') == 'no_document', stale
ok, = send(dict(op='text', selector='p', mode='live', html=framed.replace('while(true){}', '1+1')))
assert ok.get('result') == 'Ready', ok

module = '<p>partial</p><script type="module">while (true) {}</script>'
cli = invoke(['text', '-', '--live', '--selector', 'p'], module)
assert cli.returncode == 2 and not cli.stdout and 'script_limit' in cli.stderr, cli
request = dict(op='text', mode='live', selector='p', html=module)
_, failed = send(*rpc[:2], dict(jsonrpc='2.0', id=2, method='tools/call',
                                 params=dict(name='browse', arguments=request)), mcp=True)
assert failed['result']['isError'] and json.loads(failed['result']['content'][0]['text'])['error'] == 'script_limit'

# A protocol client cannot read an interrupted page, even when a partial
# assignment was observable before the interruption.
for interrupted in ('while (true) {}', 'setTimeout(() => {while (true) {}}, 0)'):
    script = 'window.partial = 1; ' + interrupted
    def wd(route, **body):
        return dict(sid='s', path='/session' + ('/s' + route if route else ''), method='POST', body=body)

    wd_calls = [wd(''), wd('/execute/sync', script=script), wd('/execute/sync', script='return window.partial')]
    reply = invoke(['--webdriver'], ''.join(json.dumps(q) + '\n' for q in wd_calls))
    _, failure, stale = [json.loads(row.split(' ', 1)[1])['value'] for row in reply.stdout.splitlines()]
    assert failure['message'] == 'script_limit' and stale['message'] == 'no live document', reply
    cd_calls = [dict(id=1, method='Target.createTarget', params=dict(url='about:blank')),
                dict(id=2, method='Runtime.evaluate', params=dict(expression='(()=>{' + script + '})()')),
                dict(id=3, method='Runtime.evaluate', params=dict(expression='window.partial'))]
    reply = invoke(['--cdp'], ''.join(json.dumps(q) + '\n' for q in cd_calls))
    errors = [r['error']['message'] for r in map(json.loads, reply.stdout.splitlines()) if 'error' in r]
    assert errors == ['script_limit', 'no live document'], reply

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

# Chromium innerText falls back to DOM text on a directly selected hidden
# target. A guarded agent read must never present that value as visible.
shelf = """<main><div hidden><s data-price="98">$98</s></div><b>$24</b></main>"""
exact_price = dict(op='text', selector='s', visible=True, requireSettled=True)
as_rows = dict(op='extract', selector='main', visible=True, requireSettled=True)
fallback, withheld, nested, attr, missing, shown = send(
    dict(exact_price, mode='static', html=shelf, requireSettled=False), exact_price,
    dict(as_rows, fields=[dict(name='price', selector='s')]),
    dict(as_rows, fields=[dict(name='price', selector='s', attr='data-price')]),
    dict(as_rows, fields=[dict(name='price', selector='del')]),
    dict(exact_price, selector='main'))
assert fallback['result'] == '$98' and fallback['verified'] is False, fallback
for response in (withheld, nested, attr):
    assert response.get('error') == 'target_hidden' and 'result' not in response, response
assert missing['result'] == [{'price': None}] and shown['result'] == '$24'
hidden_cli = invoke(['text', '-', '--live', '--visible', '--selector', 's', '--require-settled'], shelf)
assert hidden_cli.returncode == 2 and not hidden_cli.stdout and 'target_hidden' in hidden_cli.stderr, hidden_cli
anchors = '<a href="#old" hidden>old</a><a href="#ok">current</a><a href="#ok">copy</a>'
pruned, = send(dict(op='links', html=anchors, mode='static', visible=True, requireSettled=True, limit=2))
assert [item['text'] for item in pruned['result']] == ['current', 'copy'], pruned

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
# CLI waits use the same predicate as JSONL. A selector alone must not
# authorize executing scripts or change static extraction semantics.
delayed = '<a id="p" href="#sale">$99</a><script>setTimeout(()=>{const p=document.getElementById("p");p.textContent="$24";p.className="ready"},450)</script>'
static = invoke(['text', '-', '--selector', '#p'], delayed)
assert static.returncode == 0 and static.stdout.strip() == '$99', static
for op in ('text', 'markdown', 'html', 'links', 'extract'):
    opts = ['--selector', '#p'] if op in ('text', 'extract') else []
    res = invoke([op, '-', '--live', '--wait', '.ready', *opts], delayed)
    before_script = res.stdout.split('<script>')[0]
    assert res.returncode == 0 and '$24' in before_script and '$99' not in before_script and not res.stderr, (op, res)
    strict = invoke([op, '-', '--require-settled', '--live', '--wait', '.ready', *opts], delayed)
    assert strict.returncode == 0 and strict.stdout == res.stdout and not strict.stderr, (op, strict)
    # An existing selector alone cannot rule out a later price change.
    early = invoke([op, '-', '--live', '--wait', '#p', '--require-settled', *opts], delayed)
    assert early.returncode == 2 and 'not_ready' in early.stderr and not early.stdout, (op, early)
    absent = invoke([op, '-', '--live', '--wait', '.missing', *opts], delayed)
    assert absent.returncode == 2 and 'not_ready' in absent.stderr and not absent.stdout, (op, absent)
    denied = invoke([op, '-', '--wait', '.ready', *opts], delayed)
    assert denied.returncode == 2 and 'requires --live' in denied.stderr and not denied.stdout, (op, denied)
for opts in [['--live','--wait'], ['--live','--wait',' '], ['--live','--wait','x'*513],
             ['--live','--wait','.ready','--wait','#p'], ['--live','--static','--wait','.ready']]:
    rejected = invoke(['text', '-', *opts], delayed)
    assert rejected.returncode == 2 and not rejected.stdout, (opts, rejected)
# Even a matching price can be provisional on a page with a repeating timer.
opts = ['text', '-', '--live', '--selector', 'main', '--wait', '.ready']
normal = invoke(opts, heartbeat)
assert normal.returncode == 0 and normal.stdout.strip() == '$24' and 'pending timers' in normal.stderr, normal
blocked = invoke([*opts, '--require-settled'], heartbeat)
assert blocked.returncode == 2 and 'not_ready' in blocked.stderr and not blocked.stdout, blocked
blocked = invoke(['text', '-', '--live', '--require-settled', '--selector', '#p'], delayed)
assert blocked.returncode == 2 and 'not_ready' in blocked.stderr and not blocked.stdout, blocked
for opts in (['text', '-'], ['screenshot', '-', '--live'], ['pdf', '-']):
    rejected = invoke([*opts, '--require-settled'], delayed)
    assert rejected.returncode == 2 and '--require-settled' in rejected.stderr and not rejected.stdout, rejected
print('readiness, Markdown, strict fields, receipts and explicit clearing passed')
