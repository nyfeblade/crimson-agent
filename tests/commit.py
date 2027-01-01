"""Offline outcome checks for JSONL and MCP, including uncertain partial effects."""
import json
from pathlib import Path
import subprocess
import sys

binary = Path(sys.argv[1]).resolve(strict=True)


def session(*requests, mcp=False):
    cmd = [str(binary)]
    if mcp:
        cmd.append('mcp')
    if sys.platform == 'darwin':
        cmd.append('--offline-sandbox')
    wire = ''.join(json.dumps(req) + '\n' for req in requests)
    result = subprocess.run(cmd, input=wire, text=True, capture_output=True, check=True, timeout=10)
    replies = [json.loads(line) for line in result.stdout.splitlines()]
    assert len(replies) == sum(not mcp or 'id' in req for req in requests), replies
    return replies


editor = '<input id="q">'
append = "add(q.value)"
expect = dict(selector='ol > li', change='appendExactlyOne', text='Buy milk')
commit = dict(op='commit', intent='addItem', target='#q', value='Buy milk', revision=1, expect=expect)
trace = dict(op='text', selector='p')


def page(on_input='', on_key=append, control=editor, rows='', setup=''):
    return dict(op='open', mode='live', html=f"""
    {control}<ol>{rows}</ol><p>start</p><form id=f></form>
    <script>
    const q = document.querySelector('#q'), output = document.querySelector('ol');
    const log = document.querySelector('p');
    function add(value) {{
        const li = document.createElement('li');
        li.textContent = value;
        output.appendChild(li);
    }}
    q.addEventListener('input', () => {{log.textContent += '-input'; {on_input}}});
    q.addEventListener('keydown', e => {{log.textContent += '-' + e.key; {on_key}}});
    q.addEventListener('keyup', e => {{log.textContent += '-up'}});
    {setup}
    </script>""")


def verify(reply, route, before=0, where='appended'):
    assert reply['result'] is True and 'error' not in reply, reply
    receipt = reply['receipt']
    assert receipt['route'] == route and receipt['phase'] == 'verified', receipt
    assert receipt['delivered'] and receipt['effectObserved'] and receipt['settled'], receipt
    assert receipt['beforeCount'] == before and receipt['afterCount'] == before + 1, receipt
    assert receipt['previousItemsUnchanged'] and receipt[where] == 'Buy milk', receipt
    assert receipt['remoteConfirmation'] is None and not receipt['pending'], receipt


_, inspected = session(page(), dict(op='inspect'))
ref = inspected['result']['controls'][0]['ref']
_, reply, _, stale = session(page(), dict(commit, target=ref), page(), dict(commit, target=ref, revision=3))
verify(reply, 'enter')
assert stale['error'] == 'target_missing_or_ambiguous', stale
_, reply = session(dict(page(), mode='static'), commit)
assert reply['error'] == 'live_required', reply

# Two same labels are two observed additions. A stale retry cannot add another.
_, first, stale, second, seen = session(page(), commit, commit, dict(commit, revision=2), trace)
verify(first, 'enter')
verify(second, 'enter', before=1)
assert first['revision'] == 2 and stale['error'] == 'stale_revision', (first, stale)
assert seen['result'] == 'start-input-Enter-up-input-Enter-up', seen

for handler in (append, append + "; q.value = ''", "setTimeout(()=>add('Buy  milk'), 48)"):
    _, reply, seen = session(page(handler), commit, trace)
    verify(reply, 'input')
    assert seen['result'] == 'start-input', seen

_, reply, seen = session(page(), dict(commit, intent='fillOnly'), trace)
assert reply['error'] == 'effect_not_observed' and seen['result'] == 'start-input', (reply, seen)
_, reply = session(page(append), dict(commit, intent='fillOnly'))
verify(reply, 'input')

prepend = "output.innerHTML = '<li>Buy milk</li><li>first</li>'"
_, reply = session(page(prepend, rows='<li>first</li>'),
                   dict(commit, expect=dict(expect, change='prependExactlyOne')))
verify(reply, 'input', before=1, where='prepended')

for handler in ("add('wrong')", append + '; ' + append, prepend, "output.innerHTML = ''",
                "output.innerHTML = '<li>wrong</li><li>Buy milk</li>'"):
    _, reply, seen = session(page(handler, rows='<li>first</li>'), commit, trace)
    assert reply['error'] == 'unexpected_change' and 'result' not in reply, (handler, reply)
    assert not reply['receipt']['effectObserved'] and seen['result'] == 'start-input', (handler, reply, seen)

for change in ("q.value='other'", "q.id='moved'", "q.readOnly=true", "q.type='password'",
               "q.setAttribute('form','f')", "q.disabled=true", "q.remove()"):
    _, reply, seen = session(page(change), commit, trace)
    assert 'error' in reply and seen['result'] == 'start-input', (change, reply, seen)

for control in ('<form>' + editor + '</form>', '<input id=q form=f>', '<input id=q list=xs>',
                '<textarea id=q></textarea>', '<input id=q readonly>', '<input id=q disabled>',
                '<input id=q hidden>', '<input id=q type=password>', editor + editor):
    _, reply, seen = session(page(control=control), commit, trace)
    assert 'error' in reply and seen['result'] == 'start', (control, reply, seen)

for bad in (dict(intent='send'), dict(revision=0), dict(value=' '), dict(expect=None),
            dict(expect=dict(expect, selector='ol >')), dict(expect=dict(expect, change='anything')),
            dict(expect=dict(expect, text='')), dict(observe='p'), dict(op='fill')):
    _, reply, seen = session(page(), dict(commit, **bad), trace)
    assert 'error' in reply and seen['result'] == 'start', (bad, reply, seen)

for handler in ("setTimeout(()=>add('Buy milk'), 10000)", "output.setAttribute('aria-busy','true')"):
    _, reply, seen = session(page(handler), commit, trace)
    assert reply['error'] == 'not_ready' and reply['receipt']['pending'], reply
    assert not reply['receipt']['settled'] and seen['result'] == 'start-input', seen

# Even when no effect is observed, do not retry or fall back to another control.
_, reply, seen = session(page(on_key='e.preventDefault()'), commit, trace)
assert reply['error'] == 'effect_not_observed' and seen['result'] == 'start-input-Enter-up', (reply, seen)
assert reply['receipt']['defaultPrevented'], reply
_, reply = session(page(on_key='e.preventDefault();' + append), commit)
verify(reply, 'enter')
assert reply['receipt']['defaultPrevented'], reply

# A field that acquires a form in a listener must not trigger its submit
# handler. Even a correct-looking DOM change cannot turn denial into success.
_, reply, seen = session(
    page(on_key="q.setAttribute('form','f');" + append,
         setup="document.querySelector('form').addEventListener('submit',()=>log.textContent+='-submit')"),
    commit, trace)
assert reply['error'] == 'action_denied' and reply['receipt']['actionDenied'], reply
assert reply['receipt']['delivered'] and not reply['receipt']['effectObserved'], reply
assert seen['result'] == 'start-input-Enter-up', seen

_, reply, seen = session(page(on_key="q.type='submit';" + append,
                              setup="q.addEventListener('click',()=>log.textContent+='-click')"),
                         commit, trace)
assert reply['error'] == 'action_denied' and seen['result'] == 'start-input-Enter-up', (reply, seen)

# A timer must not evade ordinary POST permissions, even after local success.
_, reply, cleared = session(
    page(append + ";setTimeout(()=>fetch('https://example.invalid/test',{method:'POST',body:'x'}),32)"),
    commit, trace)
assert reply['error'] == 'post_denied' and reply['receipt']['actionDenied'], reply
assert not reply['receipt']['effectObserved'] and cleared['error'] == 'no_document', (reply, cleared)

for operation in ('press', 'fillAndEnter'):
    _, reply, seen = session(
        page(control='<form action="https://example.invalid/send">' + editor + '</form>'),
        dict(op=operation, revision=1, target='#q', value='Enter' if operation == 'press' else 'hello'),
        trace)
    assert reply['error'] == 'action_denied' and reply['receipt']['actionDenied'], reply
    assert reply['receipt']['domRevisionChanged'] and seen['result'].endswith('-Enter-up'), (reply, seen)

_, reply, cleared = session(page(append + ";throw new Error('partial')"), commit, trace)
assert reply['error'] == 'script_error' and not reply['receipt']['effectObserved'], reply
assert cleared['error'] == 'no_document', cleared


def call(i, req):
    return dict(jsonrpc='2.0', id=i, method='tools/call', params=dict(name='browse', arguments=req))


_, tools, _, success, failed = session(dict(jsonrpc='2.0', id=1, method='initialize', params={}),
                                      dict(jsonrpc='2.0', method='notifications/initialized'),
                                      dict(jsonrpc='2.0', id=2, method='tools/list', params={}),
                                      call(3, page()), call(4, commit), call(5, commit), mcp=True)
props = tools['result']['tools'][0]['inputSchema']['properties']
assert 'commit' in props['op']['enum'] and 'expect' in props and 'intent' in props
verify(json.loads(success['result']['content'][0]['text']), 'enter')
assert failed['result']['isError']
print('Commit verifies ordered DOM additions, rejects partial effects and never retries')
