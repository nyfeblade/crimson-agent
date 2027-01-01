"""Check switch case evaluation order and fallthrough against Node on generated, local scripts."""
import json
from pathlib import Path
import subprocess
import sys


def programs():
    for default in range(4):
        for key in ("1", "2", "3", "4", "'2'", "null"):
            for breaks in range(16):
                clauses = []
                for i, mark in enumerate("ABCD"):
                    tag = "default" if i == default else f"case t({i - int(i > default)})"
                    stop = "break;" if breaks & (1 << i) else ""
                    clauses.append(f'{tag}:s+="{mark}";{stop}')
                yield ('(function(){var s="";function t(i){s+=i;return i+1}switch('
                       + key + '){' + ''.join(clauses) + '}return s})()')
    for body in (
        "switch(1){default:return 4}",
        "switch(1){default:case 1:return 3}",
        "switch(2){case 0:case 1:default:case 3:return 1}",
        "switch(2){case 1:return 1;default:return 2;case 2:return 3}",
        "switch(3){case 1:break;default:return 4;case 2:return 5}",
        "switch(1){default:;case 3:return 4;case 1:return 7}",
        "switch(1){case 1:break;default:return 5;case 2:return 9}return 6",
        "switch(1){default:case 2:case 3:break}return 9",
    ):
        yield '(function(){' + body + '})()+""'


def main(binary):
    cases = list(programs())
    script = "console.log(JSON.stringify([" + ",".join(cases) + "]))"
    expected = json.loads(subprocess.check_output(["node"], input=script, text=True, timeout=20))
    requests = []
    for case in cases:
        html = '<p id="a">missing</p><script>document.getElementById("a").textContent=' + case + ';</script>'
        requests.append(json.dumps(dict(op="text", selector="#a", mode="live", html=html)))
    replies = subprocess.check_output([str(binary), "--offline-sandbox"],
                                      input="\n".join(requests) + "\n", text=True, timeout=35)
    actual = [json.loads(line).get("result") for line in replies.splitlines()]
    missed = [i for i, (a, b) in enumerate(zip(actual, expected, strict=True)) if a != b]
    print(f"{len(cases) - len(missed)}/{len(cases)} switch cases matched Node")
    if missed:
        i = missed[0]
        raise SystemExit(f"{cases[i]} expected {expected[i]!r}, received {actual[i]!r}")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(strict=True))
