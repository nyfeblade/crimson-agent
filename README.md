<p align="center">
  <img src="brand/banner.png" alt="Crimson Agent" width="100%">
</p>

<p align="center"><strong>A headless browser in Blood for agents that need answers and actions.</strong></p>
<p align="center">
  <a href="#quick-start">Quick start</a> &nbsp; · &nbsp;
  <a href="#connect-an-agent">MCP</a> &nbsp; · &nbsp;
  <a href="#docker">Docker</a> &nbsp; · &nbsp;
  <a href="docs/benchmarks.md">Benchmarks</a> &nbsp; · &nbsp;
  <a href="docs/MIGRATION.md">From Blood Browser</a> &nbsp; · &nbsp;
  <a href="https://github.com/nyfeblade/crimson-agent/releases/tag/v0.4.5-preview">Downloads</a>
</p>

Extract a field, collect links or read a paragraph without sending an entire page to a model. Keep one trusted page open for a sequence of actions. Crimson runs its own JavaScript interpreter, DOM, layout and paint engines in a single executable under 8 MB on each supported platform.

> **Pre-alpha** · Blood and its TLS implementation are unaudited. Use trusted test pages, disposable sessions and isolated environments. Avoid real credentials. Read the [security notice](SECURITY.md) before granting network access.

**Check `crimson --version` before choosing an example.**

| Build | Where to get it | What to use |
| --- | --- | --- |
| `0.4.5-preview` | Installer, npx, GitHub downloads and Docker below | Read a named field in trusted, static HTML. Hidden text and loading placeholders can appear in successful answers. Unknown JSON options can be ignored. |
| `0.4.6-dev` | [Build from source](#work-on-the-engine) | Adds [CSS-aware reads, stricter options and action receipts](docs/AGENT-READS.md). Experimental. Check [release results](docs/benchmarks.md) before deploying. |

The [measured candidate at `098e3f6`](https://github.com/nyfeblade/crimson-agent/tree/098e3f67a4bdf2c106dc3a30e6b3cec9be3e2754) also reports `script_limit` when JavaScript exceeds its budget. It discards the interrupted page. Check for any external effects before retrying an action. [Try this build](#try-the-measured-candidate) if you need those checks.

On this development branch, [withhold provisional reads](#reject-a-provisional-result) with `--require-settled` in the live CLI or `"requireSettled":true` in JSONL and MCP. Build from this checkout first. The public preview can silently ignore new JSON options.

**For prices, check what the selector includes.** On `0.4.5-preview`, a JSONL text read of `<main><i hidden>$98</i><b>$24</b></main>` with `"selector":"main"` and `"visible":true` returns `$98$24` without a warning. Target the known current field directly. On [main](docs/AGENT-READS.md#check-a-result-before-using-it), wait for the application’s ready state and check warnings. Neither build can establish that a price is current or a purchase succeeded. Independently verify consequential actions.

## Quick start

No compiler, Chromium installation or background service required. This npx command downloads the preview from GitHub and reads inline HTML. Use Node 18+ on Apple Silicon or Linux.

```sh
printf '<h1>Ready</h1>' | npx -y https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/crimson-agent.tgz text - --selector h1
```

For repeated work, install the native CLI once. The [installer](install.sh) selects a build, checks its pinned SHA-256 and writes to `~/.local/bin`. Review the script first.

```sh
curl -fsSL https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
crimson --version
```

| Platform | How to run |
| --- | --- |
| macOS on Apple Silicon | Native [arm64](https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/crimson-darwin-arm64). Ad hoc signed, without Developer ID or notarization. Gatekeeper may block it. |
| Linux | Native [x64](https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/crimson-linux-x64) or [arm64](https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/crimson-linux-arm64). Use glibc, libcurl.so.4 (libcurl 7.85 or newer for public HTTPS) and current CA certificates. |
| Windows | Use the Linux commands in [WSL2](https://learn.microsoft.com/en-us/windows/wsl/install) or use Docker with Linux containers. No native Windows executable yet. |
| Intel Mac | Use Docker with Linux containers. |

The npx launcher downloads the same executable on first use and checks its hash before every launch. It needs `sh`, `curl` and `shasum` or `sha256sum`. Use the GitHub tarball URL above. [Checksums](https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/SHA256SUMS) let you verify the release files. They do not authenticate the publisher.

## Get just the data you need

```sh
printf '%s' '<ul><li><a>Atlas</a><b>$12</b></li><li><a>Birch</a></li></ul>' |
  crimson extract - --selector li --fields '[{"name":"title","selector":"a"},{"name":"price","selector":"b"}]'
```

```json
[{"title":"Atlas","price":"$12"},{"title":"Birch","price":null}]
```

| Task | Command |
| --- | --- |
| Read a saved page as Markdown | `crimson markdown - < page.html` |
| Get the HTML title | `crimson text https://example.com/ --selector title` |
| List links with their labels | `crimson links - < page.html` |
| Inspect HTML from a pipe | `crimson html - < page.html` |
| Run scripts on a trusted page | `crimson text - --live --selector main < app.html` |
| Capture a page | `crimson screenshot - -o page.png < page.html` |
| Export a PDF | `crimson pdf - -o page.pdf < page.html` |

The one-shot `text`, `html`, `links`, `markdown` and `extract` commands use static HTML unless you add `--live`. **Screenshots and PDFs run scripts by default.** JSONL, MCP and `/browse` default to `auto`, which can run scripts. To keep a read static, send `"mode":"static"` with the initial HTML or URL. Support for modern JavaScript, CSS and browser APIs is partial.

## Connect an agent

The built-in MCP server exposes a `browse` tool over standard input and output. The commands below register the installed preview and grant it access to `https://example.com`. For inline HTML only, omit `--origin` and its value.

```sh
codex mcp add crimson -- "$HOME/.local/bin/crimson" mcp --origin https://example.com
claude mcp add crimson -- "$HOME/.local/bin/crimson" mcp --origin https://example.com
```

For clients that accept `mcpServers`, use the full executable path if the client cannot find `crimson`.

```json
{
  "mcpServers": {
    "crimson": {
      "command": "crimson",
      "args": ["mcp", "--origin", "https://example.com"]
    }
  }
}
```

Test the `browse` tool with `{"op":"text","mode":"static","selector":"b","html":"<main><b>$24</b></main>"}`. Expect `"$24"` in the result. An attempt to read a different origin returns `origin_denied`.

The preview grants at most one exact origin. On macOS, `crimson mcp --offline-sandbox` adds operating-system restrictions for offline documents.

## Keep a page open

A single process reads one JSON object per line. Use the revision from the last reply for each action. A stale revision fails before an edit is applied.

```sh
crimson <<'JSONL'
{"op":"snapshot","html":"<input id='q'><button onclick=\"document.querySelector('#out').textContent=document.querySelector('#q').value\">Go</button><p id='out'>Idle</p>"}
{"op":"fill","target":"#q","value":"Crimson","revision":1}
{"op":"click","target":"button","selector":"#out","revision":2}
JSONL
```

The final reply contains `"result":"Crimson"`. See the [protocol tests](tests/verify.py) for action handles, reset, stale revisions and denied operations.

## Run a worker pool

```sh
crimson serve --workers 4 --port 9222 --timeout-ms 10000
```

From another terminal on the same machine, try an independent read.

```sh
curl -fsS http://127.0.0.1:9222/browse -H 'Content-Type: application/json' \
  -d '{"op":"text","html":"<p>Ready</p>","mode":"static","selector":"p"}'
```

Workers recover from crashes and timeouts. The loopback server also offers a subset of CDP and WebDriver. It has **no client authentication**. Keep it private. Worker processes do not provide a security sandbox.

## Docker

Build a Linux container with the precompiled CLI. Docker downloads the matching release and verifies it during the build. No Blood toolchain is involved.

```sh
docker build -t crimson-agent https://github.com/nyfeblade/crimson-agent.git#v0.4.5-preview
docker run --rm crimson-agent --version
```

For offline input, keep stdin open and disable networking.

```sh
printf '<h1>Ready</h1>' | docker run --rm -i --network none crimson-agent text - --selector h1
```

## How it performed

**These figures describe the public 0.4.5 preview.** See [current source results and release gates](docs/benchmarks.md) for the newest candidate.

On an Apple M1 Pro, Crimson passed **975 of 1,000 tasks**. Blood Browser 0.1.12 passed 925. Both passed all 300 local app and 100 synthetic session tasks. Crimson missed 25 live questions against the frozen answers. Chromium matched 24 of those answers on identical HTML. The last query used a table ID that had changed.

| Shared successful tasks | Crimson median | Blood Browser median |
| --- | ---: | ---: |
| 523 live HTTPS reads | 146.51 ms | 494.85 ms |
| 300 local app workflows | 35.64 ms | 102.99 ms |
| 100 synthetic sessions | 3.33 ms | 10.93 ms |

In a separate run with 20 concurrent React browsers, the median individual peak footprint was 17.91 MiB. The maximum was 20.42 MiB. Editing took 10.70 ms at the median and 21.34 ms at p95.

These are regression tests on known tasks. Public reads used static HTML and included network time. Interactive tasks used local software and disposable identities. [Read the methodology and limitations](docs/benchmarks.md) or [inspect every result](docs/results.csv).

## Automation compatibility on main

The source build supports a subset of Playwright over CDP, one page per connection. [The local test](tests/playwright.cjs) reads by selector and heading role, replaces text twice, checks a primary click and verifies the result after reload. Partial selections, full pointer and keyboard input, password fills and arbitrary promise waits remain unsupported. Check every interaction before depending on it.

Run `node tests/playwright.cjs ./bin/crimson` with `playwright-core` available. The optional [price comparison](tests/prices.cjs) also requires Playwright’s Chromium. Run `CB="$PWD/bin/crimson" node tests/prices.cjs` to compare 100 synthetic cases locally. Chromium supplies the reference only. Neither test changes Crimson’s runtime dependencies.

## Native networking on main

These source changes follow the 0.4.5 preview. The tagged downloads and benchmarks above describe the original preview.

- The agent reports the same Crimson identity to HTTP, JavaScript and CDP. It identifies automation through `navigator.webdriver`. The active document exposes a visible 1280 × 720 viewport unless the client requests a different size.
- The public HTTPS bridge requires TLS 1.2 or later and verifies the host and certificate. It requests HTTP/2 when the system libcurl supports it. Negotiation with the server can also select HTTP/1.1.
- In the source build, a command can reuse one HTTPS connection for anonymous document and resource reads on the same host and port. Cookie-bearing requests, script fetches and POSTs use fresh connections. The worker closes the connection before returning the command result.
- A JSONL or MCP session retains cookies in memory until reset or exit. Keep one process per trust boundary. No browser profile is imported.
- A document navigation returning HTTP 429 or 503 with a valid future `Retry-After` reports `retryAfterSeconds`. The same session declines early navigations to that origin locally. Reset clears cookies and retains the deadline. The agent never schedules an automatic replay.
- A 403 remains a refusal. No request is retried in another engine. The caller is responsible for coordinating waits across separate processes and stateless HTTP jobs. The document wait does not cover every subresource.

## Agent tools in the source build

[Inspect a page and confirm an action](docs/AGENT-READS.md) with CSS-aware text, stable control references and optional before-and-after observations. The document mode follows server links without scripts. A form submission requires a separate exact, one-use permission. Check server state after a submission.

[Branch a trusted page and replay a trial](docs/SESSIONS.md) with the Python client. Children can explore private copies of the local page. The parent retains network authority. Branches cannot change the account on the server.

[Check an application’s JavaScript state](docs/AGENT-READS.md#check-a-live-application) after loading a page with modules. Require a specific route or readiness flag before acting. A ready flag alone cannot prove that the controls work.

These additions are unreleased. See the [latest measurements](docs/benchmarks.md) for the text comparison, storefront checks and performance limits.

## Work on the engine

Building from source requires [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25). On macOS arm64 with Clang and Make installed, run the following from the repository root. Integration checks also need Python 3 and Node.js.

```sh
make build
./bin/crimson --version
make test
make integration
make test-release-gate
```

Use `./bin/crimson` for source examples. `make build` leaves the installed preview and any existing MCP registration unchanged. Development branches can share the `0.4.6-dev` label. Record `git rev-parse HEAD` alongside your results.

For an experimental local build on macOS arm64, `make profiled` uses LLVM instrumentation and generated offline pages to train and check `bin/crimson-profiled`. Set `LLVM_PROFDATA` if you need to select the compiler's matching tool. The command removes training data on exit and leaves `bin/crimson` alone. Untouched functions may be unprofiled. A stale profile stops the build.

### Reject a provisional result

This development branch adds [`--require-settled`](docs/AGENT-READS.md#check-a-result-before-using-it) for live CLI reads. Build this checkout with `make build`. The public preview and the measured commit below predate the flag.

```sh
offer='<main>Loading</main><script>setTimeout(()=>{const p=document.querySelector("main");p.textContent="$24";p.className="ready"},450)</script>'
printf '%s' "$offer" | ./bin/crimson text - --live --selector main --require-settled
printf '%s' "$offer" | ./bin/crimson text - --live --selector main --require-settled --wait main.ready
```

The first command exits with status 2 and writes no answer. The second waits for the application’s signal and prints `$24`. Run the commands separately in shells that exit on errors. A recurring timer can keep this check from passing. Verify the application state you care about before acting.

For JSONL or MCP, pair [`"requireSettled":true`](docs/AGENT-READS.md#check-a-result-before-using-it) with `"visible":true` for text, links or extracted fields. A pending timer or missing linked stylesheet then returns an error without the provisional answer. Check the MCP tool schema or run the linked offline example before relying on this option.

### Try the measured candidate

The candidate and main share a version label. To try the exact source from the [latest comparison](docs/benchmarks.md), run these commands on macOS arm64 with the build tools above, Python 3 and LLVM’s matching `llvm-profdata`. This uses a new checkout and leaves the installed preview in place.

```sh
git clone https://github.com/nyfeblade/crimson-agent.git crimson-trial
cd crimson-trial
git switch --detach 098e3f67a4bdf2c106dc3a30e6b3cec9be3e2754
make profiled
./bin/crimson-profiled --version
printf '%s' '<main><s hidden>$98</s><b>$24</b></main>' | ./bin/crimson-profiled text - --visible --selector main
```

Expect `$24`. This checks hidden text on a local example. For live actions, confirm a specific state change after the click. The [Hydrogen check](docs/benchmarks.md#did-a-hydrogen-control-work) shows why a router’s ready flag alone is insufficient. Locally trained binaries can differ from the measured executable.

Before packaging, run the [release gate](docs/RELEASE-GATE.md) against the exact candidate and its paired measurements. The gate checks work completed, CPU cost, memory, latency, throughput and answer accuracy.

Start with the [CLI and protocol adapters](apps/crimson-agent/), the [JavaScript VM](pkg/js/), or the [page engine](pkg/engine/). The repository contains the agent and its transitive engine packages. The desktop host lives in [crimson-browser](https://github.com/nyfeblade/crimson-browser).

[MIT license](LICENSE) · [Third-party notices](notices/THIRD-PARTY-NOTICES.md) · [Security](SECURITY.md)
