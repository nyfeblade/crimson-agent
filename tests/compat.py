"""Offline examples. Set BB and CB to Blood Browser 0.1.12 and Crimson."""
import json
import os
from pathlib import Path
import subprocess
import sys

script = Path(__file__).resolve().parents[1] / "scripts/from-blood-browser.py"
bb = os.environ.get("BB", "blood-browser")
cb = os.environ.get("CB", os.environ.get("CRIMSON", "crimson"))
page = ('<main><h1>Tasks</h1><ul><li><a href="/a">One</a><b>Open</b></li>'
        '<li><a href="/b">Two</a></li></ul></main>')


def run(cmd, *argv, executable=cb, fail=False):
    p = subprocess.run([*cmd, *argv], capture_output=True, timeout=12,
                       env=dict(os.environ, CRIMSON=executable))
    assert p.returncode == (2 if fail else 0), (argv, p.returncode, p.stderr)
    return p.stdout


helper = [sys.executable, str(script)]
cases = [("text", "--selector", "h1"), ("text", "--selector", "a"), ("html",), ("markdown",)]
specs = [
    "h1", "a", ".absent",
    {"selector": ".absent", "all": True},
    {"selector": "a", "attr": "href"},
    {"selector": "a", "all": True},
    {"selector": "a", "all": True, "attr": "href"},
    {"selector": "li", "fields": {"name": "a"}},
    {"selector": "li", "all": True,
     "fields": {"name": "a", "url": {"selector": "a", "attr": "href"}, "state": "b"}},
    {"selector": "a", "all": True, "fields": {"name": ":scope", "url": {"attr": "href"}}},
]
for item in specs:
    cases.append(("extract", "--spec", json.dumps({"answer": item})))
for cmd in cases:
    html = "<h1>Tasks</h1>" if cmd[0] == "markdown" else page
    args = (*cmd, "--html", html, "--no-js")
    expected, result = run([bb], *args), run(helper, *args)
    if cmd[0] == "extract":
        expected, result = map(json.loads, (expected, result))
    assert expected == result, (cmd, expected, result)
print(len(cases), "offline reads matched")

# A missing executable makes any attempt to run a browser during --check fail.
missing = str(script.parent / "missing-binary")
for host in ("example.org/docs", "https://EXAMPLE.org:443/?q=x"):
    plan = json.loads(run(helper, "--check", "text", "--no-js", host, executable=missing))
    assert plan["mode"] == "static" and plan["origin"] == "https://example.org"
assert json.loads(run(helper, "--check", "html", "--html", page, executable=missing))["origin"] is None
bad = [
    ("text", "http://example.org"), ("text", "127.0.0.1"), ("text", "localhost"),
    ("text", "https://name@example.org"), ("text", "example.org:444"),
    ("text", "example.org", "example.org"), ("text", "example.org", "--html", page),
    ("text", "--cookie", "key=value", "example.org"), ("markdown", "--selector", "li", "--html", page),
    ("text", "--no-j", "--html", page), ("text", "--html", page, "--live"),
    ("links", "--html", page), ("extract", "--html", page),
]
for raw in ('{}', '{"answer":"p","answer":"q"}', '{"answer":{"selector":"li","all":1}}',
            '{"answer":{"selector":"li","fields":{"x":{"selector":"a","all":true}}}}',
            '{"answer":{"selector":"p","unknown":false}}', '{"answer":"a","other":"b"}'):
    bad.append(("extract", "--spec", raw, "--html", page))
for cmd in bad:
    assert not run(helper, "--check", *cmd, executable=missing, fail=True)
print("3 offline plans and", len(bad), "rejection checks passed")
