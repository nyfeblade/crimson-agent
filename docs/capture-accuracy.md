# Screenshot accuracy and cost

January 1, 2027 · Crimson [3d31946](https://github.com/nyfeblade/crimson-agent/tree/3d319469b3f8d0ef002ded8d420a2b792924be84) vs [cf615d3](https://github.com/nyfeblade/crimson-agent/tree/cf615d3c0d9a52c0ea5ebe439177667b4f0cb4ff) · [All attempts](capture-accuracy-replay.csv) · [Command costs](capture-accuracy-cost.csv) · [Strict captures and text retest](capture-accuracy-checks.csv)

**2/14 pages were below 1% pixel mismatch.** The median across 42 screenshots moved from 4.69% to 4.31%. The Hydrogen homepage scored 0.48% and the snowboard product page scored 0.92%. The 15th URL, Product Hunt, denied the original source capture with HTTP 403. It remains in the ledger with no score.

## Head to head

| Build | Nonblank / planned | Warnings | Median ms | p95 ms | Median peak MiB | Highest MiB | Mismatch % ↓ | Edge F1 % ↑ | SSIM ↑ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Crimson previous | 42/45 | 6 | 190.5 | 982.0 | 50.98 | 386.30 | 4.69 | 68.07 | 0.880 |
| Crimson current | 42/45 | 6 | 101.5 | 589.6 | 43.04 | 382.56 | 4.31 | 77.26 | 0.890 |
| blood-browser | 42/45 | 0 | 191.7 | 546.8 | 221.34 | 560.48 | 0.63 | 99.91 | 0.990 |
| Chromium | 42/45 | 0 | 342.6 | 454.4 | 390.84 | 484.50 | — | — | — |

Crimson was faster than blood-browser on 13/14 page medians. Blood-browser was faster on GitHub. Crimson had lower pixel mismatch than blood-browser on 1/14 pages. This is a rendering comparison on saved inputs, with fresh processes. It excludes internet latency and live script execution. The same pages were used to diagnose issues, so the figures are in-sample.

Use the two Crimson rows above for before and after. Both builds ran under the same power settings. The [previous report](https://github.com/nyfeblade/crimson-agent/blob/0e688eb7546cd81ad7112a1192eaa5ed5fc21225/docs/capture-replay.md) recorded a separate run on battery with Low Power Mode.

The pooled median was 47.0% lower than blood-browser and 46.7% lower than the previous build. The three round medians were 106.0, 100.9 and 103.8 ms for Crimson and 202.0, 175.6 and 176.0 ms for blood-browser. The p95 still favored blood-browser. The main remaining timing outlier was GitHub.

The mean mismatch across the same observations fell from 7.13% to 6.07%. Blood-browser averaged 1.10% and cleared 1% on 10/14 pages. All 42 previous Crimson PNGs reproduced their prior hashes.

## Per-page medians

| Page | Previous ms | Current ms | blood-browser ms | Chromium ms | Previous % | Current % | blood-browser % | Current warning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Linear](https://linear.app/) | 197.1 | 182.7 | 314.3 | 455.2 | 3.96 | 3.96 | 0.71 | — |
| [Raycast](https://www.raycast.com/) | 187.7 | 124.4 | 317.4 | 411.8 | 4.09 | 4.09 | 0.56 | 3× image_unavailable |
| [Hydrogen shop](https://hydrogen.shop/) | 221.5 | 226.3 | 271.0 | 339.6 | 1.40 | 0.48 | 0.07 | — |
| [Hydrogen product](https://hydrogen.shop/products/v2-snowboard) | 191.3 | 192.4 | 258.6 | 330.8 | 1.69 | 0.92 | 0.21 | — |
| [Hydrogen privacy](https://hydrogen.shop/policies/privacy-policy) | 40.5 | 43.2 | 111.4 | 279.4 | 5.50 | 2.58 | 0.79 | — |
| [Stripe](https://stripe.com/) | 241.8 | 130.7 | 201.0 | 425.3 | 10.14 | 10.14 | 0.89 | — |
| [Vercel](https://vercel.com/) | 229.3 | 128.7 | 191.9 | 342.4 | 4.04 | 2.20 | 0.25 | — |
| [Product Hunt](https://www.producthunt.com/) | — | — | — | — | — | — | — | 3× no source |
| [GitHub](https://github.com/) | 984.5 | 591.0 | 546.8 | 444.1 | 11.26 | 11.26 | 0.48 | 3× image_unavailable |
| [MDN · CSS Grid](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout) | 225.6 | 84.4 | 141.1 | 323.0 | 8.82 | 8.79 | 3.67 | — |
| [Python](https://www.python.org/) | 118.2 | 65.3 | 153.3 | 316.0 | 28.26 | 23.33 | 0.54 | — |
| [Wikipedia](https://www.wikipedia.org/) | 36.4 | 41.7 | 160.1 | 355.3 | 4.81 | 4.75 | 1.48 | — |
| [GOV.UK](https://www.gov.uk/) | 62.2 | 52.4 | 113.9 | 315.8 | 4.56 | 4.53 | 0.52 | — |
| [Hacker News](https://news.ycombinator.com/) | 32.6 | 39.4 | 101.5 | 295.9 | 7.84 | 4.59 | 1.84 | — |
| [Example Domain](https://example.com/) | 27.6 | 30.7 | 121.0 | 272.3 | 3.37 | 3.35 | 3.37 | — |

Mismatch improved on 11 pages, worsened on 1 and stayed unchanged on 2. Partial PNGs count in every metric. Missing images on GitHub and Raycast are visible in the warnings. Python.org still has a wrapped search control and incorrect code formatting. Linear still differs in text, icons and illustration placement. Even an unflagged capture can be visually wrong.

Linear moved from 3.9633% to 3.9636%, three additional mismatched pixels out of 1,024,000. The live Linear capture was separate. It warned about a blocked module and an unavailable image. The replay used the saved DOM and did not exercise that live loading path.

## What changed

- Layout propagates additional height into nested single-line flex containers and resolves auto-width floats before positioning their children. It collapses spaces across adjacent inline items, snaps borders for the 1× viewport and counts pseudo-element margins.
- CSS rejects unsupported white-space keywords before they can win the cascade. Generated text decodes hexadecimal escapes. Preformatted blocks no longer get a custom background or padding.
- macOS captures load requested Verdana, Georgia and Helvetica Neue faces from fixed system paths. Selected collection faces share one read. Only the tables for requested faces are retained. The renderer still lacks full web font matching.
- CSS matching checks required ancestor classes before trying indexed selectors. Ordinary trees restore variable bindings on scope exit. Shadow trees and non-inheriting custom properties keep separate scopes.
- Image discovery checks transformed group bounds. Axis-aligned SVG gradients reuse colors across rows or columns. The PNG encoder can consume the original framebuffer.

Strict capture matched normal PNGs byte for byte on 12/14 pages. Strict mode rejected Raycast and GitHub because of missing images. The [strict and text ledger](capture-accuracy-checks.csv) includes the diagnostics.

## Command cost and text checks

| Command | Completed | CPU ms | p95 CPU ms | Wall ms | Peak MiB | Highest MiB | GETs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Text · Crimson previous | 42/42 | 3.65 | 5.34 | 5.95 | 5.48 | 7.73 | 1.0 |
| Text · Crimson current | 42/42 | 3.63 | 5.20 | 6.02 | 5.45 | 8.66 | 1.0 |
| Live text · Crimson previous | 42/42 | 6.54 | 13.01 | 9.26 | 10.77 | 19.91 | 1.0 |
| Live text · Crimson current | 42/42 | 6.67 | 12.84 | 9.25 | 10.91 | 19.84 | 1.0 |
| PNG · Crimson previous | 42/42 | 168.81 | 956.55 | 185.33 | 51.26 | 386.50 | 8.0 |
| PNG · Crimson current | 42/42 | 86.57 | 569.60 | 100.12 | 43.92 | 382.61 | 8.0 |
| Text retest · Crimson previous | 98/98 | 3.78 | 5.34 | 6.05 | 5.48 | 8.70 | 1.0 |
| Text retest · Crimson current | 98/98 | 3.72 | 5.47 | 6.04 | 5.46 | 8.67 | 1.0 |
| Live text retest · Crimson previous | 98/98 | 6.94 | 13.30 | 9.34 | 10.78 | 19.97 | 1.0 |
| Live text retest · Crimson current | 98/98 | 6.61 | 13.01 | 9.16 | 10.91 | 20.25 | 1.0 |

All columns are medians except where marked. 42/42 plain text and 42/42 live text outputs matched the previous executable byte for byte. Separate seven-round retests matched 98/98 plain text pairs and 98/98 live text pairs. Matching earlier text checks consistency only. Single-command CPU is user plus system time, and RSS is maximum resident size measured by macOS wait4, excluding the driver and local server. This does not measure a long-running session.

Plain text wall time was 0.07 ms slower in the first pass and essentially tied in the longer retest. Live text peak memory rose about 0.13 MiB in both passes. The optimized executable grew by 16,560 bytes. The profile build reported zero stale functions and 1,861 functions outside the training workload.

## Method

- Apple M1 Pro on AC power, Low Power Mode off, macOS 27.2.1, Blood 0.0.25. Three rounds of fresh processes, rotated order, 1280 × 800 at 1×, 15-second timeout. Fifteen URLs span 13 hosts. A SHA-256 check verified the same saved DOM and asset manifest before each replay over loopback. Scripts, active embeds and event handlers were stripped. Each engine rendered its own PNG. See the [live comparison](https://github.com/nyfeblade/crimson-agent/blob/0e688eb7546cd81ad7112a1192eaa5ed5fc21225/docs/visual-capture.md) for earlier network results.
- Crimson ran `screenshot URL --width 1280 --height 800 -o FILE`. blood-browser 0.1.12 ran `screenshot URL --viewport 1280x800 --wait-until load --animations finish --timeout-ms 15000 -o FILE`. Text trials used `text URL --selector body` with and without `--live`. CLI timing includes startup through exit. Chrome for Testing 161.0.8219.4 used CDP and its timer stopped after the PNG was written. Process-tree RSS sampling every ~2 ms can miss short peaks or double count shared memory. p95 uses nearest rank.
- Pixel mismatch counts any RGB channel differing by more than 32 out of 255. Scores use the same fixed image-ready Chromium screenshots as the previous run. The fresh Chromium pass reproduced 42/42 references byte for byte. Against fresh references the medians were 4.69% previously, 4.31% currently and 0.63% for blood-browser. The reference waits up to three seconds for fonts and visible image decoding, finishes finite animations, pauses loops and waits two animation frames. The fresh pass logged 12 animation errors and 0 image decode errors.
- Edge F1 matches luminance transitions within two pixels. SSIM averages 8 × 8 luminance blocks. Higher is better for both. Flat backgrounds can hide errors in small controls. The ledger retains all 180 planned main slots and 45 additional Chromium slots. The screenshots and saved pages remain local.

| Executable | Bytes | SHA-256 |
| --- | ---: | ---: |
| Crimson previous | 7,697,414 | `e3146b4d7549f23ada79e14edda61ced48283772c5b627656430384ddfa5626c` |
| Crimson current | 7,713,974 | `aa93866f8ff4cc894789452f94c951e6d1075dbae795e133c357c93401c3b650` |
| blood-browser | 25,660,512 | `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84` |
| Chromium | 184,091,072 | `b2385885acf7cf1ce8623b8e47eb8512b148a5ba48faa821f2da0bbaad70fb3b` |

All 1,803 Blood tests passed with runtime scrubbing enabled. Type checks, lint, integration tests, Playwright CDP locator checks and release-gate unit tests passed. This rendering comparison is separate from the live 1,000-task agent suite and the full launch gate. There is no new release tag.
