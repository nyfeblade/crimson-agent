# Crimson Agent live execution and capture

January 2, 2027 · [Source f97dd8a](https://github.com/nyfeblade/crimson-agent/tree/f97dd8a749c76206656f8dae9d24b93ad22e2ee9) · [Control 6512bbd](https://github.com/nyfeblade/crimson-agent/tree/6512bbdea44406d929b26bac65854521f91775de) · macOS arm64 · Blood 0.0.25

[Capture ledger](captures.csv) · [Timing retest](repeat.csv) · [Visible text](text.csv) · [1,000 tasks](tasks.csv) · [Versions and binary hashes](run.json)

Crimson wrote screenshots for **13/13** sites with a usable Chromium reference. The previous build exported **11/13**. The number of sites below 1% was **1/13** by default and **2/13** with `--public-assets`. The target was below 1% on every site.

On the **11 sites** with comparable captures from all four Crimson runs, default mismatch went from **17.14% to 17.14%**. With the same public asset permissions on both builds, it went from **4.80% to 4.48%**. These medians exclude failed captures. The table for each build also includes pages recovered in this run.

We revisited the [original 20 sites](../unseen-20/unseen-20.md). They informed these changes. This set measures progress on known inputs. We ran the exact binary from the [preceding report](../rendering-6512bbd/report.md) alongside the new build.

## Live visits

We attempted every site once per build and mode with an empty profile and a 15-second deadline. The starting order rotated across sites and reversed on alternate sites. We report medians for mismatch, time and memory. Live times include network waits. Both Crimson modes restrict third-party scripts.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous · Default | 11 | 17.14% | 1 | 11 | 3,078.7 ms | 65.9 MiB |
| New · Default | 11 | 17.14% | 1 | 11 | 3,058.2 ms | 57.0 MiB |
| Previous · Public assets | 11 | 4.80% | 2 | 11 | 2,763.6 ms | 71.7 MiB |
| New · Public assets | 11 | 4.48% | 2 | 11 | 2,888.2 ms | 70.2 MiB |

### Paired changes

For each permission setting, we subtracted the previous result from the current one on each of the same sites. A negative change means lower cost or fewer mismatched pixels. The median change can differ from the difference of the medians above.

| Mode | Metric | Lower | Same | Higher | Median change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Default | Mismatch | 4 | 7 | 0 | +0.00 pp |
| Default | Wall time | 7 | 0 | 4 | -27.77 ms |
| Default | Peak RSS | 8 | 0 | 3 | -1.16 MiB |
| Public assets | Mismatch | 4 | 7 | 0 | +0.00 pp |
| Public assets | Wall time | 7 | 0 | 4 | -143.07 ms |
| Public assets | Peak RSS | 9 | 0 | 2 | -1.55 MiB |

Mismatch changes are in percentage points. One visit per mode cannot establish a sustained speed difference.

### Same sites across all builds

These sites also had blood-browser screenshots. Chromium supplied the reference.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous · Default | 11 | 17.14% | 1 | 11 | 3,078.7 ms | 65.9 MiB |
| New · Default | 11 | 17.14% | 1 | 11 | 3,058.2 ms | 57.0 MiB |
| Previous · Public assets | 11 | 4.80% | 2 | 11 | 2,763.6 ms | 71.7 MiB |
| New · Public assets | 11 | 4.48% | 2 | 11 | 2,888.2 ms | 70.2 MiB |
| blood-browser | 11 | 1.30% | 5 | 8 | 1,932.9 ms | 401.4 MiB |
| Chromium | 11 | Reference | — | 0 | 1,621.4 ms | 485.5 MiB |

### Coverage by build

Each row below includes all usable comparisons for that build. This includes recovered pages even when they were slow or visually inaccurate. Partial frames count toward mismatch. Failed captures receive no artificial mismatch score.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous · Default | 11 | 17.14% | 1 | 11 | 3,078.7 ms | 65.9 MiB |
| New · Default | 13 | 17.14% | 1 | 13 | 3,058.2 ms | 68.2 MiB |
| Previous · Public assets | 11 | 4.80% | 2 | 11 | 2,763.6 ms | 71.7 MiB |
| New · Public assets | 13 | 4.48% | 2 | 13 | 2,888.2 ms | 70.2 MiB |
| blood-browser | 13 | 0.87% | 7 | 10 | 2,507.4 ms | 401.4 MiB |
| Chromium | 13 | Reference | — | 0 | 1,621.4 ms | 493.4 MiB |

### Every live visit


| Site | Previous | New | Previous public | New public | blood-browser | Chromium |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Resend](https://resend.com/) | 0.10% † | 0.10% † | 0.10% † | 0.10% † | 0.26% † | PNG |
| [Allbirds](https://www.allbirds.com/) | script_limit | 80.78% † | script_limit | 80.78% † | 0.17% † | PNG |
| [WebAIM](https://webaim.org/) | 8.76% † | 8.76% † | 1.31% † | 1.31% † | 0.81% | PNG |
| [Ableton](https://www.ableton.com/en/) | 81.41% † | 81.41% † | 14.07% † | 14.07% † | 0.60% † | PNG |
| [US EPA](https://www.epa.gov/) | 3.92% † | 3.92% † | 3.92% † | 3.92% † | 1.30% | PNG |
| [Cal.com](https://cal.com/) | 4.80% † | 4.78% † | 4.80% † | 4.78% † | 4.91% † | PNG |
| [Kottke](https://kottke.org/) | 9.64% † | 8.24% † | 6.73% † | 4.48% † | 3.98% † | PNG |
| [Sonos](https://www.sonos.com/en-us/home) | Partial | Partial | Partial | Partial | Pending | HTTP 403 |
| [Godot](https://godotengine.org/) | Partial | Partial | Partial | Partial | Pending | timeout |
| [SBB](https://www.sbb.ch/en) | HTTP 403 | HTTP 403 | HTTP 403 | HTTP 403 | Pending | HTTP 403 |
| [Tailscale](https://tailscale.com/) | 17.14% † | 17.14% † | 0.37% † | 0.37% † | 71.71% † | PNG |
| [Smithsonian Magazine](https://www.smithsonianmag.com/) | HTTP 403 | HTTP 403 | HTTP 403 | HTTP 403 | PNG | HTTP 403 |
| [Basecamp](https://basecamp.com/) | 30.83% † | 30.06% † | 30.83% † | 30.06% † | 0.87% † | PNG |
| [NYC.gov](https://www.nyc.gov/) | Redirect blocked | Redirect blocked | Redirect blocked | Redirect blocked | Pending | HTTP 403 |
| [Letterboxd](https://letterboxd.com/) | HTTP 403 | HTTP 403 | HTTP 403 | HTTP 403 | timeout | HTTP 403 |
| [Fly.io](https://fly.io/) | script_limit | 3.19% † | script_limit | 3.19% † | 0.46% † | PNG |
| [Design Museum](https://designmuseum.org/) | 89.35% † | 89.35% † | 89.35% † | 89.35% † | 2.37% | PNG |
| [PostHog](https://posthog.com/) | 44.09% † | 40.25% † | 27.32% † | 20.50% † | 10.29% † | PNG |
| [Omakase](https://omakase.in/) | HTTP 403 | HTTP 403 | HTTP 403 | HTTP 403 | Pending | HTTP 403 |
| [Teenage Engineering](https://teenage.engineering/) | 26.81% † | 26.81% † | 2.66% † | 2.66% † | 0.15% † | PNG |

† Partial or pending result. A PNG without a score has no usable Chromium reference. Each row in the [ledger](captures.csv) records the attempted visit, outcome and any available measurements.


| Build | PNG files | Warnings on PNGs | No PNG | Scorable |
| --- | ---: | ---: | ---: | ---: |
| Previous · Default | 13 | 13 | 7 | 11 |
| New · Default | 15 | 15 | 5 | 13 |
| Previous · Public assets | 13 | 13 | 7 | 11 |
| New · Public assets | 15 | 15 | 5 | 13 |
| blood-browser | 19 | 15 | 1 | 13 |
| Chromium | 19 | 0 | 1 | 13 |

## Reading the results

**The two earlier execution failures became partial images.** Both versions attempted the same 20 sites. The new build wrote 15 PNGs in each mode, including two without usable Chromium references. Four Crimson visits received HTTP 403 and one stopped on a redirect. Chromium received six HTTP 403 responses and timed out on Godot. Blood-browser timed out on Letterboxd.

| Recovered site | New default time | New default peak | New public time | New public peak | Mismatch in either mode |
| --- | ---: | ---: | ---: | ---: | ---: |
| Allbirds | 9,177 ms | 162.8 MiB | 9,674 ms | 162.4 MiB | 80.78% |
| Fly.io | 2,960 ms | 68.2 MiB | 2,042 ms | 67.1 MiB | 3.19% |

Allbirds still reached the limit of 16 external script URLs. That warning differs from the interpreter interruption that previously stopped the capture. Fly.io reported an unavailable script and image. Both sites tried a POST that the host denied. Neither image demonstrates a working interactive page.

**Speed and memory were mixed.** The new public asset mode was faster on 7 of 11 paired sites and used less peak RSS on 9. Its median of individual site times rose by 124.6 ms, while the median of the paired changes was an improvement of 143.1 ms. Different pages can occupy the middle of the two time distributions. The higher time in the first table is a regression on that metric. We cannot conclude that live capture speed has recovered.

**The launch target remains open.** On the 13 sites where the new builds and blood-browser had Chromium references, public asset mode had 4.48% median mismatch and two pages below 1%. Blood-browser had 0.87% median mismatch and seven pages below 1%. Crimson used less memory at the median, but still took longer to capture. A low mismatch is compatible with missing content, especially when much of a page is a flat color.

**What the images show.** Fly.io regained the hero artwork, headline and buttons, with differences in navigation and text placement. Allbirds drew the header above an empty beige area where Chromium and blood-browser showed shoes and collection links. PostHog regained its wordmark, but the chat panel visible in Chromium was absent in both Crimson builds. The Design Museum capture showed a gray area in place of the hero and consent dialog. Tailscale illustrates how live content can change the comparison. Both Crimson builds measured 0.37% with public assets this time. The Chromium reference lacked the dimmed consent overlay seen in the earlier run, so the earlier 71.89% result cannot be used to credit the code change.

## What changed

- A one-shot network capture shares a reserve of 3,000,000 additional interpreter steps across same-origin external classic scripts. Only steps over the ordinary 2,000,000 per turn draw from it. An exhausted budget aborts the capture. No extra credit applies to inline code, modules or interactive sessions.
- An isolated trace found that the Fly.io script needed 3,039,676 steps while building a lookup table and the Allbirds script needed 4,762,294 in a bundle containing a string decoder. These isolated counts explain the previous failures. They are separate from the live timings.
- The JavaScript runtime now evaluates `matchMedia` queries and notifies listeners when a viewport change flips a result. Navigation timing queries expose the initial document and readiness milestones. The initial response uses host time. Readiness uses the virtual page clock. Timings for resource, paint and user entries are unavailable.
- The capture host reuses anonymous connections only for the same authority, consumes script sources after their final scheduled use and reuses unchanged CSS in document order. It reports malformed linked CSS.
- A settled non-strict capture can skip fixed-size images outside the viewport. Intrinsic images remain eligible. After reflow the host checks again. A one-shot capture releases the page before allocating the output buffer.
- The renderer applies image masks to grouped content, accounts for stacked descendants when measuring intrinsic grid widths and resolves flex sizing of SVGs with a viewBox and no intrinsic dimensions.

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
| Previous · Default | 14 | 2.35% | 3 | 10 | 123.6 ms | 47.5 MiB |
| New · Default | 14 | 2.35% | 3 | 5 | 119.4 ms | 47.2 MiB |
| blood-browser | 14 | 0.69% | 10 | 0 | 195.4 ms | 282.9 MiB |
| Chromium | 14 | Reference | — | 0 | 449.0 ms | 440.4 MiB |


| Page | Previous Δ | Default Δ | blood-browser Δ | Previous ms | Default ms | Previous MiB | Default MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Resend | 0.10% | 0.10% | 0.26% | 404.0 | 401.9 | 97.2 | 96.2 |
| Allbirds | 0.20% | 0.20% | 0.17% | 722.3 | 688.9 | 129.3 | 129.5 |
| WebAIM | 1.31% | 1.31% | 0.81% | 51.4 | 52.4 | 21.9 | 21.8 |
| Ableton | 5.17% | 5.17% | 0.58% | 319.6 | 315.4 | 46.3 | 46.0 |
| US EPA | 1.15% | 1.15% | 1.29% | 119.8 | 116.2 | 53.0 | 51.2 |
| Cal.com | 11.05% | 5.84% | 0.73% | 160.0 | 157.4 | 47.0 | 46.8 |
| Kottke | 5.59% | 4.76% | 0.68% | 207.7 | 195.4 | 48.0 | 47.6 |
| Sonos | No comparison | — | — | — | — | — | — |
| Godot | 2.03% | 2.03% | 1.46% | 76.4 | 71.0 | 42.7 | 43.0 |
| SBB | No comparison | — | — | — | — | — | — |
| Tailscale | 0.76% | 0.76% | 0.50% | 110.0 | 104.8 | 44.7 | 45.0 |
| Smithsonian Magazine | No comparison | — | — | — | — | — | — |
| Basecamp | 4.42% | 3.65% | 0.70% | 123.2 | 119.8 | 62.5 | 63.3 |
| NYC.gov | No comparison | — | — | — | — | — | — |
| Letterboxd | No comparison | — | — | — | — | — | — |
| Fly.io | 3.66% | 3.19% | 0.46% | 124.0 | 119.0 | 33.6 | 33.0 |
| Design Museum | 1.42% | 1.42% | 1.04% | 116.4 | 110.8 | 56.6 | 56.5 |
| PostHog | 17.02% | 12.37% | 2.72% | 594.0 | 602.6 | 63.7 | 64.5 |
| Omakase | No comparison | — | — | — | — | — | — |
| Teenage Engineering | 2.66% | 2.66% | 0.15% | 82.3 | 80.1 | 39.3 | 39.6 |


### Familiar pages

14 of 15 pages were comparable. 12 of 42 current Crimson captures on those pages reported partial results.

| Build | Sites | Mismatch | Below 1% | Sites with warnings | Time to PNG | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous · Default | 14 | 0.47% | 14 | 4 | 79.0 ms | 34.3 MiB |
| New · Default | 14 | 0.47% | 14 | 4 | 80.1 ms | 34.5 MiB |
| blood-browser | 14 | 0.63% | 10 | 0 | 150.9 ms | 230.4 MiB |
| Chromium | 14 | Reference | — | 0 | 359.4 ms | 395.7 MiB |


| Page | Previous Δ | Default Δ | blood-browser Δ | Previous ms | Default ms | Previous MiB | Default MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Linear | 0.88% | 0.88% | 0.71% | 184.6 | 170.4 | 53.7 | 51.7 |
| Raycast | 0.46% | 0.46% | 0.56% | 88.0 | 84.8 | 43.9 | 41.7 |
| Hydrogen shop | 0.38% | 0.38% | 0.07% | 218.9 | 330.5 | 43.3 | 43.6 |
| Hydrogen product | 0.55% | 0.55% | 0.21% | 196.7 | 201.5 | 36.1 | 36.1 |
| Hydrogen privacy | 0.44% | 0.44% | 0.79% | 37.8 | 40.5 | 21.1 | 21.1 |
| Stripe | 0.46% | 0.46% | 0.89% | 81.4 | 81.4 | 39.9 | 40.2 |
| Vercel | 0.70% | 0.70% | 0.25% | 87.0 | 86.0 | 51.8 | 50.5 |
| Product Hunt | No comparison | — | — | — | — | — | — |
| GitHub | 0.45% | 0.45% | 0.48% | 323.4 | 320.7 | 136.1 | 132.1 |
| MDN · CSS Grid | 0.46% | 0.46% | 3.67% | 76.7 | 78.8 | 32.5 | 32.9 |
| Python | 0.75% | 0.75% | 0.54% | 58.7 | 61.7 | 28.0 | 28.5 |
| Wikipedia | 0.47% | 0.47% | 1.48% | 53.9 | 51.4 | 28.2 | 28.8 |
| GOV.UK | 0.41% | 0.41% | 0.52% | 48.3 | 66.2 | 26.6 | 27.1 |
| Hacker News | 0.84% | 0.84% | 1.84% | 43.6 | 40.7 | 23.3 | 24.0 |
| Example Domain | 0.87% | 0.87% | 3.37% | 32.2 | 32.2 | 17.8 | 18.7 |

### Same websites, different inputs

These columns compare the new build to Chromium on each input. The live and saved pages can differ in content, overlays and animation state. A smaller error on a snapshot helps prioritize investigation, but it cannot establish how many pixels were caused by script execution.

| Site | Live default | Live public assets | Saved | Previous saved requests | New saved requests |
| --- | ---: | ---: | ---: | ---: | ---: |
| Resend | 0.10% | 0.10% | 0.10% | 23 | 23 |
| Allbirds | 80.78% | 80.78% | 0.20% | 25 | 16 |
| WebAIM | 8.76% | 1.31% | 1.31% | 25 | 18 |
| Ableton | 81.41% | 14.07% | 5.17% | 21 | 12 |
| US EPA | 3.92% | 3.92% | 1.15% | 45 | 38 |
| Cal.com | 4.78% | 4.78% | 5.84% | 20 | 20 |
| Kottke | 8.24% | 4.48% | 4.76% | 22 | 23 |
| Sonos | — | — | — | — | — |
| Godot | — | — | 2.03% | 23 | 23 |
| SBB | — | — | — | — | — |
| Tailscale | 17.14% | 0.37% | 0.76% | 18 | 18 |
| Smithsonian Magazine | — | — | — | — | — |
| Basecamp | 30.06% | 30.06% | 3.65% | 77 | 71 |
| NYC.gov | — | — | — | — | — |
| Letterboxd | — | — | — | — | — |
| Fly.io | 3.19% | 3.19% | 3.19% | 20 | 10 |
| Design Museum | 89.35% | 89.35% | 1.42% | 20 | 8 |
| PostHog | 40.25% | 20.50% | 12.37% | 15 | 15 |
| Omakase | — | — | — | — | — |
| Teenage Engineering | 26.81% | 2.66% | 2.66% | 19 | 19 |

The loopback server saw **373 requests before and 314 now**, summing the per-page medians. This includes the document request. The live run did not intercept traffic or measure network time separately.

### Where the changes helped

On the 11 shared live sites, mean mismatch with public assets went from 16.50% to 15.60%. The largest change was PostHog, from 27.32% to 20.50%. The mean gives each page equal weight and is more sensitive to large errors than the median.

Five of 14 saved pages improved and nine were unchanged. Mean mismatch went from 4.04% to 3.19%, while the median stayed at 2.35%. Cal.com and PostHog accounted for the largest gains. Blood-browser averaged 0.82% on the same saved pages.

Allbirds and the Design Museum had much lower mismatch on saved inputs. These are useful cases for tracing which script, resource or readiness event is missing before capture. PostHog still differed by 12.37% on the saved input, so it also needs layout and paint investigation. The saved captures exclude active scripts.

## Capture timing retest

We ran the two Crimson binaries six more times on each of the 14 saved pages from the 20-site set. Each build ran first three times per page. 168 of the 168 PNGs matched their build’s first capture byte for byte. [Individual timings](repeat.csv) are separate from the main results.

| Median | Previous | Default | Lower on | Median per-page change |
| --- | ---: | ---: | ---: | ---: |
| Time to PNG (ms) | 118.46 | 117.48 | 9/14 | -0.83% |
| Peak RSS (MiB) | 48.16 | 46.82 | 5/14 | +0.21% |

The last column compares each page before taking the median. Peak RSS fell on only five pages, so the lower overall median does not show a consistent memory improvement. Local replay omits the cost of retrieving and executing live scripts.

## Visible text

The saved page’s Chromium `body.innerText` is the reference. We collapse whitespace and require an exact ordered match in all three runs. Timing includes wrong answers. The first row compares visible text. The other two exercise extraction modes with different visibility rules.

| Crimson | blood-browser | Pages | Crimson exact | blood-browser exact | Crimson median | blood-browser median | Crimson misses without warnings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| CSS-aware | eval innerText | 14 | 11 | 14 | 30.14 ms | 137.19 ms | 0 |
| CSS-aware | extract body | 14 | 11 | 0 | 30.04 ms | 24.93 ms | 0 |
| Static | extract body | 14 | 1 | 0 | 6.34 ms | 27.63 ms | 0 |

Crimson’s CSS-aware reads differed on US EPA, Basecamp, Teenage Engineering.

All three misses carried resource warnings. The three trials for a page share a reference. A warning means a resource was unavailable and cannot establish whether the answer was wrong. This sample is too small to estimate the silent error rate on new sites.

## Saved 1,000-task suite

We replayed 600 extraction tasks from 378 archived HTML responses, 300 application workflows and 100 authenticated sessions with disposable accounts. This is a local regression suite. It did not visit 1,000 live sites. The read path uses static structured extraction without external assets. We compared each selected answer with its recorded visible reference. A successful authenticated run also required a verified grant. Time and RSS use only tasks that all three builds passed.

| Group | Shared successes | Default correct | Previous correct | blood-browser correct | Default ms | Previous ms | blood-browser ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Saved reads | 558 | 600/600 | 600/600 | 558/600 | 8.26 | 8.27 | 12.27 |
| Local apps | 300 | 300/300 | 300/300 | 300/300 | 18.67 | 18.26 | 80.39 |
| Sessions | 100 | 100/100 | 100/100 | 100/100 | 2.80 | 2.82 | 9.07 |
| All tasks | 958 | 1000/1000 | 1000/1000 | 958/1000 | 8.74 | 8.99 | 15.94 |

Crimson reported 595 stylesheet warnings on the archived reads. The candidate marked its projected answers as unverified. We compared them with the references separately. The task score does not measure screenshot completeness.

Local apps had median end-of-task process tree RSS of 14.48 MiB on the new build, 14.36 MiB on the previous build and 208.40 MiB on blood-browser.

Authenticated sessions had median end-of-task process tree RSS of 5.94 MiB on the new build, 5.80 MiB on the previous build and 24.98 MiB on blood-browser.

## Measurement details

- Apple M1 Pro, macOS arm64, on AC power with Low Power Mode off at startup. The binaries were Crimson Agent built with Blood 0.0.25, blood-browser 0.1.12 and Chromium 161.0.8219.4. The candidate weighs 8,061,222 bytes (7.69 MiB). [Exact hashes](run.json) identify the two Crimson binaries despite their shared development version.
- Captures used a 1280 × 800 viewport at 1×. A pixel counts if any RGB channel differs from Chromium by more than 32 after compositing over white. Less than 1% means fewer than 10,240 mismatched pixels. The ledger also includes two-pixel edge F1 and luminance SSIM.
- The cold CLI timing includes process startup and exit. The blood-browser command used `--wait-until load --animations finish` and the same 15-second timeout. Chromium’s timer ends at screenshot receipt after load, up to three seconds for fonts and visible images, finite CSS animation completion and two frames. Peak RSS sums process memory sampled approximately every 2 ms. Sampling can miss peaks and summing can double count shared memory.
- Live requests used separate profiles and ordinary browser behavior. We did not retry failed visits, dismiss consent banners or replace unavailable sites. Sites can change between visits. A single live run cannot separate network latency from execution cost or establish a performance trend. No browser produced any part of another browser’s screenshot.
- The optimized build passed its offline workload. Profile generation reported zero stale functions and 1,965 unprofiled functions. All 1,938 unit tests passed with `BLOOD_RT_SCRUB=1`. Check, lint, integration, Playwright CDP and tests for the release checker passed. The full package release gate was not run. This development build has no independent security audit.
