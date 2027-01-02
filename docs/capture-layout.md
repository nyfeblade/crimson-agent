# Rendering accuracy and command costs

January 1, 2027 · Crimson [4347627](https://github.com/nyfeblade/crimson-agent/tree/4347627e2b6c947c690db919e93d6edb6603314a) vs [23751bf](https://github.com/nyfeblade/crimson-agent/tree/23751bfe4f153767d0cb7ed5e151bb19a57b60a5) · [All attempts](capture-layout-replay.csv) · [Command costs](capture-layout-cost.csv) · [Strict captures and text retest](capture-layout-checks.csv)

**8/14 pages were below 1% pixel mismatch.** The median across 42 screenshots moved from 0.96% to 0.89%. The pages under 1% were Linear, Raycast, Hydrogen shop, Hydrogen product, Hydrogen privacy, Vercel, GOV.UK, Hacker News. The 15th URL, Product Hunt, denied the original source capture with HTTP 403. It remains in the ledger with no score.

The two middle page scores are Hacker News at 0.84% and Linear at 0.95%. Mean mismatch fell from 1.94% to **1.31%**. Blood Browser averaged 1.10% and cleared the 1% threshold on 10 pages. The worst page is MDN · CSS Grid at 4.34%. These are 14 distinct saved URLs, each measured three times.

## Head to head

| Build | Nonblank / planned | Warnings | Median ms | p95 ms | Median peak MiB | Highest MiB | Mismatch % ↓ | Edge F1 % ↑ | SSIM ↑ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Crimson previous | 42/45 | 9 | 131.9 | 609.1 | 43.13 | 151.09 | 0.96 | 95.04 | 0.976 |
| Crimson current | 42/45 | 12 | 162.4 | 617.8 | 43.59 | 154.19 | 0.89 | 97.77 | 0.983 |
| blood-browser | 42/45 | 0 | 282.7 | 611.1 | 280.69 | 627.64 | 0.63 | 99.91 | 0.990 |
| Chromium | 42/45 | 0 | 476.0 | 601.5 | 391.56 | 484.23 | — | — | — |

Crimson was faster than blood-browser on 13/14 page medians. GitHub was the exception at 710 ms versus 686 ms. Crimson had lower pixel mismatch than blood-browser on 4/14 pages. This is a rendering comparison on saved inputs, with fresh processes. It excludes internet latency and live script execution. The same pages were used to diagnose issues, so the figures are in-sample.

The previous and current Crimson binaries ran interleaved on the same machine. Compare those rows directly. The [last report](https://github.com/nyfeblade/crimson-agent/blob/perf/visual-capture/docs/capture-fonts.md) used a separate timing run.

Median capture times in rounds one through three were 128.1, 120.2, 135.0 ms for the previous build, 144.7, 137.1, 168.4 ms for this build and 292.2, 257.0, 271.9 ms for blood-browser. The largest current peak occurred on GitHub.

## Per-page medians

| Page | Previous ms | Current ms | blood-browser ms | Chromium ms | Previous % | Current % | blood-browser % | Current warning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Linear](https://linear.app/) | 213.3 | 216.7 | 362.6 | 571.7 | 1.07 | 0.95 | 0.71 | — |
| [Raycast](https://www.raycast.com/) | 155.4 | 166.3 | 480.4 | 523.2 | 0.75 | 0.75 | 0.56 | 3× image_unavailable |
| [Hydrogen shop](https://hydrogen.shop/) | 248.0 | 254.5 | 384.1 | 567.8 | 0.39 | 0.39 | 0.07 | — |
| [Hydrogen product](https://hydrogen.shop/products/v2-snowboard) | 234.6 | 242.8 | 340.4 | 369.4 | 0.56 | 0.56 | 0.21 | — |
| [Hydrogen privacy](https://hydrogen.shop/policies/privacy-policy) | 49.9 | 58.3 | 146.4 | 452.7 | 0.45 | 0.45 | 0.79 | — |
| [Stripe](https://stripe.com/) | 170.4 | 227.2 | 300.3 | 547.3 | 4.72 | 1.30 | 0.89 | — |
| [Vercel](https://vercel.com/) | 139.0 | 168.9 | 313.9 | 474.3 | 0.73 | 0.71 | 0.25 | — |
| [Product Hunt](https://www.producthunt.com/) | — | — | — | — | — | — | — | 3× no source |
| [GitHub](https://github.com/) | 620.7 | 709.6 | 685.6 | 573.3 | 2.05 | 1.38 | 0.48 | 3× image_unavailable |
| [MDN · CSS Grid](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout) | 114.2 | 128.2 | 203.0 | 410.1 | 5.63 | 4.34 | 3.67 | 3× image_unavailable |
| [Python](https://www.python.org/) | 87.2 | 81.9 | 195.7 | 414.6 | 3.44 | 2.30 | 0.54 | — |
| [Wikipedia](https://www.wikipedia.org/) | 71.5 | 76.5 | 250.6 | 477.6 | 3.00 | 2.48 | 1.48 | — |
| [GOV.UK](https://www.gov.uk/) | 62.1 | 61.9 | 152.5 | 420.1 | 0.41 | 0.41 | 0.52 | 3× font_unavailable |
| [Hacker News](https://news.ycombinator.com/) | 55.0 | 50.1 | 126.9 | 404.2 | 0.84 | 0.84 | 1.84 | — |
| [Example Domain](https://example.com/) | 32.6 | 36.7 | 164.7 | 367.2 | 3.16 | 1.51 | 3.37 | — |

Mismatch improved on 8 pages, worsened on 0 and stayed unchanged on 6. Partial PNGs count in every metric. An unflagged capture can still be visually wrong.

Linear moved from 1.07% to 0.95%. Text, icons and illustration placement still differ. Stripe and MDN remain visibly incorrect. The separate live Linear capture used both `--style-origin https://static.linear.app` and `--font-origin https://static.linear.app`. The CLI reported `module_denied, image_unavailable`. The live screenshot has no replay score.

## What changed

- Grid placement now distinguishes the two axes of `place-items`. Flex rows reserve space for generated boxes and respect the assigned widths of block children. Automatic vertical insets retain the static position in block flow.
- Horizontal percentage margins use the containing width for block boxes, floats and row flex items. Logical sizes and borders follow writing mode. Stable root gutters reserve space on the canvas.
- Text can use a web face’s `size-adjust` and reuse captured faces for generated content. On macOS the renderer reads selected glyph data from installed system and fallback fonts. This adds work for some scripts and does not implement complete multilingual text shaping.
- Paint supports hard-light blending, single-image alpha masks on solid fills, and correct SVG gradient stops when the closing tag is explicit. Missing image resources can leave holes in a frame. Complex multi-layer masks remain unsupported.
- All changes apply by CSS, font or layout behavior. The benchmark used the same URLs during development, so it measures progress on known inputs.

Strict capture matched normal PNGs byte for byte on 10/14 pages. Strict failures occurred on Raycast, GitHub, MDN · CSS Grid, GOV.UK. The [strict and text ledger](capture-layout-checks.csv) includes the diagnostics.

## Command cost and text checks

| Command | Completed | CPU ms | p95 CPU ms | Wall ms | Peak MiB | Highest MiB | GETs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Text · Crimson previous | 42/42 | 4.39 | 6.27 | 7.64 | 5.50 | 7.78 | 1.0 |
| Text · Crimson current | 42/42 | 4.31 | 7.07 | 7.81 | 5.62 | 8.83 | 1.0 |
| Live text · Crimson previous | 42/42 | 7.93 | 14.88 | 11.73 | 11.10 | 20.75 | 1.0 |
| Live text · Crimson current | 42/42 | 7.79 | 16.31 | 11.93 | 11.46 | 20.83 | 1.0 |
| PNG · Crimson previous | 42/42 | 95.65 | 513.64 | 117.03 | 42.98 | 149.91 | 11.5 |
| PNG · Crimson current | 42/42 | 103.06 | 543.94 | 123.32 | 43.30 | 151.72 | 11.5 |
| Text retest · Crimson previous | 98/98 | 4.41 | 6.18 | 7.49 | 5.52 | 8.48 | 1.0 |
| Text retest · Crimson current | 98/98 | 4.37 | 6.45 | 7.51 | 5.62 | 8.81 | 1.0 |
| Live text retest · Crimson previous | 98/98 | 7.65 | 15.08 | 11.27 | 11.18 | 20.53 | 1.0 |
| Live text retest · Crimson current | 98/98 | 8.03 | 15.89 | 11.57 | 11.27 | 20.98 | 1.0 |

All columns are medians except where marked. 42/42 plain text and 42/42 live text outputs matched the previous executable byte for byte. Separate seven-round retests matched 98/98 plain text pairs and 98/98 live text pairs. Matching earlier text checks consistency only. Single-command CPU is user plus system time, and RSS is maximum resident size measured by macOS wait4, excluding the driver and local server. This does not measure a long-running session.

Across all 42 PNG commands the sum of CPU time changed from 5.29 s to 5.57 s. This weights expensive pages more heavily than the median. The summed wall times for those same commands were 6.39 s and 6.65 s.

The optimized executable changed by +33,024 bytes. Text and live text timing rows above include every new process. Small differences can come from startup and sampling noise. The PNG CPU and memory rows use the separate command run.

### Seven-round PNG retest

We alternated the two Crimson builds for [196 more PNG commands](capture-layout-repeat.csv) on the same inputs. The results below use the same per-process measurement as the command table. They are separate from the four-engine comparison.

| Crimson | Completed | Median ms | Mean ms | p95 ms | Median CPU ms | Mean CPU ms | Median peak MiB | Highest MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous | 98/98 | 109.33 | 139.74 | 500.53 | 92.22 | 120.60 | 43.02 | 151.14 |
| Current | 98/98 | 114.27 | 147.08 | 538.76 | 96.83 | 127.28 | 43.36 | 154.61 |

The seven-round comparison showed a 4.5% increase in median wall time and a 5.0% increase in median CPU time. Median peak RSS increased by 0.34 MiB. Each repeat used a fresh process. The previous build reproduced its original PNG byte for byte in 98/98 captures. The current build reproduced its original in 98/98.

[SVG resource diagnostic](capture-layout-sprite.csv) records 36 additional Wikipedia captures. We alternated serving one SVG sprite and returning HTTP 404 for it. These timings and deliberately missing images do not enter the main score.

## Remaining differences

Six pages remain above the goal. MDN has menu spacing and text alignment differences. Wikipedia and Example still have font, shaping and spacing differences. Python has inaccurate icon and text rendering. On GitHub, both the small input label and its placeholder are visible at rest. On Stripe a second line of the animated counter can remain visible. These examples describe visible differences. They do not assign every changed pixel to a cause.

## Method

- Apple M1 Pro on macOS 27.2.1, Blood 0.0.25. Three rounds of fresh processes, rotated order, 1280 × 800 at 1×, 15-second timeout. Fifteen URLs span 13 hosts. A SHA-256 check verified the same saved DOM and asset manifest before each replay over loopback. Scripts, active embeds and event handlers were stripped. Each engine rendered its own PNG. See the [live comparison](https://github.com/nyfeblade/crimson-agent/blob/perf/visual-capture/docs/visual-capture.md) for earlier network results.
- Crimson ran `screenshot URL --width 1280 --height 800 -o FILE`. blood-browser 0.1.12 ran `screenshot URL --viewport 1280x800 --wait-until load --animations finish --timeout-ms 15000 -o FILE`. Text trials used `text URL --selector body` with and without `--live`. CLI timing includes startup through exit. Chrome for Testing 161.0.8219.4 used CDP and its timer stopped after the PNG was written. Process-tree RSS sampling every ~2 ms can miss short peaks or double count shared memory. p95 uses nearest rank.
- Pixel mismatch counts any RGB channel differing by more than 32 out of 255. Scores use the same fixed image-ready Chromium screenshots as the previous run. The fresh Chromium pass reproduced 42/42 references byte for byte. Against fresh references the medians were 0.96% previously, 0.89% currently and 0.63% for blood-browser. The reference waits up to three seconds for fonts and visible image decoding, finishes finite animations, pauses loops and waits two animation frames. The fresh pass logged 12 animation errors and 0 image decode errors.
- Edge F1 matches luminance transitions within two pixels. SSIM averages 8 × 8 luminance blocks. Higher is better for both. Flat backgrounds can hide errors in small controls. The ledger retains all 180 planned main slots and 45 additional Chromium slots. The screenshots and saved pages remain local.

| Executable | Bytes | SHA-256 |
| --- | ---: | ---: |
| Crimson previous | 7,879,190 | `59562a6b0fd257b3aadb01d4b14d45b83e35ef30298cfa2d1b41b441932dd60d` |
| Crimson current | 7,912,214 | `279ffc5617388b9e87d39332c461ec420ed97d515005857e71655b01bd59675f` |
| blood-browser | 25,660,512 | `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84` |
| Chromium | 184,091,072 | `b2385885acf7cf1ce8623b8e47eb8512b148a5ba48faa821f2da0bbaad70fb3b` |

Blood tests with runtime scrubbing enabled reported `ok listed=0 picked=1865 executed=1865 passed=1865 failed=0 skipped=0 refused=0`. Type checks, lint, integration tests, Playwright CDP locator checks and release-gate unit tests passed. The 1,000-task agent suite and full release gates are separate from this rendering comparison. No new release was published.
