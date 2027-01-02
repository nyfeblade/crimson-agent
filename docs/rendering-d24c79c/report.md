# Crimson Agent rendering and text accuracy

January 2, 2027 · [Source d24c79c](https://github.com/nyfeblade/crimson-agent/tree/d24c79c143b3e4484aab98a07ef6b5296bd214f5) · macOS arm64 · Blood 0.0.25 · blood-browser 0.1.12 · Chromium 161.0.8219.4

[All 480 capture slots](captures.csv) · [360 text slots](text.csv) · [1,000 tasks](tasks.csv) · [Timing retest](repeat.csv) · [Build hashes](run.json)

**Median pixel mismatch on 14 saved pages went from 12.89% to 2.35%.** 3 pages cleared the 1% target. On the live web, 1 of 13 comparable sites cleared it. The other 7 visits remain in the table.

These are the [same 20 sites as the first test](../unseen-20/unseen-20.md). They informed the fixes, so this run measures progress on known inputs. We kept the snapshots and scoring rule fixed. Chromium provided references only. Crimson made every capture with its own engine.

## Screenshot results

Each saved page contributes the median of three fresh runs. The table reports the median across pages. Δ measures the share of different pixels. Every engine must have a usable frame for every round. Partial frames count. We alternated runs of the older and newer Crimson binaries on both saved sets. Live visits ran once per product.

| Set | Build | Comparable | Pixel mismatch | Below 1% | Time to PNG | Peak RSS | Edge F1 | SSIM |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Saved | Crimson d24c79c | 14/20 | 2.35% | 3/14 | 134.5 ms | 48.6 MiB | 93.51% | 0.945 |
| Saved | Crimson 9afc3cc | 14/20 | 12.89% | 1/14 | 142.9 ms | 61.6 MiB | 55.43% | 0.742 |
| Saved | blood-browser | 14/20 | 0.67% | 10/14 | 212.7 ms | 282.5 MiB | 99.76% | 0.991 |
| Saved | Chromium | 14/20 | Reference | — | 480.7 ms | 437.2 MiB | — | — |
| Live | Crimson d24c79c | 13/20 | 26.81% | 1/13 | 2,239.7 ms | 48.7 MiB | 50.24% | 0.697 |
| Live | blood-browser | 13/20 | 0.95% | 7/13 | 2,089.0 ms | 406.4 MiB | 99.25% | 0.983 |
| Live | Chromium | 13/20 | Reference | — | 1,500.3 ms | 542.0 MiB | — | — |
| Familiar | Crimson d24c79c | 14/15 | 0.47% | 14/14 | 90.8 ms | 34.4 MiB | 99.48% | 0.986 |
| Familiar | Crimson 9afc3cc | 14/15 | 0.47% | 14/14 | 95.7 ms | 34.8 MiB | 99.48% | 0.986 |
| Familiar | blood-browser | 14/15 | 0.63% | 10/14 | 161.3 ms | 228.8 MiB | 99.91% | 0.990 |
| Familiar | Chromium | 14/15 | Reference | — | 400.7 ms | 392.1 MiB | — | — |

### What changed on saved pages

Large visible images get priority within the existing resource limits. Crimson reads intrinsic sizes before decoding pixels, resolves relative background and mask URLs against the supplying stylesheet, and uses the frame display list for visibility and rasterization when geometry holds. Layout accounts for percentage padding, intrinsic grid sizes, SVG ratios and positioned elements. Paint supports text-clipped backgrounds, object positioning and a subset of gradient image masks.

Against Crimson 9afc3cc, Crimson had lower mismatch on 11/14, lower capture time on 9/14 and lower sampled peak memory on 11/14.

Against blood-browser, Crimson had lower mismatch on 2/14, lower capture time on 13/14 and lower sampled peak memory on 14/14.

The 42 timed captures totaled 10.98 s for Crimson, 14.89 s for the previous build and 14.13 s for blood-browser. Totals give slower pages more weight. 30/42 Crimson frames had warnings. Missing work can reduce time and memory.

| Saved page | Prior Δ | New Δ | blood-browser Δ | Prior ms | New ms | Prior MiB | New MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Resend | 8.918% | 0.103% | 0.263% | 471.0 | 439.6 | 104.7 | 95.9 |
| Allbirds | 31.086% | 0.205% | 0.169% | 844.5 | 854.6 | 138.3 | 130.0 |
| WebAIM | 10.192% | 1.309% | 0.806% | 54.2 | 55.0 | 20.2 | 23.0 |
| Ableton | 73.771% | 5.171% | 0.580% | 1094.8 | 364.5 | 68.1 | 46.4 |
| US EPA | 61.584% | 1.148% | 1.290% | 147.0 | 134.4 | 74.5 | 52.8 |
| Cal.com | 11.121% | 11.052% | 0.733% | 199.9 | 182.4 | 48.3 | 48.7 |
| Kottke | 64.418% | 5.556% | 0.646% | 262.1 | 226.5 | 54.9 | 48.4 |
| Godot | 9.274% | 2.035% | 1.456% | 94.8 | 79.0 | 63.8 | 42.8 |
| Tailscale | 0.757% | 0.757% | 0.497% | 113.3 | 114.9 | 42.8 | 42.3 |
| Basecamp | 14.658% | 4.418% | 0.703% | 121.5 | 134.1 | 59.5 | 65.3 |
| Fly.io | 30.627% | 3.663% | 0.462% | 129.1 | 134.7 | 35.4 | 34.0 |
| Design Museum | 1.418% | 1.418% | 1.037% | 138.9 | 134.1 | 67.2 | 59.2 |
| PostHog | 56.098% | 17.019% | 2.716% | 1082.5 | 644.5 | 81.1 | 64.6 |
| Teenage Engineering | 2.664% | 2.664% | 0.149% | 103.6 | 83.0 | 56.2 | 39.6 |

The new build improved 11 of the 14 page medians and tied on three. Resend and Allbirds joined Tailscale below 1%. On the separate familiar set every one of the 42 Chromium references reproduced its earlier image hash. The largest Crimson mismatch there was 0.878%.

The speed and memory gains vary by page. Basecamp rose from 121 to 134 ms and needed about 5.9 MiB more memory. WebAIM needed about 2.8 MiB more. PostHog, the slowest saved page relative to blood-browser, still took 645 ms against 347 ms.

### Balanced timing retest

We ran six additional pairs on each of the 14 saved inputs. Each build went first three times per page. 168/168 PNGs were byte-identical to the same build’s first main capture. These [extra timings](repeat.csv) are separate from the primary results.

| Metric | Previous | Crimson | Pages lower | Median per-page change |
| --- | ---: | ---: | ---: | ---: |
| Time to PNG (ms) | 137.20 | 133.12 | 10/14 | -5.41% |
| Peak RSS (MiB) | 60.02 | 48.53 | 10/14 | -9.78% |

The last column computes the change on each page first. Different sites can occupy the middle of the distribution for each build, so the ratio of the column medians can differ.

## Live visits

These visits measure the default commands with network time included. Pages can serve different content, scripts and consent screens. A challenge or error page cannot serve as a reference. A quick partial result still counts as partial. Check the capture ledger for warnings and timings on every attempt.

| Site | Crimson | blood-browser | Chromium | Saved source |
| --- | ---: | ---: | ---: | ---: |
| [Resend](https://resend.com/) | 0.10% · Partial | 0.26% · Pending | PNG | Yes |
| [Allbirds](https://www.allbirds.com/) | 74.37% · Partial | 6.61% · Pending | PNG | Yes |
| [WebAIM](https://webaim.org/) | 8.76% · Partial | 0.81% · PNG | PNG | Yes |
| [Ableton](https://www.ableton.com/en/) | 81.41% · Partial | 0.60% · Pending | PNG | Yes |
| [US EPA](https://www.epa.gov/) | 3.92% · Partial | 1.30% · PNG | PNG | Yes |
| [Cal.com](https://cal.com/) | 4.87% · Partial | 4.99% · Pending | PNG | Yes |
| [Kottke](https://kottke.org/) | 9.74% · Partial | 5.45% · Pending | PNG | Yes |
| [Sonos](https://www.sonos.com/en-us/home) | Partial | Pending | HTTP 403 | No |
| [Godot](https://godotengine.org/) | Partial | Pending | timeout | Yes |
| [SBB](https://www.sbb.ch/en) | HTTP 403 | Pending | HTTP 403 | No |
| [Tailscale](https://tailscale.com/) | 79.51% · Partial | 0.50% · Pending | PNG | Yes |
| [Smithsonian Magazine](https://www.smithsonianmag.com/) | HTTP 403 | Pending | HTTP 403 | No |
| [Basecamp](https://basecamp.com/) | 30.85% · Partial | 0.95% · Pending | PNG | Yes |
| [NYC.gov](https://www.nyc.gov/) | Redirect blocked | Pending | HTTP 403 | No |
| [Letterboxd](https://letterboxd.com/) | HTTP 403 | timeout | HTTP 403 | No |
| [Fly.io](https://fly.io/) | 5.14% · Partial | 0.46% · Pending | PNG | Yes |
| [Design Museum](https://designmuseum.org/) | 89.37% · Partial | 4.78% · PNG | PNG | Yes |
| [PostHog](https://posthog.com/) | 43.48% · Partial | 16.53% · Pending | PNG | Yes |
| [Omakase](https://omakase.in/) | HTTP 403 | PNG | HTTP 403 | No |
| [Teenage Engineering](https://teenage.engineering/) | 26.81% · Partial | 0.15% · PNG | PNG | Yes |

**All 15 live Crimson images were partial.** Four more visits returned HTTP 403 and one redirect was blocked. Among the 15 images, Crimson reported 11 unavailable scripts, 4 script errors, 12 missing image warnings and 5 stylesheet warnings. Several flags can apply to one page. Even Resend, the sole live result below 1%, reported a script error. A close screenshot says little about whether a click would work.

Tailscale measured 79.51% live and 0.76% on the saved page. Ableton measured 81.41% live and 5.17% saved. Both live captures reported unavailable stylesheets. The snapshots also differ in script state, asset availability and timing. The gap alone cannot tell us how much each factor contributed.

The [preceding development build](https://github.com/nyfeblade/crimson-agent/tree/fcb1fc06dfb23c075a969e5820b9b4cf50143176) measured 17.14% median live mismatch on 13 sites. The final run measured 26.81%. On Tailscale the Crimson output was byte-identical across the two live visits, as was the blood-browser output. The Chromium reference changed with the consent dialog. Tailscale alone went from 17.14% to 79.51% mismatch without a change to Crimson’s image. These single visits should not be used to attribute a speed or accuracy change to a specific patch. See the original [20-site test](../unseen-20/unseen-20.md) for the earlier 44.11% result.

## Visible text

Each answer was compared in order against Chromium’s body.innerText after collapsing whitespace. Exact means all three replies matched. Timings include incorrect answers. The saved DOM has page scripts disabled. CSS-aware mode can fetch up to eight stylesheets and 2 MiB. Static mode fetches the document alone.

| Crimson mode | blood-browser mode | Crimson exact | blood-browser exact | Crimson time | blood-browser time | Crimson misses without warning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CSS-aware | eval innerText | 10/14 | 13/14 | 34.09 ms | 145.58 ms | 0 |
| CSS-aware | extract body | 10/14 | 0/14 | 33.29 ms | 27.88 ms | 0 |
| Static | extract body | 1/14 | 0/14 | 6.10 ms | 28.12 ms | 0 |

Against the **original** Chromium answer hashes, Crimson went from 8/14 to 10/14. The new blood-browser run matched 13/14. In the current innerText comparison, Crimson returned 10 pages without a stylesheet warning. Of those, 0 differed from the current reference. Three repeats reuse one Chromium text reference per page and test. They are repeated measurements of the same documents.

| Saved page | Reference words | Crimson words | Crimson exact | Crimson warning | blood-browser exact |
| --- | ---: | ---: | ---: | ---: | ---: |
| Resend | 2261 | 2261 | Yes | No | Yes |
| Allbirds | 399 | 399 | Yes | No | Yes |
| WebAIM | 320 | 320 | Yes | No | Yes |
| Ableton | 743 | 743 | Yes | No | Yes |
| US EPA | 484 | 508 | No | Yes | Yes |
| Cal.com | 2630 | 2630 | Yes | No | Yes |
| Kottke | 3448 | 3148 | No | Yes | No |
| Godot | 614 | 614 | Yes | No | Yes |
| Tailscale | 1508 | 1508 | Yes | No | Yes |
| Basecamp | 1296 | 1353 | No | Yes | Yes |
| Fly.io | 659 | 659 | Yes | No | Yes |
| Design Museum | 3938 | 3938 | Yes | No | Yes |
| PostHog | 1412 | 1412 | Yes | No | Yes |
| Teenage Engineering | 161 | 169 | No | Yes | Yes |

Cal.com and PostHog were the two wrong CSS-aware replies that previously lacked warnings. Both now match Chromium across all three rounds. The changes handle malformed CSS URL tokens, container-query measurements and SVG text visibility. **Ten unique pages without warnings is a small sample.** A future silent error remains possible.

The remaining four mismatches had stylesheet warnings. EPA, Basecamp and Teenage Engineering exceed the eight-stylesheet budget. On Kottke, both products returned 3,148 words. Chromium returned 3,448 in this run and 3,148 during the preceding development run. The difference equals 25 share menus of 12 words each. Transition timing is a possible cause. We counted the mismatch.

On the ten shared exact answers, median CSS-aware read time was 61.31 ms for Crimson and 145.58 ms for blood-browser. The extraction command on blood-browser uses different text semantics. The innerText comparison is the more useful one for visibility.

## Saved 1,000-task suite

The read tasks used 378 archived HTML responses served over loopback. We also ran 300 local application workflows and 100 authenticated sessions with disposable identities. Authentication requires a verified session grant. The score checks the full normalized visible answer. Timing medians use only tasks all three passed. For the saved HTML, Crimson used static structured reads. Blood Browser ran extract with scripts, images, fonts, media and styles disabled. Neither downloaded additional site resources for those reads. App and session timing starts after client startup. RSS there is a sample at the end of the workflow.

| Workload | Crimson | Previous | blood-browser | Shared | Crimson ms | Previous ms | blood-browser ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Saved reads | 600/600 | 600/600 | 558/600 | 558 | 7.55 | 7.48 | 10.87 |
| Local apps | 300/300 | 300/300 | 299/300 | 299 | 21.10 | 21.25 | 87.45 |
| Sessions | 100/100 | 100/100 | 100/100 | 100 | 3.06 | 3.02 | 9.81 |
| Total | 1000/1000 | 1000/1000 | 957/1000 | 957 | 8.44 | 8.39 | 14.65 |

Crimson emitted 595 stylesheet warnings. Correct answers on these selected targets do not establish complete page visibility. This suite did not repeat the 600 live transfers or certify release readiness.

Crimson finished first on 948 of 957 shared matches. Blood-browser missed 42 saved reads and one local app workflow (flow-057). That workflow passed on the earlier run. Two rows have a blood-browser status of ok but did not match the visible answer. The runner accepted their DOM output, while this comparison requires visible text. The match columns in the task ledger are authoritative.

Across all 1,000 matched tasks for the two Crimson builds, median time was 8.34 ms for the candidate and 8.33 ms for the control. The previous build also matched 1,000/1,000. The small time difference does not establish a speed gain. Median memory on apps and authenticated sessions increased slightly.

Local apps · median end-of-task RSS was 14.50 MiB for Crimson, 14.19 MiB for previous Crimson, 208.50 MiB for blood-browser.

Sessions · median end-of-task RSS was 5.95 MiB for Crimson, 5.86 MiB for previous Crimson, 24.93 MiB for blood-browser.

## How to read the measurements

- Each screenshot covers 1280 × 800 CSS pixels at 1×. A pixel counts when any RGB channel differs from Chromium by more than 32 out of 255 after compositing transparency over white. Lower mismatch is better. A 1% mismatch means 10,240 pixels. Edge F1 uses a two-pixel neighborhood. SSIM averages 8 × 8 luminance blocks. Higher values are better for both.
- The M1 Pro ran on battery in Low Power Mode at the start. Process order rotated. Each CLI used a temporary profile and a 15-second deadline. Time to PNG includes cold startup through exit for the CLIs and through screenshot receipt for Chromium. We sampled the process tree about every 2 ms. Shared pages can count multiple times, and brief peaks can be missed.
- All 20 live URLs were attempted without additional origin grants or challenge workarounds. Chromium waited for load, then up to three seconds for fonts and visible image decoding, finished finite animations and waited two frames. Both sets use the image-ready Chromium capture policy. The familiar set also has fixed reference hashes from the earlier test.
- Saved inputs replay the same content hashes with script execution blocked and asset URLs rewritten to loopback. Each round has its own Chromium reference. Rewriting can affect CSS parsing, including a cursor data URL in the PostHog capture. These snapshots isolate layout and paint from changes on live sites. They cannot test script execution or prove the original collection was complete.
- Six newer sites and one familiar site had no saved source. The capture CSV preserves every slot, including these unavailable rows. See the [original capture protocol](../unseen-20/unseen-20.md) and [earlier task methodology](../agent-9afc3cc.md) for command details.

The [run manifest](run.json) records SHA-256 digests. The optimized Crimson executable measured 8,011,446 bytes. The public preview is a separate build. All 1,918 tests passed with BLOOD_RT_SCRUB=1. Check, lint, integration tests, Playwright CDP smoke tests and the release gate’s own tests passed. The package release gate itself was not rerun. The compiler reported zero stale functions and 1,947 unprofiled functions during the offline profile build.
