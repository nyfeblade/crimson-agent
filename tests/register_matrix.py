"""Offline JS differential. With Node and Blood 0.0.25 installed, run
`python3 tests/register_matrix.py` after `make deps`. Use the same BLOOD_CACHE_DIR
for both commands. No generated sources or compiler output enter the checkout.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
VALUES = '"x" 4 0n "" other -1 2 -Infinity false undefined Infinity NaN shared "2" -0 null 3n 0 true'.split()
EXPRS = ['a' + op + 'b' for op in '+ - * / % < <= > >= === !== & | ^ << >> >>> && ||'.split()] + [
    'a===null', 'a!==null', 'a==null', 'a!=null', 'a+3', 'a*2', 'a/2', 'a!==4',
    "typeof a==='number'", "typeof a!=='string'", 'a?b:42', 'a!==b?a:b', 'a===b?a:b',
    '(a=a+b,b=b+1,a*b)', 'a+(a=a+b)', '(a!==b&&a)||b', 'a===b||a+b', 'a&&b||4',
    'a===b?b:a+b', 'a>=b?1:0', 'a<b?1:0', 'a+o.n', 'a===o.n', 'a===k', 'a+k',
]
PROGRAM = """
var o={n:4}, k=4, shared={}, other={};
function subject(a,b){return EXPR}
for(var i=1;i<=32;i++) subject(i,2);
var values=[VALUES], out=[];
for(var a=0;a<values.length;a++) {
    for(var b=0;b<values.length;b++) {
        try {
            var v=subject(values[a],values[b]);
            var s=v===shared?"shared":v===other?"other":v===0&&1/v<0?"-0":String(v);
            out.push(typeof v+":"+s);
        } catch(e) { out.push("!"+e.name); }
    }
}
out.join("|")
"""
NODE = """
const vm=require("node:vm"), cases=JSON.parse(require("node:fs").readFileSync(0,"utf8"));
console.log(JSON.stringify(cases.map(code=>vm.runInNewContext(code))));
"""


def generate():
    cases = [PROGRAM.replace('EXPR', expr).replace('VALUES', ','.join(VALUES)) for expr in EXPRS]
    reference = subprocess.check_output(['node', '-e', NODE], input=json.dumps(cases), text=True, timeout=20)
    yield 'namespace crimson.js'
    for expr, code, expected in zip(EXPRS, cases, json.loads(reference), strict=True):
        # Fail if this comparison silently runs two copies of the baseline.
        check = '    assert fast.register_plan_count() > 0u64\n' if expr == 'a+b' else ''
        yield f'''
test "register matrix {expr}" {{
    let code = r#"{code}"#
    let fast = JsSession.new()
    let slow = JsSession.new()
    fast.set_registers(true)
    slow.set_registers(false)
    let a = fast.eval(code)
    let b = slow.eval(code)
    assert a.error.is_none() && b.error.is_none()
{check}    assert slow.register_plan_count() == 0u64
    assert a.value == b.value
    assert fast.vm.steps == slow.vm.steps
    assert a.value == r#"{expected}"#
}}
'''


def main(work):
    blood = os.environ.get('BLOOD', 'blood')
    cache = Path(os.environ.get('BLOOD_CACHE_DIR', Path.home()/'.cache/crimson-agent/blood'))
    # Only the locked dependencies and their receipts are needed from Blood's cache.
    packages = cache/'v1/pkgs'
    if not packages.is_dir():
        raise SystemExit(f'Run make deps first. No packages found in {packages}')
    lock = (ROOT/'package.lock').read_text()
    dest = work/'cache/v1/pkgs'
    dest.mkdir(parents=True)
    for entry in packages.iterdir():
        if entry.is_file() and entry.name.startswith(('.ws-', '.git-', '.tag-')):
            shutil.copy(entry, dest)
        elif entry.is_dir() and f'blake3:{entry.name}"' in lock:
            shutil.copytree(entry, dest/entry.name)
    checkout = work/'src'
    checkout.mkdir()
    for name in ['workspace.blood', 'package.lock']:
        shutil.copy(ROOT/name, checkout)
    for tree in ['pkg', 'apps/crimson-agent']:
        shutil.copytree(ROOT/tree, checkout/tree, ignore=shutil.ignore_patterns('*_tests.blood'))
    (checkout/'pkg/js/src/register_matrix_tests.blood').write_text('\n'.join(generate()))
    env = dict(os.environ, BLOOD_CACHE_DIR=str(work/'cache'), BLOOD_CACHE_MAX_GB='1',
               BLOOD_RT_SCRUB='1', BLOOD_RT_NOCACHE='1', BLOOD_NO_VERDICT_CACHE='1')
    subprocess.run([blood, 'pkg', 'fetch', '--offline', '--frozen'], env=env, cwd=checkout, check=True)
    cmd = [blood, '--db', work/'db', '--frozen', '--format=compact', 'test', 'pkg/js/', '-k', 'register matrix']
    result = subprocess.run(cmd, env=env, cwd=checkout, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    print(result.stdout, end='')
    if result.returncode or f'passed={len(EXPRS)}' not in result.stdout.split():
        raise SystemExit('Incomplete register comparison')
    print(f'{len(EXPRS)} expressions × {len(VALUES)**2} input pairs matched Node with registers on and off')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='crimson-register-') as folder:
        main(Path(folder).resolve())
