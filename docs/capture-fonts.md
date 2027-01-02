# Web fonts, text placement and screenshot performance

January 1, 2027 · Crimson [23751bf](https://github.com/nyfeblade/crimson-agent/tree/23751bfe4f153767d0cb7ed5e151bb19a57b60a5) vs [3d31946](https://github.com/nyfeblade/crimson-agent/tree/3d319469b3f8d0ef002ded8d420a2b792924be84) · [All attempts](capture-fonts-replay.csv) · [Command costs](capture-fonts-cost.csv) · [Strict captures and text retest](capture-fonts-checks.csv)

**7/14 pages were below 1% pixel mismatch.** The median across 42 screenshots moved from 4.31% to 0.96%. The pages under 1% were Raycast, Hydrogen shop, Hydrogen product, Hydrogen privacy, Vercel, GOV.UK, Hacker News. Product Hunt, the 15th URL, returned HTTP 403 during source collection. It remains in the ledger with no score.

The two middle page scores are Hacker News at 0.84% and Linear at 1.07%. The mean mismatch for this build is **1.94%**. The worst page is MDN · CSS Grid at 5.63%. These are 14 distinct saved URLs, each measured three times.

## Head to head

| Build | Nonblank / planned | Warnings | Median ms | p95 ms | Median peak MiB | Highest MiB | Mismatch % ↓ | Edge F1 % ↑ | SSIM ↑ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Crimson previous | 42/45 | 6 | 106.8 | 597.6 | 43.87 | 382.62 | 4.31 | 77.26 | 0.890 |
| Crimson current | 42/45 | 9 | 108.6 | 493.2 | 44.05 | 149.55 | 0.96 | 95.04 | 0.976 |
| blood-browser | 42/45 | 0 | 183.5 | 544.0 | 263.03 | 623.30 | 0.63 | 99.91 | 0.990 |
| Chromium | 42/45 | 0 | 344.4 | 460.5 | 390.51 | 484.83 | — | — | — |

Crimson captured all 14 pages faster than blood-browser by median wall time. Crimson had lower pixel mismatch than blood-browser on 4/14 pages. This is a rendering comparison on saved inputs, with fresh processes. It excludes internet latency and live script execution. The same pages were used to diagnose issues, so the figures are in-sample.

The previous and current Crimson binaries ran interleaved on the same machine. Compare those rows directly. The [last report](https://github.com/nyfeblade/crimson-agent/blob/perf/visual-capture/docs/capture-accuracy.md) used a separate timing run.

Median capture times in rounds one through three were 104.2, 108.3, 105.0 ms for the previous build, 103.6, 108.6, 104.8 ms for this build and 186.6, 178.2, 185.0 ms for blood-browser. The largest current peak occurred on GitHub.

## Per-page medians

| Page | Previous ms | Current ms | blood-browser ms | Chromium ms | Previous % | Current % | blood-browser % | Current warning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Linear](https://linear.app/) | 188.5 | 195.3 | 331.7 | 474.9 | 3.96 | 1.07 | 0.71 | — |
| [Raycast](https://www.raycast.com/) | 124.1 | 132.8 | 329.0 | 419.8 | 4.09 | 0.75 | 0.56 | 3× image_unavailable |
| [Hydrogen shop](https://hydrogen.shop/) | 218.5 | 214.5 | 271.3 | 341.6 | 0.48 | 0.39 | 0.07 | — |
| [Hydrogen product](https://hydrogen.shop/products/v2-snowboard) | 189.0 | 190.2 | 263.5 | 347.2 | 0.92 | 0.56 | 0.21 | — |
| [Hydrogen privacy](https://hydrogen.shop/policies/privacy-policy) | 41.3 | 41.1 | 117.6 | 302.0 | 2.58 | 0.45 | 0.79 | — |
| [Stripe](https://stripe.com/) | 134.4 | 113.7 | 207.5 | 437.4 | 10.14 | 4.72 | 0.89 | — |
| [Vercel](https://vercel.com/) | 130.1 | 113.0 | 198.3 | 354.7 | 2.20 | 0.73 | 0.25 | — |
| [Product Hunt](https://www.producthunt.com/) | — | — | — | — | — | — | — | 3× no source |
| [GitHub](https://github.com/) | 599.3 | 502.1 | 551.4 | 436.6 | 11.26 | 2.05 | 0.48 | 3× image_unavailable |
| [MDN · CSS Grid](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout) | 84.5 | 96.9 | 147.8 | 321.9 | 8.79 | 5.63 | 3.67 | — |
| [Python](https://www.python.org/) | 63.6 | 69.4 | 161.1 | 327.4 | 23.33 | 3.44 | 0.54 | — |
| [Wikipedia](https://www.wikipedia.org/) | 41.3 | 58.5 | 169.3 | 350.4 | 4.75 | 3.00 | 1.48 | — |
| [GOV.UK](https://www.gov.uk/) | 55.0 | 55.6 | 118.8 | 313.2 | 4.53 | 0.41 | 0.52 | 3× font_unavailable |
| [Hacker News](https://news.ycombinator.com/) | 57.3 | 45.0 | 104.6 | 308.1 | 4.59 | 0.84 | 1.84 | — |
| [Example Domain](https://example.com/) | 29.1 | 32.5 | 120.8 | 287.4 | 3.35 | 3.16 | 3.37 | — |

Pixel mismatch improved on all 14 pages. Partial PNGs count in every metric. An unflagged capture can still be visually wrong.

Linear moved from 3.96% to 1.07%. Text, icons and illustration placement still differ. Stripe and MDN remain visibly incorrect. The separate live Linear capture used both `--style-origin https://static.linear.app` and `--font-origin https://static.linear.app`. Its partial frame reported `module_denied` and `image_unavailable`. The live screenshot has no replay score.

## What changed

- One-shot PNG and PDF captures inspect font declarations in document order. Visible text can request same-origin or inline TrueType, WOFF and WOFF2 fonts. The optional `--font-origin` grant allows a single additional public HTTPS font source subject to CORS and the document policy. A stylesheet grant alone cannot load cross-origin fonts. The loader checks the font policy, sends no cookies, limits attempts to eight and retains at most 4 MiB of decoded web fonts. Blocked or unusable selected faces can trigger `font_unavailable`.
- Variable TrueType fonts use weight and optical size for advances and simple glyph outlines. Layout and paint share the instance, including during opacity animations. A separate local check matched FreeType on 1,140 advance widths across two fonts, six weight and size combinations, and 95 printable ASCII characters. This checks widths, not pixels. See [OpenType glyph variations](https://learn.microsoft.com/en-us/typography/opentype/spec/gvar) and [variation data](https://learn.microsoft.com/en-us/typography/opentype/spec/otvarcommonformats).
- This is partial font support. Font choice samples a visible run for each family, style and weight. Mixed-script fallback, composite glyph variation, shaping and platform antialiasing still differ from Chromium. The captured viewport does not imply that a whole page renders correctly.
- Small static outlines without a [gasp table](https://learn.microsoft.com/en-us/typography/opentype/spec/gasp) can receive a vertical adjustment of up to half a pixel at the x-height. This is a rasterizer heuristic. It preserves character advances and the baseline.
- The first animation layer can translate a box with root scrolling over a specified range. Paint and hit testing share its offset. Multiple simultaneous layers, arbitrary transforms and nested scroll timelines remain incomplete. Resetting an unregistered custom property to `initial` now allows the fallback color to reach SVG icons.
- Layout measures actual spaces and the zero glyph for supported character widths. Layout and paint share baseline rounding for odd line spacing. Table cells align their contents, short headings can balance lines, and positioned grids and flex items use the space they actually have. Invalid stylesheet values can no longer displace supported white-space settings.
- Inline SVGs receive CSS paint properties and resolved custom properties. Nested SVGs respect viewport transforms and clipping. Two-position gradient stops and a rounded border cutout now clip positioned descendants on the software path. This does not implement arbitrary CSS masking.
- Non-inheriting custom properties reset without cloning an entire variable map for each element in ordinary trees. One-shot captures drop the page before encoding. The offline compiler profile also exercises a synthetic grid capture.

Strict capture matched normal PNGs byte for byte on 11/14 pages. Strict failures occurred on Raycast, GitHub, GOV.UK. The [strict and text ledger](capture-fonts-checks.csv) includes the diagnostics.

## Command cost and text checks

| Command | Completed | CPU ms | p95 CPU ms | Wall ms | Peak MiB | Highest MiB | GETs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Text · Crimson previous | 42/42 | 3.77 | 5.30 | 6.07 | 5.45 | 7.72 | 1.0 |
| Text · Crimson current | 42/42 | 3.67 | 5.47 | 6.01 | 5.48 | 7.70 | 1.0 |
| Live text · Crimson previous | 42/42 | 6.75 | 12.95 | 9.14 | 10.84 | 19.83 | 1.0 |
| Live text · Crimson current | 42/42 | 6.87 | 12.99 | 9.83 | 11.02 | 20.50 | 1.0 |
| PNG · Crimson previous | 42/42 | 86.17 | 571.25 | 100.35 | 43.95 | 382.66 | 8.0 |
| PNG · Crimson current | 42/42 | 87.78 | 467.40 | 102.98 | 43.33 | 149.88 | 11.5 |
| Text retest · Crimson previous | 98/98 | 3.77 | 5.42 | 6.16 | 5.47 | 8.56 | 1.0 |
| Text retest · Crimson current | 98/98 | 3.75 | 5.32 | 6.18 | 5.48 | 8.58 | 1.0 |
| Live text retest · Crimson previous | 98/98 | 6.68 | 13.01 | 9.17 | 10.88 | 19.89 | 1.0 |
| Live text retest · Crimson current | 98/98 | 6.54 | 13.11 | 9.00 | 11.01 | 20.45 | 1.0 |

All columns are medians except where marked. 42/42 plain text and 42/42 live text outputs matched the previous executable byte for byte. Separate seven-round retests matched 98/98 plain text pairs and 98/98 live text pairs. Matching earlier text checks consistency only. Single-command CPU is user plus system time, and RSS is maximum resident size measured by macOS wait4, excluding the driver and local server. This does not measure a long-running session.

Across all 42 PNG commands the sum of CPU time changed from 5.13 s to 4.84 s. This weights expensive pages more heavily than the median. The summed wall times for those same commands were 5.72 s and 5.45 s.

The optimized executable changed by +165,216 bytes. Text and live text timing rows above include every new process. Small differences can come from startup and sampling noise. The PNG CPU and memory rows use the separate command run.

### Seven-round PNG retest

The three-round capture times were close, so we alternated the two Crimson builds for [196 more PNG commands](capture-fonts-repeat.csv) on the same inputs. The results below use the same per-process measurement as the command table. They are separate from the four-engine comparison.

| Crimson | Completed | Median ms | Mean ms | p95 ms | Median CPU ms | Mean CPU ms | Median peak MiB | Highest MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous | 98/98 | 101.25 | 136.75 | 600.79 | 87.09 | 122.54 | 43.98 | 382.56 |
| Current | 98/98 | 102.76 | 129.44 | 489.81 | 87.53 | 115.40 | 43.86 | 150.66 |

The median was 1.51 ms slower, while the mean fell by 7.31 ms and p95 fell by 110.98 ms. Each build reproduced its own first-round PNG byte for byte in 98/98 additional commands. The worst memory peaks were lower, but several pages took longer or used more memory than before. For example, Python’s median peak rose from 32.88 to 36.38 MiB in this retest.

### Why Wikipedia slowed down

Wikipedia uses a 51,190-byte SVG sprite behind a transparent gradient. The previous build skipped that image. In a [separate diagnostic](capture-fonts-sprite.csv), we alternated serving the sprite and returning 404 for just that resource, with nine runs per condition per build. On the current build, median CPU time was 44.66 ms with the image and 26.04 ms with the missing image. The previous build never requested the sprite and used 25.90 and 25.71 ms respectively. This isolates roughly 19 ms of extra CPU work in retrieving, decoding and drawing the sprite. All scored runs kept it available. The next optimization is to measure the cost of rendering just the visible regions of large SVG sprites.

## Method

- Apple M1 Pro on AC power, Low Power Mode off, macOS 27.2.1, Blood 0.0.25. Three rounds of fresh processes, rotated order, 1280 × 800 at 1×, 15-second timeout. Fifteen URLs span 13 hosts. A SHA-256 check verified the same saved DOM and asset manifest before each replay over loopback. Scripts, active embeds and event handlers were stripped. Each engine rendered its own PNG. See the [live comparison](https://github.com/nyfeblade/crimson-agent/blob/perf/visual-capture/docs/visual-capture.md) for earlier network results.
- Crimson ran `screenshot URL --width 1280 --height 800 -o FILE`. blood-browser 0.1.12 ran `screenshot URL --viewport 1280x800 --wait-until load --animations finish --timeout-ms 15000 -o FILE`. Text trials used `text URL --selector body` with and without `--live`. CLI timing includes startup through exit. Chrome for Testing 161.0.8219.4 used CDP and its timer stopped after the PNG was written. Process-tree RSS sampling every ~2 ms can miss short peaks or double count shared memory. p95 uses nearest rank.
- Pixel mismatch counts any RGB channel differing by more than 32 out of 255. Scores use the same fixed image-ready Chromium screenshots as the previous run. The fresh Chromium pass reproduced 42/42 references byte for byte. Against fresh references the medians were 4.31% previously, 0.96% currently and 0.63% for blood-browser. The reference waits up to three seconds for fonts and visible image decoding, finishes finite animations, pauses loops and waits two animation frames. The fresh pass logged 12 animation errors and 0 image decode errors.
- Edge F1 matches luminance transitions within two pixels. SSIM averages 8 × 8 luminance blocks. Higher is better for both. Flat backgrounds can hide errors in small controls. The ledger retains all 180 planned main slots and 45 additional Chromium slots. The screenshots and saved pages remain local.

| Executable | Bytes | SHA-256 |
| --- | ---: | ---: |
| Crimson previous | 7,713,974 | `aa93866f8ff4cc894789452f94c951e6d1075dbae795e133c357c93401c3b650` |
| Crimson current | 7,879,190 | `59562a6b0fd257b3aadb01d4b14d45b83e35ef30298cfa2d1b41b441932dd60d` |
| blood-browser | 25,660,512 | `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84` |
| Chromium | 184,091,072 | `b2385885acf7cf1ce8623b8e47eb8512b148a5ba48faa821f2da0bbaad70fb3b` |

Blood tests with runtime scrubbing enabled reported `ok listed=0 picked=1844 executed=1844 passed=1844 failed=0 skipped=0 refused=0`. Type checks, lint, integration tests, Playwright CDP locator checks and release-gate unit tests passed. The 1,000-task agent suite and full release gates are separate from this rendering comparison. No new release was published.
