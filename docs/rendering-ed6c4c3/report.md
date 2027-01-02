# Crimson Agent resource loading and page lifecycle

January 2, 2027 · [Source ed6c4c3](https://github.com/nyfeblade/crimson-agent/tree/ed6c4c3ae49b9fe7914712f74b00bf50c7f5718d) · [Control f97dd8a](https://github.com/nyfeblade/crimson-agent/tree/f97dd8a749c76206656f8dae9d24b93ad22e2ee9) · macOS arm64 · Blood 0.0.25

[Capture ledger](captures.csv) · [Timing retest](repeat.csv) · [Visible text](text.csv) · [1,000 tasks](tasks.csv) · [Versions and binary hashes](run.json)

Crimson wrote screenshots for **13/13** sites with a usable Chromium reference. The previous build exported **13/13**. Mismatch was below 1% on **1/13** by default and **1/13** with `--public-assets`. The target was below 1% on every site.

On the **13 sites** with comparable captures from all four Crimson runs, default mismatch went from **26.81% to 26.81%**. With the same public asset permissions on both builds, it went from **6.04% to 6.04%**. These medians exclude failed captures. The table for each build also includes pages recovered in this run.

We revisited the [original 20 sites](../unseen-20/unseen-20.md). These sites informed the work, so they are a regression set. We ran the exact binary from the [preceding report](../rendering-f97dd8a/report.md) alongside the new build.

## Live visits

We attempted every site once per build and mode with an empty profile and a 15-second deadline. The starting order rotated across sites and reversed on alternate sites. We report medians for mismatch, time and memory. Live times include network waits. Both Crimson modes restrict third-party scripts.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous · Default | 13 | 26.81% | 1 | 13 | 2,702.9 ms | 66.2 MiB |
| New · Default | 13 | 26.81% | 1 | 13 | 3,426.0 ms | 65.3 MiB |
| Previous · Public assets | 13 | 6.04% | 1 | 13 | 2,603.3 ms | 72.4 MiB |
| New · Public assets | 13 | 6.04% | 1 | 13 | 2,968.0 ms | 89.5 MiB |

### Paired changes

For each permission setting, we subtracted the previous result from the current one on each of the same sites. A negative change means lower cost or fewer mismatched pixels. The median change can differ from the difference of the medians above.

| Mode | Metric | Lower | Same | Higher | Median change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Default | Mismatch | 1 | 12 | 0 | +0.00 pp |
| Default | Wall time | 3 | 0 | 10 | +107.01 ms |
| Default | Peak RSS | 3 | 0 | 10 | +1.81 MiB |
| Public assets | Mismatch | 1 | 12 | 0 | +0.00 pp |
| Public assets | Wall time | 5 | 0 | 8 | +30.32 ms |
| Public assets | Peak RSS | 3 | 0 | 10 | +0.84 MiB |

Mismatch changes are in percentage points. One visit per mode cannot establish a sustained speed difference.

### Same sites across all builds

These sites also had blood-browser screenshots. Chromium supplied the reference.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous · Default | 13 | 26.81% | 1 | 13 | 2,702.9 ms | 66.2 MiB |
| New · Default | 13 | 26.81% | 1 | 13 | 3,426.0 ms | 65.3 MiB |
| Previous · Public assets | 13 | 6.04% | 1 | 13 | 2,603.3 ms | 72.4 MiB |
| New · Public assets | 13 | 6.04% | 1 | 13 | 2,968.0 ms | 89.5 MiB |
| blood-browser | 13 | 0.81% | 9 | 9 | 1,876.1 ms | 404.9 MiB |
| Chromium | 13 | Reference | — | 0 | 1,558.5 ms | 517.0 MiB |

### Coverage by build

Each row below includes all usable comparisons for that build. This includes recovered pages even when they were slow or visually inaccurate. Partial frames count toward mismatch. Failed captures receive no artificial mismatch score.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous · Default | 13 | 26.81% | 1 | 13 | 2,702.9 ms | 66.2 MiB |
| New · Default | 13 | 26.81% | 1 | 13 | 3,426.0 ms | 65.3 MiB |
| Previous · Public assets | 13 | 6.04% | 1 | 13 | 2,603.3 ms | 72.4 MiB |
| New · Public assets | 13 | 6.04% | 1 | 13 | 2,968.0 ms | 89.5 MiB |
| blood-browser | 13 | 0.81% | 9 | 9 | 1,876.1 ms | 404.9 MiB |
| Chromium | 13 | Reference | — | 0 | 1,558.5 ms | 517.0 MiB |

### Every live visit


| Site | Previous | New | Previous public | New public | blood-browser | Chromium |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Resend](https://resend.com/) | 0.10% † | 0.10% † | 0.10% † | 0.10% † | 0.26% † | PNG |
| [Allbirds](https://www.allbirds.com/) | 80.78% † | 80.78% † | 80.78% † | 80.78% † | 0.17% † | PNG |
| [WebAIM](https://webaim.org/) | 8.76% † | 8.76% † | 1.31% † | 1.31% † | 0.81% | PNG |
| [Ableton](https://www.ableton.com/en/) | 81.41% † | 81.41% † | 14.07% † | 14.07% † | 0.60% † | PNG |
| [US EPA](https://www.epa.gov/) | 3.92% † | 3.92% † | 3.92% † | 3.92% † | 1.30% | PNG |
| [Cal.com](https://cal.com/) | 6.04% † | 6.04% † | 6.04% † | 6.04% † | 0.93% † | PNG |
| [Kottke](https://kottke.org/) | 8.35% † | 8.27% † | 4.49% † | 4.45% † | 4.00% † | PNG |
| [Sonos](https://www.sonos.com/en-us/home) | Partial | Partial | Partial | Partial | Pending | HTTP 403 |
| [Godot](https://godotengine.org/) | Partial | Partial | Partial | Partial | Pending | timeout |
| [SBB](https://www.sbb.ch/en) | HTTP 403 | HTTP 403 | HTTP 403 | HTTP 403 | Pending | HTTP 403 |
| [Tailscale](https://tailscale.com/) | 79.51% † | 79.51% † | 71.89% † | 71.89% † | 0.50% † | PNG |
| [Smithsonian Magazine](https://www.smithsonianmag.com/) | HTTP 403 | HTTP 403 | HTTP 403 | HTTP 403 | PNG | HTTP 403 |
| [Basecamp](https://basecamp.com/) | 30.05% † | 30.05% † | 30.05% † | 30.05% † | 0.87% † | PNG |
| [NYC.gov](https://www.nyc.gov/) | Redirect blocked | Redirect blocked | Redirect blocked | Redirect blocked | Pending | HTTP 403 |
| [Letterboxd](https://letterboxd.com/) | HTTP 403 | HTTP 403 | HTTP 403 | HTTP 403 | timeout | HTTP 403 |
| [Fly.io](https://fly.io/) | 3.19% † | 3.19% † | 3.19% † | 3.19% † | 0.46% † | PNG |
| [Design Museum](https://designmuseum.org/) | 89.34% † | 89.34% † | 89.34% † | 89.34% † | 2.90% | PNG |
| [PostHog](https://posthog.com/) | 40.31% † | 40.31% † | 20.56% † | 20.56% † | 5.56% † | PNG |
| [Omakase](https://omakase.in/) | HTTP 403 | HTTP 403 | HTTP 403 | HTTP 403 | Pending | HTTP 403 |
| [Teenage Engineering](https://teenage.engineering/) | 26.81% † | 26.81% † | 2.66% † | 2.66% † | 0.15% | PNG |

† Partial or pending result. A PNG without a score has no usable Chromium reference. Each row in the [ledger](captures.csv) records the attempted visit, outcome and any available measurements.


| Build | PNG files | Warnings on PNGs | No PNG | Scorable |
| --- | ---: | ---: | ---: | ---: |
| Previous · Default | 15 | 15 | 5 | 13 |
| New · Default | 15 | 15 | 5 | 13 |
| Previous · Public assets | 15 | 15 | 5 | 13 |
| New · Public assets | 15 | 15 | 5 | 13 |
| blood-browser | 19 | 14 | 1 | 13 |
| Chromium | 19 | 0 | 1 | 13 |

## Reading the results

The new lifecycle corrected the controlled image cases. **It did not improve median live mismatch.** On 13 shared sites, only Kottke’s mismatch changed, by less than 0.05 percentage points. All 15 Crimson screenshots in either mode had partial-frame warnings. Of 20 attempts in each mode, four returned HTTP 403 and one stopped at a redirect. Chromium returned six HTTP 403 responses and timed out on Godot. Blood-browser timed out on Letterboxd.

The new public asset mode took 2,968.0 ms at the median versus 2,603.3 ms previously. Median peak RSS rose from 72.4 to 89.5 MiB. Allbirds went from 158.6 to 199.2 MiB while the hero remained missing at 80.78% mismatch. The previous warning about 16 script URLs disappeared on that page, but a script and an image were still unavailable. Resend stopped at the new time budget with no measurable pixel gain.

The archived Allbirds page starts with transparent hero content. The saved Chromium DOM contains an inline opacity change on that content. The first version of this lifecycle work also failed a reduced selector test with an anonymous element after 600 siblings. This is a separate compatibility gap. The captures cannot establish which script, dependency or mutation was responsible on the live page.

## What changed

- One-shot PNG and PDF captures now enter the interactive state before dispatching `DOMContentLoaded`. The host handles the initial eligible images and font layout before completing the document and dispatching `window.load`. This delays virtual timer advancement during the first resource pass. It does not simulate asynchronous network timing.
- Decoded results determine `img.complete`, `naturalWidth` and `naturalHeight` for observed image elements. Listeners can change `src`, request a new image or update the page. Failed decodes can fire `error`. An image taking up space in layout does not count as a successful decode.
- The host checks for newly needed styles and images after callbacks. Captures have up to eight discovery passes, 32 image event deliveries, 16 images, 8 MiB of encoded image data and 8,388,608 decoded pixels per page. Newly discovered web fonts share the existing limits. The scheduler ranks painted resources ahead of offscreen candidates even when a long list of images appears earlier in the document.
- Captures with more than 16 eligible external script URLs can admit additional same-origin groups if the host has time and bytes left. A page can still be truncated. The execution cap remains 64 external scripts. VM interruption remains fatal. [Resource limits and network permissions](../../SECURITY.md#unreleased-source-controls) apply across all passes.

### A controlled comparison with Chromium

A loopback page registered a load listener and measured a 100 × 80 image. The previous build sent the measurement before requesting the image. It reported a 150 px placeholder height and undefined image completion and natural dimensions. The new build requested the image first and reported a height of 80 px, matching Chromium.

In five fixtures we compared the actual image requests, completion events, document state, decoded dimensions, computed display, box height and all 8,000 RGBA pixels with a fresh Chromium page. The five cases covered a load listener, a geometry read, four successive image sources, an offscreen fixed-size image and an invalid PNG. All five matched on the checked outcomes. The invalid PNG produced a warning and strict mode refused it.

**A remaining ordering difference** is that Chromium can finish a parser-discovered image before or after `DOMContentLoaded`. Crimson runs that event first. The comparison requires both the DOM event and the expected image events before `window.load` and checks the actual trace. Separate tests cover a stylesheet added during `window.load` and a source-changing callback that never settles.

To repeat the [local tests](../../tests/capture_ready.py) with an installed Playwright and Chromium, run the following command. Omit `--chromium` for the Crimson-only checks.

```sh
python3 tests/capture_ready.py ./bin/crimson-profiled --chromium
```

These tests cover the one-shot capture path. They do not establish compatibility with arbitrary JavaScript, equivalent network scheduling, support for every kind of image listener or a shared lifecycle across all interactive protocols.

### Reproducing a public asset capture

```sh
crimson screenshot https://example.org/ --width 1280 --height 800 --public-assets -o page.png
```

Remove `--public-assets` to test the default. The opt-in allows anonymous public HTTPS requests on port 443 for CSS, images and CORS-checked fonts. Add `--strict` to withhold detected partial frames. A successful PNG cannot prove that the page works. See [security limits](../../SECURITY.md).

## Saved inputs

The saved runs give each renderer the same previously captured HTML, disable page scripts and resolve asset URLs against a loopback server. They isolate layout and paint. They cannot test hydration or erase differences introduced when saving an asset. Each result uses three fresh runs per page, then the median across pages. A page must have comparable captures in all rounds and for every listed engine.

### Snapshots from the 20-site set

14 of 20 pages were comparable. 15 of 42 current Crimson captures on those pages reported partial results.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous · Default | 14 | 2.35% | 3 | 5 | 118.6 ms | 47.8 MiB |
| New · Default | 14 | 2.35% | 3 | 5 | 119.4 ms | 48.7 MiB |
| blood-browser | 14 | 0.67% | 10 | 0 | 192.2 ms | 284.8 MiB |
| Chromium | 14 | Reference | — | 0 | 414.0 ms | 443.6 MiB |


| Page | Previous Δ | Default Δ | blood-browser Δ | Previous ms | Default ms | Previous MiB | Default MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Resend | 0.10% | 0.10% | 0.26% | 375.8 | 379.0 | 96.7 | 96.7 |
| Allbirds | 0.20% | 0.20% | 0.17% | 690.9 | 686.1 | 130.0 | 130.0 |
| WebAIM | 1.31% | 1.31% | 0.81% | 49.5 | 50.2 | 22.0 | 22.5 |
| Ableton | 5.17% | 5.17% | 0.58% | 310.9 | 310.7 | 46.8 | 46.6 |
| US EPA | 1.15% | 1.15% | 1.29% | 114.5 | 117.8 | 52.4 | 53.2 |
| Cal.com | 5.84% | 5.84% | 0.73% | 157.8 | 158.6 | 48.3 | 48.5 |
| Kottke | 4.73% | 4.73% | 0.65% | 192.6 | 194.6 | 47.2 | 48.8 |
| Sonos | No comparison | — | — | — | — | — | — |
| Godot | 2.03% | 2.03% | 1.46% | 72.8 | 74.0 | 43.2 | 43.3 |
| SBB | No comparison | — | — | — | — | — | — |
| Tailscale | 0.76% | 0.76% | 0.50% | 100.4 | 102.1 | 44.7 | 42.5 |
| Smithsonian Magazine | No comparison | — | — | — | — | — | — |
| Basecamp | 3.65% | 3.65% | 0.70% | 117.5 | 119.4 | 65.8 | 62.9 |
| NYC.gov | No comparison | — | — | — | — | — | — |
| Letterboxd | No comparison | — | — | — | — | — | — |
| Fly.io | 3.19% | 3.19% | 0.46% | 119.7 | 119.4 | 33.8 | 32.9 |
| Design Museum | 1.42% | 1.42% | 1.04% | 109.5 | 113.1 | 56.6 | 56.4 |
| PostHog | 12.37% | 12.37% | 2.72% | 532.6 | 531.7 | 64.4 | 64.3 |
| Omakase | No comparison | — | — | — | — | — | — |
| Teenage Engineering | 2.66% | 2.66% | 0.15% | 74.9 | 76.1 | 39.9 | 39.9 |


### Familiar pages

14 of 15 pages were comparable. 12 of 42 current Crimson captures on those pages reported partial results.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous · Default | 14 | 0.47% | 14 | 4 | 81.9 ms | 34.9 MiB |
| New · Default | 14 | 0.47% | 14 | 4 | 82.5 ms | 34.4 MiB |
| blood-browser | 14 | 0.63% | 10 | 0 | 147.4 ms | 231.8 MiB |
| Chromium | 14 | Reference | — | 0 | 344.2 ms | 395.3 MiB |


| Page | Previous Δ | Default Δ | blood-browser Δ | Previous ms | Default ms | Previous MiB | Default MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Linear | 0.88% | 0.88% | 0.71% | 177.9 | 171.0 | 53.0 | 56.5 |
| Raycast | 0.46% | 0.46% | 0.56% | 87.7 | 88.9 | 41.8 | 42.5 |
| Hydrogen shop | 0.38% | 0.38% | 0.07% | 205.8 | 206.4 | 43.4 | 43.6 |
| Hydrogen product | 0.55% | 0.55% | 0.21% | 188.4 | 190.3 | 36.8 | 36.6 |
| Hydrogen privacy | 0.44% | 0.44% | 0.79% | 39.1 | 39.2 | 20.4 | 21.0 |
| Stripe | 0.46% | 0.46% | 0.89% | 83.8 | 86.1 | 40.0 | 40.4 |
| Vercel | 0.70% | 0.70% | 0.25% | 86.0 | 86.9 | 51.1 | 51.3 |
| Product Hunt | No comparison | — | — | — | — | — | — |
| GitHub | 0.45% | 0.45% | 0.48% | 308.3 | 307.3 | 132.7 | 132.4 |
| MDN · CSS Grid | 0.46% | 0.46% | 3.67% | 80.0 | 78.8 | 33.0 | 32.2 |
| Python | 0.75% | 0.75% | 0.54% | 60.7 | 60.6 | 28.5 | 27.8 |
| Wikipedia | 0.47% | 0.47% | 1.48% | 52.0 | 52.5 | 28.4 | 28.9 |
| GOV.UK | 0.41% | 0.41% | 0.52% | 46.5 | 46.9 | 27.3 | 27.4 |
| Hacker News | 0.84% | 0.84% | 1.84% | 41.6 | 41.2 | 24.2 | 23.4 |
| Example Domain | 0.87% | 0.87% | 3.37% | 31.1 | 30.6 | 18.3 | 18.9 |

### Same websites, different inputs

These columns compare the new build to Chromium on each input. The live and saved pages can differ in content, overlays and animation state. A smaller error on a snapshot helps prioritize investigation, but it cannot establish how many pixels were caused by script execution.

| Site | Live default | Live public assets | Saved | Previous saved requests | New saved requests |
| --- | ---: | ---: | ---: | ---: | ---: |
| Resend | 0.10% | 0.10% | 0.10% | 23 | 23 |
| Allbirds | 80.78% | 80.78% | 0.20% | 16 | 16 |
| WebAIM | 8.76% | 1.31% | 1.31% | 18 | 18 |
| Ableton | 81.41% | 14.07% | 5.17% | 12 | 12 |
| US EPA | 3.92% | 3.92% | 1.15% | 38 | 38 |
| Cal.com | 6.04% | 6.04% | 5.84% | 20 | 20 |
| Kottke | 8.27% | 4.45% | 4.73% | 23 | 23 |
| Sonos | — | — | — | — | — |
| Godot | — | — | 2.03% | 23 | 23 |
| SBB | — | — | — | — | — |
| Tailscale | 79.51% | 71.89% | 0.76% | 18 | 18 |
| Smithsonian Magazine | — | — | — | — | — |
| Basecamp | 30.05% | 30.05% | 3.65% | 71 | 71 |
| NYC.gov | — | — | — | — | — |
| Letterboxd | — | — | — | — | — |
| Fly.io | 3.19% | 3.19% | 3.19% | 10 | 10 |
| Design Museum | 89.34% | 89.34% | 1.42% | 8 | 8 |
| PostHog | 40.31% | 20.56% | 12.37% | 15 | 15 |
| Omakase | — | — | — | — | — |
| Teenage Engineering | 26.81% | 2.66% | 2.66% | 19 | 19 |

The loopback server saw **314 requests before and 314 now**, summing the per-page medians. This includes the document request. The live run did not intercept traffic or measure network time separately.

### Mismatch across pages

Each page has equal weight in the mean. Large errors can move the mean even when the median stays the same.

| Set | Pages | Improved | Unchanged | Worse | Previous mean | Current mean | blood-browser mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live default | 13 | 1 | 12 | 0 | 35.27% | 35.27% | 1.42% |
| Live with public assets | 13 | 1 | 12 | 0 | 25.26% | 25.26% | 1.42% |
| Saved | 14 | 0 | 14 | 0 | 3.19% | 3.19% | 0.82% |
| Familiar | 14 | 0 | 14 | 0 | 0.58% | 0.58% | 1.10% |

### What each engine requested

The [resource ledger](resources.csv) compares unique local asset URLs on saved pages, excluding HTML and unsuccessful server responses. Counts below sum the first round across all comparable pages. The ledger includes all three rounds. An unmatched URL might be an offscreen image or an alternative source, so the counts alone do not measure correctness.

| Engine | Assets requested | Also requested by Chromium | CSS only in Chromium | Images only in Chromium | Fonts only in Chromium | Other only in Chromium |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous | 288 | 288 | 4 | 172 | 27 | 0 |
| New | 288 | 288 | 4 | 172 | 27 | 0 |
| blood-browser | 474 | 470 | 0 | 21 | 0 | 0 |
| Chromium | 491 | 491 | 0 | 0 | 0 | 0 |

## Capture timing retest

We ran the two Crimson binaries six more times on each of the 14 saved pages from the 20-site set. Each build ran first three times per page. 168 of the 168 PNGs matched their build’s first capture byte for byte. [Individual timings](repeat.csv) are separate from the main results.

| Median | Previous | Default | Lower on | Median per-page change |
| --- | ---: | ---: | ---: | ---: |
| Time to PNG (ms) | 117.80 | 118.41 | 5/14 | +0.09% |
| Peak RSS (MiB) | 48.28 | 48.57 | 4/14 | +0.34% |

The last column compares each page before taking the median. Local replay omits the cost of retrieving and executing live scripts.

## Visible text

The saved page’s Chromium `body.innerText` is the reference. We collapse whitespace and require an exact ordered match in all three runs. Timing includes wrong answers. The first row compares visible text. The other two exercise extraction modes with different visibility rules.

| Crimson | blood-browser | Pages | Crimson exact | blood-browser exact | Crimson median | blood-browser median | Crimson misses without warnings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| CSS-aware | eval innerText | 14 | 10 | 13 | 29.19 ms | 124.72 ms | 0 |
| CSS-aware | extract body | 14 | 10 | 0 | 29.14 ms | 25.50 ms | 0 |
| Static | extract body | 14 | 1 | 0 | 6.54 ms | 26.12 ms | 0 |

Crimson’s CSS-aware reads differed on US EPA, Kottke, Basecamp, Teenage Engineering.

Crimson missed 4 pages. Of these, 0 had at least one incorrect read without a warning. The three trials for a page share a reference. A warning means a resource was unavailable and cannot establish whether the answer was wrong. This sample is too small to estimate the silent error rate on new sites.

## Saved 1,000-task suite

We replayed 600 extraction tasks from 378 archived HTML responses, 300 application workflows and 100 authenticated sessions with disposable accounts. This is a local regression suite. It did not visit 1,000 live sites. The read path uses static structured extraction without external assets. We compared each selected answer with its recorded visible reference. A successful authenticated run also required a verified grant. Time and RSS use only tasks that all three builds passed.

| Group | Shared successes | Default correct | Previous correct | blood-browser correct | Default ms | Previous ms | blood-browser ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Saved reads | 558 | 600/600 | 600/600 | 558/600 | 7.03 | 7.00 | 10.11 |
| Local apps | 299 | 300/300 | 300/300 | 299/300 | 17.98 | 18.04 | 78.77 |
| Sessions | 100 | 100/100 | 100/100 | 100/100 | 2.68 | 2.69 | 9.01 |
| All tasks | 957 | 1000/1000 | 1000/1000 | 957/1000 | 7.72 | 7.69 | 13.16 |

Crimson reported 595 stylesheet warnings on the archived reads. The candidate marked its projected answers as unverified. We compared them with the references separately. The task score does not measure screenshot completeness.

Local apps had median end-of-task process tree RSS of 14.48 MiB on the new build, 14.59 MiB on the previous build and 208.98 MiB on blood-browser.

Authenticated sessions had median end-of-task process tree RSS of 6.02 MiB on the new build, 5.94 MiB on the previous build and 24.95 MiB on blood-browser.

## Measurement details

- Apple M1 Pro, macOS arm64, on AC power with Low Power Mode off at startup. The binaries were Crimson Agent built with Blood 0.0.25, blood-browser 0.1.12 and Chromium 161.0.8219.4. The candidate weighs 8,077,766 bytes (7.70 MiB). [Exact hashes](run.json) identify the two Crimson binaries despite their shared development version.
- Captures used a 1280 × 800 viewport at 1×. A pixel counts if any RGB channel differs from Chromium by more than 32 after compositing over white. Less than 1% means fewer than 10,240 mismatched pixels. The ledger also includes two-pixel edge F1 and luminance SSIM.
- The cold CLI timing includes process startup and exit. The blood-browser command used `--wait-until load --animations finish` and the same 15-second timeout. Chromium’s timer ends at screenshot receipt after load, up to three seconds for fonts and visible images, finite CSS animation completion and two frames. Peak RSS sums process memory sampled approximately every 2 ms. Sampling can miss peaks and summing can double count shared memory.
- Live requests used separate profiles and ordinary browser behavior. We did not retry failed visits, dismiss consent banners or replace unavailable sites. Sites can change between visits. A single live run cannot separate network latency from execution cost or establish a performance trend. No browser produced any part of another browser’s screenshot.
- The optimized build passed its offline workload. Profile generation reported zero stale functions and 1,970 unprofiled functions. All 1,948 unit tests passed with `BLOOD_RT_SCRUB=1`. Check, lint, integration, Playwright CDP and tests for the release checker passed. The full package release gate was not run. This development build has no independent security audit.
