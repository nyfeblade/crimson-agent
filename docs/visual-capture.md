# Crimson Agent rendering on 15 public URLs

> [Newer matched replay and CPU measurements](capture-replay.md) use this build as the baseline. The independent live results below still describe the earlier build.

January 1, 2027 · [Experimental build f624f0b](https://github.com/nyfeblade/crimson-agent/tree/f624f0b2806bc049f6ad39dd062c3713078ceeed) · [Screenshot measurements](visual-capture.csv) · [CPU measurements](visual-capture-cost.csv)

**Crimson now renders much more of the supplied page. Live web compatibility remains the limiting factor.** On the same saved documents with Chromium given time to decode visible images, median pixel mismatch fell from 16.15% to 9.44%. Blood Browser reached 0.63%. On independent live loads, Crimson wrote 39 PNGs in 45 attempts. Of those, 36 carried warnings. Only Hacker News produced three warning-free live PNGs. The original [first-frame run](https://github.com/nyfeblade/crimson-agent/blob/dd2949b/docs/d4c2a18-rendering.md) had three Crimson PNGs in 45 attempts. The export error policy and animation timing have changed.

## What rendering costs an agent

| Operation | Exit 0 | CPU ms | p95 CPU ms | Wall ms | Peak MiB | Max MiB | GETs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Text · Crimson before | 42/42 | 4.31 | 6.06 | 6.7 | 5.4 | 7.8 | 1 |
| Text · Crimson Agent | 42/42 | 4.15 | 6.08 | 6.6 | 5.6 | 8.5 | 1 |
| Live text · Crimson before | 42/42 | 8.91 | 115.44 | 11.4 | 10.8 | 20.1 | 1 |
| Live text · Crimson Agent | 42/42 | 8.80 | 96.25 | 12.4 | 10.9 | 20.3 | 1 |
| Screenshot · Crimson before | 42/42 | 34.50 | 2,421.04 | 45.5 | 42.5 | 1,778.8 | 1 |
| Screenshot · Crimson Agent | 42/42 | 429.60 | 4,638.11 | 445.5 | 53.9 | 394.0 | 8 |

Each row covers the same 14 captured URLs three times. CPU is the median of per-process user plus system CPU time, measured with macOS wait4. Wall, peak RSS and GET counts also give medians. Peak and maximum RSS are in MiB. These fresh-process numbers include startup and exclude the local page server, driver and compiler. They describe a single command, not the steady-state RAM of a persistent agent or the CPU percentage of one core.

Plain text used `text URL --selector body`. Live text added `--live` and built the live page. The replays contain no page scripts, so this isolates document and layout setup without evaluating real app bundles. PNG includes linked resources, fonts, image decode, layout, painting and PNG encoding. The former executable skipped the replay server’s linked resources. The difference between the two PNG rows includes that extra work. The capture path uses about 12.5 times the previous median CPU and 27% more median peak RSS. Keep text reads on the lightweight path and request pixels only when a task needs them. We compare complete commands and do not attribute the difference solely to painting. Text output matched the old build byte for byte on 42/42 plain reads and 42/42 live reads. That checks consistency, not whether either output matches Chrome.

## Same inputs for all engines

| Build | PNG / planned | Nonblank | With stderr | p50 ms | p95 ms | p50 peak MiB | Max MiB | Δ % | Edge F1 % | SSIM |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Crimson before | 42/45 | 42 | 0 | 46.2 | 2,439.3 | 42.3 | 1,779.4 | 15.48 | 9.9 | 0.757 |
| Crimson Agent | 42/45 | 42 | 9 | 446.3 | 4,695.7 | 54.5 | 395.7 | 10.10 | 58.1 | 0.836 |
| Blood Browser | 42/45 | 42 | 0 | 220.9 | 634.9 | 286.1 | 622.9 | 0.79 | 99.9 | 0.990 |
| Chromium | 42/45 | 42 | 0 | 370.8 | 487.1 | 390.9 | 482.7 | — | — | — |

Each build had 45 planned slots. Product Hunt supplied no replay source, leaving 42 executed attempts per build. The four builds received the same HTML from a local server. They could request the same linked resources. The old Crimson build fetched only the document. This first comparison uses the Chromium capture at load. We kept every frame, including captures taken before visible images finished decoding.

**Second reference after image decode.** We scored the identical PNGs again against a separate Chromium capture that awaited fonts and visible image decoding for up to three seconds and then two animation frames. We kept these extra Chromium timings separate. Its decoder reported 0 failed image promises and 0 timeouts across 42 captures.

| Frozen PNGs | Δ % | Edge F1 % | SSIM |
| --- | ---: | ---: | ---: |
| Crimson before | 16.15 | 9.9 | 0.715 |
| Crimson Agent | 9.44 | 58.1 | 0.840 |
| Blood Browser | 0.63 | 99.9 | 0.990 |

Each page below reports median pixel mismatch and edge F1 in percent against that second reference. Times come from the first replay, in milliseconds. A dash marks unavailable reference data.

| Page | Before Δ | Crimson Δ | Blood Δ | Before edge | Crimson edge | Crimson ms | Blood ms | Chromium ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Linear](https://linear.app/) | 88.68 | 10.06 | 0.71 | 21.3 | 70.5 | 827 | 369 | 487 |
| [Raycast](https://www.raycast.com/) | 99.48 | 4.09 | 0.56 | 3.4 | 65.5 | 444 | 379 | 431 |
| [Hydrogen shop](https://hydrogen.shop/) | 71.19 | 1.40 | 0.07 | 5.5 | 95.7 | 632 | 319 | 377 |
| [Hydrogen product](https://hydrogen.shop/products/v2-snowboard) | 26.38 | 17.93 | 0.21 | 8.4 | 43.1 | 448 | 305 | 363 |
| [Hydrogen privacy](https://hydrogen.shop/policies/privacy-policy) | 15.48 | 5.50 | 0.79 | 4.9 | 98.1 | 84 | 132 | 324 |
| [Stripe](https://stripe.com/) | 16.82 | 10.14 | 0.89 | 3.5 | 36.3 | 791 | 239 | 448 |
| [Vercel](https://vercel.com/) | 4.12 | 4.04 | 0.25 | 13.8 | 46.4 | 1,081 | 223 | 372 |
| [Product Hunt](https://www.producthunt.com/) | — | — | — | — | — | — | — | — |
| [GitHub](https://github.com/) | 5.59 | 11.26 | 0.48 | 0.4 | 50.8 | 4,706 | 643 | 464 |
| [MDN · CSS Grid](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout) | 6.43 | 8.82 | 3.67 | 11.3 | 38.8 | 624 | 167 | 358 |
| [Python](https://www.python.org/) | 79.83 | 28.26 | 0.54 | 5.5 | 23.5 | 171 | 181 | 351 |
| [Wikipedia](https://www.wikipedia.org/) | 13.66 | 12.57 | 1.48 | 28.3 | 37.2 | 45 | 186 | 388 |
| [GOV.UK](https://www.gov.uk/) | 55.35 | 11.10 | 0.52 | 18.4 | 83.5 | 96 | 133 | 311 |
| [Hacker News](https://news.ycombinator.com/) | 12.68 | 7.84 | 1.84 | 59.7 | 84.1 | 41 | 117 | 316 |
| [Example Domain](https://example.com/) | 3.37 | 3.37 | 3.37 | 86.8 | 86.8 | 32 | 141 | 304 |

The old build’s low initial cost often came from skipping CSS. On Raycast peak RSS went from 1,778.7 to 97.6 MiB and capture time from 743.9 to 443.7 ms. GitHub took 4,705.6 ms in Crimson and 643.0 ms in Blood Browser. GitHub and MDN have higher pixel mismatch in the new build even though their edge alignment improved. Background coverage can make an empty frame look close. Inspect the screenshots alongside both metrics.

## Live web

| Build | PNG / planned | Nonblank | With stderr | p50 ms | p95 ms | p50 peak MiB | Max MiB | Δ % | Edge F1 % | SSIM |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Crimson Agent | 39/45 | 39 | 36 | 231.9 | 6,630.8 | 60.5 | 362.4 | 18.35 | 20.9 | 0.793 |
| Blood Browser | 44/45 | 41 | 27 | 867.2 | 5,387.6 | 313.5 | 716.4 | 0.79 | 99.7 | 0.974 |
| Chromium | 45/45 | 42 | 0 | 788.6 | 1,165.9 | 429.5 | 667.2 | — | — | — |

Every engine visited the same public addresses with a fresh profile and its default origin permissions. Each engine negotiated content independently. These times include network variation, denied requests and timeouts. Crimson often did less work, so its lower median cannot establish a speed win. The nonblank column excludes uniform frames and the Product Hunt challenge for all engines. With stderr counts nonblank frames with warnings.

| Page | Crimson PNG | ms | Δ % | Blood PNG | ms | Chromium ms | Crimson status |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Linear | 3/3 | 2,623 | 88.7 | 3/3 | 1,145 | 1,147 | 3× module_denied + stylesheet_unavailable + image_unavailable |
| Raycast | 3/3 | 7,069 | 3.6 | 3/3 | 5,388 | 1,369 | 3× script_error + image_unavailable |
| Hydrogen shop | 3/3 | 178 | 71.2 | 3/3 | 927 | 895 | 3× module_denied + stylesheet_unavailable + image_unavailable |
| Hydrogen product | 3/3 | 179 | 26.4 | 3/3 | 846 | 789 | 3× module_denied + stylesheet_unavailable + image_unavailable |
| Hydrogen privacy | 3/3 | 159 | 15.5 | 3/3 | 671 | 655 | 3× module_denied + stylesheet_unavailable |
| Stripe | 3/3 | 219 | 41.5 | 3/3 | 1,061 | 838 | 3× module_denied + stylesheet_unavailable + image_unavailable |
| Vercel | 3/3 | 3,673 | 18.3 | 2/3 | 941 | 886 | 3× script_error + image_unavailable + pending timers, result may change |
| Product Hunt | 0/3 | 78 | — | 3/3 | 843 | 734 | 3× blocked |
| GitHub | 3/3 | 184 | 3.5 | 3/3 | 1,576 | 980 | 3× module_denied + stylesheet_unavailable + image_unavailable |
| MDN · CSS Grid | 0/3 | 99 | — | 3/3 | 650 | 571 | 3× redirect_blocked |
| Python | 3/3 | 402 | 47.8 | 3/3 | 741 | 656 | 3× script_unavailable + stylesheet_unavailable + image_unavailable |
| Wikipedia | 3/3 | 428 | 4.1 | 3/3 | 665 | 608 | 3× script_error + pending timers, result may change |
| GOV.UK | 3/3 | 484 | 80.7 | 3/3 | 611 | 608 | 3× script_error |
| Hacker News | 3/3 | 632 | 6.9 | 3/3 | 861 | 796 | 3× png |
| Example Domain | 3/3 | 161 | 5.0 | 3/3 | 540 | 531 | 3× script_error |

Blood Browser had one Vercel timeout. Its three Product Hunt images are excluded from the nonblank count because Chromium got an HTTP 403 challenge in all rounds. MDN’s redirect was blocked by Crimson. No engine was used as a fallback for another.

## One extra CSS origin

Each row is a separate live diagnostic matched to the round-one Chromium capture. These six checks were run after the main suite. They grant anonymous CSS requests to one HTTPS origin and do not change the permissions for scripts or images. The default condition and the extra-permission run took place at different times.

| URL key | Default Δ % | With CSS Δ % | ms | Diagnostic |
| --- | ---: | ---: | ---: | ---: |
| linear | 88.7 | 10.1 | 4,181 | module_denied + image_unavailable |
| hydrogen | 71.2 | 35.9 | 284 | module_denied + image_unavailable |
| snowboard | 26.4 | 24.6 | 300 | module_denied + image_unavailable |
| policy | 15.5 | 5.5 | 258 | module_denied |
| stripe | 41.5 | 34.2 | 3,259 | module_denied + image_unavailable |
| github | 3.5 | 1.3 | 5,952 | module_denied + image_unavailable |

We used `static.linear.app`, `cdn.shopify.com` for all three Hydrogen routes, `b.stripecdn.com` and `github.githubassets.com`. A frame can still be missing images and interactivity even when its colors improve.

## What changed

- The shared CSS parser keeps escaped characters together when parsing selectors, matching and computing specificity. One escaped quote previously swallowed subsequent rules in a large utility sheet. Text extraction now uses the same matcher. Grid supports column-first placement of automatically placed unit-span items and repeating implicit column sizes. Spanning items in column flow remain a limitation.
- One-shot CLI capture loads approved CSS in tree order, preserves duplicate link positions, initializes fonts before layout and writes the encoded file directly. CSS resources are anonymous. The optional `--style-origin` grants one additional HTTPS origin. Images from inline data and the exact approved loopback test origin go through policy checks.
- The build pins [Context.dev’s Blood AVIF package](https://github.com/context-dot-dev/blood-browser/tree/a14972a33970b607dfe22ae0657918fe6bc9c643/pkg/avif) with its [notices](../notices/THIRD-PARTY-NOTICES.md). Raster decoding checks a pixel budget and the image pass batches the reflow. One-shot captures finish supported finite CSS animations, with `--animations start` to inspect the starting frame.
- The CLI warns on partial screenshots and PDFs. An incomplete script graph skips initial script execution. An uncaught runtime error can leave earlier mutations on the page. Use `--strict` to withhold detected partial output. Script budgets, HTTP errors and blocked redirects still fail. An exit code of zero cannot certify accuracy. Reads, actions and interactive protocol calls do not opt into lenient script handling.

Reference code reviewed included [Blood Browser’s page loader](https://github.com/context-dot-dev/blood-browser/blob/a14972a33970b607dfe22ae0657918fe6bc9c643/pkg/engine/web/page.blood), its [image scheduling](https://github.com/context-dot-dev/blood-browser/blob/a14972a33970b607dfe22ae0657918fe6bc9c643/pkg/app/decode_images.blood), [Blink’s tokenizer](https://github.com/chromium/chromium/blob/main/third_party/blink/renderer/core/css/parser/css_tokenizer.cc) and [render-blocking resource tracking](https://github.com/chromium/chromium/blob/main/third_party/blink/renderer/core/loader/render_blocking_resource_manager.cc).

## Measurement contract

- Apple M1 Pro, macOS 27.2.1, battery with Low Power Mode. Blood 0.0.25, profile-guided macOS arm64 candidate, BLOOD_RT_SCRUB=1. Blood Browser 0.1.12 and Chromium headless shell 161.0.8219.4. The older Crimson binary is identified by hash in the previous report.
- The sample spans 15 selected URLs across 13 hosts, including three Hydrogen routes. It is a development set. No web-wide pass rate is implied. A saved DOM was captured after a separate live Chromium load. Scripts, event handlers and active embeds were removed and linked assets redirected to a loopback server. Replays therefore cannot establish JavaScript or network compatibility.
- Three rounds at 1280 × 800, DPR 1. The runner rotated order and allowed 15 seconds per attempt. Fresh processes were run sequentially. CLI wall time runs through process exit. Chromium time runs through writing the screenshot from CDP. The driver requested finished finite CSS animations and froze loops in Chromium. Animation support differs. Some non-time-based effects resisted finishing, and the ledger preserves errors.
- The main wall and memory summaries include attempted failures. Peak process-tree RSS was sampled roughly every 2 ms and may count shared mappings more than once. Short peaks may be missed. Percentiles use nearest-rank p95. Δ counts pixels where any RGB channel differs by more than 32 of 255. Edge F1 compares luminance edges within two pixels. SSIM is averaged over 8 × 8 luminance blocks. Image metrics cover nonblank captures with references. A lower Δ and higher edge F1 and SSIM are better.
- The screenshot ledger has 180 planned replay slots, 135 live attempts, six extra CSS diagnostics and 45 planned second-reference slots. The 15 unavailable Product Hunt replay slots are retained. The CPU ledger covers a separate 252 executions.

| Engine | Bytes | SHA-256 |
| --- | ---: | ---: |
| Crimson before | 7,300,854 | 707b12f65ddc12fe8d49e309c6aa23447fd6d11e8f50851a7c86f24a4a1e6ee1 |
| Crimson Agent | 7,680,870 | 5941dee5dae4b0a721ad90f310dbc712c802a2d3b6b92bbfc9488c612b823da3 |
| Blood Browser | 25,660,512 | 99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84 |
| Chromium | 184,091,072 | b2385885acf7cf1ce8623b8e47eb8512b148a5ba48faa821f2da0bbaad70fb3b |

All 1,784 Blood tests passed. Check, lint, the integration suite, Playwright CDP locator checks and the release-gate unit tests passed. This is an experimental branch. These checks do not establish release readiness.
