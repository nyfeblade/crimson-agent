# Crimson Agent, Blood Browser and Chromium on 15 public URLs

January 1, 2027 · Apple M1 Pro, 32 GiB RAM · macOS 27.2.1 · Battery, Low Power Mode · 1280 × 800 CSS pixels at 1×.

**Crimson’s standard screenshot command returned a PNG on just one URL, Hacker News.** Blood Browser produced a nonblank image on all 14 accessible URLs at least twice. Chromium received an access challenge on Product Hunt. All 135 original attempts remain in the [measurement ledger](d4c2a18-rendering.csv). The later checks do not replace failures.

## Live web

| Engine | PNG / planned | Nonblank¹ | p50 ms | p95 ms | Median peak RSS | Max RSS | Median peak footprint |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Crimson Agent | 3/45 | 3 | 164.8 | 6143.2 | 18.5 | 88.9 | 6.3 |
| Blood Browser | 44/45 | 41 | 822.9 | 7027.8 | 316.1 | 726.6 | 288.0 |
| Chromium | 45/45 | 42 | 777.6 | 1275.4 | 426.8 | 600.0 | 132.4 |

¹ Nonblank excludes uniform images and known access challenges. It counts images even when incomplete. Memory is in MiB. Time and memory include all 45 attempts per engine, including timeouts and rejections. Crimson’s median mainly measures early failure. Comparing these medians as successful rendering speeds would be misleading.

- Crimson stopped on 18 module denials, 15 script errors, three unavailable scripts, three blocked redirects and three HTTP 403 responses.
- Blood Browser returned three completely white Product Hunt images and timed out once on Raycast. Its two other Raycast runs took 9.87 and 7.03 seconds. It warned about pending requests on 24 captures.
- Chromium wrote 45 PNGs, including three Product Hunt challenge pages. Some captures show animations that have just begun. On Hydrogen’s product page, even Chromium’s own successive screenshots differed on 10.2% to 16.0% of pixels.

### The only live page with output from all three

On Hacker News, all three attempts returned a page in every engine. Each row reports medians over those three runs.

| Engine | Time to PNG | Peak RSS | Pixel difference | Block SSIM |
| --- | ---: | ---: | ---: | ---: |
| Crimson Agent | 657.8 ms | 37.0 MiB | 7.85% | 0.766 |
| Blood Browser | 836.6 ms | 280.6 MiB | 1.84% | 0.978 |
| Chromium | 855.9 ms | 362.3 MiB | Reference | — |

Crimson was fastest on this page. Its row spacing and typography differ from Chromium. One page cannot establish a general speed advantage.

### All live attempts by URL

Cells give median **milliseconds / peak RSS in MiB / pixel difference**. The third value applies only to comparable images. Every timing includes all three attempts for that URL. For Raycast, the visual median uses Blood Browser’s two returned images.

| URL | Crimson Agent | Blood Browser | Chromium |
| --- | ---: | ---: | ---: |
| [Linear](https://linear.app/) | 179 / 19.8 · module_denied | 966 / 342.6 / 9.23% | 896 / 566.2 |
| [Raycast](https://www.raycast.com/) | 6182 / 88.1 · script_error | 9869 / 719.1 / 5.17% · 1 timeout | 1377 / 516.4 |
| [Hydrogen shop](https://hydrogen.shop/) | 148 / 16.7 · module_denied | 823 / 334.7 / 0.07% | 988 / 447.1 |
| [Hydrogen product](https://hydrogen.shop/products/v2-snowboard) | 134 / 17.0 · module_denied | 1234 / 317.2 / 4.60% | 678 / 441.6 |
| [Hydrogen privacy](https://hydrogen.shop/policies/privacy-policy) | 111 / 16.6 · module_denied | 629 / 301.7 / 0.79% | 601 / 393.9 |
| [Stripe](https://stripe.com/) | 165 / 18.5 · module_denied | 1067 / 383.1 / 0.79% | 839 / 475.2 |
| [Vercel](https://vercel.com/) | 2304 / 60.7 · script_error | 891 / 367.8 / 0.25% | 865 / 433.3 |
| [Product Hunt](https://www.producthunt.com/) | 67 / 15.4 · http_403 | 602 / 297.5 · Blank PNG | 736 / 418.3 · HTTP 403 challenge |
| [GitHub](https://github.com/) | 151 / 19.3 · module_denied | 1901 / 551.4 / 0.09% | 1032 / 558.2 |
| [MDN · CSS Grid](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout) | 114 / 15.2 · redirect_blocked | 762 / 316.1 / 4.42% | 616 / 426.8 |
| [Python](https://www.python.org/) | 90 / 16.5 · script_unavailable | 819 / 296.9 / 0.35% | 672 / 420.4 |
| [Wikipedia](https://www.wikipedia.org/) | 280 / 41.9 · script_error | 721 / 315.8 / 1.48% | 640 / 409.5 |
| [GOV.UK](https://www.gov.uk/) | 410 / 42.9 · script_error | 717 / 298.5 / 7.87% | 514 / 391.5 |
| [Hacker News](https://news.ycombinator.com/) | 658 / 37.0 / 7.85% | 837 / 280.6 / 1.84% | 856 / 362.3 |
| [Example Domain](https://example.com/) | 153 / 17.8 · script_error | 525 / 292.7 / 3.37% | 557 / 364.6 |

### Live visual measures

| Engine | Pairs | Pixels outside tolerance ↓ | Block SSIM ↑ | Edge F1 ↑ |
| --- | ---: | ---: | ---: | ---: |
| Crimson Agent | 3 | 7.85% | 0.766 | 83.89% |
| Blood Browser | 41 | 1.48% | 0.978 | 99.78% |

The engines have very different coverage here. The next test gives each engine the same input.

## Embedded replay

A new Chromium visit supplied a post-load DOM and captured assets for each of 14 accessible URLs. We embedded CSS and available images and fonts, removed scripts, and served each document locally. The request log confirms each browser received one identical HTML payload in all 42 comparisons. Product Hunt supplied no page to replay. Its three unavailable slots per engine are visible in the ledger and carry no fabricated timing.

| Engine | PNG / planned | Nonblank¹ | p50 ms | p95 ms | Median peak RSS | Max RSS | Median peak footprint |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Crimson Agent | 42/45 | 42 | 257.9 | 10743.3 | 44.0 | 455.8 | 39.4 |
| Blood Browser | 42/45 | 42 | 245.2 | 809.2 | 292.1 | 658.2 | 276.7 |
| Chromium | 42/45 | 42 | 468.5 | 636.6 | 389.9 | 503.6 | 116.8 |

| Engine | Pairs | Pixels outside tolerance ↓ | Block SSIM ↑ | Edge F1 ↑ |
| --- | ---: | ---: | ---: | ---: |
| Crimson Agent | 42 | 9.91% | 0.820 | 33.76% |
| Blood Browser | 42 | 1.18% | 0.985 | 99.86% |

Blood Browser was closer to Chromium in **39 of 42** paired comparisons by block SSIM and 40 of 42 by pixel difference. It was faster than Crimson in 25 of 42. Crimson used less peak RSS in 39 of 42. The median can hide a large slow path. Across all 42 launches, elapsed times summed to 52.85 seconds in Crimson, 12.78 in Blood Browser and 20.23 in Chromium. Crimson took approximately 10.8 seconds on each GitHub replay.

The visual gaps include a collapsed product layout on Hydrogen, overlapping elements on Vercel, missing graphics on Wikipedia and a missing search field on GOV.UK. Small pixel differences can hide severe omissions on white pages. Inspect the images as well as the scores.

| URL | Crimson Agent | Blood Browser | Chromium |
| --- | ---: | ---: | ---: |
| [Linear](https://linear.app/) | 1234 / 131.5 / 10.59% | 349 / 334.1 / 0.19% | 550 / 503.3 |
| [Raycast](https://www.raycast.com/) | 800 / 112.2 / 3.49% | 519 / 653.1 / 1.87% | 583 / 464.0 |
| [Hydrogen shop](https://hydrogen.shop/) | 156 / 31.9 / 39.45% | 398 / 297.4 / 34.58% | 418 / 401.9 |
| [Hydrogen product](https://hydrogen.shop/products/v2-snowboard) | 214 / 32.3 / 3.19% | 356 / 282.8 / 10.25% | 469 / 399.6 |
| [Hydrogen privacy](https://hydrogen.shop/policies/privacy-policy) | 156 / 26.6 / 8.39% | 149 / 271.7 / 0.79% | 416 / 354.7 |
| [Stripe](https://stripe.com/) | 1804 / 114.0 / 10.14% | 280 / 314.4 / 0.89% | 513 / 432.8 |
| [Vercel](https://vercel.com/) | 303 / 49.5 / 4.71% | 269 / 326.5 / 0.25% | 451 / 389.3 |
| [Product Hunt](https://www.producthunt.com/) | Source blocked | Source blocked | Source blocked |
| [GitHub](https://github.com/) | 10789 / 440.9 / 11.26% | 820 / 434.3 / 0.51% | 645 / 462.4 |
| [MDN · CSS Grid](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout) | 1368 / 61.7 / 8.82% | 197 / 269.2 / 3.67% | 452 / 390.6 |
| [Python](https://www.python.org/) | 302 / 44.9 / 28.27% | 214 / 287.0 / 0.54% | 491 / 389.3 |
| [Wikipedia](https://www.wikipedia.org/) | 69 / 39.6 / 13.66% | 221 / 299.9 / 1.48% | 480 / 381.2 |
| [GOV.UK](https://www.gov.uk/) | 160 / 43.9 / 14.56% | 168 / 280.0 / 0.52% | 428 / 372.5 |
| [Hacker News](https://news.ycombinator.com/) | 50 / 23.2 / 7.85% | 130 / 259.6 / 1.84% | 382 / 349.7 |
| [Example Domain](https://example.com/) | 36 / 20.4 / 3.37% | 172 / 271.7 / 3.37% | 392 / 349.8 |

## Linked replay

The first replay used local links for styles and assets. Crimson fetched only the document in all 42 runs. Its [resource policy](https://github.com/nyfeblade/crimson-agent/blob/d4c2a185601e300cabaff5125b5026971eb6e6fe/pkg/net/src/subresources.blood#L59-L60) rejects private targets for these requests. Blood Browser made 1,125 local requests including 105 misses and Chromium made 1,142 including 44 misses. The engines did different work. All results are preserved. Raycast reached 1,779.5 MiB RSS in Crimson in this configuration.

| Engine | PNG / planned | Nonblank¹ | p50 ms | p95 ms | Median peak RSS | Max RSS | Median peak footprint |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Crimson Agent | 42/45 | 42 | 50.1 | 2605.0 | 41.9 | 1779.5 | 37.1 |
| Blood Browser | 42/45 | 42 | 226.8 | 652.1 | 287.4 | 625.6 | 271.6 |
| Chromium | 42/45 | 42 | 413.3 | 570.0 | 387.9 | 493.2 | 114.3 |

| URL | Crimson Agent | Blood Browser | Chromium |
| --- | ---: | ---: | ---: |
| [Linear](https://linear.app/) | 2793 / 349.2 / 89.82% | 315 / 308.3 / 0.19% | 557 / 490.8 |
| [Raycast](https://www.raycast.com/) | 1031 / 1779.0 / 99.65% | 401 / 618.6 / 1.46% | 538 / 447.4 |
| [Hydrogen shop](https://hydrogen.shop/) | 46 / 53.9 / 47.91% | 364 / 293.4 / 34.58% | 386 / 387.6 |
| [Hydrogen product](https://hydrogen.shop/products/v2-snowboard) | 44 / 54.9 / 14.43% | 328 / 283.4 / 10.33% | 341 / 395.0 |
| [Hydrogen privacy](https://hydrogen.shop/policies/privacy-policy) | 46 / 55.5 / 15.48% | 146 / 274.8 / 0.79% | 360 / 358.6 |
| [Stripe](https://stripe.com/) | 67 / 42.2 / 16.82% | 244 / 318.1 / 0.89% | 475 / 428.8 |
| [Vercel](https://vercel.com/) | 52 / 41.8 / 4.12% | 258 / 324.8 / 0.25% | 436 / 381.8 |
| [Product Hunt](https://www.producthunt.com/) | Source blocked | Source blocked | Source blocked |
| [GitHub](https://github.com/) | 314 / 107.9 / 5.59% | 658 / 414.0 / 0.48% | 522 / 444.2 |
| [MDN · CSS Grid](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout) | 42 / 34.7 / 6.43% | 170 / 266.6 / 3.67% | 354 / 389.6 |
| [Python](https://www.python.org/) | 34 / 25.6 / 79.83% | 188 / 275.2 / 0.54% | 394 / 388.3 |
| [Wikipedia](https://www.wikipedia.org/) | 55 / 39.4 / 13.66% | 208 / 295.6 / 1.48% | 416 / 381.0 |
| [GOV.UK](https://www.gov.uk/) | 36 / 25.2 / 55.35% | 141 / 271.1 / 0.52% | 349 / 382.3 |
| [Hacker News](https://news.ycombinator.com/) | 52 / 24.7 / 12.68% | 129 / 257.7 / 1.84% | 355 / 353.1 |
| [Example Domain](https://example.com/) | 34 / 20.8 / 3.37% | 146 / 268.6 / 3.37% | 307 / 348.2 |

## Separate live follow-up

The six URLs with module denials received one additional Crimson attempt using its JSONL interface and a single explicit HTTPS origin for external modules and styles, selected from the site’s own resources. Five produced PNGs. GitHub returned a script denial. All three Hydrogen pages reported pending timers. The public screenshot CLI does not take the same module option.

We also took one Blood Browser screenshot with its default settling and animation behavior on each accessible URL and compared with a separate Chromium screenshot taken 2.5 seconds after load. No timed Chromium score is assigned to the later reference. These capture policies and sample sizes differ. This check shows what the pages looked like later.

| Page | Crimson result | Crimson Δ pixels | Blood Browser Δ pixels |
| --- | ---: | ---: | ---: |
| Linear | PNG | 88.68% | 0.75% |
| Raycast | No extra run | — | 6.56% |
| Hydrogen shop | PNG + warning | 71.19% | 0.08% |
| Hydrogen product | PNG + warning | 26.93% | 0.21% |
| Hydrogen privacy | PNG + warning | 15.48% | 0.79% |
| Stripe | PNG | 41.41% | 2.71% |
| Vercel | No extra run | — | 0.42% |
| Product Hunt | No extra run | — | — |
| GitHub | script_denied | — | 1.79% |
| MDN · CSS Grid | No extra run | — | 12.23% |
| Python | No extra run | — | 0.54% |
| Wikipedia | No extra run | — | 1.47% |
| GOV.UK | No extra run | — | 7.87% |
| Hacker News | No extra run | — | 2.90% |
| Example Domain | No extra run | — | 3.41% |

Linear and Stripe appeared largely unstyled in Crimson. On Hydrogen, the shop and product images were dominated by a large blue icon. The [screenshot path](https://github.com/nyfeblade/crimson-agent/blob/d4c2a185601e300cabaff5125b5026971eb6e6fe/apps/crimson-agent/src/export.blood#L70-L109) fetches resources using the live origin. A module grant alone cannot guarantee CSS and images load. The embedded replays show additional layout and painting errors even when CSS is supplied directly.

## How to interpret the measurements

- The sample has 15 URLs on 13 hosts, including three Hydrogen routes. These are selected cases, not an estimate of web-wide compatibility. All visits used blank profiles, no personal accounts and no logins. The three main rounds rotate engine order. Each launch had a 15-second deadline.
- Crimson used its normal live screenshot command. Blood Browser used `--wait-until load --animations run`. Chromium used a fresh headless shell and captured at the main frame load event over a local debugging pipe. The follow-up uses different waiting policies. Screenshots cover the first viewport only.
- Wall time starts before spawning the process. Native commands run through file output and exit. Chromium timing ends after writing the PNG, before closing the browser. Failed runs end at process exit. These are cold end-to-end times including network and encoding. Only Chromium exposes separate timings here, with live medians of 239.8 ms to prepare, 422.9 ms to navigate and 81.8 ms to capture and write. Phase medians need not sum to the overall median.
- Memory is sampled from macOS process accounting every roughly 2–3 ms. Each sample sums simultaneously resident browser and child processes. Peak RSS can double-count shared pages and miss very short spikes. Physical footprint uses the separate macOS accounting counter. Browser controllers and the replay server are excluded. These measurements apply to screenshot jobs, not lightweight text extraction.
- Pixel difference counts any RGB channel differing by more than 32 out of 255 at the same coordinate. Transparent pixels are composited on white. Block SSIM averages luminance similarity over non-overlapping 8 × 8 tiles. Edge F1 compares horizontal and vertical luminance jumps above 32 within two pixels in each axis. Higher similarity is better. The metrics measure appearance, not semantic correctness.
- Saved documents remove script execution and some active content. They cannot preserve every font, iframe, canvas, unused asset, network response, animation or transient state. Chromium is the visual comparator for the same test mode. The ledger retains raw comparisons for blocked screenshots and leaves missing metrics empty.

## Executables

| Engine | Version | Binary bytes | SHA-256 |
| --- | ---: | ---: | ---: |
| Crimson Agent | Crimson 0.4.6-dev | 7,300,854 | `707b12f65ddc12fe8d49e309c6aa23447fd6d11e8f50851a7c86f24a4a1e6ee1` |
| Blood Browser | blood-browser 0.1.12 | 25,660,512 | `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84` |
| Chromium | Google Chrome for Testing 161.0.8219.4 | 184,091,072 | `b2385885acf7cf1ce8623b8e47eb8512b148a5ba48faa821f2da0bbaad70fb3b` |

[Crimson source at d4c2a18](https://github.com/nyfeblade/crimson-agent/tree/d4c2a185601e300cabaff5125b5026971eb6e6fe). The Chromium executable size excludes its support files.
