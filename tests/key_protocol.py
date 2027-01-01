"""Offline key sequences on the same document model through both transports."""
import json
import subprocess
import sys
from urllib.parse import quote

html = """<form><input id=q><button id=b>Save</button></form><p>-</p>
<script>
const q=document.querySelector('#q'), log=document.querySelector('p');
q.addEventListener('keydown', e=>{if(e.composed) log.textContent+='D'});
q.addEventListener('keypress', e=>{if(e.charCode===13) log.textContent+='P'});
document.querySelector('form').addEventListener('submit', e=>{
  e.preventDefault(); log.textContent+='S'+e.submitter.id
});
q.addEventListener('keyup', e=>{log.textContent+='U'});
</script>"""
url = 'data:text/html,' + quote(html)
read = "document.querySelector('p').textContent"


def send(protocol, *messages):
    proc = subprocess.run([sys.argv[1], protocol], text=True, timeout=10, check=True,
                          input=''.join(json.dumps(m) + '\n' for m in messages), capture_output=True)
    return proc.stdout.splitlines()


def wd(route='', **body):
    return dict(sid='s', path='/session' + ('/s' + route if route else ''), method='POST', body=body)


def webdriver(url, text, target='#q'):
    lines = send('--webdriver', wd(), wd('/url', url=url), wd('/element', using='css selector', value=target),
                 wd('/element/e2-0/value', text=text), wd('/execute/sync', script='return ' + read))
    results = [json.loads(row.split(' ', 1)[1])['value'] for row in lines]
    assert 'e2-0' in results[2].values(), results
    return results[3:]


for key in ['\ue006', '\ue007']:
    result = webdriver(url, 'tea' + key)
    assert result == [None, '-DPSbU'], result
    result = webdriver(url, key, '#b')
    assert result == [None, '-Sb'], result
    failure, trace = webdriver(url, key + 'more')
    assert failure['error'] == 'invalid argument' and trace == '-', (failure, trace)
    denied = 'data:text/html,' + quote(html.replace('e.preventDefault();', ''))
    failure, trace = webdriver(denied, key)
    assert failure['error'] == 'unsupported operation' and trace == '-DPSbU', (failure, trace)


def event(i, phase, **options):
    return dict(id=i, method='Input.dispatchKeyEvent', params=dict(key='Enter', type=phase, **options))


def evaluate(i, expression=read):
    return dict(id=i, method='Runtime.evaluate', params=dict(expression=expression, returnByValue=True))


lines = send('--cdp', dict(id=1, method='Target.createTarget', params=dict(url=url)),
             evaluate(2, "document.querySelector('input').focus()"), event(3, 'keyUp'),
             event(4, 'keyDown', modifiers=4), event(5, 'keyDown'), evaluate(6),
             event(7, 'keyDown'), event(8, 'char'), event(9, 'keyUp'), evaluate(10))
rows = {r['id']: r for r in map(json.loads, lines) if 'id' in r}
assert {k for k, v in rows.items() if 'error' in v} == {3, 4, 7, 8}, rows
assert rows[6]['result']['result']['value'] == '-DPSb', rows
assert rows[10]['result']['result']['value'] == '-DPSbU', rows
print('WebDriver and CDP key phases, submission, denial and duplicate guards passed')
