# Crimson Agent resource loading and page lifecycle

January 2, 2027 · [Source 42b81bf](https://github.com/nyfeblade/crimson-agent/tree/42b81bf8a387a45c5ed2eb9f56687e28a0e0cc28) · [Control f97dd8a](https://github.com/nyfeblade/crimson-agent/tree/f97dd8a749c76206656f8dae9d24b93ad22e2ee9) · macOS arm64 · Blood 0.0.25

[Capture ledger](captures.csv) · [Timing retest](repeat.csv) · [Visible text](text.csv) · [1,000 tasks](tasks.csv) · [Asset experiment](restricted.csv) · [Versions and binary hashes](run.json)

Crimson wrote screenshots for **12/13** sites with a usable Chromium reference. The previous build exported **13/13**. Mismatch was below 1% on **1/13** by default and **1/13** with `--public-assets`. The target was below 1% on every site.

On the **12 sites** with comparable captures from all four Crimson runs, default mismatch went from **17.78% to 17.78%**. With the same public asset permissions on both builds, it went from **5.27% to 5.31%**. These medians exclude failed captures. The table for each build also includes pages recovered in this run.

We revisited the [original 20 sites](../unseen-20/unseen-20.md). These sites informed the work, so they are a regression set. We ran the exact binary from the [earlier control run](../rendering-f97dd8a/report.md) alongside the new build.

## Live visits

We attempted every site once per build and mode with an empty profile and a 15-second deadline. The starting order rotated across sites and reversed on alternate sites. We report medians for mismatch, time and memory. Live times include network waits. Both Crimson modes restrict third-party scripts.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous · Default | 12 | 17.78% | 1 | 12 | 2,834.6 ms | 61.9 MiB |
| New · Default | 12 | 17.78% | 1 | 12 | 2,609.0 ms | 61.7 MiB |
| Previous · Public assets | 12 | 5.27% | 1 | 12 | 2,460.1 ms | 69.6 MiB |
| New · Public assets | 12 | 5.31% | 1 | 12 | 2,830.5 ms | 73.8 MiB |

### Paired changes

For each permission setting, we subtracted the previous result from the current one on each of the same sites. A negative change means lower cost or fewer mismatched pixels. The median change can differ from the difference of the medians above.

| Mode | Metric | Lower | Same | Higher | Median change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Default | Mismatch | 0 | 11 | 1 | +0.00 pp |
| Default | Wall time | 6 | 0 | 6 | +42.82 ms |
| Default | Peak RSS | 4 | 0 | 8 | +1.10 MiB |
| Public assets | Mismatch | 0 | 11 | 1 | +0.00 pp |
| Public assets | Wall time | 3 | 0 | 9 | +95.04 ms |
| Public assets | Peak RSS | 4 | 0 | 8 | +1.98 MiB |

Mismatch changes are in percentage points. One visit per mode cannot establish a sustained speed difference.

### Same sites across all builds

These sites also had blood-browser screenshots. Chromium supplied the reference.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous · Default | 12 | 17.78% | 1 | 12 | 2,834.6 ms | 61.9 MiB |
| New · Default | 12 | 17.78% | 1 | 12 | 2,609.0 ms | 61.7 MiB |
| Previous · Public assets | 12 | 5.27% | 1 | 12 | 2,460.1 ms | 69.6 MiB |
| New · Public assets | 12 | 5.31% | 1 | 12 | 2,830.5 ms | 73.8 MiB |
| blood-browser | 12 | 0.74% | 8 | 7 | 2,426.6 ms | 376.0 MiB |
| Chromium | 12 | Reference | — | 0 | 1,422.5 ms | 502.5 MiB |

### Coverage by build

Each row below includes all usable comparisons for that build. This includes recovered pages even when they were slow or visually inaccurate. Partial frames count toward mismatch. Failed captures receive no artificial mismatch score.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous · Default | 13 | 26.81% | 1 | 13 | 2,855.2 ms | 66.9 MiB |
| New · Default | 12 | 17.78% | 1 | 12 | 2,609.0 ms | 61.7 MiB |
| Previous · Public assets | 13 | 6.04% | 1 | 13 | 2,806.9 ms | 71.3 MiB |
| New · Public assets | 12 | 5.31% | 1 | 12 | 2,830.5 ms | 73.8 MiB |
| blood-browser | 13 | 0.67% | 9 | 8 | 2,690.8 ms | 407.7 MiB |
| Chromium | 13 | Reference | — | 0 | 1,498.3 ms | 512.4 MiB |

### Every live visit


| Site | Previous | New | Previous public | New public | blood-browser | Chromium |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Resend](https://resend.com/) | 0.10% † | 0.10% † | 0.10% † | 0.10% † | 0.26% † | PNG |
| [Allbirds](https://www.allbirds.com/) | 80.78% † | request_limit | 80.78% † | request_limit | 0.17% † | PNG |
| [WebAIM](https://webaim.org/) | 8.76% † | 8.76% † | 1.31% † | 1.31% † | 0.81% | PNG |
| [Ableton](https://www.ableton.com/en/) | 81.41% † | 81.41% † | 14.07% † | 14.07% † | 0.60% † | PNG |
| [US EPA](https://www.epa.gov/) | 3.92% † | 3.92% † | 3.92% † | 3.92% † | 1.30% | PNG |
| [Cal.com](https://cal.com/) | 6.04% † | 6.04% † | 6.04% † | 6.04% † | 0.67% † | PNG |
| [Kottke](https://kottke.org/) | 7.93% † | 8.28% † | 4.50% † | 4.58% † | 4.02% † | PNG |
| [Sonos](https://www.sonos.com/en-us/home) | Partial | Partial | Partial | Partial | Pending | HTTP 403 |
| [Godot](https://godotengine.org/) | Partial | Partial | Partial | Partial | Pending | timeout |
| [SBB](https://www.sbb.ch/en) | HTTP 403 | HTTP 403 | HTTP 403 | HTTP 403 | Pending | HTTP 403 |
| [Tailscale](https://tailscale.com/) | 79.51% † | 79.51% † | 71.89% † | 71.89% † | 0.50% † | PNG |
| [Smithsonian Magazine](https://www.smithsonianmag.com/) | HTTP 403 | HTTP 403 | HTTP 403 | HTTP 403 | PNG | HTTP 403 |
| [Basecamp](https://basecamp.com/) | 30.03% † | 30.03% † | 30.03% † | 30.03% † | 0.81% † | PNG |
| [NYC.gov](https://www.nyc.gov/) | Redirect blocked | Redirect blocked | Redirect blocked | Redirect blocked | Pending | HTTP 403 |
| [Letterboxd](https://letterboxd.com/) | HTTP 403 | HTTP 403 | HTTP 403 | HTTP 403 | timeout | HTTP 403 |
| [Fly.io](https://fly.io/) | 3.19% † | 3.19% † | 3.19% † | 3.19% † | 0.46% † | PNG |
| [Design Museum](https://designmuseum.org/) | 89.35% † | 89.35% † | 89.35% † | 89.35% † | 3.63% | PNG |
| [PostHog](https://posthog.com/) | 38.32% † | 38.32% † | 19.06% † | 19.06% † | 5.48% | PNG |
| [Omakase](https://omakase.in/) | HTTP 403 | HTTP 403 | HTTP 403 | HTTP 403 | Pending | HTTP 403 |
| [Teenage Engineering](https://teenage.engineering/) | 26.81% † | 26.81% † | 2.66% † | 2.66% † | 0.15% | PNG |

† Partial or pending result. A PNG without a score has no usable Chromium reference. Each row in the [ledger](captures.csv) records the attempted visit, outcome and any available measurements.


| Build | PNG files | Warnings on PNGs | No PNG | Scorable |
| --- | ---: | ---: | ---: | ---: |
| Previous · Default | 15 | 15 | 5 | 13 |
| New · Default | 14 | 14 | 6 | 12 |
| Previous · Public assets | 15 | 15 | 5 | 13 |
| New · Public assets | 14 | 14 | 6 | 12 |
| blood-browser | 19 | 13 | 1 | 13 |
| Chromium | 19 | 0 | 1 | 13 |

## Reading the results

**This build regressed live capture coverage.** The [first lifecycle revision](../rendering-ed6c4c3/report.md) produced a partial Allbirds image. In this run the control did too, with 80.78% mismatch. The selector build instead stopped at `request_limit` on both visits after approximately 11 seconds. A local page with 17 scripted fetches reproduced this failure. The server received the first 16, and Crimson exited without a screenshot. This explains the failure mode without establishing which script triggered it on Allbirds.

Excluding Allbirds would give a misleading impression of progress. Across the 12 sites where all builds produced comparable images, 11 had unchanged mismatch in each mode, and Kottke got slightly worse. Public asset capture took longer on nine of the 12. All 14 PNGs per mode had partial-frame warnings. Four additional requests returned HTTP 403, and one redirect was blocked. Chromium returned six HTTP 403 responses and timed out on Godot. Blood Browser timed out on Letterboxd.

On Tailscale the headline, controls and text align closely. Chromium shows a consent dialog and dims the page while Crimson shows neither. On Design Museum the Chromium screenshot shows both a photograph and a dialog. Crimson shows a gray area below the header. The corresponding mismatches were 71.89% and 89.35% with public assets enabled. We scored the entire viewport and did not interact with the consent controls.

## What changed

- One-shot PNG and PDF captures now enter the interactive state before dispatching `DOMContentLoaded`. The host handles the initial eligible images and font layout before completing the document and dispatching `window.load`. This delays virtual timer advancement during the first resource pass. It does not simulate asynchronous network timing.
- Decoded results determine `img.complete`, `naturalWidth` and `naturalHeight` for observed image elements. Listeners can change `src`, request a new image or update the page. Failed decodes can fire `error`. An image taking up space in layout does not count as a successful decode.
- The host checks for newly needed styles and images after callbacks. Captures have up to eight discovery passes, 32 image event deliveries, 16 images, 8 MiB of encoded image data and 8,388,608 decoded pixels per page. Newly discovered web fonts share the existing limits. The scheduler ranks painted resources ahead of offscreen candidates even when a long list of images appears earlier in the document.
- Captures with more than 16 eligible external script URLs can admit additional same-origin groups if the host has time and bytes left. A page can still be truncated. The execution cap remains 64 external scripts. VM interruption remains fatal. [Resource limits and network permissions](../../SECURITY.md#unreleased-source-controls) apply across all passes.

- On large documents, the host supplies selector matches outside the initial 512-node JavaScript snapshot. Only the matching elements and the required ancestors need new JavaScript records. On the previous build, the same selector worked after 10 empty siblings and failed after 600 or 2,000.
- After measuring the first revision, we shortened the time allowed for extra script groups and kept background pixels deferred when only DOM images could be observed by script. Timer callbacks can cause another discovery pass.

### A controlled comparison with Chromium

A loopback page registered a load listener and measured a 100 × 80 image. The previous build sent the measurement before requesting the image. It reported a 150 px placeholder height and undefined image completion and natural dimensions. The new build requested the image first and reported a height of 80 px, matching Chromium.

In six fixtures we compared the actual image requests, completion events, document state, decoded dimensions, computed display, box height and all 8,000 RGBA pixels with a fresh Chromium page. The six cases covered a scoped query for an image after 2,000 siblings, a load listener, a geometry read, four successive image sources, an offscreen fixed-size image and an invalid PNG. All six matched on the checked outcomes. The invalid PNG produced a warning and strict mode refused it.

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
| Previous · Default | 14 | 2.35% | 3 | 5 | 119.5 ms | 47.1 MiB |
| New · Default | 14 | 2.35% | 3 | 5 | 119.9 ms | 48.5 MiB |
| blood-browser | 14 | 0.67% | 10 | 0 | 192.6 ms | 286.9 MiB |
| Chromium | 14 | Reference | — | 0 | 420.1 ms | 440.8 MiB |


| Page | Previous Δ | Default Δ | blood-browser Δ | Previous ms | Default ms | Previous MiB | Default MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Resend | 0.10% | 0.10% | 0.26% | 378.3 | 381.8 | 96.9 | 96.2 |
| Allbirds | 0.20% | 0.20% | 0.17% | 687.2 | 703.7 | 129.8 | 129.8 |
| WebAIM | 1.31% | 1.31% | 0.81% | 51.4 | 54.0 | 21.9 | 22.7 |
| Ableton | 5.17% | 5.17% | 0.58% | 312.9 | 311.0 | 46.2 | 46.2 |
| US EPA | 1.15% | 1.15% | 1.29% | 114.2 | 113.8 | 52.4 | 50.8 |
| Cal.com | 5.84% | 5.84% | 0.73% | 159.8 | 162.0 | 47.3 | 48.8 |
| Kottke | 4.73% | 4.73% | 0.65% | 195.2 | 193.7 | 46.9 | 48.1 |
| Sonos | No comparison | — | — | — | — | — | — |
| Godot | 2.03% | 2.03% | 1.46% | 74.6 | 71.4 | 43.6 | 42.5 |
| SBB | No comparison | — | — | — | — | — | — |
| Tailscale | 0.76% | 0.76% | 0.50% | 102.4 | 101.6 | 44.8 | 44.6 |
| Smithsonian Magazine | No comparison | — | — | — | — | — | — |
| Basecamp | 3.65% | 3.65% | 0.70% | 117.9 | 118.6 | 62.7 | 65.1 |
| NYC.gov | No comparison | — | — | — | — | — | — |
| Letterboxd | No comparison | — | — | — | — | — | — |
| Fly.io | 3.19% | 3.19% | 0.46% | 121.0 | 121.1 | 32.6 | 33.0 |
| Design Museum | 1.42% | 1.42% | 1.04% | 111.9 | 109.3 | 58.0 | 56.0 |
| PostHog | 12.37% | 12.37% | 2.72% | 535.2 | 535.8 | 63.9 | 64.4 |
| Omakase | No comparison | — | — | — | — | — | — |
| Teenage Engineering | 2.66% | 2.66% | 0.15% | 76.2 | 77.3 | 39.5 | 39.3 |


### Familiar pages

14 of 15 pages were comparable. 12 of 42 current Crimson captures on those pages reported partial results.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous · Default | 14 | 0.47% | 14 | 4 | 84.6 ms | 34.6 MiB |
| New · Default | 14 | 0.47% | 14 | 4 | 83.6 ms | 34.4 MiB |
| blood-browser | 14 | 0.63% | 10 | 0 | 151.0 ms | 231.5 MiB |
| Chromium | 14 | Reference | — | 0 | 360.3 ms | 395.6 MiB |


| Page | Previous Δ | Default Δ | blood-browser Δ | Previous ms | Default ms | Previous MiB | Default MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Linear | 0.88% | 0.88% | 0.71% | 178.3 | 170.0 | 56.5 | 56.3 |
| Raycast | 0.46% | 0.46% | 0.56% | 88.2 | 87.2 | 42.1 | 41.8 |
| Hydrogen shop | 0.38% | 0.38% | 0.07% | 209.2 | 209.2 | 44.2 | 43.3 |
| Hydrogen product | 0.55% | 0.55% | 0.21% | 188.7 | 189.4 | 36.1 | 36.0 |
| Hydrogen privacy | 0.44% | 0.44% | 0.79% | 42.2 | 41.0 | 21.2 | 20.4 |
| Stripe | 0.46% | 0.46% | 0.89% | 86.1 | 84.9 | 40.1 | 40.4 |
| Vercel | 0.70% | 0.70% | 0.25% | 87.5 | 88.1 | 51.4 | 51.5 |
| Product Hunt | No comparison | — | — | — | — | — | — |
| GitHub | 0.45% | 0.45% | 0.48% | 311.3 | 311.4 | 132.9 | 132.9 |
| MDN · CSS Grid | 0.46% | 0.46% | 3.67% | 83.1 | 82.3 | 33.0 | 32.8 |
| Python | 0.75% | 0.75% | 0.54% | 63.9 | 63.1 | 28.5 | 28.6 |
| Wikipedia | 0.47% | 0.47% | 1.48% | 52.5 | 53.0 | 29.2 | 29.1 |
| GOV.UK | 0.41% | 0.41% | 0.52% | 47.6 | 48.7 | 27.5 | 27.2 |
| Hacker News | 0.84% | 0.84% | 1.84% | 43.2 | 52.1 | 23.3 | 23.4 |
| Example Domain | 0.87% | 0.87% | 3.37% | 31.8 | 33.0 | 18.6 | 18.6 |

### Same websites, different inputs

These columns compare the new build to Chromium on each input. The live and saved pages can differ in content, overlays and animation state. A smaller error on a snapshot helps prioritize investigation, but it cannot establish how many pixels were caused by script execution.

| Site | Live default | Live public assets | Saved | Previous saved requests | New saved requests |
| --- | ---: | ---: | ---: | ---: | ---: |
| Resend | 0.10% | 0.10% | 0.10% | 23 | 23 |
| Allbirds | — | — | 0.20% | 16 | 16 |
| WebAIM | 8.76% | 1.31% | 1.31% | 18 | 18 |
| Ableton | 81.41% | 14.07% | 5.17% | 12 | 12 |
| US EPA | 3.92% | 3.92% | 1.15% | 38 | 38 |
| Cal.com | 6.04% | 6.04% | 5.84% | 20 | 20 |
| Kottke | 8.28% | 4.58% | 4.73% | 23 | 23 |
| Sonos | — | — | — | — | — |
| Godot | — | — | 2.03% | 23 | 23 |
| SBB | — | — | — | — | — |
| Tailscale | 79.51% | 71.89% | 0.76% | 18 | 18 |
| Smithsonian Magazine | — | — | — | — | — |
| Basecamp | 30.03% | 30.03% | 3.65% | 71 | 71 |
| NYC.gov | — | — | — | — | — |
| Letterboxd | — | — | — | — | — |
| Fly.io | 3.19% | 3.19% | 3.19% | 10 | 10 |
| Design Museum | 89.35% | 89.35% | 1.42% | 8 | 8 |
| PostHog | 38.32% | 19.06% | 12.37% | 15 | 15 |
| Omakase | — | — | — | — | — |
| Teenage Engineering | 26.81% | 2.66% | 2.66% | 19 | 19 |

The loopback server saw **314 requests before and 314 now**, summing the per-page medians. This includes the document request. The live run did not intercept traffic or measure network time separately.

### Mismatch across pages

Each page has equal weight in the mean. Large errors can move the mean even when the median stays the same.

| Set | Pages | Improved | Unchanged | Worse | Previous mean | Current mean | blood-browser mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live default | 12 | 0 | 11 | 1 | 31.28% | 31.31% | 1.56% |
| Live with public assets | 12 | 0 | 11 | 1 | 20.51% | 20.52% | 1.56% |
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

### Would requesting the missing files close the gap?

For each saved document, we ran Chromium four more times with scripts disabled. The same local server first offered every saved file. Then it returned HTTP 404 for image URLs missing from Crimson’s first successful request list, then for missing fonts alone, then for all URLs outside the list. We left the markup, CSS rules and viewport unchanged. A URL counts as requested by Crimson if the local server sent a successful response. This cannot tell us whether Crimson decoded or used the file.

The [56 diagnostic captures](restricted.csv) are separate from the scores above. The first comparison measures how much Chromium’s own pixels changed. The second compares each Chromium image with the same first-round Crimson capture. All medians cover the 14 saved pages.


| Chromium replay | Pages with denied requests | Median change from unrestricted Chromium | Pages changed by >1% | Median mismatch vs Crimson |
| --- | ---: | ---: | ---: | ---: |
| All assets | 0/14 | 0.000% | 0/14 | 2.349% |
| Restrict images | 14/14 | 0.000% | 0/14 | 2.349% |
| Restrict fonts | 8/14 | 0.000% | 0/14 | 2.391% |
| Restrict all assets | 14/14 | 0.000% | 0/14 | 2.391% |

**Missing requests explained little of the visible gap in this replay.** Chromium asked for 192 blocked URLs across the 14 restricted pages. Ten pages had zero pixels over the difference threshold. The largest change was 0.673% on Teenage Engineering. The median distance from Crimson changed from 2.349% to 2.391%. The unrestricted repeat differed from the original on Kottke by 0.036%, so small changes can include run-to-run variation.

This test applies to a saved document after Chromium has run the page scripts. It says little about live JavaScript, when requests were made, how each engine used a resource, or what a user sees after scrolling. The block list is fixed, but denying one file can change which other files Chromium requests.

## Capture timing retest

We ran the two Crimson binaries six more times on each of the 14 saved pages from the 20-site set. Each build ran first three times per page. 168 of the 168 PNGs matched their build’s first capture byte for byte. [Individual timings](repeat.csv) are separate from the main results.

| Median | Previous | Default | Lower on | Median per-page change |
| --- | ---: | ---: | ---: | ---: |
| Time to PNG (ms) | 117.24 | 117.46 | 9/14 | -0.23% |
| Peak RSS (MiB) | 47.11 | 47.31 | 8/14 | -0.26% |

The last column compares each page before taking the median. Local replay omits the cost of retrieving and executing live scripts.

## Visible text

The saved page’s Chromium `body.innerText` is the reference. We collapse whitespace and require an exact ordered match in all three runs. Timing includes wrong answers. The first row compares visible text. The other two exercise extraction modes with different visibility rules.

| Crimson | blood-browser | Pages | Crimson exact | blood-browser exact | Crimson median | blood-browser median | Crimson misses without warnings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| CSS-aware | eval innerText | 14 | 11 | 14 | 30.69 ms | 128.12 ms | 0 |
| CSS-aware | extract body | 14 | 10 | 0 | 30.32 ms | 27.16 ms | 0 |
| Static | extract body | 14 | 1 | 0 | 7.36 ms | 26.90 ms | 0 |

Crimson’s CSS-aware reads differed on US EPA, Basecamp, Teenage Engineering.

Crimson missed 3 pages. Of these, 0 had at least one incorrect read without a warning. The three trials for a page share a reference. A warning means a resource was unavailable and cannot establish whether the answer was wrong. This sample is too small to estimate the silent error rate on new sites.

## Saved 1,000-task suite

We replayed 600 extraction tasks from 378 archived HTML responses, 300 application workflows and 100 authenticated sessions with disposable accounts. This is a local regression suite. It did not visit 1,000 live sites. The read path uses static structured extraction without external assets. We compared each selected answer with its recorded visible reference. A successful authenticated run also required a verified grant. Time and RSS use only tasks that all three builds passed.

| Group | Shared successes | Default correct | Previous correct | blood-browser correct | Default ms | Previous ms | blood-browser ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Saved reads | 558 | 600/600 | 600/600 | 558/600 | 7.15 | 7.23 | 10.49 |
| Local apps | 298 | 300/300 | 300/300 | 298/300 | 17.99 | 18.15 | 77.48 |
| Sessions | 100 | 100/100 | 100/100 | 100/100 | 2.66 | 2.64 | 8.65 |
| All tasks | 956 | 1000/1000 | 1000/1000 | 956/1000 | 7.70 | 7.92 | 13.33 |

Crimson reported 595 stylesheet warnings on the archived reads. The candidate marked its projected answers as unverified. We compared them with the references separately. The task score does not measure screenshot completeness.

Local apps had median end-of-task process tree RSS of 14.14 MiB on the new build, 14.52 MiB on the previous build and 207.95 MiB on blood-browser.

Authenticated sessions had median end-of-task process tree RSS of 5.97 MiB on the new build, 5.92 MiB on the previous build and 24.97 MiB on blood-browser.

## Measurement details

- Apple M1 Pro, macOS arm64, on AC power with Low Power Mode off at startup. The binaries were Crimson Agent built with Blood 0.0.25, blood-browser 0.1.12 and Chromium 161.0.8219.4. The candidate weighs 8,077,782 bytes (7.70 MiB). [Exact hashes](run.json) identify the two Crimson binaries despite their shared development version.
- Captures used a 1280 × 800 viewport at 1×. A pixel counts if any RGB channel differs from Chromium by more than 32 after compositing over white. Less than 1% means fewer than 10,240 mismatched pixels. The ledger also includes two-pixel edge F1 and luminance SSIM.
- The cold CLI timing includes process startup and exit. The blood-browser command used `--wait-until load --animations finish` and the same 15-second timeout. Chromium’s timer ends at screenshot receipt after load, up to three seconds for fonts and visible images, finite CSS animation completion and two frames. Peak RSS sums process memory sampled approximately every 2 ms. Sampling can miss peaks and summing can double count shared memory.
- Live requests used separate profiles and ordinary browser behavior. We did not retry failed visits, dismiss consent banners or replace unavailable sites. Sites can change between visits. A single live run cannot separate network latency from execution cost or establish a performance trend. No browser produced any part of another browser’s screenshot.
- The optimized build passed its offline workload. Profile generation reported zero stale functions and 1,970 unprofiled functions. All 1,950 unit tests passed with `BLOOD_RT_SCRUB=1`. Check, lint, integration, Playwright CDP and tests for the release checker passed. The full package release gate was not run. This development build has no independent security audit.
