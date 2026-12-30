"""Offline tests. Optionally pass the 0.4.5 and 0.4.4 release bin directories."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

installer = (Path(__file__).resolve().parents[1] / "install.sh").read_text()
platforms = {
    "darwin-arm64": ("Darwin", "arm64"),
    "linux-x64": ("Linux", "x86_64"),
    "linux-arm64": ("Linux", "aarch64"),
}
url = "https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/crimson-"
shell = os.getenv("TEST_SH", "/bin/sh")


def binary(index, arch):
    if index < len(sys.argv):
        return (Path(sys.argv[index]) / ("crimson-" + arch)).read_bytes()
    return f"offline fixture {arch} version {index}".encode()


def test(root):
    # No real curl in PATH. Exercise both piped stdin and custom bin directories.
    tools = root / "tools"
    tools.mkdir()
    for name in ["mkdir", "chmod", "mktemp", "ln", "mv", "rm", "cat", "sha256sum", "shasum"]:
        if shutil.which(name):
            (tools / name).symlink_to(shutil.which(name))
    (tools / "uname").write_text('#!/bin/sh\ncase "$1" in -s) echo "$OS";; -m) echo "$CPU";; esac\n')
    (tools / "curl").write_text('''#!/bin/sh
set -eu
[ "$1" = -q ]
case " $* " in *" --fail "*" --location --proto =https --proto-redir =https "*) ;; *) exit 3 ;; esac
while [ "$1" != --output ]; do shift; done
[ "$3" = "$URL" ]
cat "$PAYLOAD" > "$2"
exit "$CURL_EXIT"
''')
    for name in ["uname", "curl"]:
        (tools / name).chmod(0o755)

    home = root / "private home"
    payload = root / "payload"
    env = dict(PATH=str(tools), HOME=str(home), PAYLOAD=str(payload), CURL_EXIT="0")

    def run(*args, ok=True):
        p = subprocess.run([shell, "-s", "--", *args], input=script, text=True, env=env,
                           cwd=root, capture_output=True, timeout=10)
        assert (p.returncode == 0) == ok, (args, p.stdout, p.stderr)
        assert not list(root.rglob(".crimson.*"))

    for arch, (system, cpu) in platforms.items():
        env.update(OS=system, CPU=cpu, URL=url + arch)
        data, old = binary(1, arch), binary(2, arch)
        script = installer
        for n, key, body in [(1, "pin", data), (2, "old", old)]:
            digest = hashlib.sha256(body).hexdigest()
            if n < len(sys.argv):
                assert key + "=" + digest in script, (arch, key, digest)
            else:
                script = re.sub(key + "=[a-f0-9]{64}", key + "=" + digest, script)
        payload.write_bytes(data)
        target = root / arch / "crimson"
        args = ("--bin-dir", str(target.parent))
        run(*args)
        assert target.read_bytes() == data and os.access(target, os.X_OK)
        target.write_bytes(old)
        run(*args)
        assert target.read_bytes() == data
        run(*args)
        print("OK", arch, "install, upgrade, reinstall")

    if (tools / "shasum").exists():
        (tools / "sha256sum").unlink(missing_ok=True)
    env["CRIMSON_BIN_DIR"] = str(root / "custom bin")
    run()
    assert (Path(env.pop("CRIMSON_BIN_DIR")) / "crimson").read_bytes() == data
    target = home / ".local/bin/crimson"
    run()
    assert target.read_bytes() == data
    env["CURL_EXIT"] = "22"
    run(ok=False)
    env["CURL_EXIT"] = "0"
    payload.write_bytes(b"corrupt")
    run(ok=False)
    assert target.read_bytes() == data
    payload.write_bytes(data)
    target.write_bytes(b"unrelated")
    run(ok=False)
    assert target.read_bytes() == b"unrelated"
    target.unlink()
    target.symlink_to(payload)
    run(ok=False)
    payload.unlink()
    run(ok=False)
    assert target.is_symlink() and not target.exists()
    target.unlink()
    target.mkdir()
    run(ok=False)
    assert not list(target.iterdir())
    run("--bin-dir", "relative", ok=False)
    run("--force", ok=False)
    payload.write_bytes(data)
    env.update(OS="Darwin", CPU="x86_64")
    run(*args, ok=False)
    env.update(OS=system, CPU=cpu)
    for name in ("shasum", "sha256sum"):
        (tools / name).unlink(missing_ok=True)
    run(*args, ok=False)
    print("OK failed transfers, corrupt bytes, file and link protection, arguments and platforms")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        test(Path(tmp))
