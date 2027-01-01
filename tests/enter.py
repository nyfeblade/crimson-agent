"""Compare a combined edit to separate requests. Only synthetic offline pages."""
import json
import subprocess
import sys
from pathlib import Path

binary = Path(sys.argv[1]).resolve(strict=True)
sandbox = ['--offline-sandbox'] if sys.platform == 'darwin' else []
form = """<input id="q"><input id="other"><ol></ol><p>start</p>
<script>
const q=document.querySelector('#q'), log=document.querySelector('p');
q.addEventListener('input', () => { log.textContent='input'; EXTRA });
q.addEventListener('keydown', e => {
  log.textContent += '-'+e.key;
  const li=document.createElement('li');
  li.textContent=q.value;
  document.querySelector('ol').appendChild(li);
});
q.addEventListener('keyup', () => { log.textContent+='-up' });
</script>"""
start = dict(op='open', mode='live', html=form.replace('EXTRA', ''))
read = dict(op='text', selector='p')
edit = dict(op='fillAndEnter', target='#q', value='hello', revision=1, observe='p',
            selector='ol li', fields=[dict(name='title')], flat=True)


def session(*requests, mcp=False):
    cmd = [str(binary)] + (['mcp'] if mcp else []) + sandbox
    data = ''.join(json.dumps(q) + '\n' for q in requests)
    run = subprocess.run(cmd, input=data, text=True, capture_output=True, timeout=10, check=True)
    rows = list(map(json.loads, run.stdout.splitlines()))
    assert len(rows) == sum(not mcp or 'id' in q for q in requests), rows
    return rows


_, first, stale, second, log = session(start, edit, edit, dict(edit, value='two', revision=2), read)
assert first['revision'] == 2 and first['result'] == ['hello'], first
assert first['receipt']['changed'] and first['receipt']['action'] == 'fillAndEnter', first
assert stale['error'] == 'stale_revision' and second['result'] == ['hello', 'two'], (stale, second)
_, _, _, expected, trace = session(start, dict(op='fill', value='hello', target='#q', revision=1),
                                  dict(op='press', target='#q', value='Enter', revision=2),
                                  dict(op='extract', selector='ol li', fields=edit['fields'], flat=True), read)
assert trace['result'] == log['result'] == 'input-Enter-up', (trace, log)
assert first['result'] == expected['result']
for new in [dict(value=''), dict(revision=0), dict(fields=[{}]), dict(selector=''), dict(url='https://example.invalid/')]:
    _, rejected, unchanged = session(start, dict(edit, **new), read)
    assert 'error' in rejected and unchanged['result'] == 'start', (new, rejected, unchanged)
for kind in ['password', 'disabled', 'readonly']:
    attr = 'type="password"' if kind == 'password' else kind
    _, rejected, unchanged = session(dict(start, html=start['html'].replace('id="q"', 'id="q" '+attr)), edit, read)
    assert 'error' in rejected and unchanged['result'] == 'start', (kind, rejected, unchanged)
for extra in [
        "q.setAttribute('disabled','true')",
        "setTimeout(()=>{ q.value='other' }, 0)",
        "q.setAttribute('id','gone')",
        "q.setAttribute('type','password')"]:
    _, rejected, after = session(dict(start, html=form.replace('EXTRA', extra)), edit, read)
    assert 'error' in rejected and after['result'] == 'input', (extra, rejected, after)
    assert rejected['receipt']['phase'] == 'filled' and not rejected['receipt']['settled'], rejected

# An input handler can change the control without replacing it or its value.
text = '<input id="q">'
number = '<input id="q" type="number">'
textarea = '<textarea id="q"></textarea>'
for control, extra in [
        (text, "q.setAttribute('type','submit')"),
        (text, "q.type='checkbox'"),
        (text, "q.type='password'"),
        (text, "q.type='hidden'"),
        (text, "q.readOnly=true"),
        (number, "q.type='text'"),
        (textarea, "setTimeout(()=>{ q.readOnly=true }, 0)")]:
    page = dict(start, html=form.replace(text, control).replace('EXTRA', extra))
    _, rejected, after = session(page, dict(edit, value='12'), read)
    assert rejected.get('error') == 'target_changed' and after['result'] == 'input', (extra, rejected, after)
    assert rejected['receipt']['phase'] == 'filled' and not rejected['receipt']['settled'], rejected
for control, value, extra in [
        (text, 'foo', "q.type='TEXT'"),
        (number, '12.5', ''),
        (textarea, 'note', 'q.readOnly=true; q.readOnly=false')]:
    page = dict(start, html=form.replace(text, control).replace('EXTRA', extra))
    _, result, after = session(page, dict(edit, value=value), read)
    trace = 'input-up' if control == textarea else 'input-Enter-up'
    assert result.get('result') == [value] and after['result'] == trace, (control, result, after)

_, no_read, after = session(start, dict(edit, selector='#absent'), read)
assert no_read['error'] == 'no_match' and no_read['receipt']['action'] == 'fillAndEnter', no_read
assert after['result'] == 'input-Enter-up'
_, no_key = session(dict(start, html='<input id=q>'), edit)
assert no_key['error'] == 'key_not_handled', no_key


# A lone value write is already mirrored by the VM. Check that the next event
# sees it, that the default attribute survives, and that a later host edit
# observes the live value. Include a bound handle from an earlier turn.
for original, setup in [
    ('<input id="x" value="old">', 'const input = document.querySelector("#x");'),
    ('', 'const input = document.createElement("input"); input.id="x"; '
         'input.setAttribute("value", "old"); document.body.appendChild(input);'),
]:
    form_html = original + '<p></p><script>' + setup + """
    input.addEventListener('input', () => { input.value = 'normalized' });
    input.addEventListener('keydown', () => { input.value = 'changed' });
    input.addEventListener('keyup', () => {
        const x = document.querySelector('#x');
        document.querySelector('p').textContent = x.value + '/' + x.getAttribute('value');
    });
    </script>"""
    _, key, seen, normalized = session(
        dict(start, html=form_html), dict(op='press', target='#x', value='Enter', revision=1),
        read, dict(op='fill', target='#x', value='raw', revision=2))
    assert 'error' not in key and seen.get('result') == 'changed/old', (key, seen)
    assert normalized.get('error') == 'value_mismatch', normalized


# A changed HTML id must not retarget an existing handle. Shadow mutations
# still need to reach the document on the same turn as the value write.
for setup, event, target, observed, expected in [
    ("x.id='changed'", '', '#changed', "document.querySelector('#changed').value", 'new'),
    ("x.remove(); y.id='x'", '', '#x', "y.value+'/'+x.value", 'base/new'),
    ("const root=h.attachShadow({mode:'open'})", "root.innerHTML='<i>a</i>'",
     '#x', "x.value+'/'+root.innerHTML", 'new/<i>a</i>'),
]:
    markup = f"""<input id=x value=old><input id=y value=base><div id=h></div><p></p>
    <script>
    const x=document.querySelector('#x'), y=document.querySelector('#y'), h=document.querySelector('#h');
    {setup};
    const current=document.querySelector('{target}');
    current.addEventListener('keydown',()=>{{x.value='new';{event}}});
    current.addEventListener('keyup',()=>{{document.querySelector('p').textContent={observed}}});
    </script>"""
    _, key, seen = session(dict(start, html=markup), dict(op='press', target=target, value='Enter', revision=1), read)
    assert 'error' not in key and seen.get('result') == expected, (key, seen)


def call(i, req):
    return dict(jsonrpc='2.0', id=i, method='tools/call', params=dict(name='browse', arguments=req))


_, tools, _, reply = session(dict(jsonrpc='2.0', id=1, method='initialize', params={}),
                             dict(jsonrpc='2.0', method='notifications/initialized'),
                             dict(jsonrpc='2.0', id=2, method='tools/list', params={}),
                             call(3, start), call(4, edit), mcp=True)
assert 'fillAndEnter' in tools['result']['tools'][0]['inputSchema']['properties']['op']['enum']
assert json.loads(reply['result']['content'][0]['text'])['result'] == ['hello']
print('Combined Enter matches separate events and results, checks target changes, guards and MCP')
