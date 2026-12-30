# Crimson Agent benchmark results

## Agent actions and visible text · 30 December 2026 · unreleased

**Crimson scored 976/1,000 and Blood Browser 0.1.12 scored 924/1,000.** The explicit CSS text mode fixed all 72 known discrepancies. Crimson completed the Hydrogen cart flow using the storefront’s own HTML form. Its live JavaScript mode still failed on a module import. **The release gate blocked packaging.**

[Current ledger](candidate-results.csv) · [Page API](AGENT-READS.md) · [Branching](SESSIONS.md) · [Release rules](RELEASE-GATE.md)

### What the text check proves

On each of two collections of 600 responses, the same 72 previously different answers now agree with Chromium’s `innerText` after whitespace normalization. The other 527 matches were preserved. One GOV.UK table selector was missing in both engines. Crimson returned `no_match`. Across these two checks, **0 of 599 returned answers per collection** differed from the same-response reference. This measures known queries. It cannot estimate the error rate on unseen sites.

Opt in with `visible: true` on text or extract, or `--visible` on the CLI. Default JSONL DOM text still differs on 72 queries, as expected for that API. The comparison uses the exact decoded HTML supplied to Crimson with scripts and subresources disabled in Chromium. It does not check rendered pixels or hydrated application state. The optional projection reports that the result is unverified.

### Cost of the text policy

| Mode | Visible matches / 599 | Median / p95 ms | Median footprint MiB | Largest lifetime MiB |
| --- | ---: | ---: | ---: | ---: |
| Prior DOM | 527 | 3.07 / 18.27 | 78.11 | 86.84 |
| Current DOM | 527 | 3.05 / 18.49 | 79.52 | 86.84 |
| Current CSS projection | 599 | 3.27 / 20.62 | 80.70 | 88.00 |

This comparison used three rounds of the original 600 responses per mode in long-lived offline processes. Each process received a full HTML document through stdin on every read. The timer includes the pipe transfer and reply, excludes client serialization, and ran during the larger campaign. The memory numbers include retained allocations across many documents. They are much higher than the short-lived storefront and React samples. The projected median changed by +0.22 ms versus raw reads in this build. Long-session memory remains a concern.



### Why the frozen score fell

The previous comparison was 978 to 927. Of 22 earlier misses, 1 recovered and 21 remained. There were 3 new misses. All 24 current misses stay in the score. In 23 cases the live DOM result matched Chromium reading that response but differed from the stored expectation. The remaining query found no row. Together the misses cover 20 URLs and eight hosts. On identical input the two Crimson binaries agreed on 1,000 outcomes. Agreement alone cannot establish correctness.

In a separate diagnostic using a new independent download, the original selectors produced 599 answers. A caption and column check identified the table for the one missing selector. Using the verified alternative for that case produced 600 matching Crimson answers and 560 matching Blood Browser answers, including visible-only matches. This changes the query and earns no extra points.

### Head-to-head results

| Workload | Crimson | Blood Browser | Both succeeded | Crimson median / p95 ms | Blood Browser median / p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Public HTTPS | 576/600 | 524/600 | 524 | 135.98 / 353.43 | 452.30 / 769.55 |
| Local apps | 300/300 | 300/300 | 300 | 31.87 / 131.76 | 90.35 / 188.35 |
| Synthetic sessions | 100/100 | 100/100 | 100 | 3.29 / 4.62 | 10.93 / 73.68 |
| Saved HTML, unscored | 600/600 | 560/600 | 560 | 9.54 / 25.03 | 12.35 / 33.99 |

Crimson was faster on 914 of 924 shared successes. Blood Browser was faster on 10. Only Crimson succeeded on 52, only Blood Browser on 0, and neither on 24. The 600 public questions reuse 378 URLs across 61 hosts. The local cases reuse 13 example apps and 20 synthetic identities. The test set informed development. No private profiles or real accounts were used.

Public timing includes a cold process, network and extraction. Crimson also returned its decoded HTML for the independent audit. Local tasks time the workflow after MCP initialization. The frozen scorer accepts exact DOM or normalized visible answers. Explicit visible mode and the Hydrogen trial do not change the score.

Independent network checks succeeded on 378/378 URLs. Median transfer time was 106.52 ms, p95 422.61 ms. Replaying fresh HTML inline took a median 9.71 ms for Crimson and 11.18 ms for Blood Browser. These are separate requests and clocks.

### Hydrogen shop · ten fresh processes per page per engine

| Page | Crimson cold ms | Playwright cold ms | Crimson RSS MiB | Chromium tree RSS MiB | Anchors | Distinct URLs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Home](https://hydrogen.shop/) | 167.1 | 405.2 | 17.96 | 326.98 | 34 | 28 |
| [Products](https://hydrogen.shop/products) | 163.1 | 402.1 | 17.94 | 313.97 | 30 | 26 |
| [Snowboard](https://hydrogen.shop/products/v2-snowboard) | 179.4 | 406.0 | 18.43 | 325.79 | 41 | 35 |
| [Privacy policy](https://hydrogen.shop/policies/privacy-policy) | 162.1 | 403.4 | 18.10 | 306.34 | 28 | 22 |

All 40 pairs agreed on the normalized body and main text and the complete multiset of link destinations. Removing URL fragments gives **27** home destinations. The price was **$500**, the crossed-out price **$649.95**, and the full policy wording agreed in all ten pairs. Crimson used script-free document mode with an anonymous CSS grant for the Shopify CDN. Playwright used Chromium with scripts enabled. RSS is a single after-read sample. Summing a process tree can count shared pages more than once.

Both browsers chose **158 cm**, switched variants and confirmed one **$600** snowboard on a fresh cart navigation. Crimson submitted one permitted same-origin form POST. No checkout took place. The separate native JavaScript trial returned `module_unavailable` on **40/40** attempts. No successful times include those errors. No other engine ran inside Crimson.

### What session copies can do

Over five trials on a small synthetic signed-in page, the median time to create 50 live copies was **34.11 ms**. With eight client threads the median for 50 reads and 99 independent clicks was **14.57 ms**. The parent and all children together measured 58.33 MiB of summed physical footprint after branching and 89.60 MiB after editing. These samples can count shared memory more than once. They describe a tiny counter fixture. Each trial made two GETs in total including bootstrap and replay.

Each child uses an offline copy of the local state. It cannot perform server writes. Branching requires explicit trust and has no OS sandbox. The redacted trace omits inputs and the private replay depends on the open session.

### CPU per browser with 20 concurrent React sessions

| Measurement | Prior candidate | Current candidate | Change |
| --- | ---: | ---: | ---: |
| Edit · % of one core | 32.887 | 32.259 | -0.628 |
| Load · % of one core | 34.705 | 33.548 | -1.157 |
| Edit · CPU ms | 4.542 | 4.390 | -0.152 |
| Load · CPU ms | 33.248 | 33.146 | -0.102 |
| Mean edit · CPU ms | 4.546 | 4.398 | -0.147 |
| Mean load · CPU ms | 33.417 | 33.451 | +0.034 |

Each build ran 18 rounds and 2,880 checked edits. Utilization is process CPU time divided by batch elapsed time and 20 processes. The first two changes are percentage points. The targets are 18% editing and 20% loading.

### Latency and physical memory

| Measurement | Prior candidate | Current candidate | Change |
| --- | ---: | ---: | ---: |
| Median edit · ms | 9.605 | 9.870 | +0.265 |
| p95 edit · ms | 20.550 | 19.498 | -1.052 |
| Loaded · MiB | 15.192 | 15.205 | +0.013 |
| Median lifetime peak · MiB | 17.836 | 17.813 | -0.023 |
| p95 lifetime peak · MiB | 18.907 | 18.860 | -0.047 |
| Maximum lifetime peak · MiB | 19.954 | 19.672 | -0.281 |

The extended series checked 3,840 edits per build over 24 alternating pairs. 480/480 candidate processes stayed strictly below 20 MiB of lifetime physical footprint. Each edit includes fill, Enter and read-back. The target is under 10 ms at p95.

### Warm extraction · 729 tasks, three rounds

| Measurement | Prior candidate | Current candidate | Change |
| --- | ---: | ---: | ---: |
| Correct reads/s | 167.310 | 166.727 | -0.583 |
| Median · ms | 4.135 | 4.176 | +0.041 |
| p95 · ms | 17.777 | 17.475 | -0.302 |
| Sampled RSS · MiB | 19.453 | 19.375 | -0.078 |

All 2,187 warm trials per executable agreed on the answer digest. On 72 additional jQuery trials per engine, Crimson had a median of 43.87 ms and Blood Browser 92.17 ms. Crimson won 72/72 individual pairs and 12/12 task medians.

### Release checks

The local packaging command rejected this binary. No performance thresholds were relaxed. All 1,564 Blood tests passed with runtime scrubbing enabled. Lint reported zero findings.

- `edit_cpu_pct 32.2589 must be <= 18`
- `load_cpu_pct 33.5483 must be <= 20`
- `edit_cpu_ms 4.38955 must be <= 1.8`
- `mean_edit_cpu_ms 4.39842 must be <= 1.8`
- `edit_p95_ms 19.498 must be < 10`
- `warm_p50_ms regressed from 4.13475 to 4.17587`
- `reads_per_second regressed from 167.31 to 166.727`
- `mean_load_cpu_ms regressed from 33.417 to 33.4515`
- `cpu_batch_load_ms regressed from 97.393 to 99.8105`
- `edit_p50_ms regressed from 9.605 to 9.87`
- `batch_load_ms regressed from 97.7835 to 101.382`
- `batch_edit_ms regressed from 97.3025 to 98.035`
- `loaded_mib regressed from 15.1918 to 15.2047`
- `sampled_peak_mib regressed from 17.8363 to 17.8449`

The locally tested macOS arm64 executable contains **7,199,201 bytes**. The previous candidate contained 7,149,249 bytes. This source build uses commit `8f1bdf4` plus local changes, Blood 0.0.25, optimization level 3 and full LTO. The executable reports the preview version. Identify it by its hash.

Current SHA-256 `a4aff9a775cd992bd0b6838137d5a672189b61ed990dd93ae89a883cc9cd6862`

Baseline SHA-256 `372eaef99d86857eb0da2f44f9e8155aed409683ee79c8e26f7fb9cb27aaad90`

---

## Unreleased candidate · 30 December 2026

**Release blocked.** Crimson scored **978/1,000** and Blood Browser 0.1.12 scored **927/1,000**. React load CPU time dropped 12.4%. Edit CPU time rose 1.2%. The candidate missed both CPU targets and the 10 ms p95 edit limit. Nothing was published.

[Task ledger](drive-results.csv) · [Release rules](RELEASE-GATE.md)

### When did a plausible answer disagree with the reference?

- **0 of 599 returned answers disagreed with Chromium’s DOM extraction on identical HTML.** One more query returned an explicit `no_match`. A generated GOV.UK table identifier was absent in both engines. This is a count of requested fields. It says nothing about the completeness of an entire page.
- **72 of 599 returned answers (12.0%) differed from Chromium’s innerText-based extraction.** These differences spanned 62 URLs on 28 hosts. The check used the same selectors and same bytes with scripts and external resources disabled. This is a warning about inferring visibility from DOM text. It is not a measured error rate for fully rendered sites or for factual accuracy.
- **21 returned answers differed from stored expectations** but matched the current response in Chromium. All 22 frozen misses span 18 URLs on six hosts. Of the 25 previous misses, 3 recovered and 22 still missed. Another 0 previously passing queries missed. No stored answer or selector changed.
- Crimson and the prior preview agreed on **1,000/1,000** same-input outcomes, including 400 local workflows. Both versions can be wrong together. All 1,800 separate saved-page checks returned the exact DOM answer in Crimson.

The public suite has 600 questions across **378 URLs on 61 hosts**. The 300 local workflows reuse 13 example apps and the 100 authenticated workflows use 20 synthetic identities. These cases informed development. They measure regression risk. They cannot support a general web success rate or a claim about unseen stores.

### Head-to-head results

| Workload | Crimson | Blood Browser | Shared successes | Crimson median / p95 ms | Blood Browser median / p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Public HTTPS | 578/600 | 527/600 | 527 | 139.12 / 321.21 | 485.72 / 784.77 |
| Local apps | 300/300 | 300/300 | 300 | 35.16 / 145.62 | 105.98 / 216.95 |
| Synthetic sessions | 100/100 | 100/100 | 100 | 3.82 / 10.70 | 11.94 / 91.27 |
| Saved HTML · unscored | 600/600 | 560/600 | 560 | 9.07 / 24.55 | 11.99 / 33.59 |

Crimson was faster on 918 of 927 shared successes. Blood Browser was faster on 9. Only Crimson succeeded on 51, only Blood Browser on 0, and neither on 22. Timing comparisons use joint successes. Public times include launch, transfer, extraction, exit and returning the HTML from Crimson for verification. Local workflow timings begin after initial connection.

Independent network checks succeeded on 378/378 URLs. Median transfer was 107.85 ms and p95 was 290.26 ms. On saved fresh HTML supplied inline, median process times were 9.87 ms and 11.42 ms respectively. These are separate controls. Subtracting one from the live number would mix different requests.

### Hydrogen shop · separate ten-run medians

| Page | Crimson cold ms | Playwright cold ms | Crimson RSS MiB | Chromium tree RSS MiB | Anchors each | Distinct URLs each |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Home](https://hydrogen.shop/) | 93.1 | 395.8 | 16.50 | 317.13 | 34 | 28 |
| [Products](https://hydrogen.shop/products) | 97.3 | 379.9 | 16.48 | 314.20 | 30 | 26 |
| [Snowboard](https://hydrogen.shop/products/v2-snowboard) | 100.1 | 378.9 | 17.02 | 321.40 | 41 | 35 |
| [Privacy policy](https://hydrogen.shop/policies/privacy-policy) | 85.0 | 380.2 | 16.48 | 304.21 | 28 | 22 |

Crimson’s static reader and Playwright with Chromium returned the same link destinations and duplicate counts in all 40 pairs. Ignoring fragments merges the homepage skip link into the root URL, yielding **27**. All 2,720 whitespace-separated policy words matched after whitespace normalization. Both extracted **$500** and the crossed-out **$649.95**. Main text matched in 30/40 reads. The snowboard page included extra hidden controls. All 40 whole-page comparisons included extra navigation or icon labels in Crimson.

Crimson’s live JavaScript mode **failed explicitly 40/40 times** before an action could run. Playwright selected **158 cm** and confirmed quantity one at **$600** in the cart in a separate test. No checkout took place. The cold medians compare successful static Crimson reads with JavaScript-enabled Playwright at DOMContentLoaded. RSS sums the browser process tree after the read and can double-count shared pages. The four URLs are outside the 1,000 tasks and all come from one storefront.

### CPU per browser with 20 concurrent React sessions

| Measurement | 0.4.5 preview | Candidate | Change |
| --- | ---: | ---: | ---: |
| Edit · % of one core | 34.352 | 34.164 | -0.187 |
| Load · % of one core | 35.803 | 34.973 | -0.831 |
| Edit · CPU ms | 4.425 | 4.480 | +0.055 |
| Load · CPU ms | 38.216 | 33.490 | -4.726 |
| Mean edit · CPU ms | 4.458 | 4.488 | +0.030 |
| Mean load · CPU ms | 38.087 | 33.659 | -4.428 |
| 160 edits · wall ms | 104.427 | 106.013 | +1.586 |
| 20 loads · wall ms | 106.236 | 95.496 | -10.739 |

For each build, 18 rounds checked 2,880 edits. Utilization is total process CPU time divided by batch wall time and 20 processes. The first two changes are percentage points. Each measured round separates idle time. CPU targets are 18% editing and 20% loading. A 1.8 ms edit budget follows from 18% at 10 ms. The gate also checks CPU milliseconds and batch wall time to reject artificial delays. A separate 96-edit sample attributed 87.6% of edit CPU to Enter, including JavaScript and the resulting page update.

### Latency and physical memory

| Measurement | 0.4.5 preview | Candidate | Change |
| --- | ---: | ---: | ---: |
| Median edit · ms | 9.471 | 9.689 | +0.218 |
| p95 edit · ms | 25.855 | 18.827 | -7.028 |
| Loaded · MiB | 15.450 | 15.283 | -0.167 |
| Median lifetime peak · MiB | 17.985 | 17.891 | -0.094 |
| p95 lifetime peak · MiB | 18.969 | 18.922 | -0.047 |
| Maximum lifetime peak · MiB | 19.735 | 19.829 | +0.094 |

Each build completed 3,840 verified fill, Enter and read-back edits over 24 alternating pairs. 480/480 candidate sessions and 480/480 prior sessions stayed below 20 MiB through the last edit. The candidate’s maximum rose by 0.094 MiB. Both distributions include every measured process. The prior build’s longest single edit was 392.23 ms, so tail improvements should be interpreted cautiously.

### Warm extraction · 729 tasks, three rounds

| Measurement | 0.4.5 preview | Candidate | Change |
| --- | ---: | ---: | ---: |
| Correct reads/s | 169.363 | 168.508 | -0.856 |
| Median · ms | 4.091 | 4.086 | -0.004 |
| p95 · ms | 17.473 | 17.610 | +0.137 |
| Sampled RSS · MiB | 19.414 | 19.438 | +0.023 |

All 2,187 warm trials per executable agreed on the answer digest. On 72 additional jQuery trials per engine, Crimson had a median of 43.10 ms and Blood Browser 89.22 ms. Crimson won 72/72 pairs.

### Release checks

The local packaging target rejected this build. Every reported failure below comes from the raw paired evidence. No timing tolerance was applied.

- `edit_cpu_pct 34.1644 must be <= 18`
- `load_cpu_pct 34.9727 must be <= 20`
- `edit_cpu_ms 4.47975 must be <= 1.8`
- `mean_edit_cpu_ms 4.48797 must be <= 1.8`
- `edit_p95_ms 18.827 must be < 10`
- `warm_p95_ms regressed from 17.4728 to 17.6099`
- `warm_rss_mib regressed from 19.4141 to 19.4375`
- `reads_per_second regressed from 169.363 to 168.508`
- `edit_cpu_ms regressed from 4.42507 to 4.47975`
- `mean_edit_cpu_ms regressed from 4.45796 to 4.48797`
- `cpu_batch_edit_ms regressed from 104.427 to 106.013`
- `edit_p50_ms regressed from 9.4705 to 9.6885`
- `peak_max_mib regressed from 19.7348 to 19.8285`

The macOS arm64 candidate contains 7,149,249 bytes. It was built from `8f1bdf4` plus the local changes using Blood 0.0.25 with optimization level 3 and full LTO. All 1,551 unit tests passed with scrubbing enabled. Lint, integration checks and seven gate tests passed. The desktop browser and any Chromium fallback are outside this build. Pre-alpha, no independent security audit. Synthetic sessions do not establish safety for real accounts.

Candidate SHA-256 `372eaef99d86857eb0da2f44f9e8155aed409683ee79c8e26f7fb9cb27aaad90`

---

## 0.4.5 preview · 30 December 2026

**975/1,000 for Crimson Agent and 925/1,000 for Blood Browser.** Both passed every local app and synthetic session workflow. All 50 points of separation came from public reads. With 20 React browsers, memory improved. The target of keeping every process below 20 MiB and every edit below 10 ms remains open.

[1,000 task results](results.csv) · [Release files](https://github.com/nyfeblade/crimson-agent/releases/tag/v0.4.5-preview)

### Head-to-head results

| Task group | Crimson | Blood Browser | Shared successes | Crimson median / p95 ms | Blood Browser median / p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Live HTTPS | 575/600 | 525/600 | 523 | 146.50 / 423.64 | 494.85 / 920.61 |
| Local SPA workflows | 300/300 | 300/300 | 300 | 35.64 / 140.44 | 102.99 / 219.29 |
| Synthetic authenticated sessions | 100/100 | 100/100 | 100 | 3.33 / 17.28 | 10.93 / 88.83 |
| Saved HTML replay, separate | 600/600 | 560/600 | 560 | 9.25 / 24.74 | 12.28 / 33.52 |

Crimson finished first on **903 of 923** shared successes. Blood Browser was faster on 20. Crimson alone passed 52, Blood Browser alone passed two Gutenberg queries and both missed 23. The local SPA median process-tree RSS after reading was 18.35 MiB for Crimson and 211.88 MiB for Blood Browser. Sessions measured 6.24 and 25.30 MiB respectively.

Timings compare successful answers on both sides. Live clocks cover cold startup through exit. The live Crimson run also includes returning decoded source, with offline hashing and storage after timing. App clocks start after MCP initialization. No model, inference, planning or recovery is timed. The same tasks have informed engine development. Results measure this regression suite on a shared Apple M1 Pro, macOS 27.2.1, against Blood Browser 0.1.12. They do not estimate accuracy on arbitrary websites.

### What happened to the 25 public misses?

Of the previous 26 misses, three passed and 23 stayed unresolved against the frozen answers. Two previously passing reads missed. Chromium 161.0.8219.4 processed all 600 exact response bodies captured from Crimson with scripts and subresources disabled. **599 answers matched Chromium’s DOM result**, including all 24 frozen mismatches. On GOV.UK the original table selector matched nothing in either engine. A separate caption-based diagnostic found the intended table. The score retains all 25 failures.

The six earlier disputed questions all matched Chromium on the same input this time. Five still differed from the frozen answers. Follow-up captures showed a rotating sponsor, partner URLs, a rolling download count and changing protected link fragments. The earlier run did not retain exact response bodies, so five earlier discrepancies still lack conclusive historical attribution.

The independent transfer control made 378 requests after each host finished. 378 succeeded. The median transfer took 106.41 ms and the p95 took 391.11 ms. The other controls compare identical bytes to separate browser work from external transport. Subtracting two unrelated medians would misstate engine time.

| Fresh static input | Shared successes | Crimson median ms | Blood Browser median ms |
| --- | ---: | ---: | ---: |
| Inline HTML | 486/523 | 10.94 | 12.80 |
| Large HTML over loopback | 73/76 | 25.37 | 35.38 |

Replaying the same new HTML and comparing identical local workflows, versions 0.4.4 and 0.4.5 agreed on 600/600 reads and 400/400 interactive outcomes. A separate saved-page series required three successful replays per question. Those tests are excluded from the 1,000-task total.

### 20 concurrent React browsers

Each process loaded a local React TodoMVC example and made eight edits. The test checked every ordered list after fill, Enter and extraction. The extended test alternated version order for 24 pairs. Both versions passed all 3,840 edits. Lifetime physical footprint comes from macOS for each process before teardown. The sum of per-process maxima would overstate a simultaneous peak.

| Build | Loaded MiB each | Lifetime peak median / p95 / max MiB | Below 20 MiB | Edit median / p95 ms | Below 10 ms | Median batch ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.4.4 | 16.41 | 19.78 / 20.84 / 21.86 | 293/480 | 10.40 / 23.41 | 1,780/3,840 | 103.57 |
| 0.4.5 | 15.43 | 17.91 / 19.16 / 20.42 | 478/480 | 10.70 / 21.34 | 1,690/3,840 | 106.92 |

8/24 round medians came in below 10 ms. 0/24 rounds kept every edit below 10 ms. The longest edit took 69.98 ms. Median latency rose 2.9% versus the paired baseline while p95 fell 8.8%.

A separate six-pair check passed 960/960 edits per build. Crimson 0.4.5 used 309.2 MiB loaded across 20 processes and 358.5 MiB at the median sampled group peak. Summed peak RSS was 453.5 MiB and can count shared pages repeatedly. The shorter test yielded 9.69 ms median and 21.00 ms p95. These different results show why a single median below 10 ms cannot establish consistency.

### CPU per browser

One logical core at full use is 100%. For each phase we divide the group’s user plus system CPU time by elapsed wall time and browser count. The table uses medians across six solo rounds and 18 rounds per build at 20 browsers. The CPU millisecond columns use the median process cost, dividing each editor’s total by eight. Idle windows lasted half a second after navigation.

| Build and browsers | Idle | React load | Editing | CPU ms per load | CPU ms per edit | Wall ms per 160 edits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.4.5 × 1 | 0.00% | 95.76% | 83.19% | 35.13 | 4.35 | — |
| 0.4.4 × 20 | 0.00% | 33.38% | 31.44% | 37.90 | 4.23 | 110.47 |
| 0.4.5 × 20 | 0.00% | 33.96% | 30.42% | 37.41 | 4.47 | 118.28 |

The 20-browser CPU runs verified 2,880 edits per build. Utilization varies with scheduling and activity. Less contention can increase utilization as browsers finish sooner. At an uninterrupted rate of one edit per browser every 10 ms, the 18% target allows **1.8 ms of CPU per edit**. The 20% load target at the measured 110.13 ms median batch time allows 22.03 ms of CPU per browser. Client, model and fixture CPU are excluded.

In 96 separately verified single-browser edits, filling consumed 11.6% of measured action CPU, pressing Enter 87.5% and extraction 0.8%. The Enter operation includes the page’s JavaScript and resulting DOM and layout work. This does not isolate keyboard event dispatch.

### Warm extraction throughput

Three shuffled rounds rotated the order of three builds over the same 729 local tasks. Each build returned all 2,187 correct answers. Throughput divides task count by summed execution time. RSS is sampled outside the timer.

| Version | Correct tasks/s | Median ms | p95 ms | Median RSS MiB |
| --- | ---: | ---: | ---: | ---: |
| 0.4.3 | 163.6 | 4.19 | 17.48 | 19.38 |
| 0.4.4 | 163.0 | 4.17 | 17.64 | 19.47 |
| 0.4.5 | 164.4 | 4.17 | 17.69 | 19.44 |

### Additional app controls

On 72 jQuery workflows per engine, Crimson won 72 time comparisons and 12/12 task medians. Median total time was 47.55 ms versus 92.44 ms. All returned the expected answers.

| React workflow, 36 per build | Median load ms | Total ms | Median RSS MiB | Median lifetime high-water RSS MiB |
| --- | ---: | ---: | ---: | ---: |
| 0.4.4 | 36.80 | 47.34 | 23.02 | 23.55 |
| 0.4.5 | 36.59 | 46.70 | 21.31 | 22.50 |

### Build and limits

The release uses Blood 0.0.25. The macOS executable is 7,149,256 bytes, Linux arm64 is 6,098,656 bytes and Linux x64 is 6,692,312 bytes. The full engine passed 1,904 tests with runtime scrubbing, and its standalone agent workspace passed 1,548. These suites overlap. Linux x64 ran under QEMU. The preview lacks a publisher signature and independent security audit.

The first candidate failed 12 Svelte cases when earlier garbage collection reclaimed a temporary callback during method lookup. A getter and proxy regression test now exercises this path. The final build retains the receiver and arguments until dispatch finishes. All 1,000 tasks were rerun on that build. The test uses static public reads, controlled apps and synthetic accounts. Live third-party login, OAuth, MFA and production browser compatibility remain untested.
