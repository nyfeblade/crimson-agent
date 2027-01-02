<p align="center">
  <img src="brand/banner.png" alt="Crimson Agent" width="100%">
</p>

<p align="center"><strong>A headless browser for agents, written in Blood.</strong></p>
<p align="center">
  <a href="#quick-start">Quick start</a> &nbsp; · &nbsp;
  <a href="#benchmarks">Benchmarks</a> &nbsp; · &nbsp;
  <a href="#connect-an-agent">MCP</a> &nbsp; · &nbsp;
  <a href="#docker">Docker</a> &nbsp; · &nbsp;
  <a href="#tests">Tests</a> &nbsp; · &nbsp;
  <a href="docs/MIGRATION.md">From Blood Browser</a> &nbsp; · &nbsp;
  <a href="https://github.com/nyfeblade/crimson-agent/releases/tag/v0.4.5-preview">Downloads</a>
</p>

Extract structured fields, tables and links for an agent. Keep the page open to fill a field, click a button and read what changed. Crimson packs its own JavaScript interpreter, DOM, layout and paint engines into **one executable under 8 MiB**. Use the CLI, connect an agent over MCP or run a local worker pool. No Chromium installation required.

| Public preview · `0.4.5-preview` | Crimson Agent | Blood Browser 0.1.12 |
| --- | ---: | ---: |
| Tasks passed on the [1,000-task suite](#benchmarks) | **975 / 1,000** | 925 / 1,000 |
| Cold HTTPS read, median including network | **146.50 ms** | 494.85 ms |
| Local app workflow, median after client startup | **35.64 ms** | 102.99 ms |
| Local app memory, median process-tree RSS | **18.35 MiB** | 211.88 MiB |

On an Apple M1 Pro, both browsers passed all 400 local workflows. The 50-task gap came from public pages. Timings compare tasks both passed. The suite accepts either a complete DOM answer or a complete visible-text answer. [See how the scores change when only visible text counts.](#what-the-agent-actually-reads)

> [!WARNING]
> **Check what you read.** The downloadable preview can silently include hidden text and unfinished values. For a known dynamic field, [wait for its ready state and select it directly](#read-a-dynamic-field). Treat an unconfirmed price or action as unknown. The [Python client in this checkout](docs/SESSIONS.md) refuses a requested visible read if the executable silently ignores it. Direct calls to the preview still lack that check.
>
> **Pre-alpha.** Blood and its TLS implementation are unaudited. Use trusted test pages in disposable, isolated environments. Keep credentials, payment details and personal profiles out of Crimson. Read the [security notice](SECURITY.md) before granting network access.

## Quick start

Try a static read with Node 18+ on Apple Silicon or Linux. This downloads the preview from GitHub, reads HTML from standard input and prints `Ready`.

```sh
printf '<h1>Ready</h1>' | npx -y https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/crimson-agent.tgz text - --selector h1
```

**Try a click.** Paste this block into a shell. The first request opens a self-contained page and reads the cart. The second clicks a button, runs its JavaScript and reads the updated count in the same process. The demo uses no store or account.

```sh
npx -y https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/crimson-agent.tgz <<'JSONL'
{"op":"text","mode":"live","selector":"#qty","html":"<button onclick=\"document.querySelector('#qty').textContent='1 item'\">Add to cart</button><p id=qty>Empty</p>"}
{"op":"click","target":"button","selector":"#qty","revision":1}
JSONL
```

The preview prints two replies. Check the second result to confirm the click had the intended effect.

```jsonl
{"revision":1,"result":"Empty"}
{"revision":2,"result":"1 item"}
```

For repeated use, [review the installer](https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/install.sh) and install the native CLI. It checks the platform binary against a pinned SHA-256 and puts it in `~/.local/bin`. You can use this binary without Node or a Blood compiler.

```sh
curl -fsSL https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
crimson --version
```

<details>
<summary><strong>Downloads, binary sizes and system requirements</strong></summary>

| Preview executable | Exact bytes | Requirements |
| --- | ---: | --- |
| [macOS arm64](https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/crimson-darwin-arm64) | 7,149,256 | Apple Silicon. Ad hoc signed without Developer ID or notarization. Gatekeeper may block it. |
| [Linux x64](https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/crimson-linux-x64) | 6,692,312 | glibc. Tested under QEMU. |
| [Linux arm64](https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/crimson-linux-arm64) | 6,098,656 | glibc. |

For Linux public HTTPS, install `libcurl.so.4` (libcurl 7.85+) and current CA certificates. Linux binaries are unsigned. On Windows use [WSL2](https://learn.microsoft.com/en-us/windows/wsl/install) or [Docker](#docker). On Intel Macs use Docker with Linux containers.

The npx launcher uses `sh`, `curl` and either `sha256sum` or `shasum`. It caches the executable and checks it before every launch. The tarball is hosted on GitHub. [Checksums](https://github.com/nyfeblade/crimson-agent/releases/download/v0.4.5-preview/SHA256SUMS) detect changed files but cannot authenticate the publisher.

</details>

### Read a dynamic field

This local example uses the installed preview. Both pages contain a hidden old price. On the first, the page marks the current price ready after a delay. On the second, it never does. Each line is a separate request.

```sh
crimson <<'JSONL'
{"op":"text","mode":"live","wait":"#current.ready","selector":"#current.ready","html":"<main><s hidden>$98</s><b id=current>Loading</b></main><script>setTimeout(()=>{const p=document.querySelector('#current');p.textContent='$24';p.className='ready'},450)</script>"}
{"op":"text","mode":"live","wait":"#current.ready","selector":"#current.ready","html":"<main><s hidden>$98</s><b id=current>Loading</b></main>"}
JSONL
```

Expect `"$24"` on the first line and a `not_ready` error on the second. Check for an error before using a result. The `.ready` class belongs to this example. On another page, use a signal you have verified for that application. If there is no trustworthy signal, leave the price unknown.

**Why the selector matters.** On [100 synthetic price cases](tests/prices.cjs) with a hidden or obsolete sibling, `0.4.5-preview` returned the wrong text without a warning on all 100 broad reads, even with `visible: true`. Waiting for and reading the marked price itself matched Chromium on all 100. That second test assumes you know the markup. It measures a different task.

### Extract structured data

One selector chooses the rows. Each field is relative to its row. A missing price comes back as `null` so the second record stays aligned.

```sh
printf '%s' '<ul><li><a>Atlas</a><b>$12</b></li><li><a>Birch</a></li></ul>' |
  crimson extract - --selector li --fields '[{"name":"title","selector":"a"},{"name":"price","selector":"b"}]'
```

```json
[{"title":"Atlas","price":"$12"},{"title":"Birch","price":null}]
```

<details>
<summary><strong>CLI reference</strong> · Markdown, text, HTML, links, screenshots and PDF</summary>

| Task | Command |
| --- | --- |
| Read a saved page as Markdown | `crimson markdown - < page.html` |
| Get the HTML title | `crimson text https://example.com/ --selector title` |
| List links with their labels | `crimson links - < page.html` |
| Inspect HTML from a pipe | `crimson html - < page.html` |
| Run scripts on a trusted page | `crimson text - --live --selector main < app.html` |
| Capture a page | `crimson screenshot - -o page.png < page.html` |
| Export a PDF | `crimson pdf - -o page.pdf < page.html` |

</details>

The one-shot `text`, `html`, `links`, `markdown` and `extract` commands use static HTML unless you add `--live`. **Screenshots and PDFs run scripts by default.** JSONL, MCP and `/browse` default to `auto`, which can run scripts. To keep a read static, send `"mode":"static"` with the initial HTML or URL. Support for modern JavaScript, CSS and browser APIs is partial.

**On the experimental rendering branch**, one-shot PNG and PDF captures finish supported finite CSS animations. Use `--animations start` to sample the initial CSS frame. These commands can now save a partial frame when a script fails or a resource is unavailable. Check stderr, or add `--strict` to withhold output for detected script, stylesheet, font, image or timer problems. A strict success still cannot prove visual accuracy or hydration. Reads and interactive protocols keep their existing error behavior.

```sh
crimson screenshot https://example.org/ -o page.png --strict
crimson screenshot https://example.org/ -o page.png --public-assets
crimson screenshot https://shop.example/ -o shop.png --style-origin https://static.example --font-origin https://fonts.example
```

Use `--public-assets` when capturing a public HTTPS page that relies on third-party images, CSS or fonts. This lets the page contact other public HTTPS servers on port 443. Asset requests omit cookies, refuse redirects and respect the page’s resource policies. Third-party script execution remains restricted. This option is unavailable for local input, text extraction and sessions.

One-shot captures separate `DOMContentLoaded` from `window.load`. The host measures fonts and processes eligible eager images before signaling completion. Image listeners can inspect `complete`, `naturalWidth` and `naturalHeight` or replace `src`. If a callback changes the page, Crimson checks for new styles and images within the same [resource limits](SECURITY.md#unreleased-source-controls). A partial capture can still be missing dependencies.

When an external script fails, a default capture can still run independent scripts. A page with many small same-origin script files can continue past the initial 16 when time, bytes and execution slots allow. Crimson advances through scheduled work for up to 32 ticks or 1,000 ms of virtual time and checks for changes after font and image layout. It reports incomplete work on stderr. For example, if the page exceeds 16 scripted fetches, the capture skips the excess requests and reports `request_limit`. Use `--strict` to withhold partial images and PDFs. A script that exhausts the execution budget still stops the capture. Same-origin external scripts in one-shot network captures share a [bounded reserve](SECURITY.md) for expensive initialization.

On large documents, `querySelector` and `querySelectorAll` can look up matches in the host DOM and bring the matching elements and their ancestors into JavaScript on demand. These queries previously missed many elements without IDs beyond the first 512 DOM nodes.

The experimental build supports viewport queries through `matchMedia` and change listeners. Its `performance.getEntries*` queries expose the initial document navigation. The host measures response completion, then the page uses its virtual clock for readiness milestones. Resource, paint and user timing entries are unavailable.

For a narrower grant, `--font-origin` permits web fonts from one additional public HTTPS origin. The page’s font policy and the server’s CORS response must both allow the request. Use `--style-origin` separately for external stylesheets, even when the same server hosts both. Neither grant sends cookies or follows redirects.

### [Rendering results · f97dd8a](docs/rendering-f97dd8a/report.md)

**Live rendering still misses the 1% target.** We revisited [20 websites](docs/unseen-20/unseen-20.md) with two Crimson builds, blood-browser and Chromium. The new default returned **15/20** PNGs. All 15 carried partial-frame warnings. The [previous build](docs/rendering-6512bbd/report.md) returned 13/20 in this run. Chromium supplied 13 usable references.

The table compares the **11 live sites** with screenshots from every build and mode. All timings include network waits. The public assets mode allows anonymous requests for third-party CSS, images and fonts.

| Live capture | Median mismatch | Below 1% | Median time | Median peak RSS |
| --- | ---: | ---: | ---: | ---: |
| Previous · Default | 17.14% | 1/11 | 3,078.7 ms | 65.9 MiB |
| New · Default | 17.14% | 1/11 | 3,058.2 ms | 57.0 MiB |
| Previous · Public assets | 4.80% | 2/11 | 2,763.6 ms | 71.7 MiB |
| New · Public assets | 4.48% | 2/11 | 2,888.2 ms | 70.2 MiB |
| Blood Browser 0.1.12 | 1.30% | 5/11 | 1,932.9 ms | 401.4 MiB |

The new build captured all 13 sites with usable Chromium references. With public assets enabled, mismatch was below 1% on **2/13**, versus **7/13** for blood-browser. Both previously interrupted pages produced screenshots. Fly.io differed by 3.19% and Allbirds by 80.78%. The [full report](docs/rendering-f97dd8a/report.md) and [capture ledger](docs/rendering-f97dd8a/captures.csv) include partial images, access denials and timeouts. These results apply to the source build.

[Connect an MCP client](#connect-an-agent) · [Keep a page open](#keep-a-page-open) · [Run workers](#run-a-worker-pool) · [Build from source](#work-on-the-engine)

## Benchmarks

### January 2, 2027 · [Script execution and capture · f97dd8a](docs/rendering-f97dd8a/report.md)

On **14 saved pages** from the same set with scripts off and assets served locally, Crimson’s median mismatch stayed at 2.35%. Five improved and nine were unchanged. The new build captured in 119.4 ms at 47.2 MiB peak RSS. Blood Browser measured 0.69%, 195.4 ms and 282.9 MiB. The [balanced timing retest](docs/rendering-f97dd8a/repeat.csv) ran six more pairs per page. CSS-aware [visible text](docs/rendering-f97dd8a/text.csv) matched Chromium on 11/14 pages for Crimson and 14/14 for Blood Browser. Crimson flagged all three misses with resource warnings.

The [1,000-task replay](docs/rendering-f97dd8a/tasks.csv) scored **1,000/1,000** for Crimson and **958/1,000** for Blood Browser. Among 958 shared successes the median times were 8.74 ms and 15.94 ms respectively. This separate test checks selected answers in archived HTML, local apps and disposable authenticated sessions. Crimson reported 595 stylesheet warnings in 600 archived reads.

### January 2, 2027 · [Live capture and readiness](docs/rendering-6512bbd/report.md)

On **14 saved pages**, with scripts off and assets served locally, Crimson’s median mismatch stayed at 2.35%. Median capture time went from 138.9 ms to 144.5 ms and peak RSS from 48.7 MiB to 48.5 MiB. Blood Browser measured 0.69%, 224.5 ms and 282.2 MiB. Crimson’s CSS-aware [visible text](docs/rendering-6512bbd/text.csv) matched Chromium on 10/14 pages against 13/14 for Blood Browser. All four Crimson misses had warnings.

The separate [1,000-task replay](docs/rendering-6512bbd/tasks.csv) scored **1,000/1,000** for Crimson and **958/1,000** for Blood Browser. It checked selected answers on archived HTML, local applications and disposable authenticated sessions. Crimson issued 595 stylesheet warnings on 600 archived reads.

### January 2, 2027 · [Rendering and extraction follow-up](docs/rendering-d24c79c/report.md)

In the [20-site retest](docs/rendering-d24c79c/report.md), Crimson matched Chromium’s full visible text on **10 of 14** available snapshots. Blood Browser matched **13 of 14**. All four remaining Crimson misses had warnings. The ten pages without warnings matched exactly. This sample is too small to rule out silent errors elsewhere.

On the separate [1,000-task saved replay](docs/rendering-d24c79c/report.md#saved-1000-task-suite), both Crimson builds matched 1,000/1,000 visible answers and Blood Browser matched 957/1,000. Crimson flagged missing stylesheets on 595 reads. The suite used archived pages and local apps.

### January 2, 2027 · Earlier default visible text and rendering

[Source `9afc3cc`](https://github.com/nyfeblade/crimson-agent/tree/9afc3cc3f11a8a77c9d7cc6a628600ee305a46f8) · [Task and resource report](docs/agent-9afc3cc.md) · [Screenshot comparison](docs/capture-default.md) · [Every task](docs/9afc3cc-results.csv)

| Test | Crimson Agent | Blood Browser 0.1.12 |
| --- | ---: | ---: |
| **Default reads, visible text only** | **952/1,000** | **900/1,000** |
| Same run, either DOM or visible text | 952/1,000 | 902/1,000 |
| [Default reads on matching saved inputs](docs/9afc3cc-visible.csv) | 1000/1,000 | 958/1,000 |
| [Visible text from identical current HTML](docs/9afc3cc-responses.csv) | 597/600 | 555/600 |

In **this source build**, text, extracted fields and link labels use available CSS by default. Use `--dom` or `"visible":false` for legacy reads. Missing styles, pending timers and hidden targets can make results unreliable. On the saved replay, 595 replies warned about styles. With [strict checks](docs/9afc3cc-strict.csv) Crimson returned 401 answers, matched 401 and withheld 599. See [how to check a read](docs/AGENT-READS.md).

The 1,000 tasks include 600 public reads on 378 URLs, 300 local application workflows and 100 local authenticated sessions. Of 48 Crimson misses, 45 matched Chromium on the actual responses and three had no target. We kept all 48 misses. On the [729-task warm run](docs/agent-9afc3cc.md#warm-reads-with-and-without-css), median default latency changed from 2.925 to 3.047 ms, and median sampled RSS from 17.28 to 17.91 MiB.

**Packaging remains blocked.** The [unchanged gate](docs/9afc3cc-gate.json) recorded 18 failed checks, including the requirement that default reads still return every raw DOM answer. The installer delivers `0.4.5-preview`. See the [previous run](docs/agent-4347627.md) and [20-worker reuse results](docs/agent-9afc3cc.md#reused-react-workers).

### Earlier on January 1, 2027 · Verified edits and Enter

[Source `18a2892`](https://github.com/nyfeblade/crimson-agent/tree/18a2892eea52114f7596bac9272c2d8e51406d7d) · [Full report](docs/benchmarks.md#january-1-2027--crimson-agent-18a2892) · [1,000 tasks](docs/18a2892-results.csv) · [Edit samples](docs/18a2892-edits.csv) · [Release checks](docs/18a2892-gate.json)

**Packaging was blocked on this build.** Of the 16 previous failures, 6 cleared and 10 persisted. With 4 new failures, [that run recorded 14 failures](docs/benchmarks.md#release-decision--18a2892). The installer still delivers `0.4.5-preview`.

The new [`commit` request](https://github.com/nyfeblade/crimson-agent/blob/18a2892eea52114f7596bac9272c2d8e51406d7d/docs/COMMIT.md) verifies that a list gained exactly one item. It stops after filling if the requested change already happened. In [offline tests](docs/benchmarks.md#verified-list-edits-and-enter--18a2892) it verified **80/80 additions** across ten apps. Against Chromium, plain Enter went from 14 to **33 matching successes on 35 cases**. Crimson refused two cases. Incorrect successes fell from three to zero.

The scored test still uses separate fill, Enter and read calls. Enter accounted for 86.9% of [measured action CPU](docs/benchmarks.md#cpu-by-action-with-20-browsers--18a2892). In a [separate paired test](docs/benchmarks.md#does-the-new-request-save-cpu--18a2892), `commit` plus an independent read used 2.708 ms median CPU per edit versus 2.751 ms for three calls. All 2,880 React edits on each route matched. React still needed Enter every time. Neither route reached the 1.8 ms CPU goal.

| 20 concurrent React browsers | `500e1ca` | `18a2892` | Goal |
| --- | ---: | ---: | ---: |
| Median CPU per edit | 3.021 ms | 3.043 ms | <1.8 ms |
| Mean CPU per edit | 3.031 ms | 3.041 ms | <1.8 ms |
| Median edit latency | 7.24 ms | 7.16 ms | <10 ms |
| p95 edit latency | 12.86 ms | 12.49 ms | <10 ms |
| Largest process footprint | 16.45 MiB | 16.55 MiB | <20 MiB |

In the [repeat](docs/benchmarks.md#where-edit-time-goes--18a2892), median CPU per edit was 2.963 ms and p95 latency was 11.82 ms. The separate warm workload measured 250.9 correct reads/s versus 251.1 previously. Median warm RSS went from 17.16 to 17.20 MiB.

| Check | Crimson | Blood Browser |
| --- | ---: | ---: |
| Original benchmark | 955/1,000 | 905/1,000 |
| Default output against visible reference | 802/1,000 | 903/1,000 |
| [Visible text on identical inputs](docs/benchmarks.md#visible-text-on-identical-inputs--18a2892) | 1,000/1,000 | 958/1,000 |
| [Visible text on this run’s public HTML](docs/18a2892-current.csv) | 598/600 | 556/600 |

Crimson finished first on 902/905 shared passes. The visible replay uses `visible: true`. With `requireSettled: true` added, 401 answers matched and 599 were withheld. The archive lacks linked stylesheets, and some targets are hidden. These are recurring tasks on 378 public URLs and local fixtures.

Hydrogen returned 40/40 matching live reads, including 40 with pending work. The largest post-read RSS was 57.78 MiB. The test checks storefront fields and links without making purchases.

### December 30, 2026 · Preview and earlier candidate

[Preview report](docs/benchmarks.md#045-preview--30-december-2026) · [Preview CSV](docs/results.csv) · [Candidate report](docs/benchmarks.md#december-30-2026--crimson-agent-6c17860) · [Candidate CSV](docs/rill-results.csv) · [All runs](docs/benchmarks.md) · [24 runs and score calculator](#check-the-numbers)

**Apple M1 Pro · macOS 27.2.1 · Blood 0.0.25 · Blood Browser 0.1.12**

We ran the same 1,000 questions in two separate comparisons. The installer ships **0.4.5-preview**. In the tables below, “candidate” means [`6c17860`](https://github.com/nyfeblade/crimson-agent/tree/6c1786010d84a3279aff4e8a8769d8c013b32ded). It is source-only and [failed six release checks](#release-decision). Each run has its own Blood Browser measurements because the web and machine load change between runs.

[Task timings](#head-to-head) · [Visible text](#what-the-agent-actually-reads) · [React and memory](#speed-and-memory-under-load) · [Hydrogen vs Chromium](#hydrogen-storefront-vs-playwright-and-chromium) · [Release checks](#release-decision)

### What the 1,000 tasks cover

| Tasks | Inputs | What counts |
| ---: | --- | --- |
| 600 | 378 public URLs on 61 hosts, scripts off | Extract a specified answer such as a heading outline, table, link list or metadata. |
| 300 | 120 local TodoMVC workflows and 180 catalog, grid and inventory tasks | Run the application, perform the planned steps and check the final answer. |
| 100 | Five authenticated workflows × 20 disposable local identities | Check the answer and verify the expected sequence on the test server. |

A pass requires a complete normalized match to **either** saved reference, DOM or visible text. A response can pass while work is still pending. We use these cases during development and repeat workflows. The percentages describe this regression suite. They cannot predict success on unseen sites, OAuth, MFA or real customer accounts.

### Head to head

Counts include every first attempt. Time columns show **median / p95 in milliseconds** on the same tasks both browsers passed. The median is the middle result. About 95% of results finished within the p95 time.

**Public preview · 975/1,000 (97.5%) vs 925/1,000 (92.5%)**

| Workload | Crimson passed | Blood Browser passed | Both | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cold HTTPS | 575/600 | 525/600 | 523 | 146.50 / 423.64 | 494.85 / 920.61 |
| Local apps | 300/300 | 300/300 | 300 | 35.64 / 140.44 | 102.99 / 219.29 |
| Local sessions | 100/100 | 100/100 | 100 | 3.33 / 17.28 | 10.93 / 88.83 |
| Saved HTML¹ | 600/600 | 560/600 | 560 | 9.25 / 24.74 | 12.28 / 33.52 |

Crimson finished first on **903/923** shared passes. Blood Browser finished first on 20. Crimson alone passed 52, Blood Browser alone passed 2 and both missed 23. [Review the 25 Crimson misses](docs/benchmarks.md#what-happened-to-the-25-public-misses).

**Development candidate · 972/1,000 (97.2%) vs 919/1,000 (91.9%)**

| Workload | Crimson passed | Blood Browser passed | Both | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cold HTTPS | 572/600 | 519/600 | 519 | 137.58 / 379.63 | 367.83 / 671.97 |
| Local apps | 300/300 | 300/300 | 300 | 19.65 / 122.20 | 72.81 / 178.13 |
| Local sessions | 100/100 | 100/100 | 100 | 2.70 / 3.46 | 8.59 / 58.87 |
| Saved HTML¹ | 600/600 | 560/600 | 560 | 6.85 / 18.35 | 9.61 / 26.87 |

Crimson finished first on **908/919** shared passes. [Blood Browser won 11 races](docs/benchmarks.md#where-blood-browser-won), all on the public web. Crimson alone passed 53 and both missed 28. Crimson passed every question on [355/378 pages and 50/61 hosts](docs/benchmarks.md#how-concentrated-are-the-misses).

¹ Saved HTML is a separate replay of the 600 questions with the network removed. It adds no points. Cold HTTPS includes process startup, transfer, extraction and exit. Local timings start after MCP initialization and end at the final read. Answer checks and server verification happen afterward. Model inference, planning, retries and token use are outside these measurements.

<details>
<summary><strong>Network, engine time and deadlines</strong> · How fast is a correct answer?</summary>

The live runner also asked Crimson to return the decoded source for offline review. Serialization was timed. Storage and hashing happened afterward. The browsers made independent requests. A separate transfer control reached all 378 URLs in each run.

| Separate control | Preview median / p95 | Candidate median / p95 |
| --- | ---: | ---: |
| Network transfer | 106.41 / 391.11 ms | 125.36 / 445.35 ms |
| Already-running local reader | 4.17 / 17.69 ms | 2.646 / 11.545 ms |

Subtracting independent medians would give a misleading estimate of engine time. Use the saved HTML comparison to remove the network. For the candidate, process CPU on shared HTTPS successes was 17.29 / 33.74 ms versus Blood Browser’s 105.06 / 126.92 ms. Saved HTML used 4.97 / 16.20 ms versus 7.59 / 24.68 ms.

**Correct within the deadline**, including failures in the denominator, for the candidate comparison. Local rows start with a running client and include loading the app.

| Workload | Crimson ≤20 ms | Blood Browser ≤20 ms | Crimson ≤100 ms | Blood Browser ≤100 ms |
| --- | ---: | ---: | ---: | ---: |
| Cold HTTPS | 0/600 | 0/600 | 149/600 | 0/600 |
| Local apps | 160/300 | 0/300 | 270/300 | 226/300 |
| Local sessions | 100/100 | 79/100 | 100/100 | 99/100 |

[All deadlines, cold starts and tail latencies](docs/benchmarks.md#how-often-a-task-succeeds-within-a-time-budget) · [Timing and CPU methodology](docs/benchmarks.md#head-to-head-benchmark)

</details>

### What the agent actually reads

The table below covers the December 30 candidate. For the earlier default-read comparison, see [default visible reads](docs/agent-9afc3cc.md#what-a-default-read-returned).

Consider `<main><i hidden>$98</i><b>$24</b></main>`. Both prices are in the page’s document tree (DOM). Only **$24** is visible. A preview JSONL read of `main` returns `$98$24` without warning, even with `"visible":true`. The preview can ignore unknown options. For this markup, `main b` returns `$24`. On a live app, also check that the price has finished updating.

The candidate run records both references independently. **Blood Browser matched 99 more visible answers** on the original requests. The preview ledger lacks the separate fields needed for this breakdown.

| Candidate run | Crimson | Blood Browser |
| --- | ---: | ---: |
| Either complete answer | **972/1,000** | 919/1,000 |
| DOM match | **972/1,000** | 776/1,000 |
| Visible match | 818/1,000 | **917/1,000** |
| ↳ Public pages | 502/600 | 517/600 |
| ↳ Local apps | 216/300 | 300/300 |
| ↳ Local sessions | 100/100 | 100/100 |

One reply can match both references. [Scoring rules](docs/benchmarks.md#what-counts-as-a-correct-answer) · [Choose a build for visible reads](#choose-a-build)

<details>
<summary><strong>Did the page change, or did Crimson read it incorrectly?</strong></summary>

We gave Chromium the exact HTML received by Crimson with scripts and subresources disabled. This isolates DOM extraction from changing live responses.

| Public questions | Missed saved answer | Matched Chromium on same HTML | Selector missing in both |
| --- | ---: | ---: | ---: |
| Preview | 25/600 | 599/600 | 1 |
| Candidate | 28/600 | 598/600 | 2 |

Of the candidate’s 28 misses, 26 agreed with Chromium on the captured response. Two table selectors found nothing in either engine. All 28 remain misses. This check cannot establish what a running JavaScript application would display.

In another replay on **frozen** inputs, the candidate’s default reads matched 844/1,000 visible answers. CSS-aware reads matched 1,000/1,000, but 715 warned about missing stylesheets with external CSS downloads disabled. Strict reads withheld those 715 and returned 285 matching answers. Supplying local styles restored all 120 withheld local app workflows.

In a separate [32-site live check](docs/benchmarks.md#a-live-check-with-explicit-stylesheet-permissions) with stylesheet access, 19 matched the saved value, 8 were withheld and **5 differed without warning**. The saved digests cannot distinguish content changes from extraction errors. This is why a clean response still needs an application-specific check.

[Same-response checks](docs/benchmarks.md#accuracy-checks-and-limits) · [Frozen inputs](docs/benchmarks.md#visible-text-on-frozen-inputs) · [Strict reads](docs/benchmarks.md#what-strict-reads-withhold)

</details>

### Speed and memory under load

The warm reader ran **729 saved tasks three times**. Both Crimson builds returned 2,187 correct answers. Throughput divides the number of completed reads by summed execution time. The warm latency percentiles use the median of each task’s three runs. These figures exclude public network time.

The React test launched **20 browsers at once** for 24 rounds. Each browser filled a field, pressed Enter and read back the entire ordered list eight times. Every edit had to produce the expected list. These are separate campaigns against different controls.

| Crimson workload | Public preview | Candidate |
| --- | ---: | ---: |
| Warm reads per second | 164.4 | 257.885 |
| Warm read median / p95 | 4.17 / 17.69 ms | 2.646 / 11.545 ms |
| Warm reader median RSS | 19.44 MiB | 20.61 MiB |
| Verified React edits | 3,840/3,840 | 3,840/3,840 |
| Edit median / p95 | 10.70 / 21.34 ms | 5.64 / 9.78 ms |
| Edits under 10 ms | 1,690/3,840 | 3,662/3,840 |
| Slowest edit | 69.98 ms | 26.93 ms |
| Median footprint after loading React | 15.43 MiB | 13.57 MiB |
| Per-browser peak, median / p95 | 17.91 / 19.16 MiB | 14.88 / 15.99 MiB |
| Highest individual peak | 20.42 MiB | 17.03 MiB |
| Processes below 20 MiB throughout | 478/480 | 480/480 |

**Memory depends on the page.** Resident set size (RSS) measures memory held in RAM and can count shared pages more than once. React peaks use macOS physical footprint for each process. Those peaks occur at different times. The live storefront below used over 100 MiB per Crimson process tree.

<details>
<summary><strong>Blood Browser memory comparison, longer sessions and Enter</strong></summary>

Median process-tree RSS after the local read, in MiB, from each head-to-head comparison.

| Run | Crimson apps | Blood Browser apps | Crimson sessions | Blood Browser sessions |
| --- | ---: | ---: | ---: | ---: |
| Preview | 18.35 | 211.88 | 6.24 | 25.30 |
| Candidate | 14.94 | 207.43 | 5.50 | 25.27 |

In [longer React sessions](docs/benchmarks.md#how-memory-changes-in-a-long-session), the highest candidate peaks across four runs per workload were 18.44 MiB for 64 additions, 18.11 MiB for 256 add/check/remove cycles, 14.00 MiB for 256 toggles and 13.28 MiB for 256 input replacements. A separate long-lived static process matched 1,797/1,800 projected answers and peaked at 17.20 MiB.

**Where edit time goes.** In a separate 1,920-edit profile, Enter consumed 87.4% of action CPU, including JavaScript, DOM updates and layout. In a paired experiment on the candidate, combining fill, Enter and read into one MCP call reduced median elapsed time from 5.304 to 4.425 ms. The p95 rose from 8.656 to 8.769 ms. Both paths verified 3,840/3,840 edits. The release checks use the original three-call path.

[Preview concurrency](docs/benchmarks.md#20-concurrent-react-browsers) · [Warm reads](docs/benchmarks.md#warm-extraction-throughput) · [Candidate CPU and latency](docs/benchmarks.md#enter-and-react-performance) · [Combined Enter experiment](docs/benchmarks.md#combined-enter-experiment)

</details>

### Hydrogen storefront vs Playwright and Chromium

The candidate loaded four routes on [hydrogen.shop](https://hydrogen.shop/) ten times each with scripts enabled. **40/40 matched the requested fields. All 40 signaled pending work.** Playwright with Chromium finished sooner on every route by median cold time. Crimson used less resident memory.

| Route | Matches | Crimson cold | Chromium cold | Crimson RSS | Chromium RSS |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home | 10/10 | 1,448 ms | 421 ms | 111 MiB | 310 MiB |
| Products | 10/10 | 1,479 ms | 387 ms | 111 MiB | 314 MiB |
| V2 Snowboard | 10/10 | 1,496 ms | 391 ms | 114 MiB | 314 MiB |
| Privacy policy | 10/10 | 1,450 ms | 391 ms | 112 MiB | 300 MiB |

Cold times include startup and network. All time and memory values are medians. RSS is a process-tree snapshot after the read. The clients made independent requests. Chromium used `DOMContentLoaded`. Crimson checked the route and app initialization. The comparison required normalized body and main text, title, heading, link destinations including duplicates, and applicable current price, former price or policy text.

- **Links.** All 1,330 destinations matched. Default DOM labels matched 940/1,330. CSS-aware labels matched 1,330/1,330.
- **JavaScript.** Disabling scripts reduced body matches to 29/40, including 0/10 on the snowboard page.
- **Actions.** On 12 saved captures, six menu actions per page produced 72/72 verified transitions. Timers remained pending on 62. The test covered menu state only. It did not add to a cart, log in or buy anything.

[Storefront measurements](docs/benchmarks.md#hydrogen-storefront) · [Field-by-field results](docs/benchmarks.md#field-agreement-with-live-chromium) · [Click verification](docs/benchmarks.md#did-a-hydrogen-control-work)

### Release decision

**`6c17860` remains unreleased.** All six failed checks are below. The gate compares the exact candidate with [control `32d5a21`](https://github.com/nyfeblade/crimson-agent/commit/32d5a21f8737182cc10cd744817b9a698c37d876). The preview column gives historical context.

| Release check | Preview | Candidate | Required |
| --- | ---: | ---: | ---: |
| Exact DOM answers on captured responses | 599/600 | 598/600 | ≥599/600 |
| CPU per browser while editing | 30.42% | 35.65% | ≤18% |
| CPU per browser loading React | 33.96% | 31.49% | ≤20% |
| Median CPU per edit | 4.47 ms | 3.270 ms | ≤1.8 ms |
| Mean CPU per edit | — | 3.277 ms | ≤1.8 ms |
| Median warm RSS | 19.44 MiB | 20.609 MiB | ≤20.406 MiB |

The CPU series ran 18 rounds of 20 browsers. One fully occupied logical core is 100%. Each phase divides group CPU time by elapsed time and browser count. Finishing sooner can raise utilization even when an edit costs fewer CPU milliseconds. The gate checks both, along with latency, throughput, memory and accuracy. A dash indicates an unreported value. The gate uses unrounded measurements.

[Release rules](docs/RELEASE-GATE.md) · [Exact measurements and binary hashes](docs/benchmarks.md#release-decision) · [Preview CPU](docs/benchmarks.md#cpu-per-browser)

### Check the numbers

<details>
<summary><strong>All 24 published 1,000-task runs</strong> · Scores, speed wins and raw data</summary>

Each row links to its report and one CSV. Scores are out of 1,000. The speed column counts Crimson wins over shared passes. These runs reuse questions, so adding them together would overstate coverage.

| Report | Crimson | Blood Browser | Crimson faster | Data |
| --- | ---: | ---: | ---: | --- |
| [18a2892](docs/benchmarks.md#january-1-2027--crimson-agent-18a2892) | 955 | 905 | 902/905 | [CSV](docs/18a2892-results.csv) |
| [500e1ca](docs/benchmarks.md#january-1-2027--crimson-agent-500e1ca) | 955 | 904 | 892/904 | [CSV](docs/500e1ca-results.csv) |
| [d6d22ae](docs/benchmarks.md#january-1-2027--crimson-agent-d6d22ae) | 956 | 904 | 896/904 | [CSV](docs/d6d22ae-results.csv) |
| [c002b9a](docs/benchmarks.md#january-1-2027--crimson-agent-c002b9a) | 957 | 906 | 903/906 | [CSV](docs/c002b9a-results.csv) |
| [5a6f273](docs/benchmarks.md#january-1-2027--crimson-agent-5a6f273) | 957 | 906 | 901/906 | [CSV](docs/5a6f273-results.csv) |
| [9ec5c97](docs/benchmarks.md#december-31-2026--crimson-agent-9ec5c97) | 958 | 906 | 896/906 | [CSV](docs/9ec5c97-results.csv) |
| [5bc6626](docs/benchmarks.md#december-31-2026--crimson-agent-5bc6626) | 958 | 907 | 893/907 | [CSV](docs/5bc6626-results.csv) |
| [6c17860](docs/benchmarks.md#december-30-2026--crimson-agent-6c17860) | 972 | 919 | 908/919 | [CSV](docs/rill-results.csv) |
| [9c3d4df](docs/benchmarks.md#december-30-2026--crimson-agent-9c3d4df) | 718 | 707 | 582/641 | [CSV](docs/quill-results.csv) |
| [4eb494d](docs/benchmarks.md#december-30-2026--crimson-agent-4eb494d) | 973 | 919 | 913/919 | [CSV](docs/jet-results.csv) |
| [1c3f23d](docs/benchmarks.md#december-30-2026--crimson-agent-1c3f23d) | 972 | 920 | 913/920 | [CSV](docs/orbit-results.csv) |
| [b45d682](docs/benchmarks.md#december-30-2026--crimson-agent-b45d682) | 972 | 921 | 915/921 | [CSV](docs/fair-results.csv) |
| [098e3f6](docs/benchmarks.md#december-30-2026--crimson-agent-098e3f6) | 962 | 915 | 884/908 | [CSV](docs/session-results.csv) |
| [019dd10](docs/benchmarks.md#december-30-2026--crimson-agent-019dd10) | 971 | 920 | 910/920 | [CSV](docs/turn-results.csv) |
| [Parsing and guarded reads](docs/benchmarks.md#december-30-2026--javascript-parsing-string-offsets-and-guarded-extraction) | 974 | 922 | 907/922 | [CSV](docs/runtime-results.csv) |
| [Compact properties](docs/benchmarks.md#december-30-2026--compact-javascript-properties-and-combined-enter) | 974 | 921 | 916/921 | [CSV](docs/compact-results.csv) |
| [Profile-guided build](docs/benchmarks.md#december-30-2026--profile-guided-build-and-css-link-labels) | 972 | 922 | 918/921 | [CSV](docs/profiled-results.csv) |
| [JavaScript and sessions](docs/benchmarks.md#december-30-2026--javascript-execution-and-session-reliability) | 975 | 923 | 922/923 | [CSV](docs/candidate-results.csv) |
| [Enter and Hydrogen](docs/benchmarks.md#december-30-2026--enter-and-hydrogen) | 969 | 916 | 907/916 | [CSV](docs/enter-results.csv) |
| [Launch candidate 0.4.6-dev](docs/benchmarks.md#launch-candidate-046-dev--30-december-2026) | 967 | 921 | 891/914 | [CSV](docs/launch-results.csv) |
| [Module loading](docs/benchmarks.md#module-loading-memory-and-launch-readiness--30-december-2026) | 975 | 923 | 923/923 | [CSV](docs/pace-results.csv) |
| [Actions and visible text](docs/benchmarks.md#agent-actions-and-visible-text--30-december-2026--unreleased) | 976 | 924 | 914/924 | [CSV](docs/proof-results.csv) |
| [Unreleased candidate](docs/benchmarks.md#unreleased-candidate--30-december-2026) | 978 | 927 | 918/927 | [CSV](docs/drive-results.csv) |
| [0.4.5 preview](docs/benchmarks.md#045-preview--30-december-2026) | 975 | 925 | 903/923 | [CSV](docs/results.csv) |

The dip at `9c3d4df` included 268 Crimson timeouts. The next run recorded zero. Both browsers recovered as public pages became reachable again, so these two runs cannot isolate the effect of a networking change.

Three other reports describe individual experiments with [session reuse](docs/benchmarks.md#december-30-2026--session-reuse-and-link-destinations), [offline checks](docs/benchmarks.md#december-30-2026--offline-follow-up) and [combining Enter calls](docs/benchmarks.md#december-30-2026--combined-enter-experiment).

</details>

<details>
<summary><strong>Recalculate the scores and the shared timing medians with Python 3</strong></summary>

Run this from the repository root. It reads the published CSVs without opening a browser. To check an older run, substitute its filename without the `.csv` extension. Each row is one task. The `visible` status is also a pass. Each candidate ledger also records which reference each result matched.

```sh
python3 - <<'PY'
import csv
from statistics import median

for name in ("results", "rill-results", "5bc6626-results", "9ec5c97-results", "5a6f273-results", "c002b9a-results", "d6d22ae-results", "500e1ca-results", "18a2892-results"):
    with open(f"docs/{name}.csv", newline="") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == len({r["id"] for r in rows}) == 1000
    print(name)
    for engine in ("crimson", "blood"):
        passed = sum(r[engine + "_status"] in ("ok", "visible") for r in rows)
        print(engine, "passed", passed)
        if engine + "_visible_match" in rows[0]:
            print(engine, "visible", sum(int(r[engine + "_visible_match"]) for r in rows))
    both = [r for r in rows if r["outcome"] in ("Faster", "Slower")]
    wins = sum(float(r["crimson_ms"]) < float(r["blood_ms"]) for r in both)
    print("Crimson faster", wins, "of", len(both))
    for group in ("web", "spa", "auth"):
        shared = [r for r in both if r["category"] == group]
        times = [median(float(r[k]) for r in shared) for k in ("crimson_ms", "blood_ms")]
        print(group, "shared", len(shared), "median ms", *(round(t, 3) for t in times))
PY
```

The most recent run should print **955 vs 905** and **902/905 faster** for `18a2892-results`. Compare the other files with the rows in the archive above. The ledgers let you audit scores and task times. Repeating the full campaign also requires the original fixtures, recorded responses and measurement harness. Those materials are outside this checkout.

</details>

## Tests

[Candidate `18a2892`](docs/benchmarks.md#january-1-2027--crimson-agent-18a2892) passed **1,763/1,763** tests with runtime scrubbing. Its profiled binary also passed integration and Playwright CDP checks. See the [keyboard, WebDriver and list edit checks](docs/benchmarks.md#verified-list-edits-and-enter--18a2892).

[Candidate `500e1ca`](docs/benchmarks.md#january-1-2027--crimson-agent-500e1ca) passed **1,747/1,747** tests with runtime scrubbing. Its profiled binary also passed integration and Playwright CDP checks. The [JavaScript probes](docs/benchmarks.md#javascript-execution-checks--500e1ca) matched Node in 576 comparison and 18 array-cycle cases.

[Candidate `d6d22ae`](docs/benchmarks.md#january-1-2027--crimson-agent-d6d22ae) passed **1,743/1,743** tests with runtime scrubbing. Its profiled binary also passed integration and Playwright CDP checks. The [JavaScript probes](docs/benchmarks.md#what-a-single-enter-callback-costs--d6d22ae) matched Node in 576 comparison and 18 array-cycle cases.

[Candidate `c002b9a`](docs/benchmarks.md#january-1-2027--crimson-agent-c002b9a) passed **1,740/1,740** tests with runtime scrubbing, including the HTML and JavaScript changes. Its profiled executable passed the integration suite, including [stylesheet loading checks](https://github.com/nyfeblade/crimson-agent/blob/c002b9aabeb03f42c5c97f4c0f579220d4142356/tests/loopback_styles.py).

The [preview](docs/benchmarks.md#build-and-limits) passed **1,548 standalone agent tests** and **1,904 full-engine tests** with runtime scrubbing. The suites overlap. [Build `6c17860`](docs/benchmarks.md#release-decision) passed **1,715/1,715** scrubbed tests with no lint findings. [Build `5bc6626`](docs/benchmarks.md#december-31-2026--crimson-agent-5bc6626) passed **1,725/1,725** with scrubbing and no lint findings. [Build `9ec5c97`](docs/benchmarks.md#december-31-2026--crimson-agent-9ec5c97) passed **1,727/1,727** with scrubbing and no lint findings. All 1,000 generated indexed property cases agreed with Node and the previous build. [Build `5a6f273`](docs/benchmarks.md#january-1-2027--crimson-agent-5a6f273) passed **1,732/1,732** with scrubbing and no lint findings. These counts are separate from benchmark tasks and release criteria.

<details>
<summary><strong>Correctness checks and known gaps</strong> · JavaScript, prices, links, clicks and automation</summary>

These candidate checks reuse some inputs. Each row answers a different question. None increases the 1,000-task score.

| Question | Evidence |
| --- | --- |
| Do scripts behave like the reference? | 960/960 generated JavaScript comparisons and [711/711 object checks](docs/benchmarks.md#javascript-object-semantics) matched. [Classic scripts](docs/benchmarks.md#global-variables-in-classic-scripts) matched Chromium on 36/36 targeted cases but 212/225 in the broader set. |
| Can we detect a delayed update? | On the same 141 cases over JSONL and MCP, each returned 112 final matches and flagged 29 pending. The CLI subset returned 10 matches and 5 pending. [No unflagged mismatches in these fixtures](docs/benchmarks.md#readiness-and-delayed-changes). |
| Can we avoid stale prices? | From 100 synthetic cases, default reads matched 80 and flagged 20. Waiting for the specific update matched 100/100. [Missing stylesheet checks](docs/benchmarks.md#a-missing-price-stylesheet) met 320/320 expectations on 16 fixtures. |
| Are links labeled correctly? | On [23 saved documents](docs/benchmarks.md#offline-documentation-links), normalized labels matched 4,226/4,259 by default and 4,259/4,259 with CSS. 21 pages warned about missing styles. |
| Do clicks reach the right control? | [120/120 styled workflows](docs/benchmarks.md#styled-controls-and-covered-targets) passed, including 110 expected clicks. In 48 synthetic cases Crimson activated 24 uncovered controls and refused 24 covered ones, matching Chromium’s geometry and behavior. |
| How fast are jQuery workflows? | [72/72 timing wins](docs/benchmarks.md#accuracy-checks-and-limits) across 12 tasks for the candidate, median 28.05 vs 73.93 ms. The [preview](docs/benchmarks.md#additional-app-controls) also won 72/72, median 47.55 vs 92.44 ms. |
| Did keyboard and protocol behavior change? | [95 replies across 23 keyboard scenarios](docs/benchmarks.md#release-decision) matched the earlier build. Local Playwright, Puppeteer and Selenium checks passed. Three Codex MCP probes covered inline text, an allowed HTTPS title and a denied origin. |

</details>

<details>
<summary><strong>What runs locally</strong> · Unit tests, integration tests and release checks</summary>

[Build the source](#work-on-the-engine) first. The [Makefile](Makefile) enables `BLOOD_RT_SCRUB=1`. `make test` checks and lints the source, then runs the Blood tests. `make integration` exercises the built CLI with synthetic documents and local servers.

| Integration coverage | Test sources |
| --- | --- |
| Installer, CLI output, protocol framing, revisions and MCP | [Installer](tests/install.py), [smoke](tests/smoke.py), [protocol](tests/verify.py), [driver](tests/driver.py), [fixture](tests/site.mjs) |
| Delayed edits, table captions, module loading and opt-in source capture | [Readiness](tests/readiness.py), [captions](tests/caption.py), [modules](tests/modules.py), [source](tests/source.py) |
| Controlled form actions, branch isolation and cookie lifetimes | [Documents](tests/documents.py), [branches](tests/branches.py), [sessions](tests/session_checks.py) |
| HTTPS checks, request negotiation and response handling | [HTTPS](tests/https_check.c), [headers](tests/negotiate.py), [policy](tests/response_policy.py) |
| Worker crashes, deadlines and macOS permissions | [Worker pool](tests/pool_test.py), [permissions](tests/permissions.py) |

`make test-release-gate` exercises the [checker](tests/release_gate.py) with test data. To evaluate a real build, [`make release-gate`](docs/RELEASE-GATE.md) requires the measurement bundle and both original executables. Passing the checker’s own tests cannot qualify a browser for release.

The [118-case visible-text check](tests/visible_text.cjs) uses Playwright Core with a local Chromium installation. Run `CB=/path/to/18a2892 BASE=/path/to/500e1ca node tests/visible_text.cjs` from this checkout. Both paths must point to built executables. Set `PW` to the Playwright Core package path if it is outside the project.

Optional [migration tests](tests/compat.py) use `CB=./bin/crimson BB=blood-browser python3 tests/compat.py` with Blood Browser 0.1.12. The [Playwright and price checks](#automation-compatibility-on-main) run separately.

</details>

## Choose a build

Run `crimson --version`. Multiple source builds can report `0.4.6-dev`, so record the commit too.

| Build | How to get it | When to use it |
| --- | --- | --- |
| `0.4.5-preview` | Installer, npx, downloads or Docker | Read known fields from trusted static pages. Hidden text and placeholders can appear in successful replies. |
| `main` | [Build from source](#work-on-the-engine) | Try [CSS-aware extraction, readiness checks and action receipts](docs/AGENT-READS.md). Check warnings and verify the effect of each action. |
| `18a2892` | [Build this exact candidate](#try-the-measured-candidate) | Try verified list edits and form handling. This build failed the release gate. |
| `500e1ca` | [Earlier source](https://github.com/nyfeblade/crimson-agent/tree/500e1ca14d14d48b632b8e73e3640b7a7a671675) | Test the JavaScript execution changes. This build failed the release gate. |
| `d6d22ae` | [Earlier source](https://github.com/nyfeblade/crimson-agent/tree/d6d22aefe899cf384cff56eb09549b4ad3751616) | Test input updates and array conversion. This build failed the release gate. |
| `c002b9a` | [Earlier source](https://github.com/nyfeblade/crimson-agent/tree/c002b9aabeb03f42c5c97f4c0f579220d4142356) | Test linked CSS in local apps and guard early style reads. This build failed the release gate. |
| `5a6f273` | [Earlier source](https://github.com/nyfeblade/crimson-agent/tree/5a6f2736f58481dacb3769055acecb879d5a1e87) | Test hidden targets, busy regions and CSS projection. This build failed the release gate. |
| `9ec5c97` | [Earlier source](https://github.com/nyfeblade/crimson-agent/tree/9ec5c97e032decc4f5472284c9628b616bfe8c9c) | Test JavaScript indexed property access. This build failed the release gate. |
| `5bc6626` | [Earlier source](https://github.com/nyfeblade/crimson-agent/tree/5bc6626aee16d9bb3ccccd79c08677c522b2e775) | Test lower SVG memory use and VM changes. This build failed the release gate. |
| `6c17860` | [Earlier source](https://github.com/nyfeblade/crimson-agent/tree/6c1786010d84a3279aff4e8a8769d8c013b32ded) | Withhold provisional reads and test script limits. This build failed the release gate. |

**The eight development candidates support strict reads.** Pair [`--visible` and `--require-settled`](https://github.com/nyfeblade/crimson-agent/blob/18a2892eea52114f7596bac9272c2d8e51406d7d/README.md#reject-a-provisional-result) or use [`"visible":true` and `"requireSettled":true`](https://github.com/nyfeblade/crimson-agent/blob/18a2892eea52114f7596bac9272c2d8e51406d7d/docs/AGENT-READS.md#check-a-result-before-using-it) over JSONL or MCP. Treat `not_ready` and `stylesheet_unavailable` as an unknown value. These options grant no additional network access.

If the candidate reports `script_limit`, it discards the interrupted page. Check for external effects before retrying. A success reply alone cannot prove a price is current or a transaction completed.

## Connect an agent

**Source candidate** · [Verify a list edit with `commit`](docs/COMMIT.md). Works over MCP and JSONL with a matching candidate build.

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

## Automation compatibility on main

The source build supports a subset of Playwright over CDP, one page per connection. [The local test](tests/playwright.cjs) reads by selector and heading role, replaces text twice, checks a primary click and verifies the result after reload. Partial selections, full pointer and keyboard input, password fills and arbitrary promise waits remain unsupported. Check every interaction before depending on it.

Run `node tests/playwright.cjs ./bin/crimson` with `playwright-core` available. The optional [price comparison](tests/prices.cjs) also requires Playwright’s Chromium. Run `CB="$PWD/bin/crimson" node tests/prices.cjs` to compare 100 synthetic cases locally. To include the installed preview, run `PUB="$(command -v crimson)" CB="$PWD/bin/crimson" node tests/prices.cjs`. The `*_TARGETED` rows wait for a specific ready field. They are reported separately from the broad reads. Chromium supplies the reference only. Neither test changes Crimson’s runtime dependencies.

## Native networking on main

<details>
<summary><strong>Identity, connection reuse, cookies and rate limits</strong></summary>

These behaviors describe the source build. The public downloads predate these changes.

- HTTP, JavaScript and CDP expose the same Crimson identity. `navigator.webdriver` identifies automation. The default visible viewport is 1280 × 720.
- The system libcurl bridge verifies certificates and hostnames, requires TLS 1.2+ and requests HTTP/2 where supported. The connection can negotiate HTTP/1.1.
- Within a command, anonymous document and resource reads can reuse an HTTPS connection on the same host and port. Cookie-bearing requests, script fetches and POSTs get fresh connections. The worker closes the connection before returning the result.
- JSONL and MCP sessions keep cookies in memory until reset or exit. Use one process per trust boundary. Crimson imports no browser profile.
- A document response of 429 or 503 with a valid future `Retry-After` returns `retryAfterSeconds`. The session blocks early navigation to that origin and retains the deadline across resets. Coordinate waits across processes and HTTP jobs. Subresources may follow different rules.
- A 403 stays a refusal. Crimson never schedules automatic replay or retries with a different browser engine.

</details>

## Agent tools in the source build

- [Inspect a page and confirm a change](docs/AGENT-READS.md) with stable control references and before-and-after observations. Document mode follows server links with scripts off. Submitting a form requires exact, one-use permission. Verify server state separately.
- [Branch and replay a trial](docs/SESSIONS.md) with the Python client. Children can explore private copies of a trusted local page. The parent retains network authority. Copies do not create independent server accounts.
- [Check the active route or readiness flag](docs/AGENT-READS.md#check-a-live-application) after module loading. Confirm the effect of a click before continuing.

## Work on the engine

Building from source requires [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25). On macOS arm64 with Clang and Make installed, run the following from the repository root. Integration checks also need Python 3 and Node.js. Use Python 3.10+ for the release checker.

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

The candidate and main share a version label. To try the exact source from the [latest comparison](docs/rendering-f97dd8a/report.md), run these commands on macOS arm64 with the build tools above, Python 3 and LLVM’s matching `llvm-profdata`. This uses a new checkout and leaves the installed preview in place.

```sh
git clone https://github.com/nyfeblade/crimson-agent.git crimson-trial
cd crimson-trial
git switch --detach f97dd8a749c76206656f8dae9d24b93ad22e2ee9
make profiled
./bin/crimson-profiled --version
```

Check how the candidate handles a missing stylesheet with two offline reads.

```sh
./bin/crimson-profiled --offline-sandbox <<'JSON'
{"op":"text","mode":"static","visible":true,"requireSettled":true,"selector":"main","html":"<style>@import 'prices.css';</style><main>$99</main>"}
{"op":"text","mode":"static","visible":true,"requireSettled":true,"selector":"main","html":"<style>.was{display:none}</style><main><s class=was>$99</s><b>$24</b></main>"}
JSON
```

The first read should return `stylesheet_unavailable` with no result. The second should return `$24` because the supplied CSS hides the old price. Both responses say `verified: false`. A visible text result still needs a check against the page state. For live actions, confirm a specific state change after the click. The [Hydrogen check](docs/benchmarks.md#did-a-hydrogen-control-work) shows why a router’s ready flag alone is insufficient. Locally trained binaries can differ from the measured executable.

Before packaging, run the [release gate](docs/RELEASE-GATE.md) against the exact candidate and its paired measurements. The gate checks work completed, CPU cost, memory, latency, throughput and answer accuracy.

Start with the [CLI and protocol adapters](apps/crimson-agent/), the [JavaScript VM](pkg/js/), or the [page engine](pkg/engine/). The repository contains the agent and its transitive engine packages. The desktop host lives in [crimson-browser](https://github.com/nyfeblade/crimson-browser).

[MIT license](LICENSE) · [Third-party notices](notices/THIRD-PARTY-NOTICES.md) · [Security](SECURITY.md)
