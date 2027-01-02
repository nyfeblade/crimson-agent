# Rendering accuracy and command costs

January 2, 2027 · Crimson [9afc3cc](https://github.com/nyfeblade/crimson-agent/tree/9afc3cc3f11a8a77c9d7cc6a628600ee305a46f8) vs [4347627](https://github.com/nyfeblade/crimson-agent/tree/4347627e2b6c947c690db919e93d6edb6603314a) · [All attempts](capture-default-replay.csv) · [Command costs](capture-default-cost.csv) · [Strict captures and text retest](capture-default-checks.csv)

**14/14 pages were below 1% pixel mismatch.** The median across 42 screenshots moved from 0.89% to 0.47%. All 42 individual images passed. The six pages that crossed the threshold were Stripe, GitHub, MDN, Python, Wikipedia and Example Domain. The 15th URL, Product Hunt, denied the original source capture with HTTP 403. It remains in the ledger with no score.

The mean mismatch for this build is **0.58%**. The worst page is Linear at 0.88%. These are 14 distinct saved URLs, each measured three times.

## Head to head

| Build | Nonblank / planned | Warnings | Median ms | p95 ms | Median peak MiB | Highest MiB | Mismatch % ↓ | Edge F1 % ↑ | SSIM ↑ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Crimson previous | 42/45 | 12 | 127.5 | 623.2 | 43.33 | 153.41 | 0.89 | 97.77 | 0.983 |
| Crimson current | 42/45 | 12 | 114.3 | 429.2 | 36.74 | 144.75 | 0.47 | 99.48 | 0.986 |
| blood-browser | 42/45 | 0 | 229.8 | 646.4 | 286.42 | 637.69 | 0.63 | 99.91 | 0.990 |
| Chromium | 42/45 | 0 | 361.3 | 544.6 | 391.28 | 485.03 | — | — | — |

Crimson was faster than blood-browser on 14/14 page medians. Crimson had lower pixel mismatch than blood-browser on 9/14 pages. Blood Browser had better median edge F1 and SSIM, and lower mismatch on Linear, the Hydrogen home and product pages, Vercel and Python. This is a rendering comparison on saved inputs, with fresh processes. It excludes internet latency and live script execution. The same pages were used to diagnose issues, so the figures are in-sample.

The previous and current Crimson binaries ran interleaved on the same machine. Compare those rows directly. The [last report](https://github.com/nyfeblade/crimson-agent/blob/perf/visual-capture/docs/capture-layout.md) used a separate timing run.

Median capture times in rounds one through three were 125.6, 128.0, 127.5 ms for the previous build, 114.2, 115.5, 115.7 ms for this build and 238.0, 215.8, 212.3 ms for blood-browser. The largest current peak occurred on GitHub.

## Per-page medians

| Page | Previous ms | Current ms | blood-browser ms | Chromium ms | Previous % | Current % | blood-browser % | Current warning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Linear](https://linear.app/) | 229.3 | 215.3 | 370.2 | 507.5 | 0.95 | 0.88 | 0.71 | — |
| [Raycast](https://www.raycast.com/) | 160.7 | 150.6 | 389.0 | 464.0 | 0.75 | 0.46 | 0.56 | 3× image_unavailable |
| [Hydrogen shop](https://hydrogen.shop/) | 265.1 | 255.1 | 325.2 | 486.4 | 0.39 | 0.38 | 0.07 | — |
| [Hydrogen product](https://hydrogen.shop/products/v2-snowboard) | 233.0 | 228.4 | 317.1 | 318.3 | 0.56 | 0.55 | 0.21 | — |
| [Hydrogen privacy](https://hydrogen.shop/policies/privacy-policy) | 51.3 | 47.9 | 135.3 | 327.2 | 0.45 | 0.44 | 0.79 | — |
| [Stripe](https://stripe.com/) | 144.7 | 131.8 | 248.6 | 454.7 | 1.30 | 0.46 | 0.89 | — |
| [Vercel](https://vercel.com/) | 139.2 | 127.7 | 231.7 | 363.3 | 0.71 | 0.70 | 0.25 | — |
| [Product Hunt](https://www.producthunt.com/) | — | — | — | — | — | — | — | 3× no source |
| [GitHub](https://github.com/) | 625.5 | 430.6 | 648.2 | 505.1 | 1.38 | 0.45 | 0.48 | 3× image_unavailable |
| [MDN · CSS Grid](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout) | 115.5 | 103.5 | 167.5 | 347.6 | 4.34 | 0.46 | 3.67 | 3× image_unavailable |
| [Python](https://www.python.org/) | 79.9 | 73.9 | 183.7 | 356.2 | 2.30 | 0.75 | 0.54 | — |
| [Wikipedia](https://www.wikipedia.org/) | 73.9 | 61.9 | 193.0 | 395.7 | 2.48 | 0.47 | 1.48 | — |
| [GOV.UK](https://www.gov.uk/) | 62.3 | 57.7 | 136.1 | 317.1 | 0.41 | 0.41 | 0.52 | 3× font_unavailable |
| [Hacker News](https://news.ycombinator.com/) | 46.7 | 46.9 | 121.4 | 359.2 | 0.84 | 0.84 | 1.84 | — |
| [Example Domain](https://example.com/) | 34.4 | 33.5 | 144.9 | 318.5 | 1.51 | 0.87 | 3.37 | — |

Mismatch improved on 12 pages, worsened on 0 and stayed unchanged on 2. Partial PNGs count in every metric. An unflagged capture can still be visually wrong.

Linear moved from 0.95% to 0.88%. Text, icons and illustration placement still differ. A low page-level mismatch can conceal a missing icon or a broken control. The separate live Linear capture used both `--style-origin https://static.linear.app` and `--font-origin https://static.linear.app`. The CLI reported `module_denied, image_unavailable`. The live screenshot has no replay score.

## What changed

- Font selection now resolves named stylistic sets and supports common single-glyph substitutions. Variable font handling accounts for composite outlines, phantom advance points and positioning changes. These paths implement a subset of OpenType.
- Inline layout measures Arabic words after shaping, calculates empty inline-flex baselines and places generated content and borders across lines. Block layout handles adjoining bottom margins. Fractional gaps and padding use 1/64 CSS pixel precision.
- The renderer handles repeated SVG backgrounds and adjusts the placement of masks. Selector matching reuses tokens and generated styles occupy storage only when needed.
- Default text extraction considers CSS visibility. It skips unrelated rules. The raw DOM option remains available. See [agent results](agent-9afc3cc.md) for a separate visible-text comparison.
- All changes apply by CSS, font or layout behavior. The benchmark used the same URLs during development, so it measures progress on known inputs.

Strict capture matched normal PNGs byte for byte on 10/14 pages. Strict failures occurred on Raycast, GitHub, MDN · CSS Grid, GOV.UK. The [strict and text ledger](capture-default-checks.csv) includes the diagnostics.

## Command cost and text checks

The default read now does more work. Median plain-text time rose from 6.54 to 8.02 ms in seven rounds. Median live-text time rose from 10.78 to 12.70 ms. The [agent report](agent-9afc3cc.md#warm-reads-with-and-without-css) separates this behavior change from raw DOM timings.

| Command | Completed | CPU ms | p95 CPU ms | Wall ms | Peak MiB | Highest MiB | GETs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Text · Crimson previous | 42/42 | 4.17 | 6.38 | 6.81 | 5.60 | 7.94 | 1.0 |
| Text · Crimson current | 42/42 | 5.03 | 7.58 | 7.86 | 6.08 | 10.39 | 1.0 |
| Live text · Crimson previous | 42/42 | 8.00 | 15.83 | 10.55 | 11.18 | 20.95 | 1.0 |
| Live text · Crimson current | 42/42 | 9.38 | 15.50 | 12.74 | 12.59 | 20.69 | 1.0 |
| PNG · Crimson previous | 42/42 | 110.32 | 596.71 | 127.01 | 43.23 | 149.06 | 11.5 |
| PNG · Crimson current | 42/42 | 100.44 | 407.48 | 115.46 | 36.80 | 143.75 | 11.5 |
| Text retest · Crimson previous | 98/98 | 4.19 | 6.28 | 6.54 | 5.59 | 7.84 | 1.0 |
| Text retest · Crimson current | 98/98 | 5.26 | 7.44 | 8.02 | 5.99 | 10.38 | 1.0 |
| Live text retest · Crimson previous | 98/98 | 8.22 | 16.49 | 10.78 | 11.20 | 20.72 | 1.0 |
| Live text retest · Crimson current | 98/98 | 9.26 | 16.09 | 12.70 | 12.45 | 21.03 | 1.0 |

All columns are medians except where marked. 6/42 plain text and 6/42 live text outputs matched the previous executable byte for byte. Separate seven-round retests matched 14/98 plain text pairs and 14/98 live text pairs. The previous CLI read raw DOM text. The new CLI uses CSS visibility by default. Identical hashes measure consistency, and different hashes require a visible-text reference for judging accuracy. Single-command CPU is user plus system time, and RSS is maximum resident size measured by macOS wait4, excluding the driver and local server. This does not measure a long-running session.

Across all 42 PNG commands the sum of CPU time changed from 6.07 s to 5.25 s. This weights expensive pages more heavily than the median. The summed wall times for those same commands were 6.69 s and 5.87 s.

The optimized executable grew by 66,128 bytes. Text and live text timing rows above include every new process. Small differences can come from startup and sampling noise. The PNG CPU and memory rows use the separate command run.

### Seven-round PNG retest

We alternated the two Crimson builds for [196 more PNG commands](capture-default-repeat.csv) on the same inputs. The results below use the same per-process measurement as the command table. They are separate from the four-engine comparison.

| Crimson | Completed | Median ms | Mean ms | p95 ms | Median CPU ms | Mean CPU ms | Median peak MiB | Highest MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous | 98/98 | 129.32 | 159.46 | 614.32 | 111.87 | 144.45 | 43.31 | 153.22 |
| Current | 98/98 | 113.40 | 139.14 | 430.50 | 98.46 | 124.69 | 36.88 | 146.56 |

Each repeat used a fresh process. The previous build reproduced its original PNG byte for byte in 98/98 captures. The current build reproduced its original in 98/98.

[SVG resource diagnostic](capture-default-sprite.csv) records 36 additional Wikipedia captures. We alternated serving one SVG sprite and returning HTTP 404 for it. These deliberately missing images do not enter the main score.

## Method

- Apple M1 Pro on macOS 27.2.1, Blood 0.0.25. The laptop reported battery power and Low Power Mode. Three rounds of fresh processes, rotated order, 1280 × 800 at 1×, 15-second timeout. Fifteen URLs span 13 hosts. A SHA-256 check verified the same saved DOM and asset manifest before each replay over loopback. Scripts, active embeds and event handlers were stripped. Each engine rendered its own PNG. See the [live comparison](https://github.com/nyfeblade/crimson-agent/blob/perf/visual-capture/docs/visual-capture.md) for earlier network results.
- Crimson ran `screenshot URL --width 1280 --height 800 -o FILE`. blood-browser 0.1.12 ran `screenshot URL --viewport 1280x800 --wait-until load --animations finish --timeout-ms 15000 -o FILE`. Text trials used `text URL --selector body` with and without `--live`. CLI timing includes startup through exit. Chrome for Testing 161.0.8219.4 used CDP and its timer stopped after the PNG was written. Process-tree RSS sampling every ~2 ms can miss short peaks or double count shared memory. p95 uses nearest rank.
- Pixel mismatch counts any RGB channel differing by more than 32 out of 255. Scores use the same fixed image-ready Chromium screenshots as the previous run. The fresh Chromium pass reproduced 42/42 references byte for byte. Against fresh references the medians were 0.89% previously, 0.47% currently and 0.63% for blood-browser. The reference waits up to three seconds for fonts and visible image decoding, finishes finite animations, pauses loops and waits two animation frames. The fresh pass logged 12 animation errors and 0 image decode errors.
- Edge F1 matches luminance transitions within two pixels. SSIM averages 8 × 8 luminance blocks. Higher is better for both. Flat backgrounds can hide errors in small controls. The ledger retains all 180 planned main slots and 45 additional Chromium slots. The screenshots and saved pages remain local.

| Executable | Bytes | SHA-256 |
| --- | ---: | ---: |
| Crimson previous | 7,912,214 | `279ffc5617388b9e87d39332c461ec420ed97d515005857e71655b01bd59675f` |
| Crimson current | 7,978,342 | `854dea85b8ec4ffb7969dae532ece816cb4eef14f37330f4708048f30a3bf4ac` |
| blood-browser | 25,660,512 | `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84` |
| Chromium | 184,091,072 | `b2385885acf7cf1ce8623b8e47eb8512b148a5ba48faa821f2da0bbaad70fb3b` |

Blood tests with runtime scrubbing enabled reported `ok listed=0 picked=1893 executed=1893 passed=1893 failed=0 skipped=0 refused=0`. Type checks, lint, integration tests, Playwright CDP locator checks and release-gate unit tests passed. The 1,000-task agent suite and full release gates are separate from this rendering comparison. No new release was published.
