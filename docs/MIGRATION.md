# Moving static reads from Blood Browser

Run the helper from the [source checkout](../README.md#work-on-the-engine). The native installer and npx package do not include it. With Python 3.9+ and Crimson on your PATH, replace `blood-browser` with `python3 scripts/from-blood-browser.py` for the commands below. Alternatively, set `CRIMSON` to an executable path. The helper is optional and uses only the Python standard library.

Start with `--check`. It validates the command shape and prints the requested origin without launching a browser, looking up the host or fetching a page. It cannot test CSS support or predict a page’s answer.

```sh
python3 scripts/from-blood-browser.py --check text --no-js --selector h1 example.org
python3 scripts/from-blood-browser.py text --no-js --selector h1 --html '<h1>News</h1>'
```

To test a source build without changing the installed preview, select the binary for one invocation. This example should print `News` using only inline HTML.

```sh
CRIMSON=./bin/crimson python3 scripts/from-blood-browser.py text --no-js --selector h1 --html '<h1>News</h1>'
```

If you built the [measured candidate](../README.md#try-the-measured-candidate), use `CRIMSON=./bin/crimson-profiled`.

## Extraction

The spec must have a single `answer` key. These offline examples return one value, a list and a list of records.

```sh
page='<main><h1>News</h1><p><a href="/1">One</a></p><p><a href="/2">Two</a></p></main>'
python3 scripts/from-blood-browser.py extract --no-js --html "$page" --spec '{"answer":"h1"}'
python3 scripts/from-blood-browser.py extract --no-js --html "$page" --spec '{"answer":{"selector":"a","attr":"href","all":true}}'
python3 scripts/from-blood-browser.py extract --no-js --html "$page" --spec '{"answer":{"selector":"p","all":true,"fields":{"name":"a","path":{"selector":"a","attr":"href"}}}}'
```

Without `all`, the first match wins. A missing match gives `null` or `[]` for a list. Fields read the first matching descendant. An omitted field selector reads the current row. Attributes keep the original value.

## Limits

- Reads are static. Scripts and subresources stay disabled even if you omit `--no-js`, in which case the helper prints a warning. Inline HTML grants no origin. A single public HTTPS DNS name grants only that origin, with no cookies, headers, POST grant or custom port. Use trusted pages. Networked Crimson is an unaudited preview.
- Supported commands are `text` with an optional `--selector`, `markdown`, `html` and `extract --spec`. The helper rejects other commands and options. Blood Browser’s `links` schema differs. Use native `crimson links` for `text` and `href`.
- CSS support, whitespace, visible text, serialized HTML and Markdown can differ. Check representative inputs before switching. Limits include 24 fields, 4,096 rows and a 30-second process timeout. For repeated calls, native JSONL avoids launching Python for each read.

Run the offline compatibility examples with `BB=/path/to/blood-browser CB=/path/to/crimson python3 tests/compat.py`. They target Blood Browser 0.1.12.
