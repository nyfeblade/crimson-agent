# Crimson Agent capture readiness

January 2, 2027 · [Source 6512bbd](https://github.com/nyfeblade/crimson-agent/tree/6512bbdea44406d929b26bac65854521f91775de) · [Control d24c79c](https://github.com/nyfeblade/crimson-agent/tree/d24c79c143b3e4484aab98a07ef6b5296bd214f5) · macOS arm64 · Blood 0.0.25

[Capture ledger](captures.csv) · [Timing retest](repeat.csv) · [Visible text](text.csv) · [1,000 tasks](tasks.csv) · [Versions and binary hashes](run.json)

On the **11 live sites** where all three Crimson runs had a usable Chromium reference, median mismatch was **26.81%** on the previous binary, **26.81%** with the new defaults and **6.65%** with `--public-assets`. The target was below 1% on each site.

The test revisited the [original 20 sites](../unseen-20/unseen-20.md). They informed the implementation. See the [preceding report](../rendering-d24c79c/report.md) for the earlier run under different network and power conditions. The new comparison ran both Crimson binaries again.

## Live visits

Each engine and capture mode attempted all 20 sites once, with a new profile, a 15-second deadline and rotating order. The first table uses the same sites for the three Crimson runs. All summaries report medians. The default and public assets modes use the same binary. Both keep third-party JavaScript restricted.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Crimson d24c79c | 11 | 26.81% | 1 | 11 | 2,180.0 ms | 43.5 MiB |
| Crimson default | 11 | 26.81% | 1 | 11 | 3,341.5 ms | 59.6 MiB |
| Crimson with public assets | 11 | 6.65% | 1 | 11 | 2,707.9 ms | 72.1 MiB |

### Common sites across all builds

This comparison also requires a usable blood-browser frame. The same Chromium reference was used for every product on each site.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Crimson d24c79c | 10 | 28.83% | 0 | 10 | 2,163.4 ms | 39.6 MiB |
| Crimson default | 10 | 28.83% | 0 | 10 | 2,886.7 ms | 53.1 MiB |
| Crimson with public assets | 10 | 10.36% | 0 | 10 | 2,461.0 ms | 67.3 MiB |
| blood-browser | 10 | 1.12% | 5 | 6 | 1,963.4 ms | 381.9 MiB |
| Chromium | 10 | Reference | — | 0 | 1,344.5 ms | 514.9 MiB |

### Coverage by build

These rows include every usable comparison for each engine. The denominators differ when a capture fails. Partial frames count toward mismatch. No failed capture receives an artificial mismatch score.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Crimson d24c79c | 13 | 26.81% | 1 | 13 | 2,180.0 ms | 50.2 MiB |
| Crimson default | 11 | 26.81% | 1 | 11 | 3,341.5 ms | 59.6 MiB |
| Crimson with public assets | 11 | 6.65% | 1 | 11 | 2,707.9 ms | 72.1 MiB |
| blood-browser | 12 | 1.12% | 6 | 8 | 1,963.4 ms | 381.9 MiB |
| Chromium | 13 | Reference | — | 0 | 1,446.8 ms | 539.6 MiB |


| Live site | Previous | Default | Public assets | blood-browser | Chromium |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Resend](https://resend.com/) | 0.10% † | 0.10% † | 0.10% † | timeout | PNG |
| [Allbirds](https://www.allbirds.com/) | 77.56% † | script_limit | script_limit | 6.59% † | PNG |
| [WebAIM](https://webaim.org/) | 8.76% † | 8.76% † | 1.31% † | 0.81% | PNG |
| [Ableton](https://www.ableton.com/en/) | 81.41% † | 81.41% † | 14.07% † | 0.60% † | PNG |
| [US EPA](https://www.epa.gov/) | 3.92% † | 3.92% † | 3.92% † | 1.30% | PNG |
| [Cal.com](https://cal.com/) | 4.80% † | 4.80% † | 4.80% † | 4.91% † | PNG |
| [Kottke](https://kottke.org/) | 9.60% † | 9.59% † | 6.65% † | 3.60% † | PNG |
| [Sonos](https://www.sonos.com/en-us/home) | Partial | Partial | Partial | Pending | HTTP 403 |
| [Godot](https://godotengine.org/) | Partial | Partial | Partial | Pending | timeout |
| [SBB](https://www.sbb.ch/en) | HTTP 403 | HTTP 403 | HTTP 403 | Pending | HTTP 403 |
| [Tailscale](https://tailscale.com/) | 79.51% † | 79.51% † | 71.89% † | 0.50% † | PNG |
| [Smithsonian Magazine](https://www.smithsonianmag.com/) | HTTP 403 | HTTP 403 | HTTP 403 | PNG | HTTP 403 |
| [Basecamp](https://basecamp.com/) | 30.85% † | 30.85% † | 30.85% † | 0.95% † | PNG |
| [NYC.gov](https://www.nyc.gov/) | Redirect blocked | Redirect blocked | Redirect blocked | Pending | HTTP 403 |
| [Letterboxd](https://letterboxd.com/) | HTTP 403 | HTTP 403 | HTTP 403 | timeout | HTTP 403 |
| [Fly.io](https://fly.io/) | 5.14% † | script_limit | script_limit | 0.46% † | PNG |
| [Design Museum](https://designmuseum.org/) | 89.32% † | 89.32% † | 89.32% † | 3.03% | PNG |
| [PostHog](https://posthog.com/) | 42.71% † | 42.71% † | 25.93% † | 15.60% † | PNG |
| [Omakase](https://omakase.in/) | HTTP 403 | HTTP 403 | HTTP 403 | Pending | HTTP 403 |
| [Teenage Engineering](https://teenage.engineering/) | 26.81% † | 26.81% † | 2.66% † | 0.15% | PNG |

† The browser warned about a partial or pending result. A PNG without a score has no usable Chromium reference. The capture ledger records individual warnings, HTTP denials, failed runs, image hashes and measured memory.

**Crimson d24c79c** wrote 15/20 PNGs. 15 had warnings. 5 visits yielded no image.

**Crimson default** wrote 13/20 PNGs. 13 had warnings. 7 visits yielded no image.

**Crimson with public assets** wrote 13/20 PNGs. 13 had warnings. 7 visits yielded no image.

### Where live capture still fails

**This build missed the accuracy, speed and memory targets.** Resend was the only comparable live result below 1% for Crimson. Even there, the loader warned that it reached its cap of 16 external script URLs. The ten-site comparison excludes Resend because blood-browser timed out. Chromium received six HTTP 403 responses and timed out on Godot.

The previous binary produced partial frames on Allbirds and Fly.io. Both new modes stopped at the JavaScript instruction limit. An isolated Allbirds run traced that stop to a deferred script. The Fly.io cause beyond the instruction limit remains unverified. These are lost captures. They do not count as successful matches.

On the 11 comparable sites the new default produced ten PNGs byte-for-byte identical to the previous build. With public assets enabled, six mismatches improved and the other five PNGs were identical. This mode also changes the order in which some requests start. One pass cannot attribute all of the difference to a single code change.

- **Ableton** improved from 81.41% to 14.07%. Public assets restored the split layout and hero image. Chromium also showed a consent dialog.
- **Teenage Engineering** improved from 26.81% to 2.66%. The product photo appeared, but the navigation was still crowded and too bright.
- **Tailscale** improved from 79.51% to 71.89%. The heading, cards and navigation returned. The Chromium page was dimmed behind a privacy panel. Neither Crimson capture showed that panel.
- **Design Museum** stayed at 89.32%. The background was gray in both Crimson modes, with no hero photo or consent dialog. **Cal.com** showed its heading in both Crimson modes while the heading area was empty in the Chromium capture. No masks or adjustments were applied.

### Per-site performance changes

Comparing the median of each column can hide very different changes on individual sites. Here we subtract each previous run from its new run before taking the median. Positive numbers mean more time or memory. Both new modes used more peak RSS on every paired page.

| Mode | Faster sites | Median time change | Lower RSS sites | Median peak RSS change |
| --- | ---: | ---: | ---: | ---: |
| Crimson default | 4/11 | +61.1 ms | 0/11 | +3.12 MiB |
| Crimson with public assets | 6/11 | -13.8 ms | 0/11 | +7.44 MiB |

## What changed

- The capture host now preserves independent scripts when a request or module fails. Missing dependencies block their own module graph. A JavaScript execution limit still stops the capture.
- Public HTTPS pages can opt into anonymous CSS, images and CORS-checked fonts using `--public-assets`. Transfers overlap in groups of up to four. The host checks the destination socket address, refuses redirects and applies responses in order. This permits third-party requests. See [security limits](../../SECURITY.md).
- Timers, animation frames and microtasks advance within a shared limit of 32 ticks or 1,000 virtual milliseconds. Layout changes after font and image loading can trigger another checkpoint. This cannot establish that a page is complete.
- The DOM bridge retains the parent identity needed to discover comments and siblings beyond its initial 512-node snapshot. This lets streamed content replace placeholders. Responsive image selection now uses the 1× density of the output surface.

### Reproducing a public asset capture

```sh
crimson screenshot https://example.org/ --width 1280 --height 800 --public-assets -o page.png
```

Remove `--public-assets` to test the default. Add `--strict` to withhold detected partial captures. Neither mode uses Chromium for rendering. A successful export cannot prove that the page works.

## Saved inputs

The saved runs give each renderer the same previously captured HTML, disable page scripts and resolve asset URLs against a loopback server. They isolate layout and paint. They cannot test hydration or erase differences introduced when saving an asset. Each result uses three fresh runs per page, then the median across pages. A page must have comparable captures in all rounds and for every listed engine.

### Snapshots from the 20-site set

14 of 20 pages were comparable. 30 of 42 current Crimson captures on those pages reported partial results.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Crimson d24c79c | 14 | 2.35% | 3 | 10 | 138.9 ms | 48.7 MiB |
| Crimson default | 14 | 2.35% | 3 | 10 | 144.5 ms | 48.5 MiB |
| blood-browser | 14 | 0.69% | 10 | 0 | 224.5 ms | 282.2 MiB |
| Chromium | 14 | Reference | — | 0 | 482.7 ms | 438.0 MiB |


| Page | Previous Δ | Default Δ | blood-browser Δ | Previous ms | Default ms | Previous MiB | Default MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Resend | 0.10% | 0.10% | 0.26% | 465.8 | 449.5 | 95.6 | 95.4 |
| Allbirds | 0.20% | 0.20% | 0.17% | 839.8 | 887.3 | 130.1 | 130.3 |
| WebAIM | 1.31% | 1.31% | 0.81% | 61.1 | 58.6 | 22.5 | 22.0 |
| Ableton | 5.17% | 5.17% | 0.58% | 379.0 | 365.9 | 46.3 | 46.6 |
| US EPA | 1.15% | 1.15% | 1.29% | 134.1 | 147.5 | 52.9 | 51.9 |
| Cal.com | 11.05% | 11.05% | 0.73% | 180.1 | 187.7 | 49.9 | 49.7 |
| Kottke | 5.59% | 5.59% | 0.68% | 226.1 | 244.2 | 47.5 | 47.2 |
| Sonos | No comparison | — | — | — | — | — | — |
| Godot | 2.03% | 2.03% | 1.46% | 81.8 | 80.0 | 43.2 | 43.7 |
| SBB | No comparison | — | — | — | — | — | — |
| Tailscale | 0.76% | 0.76% | 0.50% | 121.4 | 126.2 | 44.4 | 43.8 |
| Smithsonian Magazine | No comparison | — | — | — | — | — | — |
| Basecamp | 4.42% | 4.42% | 0.70% | 143.2 | 136.5 | 61.8 | 62.9 |
| NYC.gov | No comparison | — | — | — | — | — | — |
| Letterboxd | No comparison | — | — | — | — | — | — |
| Fly.io | 3.66% | 3.66% | 0.46% | 134.5 | 141.6 | 34.1 | 33.8 |
| Design Museum | 1.42% | 1.42% | 1.04% | 129.5 | 133.9 | 58.7 | 58.5 |
| PostHog | 17.02% | 17.02% | 2.72% | 642.3 | 635.9 | 64.6 | 64.0 |
| Omakase | No comparison | — | — | — | — | — | — |
| Teenage Engineering | 2.66% | 2.66% | 0.15% | 82.1 | 80.8 | 39.6 | 39.3 |


### Familiar pages

14 of 15 pages were comparable. 12 of 42 current Crimson captures on those pages reported partial results.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Crimson d24c79c | 14 | 0.47% | 14 | 4 | 82.9 ms | 34.5 MiB |
| Crimson default | 14 | 0.47% | 14 | 4 | 84.5 ms | 34.2 MiB |
| blood-browser | 14 | 0.63% | 10 | 0 | 153.2 ms | 232.5 MiB |
| Chromium | 14 | Reference | — | 0 | 338.1 ms | 392.0 MiB |


| Page | Previous Δ | Default Δ | blood-browser Δ | Previous ms | Default ms | Previous MiB | Default MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Linear | 0.88% | 0.88% | 0.71% | 174.2 | 175.2 | 53.5 | 54.5 |
| Raycast | 0.46% | 0.46% | 0.56% | 84.7 | 87.4 | 43.7 | 43.2 |
| Hydrogen shop | 0.38% | 0.38% | 0.07% | 237.4 | 213.5 | 43.4 | 43.3 |
| Hydrogen product | 0.55% | 0.55% | 0.21% | 192.2 | 191.2 | 36.6 | 36.4 |
| Hydrogen privacy | 0.44% | 0.44% | 0.79% | 40.7 | 36.8 | 20.5 | 20.2 |
| Stripe | 0.46% | 0.46% | 0.89% | 84.9 | 87.5 | 40.9 | 40.3 |
| Vercel | 0.70% | 0.70% | 0.25% | 96.6 | 90.0 | 50.8 | 51.5 |
| Product Hunt | No comparison | — | — | — | — | — | — |
| GitHub | 0.45% | 0.45% | 0.48% | 310.8 | 315.6 | 134.6 | 136.9 |
| MDN · CSS Grid | 0.46% | 0.46% | 3.67% | 81.1 | 81.5 | 32.4 | 32.1 |
| Python | 0.75% | 0.75% | 0.54% | 59.5 | 58.5 | 27.7 | 28.2 |
| Wikipedia | 0.47% | 0.47% | 1.48% | 49.3 | 50.8 | 29.0 | 28.7 |
| GOV.UK | 0.41% | 0.41% | 0.52% | 51.1 | 48.3 | 27.3 | 28.6 |
| Hacker News | 0.84% | 0.84% | 1.84% | 39.7 | 38.8 | 23.4 | 23.3 |
| Example Domain | 0.87% | 0.87% | 3.37% | 28.6 | 30.9 | 18.2 | 18.7 |

## Capture timing retest

We ran the two Crimson binaries six more times on each of the 14 saved pages from the 20-site set. Each build ran first three times per page. Each of the 168 PNGs matched its build’s first capture byte for byte. [Individual timings](repeat.csv) are separate from the main results.

| Median | Previous | Default | Lower on | Median per-page change |
| --- | ---: | ---: | ---: | ---: |
| Time to PNG (ms) | 144.10 | 146.58 | 5/14 | +0.18% |
| Peak RSS (MiB) | 48.59 | 48.11 | 11/14 | -0.63% |

The last column compares each page before taking the median. Local replay omits the cost of retrieving and executing live scripts.

## Visible text

The saved page’s Chromium `body.innerText` is the reference. We collapse whitespace and require an exact ordered match in all three runs. Timing includes wrong answers. The first row compares visible text. The other two exercise extraction modes with different visibility rules.

| Crimson | blood-browser | Pages | Crimson exact | blood-browser exact | Crimson median | blood-browser median | Crimson misses without warnings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| CSS-aware | eval innerText | 14 | 10 | 13 | 35.69 ms | 159.96 ms | 0 |
| CSS-aware | extract body | 14 | 10 | 0 | 34.03 ms | 28.97 ms | 0 |
| Static | extract body | 14 | 1 | 0 | 7.07 ms | 30.34 ms | 0 |

The four CSS-aware text misses were US EPA, Kottke, Basecamp and Teenage Engineering. All four returned warnings. The other ten pages had no warnings and matched the reference. The three trials for a given page share a reference.

CSS-aware reads allow up to eight linked sheets and 2 MiB. A warning can refer to a missing stylesheet even if the answer happens to be correct. This sample is too small to rule out silent errors elsewhere.

## Saved 1,000-task suite

We replayed 600 extraction tasks from 378 archived HTML responses, 300 application workflows and 100 authenticated sessions with disposable accounts. This is a local regression suite. It did not visit 1,000 live sites. The read path uses static structured extraction without external assets. We compared each selected answer with its recorded visible reference. A successful authenticated run also required a verified grant. Time and RSS use only tasks that all three builds passed.

| Group | Shared successes | Default correct | Previous correct | blood-browser correct | Default ms | Previous ms | blood-browser ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Saved reads | 558 | 600/600 | 600/600 | 558/600 | 9.36 | 9.12 | 13.59 |
| Local apps | 300 | 300/300 | 300/300 | 300/300 | 22.60 | 23.24 | 103.67 |
| Sessions | 100 | 100/100 | 100/100 | 100/100 | 3.67 | 3.64 | 12.00 |
| All tasks | 958 | 1000/1000 | 1000/1000 | 958/1000 | 10.20 | 10.19 | 17.03 |

Crimson reported 595 stylesheet warnings on the archived reads. The candidate marked its projected answers as unverified. We compared them with the references separately. The task score does not measure screenshot completeness.

Local apps had median end-of-task process tree RSS of 14.43 MiB on the new build, 14.77 MiB on the previous build and 207.02 MiB on blood-browser.

Authenticated sessions had median end-of-task process tree RSS of 5.91 MiB on the new build, 6.17 MiB on the previous build and 25.03 MiB on blood-browser.

## Measurement details

- Apple M1 Pro, macOS arm64, on AC power with Low Power Mode off at startup. The binaries were Crimson Agent built with Blood 0.0.25, blood-browser 0.1.12 and Chromium 161.0.8219.4. The candidate weighs 8,044,694 bytes (7.67 MiB). [Exact hashes](run.json) identify the two Crimson binaries despite their shared development version.
- Captures used a 1280 × 800 viewport at 1×. A pixel counts if any RGB channel differs from Chromium by more than 32 after compositing over white. Less than 1% means fewer than 10,240 mismatched pixels. The ledger also includes two-pixel edge F1 and luminance SSIM.
- The cold CLI timing includes process startup and exit. The blood-browser command used `--wait-until load --animations finish` and the same 15-second timeout. Chromium’s timer ends at screenshot receipt after load, up to three seconds for fonts and visible images, finite CSS animation completion and two frames. Peak RSS sums process memory sampled approximately every 2 ms. Sampling can miss peaks and summing can double count shared memory.
- Live requests used separate profiles and ordinary browser behavior. We did not retry failed visits, dismiss consent banners or replace unavailable sites. Sites can change between visits. A single live run cannot separate network latency from execution cost or establish a performance trend. No browser produced any part of another browser’s screenshot.
- The optimized build passed its offline workload. Profile generation reported zero stale functions and 1,961 unprofiled functions. All 1,927 unit tests passed with `BLOOD_RT_SCRUB=1`. Check, lint, integration, Playwright CDP and tests for the release checker passed. The full package release gate was not run. This development build has no independent security audit.
