# Screenshot performance and pixel accuracy

January 1, 2027 · [Current cf615d3](https://github.com/nyfeblade/crimson-agent/tree/cf615d3c0d9a52c0ea5ebe439177667b4f0cb4ff) · [Previous f624f0b](https://github.com/nyfeblade/crimson-agent/tree/f624f0b2806bc049f6ad39dd062c3713078ceeed) · [All capture attempts](capture-replay.csv) · [CPU and memory samples](capture-cost.csv)

**Median Crimson capture time fell 50.7% and median pixel mismatch fell from 9.44% to 4.69%.** Fourteen saved pages were each replayed three times. The comparison uses fresh processes and fixed Chromium screenshots. [The earlier run](visual-capture.md) also covers independent live loads. This rerun measures rendering of supplied content, with no live page scripts or internet latency.

## Head to head

| Build | Nonblank / planned | Warnings | Median ms | p95 ms | Median peak MiB | Highest MiB | Mismatch % ↓ | Edge F1 % ↑ | SSIM ↑ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Crimson previous | 42/45 | 9 | 455.3 | 4,760.0 | 54.2 | 395.0 | 9.44 | 58.14 | 0.840 |
| Crimson current | 42/45 | 6 | 224.7 | 1,185.7 | 50.1 | 386.4 | 4.69 | 68.07 | 0.880 |
| blood-browser | 42/45 | 0 | 223.8 | 642.2 | 286.1 | 625.7 | 0.63 | 99.91 | 0.990 |
| Chromium | 42/45 | 0 | 409.6 | 552.0 | 391.4 | 483.6 | — | — | — |

Wall time and sampled peak process-tree RSS use the main timing run. Accuracy uses a separate Chromium capture that waited for visible image decoding. Chromium is the reference. All metrics pool the 42 observations per build, including partial images. Product Hunt denied the original source capture. Its three planned attempts per build have no time or score.

- Crimson was faster than blood-browser on **10/14** page medians. The slower pages were Stripe, Vercel, GitHub, MDN · CSS Grid.
- Crimson had a lower median mismatch than blood-browser on **0/14** pages. Missing pixels and slightly displaced text both count toward mismatch.
- The four largest reductions in mismatch came from Linear, Hydrogen product, Wikipedia, GOV.UK. The pages in this comparison were used for diagnosis. These results are in-sample.

The pooled median is within 1 ms of blood-browser. Three rounds are too few to rank the two by that margin. The p95 still favors blood-browser. On GitHub alone, Crimson dropped from about 4.8 seconds to 1.2 seconds but still took nearly twice as long as blood-browser.

## Per-page medians

| Page | Before ms | Now ms | blood-browser ms | Chromium ms | Before % | Now % | blood-browser % | Current warning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Linear](https://linear.app/) | 842.7 | 229.6 | 398.4 | 552.0 | 10.06 | 3.96 | 0.71 | — |
| [Raycast](https://www.raycast.com/) | 455.1 | 220.2 | 398.4 | 496.9 | 4.09 | 4.09 | 0.56 | 3× image_unavailable |
| [Hydrogen shop](https://hydrogen.shop/) | 651.9 | 267.9 | 330.4 | 408.6 | 1.40 | 1.40 | 0.07 | — |
| [Hydrogen product](https://hydrogen.shop/products/v2-snowboard) | 455.6 | 231.8 | 312.9 | 330.1 | 17.93 | 1.69 | 0.21 | — |
| [Hydrogen privacy](https://hydrogen.shop/policies/privacy-policy) | 86.8 | 47.5 | 136.9 | 351.3 | 5.50 | 5.50 | 0.79 | — |
| [Stripe](https://stripe.com/) | 796.3 | 288.8 | 250.1 | 493.7 | 10.14 | 10.14 | 0.89 | — |
| [Vercel](https://vercel.com/) | 1,106.3 | 267.6 | 224.2 | 359.0 | 4.04 | 4.04 | 0.25 | — |
| [Product Hunt](https://www.producthunt.com/) | — | — | — | — | — | — | — | 3× no source |
| [GitHub](https://github.com/) | 4,791.0 | 1,185.9 | 642.2 | 516.6 | 11.26 | 11.26 | 0.48 | 3× image_unavailable |
| [MDN · CSS Grid](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout) | 644.1 | 274.2 | 182.6 | 386.4 | 8.82 | 8.82 | 3.67 | — |
| [Python](https://www.python.org/) | 183.4 | 137.9 | 199.7 | 452.5 | 28.26 | 28.26 | 0.54 | — |
| [Wikipedia](https://www.wikipedia.org/) | 47.9 | 42.9 | 212.6 | 436.4 | 12.57 | 4.81 | 1.48 | — |
| [GOV.UK](https://www.gov.uk/) | 105.7 | 71.5 | 147.0 | 351.9 | 11.10 | 4.56 | 0.52 | — |
| [Hacker News](https://news.ycombinator.com/) | 40.0 | 39.6 | 125.6 | 357.7 | 7.84 | 7.84 | 1.84 | — |
| [Example Domain](https://example.com/) | 31.8 | 31.6 | 150.5 | 341.6 | 3.37 | 3.37 | 3.37 | — |

The percentages show pixels where at least one RGB channel differs by more than 32 out of 255. Lower is better. Compare text shape, missing icons and control placement alongside this metric. Large flat backgrounds can dominate a screenshot. A PNG with no warning can still contain layout errors.

Four pages improved on mismatch and ten stayed unchanged. The largest remaining mismatch is Python.org at 28.26%. Its header, search area and code sample still differ visibly. GOV.UK gained its missing search field but lost 0.28 percentage points of edge F1. GitHub and Raycast each returned three partial images. Wikipedia stopped reporting an unavailable image when the closed dialog was hidden.

## What changed

- CSS keeps the selector tokens it already parsed, indexes attribute and root rules, and uses a conservative class filter for unkeyed rules. The full matcher resolves possible matches. Cascade sorting moves indices and custom properties are resolved by name.
- In a one-shot export, AVIF headers supply dimensions before rasterization. After animation sampling, the paint list determines which image pixels the frame needs. Transformed subtrees are retained conservatively. Strict mode still decodes scheduled AVIFs. An offscreen image with a valid header may have corrupt pixels that a regular single-frame export never decodes.
- Inline SVGs use the CSS viewport when there is no viewBox. A single export can skip offscreen SVG rasterization. Persistent pages retain their full image preparation path.
- Layout transfers definite widths through aspect ratios, applies sticky constraints before translation, respects closed dialogs, and lays out cell children of CSS tables without rows. Flat backgrounds with a pair of opaque alpha masks excluding the content box use border drawing. This covers a specific CSS masking pattern. Mixed table row structures and general mask compositing still need work.

In a separate strict capture check, 12 pages produced the exact same PNG bytes as their standard captures. Strict mode rejected GitHub and Raycast with `image_unavailable`. The [diagnostic rows](capture-checks.csv) also include the text retest below.

## CPU and agent read paths

| Command | Completed | CPU ms | p95 CPU ms | Wall ms | Peak MiB | Highest MiB | GETs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Text · Crimson previous | 42/42 | 4.51 | 6.54 | 7.23 | 5.52 | 8.72 | 1.0 |
| Text · Crimson current | 42/42 | 4.55 | 6.38 | 7.85 | 5.51 | 8.70 | 1.0 |
| Live text · Crimson previous | 42/42 | 9.55 | 97.74 | 12.68 | 10.99 | 20.12 | 1.0 |
| Live text · Crimson current | 42/42 | 8.16 | 16.03 | 11.49 | 10.98 | 20.22 | 1.0 |
| PNG · Crimson previous | 42/42 | 437.48 | 4,757.66 | 456.23 | 54.16 | 393.80 | 8.5 |
| PNG · Crimson current | 42/42 | 204.53 | 1,174.54 | 224.22 | 50.96 | 386.45 | 8.0 |

Median values except where marked. 42/42 plain text outputs and 42/42 live text outputs matched the previous executable byte for byte. Consistency with the prior build does not establish correctness against Chromium. The separate CPU pass uses macOS wait4 for process user plus system time and maximum RSS. The driver and server are excluded. These numbers describe a single command. They do not measure a long-lived agent session.

The small plain text slowdown also appeared in a separate seven-round retest. Median wall time went from 7.33 to 7.79 ms, CPU time from 4.50 to 4.57 ms, and peak RSS from 5.56 to 5.54 MiB. All 98 paired outputs were identical. The strict PNG rows compare against normal captures. Text retest rows compare against the prior executable.

## How the comparison was made

- Apple M1 Pro on battery with Low Power Mode, macOS 27.2.1, Blood 0.0.25. Three rounds of fresh processes, rotated order, 1280 × 800 at 1×, 15-second timeout. The 15 selected URLs cover 13 hosts, including three Hydrogen routes. Identical saved DOMs and asset manifests were checked by SHA-256 and served locally. Active embeds, scripts and event handlers were stripped. No engine provided a fallback for another.
- Crimson ran `screenshot URL --width 1280 --height 800 -o FILE`. blood-browser 0.1.12 used `screenshot URL --viewport 1280x800 --wait-until load --animations finish --timeout-ms 15000 -o FILE`. CPU trials also used `text URL --selector body` with and without `--live`. CLI timing includes startup through exit. Chrome for Testing 161.0.8219.4 was driven by CDP through writing the PNG. Process-tree sampling every ~2 ms can miss short peaks or double count shared memory. p95 is nearest rank.
- For the primary accuracy comparison the previous image-ready Chromium references were held fixed between builds. Repeating the reference procedure reproduced 42/42 files byte for byte. Against the fresh references the median mismatch was 9.44% before, 4.69% now and 0.63% for blood-browser. The fresh reference attempts to await fonts and decode in-view images for up to three seconds, finish finite CSS animations, pause loops and wait two animation frames. Chromium reported 12 animation control errors and no image decode errors in that second pass. The ledger includes scores against the earlier load event.
- Edge F1 compares luminance transitions within two pixels. SSIM averages 8 × 8 luminance blocks. Both reward higher scores. The CSV retains requests, diagnostics and hashes, including all 180 main slots and 45 additional Chromium slots. Screenshots and saved source documents remain local.

| Executable | Bytes | SHA-256 |
| --- | ---: | ---: |
| Crimson previous | 7,680,870 | `5941dee5dae4b0a721ad90f310dbc712c802a2d3b6b92bbfc9488c612b823da3` |
| Crimson current | 7,697,414 | `e3146b4d7549f23ada79e14edda61ced48283772c5b627656430384ddfa5626c` |
| blood-browser | 25,660,512 | `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84` |
| Chromium | 184,091,072 | `b2385885acf7cf1ce8623b8e47eb8512b148a5ba48faa821f2da0bbaad70fb3b` |

The profile-guided build used the repository’s offline training workload. The compiler reported no stale functions and 1,852 unprofiled functions. The 1,790 Blood tests passed with runtime scrubbing enabled. Type checks, integration tests, Playwright CDP locator checks and release-gate unit tests passed. Lint returned one loop-style suggestion. This experimental build has no new release tag. The full launch gate and the live 1,000-task suite were outside this rendering rerun.
