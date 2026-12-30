#!/usr/bin/env python3
"""Run a small subset of Blood Browser 0.1.12 reads with Crimson, always static."""
import argparse
import json
import os
import re
import subprocess
import sys
from urllib.parse import urlsplit


def require(test, message):
    if not test:
        raise ValueError(message)


def string(value, label, limit=512):
    require(isinstance(value, str) and value.strip() and "\x00" not in value
            and len(value.encode()) <= limit, f"expected nonempty {label} up to {limit} bytes")
    return value


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate key in --spec")
    return obj


def extraction(raw):
    spec = json.loads(raw, object_pairs_hook=unique)
    require(isinstance(spec, dict) and set(spec) == {"answer"}, '--spec requires exactly one key "answer"')
    item = spec["answer"]
    if isinstance(item, str):
        item = {"selector": item}
    require(isinstance(item, dict) and item.keys() <= {"selector", "attr", "all", "fields"},
            "answer supports selector, attr, all and fields")
    many = item.get("all", False)
    require(isinstance(many, bool), "all must be boolean")
    require("fields" not in item or "attr" not in item, "choose attr or fields")
    flat = "fields" not in item
    fields = item.get("fields", {"item": {"attr": item["attr"]} if "attr" in item else {}})
    require(isinstance(fields, dict) and 1 <= len(fields) <= 24, "expected 1 to 24 named fields")
    columns = []
    for name, field in fields.items():
        if isinstance(field, str):
            field = {"selector": field}
        require(isinstance(field, dict) and field.keys() <= {"selector", "attr"},
                "fields support a CSS string or an object with selector and/or attr")
        col = {"name": string(name, "field name", 128)}
        if "selector" in field and field["selector"] != ":scope":
            col["selector"] = string(field["selector"], "field selector")
        if "attr" in field:
            col["attr"] = string(field["attr"], "attribute", 128)
        columns.append(col)
    return dict(selector=string(item.get("selector"), "selector"), fields=columns, flat=flat), many


def address(raw):
    # No local addresses, explicit credentials, custom ports or ambiguous authorities.
    require(raw.isascii() and not re.search(r"[\x00-\x20\x7f\\]", raw), "invalid URL")
    url = urlsplit(raw if "://" in raw else "https://" + raw)
    host = url.hostname or ""
    require(url.scheme == "https" and url.netloc.lower() in (host, host + ":443")
            and re.fullmatch(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", host)
            and not host.endswith((".local", ".localhost", ".internal")) and len(host) <= 253,
            "use one public HTTPS DNS name without credentials or custom port")
    origin = "https://" + host
    return origin, string(url._replace(netloc=host, path=url.path or "/").geturl(), "URL", 8192)


def plan():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("command", choices=["text", "markdown", "html", "extract"])
    parser.add_argument("url", nargs="?", help="one HTTPS URL or hostname")
    parser.add_argument("--check", action="store_true", help="check arguments without launching Crimson")
    parser.add_argument("--no-js", "--no-javascript", action="store_true", help="explicit static mode")
    for key in ("html", "selector", "spec"):
        parser.add_argument("--" + key, action="append")
    a, extra = parser.parse_known_intermixed_args()
    if extra:
        flag = next((v.partition("=")[0] for v in extra if v.startswith("-")), None)
        parser.error("unsupported flag " + flag if flag else "expected a single input")
    for key in ("html", "selector", "spec"):
        values = getattr(a, key)
        require(not values or len(values) == 1, f"duplicate --{key}")
        setattr(a, key, values[0] if values else None)
    require((a.html is None) != (a.url is None), "provide either --html or one URL")
    require(a.selector is None or a.command == "text", "--selector is supported only for text")
    require((a.spec is not None) == (a.command == "extract"), "only extract requires --spec")
    request = dict(op=a.command, mode="static", limit=4096)
    origin = None
    if a.html is not None:
        request["html"] = a.html
    else:
        origin, request["url"] = address(a.url)
    many = False
    if a.command == "extract":
        options, many = extraction(a.spec)
        request.update(options, readable=True)
    elif a.command == "text":
        request.update(op="extract", selector=string(a.selector if a.selector is not None else "body", "selector"),
                       flat=True, fields=[{"name": "item"}], readable=True)
    return a, origin, request, many


def main():
    try:
        args, origin, request, many = plan()
        line = json.dumps(request, ensure_ascii=False).encode() + b"\n"
        require(len(line) <= 8388608, "request exceeds 8 MiB")
    except (ValueError, RecursionError) as err:
        print(f"from-blood-browser: {err}", file=sys.stderr)
        return 2
    if not args.no_js:
        print("Static read only. Scripts and subresources are disabled. Use --no-js to confirm.", file=sys.stderr)
    if args.check:
        print(json.dumps(dict(command=args.command, mode="static", origin=origin, all=many)))
        return 0
    cmd = [os.environ.get("CRIMSON", "crimson")]
    if origin:
        cmd.extend(["--origin", origin])
    try:
        proc = subprocess.run(cmd, input=line, stdout=subprocess.PIPE, timeout=30, check=True)
        reply = json.loads(proc.stdout)
        if reply.get("error") == "no_match" and args.command == "extract":
            value = []
        elif "error" in reply:
            print("crimson:", reply["error"], file=sys.stderr)
            return 6
        else:
            value = reply["result"]
        if request["op"] == "extract" and not many:
            value = value[0] if value else None
        if args.command == "extract":
            value = json.dumps({"answer": value}, ensure_ascii=False, separators=(",", ":"))
        if args.command == "markdown" and value and not value.endswith("\n"):
            value += "\n"
        sys.stdout.buffer.write(value.encode())
    except subprocess.TimeoutExpired:
        print("Crimson timed out", file=sys.stderr)
        return 5
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError, AttributeError, TypeError) as err:
        print("Crimson failed:", err, file=sys.stderr)
        return 6
    return 0


if __name__ == "__main__":
    sys.exit(main())
