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

Ask for the price of a product and get a single field back. Keep a page open, fill a form, press Enter and read the result. Crimson runs its own JavaScript interpreter, DOM, layout and paint engines in a single executable under 8 MB on each supported platform.

> **Pre-alpha** · Blood and its TLS implementation are unaudited. Use trusted test pages, disposable sessions and isolated environments. Avoid real credentials. Read the [security notice](SECURITY.md) before granting network access.

The installation commands below fetch **0.4.5-preview**. [Newer agent tools](#agent-tools-in-the-source-build) currently require a [source build](#work-on-the-engine).

## Quick start

No compiler, Chromium installation or background service required. Try an offline read with Node 18+ and npx on Apple Silicon or Linux.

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
| Linux | Native [x64](https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/crimson-linux-x64) or [arm64](https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/crimson-linux-arm64). Use glibc, libcurl and current CA certificates. |
| Windows | Use the Linux commands in [WSL2](https://learn.microsoft.com/en-us/windows/wsl/install) or use Docker with Linux containers. No native Windows executable yet. |
| Intel Mac | Use Docker with Linux containers. |

The npx launcher downloads the same executable on first use and checks its hash before every launch. It needs `sh`, `curl` and `shasum` or `sha256sum`. The packages are hosted on GitHub. [Checksums](https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/SHA256SUMS) let you verify the release files. They do not authenticate the publisher.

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
| Read the page as Markdown | `crimson markdown https://example.org/` |
| Get a heading | `crimson text https://example.org/ --selector h1` |
| List links with their labels | `crimson links https://example.org/` |
| Inspect HTML from a pipe | `crimson html - < page.html` |
| Run scripts on a trusted page | `crimson text - --live --selector main < app.html` |
| Capture a page | `crimson screenshot - -o page.png < page.html` |
| Export a PDF | `crimson pdf - -o page.pdf < page.html` |

Reads default to static HTML. Use `--live` when scripts must run. Support for modern JavaScript, CSS and browser APIs is partial. Check critical workflows against a full browser.

## Connect an agent

The built-in MCP server exposes a `browse` tool over standard input and output. Use the line for your client.

```sh
codex mcp add crimson -- "$HOME/.local/bin/crimson" mcp --origin https://example.org
claude mcp add crimson -- "$HOME/.local/bin/crimson" mcp --origin https://example.org
```

For clients that accept `mcpServers`, use the full executable path if the client cannot find `crimson`.

```json
{
  "mcpServers": {
    "crimson": {
      "command": "crimson",
      "args": ["mcp", "--origin", "https://example.org"]
    }
  }
}
```

Omit `--origin` for inline HTML only. The launcher grants one exact origin. On macOS, `crimson mcp --offline-sandbox` adds operating-system restrictions for offline documents.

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

On an Apple M1 Pro, Crimson passed **975 of 1,000 tasks**. Blood Browser 0.1.12 passed 925. Both passed all 300 local app and 100 synthetic session tasks. Crimson missed 25 live questions against the frozen answers. Chromium matched 24 of those answers on identical HTML. The last query used a table ID that had changed.

| Shared successful tasks | Crimson median | Blood Browser median |
| --- | ---: | ---: |
| 523 live HTTPS reads | 146.51 ms | 494.85 ms |
| 300 local app workflows | 35.64 ms | 102.99 ms |
| 100 synthetic sessions | 3.33 ms | 10.93 ms |

In a separate run with 20 concurrent React browsers, the median individual peak footprint was 17.91 MiB. The maximum was 20.42 MiB. Editing took 10.70 ms at the median and 21.34 ms at p95.

These are regression tests on known tasks. Public reads used static HTML and included network time. Interactive tasks used local software and disposable identities. [Read the methodology and limitations](docs/benchmarks.md) or [inspect every result](docs/results.csv).

## Native networking on main

These source changes follow the 0.4.5 preview. The tagged downloads and benchmarks above describe the original preview.

- The agent reports the same Crimson identity to HTTP, JavaScript and CDP. It identifies automation through `navigator.webdriver`. The active document exposes a visible 1280 × 720 viewport unless the client requests a different size.
- The public HTTPS bridge requires TLS 1.2 or later and verifies the host and certificate. It requests HTTP/2 when the system libcurl supports it. Negotiation with the server can also select HTTP/1.1.
- A JSONL or MCP session retains cookies in memory until reset or exit. Keep one process per trust boundary. No browser profile is imported.
- A document navigation returning HTTP 429 or 503 with a valid future `Retry-After` reports `retryAfterSeconds`. The same session declines early navigations to that origin locally. Reset clears cookies and retains the deadline. The agent never schedules an automatic replay.
- A 403 remains a refusal. No request is retried in another engine. The caller is responsible for coordinating waits across separate processes and stateless HTTP jobs. The document wait does not cover every subresource.

## Agent tools in the source build

[Inspect a page and confirm an action](docs/AGENT-READS.md) with CSS-aware text, stable control references and optional before-and-after observations. The document mode follows server links without scripts. A form submission requires a separate exact, one-use permission. Check server state after a submission.

[Branch a trusted page and replay a trial](docs/SESSIONS.md) with the Python client. Children can explore private copies of the local page. The parent retains network authority. Branches cannot change the account on the server.

[Check an application’s JavaScript state](docs/AGENT-READS.md#check-a-live-application) after loading a page with modules. Require a specific route or readiness flag before acting. A ready flag alone cannot prove that the controls work.

These additions are unreleased. See the [latest measurements](docs/benchmarks.md) for the text comparison, storefront checks and performance limits.

## Work on the engine

Only contributors need [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25). On macOS arm64 with Clang and Make installed, run the following from the repository root. Integration checks also need Python 3 and Node.js.

```sh
make build
make test
make integration
make test-release-gate
```

Before packaging, run the [release gate](docs/RELEASE-GATE.md) against the exact candidate and its paired measurements. The gate checks work completed, CPU cost, memory, latency, throughput and answer accuracy.

Start with the [CLI and protocol adapters](apps/crimson-agent/), the [JavaScript VM](pkg/js/), or the [page engine](pkg/engine/). The repository contains the agent and its transitive engine packages. The desktop host lives in [crimson-browser](https://github.com/nyfeblade/crimson-browser).

[MIT license](LICENSE) · [Third-party notices](notices/THIRD-PARTY-NOTICES.md) · [Security](SECURITY.md)
