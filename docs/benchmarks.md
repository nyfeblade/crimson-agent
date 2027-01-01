# Crimson Agent benchmark results

## January 1, 2027 · Crimson Agent d4c2a18

**[Separate rendering study on 15 URLs](d4c2a18-rendering.md)** · Crimson wrote 3 PNGs in 45 live attempts, all on Hacker News. The extraction benchmark below does not test screenshot accuracy. [Every rendering result](d4c2a18-rendering.csv)

[CPU, bytecode and repeated-session memory](d4c2a18-profile.md) · [Release metrics](d4c2a18-gate.json) · [40-cycle memory data](d4c2a18-reuse.csv)

**Crimson 956/1,000 · Blood Browser 905/1,000 · Package gate blocked.** [Task ledger](d4c2a18-results.csv) · [Candidate d4c2a18](https://github.com/nyfeblade/crimson-agent/commit/d4c2a185601e300cabaff5125b5026971eb6e6fe) · [Control e46fceb](https://github.com/nyfeblade/crimson-agent/commit/e46fceb756e917913f336cee7020ed20537bdd8c) · [Release rules](RELEASE-GATE.md)

Measured on Apple M1 Pro, macOS 27.2.1, with Blood Browser 0.1.12, Playwright 1.66.1 and Chromium 161.0.8219.4. The candidate is 7,300,854 bytes. The laptop ran on battery with Low Power Mode enabled. Compare the two binaries within this run. The sessions use disposable local identities. The tests exclude agent inference and real accounts.

### Head-to-head benchmark · d4c2a18

The frozen suite has 600 public HTTPS reads without scripts across 378 URLs on 61 hosts, 300 local application workflows and 100 local authenticated sessions. It accepts either complete normalized reference. Sessions also require the expected server-side sequence. These recurring development examples cannot establish accuracy on unseen sites.

| Workload | Crimson | Blood Browser | Both | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| HTTPS | 556/600 | 505/600 | 505 | 155.66 / 360.96 | 500.56 / 784.45 |
| Local apps | 300/300 | 300/300 | 300 | 25.34 / 122.57 | 97.86 / 203.61 |
| Local sessions | 100/100 | 100/100 | 100 | 3.77 / 5.70 | 12.47 / 81.34 |
| Saved HTML, separate | 600/600 | 560/600 | 560 | 9.03 / 19.62 | 13.29 / 36.80 |

Crimson finished first on 901/905 shared passes. Blood Browser finished first on 4. Timings are median / p95 among shared passes. Cold HTTPS includes startup, transfer, source serialization for offline checks and exit. The local clock runs from after MCP initialization through the final read. Verification follows. Saved HTML is unscored.

| Reference | Crimson | Blood Browser |
| --- | ---: | ---: |
| Either complete answer | 956/1,000 | 905/1,000 |
| DOM | 956/1,000 | 763/1,000 |
| Visible text | 803/1,000 | 903/1,000 |

Chromium matched 598/600 DOM answers on Crimson’s actual response bodies. Of the 44 frozen misses, Chromium agreed with 42 changed answers. The other two selectors were absent in both engines. The original scores stand. Independent transfers succeeded on 378/378 URLs with median / p95 of 127.35 / 386.64 ms. On identical transferred HTML, the candidate agreed with the control on 600/600 answers. It agreed with the archived control on 400/400 local workflows.

### Enter and React performance · d4c2a18

The CPU comparison used 18 rounds of 20 local React browsers per build, with eight fill, Enter and read operations per browser. A separate 24-pair comparison verified each resulting ordered list. The warm test used 729 saved tasks in three rotated rounds. All builds used the same allocator settings within each comparison.

| Measurement | e46fceb | d4c2a18 |
| --- | ---: | ---: |
| Mean CPU ms per load | 20.329 | 18.476 |
| Median CPU ms per edit | 2.938 | 2.960 |
| Mean CPU ms per edit | 2.947 | 2.956 |
| Editing, % of one core | 31.531 | 29.188 |
| Loading, % of one core | 31.396 | 29.357 |
| Median edit latency, ms | 7.494 | 7.231 |
| p95 edit latency, ms | 13.532 | 13.132 |
| Median batch load, ms | 69.458 | 64.180 |
| Largest fresh React footprint, MiB | 16.704 | 15.797 |
| Median warm read, ms | 2.724 | 2.768 |
| p95 warm read, ms | 10.439 | 10.363 |
| Warm reads per second | 260.482 | 259.209 |
| Median warm RSS, MiB | 17.172 | 17.094 |

On a separate 72-run jQuery control, Crimson completed 72/72 workflows correctly and won 72/72 timing pairs. Median / p95 elapsed times were 37.78 / 146.16 ms versus 89.48 / 195.13 ms for Blood Browser.

### Hydrogen storefront on saved inputs · d4c2a18

A separate loopback server replayed three saved captures of each of the four routes with local modules. Each capture ran twice per build with reversed order. The builds returned identical field values, sorted destinations and warning lists in 24/24 pairs after initialization and route checks. All 24 pairs reported pending work and unavailable external styles. The 64 MiB target held on the saved pages. We did not run the live Hydrogen suite for this build.

| Browser | Returned | CSS warnings | Pending | Peak RSS below 64 MiB | Highest RSS MiB | CPU ms | Cold ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| e46fceb | 24/24 | 24 | 24 | 24/24 | 37.00 | 58.02 / 63.46 | 64.72 / 70.62 |
| d4c2a18 | 24/24 | 24 | 24 | 24/24 | 34.58 | 57.41 / 62.63 | 64.36 / 69.63 |

RSS is the high-water mark from macOS wait4 at process exit. Median / p95 CPU includes browser startup and teardown. Cold elapsed time runs from process creation through reading links. Timing compares pairs with identical outputs and warnings, including provisional results. These local replays omit public DNS, TLS and network delays.

### Release decision · d4c2a18

**Release blocked.** The original checker recorded 12 failures. The separate [repeated-use check](RELEASE-GATE.md#repeated-worker-use) also failed. In the isolated repeat all 20 candidate workers crossed the 20 MiB limit, with a maximum lifetime footprint of 28.98 MiB over 40 cycles. Each worker completed all 320 edits correctly.

The live check requires 599 exact answers. The measured 598 appear under `accuracy.fresh_exact` in the JSON. The checker returns `null` for the separate `live` field when that check fails.

- `live: live exact coverage below 599/600 or misreported`
- `edit_cpu_pct 29.1879 must be <= 18`
- `load_cpu_pct 29.3573 must be <= 20`
- `edit_cpu_ms 2.9596 must be <= 1.8`
- `mean_edit_cpu_ms 2.9564 must be <= 1.8`
- `edit_p95_ms 13.132 must be < 10`
- `warm_p50_ms regressed from 2.72363 to 2.76821`
- `reads_per_second regressed from 260.482 to 259.209`
- `edit_cpu_ms regressed from 2.93776 to 2.9596`
- `mean_edit_cpu_ms regressed from 2.94693 to 2.9564`
- `cpu_batch_edit_ms regressed from 75.647 to 79.9145`
- `batch_edit_ms regressed from 70.0645 to 70.423`

### Executable hashes · d4c2a18

- Candidate SHA-256 `707b12f65ddc12fe8d49e309c6aa23447fd6d11e8f50851a7c86f24a4a1e6ee1`
- Control SHA-256 `2eee4589a6b4b907f3262f135efc4a9e5e10cb85ef0f21d65ef8065955a09713`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## January 1, 2027 · Crimson Agent e46fceb

[Follow-up CPU and memory profile](e46fceb-resources.md) · Includes interpreter samples, compiler activity and 40 cycles in each of 20 reused workers.

**Crimson 955/1,000 · Blood Browser 905/1,000 · Package gate blocked.** [Task ledger](e46fceb-results.csv) · [Candidate e46fceb](https://github.com/nyfeblade/crimson-agent/commit/e46fceb756e917913f336cee7020ed20537bdd8c) · [Control c21d47f](https://github.com/nyfeblade/crimson-agent/commit/c21d47fae30f1106b23f80e1fefc0f4312655b25) · [Release rules](RELEASE-GATE.md)

Measured on Apple M1 Pro, macOS 27.2.1, with Blood Browser 0.1.12, Playwright 1.66.1 and Chromium 161.0.8219.4. The candidate is 7,300,838 bytes. The sessions use disposable local identities. The tests exclude agent inference and real accounts.

### Head-to-head benchmark · e46fceb

The frozen suite has 600 public HTTPS reads without scripts across 378 URLs on 61 hosts, 300 local application workflows and 100 local authenticated sessions. It accepts either complete normalized reference. Sessions also require the expected server-side sequence. These recurring development examples cannot establish accuracy on unseen sites.

| Workload | Crimson | Blood Browser | Both | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| HTTPS | 555/600 | 505/600 | 505 | 157.02 / 367.41 | 440.27 / 789.53 |
| Local apps | 300/300 | 300/300 | 300 | 20.84 / 123.46 | 84.53 / 186.63 |
| Local sessions | 100/100 | 100/100 | 100 | 3.05 / 4.43 | 10.08 / 68.51 |
| Saved HTML, separate | 600/600 | 560/600 | 560 | 7.69 / 16.02 | 11.22 / 29.68 |

Crimson finished first on 898/905 shared passes. Blood Browser finished first on 7. Timings are median / p95 among shared passes. Cold HTTPS includes startup, transfer, source serialization for offline checks and exit. The local clock runs from after MCP initialization through the final read. Verification follows. Saved HTML is unscored.

| Reference | Crimson | Blood Browser |
| --- | ---: | ---: |
| Either complete answer | 955/1,000 | 905/1,000 |
| DOM | 955/1,000 | 763/1,000 |
| Visible text | 802/1,000 | 903/1,000 |

Chromium matched 598/600 DOM answers on Crimson’s actual response bodies. The original scores stand. Independent transfers succeeded on 378/378 URLs with median / p95 of 134.84 / 387.90 ms. On identical transferred HTML, the candidate agreed with the control on 600/600 answers. It agreed with the archived control on 400/400 local workflows.

**Where Crimson lost time.** All seven slower shared passes were public reads. In a separate replay, both programs received the same independently downloaded HTML on standard input or as an argument. Both returned the expected result in every case. Crimson was faster on all seven local comparisons. This narrows the investigation to differences between live and local execution. These are separate requests, so subtracting the two durations would give an unreliable network estimate.

| Site | Task | Crimson live ms | Blood live ms | Crimson local ms | Blood local ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| www.gov.uk | navigation | 563.52 | 515.55 | 6.29 | 9.48 |
| www.postgresql.org | crossrefs | 552.32 | 540.29 | 7.15 | 8.77 |
| www.gov.uk | outline | 622.15 | 499.72 | 6.54 | 8.63 |
| nodejs.org | metadata | 350.24 | 339.88 | 9.21 | 12.24 |
| www.notion.com | metadata | 546.51 | 417.40 | 9.35 | 11.16 |
| books.toscrape.com | media | 652.62 | 476.95 | 6.71 | 7.74 |
| www.usa.gov | images | 442.86 | 330.86 | 6.95 | 8.51 |

### Visible text on identical inputs · e46fceb

[Saved answers and refusals](e46fceb-visible.csv) · [Current response comparisons](e46fceb-current.csv)

In the scored run, the default output matched the visible reference in 802 cases for Crimson and 903 for Blood Browser. The task accepts a complete DOM answer too. That distinction matters for agents that need only what a person sees.

A separate replay used 378 archived documents and the same 400 workflows. Both Crimson builds requested visible text on the final read. Blood Browser retained its original extraction path. The strict pass also required settled content.

| Workload | Tasks | c21d47f | e46fceb | Blood Browser | Strict matches | Strict answers |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Saved HTML | 600 | 600 | 600 | 558 | 1 | 1 |
| Local apps | 300 | 300 | 300 | 299 | 300 | 300 |
| Synthetic sessions | 100 | 100 | 100 | 100 | 100 | 100 |
| Total | 1000 | 1000 | 1000 | 957 | 401 | 401 |

The candidate reported 595 warnings during the ordinary visible replay and marked all 1,000 results unverified. The HTML archive omits external styles. Matching a reference can still leave uncertainty about what a user would see. Strict mode answered 401 tasks and withheld 599 (478 `stylesheet_unavailable`, 121 `target_hidden`).

On the 600 HTML responses captured in this run, visible extraction matched Chromium 598 times for Crimson and 556 for Blood Browser. Each engine received identical bytes. The original live benchmark keeps all 600 tasks.

### Register execution and accuracy · e46fceb

[Register interpreter](https://github.com/nyfeblade/crimson-agent/blob/e46fceb756e917913f336cee7020ed20537bdd8c/pkg/js/src/registers.blood) · [Regression tests](https://github.com/nyfeblade/crimson-agent/blob/e46fceb756e917913f336cee7020ed20537bdd8c/pkg/js/src/register_tests.blood) · [Compare with Node](https://github.com/nyfeblade/crimson-agent/blob/e46fceb756e917913f336cee7020ed20537bdd8c/tests/register_matrix.py)

At the fourth invocation of an eligible stack-backed function, Crimson scans up to 512 linked instructions. It replaces selected sequence heads with operations addressing existing frame slots. Up to 8,192 sites can be installed per session. Only operand locations and constant identifiers are retained. Guards recheck live values, bindings and property descriptors. If a guard fails, execution resumes with the original operands at the first unfinished instruction. The ordinary interpreter and the register path charge the same instruction budget.

An instrumented development build ran eight edits on each of ten TodoMVC implementations with promotion enabled and disabled. All 160 ordered lists matched. The step counts agreed at all 250 paired checkpoints. This diagnostic used the compact implementation before a local variable rename and removal of an unused return value. Timing used the separately profiled candidate.

| Enter workload | Dispatches off | Dispatches on | Reduction |
| --- | ---: | ---: | ---: |
| React release fixture | 586,700 | 515,338 | 12.16% |
| All ten apps including that fixture | 2,943,998 | 2,796,461 | 5.01% |

[Per-app counters](e46fceb-registers.csv) · [Per-action counters](e46fceb-dispatch.csv)

Only eligible sequences inside those functions can use registers. On the React release fixture, 41,112 register entries displaced 71,362 dispatches. That session installed 348 sites while loading and another 591 through the fourth edit. No new sites were installed during edits five to eight. The remaining work includes property access, ordinary calls, DOM changes, memory management and the cost of guards. Fewer dispatches alone do not establish a CPU gain.

With Blood 0.0.25 and `BLOOD_RT_SCRUB=1`, the suite passed **1,778/1,778** with zero lint findings. The [matrix](https://github.com/nyfeblade/crimson-agent/blob/e46fceb756e917913f336cee7020ed20537bdd8c/tests/register_matrix.py) compared 44 expressions over 361 operand pairs each. The two VM modes agreed with Node 24.22.2 on all 15,884 outcomes, including thrown exception types and negative zero. Per-script step totals matched. The test exposed a signed-zero remainder error shared by both modes, [fixed in the shared arithmetic helper](https://github.com/nyfeblade/crimson-agent/commit/62a0e20918e9cb75caa5518577f6dad59b63e3c1). From the candidate checkout, run `make deps` followed by `python3 tests/register_matrix.py` with the same dependency cache.

The candidate adds 16,560 bytes to the previous profiled executable. It passed integration and Playwright CDP checks. All 95 keyboard replies agreed with the control. On [35 offline Chromium probes](e46fceb-enter.csv), Enter matched in 33 cases, including event order checks. Two returned `key_not_handled`. The 14 button checks matched. The combined route matched 28 of 30, with the same two explicit refusals. A separate ten-app check verified 80 consecutive list additions across fresh sessions.

### CPU by action with 20 browsers · e46fceb

[3,840 action samples](e46fceb-actions.csv) · [Per-session CPU, latency and memory](e46fceb-edits.csv)

Each build ran 12 rounds of 20 separate workers. Each worker filled one input, pressed Enter and verified the complete ordered list eight times. The driver sampled process CPU before and after each action. Build order alternated. These action means have different sampling boundaries from the full-edit gate.

| Build | Fill ms | Enter ms | Read ms | Sum ms | Enter share |
| --- | ---: | ---: | ---: | ---: | ---: |
| c21d47f | 0.347 | 2.522 | 0.038 | 2.907 | 86.8% |
| e46fceb | 0.335 | 2.397 | 0.038 | 2.769 | 86.5% |

Mean Enter CPU changed by **-4.98%** against the same-run control. The candidate used less CPU in 11 of 12 paired rounds. The median paired difference was -0.115 ms, with a range of -0.362 to +0.172 ms. Compared with the historical 2.499 ms mean, the change was -4.09%. The 46% reduction target is 1.349 ms against the earlier 2.499 ms measurement, or 1.362 ms against this run’s control.

| Mean Enter CPU ms | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| c21d47f | 3.48 | 2.61 | 2.45 | 2.40 | 2.35 | 2.35 | 2.30 | 2.22 |
| e46fceb | 3.13 | 2.52 | 2.33 | 2.29 | 2.25 | 2.27 | 2.25 | 2.14 |

To test how well the result held up, a [second action trace](e46fceb-actions-repeat.csv) reversed the starting order and verified another 1,920 edits per build. Enter averaged 2.488 ms on the control and 2.446 ms on the candidate (-1.69%). The candidate used less CPU in 6 of 12 rounds. Across both traces, the control averaged 2.505 ms and the candidate averaged 2.422 ms (-3.34%). The pooled target was 1.353 ms. Neither action trace is part of the packaging decision.

The independent full-edit repeat reversed the initial CPU order. It measured 2,880 more CPU edits and 3,840 more latency edits per build. Only the first complete run determines the gate.

| Repeat | c21d47f | e46fceb |
| --- | ---: | ---: |
| Median edit CPU ms | 2.883 | 2.842 |
| Mean edit CPU ms | 2.886 | 2.852 |
| Median latency ms | 7.107 | 7.143 |
| p95 latency ms | 12.784 | 12.474 |
| Largest peak MiB | 16.610 | 16.422 |

Across both full-edit CPU runs, 5,760 verified edits per build averaged 2.896 ms for the control and 2.862 ms for the candidate (-1.18%). In both latency tests p95 improved but remained above 10 ms. The direction of the median latency and maximum memory differences reversed in the repeat. The slowest edit in the repeat took 83.25 ms on the candidate and 30.77 ms on the control. The React memory limit applies to the lifetime footprint per worker in that test. Other workloads and RSS figures use different accounting.

### Enter and React performance · e46fceb

The CPU comparison used 18 rounds of 20 local React browsers per build, with eight fill, Enter and read operations per browser. A separate 24-pair comparison verified each resulting ordered list. The warm test used 729 saved tasks in three rotated rounds. All builds used the same allocator settings within each comparison.

| Measurement | c21d47f | e46fceb |
| --- | ---: | ---: |
| Median CPU ms per edit | 2.891 | 2.864 |
| Mean CPU ms per edit | 2.906 | 2.872 |
| Editing, % of one core | 30.158 | 30.276 |
| Loading, % of one core | 30.742 | 30.237 |
| Median edit latency, ms | 7.140 | 7.097 |
| p95 edit latency, ms | 13.973 | 12.248 |
| Median batch load, ms | 63.559 | 61.963 |
| Largest individual React footprint, MiB | 16.500 | 16.516 |
| Median warm read, ms | 2.553 | 2.569 |
| p95 warm read, ms | 9.052 | 9.133 |
| Warm reads per second | 284.818 | 284.206 |
| Median warm RSS, MiB | 17.094 | 17.188 |

On a separate 72-run jQuery control, Crimson completed 72/72 workflows correctly and won 72/72 timing pairs. Median / p95 elapsed times were 33.81 / 147.91 ms versus 88.65 / 196.49 ms for Blood Browser.

### Hydrogen storefront · e46fceb

Crimson matched 40/40 first attempts on four live public routes. Of those matches, 40 carried a pending-work signal. We checked initialization, route, normalized text, headings, title, link destinations and applicable price or policy fields. No cart changes or purchases were attempted.

| Route | Matches | Crimson cold ms | Chromium cold ms | Crimson RSS MiB | Chromium RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home | 10/10 | 1,537.24 | 437.75 | 51.27 | 318.07 |
| Products | 10/10 | 1,541.43 | 417.54 | 51.30 | 316.40 |
| Snowboard | 10/10 | 1,582.23 | 416.60 | 53.33 | 319.06 |
| Privacy policy | 10/10 | 1,550.77 | 445.94 | 51.18 | 304.73 |

Times and RSS are medians over usable responses. RSS snapshots cover the browser process tree after the read. Across the 40 Crimson snapshots, 40 fell below 64 MiB, with the largest at 56.23 MiB. Snapshots cannot establish the maximum during execution. Chromium used DOMContentLoaded. Crimson checked application initialization and the requested route.

### Offline JavaScript memory and speed · e46fceb

A separate loopback server replayed three saved captures of each of the four routes with local modules. Each capture ran twice per build with reversed order. The builds returned identical field values, sorted destinations and warning lists in 24/24 pairs after initialization and route checks. Every pair carried warnings. External styles were unavailable in this local replay. The live Chromium check above supplies the external reference.

| Browser | Returned | CSS warnings | Pending | Peak RSS below 64 MiB | Highest RSS MiB | CPU ms | Cold ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| c21d47f | 24/24 | 24 | 24 | 24/24 | 36.80 | 51.09 / 56.65 | 59.58 / 66.75 |
| e46fceb | 24/24 | 24 | 24 | 24/24 | 35.34 | 51.16 / 55.71 | 59.75 / 64.73 |

RSS is the high-water mark from macOS wait4 at process exit. Median / p95 CPU includes browser startup and teardown. Cold elapsed time runs from process creation through reading links. Timing compares pairs with identical outputs and warnings, including provisional results. These local replays omit public DNS, TLS and network delays.

### Release decision · e46fceb

[Machine-readable gate](e46fceb-gate.json) · [Previous decision](c21d47f-gate.json)

**Packaging remains blocked.** Two of the previous 11 failures cleared, nine persisted and four other metrics regressed. Each comparison measures the previous candidate again under the same conditions. A check can change when the reference changes. A regression and an absolute limit for the same metric are separate checks. The checker uses unrounded values.

| Change | Checks |
| --- | --- |
| Cleared | `edit_cpu_ms regression`, `peak_p95_mib regression` |
| Still failing | `cpu_batch_load_ms regression`, `edit_cpu_ms`, `edit_cpu_pct`, `edit_p95_ms`, `live`, `load_cpu_pct`, `mean_edit_cpu_ms`, `peak_max_mib regression`, `warm_p50_ms regression` |
| Newly failing | `mean_load_cpu_ms regression`, `reads_per_second regression`, `warm_p95_ms regression`, `warm_rss_mib regression` |

A second evaluation reproduced the gate JSON byte for byte. The gate confirmed 1,000/1,000 identical-input comparisons across 600 saved reads and 400 local workflows. The live gate requires at least 599 exact DOM answers against Chromium on the same captured HTML. A missing capture always fails. The previous run lacked a capture. This time all 600 responses were captured. Of the 45 misses against the frozen answers, 43 matched Chromium on the current HTML. Both browsers found zero rows on the two remaining queries.

- `393e202715d9-records` · `selector_absent`
- `295e40a64a5a-table2` · `selector_absent`

In an [unscored follow-up](e46fceb-selectors.csv), we tried selectors based on section labels. GOV.UK had changed the table ID and Wikipedia had reassigned the old ID to a span. The original selectors worked on the archived HTML and found zero rows on the fresh responses. Selecting the first calendar after the England and Wales heading recovered all eight holiday rows. Selecting the table under the regional GDP section recovered all 15 rows. Both Crimson builds and offline Chromium returned the original reference values on both captures. The table check ran alongside offline reference collection, before the timed React tests. No requests were retried. The pinned tasks, engine and release rules are unchanged by this diagnostic.

The 13 failed checks are listed below. The live memory target is tracked separately.

- `live: live exact coverage below 599/600 or misreported`
- `edit_cpu_pct 30.2763 must be <= 18`
- `load_cpu_pct 30.2374 must be <= 20`
- `edit_cpu_ms 2.86418 must be <= 1.8`
- `mean_edit_cpu_ms 2.87178 must be <= 1.8`
- `edit_p95_ms 12.248 must be < 10`
- `warm_p50_ms regressed from 2.55258 to 2.56867`
- `warm_p95_ms regressed from 9.05233 to 9.13317`
- `warm_rss_mib regressed from 17.0938 to 17.1875`
- `reads_per_second regressed from 284.818 to 284.206`
- `mean_load_cpu_ms regressed from 18.3263 to 18.3444`
- `cpu_batch_load_ms regressed from 60.055 to 61.181`
- `peak_max_mib regressed from 16.5004 to 16.516`

- Candidate SHA-256 `2eee4589a6b4b907f3262f135efc4a9e5e10cb85ef0f21d65ef8065955a09713`
- Control SHA-256 `ebf08b758e6a7b5981f9afa5b2439f41dcdd290c4b236a68d46e8fa9d2190118`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## January 1, 2027 · Crimson Agent c21d47f

**Crimson 954/1,000 · Blood Browser 904/1,000 · Package gate blocked.** [Task ledger](c21d47f-results.csv) · [Candidate c21d47f](https://github.com/nyfeblade/crimson-agent/commit/c21d47fae30f1106b23f80e1fefc0f4312655b25) · [Control 18a2892](https://github.com/nyfeblade/crimson-agent/commit/18a2892eea52114f7596bac9272c2d8e51406d7d) · [Release rules](RELEASE-GATE.md)

Measured on Apple M1 Pro, macOS 27.2.1, with Blood Browser 0.1.12, Playwright 1.66.1 and Chromium 161.0.8219.4. The candidate is 7,284,278 bytes. The sessions use disposable local identities. The tests exclude agent inference and real accounts.

### Head-to-head benchmark · c21d47f

The frozen suite has 600 public HTTPS reads without scripts across 378 URLs on 61 hosts, 300 local application workflows and 100 local authenticated sessions. It accepts either complete normalized reference. Sessions also require the expected server-side sequence. These recurring development examples cannot establish accuracy on unseen sites.

| Workload | Crimson | Blood Browser | Both | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| HTTPS | 554/600 | 505/600 | 504 | 164.91 / 509.73 | 436.94 / 802.96 |
| Local apps | 300/300 | 299/300 | 299 | 20.53 / 124.87 | 84.04 / 186.26 |
| Local sessions | 100/100 | 100/100 | 100 | 3.08 / 4.37 | 9.81 / 68.31 |
| Saved HTML, separate | 600/600 | 560/600 | 560 | 7.56 / 16.11 | 11.34 / 30.25 |

Crimson finished first on 875/903 shared passes. Blood Browser finished first on 28. Timings are median / p95 among shared passes. Cold HTTPS includes startup, transfer, source serialization for offline checks and exit. The local clock runs from after MCP initialization through the final read. Verification follows. Saved HTML is unscored.

| Reference | Crimson | Blood Browser |
| --- | ---: | ---: |
| Either complete answer | 954/1,000 | 904/1,000 |
| DOM | 954/1,000 | 762/1,000 |
| Visible text | 801/1,000 | 902/1,000 |

On 600 attempts, 597 matched Chromium on the same response, two had no matching selector and one timed out. The original scores stand. Independent transfers succeeded on 378/378 URLs with median / p95 of 153.54 / 498.25 ms. On identical transferred HTML, the candidate agreed with the control on 600/600 answers. It agreed with the archived control on 400/400 local workflows.

### What changed on the live web · c21d47f

Of the 46 Crimson misses against frozen public answers, 43 agreed with Chromium on the HTML received during this run. One request timed out. Neither Crimson nor Chromium found the two remaining selectors. The IDs used for those tables disappeared. As a diagnostic, we used the frozen captions and first header rows with `tableCaption` and `tableHeaders`. Each identified one table. All 8 and 15 rows respectively matched Chromium. Neither diagnostic counts as a pass. The package requires 599/600 exact comparisons, and the test still uses the two original IDs.

[Read the same-response comparison](c21d47f-current.csv). We replayed the 599 captured HTTPS responses over loopback to both engines, alternating the order, with scripts and external styles disabled. The table compares normalized visible answers. Chromium supplied the reference on each captured response. The CSV marks the one missing capture for both engines. That task is excluded from this secondary replay and remains a failure for Crimson in the original 1,000 tasks.

| Reference | Crimson with `visible` | Blood Browser |
| --- | ---: | ---: |
| Current HTML | 597 | 555 |
| Original visible answer | 554 | 515 |

Crimson flagged missing styles on 594 replies. Matching static HTML says little about how the page would look with downloaded assets, user state and JavaScript. Only the live run above contributes to the original score.

Only one Crimson outcome changed against the [previous run](18a2892-results.csv). For `5646a85c546a-links`, a navigation link extraction on Chinese Wikipedia, Crimson timed out after 4.03 s. Blood Browser answered correctly after 6.38 s. There is no response body from this attempt to compare. Crimson’s [HTTPS deadline](https://github.com/nyfeblade/crimson-agent/blob/c21d47fae30f1106b23f80e1fefc0f4312655b25/apps/crimson-agent/https.c#L49) is four seconds. A later independent curl request returned HTTP 200 in 193 ms. It cannot tell us how long the original request needed. The benchmark retains the original timeout.

### Transfer and local read time · c21d47f

A separate curl pass returned usable HTML on 378/378 URLs. The median / p95 transfer time was 153.54 / 498.25 ms. We replayed those captures locally and timed each browser from process launch through exit, including output. Of 600 tasks, both passed 519. Those shared passes used inline HTML on 452 tasks and loopback HTTP on 67. The table gives median / p95 for shared passes. The two passes use separate requests, so subtracting their medians would give a misleading estimate of engine cost.

| Cold read | Wall time, ms | Process CPU, ms |
| --- | ---: | ---: |
| Crimson | 8.47 / 17.15 | 5.39 / 13.39 |
| Blood Browser | 10.68 / 30.22 | 7.83 / 27.39 |

**Where Blood Browser finished first.** Crimson lost on 27 public reads and one local logout workflow. Twelve of the 27 public losses were on PostgreSQL documentation. When both engines received the same HTML over loopback, Crimson finished first on 25 of those 27 reads. PostgreSQL records and definitions were still slower. The replay uses independent captures, so both network conditions and page changes could affect the comparison. The logout workflow has no equivalent static replay. Each time is one observation in milliseconds.

| Task | Scored Crimson | Scored Blood Browser | Replay Crimson | Replay Blood Browser |
| --- | ---: | ---: | ---: | ---: |
| docs.github.com · `322d31448100-links` | 419.00 | 402.81 | 18.85 | 69.78 |
| www.postgresql.org · `8ae4314797db-images` | 2246.32 | 835.62 | 5.03 | 6.52 |
| go.dev · `3f4be4138e86-outline` | 692.52 | 544.89 | 10.50 | 11.25 |
| linear.app · `032b60677813-links` | 509.73 | 451.23 | 11.22 | 18.87 |
| www.postgresql.org · `7bb6f68ef52e-crossrefs` | 2386.87 | 796.29 | 6.78 | 9.17 |
| nodejs.org · `2e6a97d061db-examples` | 1115.98 | 375.58 | 11.37 | 19.39 |
| www.sqlite.org · `a1ebb4cb1d11-navigation` | 1184.93 | 897.62 | 18.11 | 62.81 |
| linear.app · `0d09434b854f-navigation` | 1272.04 | 416.63 | 12.97 | 18.38 |
| www.postgresql.org · `e3c399bb0979-records` | 2260.11 | 861.22 | 9.90 | 8.29 |
| www.postgresql.org · `8ae4314797db-navigation` | 2281.30 | 794.70 | 5.88 | 8.02 |
| www.usa.gov · `03211df74242-metadata` | 374.38 | 368.07 | 5.86 | 7.31 |
| www.postgresql.org · `26ef8d126461-crossrefs` | 2316.97 | 745.05 | 6.93 | 8.15 |
| www.postgresql.org · `4815e89fefef-table1` | 2349.51 | 2033.47 | 5.98 | 8.16 |
| www.postgresql.org · `6b86314dd7dc-table1` | 2255.32 | 565.08 | 7.60 | 10.12 |
| www.gov.uk · `9a76aca4212b-list` | 622.04 | 508.39 | 6.32 | 9.96 |
| pkg.go.dev · `4cfb8b94dcaa-table1` | 684.58 | 439.27 | 10.37 | 10.38 |
| stripe.com · `e559114825bc-metadata` | 784.77 | 421.57 | 10.26 | 15.71 |
| www.postgresql.org · `230b60e145cf-definitions` | 2403.38 | 734.72 | 7.26 | 8.03 |
| www.mozilla.org · `f41c5f627808-metadata` | 441.77 | 366.83 | 6.59 | 8.11 |
| www.postgresql.org · `3847ecf138ad-links` | 2311.08 | 752.61 | 6.80 | 7.91 |
| vercel.com · `ffdc467f0839-links` | 426.70 | 421.13 | 11.28 | 22.55 |
| www.postgresql.org · `7bb6f68ef52e-definitions` | 2463.64 | 625.71 | 10.54 | 9.19 |
| www.mozilla.org · `f41c5f627808-images` | 459.49 | 341.63 | 5.79 | 6.90 |
| www.postgresql.org · `450468fb18a0-outline` | 2325.18 | 550.34 | 9.24 | 10.72 |
| www.postgresql.org · `3847ecf138ad-dates` | 2336.85 | 576.53 | 5.64 | 7.52 |
| docs.github.com · `5cb5301d0f45-navigation` | 397.04 | 374.49 | 7.42 | 9.31 |
| pkg.go.dev · `280b2212d911-metadata` | 614.69 | 454.00 | 7.70 | 9.33 |
| cookie-logout · `flow-355` | 12.17 | 8.94 | Separate workflow | Separate workflow |


### Visible text on identical inputs · c21d47f

[Compare the 1,000 answers and refusals](c21d47f-visible.csv). For this independent replay we served the same 378 saved documents and repeated the same 400 workflows. Each Crimson build used `visible: true` on the final read. Blood Browser used the same extraction path as in the original run. The strict columns add `requireSettled: true`. The previous strict column comes from the [previous run](18a2892-visible.csv) against the same pinned references. The other visible results are fresh.

| Workload | Tasks | Previous visible | New visible | Blood Browser | Previous strict | New strict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Saved web pages | 600 | 600 | 600 | 558 | 1 | 1 |
| App workflows | 300 | 300 | 300 | 300 | 300 | 300 |
| Synthetic sessions | 100 | 100 | 100 | 100 | 100 | 100 |
| Total | 1,000 | 1,000 | 1,000 | 958 | 401 | 401 |

Strict mode returned 401 answers, all of which matched the references. The previous build answered the same tasks. Among the 156 tasks where DOM and visible answers differed, Crimson matched 156 visible answers, Blood Browser matched 145 and strict Crimson returned 84.

**The main gap is still public web coverage.** The HTML archive omits linked CSS. Strict reads withheld 478 results for unavailable styles and 121 for hidden targets, including 58 metadata queries. Only one of 600 web requests yielded a strict result. In non-strict visible mode, 595 replies carried a warning and 405 matched without a warning, pending work or an empty flag. All 1,000 projections reported `verified: false`. A match here is an external test result.

| Visible replay | Crimson faster / shared matches | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: |
| Saved web pages | 550/558 | 7.65 / 17.35 | 11.06 / 29.57 |
| App workflows | 300/300 | 20.68 / 124.31 | 80.17 / 180.78 |
| Synthetic sessions | 100/100 | 2.84 / 4.01 | 9.19 / 66.47 |

Crimson finished first on 950/958 shared matches. Times are median / p95. Saved reads include startup and loopback transport. Local workflows start after MCP initialization. The extra strict pass only checks correctness.

### Recalculate visible matches · c21d47f

Run from the repository root. The first row compares exact visible answers on the saved inputs. The second compares both engines against Chromium on the 599 captured public responses. The missing capture stays in the ledger. The third counts saved-input Crimson matches without a stylesheet warning, pending work or an empty flag. The last row gives strict answers returned, matches and refusals.

```sh
python3 - <<'PY'
import csv
from pathlib import Path

def rows(suffix):
    with Path(f"docs/c21d47f-{suffix}.csv").open() as file:
        return list(csv.DictReader(file))

saved = rows("visible")
current = [r for r in rows("current") if r["html_sha256"]]
for data, keys in [(saved, ("candidate_visible_match", "blood_visible_match")),
                   (current, ("crimson_current_match", "blood_current_match"))]:
    print(len(data), *(sum(int(r[k]) for r in data) for k in keys))
print(sum(r["candidate_visible_match"] == "1" and not r["candidate_warning"]
          and r["candidate_pending"] == r["candidate_empty"] == "0" for r in saved))
print(sum(int(r['strict_result_present']) for r in saved),
      sum(int(r['strict_visible_match']) for r in saved),
      sum(bool(r['strict_refusal']) for r in saved))
PY
```

Both builds matched 100 and withheld 18 of 118 CSS cases, with zero wrong answers. The separate readiness check returned eight correct answers and 56 refusals on each of two transports. In eight style-dependent startup cases the candidate matched all eight after `inspect` and five after lazy `open`, withholding three when styles were still unavailable.

### Enter and React performance · c21d47f

The CPU comparison used 18 rounds of 20 local React browsers per build, with eight fill, Enter and read operations per browser. A separate 24-pair comparison verified each resulting ordered list. The warm test used 729 saved tasks in three rotated rounds. All builds used the same allocator settings within each comparison.

| Measurement | 18a2892 | c21d47f |
| --- | ---: | ---: |
| Median CPU ms per edit | 2.855 | 2.870 |
| Mean CPU ms per edit | 2.865 | 2.862 |
| Editing, % of one core | 29.862 | 30.937 |
| Loading, % of one core | 30.893 | 30.092 |
| Median edit latency, ms | 6.681 | 6.492 |
| p95 edit latency, ms | 11.617 | 11.097 |
| Median batch load, ms | 60.118 | 59.233 |
| Largest individual React footprint, MiB | 16.657 | 16.704 |
| React load CPU per browser, ms | 18.190 | 17.908 |
| Wall time for eight edits per browser, CPU run, ms | 78.436 | 72.928 |
| Wall time for eight edits per browser, latency run, ms | 64.721 | 62.349 |
| Loaded footprint per browser, MiB | 13.601 | 13.552 |
| Sampled peak per browser, MiB | 14.913 | 14.876 |
| p95 process peak, MiB | 15.813 | 15.891 |
| Median warm read, ms | 2.512 | 2.526 |
| p95 warm read, ms | 9.170 | 9.059 |
| Warm reads per second | 288.204 | 289.761 |
| Median warm RSS, MiB | 17.188 | 17.094 |

On a separate 72-run jQuery control, Crimson completed 72/72 workflows correctly and won 72/72 timing pairs. Median / p95 elapsed times were 33.84 / 142.57 ms versus 84.36 / 192.05 ms for Blood Browser.

### Where edit time goes · c21d47f

[Per-session CPU, latency and memory](c21d47f-edits.csv) · The CSV separates CPU rounds from latency and memory rounds. Each row is one browser. Round wall times repeat across all 20 browsers in a round. The eight individual time columns are measured in the latency runs only.

One edit fills the input, presses Enter and checks the complete ordered list. The CPU distribution uses the average of eight edits per process. The latency distribution uses individual wall times. At 20 browsers the absolute limits are 1.8 ms for both CPU measures and less than 10 ms for both latency measures. Utilization is process CPU time divided by wall time per browser. It can rise when a batch finishes sooner.

A separate 96-edit trace attributed 90.3% of measured action CPU to Enter, 8.6% to filling the field and 1.1% to reading labels. Enter includes the app’s JavaScript and its DOM work. The six one-browser rounds measured 2.337 ms median CPU per edit. The release decision uses 20 simultaneous browsers.

We repeated the 18 CPU rounds with the opposite starting order and repeated the 24 latency and memory pairs. Each build verified another 2,880 edits in the CPU test and 3,840 in the latency test. The gate still uses the first complete run.

| Repeat | `18a2892` | `c21d47f` |
| --- | ---: | ---: |
| Median / mean CPU per edit, ms | 2.913 / 2.908 | 2.865 / 2.896 |
| Median / p95 edit latency, ms | 6.928 / 12.353 | 6.902 / 12.464 |
| Largest process footprint, MiB | 16.532 | 16.704 |


### CPU by action with 20 browsers · c21d47f

We ran another 12 rounds per build, reversing the build order each round. Each round ran 20 processes and validated the full ordered list after each of eight edits, for 1,920 edits per build. The driver sampled the browser process CPU immediately before and after each command. These means measure work inside the calls. Extra sampling can change scheduling, so the release calculation still uses whole batches.

| Build | Fill, ms | Enter, ms | Read, ms | Sum, ms | Enter share |
| --- | ---: | ---: | ---: | ---: | ---: |
| 18a2892 | 0.343 | 2.499 | 0.038 | 2.879 | 86.8% |
| c21d47f | 0.339 | 2.499 | 0.038 | 2.876 | 86.9% |

[Download the 3,840 action samples](c21d47f-actions.csv). The browser number records first-observed order within each round. It is independent of the session number in the gate data.

**Enter CPU was effectively unchanged in the paired test.** A 46% reduction from 2.499 ms would require 1.349 ms or less. We measured 2.499 ms. The median difference between paired rounds was +0.031 ms, ranging from -0.364 to +0.292 ms. Each pair shares machine load across its browsers.

The [earlier test](18a2892-actions.csv) recorded 2.595 ms on battery with Low Power Mode enabled. This session ran on AC with Low Power Mode off. The old binary itself used 3.7% less Enter CPU in this session than in that earlier test. The paired measurements above use the same power settings for both binaries.

Enter used less CPU on the candidate in 6 of the 12 paired rounds. Here is the mean by position across 240 browsers per build at each list length.

| Enter CPU ms | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 18a2892 | 3.29 | 2.68 | 2.52 | 2.44 | 2.35 | 2.27 | 2.25 | 2.20 |
| c21d47f | 3.35 | 2.69 | 2.57 | 2.43 | 2.33 | 2.26 | 2.26 | 2.10 |

At the observed fill and read costs, a 1.8 ms mean budget leaves **1.423 ms for Enter** before any work between calls. That would require approximately 43% less CPU in Enter alone if the other two actions stay unchanged.

### How consistent was the CPU result? · c21d47f

Mean CPU per edit fell in **4 of six comparisons**. Each line covers two consecutive groups of six rounds, with 20 browsers per round and eight verified edits per browser. That gives 960 edits per build on each line. The repeat reverses which build ran first. Browsers in the same round share system load, so the individual samples are correlated. A negative change means lower CPU on the candidate.

| Group | First build | 18a2892, ms | c21d47f, ms | Change, ms |
| --- | --- | ---: | ---: | ---: |
| Scored 1 | c21d47f | 2.886 | 2.882 | -0.005 |
| Scored 2 | 18a2892 | 2.801 | 2.909 | +0.109 |
| Scored 3 | c21d47f | 2.908 | 2.794 | -0.114 |
| Repeat 1 | 18a2892 | 2.853 | 2.837 | -0.016 |
| Repeat 2 | c21d47f | 2.927 | 2.961 | +0.034 |
| Repeat 3 | 18a2892 | 2.944 | 2.890 | -0.053 |

Neither build averaged below 1.8 ms of CPU per edit in any of its 720 sessions at 20 browsers. Each session averaged eight edits.

Across both runs, each build completed 5,760 verified edits in the CPU tests. Their means were 2.8865 ms on `18a2892` and 2.8789 ms on `c21d47f`. The observed change in mean CPU was -0.26%. The repeat also recorded 30.14% of a core per browser during editing and 29.72% during loading. These percentages depend on the elapsed time of the batch.

### Verified list edits and Enter · c21d47f

Both builds support [a single MCP or JSONL request for a list edit](https://github.com/nyfeblade/crimson-agent/blob/c21d47fae30f1106b23f80e1fefc0f4312655b25/docs/COMMIT.md). `commit` checks whether filling a field already caused exactly one insertion. If so, it skips Enter. Otherwise `addItem` permits at most one Enter on the same eligible input. Uncertain actions can fail after a mutation. This check concerns the normalized text of selected DOM nodes. It cannot confirm persistence on a server.

**80/80 ordered additions** matched on ten local TodoMVC apps. We checked the receipt and independently read the complete list after each of eight consecutive edits per app. The JavaScript ES6 app used a prepend expectation and the other nine used append. These tests are separate from the scored tasks.

**Enter against Chromium 161.0.8219.4.** The same 35 [offline pages](https://github.com/nyfeblade/crimson-agent/blob/c21d47fae30f1106b23f80e1fefc0f4312655b25/tests/enter-probe.cjs) exercise event order, cancellation, implicit submission, editing hosts and controls without a relevant handler. We compare the resulting text marker after each operation. A refusal is counted separately even if the final text agrees.

| Plain Enter after optional fill | Matching successes | Refused | Success with wrong text |
| --- | ---: | ---: | ---: |
| `18a2892` | 33 | 2 | 0 |
| `c21d47f` | 33 | 2 | 0 |

[All 79 route comparisons](c21d47f-enter.csv) include combined fill and Enter, and button clicks where applicable. There were 75 matching successes and four explicit refusals across those overlapping tests. An input-only page and a listener attached to an unrelated field returned `key_not_handled` on both keyboard routes. These probes do not establish general web compatibility. Required-field checks, basic editing and key phases cover only a subset of native browser behavior.

### Does commit save CPU? · c21d47f

On the same candidate, another 18 alternating pairs used 20 processes and eight edits each. Both routes verified **2,880/2,880** full ordered lists through independent extraction. The verified route also checked the receipt. All 2,880 of its edits still required Enter on this React app. The agent issued two calls per edit including the extra audit read, compared with three on the original path. The original path remains the release workload.

| Route | Median CPU ms | Mean CPU ms | Median latency ms | p95 latency ms | Largest sampled batch MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fill, press, read | 2.867 | 2.886 | 8.314 | 15.130 | 303.274 |
| Commit, read | 2.823 | 2.815 | 7.383 | 12.716 | 304.383 |

[Per-session samples](c21d47f-routes.csv) include all eight wall times in milliseconds. Batch footprint covers all 20 processes together and repeats on their rows. The CPU statistic averages the eight edits per process. The mean CPU difference across paired rounds was -0.071 ms per edit. The verified route used less CPU in 10/18 pairs. That split gives little evidence of a consistent CPU advantage. The app still runs its JavaScript on both routes.

Both builds matched Node on 192 closure and scope probes, 576 comparison cases and 18 array-cycle cases. They also matched 2,291 HTML entity cases. Both matched all 95 object literal cases.

**Switch execution.** The [offline Node comparison](https://github.com/nyfeblade/crimson-agent/blob/c21d47fae30f1106b23f80e1fefc0f4312655b25/tests/switch_dispatch.py) checks the order of case expressions, breaks and fallthrough when a default clause can appear anywhere. Correct results rose from **150/392 to 392/392**. These generated cases exercise a specific compiler bug. They carry no weight in the 1,000-task score.

**Data movement.** The HTML parser transfers decoded body text directly into new DOM text nodes. Inline layout reuses container styles and moves text runs into their final boxes. The JavaScript bridge borrows attributes during a synchronous DOM update and checks current values before reusing them. These changes still execute the page’s handlers and perform layout.

[Check the event cases](https://github.com/nyfeblade/crimson-agent/blob/c21d47fae30f1106b23f80e1fefc0f4312655b25/tests/key_protocol.py) and [the outcome contract](https://github.com/nyfeblade/crimson-agent/blob/c21d47fae30f1106b23f80e1fefc0f4312655b25/tests/commit.py). The same build passed the Playwright CDP locator and keyboard checks and matched the previous build on 960 JavaScript expressions. All 95 replies in 23 keyboard scenarios agreed with the previous build, including their event receipts.


### Browser count and idle time · c21d47f

The machine was running on AC power with Low Power Mode disabled at the start of validation. In a separate test we rotated four conditions over 12 rounds each. The pause happened before the edit timer started. The gate always uses 20 browsers with the pause.

| Browsers | After load | Verified edits | Median CPU ms/edit | Mean CPU ms/edit |
| ---: | --- | ---: | ---: | ---: |
| 1 | No added pause | 96 | 1.762 | 1.778 |
| 1 | 500 ms | 96 | 2.452 | 2.388 |
| 20 | No added pause | 1,920 | 2.486 | 2.492 |
| 20 | 500 ms | 1,920 | 2.943 | 2.930 |

### What the smaller experiments showed · c21d47f

We tried several changes separately before building the profiled candidate. These development binaries used Blood 0.0.25 with runtime scrubbing and no profile guidance. Other work was running on the machine. Compare the two measurements within a row. None of these samples count toward the release gate.

The inline layout and DOM changes each avoid copying data that already exists on the page. We tested the two changes together against `18a2892` on generated pages with an Enter listener that updates a text node. Each page ran in 48 alternating pairs of fresh sessions with 24 verified Enter and read cycles per session. CPU time includes the read. Peak includes the initial load. Both columns give medians across sessions.

| Page | CPU ms per cycle, before → after | Peak MiB, before → after |
| --- | ---: | ---: |
| 200 paragraphs with nested labels | 0.593 → 0.529 | 5.97 → 5.76 |
| 180 inline spans | 0.462 → 0.370 | 6.20 → 5.55 |
| 200 rows with multiple attributes | 0.780 → 0.620 | 6.16 → 5.94 |

Across 36 synthetic pages at two viewport sizes all 72 screenshots matched the control byte for byte. On the React fixture, the same changes took 2.831 ms median CPU per full edit versus 2.818 ms in the control over 144 paired sessions. The gains on the simpler pages did not carry over reliably to React.

**Two rejected experiments help explain the remaining cost.**

- Combining several interpreter instructions reduced dispatch work, but at 20 browsers median CPU per React edit was 2.993 ms versus 2.922 ms with the switch fix alone. Each build completed 960 edits. We dropped the combined instructions.
- Storing less common JS object data separately reduced median peak footprint from 15.12 to 14.80 MiB across eight rounds of 20 browsers. In a stress test creating promises, regular expressions and bound functions, median CPU per click rose from 0.274–0.280 to 0.319 ms. We kept the original object layout.

### Memory by local JavaScript workload · c21d47f

These are process-tree RSS snapshots after each workflow, taken before closing the client. Median and maximum are in MiB. The count in parentheses shows how many Blood Browser snapshots were available. The 300 app tasks are already included in the 1,000-task score. These samples measure memory after interaction and can miss earlier peaks.

| App | Crimson passed | Crimson below 64 MiB | Crimson median / max | Blood Browser median / max (count) |
| --- | ---: | ---: | ---: | ---: |
| backbone | 12/12 | 12/12 | 14.14 / 14.52 | 217.86 / 223.47 (12) |
| htmx-inventory | 60/60 | 60/60 | 9.60 / 9.89 | 205.74 / 209.08 (60) |
| javascript-es5 | 12/12 | 12/12 | 8.16 / 8.39 | 213.91 / 220.91 (12) |
| javascript-es6 | 12/12 | 12/12 | 7.59 / 8.09 | 215.58 / 221.83 (12) |
| jquery | 12/12 | 12/12 | 17.62 / 18.58 | 219.46 / 227.19 (12) |
| playwright | 12/12 | 12/12 | 18.66 / 20.03 | 220.39 / 226.94 (12) |
| preact | 12/12 | 12/12 | 8.63 / 9.11 | 212.57 / 221.25 (12) |
| react | 12/12 | 12/12 | 14.28 / 14.59 | 216.82 / 223.91 (12) |
| react-redux | 12/12 | 12/12 | 14.81 / 15.14 | 218.50 / 223.00 (12) |
| simple-datatables | 60/60 | 60/60 | 15.46 / 16.19 | 208.06 / 213.11 (60) |
| svelte | 12/12 | 12/12 | 12.09 / 14.98 | 215.21 / 220.03 (12) |
| vue | 12/12 | 12/12 | 18.75 / 19.94 | 216.85 / 221.50 (12) |
| vue-catalog | 60/60 | 60/60 | 17.21 / 18.05 | 207.05 / 212.36 (60) |
| All app tasks | 300/300 | 300/300 | 15.06 / 20.03 | 209.01 / 227.19 (300) |

### Hydrogen storefront · c21d47f

Crimson matched 40/40 first attempts on four live public routes. Of those matches, 40 carried a pending-work signal. We checked initialization, route, normalized text, headings, title, link destinations and applicable price or policy fields. No cart changes or purchases were attempted.

| Route | Matches | Crimson cold ms | Chromium cold ms | Crimson RSS MiB | Chromium RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home | 10/10 | 1,522.69 | 461.52 | 51.60 | 313.52 |
| Products | 10/10 | 1,520.68 | 420.76 | 50.51 | 311.19 |
| Snowboard | 10/10 | 1,579.92 | 438.98 | 54.84 | 318.51 |
| Privacy policy | 10/10 | 1,536.75 | 487.08 | 51.95 | 301.73 |

Boot and route checks passed on 40/40 attempts. Crimson reported errors on 0 attempts. Recorded cold times exceeded five seconds on 0 attempts and reached 1,868 ms. Times and RSS are medians over usable responses. RSS snapshots cover the browser process tree after the read. Across the 40 Crimson snapshots, 40 fell below 64 MiB, with the largest at 55.97 MiB. Snapshots cannot establish the maximum during execution. Chromium used DOMContentLoaded. Crimson checked application initialization and the requested route.

### Offline JavaScript memory and speed · c21d47f

A separate loopback server replayed three saved captures of each of the four routes with local modules. Each capture ran twice per build with reversed order. The builds returned identical field values, sorted destinations and warning lists in 24/24 pairs after initialization and route checks. Only 0 pairs matched without warnings. External styles were unavailable in this local replay. The live Chromium check above supplies the external reference.

| Browser | Returned | CSS warnings | Pending | Peak RSS below 64 MiB | Highest RSS MiB | CPU ms | Cold ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 18a2892 | 24/24 | 24 | 24 | 24/24 | 35.61 | 50.75 / 55.34 | 58.48 / 62.66 |
| c21d47f | 24/24 | 24 | 24 | 24/24 | 34.59 | 50.67 / 53.93 | 58.05 / 63.38 |

RSS is the high-water mark from macOS wait4 at process exit. Median / p95 CPU includes browser startup and teardown. Cold elapsed time runs from process creation through reading links. Timing compares pairs with identical outputs and warnings, including provisional results. These local replays omit public DNS, TLS and network delays.

### Release decision · c21d47f

[Machine-readable gate](c21d47f-gate.json) · [Previous gate](18a2892-gate.json)

Of the 14 previous failures, 4 cleared and 10 persisted. The p95 process footprint also regressed, bringing the total to 11. Each regression check compares against the previous binary measured again under the same conditions. Comparing those checks across runs can reflect timing noise.

| Status | Checks |
| --- | --- |
| Cleared | `batch_edit_ms regression`, `mean_edit_cpu_ms regression`, `reads_per_second regression`, `warm_rss_mib regression` |
| Still failing | `cpu_batch_load_ms regression`, `edit_cpu_ms`, `edit_cpu_ms regression`, `edit_cpu_pct`, `edit_p95_ms`, `live`, `load_cpu_pct`, `mean_edit_cpu_ms`, `peak_max_mib regression`, `warm_p50_ms regression` |
| Newly failing | `peak_p95_mib regression` |

The live check stopped at the missing capture. Two absent selectors also leave the cohort below the 599/600 minimum. The live memory target is tracked separately.

- `live: 5646a85c546a-links missing or mismatched live capture`
- `edit_cpu_pct 30.9372 must be <= 18`
- `load_cpu_pct 30.0916 must be <= 20`
- `edit_cpu_ms 2.87048 must be <= 1.8`
- `mean_edit_cpu_ms 2.86185 must be <= 1.8`
- `edit_p95_ms 11.097 must be < 10`
- `warm_p50_ms regressed from 2.51154 to 2.52558`
- `edit_cpu_ms regressed from 2.85535 to 2.87048`
- `cpu_batch_load_ms regressed from 59.4405 to 61.2915`
- `peak_p95_mib regressed from 15.8129 to 15.891`
- `peak_max_mib regressed from 16.6567 to 16.7035`

- Candidate SHA-256 `ebf08b758e6a7b5981f9afa5b2439f41dcdd290c4b236a68d46e8fa9d2190118`
- Control SHA-256 `0e9619e7138a31d411531b25641474108196b097b47f7d9df1790e6927537c59`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## January 1, 2027 · Crimson Agent 18a2892

**Crimson 955/1,000 · Blood Browser 905/1,000 · Package gate blocked.** [Task ledger](18a2892-results.csv) · [Candidate 18a2892](https://github.com/nyfeblade/crimson-agent/commit/18a2892eea52114f7596bac9272c2d8e51406d7d) · [Control 500e1ca](https://github.com/nyfeblade/crimson-agent/commit/500e1ca14d14d48b632b8e73e3640b7a7a671675) · [Release rules](RELEASE-GATE.md)

Measured on Apple M1 Pro, macOS 27.2.1, with Blood Browser 0.1.12, Playwright 1.66.1 and Chromium 161.0.8219.4. The candidate is 7,284,278 bytes. The sessions use disposable local identities. The tests exclude agent inference and real accounts.

### Head-to-head benchmark · 18a2892

The frozen suite has 600 public HTTPS reads without scripts across 378 URLs on 61 hosts, 300 local application workflows and 100 local authenticated sessions. It accepts either complete normalized reference. Sessions also require the expected server-side sequence. These recurring development examples cannot establish accuracy on unseen sites.

| Workload | Crimson | Blood Browser | Both | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| HTTPS | 555/600 | 505/600 | 505 | 154.75 / 354.65 | 447.54 / 688.90 |
| Local apps | 300/300 | 300/300 | 300 | 22.98 / 130.10 | 87.55 / 190.71 |
| Local sessions | 100/100 | 100/100 | 100 | 3.13 / 4.12 | 10.16 / 69.56 |
| Saved HTML, separate | 600/600 | 560/600 | 560 | 7.96 / 17.73 | 11.63 / 33.36 |

Crimson finished first on 902/905 shared passes. Blood Browser finished first on 3. Timings are median / p95 among shared passes. Cold HTTPS includes startup, transfer, source serialization for offline checks and exit. The local clock runs from after MCP initialization through the final read. Verification follows. Saved HTML is unscored.

| Reference | Crimson | Blood Browser |
| --- | ---: | ---: |
| Either complete answer | 955/1,000 | 905/1,000 |
| DOM | 955/1,000 | 763/1,000 |
| Visible text | 802/1,000 | 903/1,000 |

Chromium matched 598/600 DOM answers on Crimson’s actual response bodies. The original scores stand. Independent transfers succeeded on 378/378 URLs with median / p95 of 139.41 / 473.52 ms. On identical transferred HTML, the candidate agreed with the control on 600/600 answers. It agreed with the archived control on 400/400 local workflows.

### What changed on the live web · 18a2892

Of the 45 Crimson misses against frozen public answers, 43 agreed with Chromium on the HTML received during this run. Neither Crimson nor Chromium found the other two selectors. The IDs used for those tables disappeared. As a diagnostic, we used the frozen captions and first header rows with `tableCaption` and `tableHeaders`. Each identified one table. All 8 and 15 rows respectively matched Chromium. Neither diagnostic counts as a pass. The package requires 599/600 exact comparisons, and the test still uses the two original IDs.

[Read the same-response comparison](18a2892-current.csv). We replayed Crimson’s 600 HTTPS responses over loopback to both engines, alternating the order, with scripts and external styles disabled. The table compares normalized visible answers. Chromium supplied the reference on each current response.

| Reference | Crimson with `visible` | Blood Browser |
| --- | ---: | ---: |
| Current HTML | 598 | 556 |
| Original visible answer | 555 | 516 |

Crimson flagged missing styles on 595 replies. Matching static HTML says little about how the page would look with downloaded assets, user state and JavaScript. Only the live run above contributes to the original score.

Every fixed-answer status on the public set matched the [previous run](500e1ca-results.csv).

### Transfer and local read time · 18a2892

A separate curl pass returned usable HTML on 378/378 URLs. The median / p95 transfer time was 139.41 / 473.52 ms. We replayed those captures locally and timed each browser from process launch through exit, including output. Of 600 tasks, both passed 518. Those shared passes used inline HTML on 451 tasks and loopback HTTP on 67. The table gives median / p95 for shared passes. The two passes use separate requests, so subtracting their medians would give a misleading estimate of engine cost.

| Cold read | Wall time, ms | Process CPU, ms |
| --- | ---: | ---: |
| Crimson | 9.17 / 19.01 | 6.05 / 15.55 |
| Blood Browser | 11.86 / 36.34 | 9.09 / 31.53 |

**Where Blood Browser finished first.** These are all the slower live reads among shared passes. The two right columns time a separate local replay of the same task on the separately captured response. Each cell is one observation in milliseconds.

| Task | Live Crimson | Live Blood Browser | Local Crimson | Local Blood Browser |
| --- | ---: | ---: | ---: | ---: |
| PostgreSQL table | 660.87 | 603.70 | 7.95 | 9.90 |
| Figma pricing metadata | 501.08 | 419.60 | 14.52 | 29.19 |
| SQLite navigation | 926.04 | 840.73 | 20.45 | 73.17 |


### Visible text on identical inputs · 18a2892

[Compare the 1,000 answers and refusals](18a2892-visible.csv). For this independent replay we served the same 378 saved documents and repeated the same 400 workflows. Each Crimson build used `visible: true` on the final read. Blood Browser used the same extraction path as in the original run. The strict columns add `requireSettled: true`. The previous strict column comes from the [previous run](500e1ca-visible.csv) against the same pinned references. The other visible results are fresh.

| Workload | Tasks | Previous visible | New visible | Blood Browser | Previous strict | New strict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Saved web pages | 600 | 600 | 600 | 558 | 1 | 1 |
| App workflows | 300 | 300 | 300 | 300 | 300 | 300 |
| Synthetic sessions | 100 | 100 | 100 | 100 | 100 | 100 |
| Total | 1,000 | 1,000 | 1,000 | 958 | 401 | 401 |

Strict mode returned 401 answers, all of which matched the references. The previous build answered the same tasks. Among the 156 tasks where DOM and visible answers differed, Crimson matched 156 visible answers, Blood Browser matched 145 and strict Crimson returned 84.

**The main gap is still public web coverage.** The HTML archive omits linked CSS. Strict reads withheld 478 results for unavailable styles and 121 for hidden targets, including 58 metadata queries. Only one of 600 web requests yielded a strict result. In non-strict visible mode, 595 replies carried a warning and 405 matched without a warning, pending work or an empty flag. All 1,000 projections reported `verified: false`. A match here is an external test result.

| Visible replay | Crimson faster / shared matches | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: |
| Saved web pages | 549/558 | 8.44 / 19.51 | 12.02 / 33.11 |
| App workflows | 300/300 | 22.87 / 126.85 | 83.93 / 187.21 |
| Synthetic sessions | 100/100 | 2.91 / 3.87 | 9.41 / 67.72 |

Crimson finished first on 949/958 shared matches. Times are median / p95. Saved reads include startup and loopback transport. Local workflows start after MCP initialization. The extra strict pass only checks correctness.

### Recalculate visible matches · 18a2892

Run from the repository root. The first row compares exact visible answers on the saved inputs. The second compares both engines against Chromium on the latest public responses. The third counts saved-input Crimson matches without a stylesheet warning, pending work or an empty flag. The last row gives strict answers returned, matches and refusals.

```sh
python3 - <<'PY'
import csv
from pathlib import Path

def rows(suffix):
    with Path(f"docs/18a2892-{suffix}.csv").open() as file:
        return list(csv.DictReader(file))

saved, current = rows("visible"), rows("current")
for data, keys in [(saved, ("candidate_visible_match", "blood_visible_match")),
                   (current, ("crimson_current_match", "blood_current_match"))]:
    print(len(data), *(sum(int(r[k]) for r in data) for k in keys))
print(sum(r["candidate_visible_match"] == "1" and not r["candidate_warning"]
          and r["candidate_pending"] == r["candidate_empty"] == "0" for r in saved))
print(sum(int(r['strict_result_present']) for r in saved),
      sum(int(r['strict_visible_match']) for r in saved),
      sum(bool(r['strict_refusal']) for r in saved))
PY
```

Both builds matched 100 and withheld 18 of 118 CSS cases, with zero wrong answers. The separate readiness check returned eight correct answers and 56 refusals on each of two transports. In eight style-dependent startup cases the candidate matched all eight after `inspect` and five after lazy `open`, withholding three when styles were still unavailable.

### Enter and React performance · 18a2892

The CPU comparison used 18 rounds of 20 local React browsers per build, with eight fill, Enter and read operations per browser. A separate 24-pair comparison verified each resulting ordered list. The warm test used 729 saved tasks in three rotated rounds. All builds used the same allocator settings within each comparison.

| Measurement | 500e1ca | 18a2892 |
| --- | ---: | ---: |
| Median CPU ms per edit | 3.021 | 3.043 |
| Mean CPU ms per edit | 3.031 | 3.041 |
| Editing, % of one core | 31.201 | 31.077 |
| Loading, % of one core | 30.847 | 30.590 |
| Median edit latency, ms | 7.242 | 7.157 |
| p95 edit latency, ms | 12.862 | 12.492 |
| Median batch load, ms | 66.528 | 65.419 |
| Largest individual React footprint, MiB | 16.454 | 16.547 |
| React load CPU per browser, ms | 20.050 | 19.905 |
| Wall time for eight edits per browser, CPU run, ms | 78.808 | 78.647 |
| Wall time for eight edits per browser, latency run, ms | 68.143 | 68.326 |
| Loaded footprint per browser, MiB | 13.648 | 13.634 |
| Sampled peak per browser, MiB | 15.013 | 14.963 |
| p95 process peak, MiB | 16.000 | 15.891 |
| Median warm read, ms | 2.824 | 2.895 |
| p95 warm read, ms | 10.510 | 10.473 |
| Warm reads per second | 251.143 | 250.947 |
| Median warm RSS, MiB | 17.156 | 17.203 |

On a separate 72-run jQuery control, Crimson completed 72/72 workflows correctly and won 72/72 timing pairs. Median / p95 elapsed times were 38.82 / 152.01 ms versus 91.25 / 201.30 ms for Blood Browser.

### Where edit time goes · 18a2892

[Per-session CPU, latency and memory](18a2892-edits.csv) · The CSV separates CPU rounds from latency and memory rounds. Each row is one browser. Round wall times repeat across all 20 browsers in a round. The eight individual time columns are measured in the latency runs only.

One edit fills the input, presses Enter and checks the complete ordered list. The CPU distribution uses the average of eight edits per process. The latency distribution uses individual wall times. At 20 browsers the absolute limits are 1.8 ms for both CPU measures and less than 10 ms for both latency measures. Utilization is process CPU time divided by wall time per browser. It can rise when a batch finishes sooner.

A separate 96-edit trace attributed 90.0% of measured action CPU to Enter, 8.9% to filling the field and 1.1% to reading labels. Enter includes the app’s JavaScript and its DOM work. The six one-browser rounds measured 2.396 ms median CPU per edit. The release decision uses 20 simultaneous browsers.

We repeated the 18 CPU rounds with the opposite starting order and repeated the 24 latency and memory pairs. Each build verified another 2,880 edits in the CPU test and 3,840 in the latency test. The gate still uses the first complete run.

| Repeat | `500e1ca` | `18a2892` |
| --- | ---: | ---: |
| Median / mean CPU per edit, ms | 3.023 / 3.018 | 2.963 / 2.972 |
| Median / p95 edit latency, ms | 6.884 / 11.821 | 6.873 / 11.822 |
| Largest process footprint, MiB | 16.782 | 16.282 |


### CPU by action with 20 browsers · 18a2892

We ran another 12 rounds per build, reversing the build order each round. Each round ran 20 processes and validated the full ordered list after each of eight edits, for 1,920 edits per build. The driver sampled the browser process CPU immediately before and after each command. These means measure work inside the calls. Extra sampling can change scheduling, so the release calculation still uses whole batches.

| Build | Fill, ms | Enter, ms | Read, ms | Sum, ms | Enter share |
| --- | ---: | ---: | ---: | ---: | ---: |
| 500e1ca | 0.353 | 2.604 | 0.038 | 2.995 | 86.9% |
| 18a2892 | 0.352 | 2.595 | 0.039 | 2.985 | 86.9% |

[Download the 3,840 action samples](18a2892-actions.csv). The browser number records first-observed order within each round. It is independent of the session number in the gate data.

Enter used less CPU on the candidate in 7 of the 12 paired rounds. Here is the mean by position across 240 browsers per build at each list length.

| Enter CPU ms | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 500e1ca | 3.37 | 2.67 | 2.50 | 2.48 | 2.45 | 2.48 | 2.47 | 2.41 |
| 18a2892 | 3.52 | 2.64 | 2.50 | 2.47 | 2.36 | 2.43 | 2.43 | 2.40 |

At the observed fill and read costs, a 1.8 ms mean budget leaves **1.410 ms for Enter** before any work between calls. That would require approximately 46% less CPU in Enter alone if the other two actions stay unchanged.

### How consistent was the CPU result? · 18a2892

Mean CPU per edit fell in **3 of six comparisons**. Each line covers two consecutive groups of six rounds, with 20 browsers per round and eight verified edits per browser. That gives 960 edits per build on each line. The repeat reverses which build ran first. Browsers in the same round share system load, so the individual samples are correlated. A negative change means lower CPU on the candidate.

| Group | First build | 500e1ca, ms | 18a2892, ms | Change, ms |
| --- | --- | ---: | ---: | ---: |
| Scored 1 | 18a2892 | 3.048 | 2.999 | -0.048 |
| Scored 2 | 500e1ca | 3.053 | 3.073 | +0.020 |
| Scored 3 | 18a2892 | 2.991 | 3.051 | +0.059 |
| Repeat 1 | 500e1ca | 3.105 | 2.927 | -0.178 |
| Repeat 2 | 18a2892 | 2.947 | 2.927 | -0.020 |
| Repeat 3 | 500e1ca | 3.003 | 3.064 | +0.061 |

Neither build averaged less than 1.8 ms of CPU per edit in any of its 720 sessions across the scored run and repeat. This calculation uses the eight-edit average in each session.

Across both runs, each build completed 5,760 verified edits in the CPU tests. Their means were 3.0244 ms on `500e1ca` and 3.0068 ms on `18a2892`. The observed change in mean CPU was -0.58%. The repeat also recorded 29.48% of a core per browser during editing and 30.44% during loading. These percentages depend on the elapsed time of the batch.

### Verified list edits and Enter · 18a2892

The candidate adds [a single MCP or JSONL request for a list edit](https://github.com/nyfeblade/crimson-agent/blob/18a2892eea52114f7596bac9272c2d8e51406d7d/docs/COMMIT.md). `commit` checks whether filling a field already caused exactly one insertion. If so, it skips Enter. Otherwise `addItem` permits at most one Enter on the same eligible input. Uncertain actions can fail after a mutation. This check concerns the normalized text of selected DOM nodes. It cannot confirm persistence on a server.

**80/80 ordered additions** matched on ten local TodoMVC apps. We checked the receipt and independently read the complete list after each of eight consecutive edits per app. The JavaScript ES6 app used a prepend expectation and the other nine used append. These tests are separate from the scored tasks.

**Enter against Chromium 161.0.8219.4.** The same 35 [offline pages](https://github.com/nyfeblade/crimson-agent/blob/18a2892eea52114f7596bac9272c2d8e51406d7d/tests/enter-probe.cjs) exercise event order, cancellation, implicit submission, editing hosts and controls without a relevant handler. We compare the resulting text marker after each operation. A refusal is counted separately even if the final text agrees.

| Plain Enter after optional fill | Matching successes | Refused | Success with wrong text |
| --- | ---: | ---: | ---: |
| `500e1ca` | 14 | 18 | 3 |
| `18a2892` | 33 | 2 | 0 |

[All 79 route comparisons](18a2892-enter.csv) include combined fill and Enter, and button clicks where applicable. There were 75 matching successes and four explicit refusals across those overlapping tests. An input-only page and a listener attached to an unrelated field returned `key_not_handled` on both keyboard routes. The three formerly incorrect successes involved `charCode`, `composed` and a key handler followed by implicit form submission. These probes do not establish general web compatibility. Required-field checks, basic editing and key phases cover only a subset of native browser behavior.

### Does the new request save CPU? · 18a2892

On the same candidate, another 18 alternating pairs used 20 processes and eight edits each. Both routes verified **2,880/2,880** full ordered lists through independent extraction. The new route also checked the receipt. All 2,880 of its edits still required Enter on this React app. The agent issued two calls per edit including the extra audit read, compared with three on the original path. The original path remains the release workload.

| Route | Median CPU ms | Mean CPU ms | Median latency ms | p95 latency ms | Largest sampled batch MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fill, press, read | 2.751 | 2.787 | 9.401 | 18.358 | 304.774 |
| Commit, read | 2.708 | 2.739 | 8.348 | 15.340 | 300.758 |

[Per-session samples](18a2892-routes.csv) include all eight wall times in milliseconds. Batch footprint covers all 20 processes together and repeats on their rows. The CPU statistic averages the eight edits per process. The mean CPU difference across paired rounds was -0.048 ms per edit. The new route used less CPU in 12/18 pairs. The mean saving was small relative to the variation between pairs. Both routes run the app’s JavaScript.

Both builds matched Node on 192 closure and scope probes, 576 comparison cases and 18 array-cycle cases. They also matched 2,291 HTML entity cases. On a separate 95-case object literal check the candidate matched Node on 95, up from 27. The candidate defines data properties directly, avoiding accidental inherited setter calls.

[Check the event cases](https://github.com/nyfeblade/crimson-agent/blob/18a2892eea52114f7596bac9272c2d8e51406d7d/tests/key_protocol.py) and [the outcome contract](https://github.com/nyfeblade/crimson-agent/blob/18a2892eea52114f7596bac9272c2d8e51406d7d/tests/commit.py). The same build passed the Playwright CDP locator and keyboard checks and matched the previous build on 960 JavaScript expressions. In a separate set of 23 keyboard scenarios, 26 of 95 replies changed. The candidate adds explicit event receipt fields, refuses a key with no relevant listener and dispatches the previously missing submit event.


### Browser count and idle time · 18a2892

The machine was running on battery with Low Power Mode enabled at the start of validation. In a separate test we rotated four conditions over 12 rounds each. The pause happened before the edit timer started. The gate always uses 20 browsers with the pause.

| Browsers | After load | Verified edits | Median CPU ms/edit | Mean CPU ms/edit |
| ---: | --- | ---: | ---: | ---: |
| 1 | No added pause | 96 | 2.047 | 2.015 |
| 1 | 500 ms | 96 | 2.587 | 2.570 |
| 20 | No added pause | 1,920 | 2.691 | 2.704 |
| 20 | 500 ms | 1,920 | 3.073 | 3.076 |

### Memory by local JavaScript workload · 18a2892

These are process-tree RSS snapshots after each workflow, taken before closing the client. Median and maximum are in MiB. The count in parentheses shows how many Blood Browser snapshots were available. The 300 app tasks are already included in the 1,000-task score. These samples measure memory after interaction and can miss earlier peaks.

| App | Crimson passed | Crimson below 64 MiB | Crimson median / max | Blood Browser median / max (count) |
| --- | ---: | ---: | ---: | ---: |
| backbone | 12/12 | 12/12 | 14.17 / 14.73 | 218.00 / 221.53 (12) |
| htmx-inventory | 60/60 | 60/60 | 9.49 / 9.84 | 207.22 / 226.53 (60) |
| javascript-es5 | 12/12 | 12/12 | 8.14 / 8.33 | 214.26 / 222.70 (12) |
| javascript-es6 | 12/12 | 12/12 | 7.55 / 8.09 | 214.61 / 220.91 (12) |
| jquery | 12/12 | 12/12 | 17.47 / 18.41 | 219.86 / 227.55 (12) |
| playwright | 12/12 | 12/12 | 18.51 / 20.05 | 223.04 / 228.09 (12) |
| preact | 12/12 | 12/12 | 8.55 / 9.12 | 213.37 / 220.00 (12) |
| react | 12/12 | 12/12 | 14.25 / 14.59 | 216.48 / 222.66 (12) |
| react-redux | 12/12 | 12/12 | 14.75 / 15.05 | 217.23 / 226.17 (12) |
| simple-datatables | 60/60 | 60/60 | 15.62 / 16.20 | 208.77 / 215.72 (60) |
| svelte | 12/12 | 12/12 | 11.79 / 14.61 | 215.42 / 222.59 (12) |
| vue | 12/12 | 12/12 | 17.83 / 19.92 | 216.85 / 223.41 (12) |
| vue-catalog | 60/60 | 60/60 | 16.45 / 17.94 | 208.42 / 213.61 (60) |
| All app tasks | 300/300 | 300/300 | 15.12 / 20.05 | 210.05 / 228.09 (300) |

### Hydrogen storefront · 18a2892

Crimson matched 40/40 first attempts on four live public routes. Of those matches, 40 carried a pending-work signal. We checked initialization, route, normalized text, headings, title, link destinations and applicable price or policy fields. No cart changes or purchases were attempted.

| Route | Matches | Crimson cold ms | Chromium cold ms | Crimson RSS MiB | Chromium RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home | 10/10 | 1,581.58 | 442.20 | 51.22 | 312.19 |
| Products | 10/10 | 1,639.00 | 404.56 | 50.29 | 311.85 |
| Snowboard | 10/10 | 1,661.06 | 405.99 | 54.83 | 321.95 |
| Privacy policy | 10/10 | 1,585.03 | 404.68 | 51.05 | 300.88 |

Boot and route checks passed on 40/40 attempts. Crimson reported errors on 0 attempts. Recorded cold times exceeded five seconds on 0 attempts and reached 2,276 ms. Times and RSS are medians over usable responses. RSS snapshots cover the browser process tree after the read. Across the 40 Crimson snapshots, 40 fell below 64 MiB, with the largest at 57.78 MiB. Snapshots cannot establish the maximum during execution. Chromium used DOMContentLoaded. Crimson checked application initialization and the requested route.

### Offline JavaScript memory and speed · 18a2892

A separate loopback server replayed three saved captures of each of the four routes with local modules. Each capture ran twice per build with reversed order. The builds returned identical field values, sorted destinations and warning lists in 24/24 pairs after initialization and route checks. Every pair carried warnings. External styles were unavailable in this local replay. The live Chromium check above supplies the external reference.

| Browser | Returned | CSS warnings | Pending | Peak RSS below 64 MiB | Highest RSS MiB | CPU ms | Cold ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 500e1ca | 24/24 | 24 | 24 | 24/24 | 34.97 | 58.74 / 65.47 | 66.79 / 77.76 |
| 18a2892 | 24/24 | 24 | 24 | 24/24 | 35.88 | 58.74 / 64.22 | 66.22 / 72.04 |

RSS is the high-water mark from macOS wait4 at process exit. Median / p95 CPU includes browser startup and teardown. Cold elapsed time runs from process creation through reading links. Timing compares pairs with identical outputs and warnings, including provisional results. These local replays omit public DNS, TLS and network delays.

### Release decision · 18a2892

[Machine-readable gate](18a2892-gate.json) · [Previous gate](500e1ca-gate.json)

Of the 16 previous failures, 6 cleared and 10 persisted. This run added 4 failures. Each regression check compares against the previous binary measured again under the same conditions. Comparing those checks across runs can reflect timing noise.

| Status | Checks |
| --- | --- |
| Cleared | `batch_load_ms regression`, `edit_p95_ms regression`, `loaded_mib regression`, `peak_p50_mib regression`, `peak_p95_mib regression`, `sampled_peak_mib regression` |
| Still failing | `batch_edit_ms regression`, `cpu_batch_load_ms regression`, `edit_cpu_ms`, `edit_cpu_ms regression`, `edit_cpu_pct`, `edit_p95_ms`, `live`, `load_cpu_pct`, `mean_edit_cpu_ms`, `mean_edit_cpu_ms regression` |
| Newly failing | `peak_max_mib regression`, `reads_per_second regression`, `warm_p50_ms regression`, `warm_rss_mib regression` |

The package gate recorded 14 failed checks. The live memory target is tracked separately.

- `live: live exact coverage below 599/600 or misreported`
- `edit_cpu_pct 31.0768 must be <= 18`
- `load_cpu_pct 30.5905 must be <= 20`
- `edit_cpu_ms 3.04347 must be <= 1.8`
- `mean_edit_cpu_ms 3.04106 must be <= 1.8`
- `edit_p95_ms 12.492 must be < 10`
- `warm_p50_ms regressed from 2.82412 to 2.895`
- `warm_rss_mib regressed from 17.1562 to 17.2031`
- `reads_per_second regressed from 251.143 to 250.947`
- `edit_cpu_ms regressed from 3.0208 to 3.04347`
- `mean_edit_cpu_ms regressed from 3.03063 to 3.04106`
- `cpu_batch_load_ms regressed from 65.5655 to 65.7245`
- `batch_edit_ms regressed from 68.143 to 68.3265`
- `peak_max_mib regressed from 16.4535 to 16.5473`

- Candidate SHA-256 `0e9619e7138a31d411531b25641474108196b097b47f7d9df1790e6927537c59`
- Control SHA-256 `7cb0c0a7c894deeb15ebbe4d0ccc6790ea3dd4788972f67eb28b30b784af70b0`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## January 1, 2027 · Crimson Agent 500e1ca

**Crimson 955/1,000 · Blood Browser 904/1,000 · Package gate blocked.** [Task ledger](500e1ca-results.csv) · [Candidate 500e1ca](https://github.com/nyfeblade/crimson-agent/commit/500e1ca14d14d48b632b8e73e3640b7a7a671675) · [Control d6d22ae](https://github.com/nyfeblade/crimson-agent/commit/d6d22aefe899cf384cff56eb09549b4ad3751616) · [Release rules](RELEASE-GATE.md)

Measured on Apple M1 Pro, macOS 27.2.1, with Blood Browser 0.1.12, Playwright 1.66.1 and Chromium 161.0.8219.4. The candidate is 7,218,166 bytes. The sessions use disposable local identities. The tests exclude agent inference and real accounts.

### Head-to-head benchmark · 500e1ca

The frozen suite has 600 public HTTPS reads without scripts across 378 URLs on 61 hosts, 300 local application workflows and 100 local authenticated sessions. It accepts either complete normalized reference. Sessions also require the expected server-side sequence. These recurring development examples cannot establish accuracy on unseen sites.

| Workload | Crimson | Blood Browser | Both | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| HTTPS | 555/600 | 505/600 | 505 | 152.81 / 373.17 | 424.73 / 779.94 |
| Local apps | 300/300 | 299/300 | 299 | 23.15 / 124.98 | 83.39 / 186.73 |
| Local sessions | 100/100 | 100/100 | 100 | 3.04 / 4.10 | 9.85 / 66.55 |
| Saved HTML, separate | 600/600 | 560/600 | 560 | 7.87 / 17.41 | 11.64 / 32.43 |

Crimson finished first on 892/904 shared passes. Blood Browser finished first on 12. Timings are median / p95 among shared passes. Cold HTTPS includes startup, transfer, source serialization for offline checks and exit. The local clock runs from after MCP initialization through the final read. Verification follows. Saved HTML is unscored.

| Reference | Crimson | Blood Browser |
| --- | ---: | ---: |
| Either complete answer | 955/1,000 | 904/1,000 |
| DOM | 955/1,000 | 762/1,000 |
| Visible text | 802/1,000 | 902/1,000 |

Chromium matched 598/600 DOM answers on Crimson’s actual response bodies. The original scores stand. Independent transfers succeeded on 378/378 URLs with median / p95 of 128.14 / 390.61 ms. On identical transferred HTML, the candidate agreed with the control on 600/600 answers. It agreed with the archived control on 400/400 local workflows.

### What changed on the live web · 500e1ca

The only Crimson task to change status since the [previous run](d6d22ae-results.csv) was a citation lookup on packages.debian.org. We replayed both captured responses through both Crimson builds offline. Both matched Chromium on each response. One of the five rows changed on the site, taking the fixed-answer score from 956 to 955. The last two columns show hash prefixes.

| Task | Fixed reference | Response body | Shared DOM answer |
| --- | --- | --- | --- |
| `24db4d917c5b-crossrefs` | ok → mismatch | `ccb64f76a47f` → `459ba92161c9` | `e127c1aa50a6` → `75cc3d718da1` |

Of the 45 Crimson misses against frozen public answers, 43 agreed with Chromium on the HTML received during this run. Neither Crimson nor Chromium found the other two selectors. The IDs used for those tables disappeared. As a diagnostic, we used the frozen captions and first header rows with `tableCaption` and `tableHeaders`. Each identified one table. All 8 and 15 rows respectively matched Chromium. Neither diagnostic counts as a pass. The package requires 599/600 exact comparisons, and the test still uses the two original IDs.

[Read the same-response comparison](500e1ca-current.csv). We replayed Crimson’s 600 HTTPS responses over loopback to both engines, alternating the order, with scripts and external styles disabled. The table compares normalized visible answers. Chromium supplied the reference on each current response.

| Reference | Crimson with `visible` | Blood Browser |
| --- | ---: | ---: |
| Current HTML | 598 | 556 |
| Original visible answer | 555 | 516 |

Crimson flagged missing styles on 595 replies. Matching static HTML says little about how the page would look with downloaded assets, user state and JavaScript. Only the live run above contributes to the original score.

### Transfer and local read time · 500e1ca

A separate curl pass returned usable HTML on 378/378 URLs. The median / p95 transfer time was 128.14 / 390.61 ms. We replayed those captures locally and timed each browser from process launch through exit, including output. Of 600 tasks, both passed 518. Those shared passes used inline HTML on 451 tasks and loopback HTTP on 67. The table gives median / p95 for shared passes. The two passes use separate requests, so subtracting their medians would give a misleading estimate of engine cost.

| Cold read | Wall time, ms | Process CPU, ms |
| --- | ---: | ---: |
| Crimson | 9.09 / 18.76 | 6.10 / 15.35 |
| Blood Browser | 11.23 / 34.12 | 8.65 / 31.19 |


### Visible text on identical inputs · 500e1ca

[Compare the 1,000 answers and refusals](500e1ca-visible.csv). For this independent replay we served the same 378 saved documents and repeated the same 400 workflows. Each Crimson build used `visible: true` on the final read. Blood Browser used the same extraction path as in the original run. The strict columns add `requireSettled: true`. The previous strict column comes from the [previous run](d6d22ae-visible.csv) against the same pinned references. The other visible results are fresh.

| Workload | Tasks | Previous visible | New visible | Blood Browser | Previous strict | New strict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Saved web pages | 600 | 600 | 600 | 558 | 1 | 1 |
| App workflows | 300 | 300 | 300 | 299 | 300 | 300 |
| Synthetic sessions | 100 | 100 | 100 | 100 | 100 | 100 |
| Total | 1,000 | 1,000 | 1,000 | 957 | 401 | 401 |

Strict mode returned 401 answers, all of which matched the references. The previous build answered the same tasks. Among the 156 tasks where DOM and visible answers differed, Crimson matched 156 visible answers, Blood Browser matched 145 and strict Crimson returned 84.

**The main gap is still public web coverage.** The HTML archive omits linked CSS. Strict reads withheld 478 results for unavailable styles and 121 for hidden targets, including 58 metadata queries. Only one of 600 web requests yielded a strict result. In non-strict visible mode, 595 replies carried a warning and 405 matched without a warning, pending work or an empty flag. All 1,000 projections reported `verified: false`. A match here is an external test result.

| Visible replay | Crimson faster / shared matches | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: |
| Saved web pages | 553/558 | 8.21 / 19.64 | 11.73 / 33.56 |
| App workflows | 298/299 | 23.29 / 126.12 | 86.01 / 188.76 |
| Synthetic sessions | 100/100 | 3.15 / 4.74 | 10.36 / 70.05 |

Crimson finished first on 951/957 shared matches. Times are median / p95. Saved reads include startup and loopback transport. Local workflows start after MCP initialization. The extra strict pass only checks correctness.

### Recalculate visible matches · 500e1ca

Run from the repository root. The first row compares exact visible answers on the saved inputs. The second compares both engines against Chromium on the latest public responses. The third counts saved-input Crimson matches without a stylesheet warning, pending work or an empty flag. The last row gives strict answers returned, matches and refusals.

```sh
python3 - <<'PY'
import csv
from pathlib import Path

def rows(suffix):
    with Path(f"docs/500e1ca-{suffix}.csv").open() as file:
        return list(csv.DictReader(file))

saved, current = rows("visible"), rows("current")
for data, keys in [(saved, ("candidate_visible_match", "blood_visible_match")),
                   (current, ("crimson_current_match", "blood_current_match"))]:
    print(len(data), *(sum(int(r[k]) for r in data) for k in keys))
print(sum(r["candidate_visible_match"] == "1" and not r["candidate_warning"]
          and r["candidate_pending"] == r["candidate_empty"] == "0" for r in saved))
print(sum(int(r['strict_result_present']) for r in saved),
      sum(int(r['strict_visible_match']) for r in saved),
      sum(bool(r['strict_refusal']) for r in saved))
PY
```

Both builds matched 100 and withheld 18 of 118 CSS cases, with zero wrong answers. The separate readiness check returned eight correct answers and 56 refusals on each of two transports. In eight style-dependent startup cases the candidate matched all eight after `inspect` and five after lazy `open`, withholding three when styles were still unavailable.

### Enter and React performance · 500e1ca

The CPU comparison used 18 rounds of 20 local React browsers per build, with eight fill, Enter and read operations per browser. A separate 24-pair comparison verified each resulting ordered list. The warm test used 729 saved tasks in three rotated rounds. All builds used the same allocator settings within each comparison.

| Measurement | d6d22ae | 500e1ca |
| --- | ---: | ---: |
| Median CPU ms per edit | 3.044 | 3.073 |
| Mean CPU ms per edit | 3.064 | 3.090 |
| Editing, % of one core | 32.605 | 33.732 |
| Loading, % of one core | 32.219 | 31.782 |
| Median edit latency, ms | 7.002 | 6.781 |
| p95 edit latency, ms | 11.573 | 11.946 |
| Median batch load, ms | 63.204 | 63.853 |
| Largest individual React footprint, MiB | 16.766 | 16.641 |
| React load CPU per browser, ms | 19.637 | 19.447 |
| Wall time for eight edits per browser, CPU run, ms | 76.944 | 73.819 |
| Wall time for eight edits per browser, latency run, ms | 63.291 | 65.154 |
| Loaded footprint per browser, MiB | 13.582 | 13.671 |
| Sampled peak per browser, MiB | 14.983 | 15.032 |
| p95 process peak, MiB | 15.969 | 16.032 |
| Median warm read, ms | 2.787 | 2.755 |
| p95 warm read, ms | 10.969 | 10.194 |
| Warm reads per second | 252.289 | 261.618 |
| Median warm RSS, MiB | 17.234 | 17.156 |

On a separate 72-run jQuery control, Crimson completed 72/72 workflows correctly and won 72/72 timing pairs. Median / p95 elapsed times were 37.65 / 151.74 ms versus 87.57 / 199.23 ms for Blood Browser.

### Where edit time goes · 500e1ca

[Per-session CPU, latency and memory](500e1ca-edits.csv) · The CSV separates CPU rounds from latency and memory rounds. Each row is one browser. Round wall times repeat across all 20 browsers in a round. The eight individual time columns are measured in the latency runs only.

One edit fills the input, presses Enter and checks the complete ordered list. The CPU distribution uses the average of eight edits per process. The latency distribution uses individual wall times. At 20 browsers the absolute limits are 1.8 ms for both CPU measures and less than 10 ms for both latency measures. Utilization is process CPU time divided by wall time per browser. It can rise when a batch finishes sooner.

A separate 96-edit trace attributed 90.9% of measured action CPU to Enter, 8.2% to filling the field and 0.9% to reading labels. Enter includes the app’s JavaScript and its DOM work. The six one-browser rounds measured 2.066 ms median CPU per edit. The release decision uses 20 simultaneous browsers.

We repeated the 18 CPU rounds with the opposite starting order and repeated the 24 latency and memory pairs. Each build verified another 2,880 edits in the CPU test and 3,840 in the latency test. The gate still uses the first complete run.

| Repeat | `d6d22ae` | `500e1ca` |
| --- | ---: | ---: |
| Median / mean CPU per edit, ms | 2.978 / 2.993 | 2.948 / 2.970 |
| Median / p95 edit latency, ms | 6.794 / 12.240 | 6.566 / 12.868 |
| Largest process footprint, MiB | 16.766 | 16.985 |


### CPU by action with 20 browsers · 500e1ca

We ran another 12 rounds per build, reversing the build order each round. Each round ran 20 processes and validated the full ordered list after each of eight edits, for 1,920 edits per build. The driver sampled the browser process CPU immediately before and after each command. These means measure work inside the calls. Extra sampling can change scheduling, so the release calculation still uses whole batches.

| Build | Fill, ms | Enter, ms | Read, ms | Sum, ms | Enter share |
| --- | ---: | ---: | ---: | ---: | ---: |
| d6d22ae | 0.365 | 2.665 | 0.040 | 3.071 | 86.8% |
| 500e1ca | 0.359 | 2.592 | 0.039 | 2.990 | 86.7% |

[Download the 3,840 action samples](500e1ca-actions.csv). The browser number records first-observed order within each round. It is independent of the session number in the gate data.

Enter used less CPU on the candidate in 9 of the 12 paired rounds. Here is the mean by position across 240 browsers per build at each list length.

| Enter CPU ms | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| d6d22ae | 3.65 | 2.82 | 2.56 | 2.48 | 2.42 | 2.38 | 2.45 | 2.55 |
| 500e1ca | 3.45 | 2.72 | 2.53 | 2.48 | 2.38 | 2.42 | 2.39 | 2.36 |

At the observed fill and read costs, a 1.8 ms mean budget leaves **1.402 ms for Enter** before any work between calls. That would require approximately 46% less CPU in Enter alone if the other two actions stay unchanged.

### How consistent was the CPU result? · 500e1ca

Mean CPU per edit fell in **three of six comparisons**. Each line covers two consecutive groups of six rounds, with 20 browsers per round and eight verified edits per browser. That gives 960 edits per build on each line. The repeat reverses which build ran first. Browsers in the same round share system load, so the individual samples are correlated. A negative change means lower CPU on the candidate.

| Group | First build | d6d22ae, ms | 500e1ca, ms | Change, ms |
| --- | --- | ---: | ---: | ---: |
| Scored 1 | 500e1ca | 3.027 | 2.997 | -0.030 |
| Scored 2 | d6d22ae | 3.118 | 3.137 | +0.019 |
| Scored 3 | 500e1ca | 3.049 | 3.137 | +0.088 |
| Repeat 1 | d6d22ae | 3.021 | 2.959 | -0.062 |
| Repeat 2 | 500e1ca | 2.989 | 2.899 | -0.090 |
| Repeat 3 | d6d22ae | 2.970 | 3.052 | +0.082 |

Each build ran 360 sessions in the scored CPU test and 360 more in the repeat. Across all 1,440 sessions, none averaged less than 1.8 ms of CPU per edit over eight edits.

Across both runs, each build completed 5,760 verified edits in the CPU tests. Their means were 3.0288 ms on `d6d22ae` and 3.0300 ms on `500e1ca`. The order reversed between runs. The data do not show a consistent CPU improvement. Median latency fell in both latency runs, while p95 increased in both. The repeat also recorded 24.61% of a core per browser during editing and 25.55% during loading. These percentages depend on the elapsed time of the batch.

### JavaScript execution checks · 500e1ca

The compiler can now keep a function’s locals on the stack when a nested callback cannot read or write them. It checks the callback before linking. Captured names, nested functions, direct eval and dynamic scopes keep the ordinary environment. The regular expression cache still holds 16 results per pattern. Different input IDs that share the same low bits can now coexist.

Both builds matched Node on 192 closure and scope probes, 576 comparison cases and 18 array-cycle cases. The closure checks exercise retained callbacks, reentry, arguments and eval. The HTML scanner also takes a shorter path for lowercase ASCII names and six frequent named references. Both builds matched Python’s HTML5 entity table and attribute boundary expectations in 2,291 cases. These are focused correctness checks, separate from the 1,000 scored tasks.

In a separate instrumented run, eight React edits took the count of frequently used dynamic variable instructions from 119,684 to 104,876 (−12.4%). The counter tracks loads, stores, hoisted definitions and combined property reads by function and name, omitting counters below five. A replay of 2,224 regex tests with the page-load cache state predicted 68 cache misses, down from 450. The counters measure work in two specific paths. End-to-end CPU includes the cost of finding and maintaining cache entries.

### Browser count and idle time · 500e1ca

The machine was running on battery with Low Power Mode enabled at the start of validation. In a separate test we rotated four conditions over 12 rounds each. The pause happened before the edit timer started. The gate always uses 20 browsers with the pause.

| Browsers | After load | Verified edits | Median CPU ms/edit | Mean CPU ms/edit |
| ---: | --- | ---: | ---: | ---: |
| 1 | No added pause | 96 | 1.958 | 2.003 |
| 1 | 500 ms | 96 | 2.451 | 2.465 |
| 20 | No added pause | 1,920 | 2.712 | 2.747 |
| 20 | 500 ms | 1,920 | 2.942 | 2.970 |

### Memory by local JavaScript workload · 500e1ca

These are process-tree RSS snapshots after each workflow, taken before closing the client. Median and maximum are in MiB. The count in parentheses shows how many Blood Browser snapshots were available. The 300 app tasks are already included in the 1,000-task score. These samples measure memory after interaction and can miss earlier peaks.

| App | Crimson passed | Crimson below 64 MiB | Crimson median / max | Blood Browser median / max (count) |
| --- | ---: | ---: | ---: | ---: |
| backbone | 12/12 | 12/12 | 14.35 / 14.73 | 217.86 / 225.52 (12) |
| htmx-inventory | 60/60 | 60/60 | 9.37 / 9.67 | 207.22 / 211.56 (60) |
| javascript-es5 | 12/12 | 12/12 | 8.04 / 8.27 | 214.06 / 224.55 (12) |
| javascript-es6 | 12/12 | 12/12 | 7.54 / 8.03 | 214.95 / 217.61 (12) |
| jquery | 12/12 | 12/12 | 17.41 / 17.92 | 219.85 / 228.19 (12) |
| playwright | 12/12 | 12/12 | 18.51 / 19.48 | 219.99 / 226.73 (12) |
| preact | 12/12 | 12/12 | 8.56 / 8.84 | 215.05 / 220.16 (12) |
| react | 12/12 | 12/12 | 14.16 / 14.44 | 217.85 / 223.56 (12) |
| react-redux | 12/12 | 12/12 | 14.53 / 14.98 | 216.09 / 224.72 (12) |
| simple-datatables | 60/60 | 60/60 | 15.31 / 16.05 | 209.11 / 214.06 (60) |
| svelte | 12/12 | 12/12 | 11.66 / 14.88 | 216.53 / 222.30 (12) |
| vue | 12/12 | 12/12 | 18.52 / 19.94 | 215.54 / 223.27 (12) |
| vue-catalog | 60/60 | 60/60 | 16.59 / 17.97 | 209.20 / 214.30 (60) |
| All app tasks | 300/300 | 300/300 | 14.90 / 19.94 | 210.79 / 228.19 (300) |

### Hydrogen storefront · 500e1ca

Crimson matched 40/40 first attempts on four live public routes. Of those matches, 40 carried a pending-work signal. We checked initialization, route, normalized text, headings, title, link destinations and applicable price or policy fields. No cart changes or purchases were attempted.

| Route | Matches | Crimson cold ms | Chromium cold ms | Crimson RSS MiB | Chromium RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home | 10/10 | 1,612.54 | 409.83 | 52.26 | 318.46 |
| Products | 10/10 | 1,573.59 | 390.38 | 49.89 | 315.17 |
| Snowboard | 10/10 | 1,716.67 | 393.15 | 54.46 | 323.06 |
| Privacy policy | 10/10 | 1,571.12 | 388.92 | 51.20 | 304.74 |

Boot and route checks passed on 40/40 attempts. Crimson reported errors on 0 attempts. Recorded cold times exceeded five seconds on 0 attempts and reached 2,005 ms. Times and RSS are medians over usable responses. RSS snapshots cover the browser process tree after the read. Across the 40 Crimson snapshots, 40 fell below 64 MiB, with the largest at 58.03 MiB. Snapshots cannot establish the maximum during execution. Chromium used DOMContentLoaded. Crimson checked application initialization and the requested route.

### Offline JavaScript memory and speed · 500e1ca

A separate loopback server replayed three saved captures of each of the four routes with local modules. Each capture ran twice per build with reversed order. The builds returned identical field values, sorted destinations and warning lists in 24/24 pairs after initialization and route checks. Only 0 pairs matched without warnings. External styles were unavailable in this local replay. The live Chromium check above supplies the external reference.

| Browser | Returned | CSS warnings | Pending | Peak RSS below 64 MiB | Highest RSS MiB | CPU ms | Cold ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| d6d22ae | 24/24 | 24 | 24 | 24/24 | 34.61 | 57.59 / 63.16 | 64.19 / 70.49 |
| 500e1ca | 24/24 | 24 | 24 | 24/24 | 37.64 | 57.49 / 66.37 | 64.09 / 83.40 |

RSS is the high-water mark from macOS wait4 at process exit. Median / p95 CPU includes browser startup and teardown. Cold elapsed time runs from process creation through reading links. Timing compares pairs with identical outputs and warnings, including provisional results. These local replays omit public DNS, TLS and network delays.

### Release decision · 500e1ca

[Machine-readable gate](500e1ca-gate.json) · [Previous gate](d6d22ae-gate.json)

Of the 15 previous failures, 4 cleared and 11 persisted. This run added 5 failures. Each regression check compares against the previous binary measured again under the same conditions. Comparing those checks across runs can reflect timing noise.

| Status | Checks |
| --- | --- |
| Cleared | `edit_p50_ms regression`, `reads_per_second regression`, `warm_p95_ms regression`, `warm_rss_mib regression` |
| Still failing | `edit_cpu_ms`, `edit_cpu_ms regression`, `edit_cpu_pct`, `edit_p95_ms`, `live`, `load_cpu_pct`, `loaded_mib regression`, `mean_edit_cpu_ms`, `mean_edit_cpu_ms regression`, `peak_p95_mib regression`, `sampled_peak_mib regression` |
| Newly failing | `batch_edit_ms regression`, `batch_load_ms regression`, `cpu_batch_load_ms regression`, `edit_p95_ms regression`, `peak_p50_mib regression` |

The package gate recorded 16 failed checks. The live memory target is tracked separately.

- `live: live exact coverage below 599/600 or misreported`
- `edit_cpu_pct 33.7321 must be <= 18`
- `load_cpu_pct 31.782 must be <= 20`
- `edit_cpu_ms 3.07336 must be <= 1.8`
- `mean_edit_cpu_ms 3.09011 must be <= 1.8`
- `edit_p95_ms 11.946 must be < 10`
- `edit_cpu_ms regressed from 3.04424 to 3.07336`
- `mean_edit_cpu_ms regressed from 3.06445 to 3.09011`
- `cpu_batch_load_ms regressed from 61.5495 to 62.049`
- `edit_p95_ms regressed from 11.573 to 11.946`
- `batch_load_ms regressed from 63.2045 to 63.8525`
- `batch_edit_ms regressed from 63.291 to 65.154`
- `loaded_mib regressed from 13.5824 to 13.6711`
- `sampled_peak_mib regressed from 14.9832 to 15.0321`
- `peak_p50_mib regressed from 14.9301 to 14.9926`
- `peak_p95_mib regressed from 15.9692 to 16.0317`

- Candidate SHA-256 `7cb0c0a7c894deeb15ebbe4d0ccc6790ea3dd4788972f67eb28b30b784af70b0`
- Control SHA-256 `ed1df93001d4604b386e3a396b0c2831c2c1a8408125f8ab66d6d8e8a1f4b558`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## January 1, 2027 · Crimson Agent d6d22ae

**Crimson 956/1,000 · Blood Browser 904/1,000 · Package gate blocked.** [Task ledger](d6d22ae-results.csv) · [Candidate d6d22ae](https://github.com/nyfeblade/crimson-agent/commit/d6d22aefe899cf384cff56eb09549b4ad3751616) · [Control c002b9a](https://github.com/nyfeblade/crimson-agent/commit/c002b9aabeb03f42c5c97f4c0f579220d4142356) · [Release rules](RELEASE-GATE.md)

Measured on Apple M1 Pro, macOS 27.2.1, with Blood Browser 0.1.12, Playwright 1.66.1 and Chromium 161.0.8219.4. The candidate is 7,218,166 bytes. The sessions use disposable local identities. The tests exclude agent inference and real accounts.

### Head-to-head benchmark · d6d22ae

The frozen suite has 600 public HTTPS reads without scripts across 378 URLs on 61 hosts, 300 local application workflows and 100 local authenticated sessions. It accepts either complete normalized reference. Sessions also require the expected server-side sequence. These recurring development examples cannot establish accuracy on unseen sites.

| Workload | Crimson | Blood Browser | Both | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| HTTPS | 556/600 | 505/600 | 505 | 142.01 / 364.66 | 446.28 / 714.61 |
| Local apps | 300/300 | 299/300 | 299 | 23.50 / 124.88 | 87.97 / 189.99 |
| Local sessions | 100/100 | 100/100 | 100 | 3.19 / 4.17 | 10.58 / 72.34 |
| Saved HTML, separate | 600/600 | 560/600 | 560 | 8.19 / 18.34 | 11.88 / 32.69 |

Crimson finished first on 896/904 shared passes. Blood Browser finished first on 8. Timings are median / p95 among shared passes. Cold HTTPS includes startup, transfer, source serialization for offline checks and exit. The local clock runs from after MCP initialization through the final read. Verification follows. Saved HTML is unscored.

| Reference | Crimson | Blood Browser |
| --- | ---: | ---: |
| Either complete answer | 956/1,000 | 904/1,000 |
| DOM | 956/1,000 | 762/1,000 |
| Visible text | 803/1,000 | 902/1,000 |

Chromium matched 598/600 DOM answers on Crimson’s actual response bodies. The original scores stand. Independent transfers succeeded on 378/378 URLs with median / p95 of 111.49 / 414.05 ms. On identical transferred HTML, the candidate agreed with the control on 600/600 answers. It agreed with the archived control on 400/400 local workflows.

### What changed on the live web · d6d22ae

The [previous public run](c002b9a-results.csv) scored 957 for Crimson. Two answers now differ from the fixed expected answer and one matches again. All three response bodies changed. In both runs Crimson matched Chromium on those exact bytes. The table gives the first 12 characters of each digest so readers can distinguish a changed document from a changed answer.

| Task | Fixed reference | Response body | Shared DOM answer |
| --- | --- | --- | --- |
| `24db4d917c5b-crossrefs` | mismatch → ok | `459ba92161c9` → `ccb64f76a47f` | `75cc3d718da1` → `e127c1aa50a6` |
| `66f8a8dc8769-crossrefs` | ok → mismatch | `7b99c2d6ee64` → `52c0c4b48a67` | `8a12e469a5f2` → `1221c4858c12` |
| `c62048d746e1-navigation` | ok → mismatch | `c00b59a25ff6` → `e804f64cec80` | `859a5a90ce49` → `65ed178c4d48` |

Of the 44 Crimson misses against frozen public answers, 42 agreed with Chromium on the HTML received during this run. Neither Crimson nor Chromium found the other two selectors. The IDs used for those tables disappeared. As a diagnostic, we used the frozen captions and first header rows with `tableCaption` and `tableHeaders`. Each identified one table. All 8 and 15 rows respectively matched Chromium. Neither diagnostic counts as a pass. The package requires 599/600 exact comparisons, and the test still uses the two original IDs.

[Read the same-response comparison](d6d22ae-current.csv). We replayed Crimson’s 600 HTTPS responses over loopback to both engines, alternating the order, with scripts and external styles disabled. The table compares normalized visible answers. Chromium supplied the reference on each current response.

| Reference | Crimson with `visible` | Blood Browser |
| --- | ---: | ---: |
| Current HTML | 598 | 556 |
| Original visible answer | 556 | 517 |

Crimson flagged missing styles on 595 replies. Matching static HTML says little about how the page would look with downloaded assets, user state and JavaScript. Only the live run above contributes to the original score.

### Visible text on identical inputs · d6d22ae

[Compare the 1,000 answers and refusals](d6d22ae-visible.csv). For this independent replay we served the same 378 saved documents and repeated the same 400 workflows. Each Crimson build used `visible: true` on the final read. Blood Browser used the same extraction path as in the original run. The strict columns add `requireSettled: true`. The previous strict column comes from the [previous run](c002b9a-visible.csv) against the same pinned references. The other visible results are fresh.

| Workload | Tasks | Previous visible | New visible | Blood Browser | Previous strict | New strict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Saved web pages | 600 | 600 | 600 | 558 | 1 | 1 |
| App workflows | 300 | 300 | 300 | 300 | 300 | 300 |
| Synthetic sessions | 100 | 100 | 100 | 100 | 100 | 100 |
| Total | 1,000 | 1,000 | 1,000 | 958 | 401 | 401 |

Strict mode returned 401 answers, all of which matched the references. The previous build answered the same tasks. Among the 156 tasks where DOM and visible answers differed, Crimson matched 156 visible answers, Blood Browser matched 145 and strict Crimson returned 84.

**The main gap is still public web coverage.** The HTML archive omits linked CSS. Strict reads withheld 478 results for unavailable styles and 121 for hidden targets, including 58 metadata queries. Only one of 600 web requests yielded a strict result. In non-strict visible mode, 595 replies carried a warning and 405 matched without a warning, pending work or an empty flag. All 1,000 projections reported `verified: false`. A match here is an external test result.

| Visible replay | Crimson faster / shared matches | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: |
| Saved web pages | 542/558 | 9.67 / 21.36 | 13.76 / 36.61 |
| App workflows | 300/300 | 24.39 / 124.55 | 89.85 / 188.97 |
| Synthetic sessions | 100/100 | 3.18 / 4.54 | 10.59 / 72.20 |

Crimson finished first on 942/958 shared matches. Times are median / p95. Saved reads include startup and loopback transport. Local workflows start after MCP initialization. The extra strict pass only checks correctness.

### Recalculate visible matches · d6d22ae

Run from the repository root. The first row compares exact visible answers on the saved inputs. The second compares both engines against Chromium on the latest public responses. The third counts saved-input Crimson matches without a stylesheet warning, pending work or an empty flag. The last row gives strict answers returned, matches and refusals.

```sh
python3 - <<'PY'
import csv
from pathlib import Path

def rows(suffix):
    with Path(f"docs/d6d22ae-{suffix}.csv").open() as file:
        return list(csv.DictReader(file))

saved, current = rows("visible"), rows("current")
for data, keys in [(saved, ("candidate_visible_match", "blood_visible_match")),
                   (current, ("crimson_current_match", "blood_current_match"))]:
    print(len(data), *(sum(int(r[k]) for r in data) for k in keys))
print(sum(r["candidate_visible_match"] == "1" and not r["candidate_warning"]
          and r["candidate_pending"] == r["candidate_empty"] == "0" for r in saved))
print(sum(int(r['strict_result_present']) for r in saved),
      sum(int(r['strict_visible_match']) for r in saved),
      sum(bool(r['strict_refusal']) for r in saved))
PY
```

Both builds matched 100 and withheld 18 of 118 CSS cases, with zero wrong answers. The separate readiness check returned eight correct answers and 56 refusals on each of two transports. In eight style-dependent startup cases the candidate matched all eight after `inspect` and five after lazy `open`, withholding three when styles were still unavailable.

### Enter and React performance · d6d22ae

The CPU comparison used 18 rounds of 20 local React browsers per build, with eight fill, Enter and read operations per browser. A separate 24-pair comparison verified each resulting ordered list. The warm test used 729 saved tasks in three rotated rounds. All builds used the same allocator settings within each comparison.

| Measurement | c002b9a | d6d22ae |
| --- | ---: | ---: |
| Median CPU ms per edit | 3.041 | 3.113 |
| Mean CPU ms per edit | 3.055 | 3.137 |
| Editing, % of one core | 28.531 | 29.274 |
| Loading, % of one core | 28.313 | 29.875 |
| Median edit latency, ms | 8.724 | 8.822 |
| p95 edit latency, ms | 19.688 | 15.770 |
| Median batch load, ms | 75.307 | 71.159 |
| Largest individual React footprint, MiB | 16.766 | 16.579 |
| React load CPU per browser, ms | 20.405 | 20.399 |
| Wall time for eight edits per browser, CPU run, ms | 86.334 | 84.756 |
| Wall time for eight edits per browser, latency run, ms | 82.381 | 79.950 |
| Loaded footprint per browser, MiB | 13.570 | 13.607 |
| Sampled peak per browser, MiB | 14.973 | 15.034 |
| p95 process peak, MiB | 15.985 | 16.000 |
| Median warm read, ms | 3.080 | 3.077 |
| p95 warm read, ms | 11.546 | 11.557 |
| Warm reads per second | 232.983 | 231.585 |
| Median warm RSS, MiB | 17.109 | 17.266 |

On a separate 72-run jQuery control, Crimson completed 72/72 workflows correctly and won 72/72 timing pairs. Median / p95 elapsed times were 40.69 / 150.26 ms versus 98.26 / 203.17 ms for Blood Browser.

### Where edit time goes · d6d22ae

[Per-session CPU, latency and memory](d6d22ae-edits.csv) · The CSV separates CPU rounds from latency and memory rounds. Each row is one browser. Round wall times repeat across all 20 browsers in a round. The eight individual time columns are measured in the latency runs only.

One edit fills the input, presses Enter and checks the complete ordered list. The CPU distribution uses the average of eight edits per process. The latency distribution uses individual wall times. At 20 browsers the absolute limits are 1.8 ms for both CPU measures and less than 10 ms for both latency measures. Utilization is process CPU time divided by wall time per browser. It can rise when a batch finishes sooner.

A separate 96-edit trace attributed 90.5% of measured action CPU to Enter, 8.4% to filling the field and 1.1% to reading labels. Enter includes the app’s JavaScript and its DOM work. The six one-browser rounds measured 2.321 ms median CPU per edit. The release decision uses 20 simultaneous browsers.

We repeated the 18 CPU rounds with the opposite starting order and repeated the 24 latency and memory pairs. Each build verified another 2,880 edits in the CPU test and 3,840 in the latency test. The gate still uses the first complete run.

| Repeat | `c002b9a` | `d6d22ae` |
| --- | ---: | ---: |
| Median / mean CPU per edit, ms | 3.076 / 3.099 | 3.022 / 3.028 |
| Median / p95 edit latency, ms | 8.142 / 15.374 | 8.128 / 21.978 |
| Largest process footprint, MiB | 16.516 | 17.172 |


Both batch wall times improved, clearing the two previous batch regressions. Individual CPU per edit rose in the scored run. The p95 latency ordering changed in the repeat, from 19.69 → 15.77 ms initially to 15.37 → 21.98 ms on repeat. Both candidate results missed the 10 ms p95 goal. Across the two latency runs the largest individual candidate footprint was 17.17 MiB.

### CPU by action with 20 browsers · d6d22ae

We ran another 12 rounds per build, reversing the build order each round. Each round ran 20 processes and validated the full ordered list after each of eight edits, for 1,920 edits per build. The driver sampled the browser process CPU immediately before and after each command. These means measure work inside the calls. Extra sampling can change scheduling, so the release calculation still uses whole batches.

| Build | Fill, ms | Enter, ms | Read, ms | Sum, ms | Enter share |
| --- | ---: | ---: | ---: | ---: | ---: |
| c002b9a | 0.352 | 2.663 | 0.039 | 3.054 | 87.2% |
| d6d22ae | 0.357 | 2.702 | 0.040 | 3.099 | 87.2% |

[Download the 3,840 action samples](d6d22ae-actions.csv). The browser number records first-observed order within each round. It is independent of the session number in the gate data.

Enter used less CPU on the candidate in 4 of the 12 paired rounds. Here is the mean by position across 240 browsers per build at each list length.

| Enter CPU ms | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| c002b9a | 3.20 | 2.65 | 2.53 | 2.52 | 2.50 | 2.53 | 2.60 | 2.75 |
| d6d22ae | 3.31 | 2.65 | 2.56 | 2.54 | 2.53 | 2.59 | 2.63 | 2.81 |

At the observed fill and read costs, a 1.8 ms mean budget leaves **1.403 ms for Enter** before any work between calls. That would require approximately 48% less CPU in Enter alone if the other two actions stay unchanged.

From the repository root, calculate the mean costs and the share of CPU spent on Enter. Each row represents one verified edit.

```sh
python3 - <<'PYTHON'
import csv
from statistics import mean

with open("docs/d6d22ae-actions.csv") as stream:
    rows = list(csv.DictReader(stream))
for commit in ("c002b9a", "d6d22ae"):
    edits = [r for r in rows if r["commit"] == commit]
    assert len(edits) == 12 * 20 * 8
    costs = [mean(float(r[k + "_cpu_ms"]) for r in edits)
             for k in ("fill", "enter", "extract")]
    print(commit, *(round(n, 3) for n in costs), f"{costs[1]/sum(costs):.1%}")
PYTHON
```

### What a single Enter callback costs · d6d22ae

When a listener changes only a bound input’s value, Crimson updates the live field and invalidates geometry without rebuilding the DOM registry. Unbound writes and structural edits take the full update path. [Input tests](https://github.com/nyfeblade/crimson-agent/blob/d6d22aefe899cf384cff56eb09549b4ad3751616/tests/enter.py) cover attribute and value differences, replacement nodes, and shadow updates.

For this diagnostic, each process opened a synthetic form with an input and a list of the stated size. The keydown handler toggled the value between two strings. Each session issued 120 Enter commands after setup. The table shows the median of six session means in CPU ms per press, alternating which binary ran first. This test measures the cost of that single handler. React also changes the list, so the shortcut cannot eliminate the cost of that update.

| List rows | c002b9a | d6d22ae | Change |
| ---: | ---: | ---: | ---: |
| 0 | 0.0140 | 0.0098 | -30.0% |
| 20 | 0.0269 | 0.0108 | -59.9% |
| 100 | 0.0727 | 0.0143 | -80.3% |
| 250 | 0.1239 | 0.0201 | -83.8% |

The engine also uses the existing property index when installing built-ins. JavaScript array conversions now use the current `join` and stop on active cycles. Across 24 operand expressions paired in both orders, the number of comparison cases matching Node improved from 510/576 to 576/576. In 18 additional array-cycle probes, matches rose from 7 to 18. These are focused checks outside the 1,000-task benchmark.

### Browser count and idle time · d6d22ae

The machine was running on battery with Low Power Mode enabled at the start of validation. In a separate test we rotated four conditions over 12 rounds each. The pause happened before the edit timer started. The gate always uses 20 browsers with the pause.

| Browsers | After load | Verified edits | Median CPU ms/edit | Mean CPU ms/edit |
| ---: | --- | ---: | ---: | ---: |
| 1 | No added pause | 96 | 2.264 | 2.241 |
| 1 | 500 ms | 96 | 2.396 | 2.438 |
| 20 | No added pause | 1,920 | 2.887 | 2.900 |
| 20 | 500 ms | 1,920 | 3.031 | 3.053 |

### Memory by local JavaScript workload · d6d22ae

These are process-tree RSS snapshots after each workflow, taken before closing the client. Median and maximum are in MiB. The count in parentheses shows how many Blood Browser snapshots were available. The 300 app tasks are already included in the 1,000-task score. These samples measure memory after interaction and can miss earlier peaks.

| App | Crimson passed | Crimson below 64 MiB | Crimson median / max | Blood Browser median / max (count) |
| --- | ---: | ---: | ---: | ---: |
| backbone | 12/12 | 12/12 | 14.21 / 14.84 | 218.03 / 224.70 (12) |
| htmx-inventory | 60/60 | 60/60 | 9.50 / 9.95 | 206.55 / 211.25 (60) |
| javascript-es5 | 12/12 | 12/12 | 8.09 / 8.33 | 214.36 / 221.52 (12) |
| javascript-es6 | 12/12 | 12/12 | 7.62 / 8.03 | 211.98 / 222.03 (12) |
| jquery | 12/12 | 12/12 | 17.41 / 18.36 | 219.77 / 233.06 (12) |
| playwright | 12/12 | 12/12 | 18.76 / 20.08 | 220.40 / 226.91 (12) |
| preact | 12/12 | 12/12 | 8.51 / 9.02 | 215.76 / 219.75 (12) |
| react | 12/12 | 12/12 | 14.30 / 14.41 | 217.48 / 223.11 (12) |
| react-redux | 12/12 | 12/12 | 14.69 / 15.02 | 222.12 / 225.03 (12) |
| simple-datatables | 60/60 | 60/60 | 15.37 / 16.12 | 209.48 / 213.47 (60) |
| svelte | 12/12 | 12/12 | 11.88 / 14.89 | 215.59 / 222.91 (12) |
| vue | 12/12 | 12/12 | 19.25 / 19.91 | 216.36 / 222.27 (12) |
| vue-catalog | 60/60 | 60/60 | 16.67 / 17.92 | 208.16 / 212.73 (60) |
| All app tasks | 300/300 | 300/300 | 15.09 / 20.08 | 209.91 / 233.06 (300) |

### Hydrogen storefront · d6d22ae

Crimson matched 39/40 first attempts on four live public routes. Of those matches, 39 carried a pending-work signal. We checked initialization, route, normalized text, headings, title, link destinations and applicable price or policy fields. No cart changes or purchases were attempted.

| Route | Matches | Crimson cold ms | Chromium cold ms | Crimson RSS MiB | Chromium RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home | 10/10 | 1,684.34 | 408.62 | 50.79 | 310.09 |
| Products | 9/10 | 1,540.48 | 429.14 | 51.63 | 313.49 |
| Snowboard | 10/10 | 1,660.22 | 433.18 | 55.03 | 314.17 |
| Privacy policy | 10/10 | 1,559.60 | 419.99 | 52.09 | 299.12 |

Round 8 of `/products` failed with `No response or timeout` before any field results were recorded. We counted it as a miss with no retry. Three completed loads took over five seconds. The longest took 13.26 seconds. These end-to-end timings cannot isolate the cause of the timeout.

Times and RSS are medians over usable responses. RSS snapshots cover the browser process tree after the read. Across the 39 Crimson snapshots, 39 fell below 64 MiB, with the largest at 57.00 MiB. Snapshots cannot establish the maximum during execution. Chromium used DOMContentLoaded. Crimson checked application initialization and the requested route.

### Offline JavaScript memory and speed · d6d22ae

A separate loopback server replayed three saved captures of each of the four routes with local modules. Each capture ran twice per build with reversed order. The builds returned identical field values, sorted destinations and warning lists in 24/24 pairs after initialization and route checks. Only 0 pairs matched without warnings. External styles were unavailable in this local replay. The live Chromium check above supplies the external reference.

| Browser | Returned | CSS warnings | Pending | Peak RSS below 64 MiB | Highest RSS MiB | CPU ms | Cold ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| c002b9a | 24/24 | 24 | 24 | 24/24 | 35.12 | 57.83 / 63.20 | 64.69 / 70.07 |
| d6d22ae | 24/24 | 24 | 24 | 24/24 | 35.62 | 57.34 / 62.58 | 64.30 / 68.93 |

RSS is the high-water mark from macOS wait4 at process exit. Median / p95 CPU includes browser startup and teardown. Cold elapsed time runs from process creation through reading links. Timing compares pairs with identical outputs and warnings, including provisional results. These local replays omit public DNS, TLS and network delays.

### Release decision · d6d22ae

[Machine-readable gate](d6d22ae-gate.json) · [Previous gate](c002b9a-gate.json)

Of the 11 previous failures, 2 cleared and 9 persisted. This run added 6 failures. Each regression check compares against the previous binary measured again under the same conditions. Comparing those checks across runs can reflect timing noise.

| Status | Checks |
| --- | --- |
| Cleared | `batch_edit_ms regression`, `cpu_batch_edit_ms regression` |
| Still failing | `edit_cpu_ms`, `edit_cpu_ms regression`, `edit_cpu_pct`, `edit_p50_ms regression`, `live`, `load_cpu_pct`, `mean_edit_cpu_ms`, `mean_edit_cpu_ms regression`, `warm_rss_mib regression` |
| Newly failing | `edit_p95_ms`, `loaded_mib regression`, `peak_p95_mib regression`, `reads_per_second regression`, `sampled_peak_mib regression`, `warm_p95_ms regression` |

The package gate recorded 15 failed checks. The live memory target is tracked separately.

- `live: live exact coverage below 599/600 or misreported`
- `edit_cpu_pct 29.2745 must be <= 18`
- `load_cpu_pct 29.875 must be <= 20`
- `edit_cpu_ms 3.11321 must be <= 1.8`
- `mean_edit_cpu_ms 3.13743 must be <= 1.8`
- `edit_p95_ms 15.77 must be < 10`
- `warm_p95_ms regressed from 11.5461 to 11.5567`
- `warm_rss_mib regressed from 17.1094 to 17.2656`
- `reads_per_second regressed from 232.983 to 231.585`
- `edit_cpu_ms regressed from 3.04078 to 3.11321`
- `mean_edit_cpu_ms regressed from 3.05497 to 3.13743`
- `edit_p50_ms regressed from 8.724 to 8.8225`
- `loaded_mib regressed from 13.5703 to 13.6071`
- `sampled_peak_mib regressed from 14.9735 to 15.0336`
- `peak_p95_mib regressed from 15.9848 to 16.0004`

- Candidate SHA-256 `ed1df93001d4604b386e3a396b0c2831c2c1a8408125f8ab66d6d8e8a1f4b558`
- Control SHA-256 `93c919df72bccc5f63eb7a21c023ca2b0a5a016a193338a504a615e88a772378`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## January 1, 2027 · Crimson Agent c002b9a

**Crimson 957/1,000 · Blood Browser 906/1,000 · Package gate blocked.** [Task ledger](c002b9a-results.csv) · [Candidate c002b9a](https://github.com/nyfeblade/crimson-agent/commit/c002b9aabeb03f42c5c97f4c0f579220d4142356) · [Control 5a6f273](https://github.com/nyfeblade/crimson-agent/commit/5a6f2736f58481dacb3769055acecb879d5a1e87) · [Release rules](RELEASE-GATE.md)

Measured on Apple M1 Pro, macOS 27.2.1, with Blood Browser 0.1.12, Playwright 1.66.1 and Chromium 161.0.8219.4. The candidate is 7,201,654 bytes. The sessions use disposable local identities. The tests exclude agent inference and real accounts.

### Head-to-head benchmark · c002b9a

The frozen suite has 600 public HTTPS reads without scripts across 378 URLs on 61 hosts, 300 local application workflows and 100 local authenticated sessions. It accepts either complete normalized reference. Sessions also require the expected server-side sequence. These recurring development examples cannot establish accuracy on unseen sites.

| Workload | Crimson | Blood Browser | Both | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| HTTPS | 557/600 | 507/600 | 507 | 137.30 / 317.62 | 375.61 / 632.87 |
| Local apps | 300/300 | 299/300 | 299 | 19.56 / 120.85 | 75.15 / 180.71 |
| Local sessions | 100/100 | 100/100 | 100 | 2.60 / 3.38 | 8.49 / 61.24 |
| Saved HTML, separate | 600/600 | 560/600 | 560 | 6.73 / 15.45 | 9.80 / 28.27 |

Crimson finished first on 903/906 shared passes. Blood Browser finished first on 3. Timings are median / p95 among shared passes. Cold HTTPS includes startup, transfer, source serialization for offline checks and exit. The local clock runs from after MCP initialization through the final read. Verification follows. Saved HTML is unscored.

| Reference | Crimson | Blood Browser |
| --- | ---: | ---: |
| Either complete answer | 957/1,000 | 906/1,000 |
| DOM | 957/1,000 | 764/1,000 |
| Visible text | 804/1,000 | 904/1,000 |

Chromium matched 598/600 DOM answers on Crimson’s actual response bodies. The original scores stand. Independent transfers succeeded on 378/378 URLs with median / p95 of 124.09 / 438.34 ms. On identical transferred HTML, the candidate agreed with the control on 600/600 answers. It agreed with the archived control on 400/400 local workflows.

### What changed on the live web · c002b9a

Of the 43 Crimson misses against frozen public answers, 41 agreed with Chromium on the HTML received during this run. Neither Crimson nor Chromium found the other two selectors. The IDs used for those tables disappeared. As a diagnostic, we used the frozen captions and first header rows with `tableCaption` and `tableHeaders`. Each identified one table. All 23 rows matched Chromium, eight in the first table and 15 in the second. Neither diagnostic counts as a pass. The package requires 599/600 exact comparisons, and the test still uses the two original IDs.

[Read the same-response comparison](c002b9a-current.csv). We replayed Crimson’s 600 HTTPS responses over loopback to both engines, alternating the order, with scripts and external styles disabled. The table compares normalized visible answers. Chromium supplied the reference on each current response.

| Reference | Crimson with `visible` | Blood Browser |
| --- | ---: | ---: |
| Current HTML | 598 | 556 |
| Original visible answer | 557 | 518 |

Crimson flagged missing styles on 595 replies. Matching static HTML says little about how the page would look with downloaded assets, user state and JavaScript. The diagnostic replay does not change the original score.

### Visible text on identical inputs · c002b9a

[Compare the 1,000 answers and refusals](c002b9a-visible.csv). For this independent replay we served the same 378 saved documents and repeated the same 400 workflows. Each Crimson build used `visible: true` on the final read. Blood Browser used the same extraction path as in the original run. The strict columns add `requireSettled: true`. The previous strict column comes from the [previous run](5a6f273-visible.csv) against the same pinned references. The other visible results are fresh.

| Workload | Tasks | Previous visible | New visible | Blood Browser | Previous strict | New strict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Saved web pages | 600 | 600 | 600 | 558 | 1 | 1 |
| App workflows | 300 | 300 | 300 | 300 | 180 | 300 |
| Synthetic sessions | 100 | 100 | 100 | 100 | 100 | 100 |
| Total | 1,000 | 1,000 | 1,000 | 958 | 281 | 401 |

**Strict answers rose from 281 to 401 without losing a previous match.** All 401 answers matched. The 120 gains came from 12 workflows each in ten TodoMVC implementations. These cases now load the original linked stylesheets during normal interaction. No fixtures were rewritten. Among the 156 tasks where DOM and visible answers differed, Crimson matched 156 visible answers, Blood Browser matched 145 and strict Crimson returned 84.

**The main gap is still public web coverage.** The HTML archive omits linked CSS. Strict reads withheld 478 results for unavailable styles and 121 for hidden targets, including 58 metadata queries. Only one of 600 web requests yielded a strict result. In non-strict visible mode, 595 replies carried a warning and 405 matched without a warning, pending work or an empty flag. All 1,000 projections reported `verified: false`. A match here is an external test result.

| Visible replay | Crimson faster / shared matches | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: |
| Saved web pages | 554/558 | 6.38 / 16.62 | 9.08 / 27.07 |
| App workflows | 300/300 | 18.70 / 122.42 | 70.94 / 177.96 |
| Synthetic sessions | 100/100 | 2.39 / 3.06 | 7.69 / 57.87 |

Crimson finished first on 954/958 shared matches. Times are median / p95. Saved reads include startup and loopback transport. Local workflows start after MCP initialization. The extra strict pass only checks correctness.

### Recalculate visible matches · c002b9a

Run from the repository root. The first row compares exact visible answers on the saved inputs. The second compares both engines against Chromium on the latest public responses. The third counts saved-input Crimson matches without a stylesheet warning, pending work or an empty flag. The last row gives strict answers returned, matches and refusals.

```sh
python3 - <<'PY'
import csv
from pathlib import Path

def rows(suffix):
    with Path(f"docs/c002b9a-{suffix}.csv").open() as file:
        return list(csv.DictReader(file))

saved, current = rows("visible"), rows("current")
for data, keys in [(saved, ("candidate_visible_match", "blood_visible_match")),
                   (current, ("crimson_current_match", "blood_current_match"))]:
    print(len(data), *(sum(int(r[k]) for r in data) for k in keys))
print(sum(r["candidate_visible_match"] == "1" and not r["candidate_warning"]
          and r["candidate_pending"] == r["candidate_empty"] == "0" for r in saved))
print(sum(int(r['strict_result_present']) for r in saved),
      sum(int(r['strict_visible_match']) for r in saved),
      sum(bool(r['strict_refusal']) for r in saved))
PY
```

### Styles at startup · c002b9a

An interactive local app can now load styles from its explicitly approved loopback origin. The loader checks the port, CSP, content type, response, request count and byte budget. It sends no session cookies, ignores response cookies and blocks redirects. Public HTTPS styles still require `--style-origin`. [Usage and limits](https://github.com/nyfeblade/crimson-agent/blob/c002b9aabeb03f42c5c97f4c0f579220d4142356/docs/AGENT-READS.md) · [Regression tests](https://github.com/nyfeblade/crimson-agent/blob/c002b9aabeb03f42c5c97f4c0f579220d4142356/tests/loopback_styles.py).

For a live page whose scripts depend on computed styles, start with `inspect` and the URL. The earlier [trial build](https://github.com/nyfeblade/crimson-agent/commit/eaa38bcc9a1871fc4b2f3d115d56ca53b494f498) returned three wrong answers after a plain `open` and two after `inspect` in the same eight Chromium comparisons using inline or linked CSS, direct or dynamic lookup, and startup or input events. The fixed build matched **8/8** after `inspect`. After a lazy `open`, it matched **5/8** and withheld three because scripts had already consumed a style value. Later downloads cannot reverse JavaScript decisions.

Both builds in the main comparison returned 100 correct answers, 18 explicit refusals and zero wrong answers on the [118 CSS cases](https://github.com/nyfeblade/crimson-agent/blob/c002b9aabeb03f42c5c97f4c0f579220d4142356/tests/visible_text.cjs). On 64 separate readiness checks per transport, both JSONL and MCP answered all eight ready cases correctly and withheld all 56 busy or delayed cases. We also checked 960 JavaScript outputs, 95 keyboard replies, Playwright CDP locators and 1,740 tests with runtime scrubbing enabled.

### Enter and React performance · c002b9a

The CPU comparison used 18 rounds of 20 local React browsers per build, with eight fill, Enter and read operations per browser. A separate 24-pair comparison verified each resulting ordered list. The warm test used 729 saved tasks in three rotated rounds. All builds used the same allocator settings within each comparison.

| Measurement | 5a6f273 | c002b9a |
| --- | ---: | ---: |
| Median CPU ms per edit | 3.148 | 3.168 |
| Mean CPU ms per edit | 3.160 | 3.182 |
| Editing, % of one core | 32.327 | 32.544 |
| Loading, % of one core | 30.186 | 31.765 |
| Median edit latency, ms | 5.732 | 6.113 |
| p95 edit latency, ms | 10.546 | 9.892 |
| Median batch load, ms | 54.965 | 54.043 |
| Largest individual React footprint, MiB | 16.641 | 16.485 |
| Median warm read, ms | 2.351 | 2.254 |
| p95 warm read, ms | 10.121 | 9.010 |
| Warm reads per second | 284.484 | 307.348 |
| Median warm RSS, MiB | 16.547 | 17.109 |

On a separate 72-run jQuery control, Crimson completed 72/72 workflows correctly and won 72/72 timing pairs. Median / p95 elapsed times were 30.69 / 146.01 ms versus 76.15 / 188.89 ms for Blood Browser.

### Where edit time goes · c002b9a

[Per-session CPU, latency and memory](c002b9a-edits.csv) · The CSV separates CPU rounds from latency and memory rounds. Each row is one browser. Round wall times repeat across all 20 browsers in a round. The eight individual time columns are measured in the latency runs only.

One edit fills the input, presses Enter and checks the complete ordered list. The CPU distribution uses the average of eight edits per process. The latency distribution uses individual wall times. At 20 browsers the absolute limits are 1.8 ms for both CPU measures and less than 10 ms for both latency measures. Utilization is process CPU time divided by wall time per browser. It can rise when a batch finishes sooner.

A separate 96-edit trace attributed 91.2% of measured action CPU to Enter, 7.9% to filling the field and 0.9% to reading labels. Enter includes the app’s JavaScript and its DOM work. The six one-browser rounds measured 3.328 ms median CPU per edit. The release decision uses 20 simultaneous browsers.

We repeated the 18 CPU rounds with the opposite starting order and repeated the 24 latency and memory pairs. Each build verified another 2,880 edits in the CPU test and 3,840 in the latency test. The gate still uses the first complete run. The first p95 was under 10 ms and the repeat was above it, so the tail target is not consistent.

| Repeat | `5a6f273` | `c002b9a` |
| --- | ---: | ---: |
| Median / mean CPU per edit, ms | 3.163 / 3.145 | 3.202 / 3.185 |
| Median / p95 edit latency, ms | 6.081 / 10.216 | 5.904 / 10.793 |
| Largest process footprint, MiB | 16.735 | 16.672 |

### Compiler settings and idle time · c002b9a

We compared the standard release build and the profiled build of the same source with the previous profiled binary. Each performed 36 single-browser sessions with immediate edits and 12 rounds of 20 browsers with a 500 ms pause after loading. All 288 and 1,920 ordered edits respectively passed per build. CPU is in ms per edit. The build profile came from synthetic offline pages. Blood reported no stale functions but 1,809 live functions outside that profile.

| Build | One browser, median | 20 browsers, median | 20 browsers, mean |
| --- | ---: | ---: | ---: |
| Previous profiled | 1.564 | 3.122 | 3.039 |
| New standard release | 1.805 | 3.340 | 3.320 |
| New profiled | 1.560 | 3.102 | 3.085 |

The first two columns change both the browser count and the pause. To separate them, a second experiment ran the new profiled binary with the same sampler in all four conditions, rotating order over 12 rounds each. The pause happens before the measured interval. Its duration is excluded from CPU and wall measurements. These diagnostics cannot change the release result.

| Browsers | After load | Verified edits | Median CPU ms/edit | Mean CPU ms/edit |
| ---: | --- | ---: | ---: | ---: |
| 1 | No added pause | 96 | 1.674 | 1.706 |
| 1 | 500 ms | 96 | 3.294 | 3.048 |
| 20 | No added pause | 1,920 | 2.377 | 2.426 |
| 20 | 500 ms | 1,920 | 3.121 | 3.071 |

With one browser, starting immediately took 1.674 ms median CPU per edit. Waiting half a second raised that to 3.294 ms. At 20 browsers the immediate median was already above the target at 2.377 ms, rising to 3.121 ms after the pause. The experiment shows sensitivity to both conditions. It cannot separate CPU frequency, scheduling or cache effects.

### Parser and VM changes · c002b9a

The HTML tokenizer transfers attributes directly to the DOM. A paragraph count avoids repeated full-stack searches when no paragraph is open. DOM synchronization validates cached sibling positions, skips empty frame searches and avoids copying the same text twice. JavaScript uses a shared exception path and keeps the first loop counter in the call frame.

In a synthetic stress test, a warm process read a fixed `main` followed by 12,000 nested `section` elements. Both builds returned the same string on all five repetitions. Median CPU fell from 200.406 to 0.641 ms. This isolates an unusually deep HTML input. Use the 729-task warm measurements above for broader throughput.

### Memory by local JavaScript workload · c002b9a

Across 300 local app workflows, median RSS was 14.84 MiB for Crimson and 204.20 MiB for Blood Browser. The largest Crimson snapshot was 19.92 MiB.

These are process-tree RSS snapshots after each workflow, taken before closing the client. Median and maximum are in MiB. The count in parentheses shows how many Blood Browser snapshots were available. The 300 app tasks are already included in the 1,000-task score. These samples measure memory after interaction and can miss earlier peaks.

| App | Crimson passed | Crimson below 64 MiB | Crimson median / max | Blood Browser median / max (count) |
| --- | ---: | ---: | ---: | ---: |
| backbone | 12/12 | 12/12 | 13.46 / 14.47 | 213.84 / 226.03 (12) |
| htmx-inventory | 60/60 | 60/60 | 9.23 / 9.75 | 200.62 / 211.89 (60) |
| javascript-es5 | 12/12 | 12/12 | 8.00 / 8.11 | 209.87 / 220.62 (12) |
| javascript-es6 | 12/12 | 12/12 | 7.48 / 7.94 | 210.55 / 219.89 (12) |
| jquery | 12/12 | 12/12 | 17.10 / 18.31 | 215.05 / 226.33 (12) |
| playwright | 12/12 | 12/12 | 18.13 / 19.92 | 217.12 / 226.89 (12) |
| preact | 12/12 | 12/12 | 8.53 / 8.97 | 209.84 / 219.58 (12) |
| react | 12/12 | 12/12 | 13.95 / 14.48 | 215.10 / 223.33 (12) |
| react-redux | 12/12 | 12/12 | 14.44 / 14.56 | 214.45 / 221.70 (12) |
| simple-datatables | 60/60 | 60/60 | 14.91 / 16.00 | 202.98 / 211.89 (60) |
| svelte | 12/12 | 12/12 | 11.51 / 13.31 | 211.41 / 222.84 (12) |
| vue | 12/12 | 12/12 | 16.31 / 16.56 | 212.02 / 220.36 (12) |
| vue-catalog | 60/60 | 60/60 | 16.21 / 17.69 | 201.51 / 210.66 (60) |
| All app tasks | 300/300 | 300/300 | 14.84 / 19.92 | 204.20 / 226.89 (300) |

### Hydrogen storefront · c002b9a

Crimson matched 40/40 first attempts on four live public routes. Of those matches, 40 carried a pending-work signal. We checked initialization, route, normalized text, headings, title, link destinations and applicable price or policy fields. No cart changes or purchases were attempted.

| Route | Matches | Crimson cold ms | Chromium cold ms | Crimson RSS MiB | Chromium RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home | 10/10 | 1,537.93 | 447.98 | 50.34 | 313.39 |
| Products | 10/10 | 1,564.64 | 394.42 | 50.12 | 311.11 |
| Snowboard | 10/10 | 1,545.50 | 403.55 | 52.56 | 314.91 |
| Privacy policy | 10/10 | 1,545.75 | 389.68 | 49.77 | 300.54 |

Times and RSS are medians over usable responses. RSS snapshots cover the browser process tree after the read. Across the 40 Crimson snapshots, 40 fell below 64 MiB, with the largest at 54.47 MiB. Snapshots cannot establish the maximum during execution. Chromium used DOMContentLoaded. Crimson checked application initialization and the requested route.

The four median live RSS readings were 2.04 to 4.24 MiB higher than [the previous run](#hydrogen-storefront--5a6f273). These are different live fetches. The offline comparison below uses the same local inputs for both builds and omits the external CSS.

### Offline JavaScript memory and speed · c002b9a

A separate loopback server replayed three saved captures of each of the four routes with local modules. Each capture ran twice per build with reversed order. The builds returned identical field values, sorted destinations and warning lists in 24/24 pairs after initialization and route checks. Only 0 pairs matched without warnings. External styles were unavailable in this local replay. The live Chromium check above supplies the external reference.

| Browser | Returned | CSS warnings | Pending | Peak RSS below 64 MiB | Highest RSS MiB | CPU ms | Cold ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5a6f273 | 24/24 | 24 | 24 | 24/24 | 32.64 | 46.78 / 51.38 | 51.81 / 57.05 |
| c002b9a | 24/24 | 24 | 24 | 24/24 | 33.25 | 46.83 / 51.42 | 53.18 / 57.89 |

RSS is the high-water mark from macOS wait4 at process exit. Median / p95 CPU includes browser startup and teardown. Cold elapsed time runs from process creation through reading links. Timing compares pairs with identical outputs and warnings, including provisional results. These local replays omit public DNS, TLS and network delays.

### Release decision · c002b9a

[Machine-readable gate](c002b9a-gate.json) · [Previous gate](5a6f273-gate.json). Of 17 previous failures, 8 cleared and 9 persisted. This run added 2 failures. Relative checks compare this run’s pair of binaries. They respond to even small timing and memory fluctuations.

- The checks that cleared were `cpu_batch_load_ms regression`, `edit_p95_ms`, `load_cpu_ms regression`, `loaded_mib regression`, `mean_load_cpu_ms regression`, `reads_per_second regression`, `warm_p50_ms regression`, `warm_p95_ms regression`.
- The new failures were `batch_edit_ms regression`, `edit_p50_ms regression`.

The package gate recorded 11 failed checks. The live memory target is tracked separately.

- `live: live exact coverage below 599/600 or misreported`
- `edit_cpu_pct 32.5436 must be <= 18`
- `load_cpu_pct 31.7646 must be <= 20`
- `edit_cpu_ms 3.16779 must be <= 1.8`
- `mean_edit_cpu_ms 3.18241 must be <= 1.8`
- `warm_rss_mib regressed from 16.5469 to 17.1094`
- `edit_cpu_ms regressed from 3.14839 to 3.16779`
- `mean_edit_cpu_ms regressed from 3.15983 to 3.18241`
- `cpu_batch_edit_ms regressed from 78.699 to 78.8985`
- `edit_p50_ms regressed from 5.732 to 6.113`
- `batch_edit_ms regressed from 55.3935 to 56.391`

- Candidate SHA-256 `93c919df72bccc5f63eb7a21c023ca2b0a5a016a193338a504a615e88a772378`
- Control SHA-256 `af33caffd01592ff0887e347634004c5424efb2beceaf98bf2e99cec1128eec2`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## January 1, 2027 · Crimson Agent 5a6f273

**Crimson 957/1,000 · Blood Browser 906/1,000 · Package gate blocked.** [Task ledger](5a6f273-results.csv) · [Candidate 5a6f273](https://github.com/nyfeblade/crimson-agent/commit/5a6f2736f58481dacb3769055acecb879d5a1e87) · [Control 9ec5c97](https://github.com/nyfeblade/crimson-agent/commit/9ec5c97e032decc4f5472284c9628b616bfe8c9c) · [Release rules](RELEASE-GATE.md)

Measured on Apple M1 Pro, macOS 27.2.1, with Blood Browser 0.1.12, Playwright 1.66.1 and Chromium 161.0.8219.4. The candidate is 7,201,638 bytes. We used Blood 0.0.25 with runtime scrubbing. The sessions use disposable local identities. The tests exclude agent inference and real accounts.

### Head-to-head benchmark · 5a6f273

The frozen suite has 600 public HTTPS reads without scripts across 378 URLs on 61 hosts, 300 local application workflows and 100 local authenticated sessions. A pass requires a complete match to the normalized DOM answer or the normalized visible-text answer. The unmodified Crimson requests in this comparison use DOM text. Sessions also require the expected server-side sequence. These recurring development examples cannot establish accuracy on unseen sites.

| Workload | Crimson | Blood Browser | Both | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| HTTPS | 557/600 | 507/600 | 507 | 144.50 / 335.73 | 405.17 / 660.33 |
| Local apps | 300/300 | 299/300 | 299 | 20.53 / 122.87 | 84.24 / 180.96 |
| Local sessions | 100/100 | 100/100 | 100 | 2.88 / 4.13 | 9.40 / 66.36 |
| Saved HTML, separate | 600/600 | 560/600 | 560 | 7.88 / 17.50 | 11.17 / 29.39 |

Crimson finished first on 901/906 shared passes. Blood Browser finished first on 5. Timings are median / p95 among shared passes. Cold HTTPS includes startup, transfer, source serialization for offline checks and exit. The local clock runs from after MCP initialization through the final read. Verification follows. Saved HTML is unscored.

| Reference | Crimson | Blood Browser |
| --- | ---: | ---: |
| Either complete answer | 957/1,000 | 906/1,000 |
| DOM | 957/1,000 | 764/1,000 |
| Visible text | 804/1,000 | 904/1,000 |

Chromium matched 598/600 DOM answers on Crimson’s actual response bodies. Neither Crimson nor Chromium found the other two selectors. We kept the scores against the frozen answers. All 521 tasks with byte-identical responses across the last two live campaigns produced the same Crimson answer digests. Independent transfers succeeded on 378/378 URLs with median / p95 of 122.84 / 425.57 ms. On identical transferred HTML, the candidate agreed with the control on 600/600 answers. It agreed with the archived control on 400/400 local workflows.

### Changed pages and missing selectors · 5a6f273

Crimson lost one pass versus the previous live run. The only changed Crimson status was a cross-reference read whose response body changed. On the 600 current responses, all 41 disagreements with the frozen answers matched Chromium’s DOM output on those bytes. In a separate static replay with `visible: true`, 527 visible matches remained correct, 71 DOM answers became exact visible matches and two selectors were absent in both browsers. These are comparisons against the same captured HTML, without external styles or script execution.

Both missing selectors used IDs that disappeared from the page. In a separate diagnostic we recorded each table’s caption and complete first header row on the frozen copy, checked that it identified exactly one table on both copies, and requested the same fields with [caption and header matching](https://github.com/nyfeblade/crimson-agent/blob/5a6f2736f58481dacb3769055acecb879d5a1e87/docs/AGENT-READS.md#match-a-table-when-its-id-changes). All eight UK holiday rows and 15 GDP rows matched Chromium on each copy after the standard whitespace normalization. The alternative requests earned no credit toward the unchanged 599/600 coverage rule.

### Visible text on freshly captured pages · 5a6f273

[Current response ledger](5a6f273-current.csv) · We served the 600 public responses received by Crimson during the live run to both browsers over loopback. We alternated which ran first. Each had one attempt with scripts and external resources disabled. This time we scored against Chromium’s normalized visible text on the same bytes, with the original selectors. The two absent targets earned no credit.

| Reference on these 600 responses | Crimson with `visible: true` | Blood Browser |
| --- | ---: | ---: |
| Chromium on the current response | 598 | 556 |
| Original frozen visible answer | 557 | 518 |

Crimson flagged missing stylesheets on 595 responses. This measures extraction from the available HTML. It excludes network reliability and full-page styling. Only the original run counts toward release.

### Visible text on identical inputs · 5a6f273

[Separate visible-only ledger](5a6f273-visible.csv) · 1,000 tasks, one attempt per build. We used the same task IDs, selectors, ordered actions, reference strings and session checks. Here all three executables received the same 378 saved documents over loopback and the same local workflows. We rotated the three builds through all six execution orders. We set `visible: true` on the final Crimson reads and used the same extraction command as the primary run for Blood Browser. DOM-only answers earned no credit.

| Workload | Tasks | Previous Crimson | New Crimson | Blood Browser | New Crimson matches without warnings, pending work or empty flags |
| --- | ---: | ---: | ---: | ---: | ---: |
| Saved HTML | 600 | 600 | 600 | 558 | 5 |
| App workflows | 300 | 300 | 300 | 300 | 180 |
| Synthetic sessions | 100 | 100 | 100 | 100 | 100 |
| Total | 1,000 | 1,000 | 1,000 | 958 | 285 |

**Why these numbers differ from the live scores.** The earlier Crimson binary already supports CSS-aware reads. Both builds matched all 1,000 references. Switching the request mode and holding the HTML fixed both affect the comparison with the live run.

**Warnings matter.** External stylesheets were unavailable on this isolated workload. Crimson raised 715 stylesheet warnings. No final reply signaled pending work. It marked all 1,000 projections unverified. Even a warning-free match only confirms the saved reference. It cannot establish what a fully styled live page shows. The last column tracks Crimson’s own diagnostics. Blood Browser does not report an equivalent field here.

| Workload | Both passed | New Crimson faster | New Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: |
| Saved HTML | 558 | 544 | 9.05 / 22.12 | 12.63 / 34.80 |
| App workflows | 300 | 300 | 23.44 / 122.57 | 88.96 / 187.48 |
| Synthetic sessions | 100 | 99 | 3.22 / 4.30 | 10.17 / 72.70 |

Crimson was faster on 943 of 958 shared matches. Timings show median / p95 for those 958 pairs. Saved HTML includes process startup and loopback transfer. App and session timers start after client initialization and end at the final read. The visible comparison is separate from the release gate and contributes no extra passes to it.

**Where visibility changed the answer.** Of 1,000 tasks, 156 had different DOM and visible references. On this subset, both Crimson builds matched 156 and Blood Browser matched 145. All 11 disagreements came from the 72 saved web reads in this subset. All three browsers matched the other 84 app reads. The full suite also includes metadata and attribute queries that can match without any visible text.

**What the agent actually received in strict mode.** We ran all 1,000 saved tasks once more on the candidate with both `visible: true` and `requireSettled: true` on the final read. It returned **281 correct answers** and withheld **719** with no result. It reported `stylesheet_unavailable` on 598 and `target_hidden` on 121. Only one of 600 saved web reads returned an answer, alongside 180 of 300 app workflows and all 100 synthetic sessions. On the 156 tasks where visibility mattered, strict reads answered all 84 app requests and withheld all 72 saved web requests.

The 121 hidden targets included 58 requests for canonical URLs or meta descriptions. Use explicit DOM extraction when the goal is hidden metadata. Four hidden targets had no stylesheet warning in the earlier comparison. The [visible ledger](5a6f273-visible.csv) records this separate run in the `strict_` columns. The timing columns belong to the earlier comparison.

**What happens when the CSS is available?** The local test server used HTTP on loopback. The candidate only permits stylesheet downloads from an explicitly granted public HTTPS origin. We took the 120 app workflows that strict mode refused for missing styles, across ten TodoMVC implementations, and replaced each linked stylesheet in a temporary in-memory copy with its original CSS at the same position. We used all 15 local stylesheets and left the scripts, selectors and actions unchanged.

In this [separate run](5a6f273-styled.csv), Chromium returned the same DOM and visible references in all 120 cases. Crimson’s strict reads went from zero answers to **120/120 correct** with no refusals. This isolates stylesheet availability for these local apps. The test did not exercise remote CSS loading, and it adds no passes to either benchmark.

### Recalculate visible matches · 5a6f273

Run from the repository root. The first row compares exact visible answers on the saved inputs. The second compares both engines against Chromium on the latest public responses. The third counts saved-input Crimson matches without a stylesheet warning, pending work or an empty flag. The fourth row counts strict matches and explicit refusals. The fifth shows the subset where the two references differ.

```sh
python3 - <<'PY'
import csv
from pathlib import Path

def rows(suffix):
    with Path(f"docs/5a6f273-{suffix}.csv").open() as file:
        return list(csv.DictReader(file))

saved, current = rows("visible"), rows("current")
for data, keys in [(saved, ("candidate_visible_match", "blood_visible_match")),
                   (current, ("crimson_current_match", "blood_current_match"))]:
    print(len(data), *(sum(int(r[k]) for r in data) for k in keys))
print(sum(r["candidate_visible_match"] == "1" and not r["candidate_warning"]
          and r["candidate_pending"] == r["candidate_empty"] == "0" for r in saved))
print(sum(int(r["strict_visible_match"]) for r in saved),
      sum(bool(r["strict_refusal"]) and r["strict_result_present"] == "0" for r in saved))
subset = [r for r in saved if int(r["reference_differs_from_dom"])]
print(len(subset), *(sum(int(r[k]) for r in subset) for k in
                     ("candidate_visible_match", "blood_visible_match", "strict_visible_match")))
PY
```

### Silent errors and explicit refusals · 5a6f273

The [CSS differential test](../tests/visible_text.cjs) compares 118 distinct script-free inputs against Chromium’s normalized `innerText`. We removed one duplicate before counting. The cases exercise inherited styles, invalid declarations, replaced elements and direct descendants of hidden nodes. These focused regressions were used in development and are not an estimate of unseen-site accuracy.

| Executable | Correct | Explicit refusal | Wrong answer |
| --- | ---: | ---: | ---: |
| `9ec5c97` | 67 | 0 | 51 |
| `5a6f273` | 100 | 18 | 0 |

The 18 refusals are `visibility_unresolved` for unresolved CSS variables. Strict visible reads also withhold directly selected hidden text and hidden fields, omit hidden anchors, and reject explicit busy markers in the selected scope. [Strict read contract](https://github.com/nyfeblade/crimson-agent/blob/5a6f2736f58481dacb3769055acecb879d5a1e87/docs/AGENT-READS.md#check-a-result-before-using-it).

We also tested 64 combinations of busy markers, delayed updates, hidden siblings and text or structured reads over both JSONL and MCP. On each interface the candidate returned all eight ready values and withheld all 56 pending or busy results. The prior binary returned the eight ready values, withheld 32 and did not signal the other 24 busy states. These checks were separate from the CSS test.

On [100 synthetic prices](../tests/prices.cjs), the candidate returned 80 correct broad reads and 20 pending signals. Waiting for the ready marker gave 100 correct prices. The public preview silently returned wrong broad reads on all 100 cases. Reading only the known, ready field worked in all 100 cases on either binary. The updated Python session client refused all 100 unacknowledged visible reads from the preview. With the candidate and the readiness marker it returned all 100 correct prices. This protection applies to callers of the [updated client](SESSIONS.md). It cannot change a direct call to the old binary.

### Enter and React performance · 5a6f273

The CPU comparison used 18 rounds of 20 local React browsers per build, with eight fill, Enter and read operations per browser. A separate 24-pair comparison verified each resulting ordered list. The warm test used 729 saved tasks in three rotated rounds. All builds used the same allocator settings within each comparison.

| Measurement | 9ec5c97 | 5a6f273 |
| --- | ---: | ---: |
| Median CPU ms per edit | 3.021 | 3.116 |
| Mean CPU ms per edit | 3.035 | 3.136 |
| Editing, % of one core | 31.124 | 30.040 |
| Loading, % of one core | 31.559 | 30.618 |
| Median edit latency, ms | 8.241 | 8.081 |
| p95 edit latency, ms | 16.406 | 16.161 |
| Median batch load, ms | 69.021 | 66.499 |
| Largest individual React footprint, MiB | 17.063 | 16.829 |
| Median warm read, ms | 3.043 | 3.091 |
| p95 warm read, ms | 12.591 | 12.688 |
| Warm reads per second | 226.284 | 225.746 |
| Median warm RSS, MiB | 16.500 | 16.578 |

The CPU test used 360 eight-edit averages per build. First-run latency measured 3,840 edits per build. A second independent set of 24 alternating pairs verified another 3,840 edits per build. Median / p95 in that repeat was 7.671 / 12.629 ms for the control and 7.333 / 13.002 ms for the candidate. Only the first set counts toward the gate.

We repeated the 18 CPU rounds with the opposite initial build order. Both builds verified another 2,880 edits. Median / mean CPU per edit was 3.178 / 3.180 ms for the control and 3.151 / 3.164 ms for the candidate. The highest individual footprint in the repeat latency run was 16.73 MiB for the control and 16.91 MiB for the candidate. The first latency run’s slowest edit took 65.57 ms on the candidate and 37.66 ms on the control. Neither repeat changes the original scores.

In a separate trace over 96 edits in one browser, Enter used 90.6% of fill, press and extract CPU combined. A key press runs application JavaScript and commits DOM changes. We tried four VM changes for regular expressions, local loads, numeric updates and object layout. All 4,352 edits across 272 alternating pairs were correct. Each change increased median CPU in its paired trial. None is included in this build.

On a separate 72-run jQuery control, Crimson completed 72/72 workflows correctly and won 72/72 timing pairs. Median / p95 elapsed times were 35.45 / 143.90 ms versus 93.99 / 204.44 ms for Blood Browser.

### Memory by local JavaScript workload · 5a6f273

These are process-tree RSS snapshots after each workflow, taken before closing the client. Median and maximum are in MiB. The count in parentheses shows how many Blood Browser snapshots were available. The 300 app tasks are already included in the 1,000-task score. These samples measure memory after interaction and can miss earlier peaks.

| App | Crimson passed | Crimson below 64 MiB | Crimson median / max | Blood Browser median / max (count) |
| --- | ---: | ---: | ---: | ---: |
| backbone | 12/12 | 12/12 | 13.28 / 14.22 | 216.11 / 221.55 (12) |
| htmx-inventory | 60/60 | 60/60 | 9.44 / 9.91 | 205.32 / 210.53 (60) |
| javascript-es5 | 12/12 | 12/12 | 8.02 / 8.27 | 214.97 / 218.77 (12) |
| javascript-es6 | 12/12 | 12/12 | 7.50 / 7.91 | 213.92 / 220.23 (12) |
| jquery | 12/12 | 12/12 | 17.22 / 17.86 | 218.44 / 225.31 (12) |
| playwright | 12/12 | 12/12 | 18.84 / 19.88 | 222.59 / 227.41 (12) |
| preact | 12/12 | 12/12 | 8.46 / 8.89 | 213.53 / 221.06 (12) |
| react | 12/12 | 12/12 | 14.12 / 14.70 | 214.61 / 222.75 (12) |
| react-redux | 12/12 | 12/12 | 14.74 / 15.06 | 217.77 / 222.64 (12) |
| simple-datatables | 60/60 | 60/60 | 15.70 / 16.14 | 208.67 / 213.02 (60) |
| svelte | 12/12 | 12/12 | 13.03 / 14.86 | 215.23 / 219.84 (12) |
| vue | 12/12 | 12/12 | 17.46 / 19.88 | 215.44 / 220.64 (12) |
| vue-catalog | 60/60 | 60/60 | 16.73 / 17.78 | 207.05 / 213.55 (60) |
| All app tasks | 300/300 | 300/300 | 15.05 / 19.88 | 209.20 / 227.41 (300) |

### Hydrogen storefront · 5a6f273

Crimson matched 40/40 first attempts on four live public routes. Of those matches, 40 carried a pending-work signal. We checked initialization, route, normalized text, headings, title, link destinations and applicable price or policy fields. No cart changes or purchases were attempted.

| Route | Matches | Crimson cold ms | Chromium cold ms | Crimson RSS MiB | Chromium RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home | 10/10 | 1,473.55 | 396.70 | 46.81 | 315.27 |
| Products | 10/10 | 1,454.68 | 375.50 | 46.41 | 312.55 |
| Snowboard | 10/10 | 1,428.95 | 382.65 | 48.32 | 319.25 |
| Privacy policy | 10/10 | 1,415.65 | 371.77 | 47.73 | 301.74 |

A separate CSS-aware check matched 1,330/1,330 link labels on 40 comparable pages. Each repetition counts.

Times and RSS are medians over usable responses. RSS snapshots cover the browser process tree after the read. Across the 40 Crimson snapshots, 40 fell below 64 MiB, with the largest at 51.16 MiB. Snapshots cannot establish the maximum during execution. Chromium used DOMContentLoaded. Crimson checked application initialization and the requested route.

### Offline JavaScript memory and speed · 5a6f273

A separate loopback server replayed three saved captures of each of the four routes with local modules. Each capture ran twice per build with reversed order. The builds returned identical field values, sorted destinations and warning lists in 24/24 pairs after initialization and route checks. All pairs reported unavailable external styles in the local replay. The live Chromium check above supplies the external reference.

| Browser | Returned | CSS warnings | Pending | Peak RSS below 64 MiB | Highest RSS MiB | CPU ms | Cold ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 9ec5c97 | 24/24 | 24 | 24 | 24/24 | 35.42 | 58.81 / 64.93 | 66.16 / 72.81 |
| 5a6f273 | 24/24 | 24 | 24 | 24/24 | 35.17 | 59.18 / 66.11 | 66.57 / 73.32 |

RSS is the high-water mark from macOS wait4 at process exit. Median / p95 CPU includes browser startup and teardown. Cold elapsed time runs from process creation through reading links. Timing compares pairs with identical outputs and warnings, including provisional results. These local replays omit public DNS, TLS and network delays.

### Release decision · 5a6f273

The measured source passed 1,732 tests with runtime scrubbing, no skips and no lint findings. The integration suite, Playwright locator checks and seven release-checker tests passed. Both builds agreed on 960 JavaScript comparisons. The separate JSONL and MCP readiness suites each recorded 112 matching and 29 provisional replies. The CLI recorded 10 matching and five provisional replies. No silent mismatches occurred in these suites.

The package gate recorded 17 failed checks. This total includes absolute targets and comparisons against the previous binary. Even small regressions fail. The heavy-page memory target is tracked separately. Neither the reference inputs nor the release thresholds changed.

[Release checker output with unrounded measurements](5a6f273-gate.json)

Five previous regressions cleared on this machine. Median edit latency, batch load and edit time in the latency run, p95 footprint and peak footprint all improved against the paired control. Ten checks still failed, including the live selector coverage floor and all absolute CPU limits. Seven new comparisons failed. They cover warm RSS, throughput, both per-edit CPU costs, both per-load CPU costs and load time during CPU sampling. A metric can miss both a fixed target and the paired control. The control for this run is the previous candidate, so these counts describe two successive comparisons.

- `live: live exact coverage below 599/600 or misreported`
- `edit_cpu_pct 30.0398 must be <= 18`
- `load_cpu_pct 30.6182 must be <= 20`
- `edit_cpu_ms 3.11619 must be <= 1.8`
- `mean_edit_cpu_ms 3.1359 must be <= 1.8`
- `edit_p95_ms 16.161 must be < 10`
- `warm_p50_ms regressed from 3.04317 to 3.09088`
- `warm_p95_ms regressed from 12.5913 to 12.6875`
- `warm_rss_mib regressed from 16.5 to 16.5781`
- `reads_per_second regressed from 226.284 to 225.746`
- `edit_cpu_ms regressed from 3.02119 to 3.11619`
- `mean_edit_cpu_ms regressed from 3.03463 to 3.1359`
- `cpu_batch_edit_ms regressed from 78.25 to 84.941`
- `load_cpu_ms regressed from 20.0632 to 20.2862`
- `mean_load_cpu_ms regressed from 20.208 to 20.4139`
- `cpu_batch_load_ms regressed from 63.503 to 67.6995`
- `loaded_mib regressed from 13.6203 to 13.6231`

- Candidate SHA-256 `af33caffd01592ff0887e347634004c5424efb2beceaf98bf2e99cec1128eec2`
- Control SHA-256 `d1caec0d2585a29a9dd20b6305e52986a43ec56344dde07b2b7570663f707292`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## December 31, 2026 · Crimson Agent 9ec5c97

**Crimson 958/1,000 · Blood Browser 906/1,000 · Package gate blocked.** [Task ledger](9ec5c97-results.csv) · [Candidate 9ec5c97](https://github.com/nyfeblade/crimson-agent/commit/9ec5c97e032decc4f5472284c9628b616bfe8c9c) · [Control 5bc6626](https://github.com/nyfeblade/crimson-agent/commit/5bc6626aee16d9bb3ccccd79c08677c522b2e775) · [Release rules](RELEASE-GATE.md)

Measured on Apple M1 Pro, macOS 27.2.1, with Blood Browser 0.1.12, Playwright 1.66.1 and Chromium 161.0.8219.4. The candidate is 7,201,638 bytes. We used Blood 0.0.25 with runtime scrubbing. The sessions use disposable local identities. The tests exclude agent inference and real accounts.

### Head-to-head benchmark · 9ec5c97

The frozen suite has 600 public HTTPS reads without scripts across 378 URLs on 61 hosts, 300 local application workflows and 100 local authenticated sessions. A complete normalized DOM answer or a complete normalized visible-text answer earns a pass. The table below also scores those references separately. Sessions also require the expected server-side sequence. These recurring development examples cannot establish accuracy on unseen sites.

| Workload | Crimson | Blood Browser | Both | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| HTTPS | 558/600 | 507/600 | 507 | 201.38 / 503.94 | 509.78 / 838.42 |
| Local apps | 300/300 | 299/300 | 299 | 21.44 / 124.87 | 92.54 / 197.28 |
| Local sessions | 100/100 | 100/100 | 100 | 3.32 / 4.94 | 10.61 / 74.13 |
| Saved HTML, separate | 600/600 | 560/600 | 560 | 8.15 / 18.27 | 11.78 / 31.49 |

Crimson finished first on 896/906 shared passes. Blood Browser finished first on 10. Timings are median / p95 among shared passes. Cold HTTPS includes startup, transfer, source serialization for offline checks and exit. The local clock runs from after MCP initialization through the final read. Verification follows. Saved HTML is unscored.

| Reference | Crimson | Blood Browser |
| --- | ---: | ---: |
| Either complete answer | 958/1,000 | 906/1,000 |
| DOM | 958/1,000 | 764/1,000 |
| Visible text | 805/1,000 | 904/1,000 |

Chromium matched 598/600 DOM answers on Crimson’s actual response bodies. That includes all 40 answers that differed from the frozen reference. The package requires at least 599 exact answers. Both browsers reported two absent selectors. We retained the original scores against the frozen references. Among tasks that received byte-identical response bodies in this campaign and the previous one, 499/499 had the same answer digest. Independent transfers succeeded on 378/378 URLs with median / p95 of 165.06 / 531.11 ms. On identical transferred HTML, the candidate agreed with the control on 600/600 answers. It agreed with the archived control on 400/400 local workflows.

### Enter and React performance · 9ec5c97

The CPU comparison used 18 rounds of 20 local React browsers per build, with eight fill, Enter and read operations per browser. A separate 24-pair comparison verified each resulting ordered list. The warm test used 729 saved tasks in three rotated rounds. All builds used the same allocator settings within each comparison.

| Measurement | 5bc6626 | 9ec5c97 |
| --- | ---: | ---: |
| Median CPU ms per edit | 2.951 | 2.944 |
| Mean CPU ms per edit | 2.962 | 2.957 |
| Editing, % of one core | 33.180 | 32.362 |
| Loading, % of one core | 31.136 | 30.920 |
| Median edit latency, ms | 6.297 | 6.670 |
| p95 edit latency, ms | 11.067 | 10.764 |
| Median batch load, ms | 57.436 | 58.169 |
| Largest individual React footprint, MiB | 16.454 | 16.891 |
| Median warm read, ms | 2.604 | 2.660 |
| p95 warm read, ms | 10.688 | 10.692 |
| Warm reads per second | 264.251 | 264.754 |
| Median warm RSS, MiB | 16.609 | 16.531 |

Each build completed 2,880 edits in the CPU test and 3,840 edits in the latency test. The CPU target applies to both the median and the mean of 360 per-browser averages. Each average covers eight edits. CPU percentages use the median of the 18 round averages. Latency measures elapsed time awaiting a reply, including scheduling.

| Additional paired measurements | `5bc6626` | `9ec5c97` |
| --- | ---: | ---: |
| Median CPU per React load, ms | 17.918 | 17.563 |
| Mean CPU per React load, ms | 18.121 | 17.898 |
| CPU test, wall ms per 160 edits | 73.871 | 74.068 |
| CPU test, wall ms per 20 loads | 57.959 | 57.600 |
| Latency test, wall ms per 160 edits | 60.322 | 60.446 |
| Median per browser after load, MiB | 13.619 | 13.627 |
| Median individual peak footprint, MiB | 14.985 | 14.969 |
| p95 individual peak footprint, MiB | 15.891 | 15.938 |

We repeated the 24 alternating latency pairs with the same binaries. Both completed another 3,840 verified edits each. Median / p95 latency was 7.254 / 13.702 ms on the control and 6.971 / 12.275 ms on the candidate. The median moved in opposite directions across the two tests. Both p95 values for the candidate exceeded 10 ms. The original run determines the release decision.

### What Enter runs · 9ec5c97

In six single-browser sessions, the median of the eight-edit CPU averages was 2.431 ms. In a separate single-browser trace of 96 verified edits on the candidate, **90.5%** of the CPU used by fill, Enter and read fell inside the Enter request. That request includes event listeners, application updates and the resulting DOM work.

We then compared two local pages. A short handler appended a list item and cleared its input. The React application handled the same task through its normal component updates. We alternated which page ran first over 40 pairs of fresh processes. Each session added eight labels and checked the exact ordered list after every edit. The markup and application logic differed. The test isolates the difference between these two workloads, without attributing all of it to React.

| Median process CPU, ms | Fill | Press Enter | Extract | Whole edit |
| --- | ---: | ---: | ---: | ---: |
| Direct handler | 0.0122 | 0.0555 | 0.0131 | 0.0827 |
| React TodoMVC | 0.1539 | 1.8266 | 0.0191 | 2.0495 |

Each column is the median of 320 individual measurements per page. Medians do not add. These single-browser diagnostics exclude initial page load and use a different aggregation from the concurrent release test.

A separate instrumented control build recorded the following work across eight React edits. VM steps count the interpreter’s instruction budget. A single dispatch can execute more than one step. The table shows event totals.

| Event | VM steps | Interpreter dispatches | Function entries | Collections | DOM mutations |
| --- | ---: | ---: | ---: | ---: | ---: |
| Input | 41,300 | 30,384 | 1,496 | 2 | 0 |
| Keydown | 861,269 | 569,413 | 22,700 | 10 | 281 |
| Keyup | 30,744 | 23,424 | 1,040 | 0 | 0 |

In a separate sample of the control, 1,715 of 1,891 stacks inside key handling were executing JavaScript. Of those, 154 included garbage collection. Another 160 stacks were committing the key turn. Removing the protocol command would still leave the handler work. A shortcut that edits the list directly would bypass the page’s state and event handlers.

The [interpreter change](https://github.com/nyfeblade/crimson-agent/commit/9ec5c97e032decc4f5472284c9628b616bfe8c9c) gives common indexed reads and writes a shorter path. Accessors, exceptions and uncommon cases retain the general path.

On a separate 72-run jQuery control, Crimson completed 72/72 workflows correctly and won 71/72 timing pairs. Median / p95 elapsed times were 29.96 / 138.75 ms versus 85.03 / 191.84 ms for Blood Browser.

### Memory by local JavaScript workload · 9ec5c97

These are process-tree RSS snapshots after each workflow, taken before closing the client. Median and maximum are in MiB. The count in parentheses shows how many Blood Browser snapshots were available. The 300 app tasks are already included in the 1,000-task score. These samples measure memory after interaction and can miss earlier peaks.

| App | Crimson passed | Crimson below 64 MiB | Crimson median / max | Blood Browser median / max (count) |
| --- | ---: | ---: | ---: | ---: |
| backbone | 12/12 | 12/12 | 13.43 / 14.19 | 217.09 / 222.25 (12) |
| htmx-inventory | 60/60 | 60/60 | 9.45 / 9.75 | 204.05 / 208.23 (60) |
| javascript-es5 | 12/12 | 12/12 | 8.00 / 8.23 | 212.23 / 218.53 (12) |
| javascript-es6 | 12/12 | 12/12 | 7.55 / 7.92 | 212.83 / 232.80 (12) |
| jquery | 12/12 | 12/12 | 17.22 / 17.67 | 218.59 / 222.38 (12) |
| playwright | 12/12 | 12/12 | 18.52 / 20.09 | 220.79 / 226.80 (12) |
| preact | 12/12 | 12/12 | 8.52 / 9.02 | 213.34 / 218.25 (12) |
| react | 12/12 | 12/12 | 14.23 / 14.58 | 215.99 / 220.03 (12) |
| react-redux | 12/12 | 12/12 | 14.56 / 15.05 | 216.30 / 222.05 (12) |
| simple-datatables | 60/60 | 60/60 | 15.30 / 16.03 | 207.23 / 226.75 (60) |
| svelte | 12/12 | 12/12 | 13.07 / 14.88 | 211.27 / 217.16 (12) |
| vue | 12/12 | 12/12 | 17.66 / 19.84 | 215.46 / 222.36 (12) |
| vue-catalog | 60/60 | 60/60 | 16.77 / 17.97 | 206.73 / 212.23 (60) |
| All app tasks | 300/300 | 300/300 | 14.88 / 20.09 | 207.80 / 232.80 (300) |

### Hydrogen storefront · 9ec5c97

Crimson matched 40/40 first attempts on four live public routes. Of those matches, 40 carried a pending-work signal. We checked initialization, route, normalized text, headings, title, link destinations and applicable price or policy fields. No cart changes or purchases were attempted.

| Route | Matches | Crimson cold ms | Chromium cold ms | Crimson RSS MiB | Chromium RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home | 10/10 | 1,549.92 | 446.30 | 48.02 | 319.24 |
| Products | 10/10 | 1,599.11 | 441.88 | 46.79 | 312.72 |
| Snowboard | 10/10 | 1,587.51 | 451.37 | 48.67 | 323.62 |
| Privacy policy | 10/10 | 1,502.65 | 430.00 | 47.16 | 304.01 |

A separate comparison of link labels using CSS-aware reads matched all 1,330 reference labels on the 40 pages. Repeated labels count each time they appear.

Times and RSS are medians over usable responses. RSS snapshots cover the browser process tree after the read. Across the 40 Crimson snapshots, 40 fell below 64 MiB, with the largest at 52.39 MiB. Snapshots cannot establish the maximum during execution. Chromium used DOMContentLoaded. Crimson checked application initialization and the requested route.

### Offline JavaScript memory and speed · 9ec5c97

A separate loopback server replayed three saved captures of each of the four routes with local modules. Each capture ran twice per build with reversed order. The builds returned identical field values, sorted destinations and warning lists in 24/24 pairs after initialization and route checks. Every pair reported unavailable external styles in the local replay. The live Chromium check above supplies the external reference.

| Browser | Returned | CSS warnings | Pending | Peak RSS below 64 MiB | Highest RSS MiB | CPU ms | Cold ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5bc6626 | 24/24 | 24 | 24 | 24/24 | 35.53 | 50.05 / 54.92 | 56.89 / 61.89 |
| 9ec5c97 | 24/24 | 24 | 24 | 24/24 | 35.47 | 49.86 / 54.62 | 56.79 / 62.45 |

RSS is the high-water mark from macOS wait4 at process exit. Median / p95 CPU includes browser startup and teardown. Cold elapsed time runs from process creation through reading links. Timing compares pairs with identical outputs and warnings, including provisional results. These local replays omit public DNS, TLS and network delays.

### Accuracy checks beyond the ledger · 9ec5c97

Both builds matched all 729 warm answers in each of three rounds. All 600 saved answers and 400 interactive comparisons agreed across builds.

The candidate passed 1,727 tests with runtime scrubbing, seven release-checker tests, the integration suite and Playwright locator checks. There were no lint findings. The candidate and control agreed on 95 keyboard replies across 23 scenarios and 960 JavaScript comparisons. All 1,000 generated indexed-access cases matched both Node and the control. These are separate suites and can overlap.

On the [synthetic price suite](../tests/prices.cjs), the public preview silently returned incorrect text on all 100 broad reads. The development candidate and a fresh build of [main at 4f5f58e](https://github.com/nyfeblade/crimson-agent/commit/4f5f58e0ce2b9fa36f6f4c1a669a9996509c8319) each returned 80 correct prices and signaled pending work on 20. Waiting for the ready marker gave each of those builds 100 correct answers. Waiting for and selecting the marked price itself gave all three builds 100 correct answers. The targeted check requires knowledge of the page. We also verified that an absent ready marker produced a `not_ready` error. These tests use ten patterns and ten timing conditions on local pages. They cannot estimate the error rate on unfamiliar sites.

### Download checks · 9ec5c97

The shell installer and GitHub-hosted npx package retrieved identical macOS arm64 executables for `0.4.5-preview`. Both matched the pinned SHA-256 `d79beedb1765f84c8084b6ccec413d11a6a880ae47d938118371bf17b646976b`. The public binary passed the [tagged smoke tests](https://github.com/nyfeblade/crimson-agent/blob/v0.4.5-preview/tests/smoke.py), including the MCP exchange, worker state check and PNG and PDF checks. The [local click demo](../README.md#quick-start) returned `Empty` followed by `1 item`. This install check covers one Mac. No Linux download was retested during this run.

### Release decision · 9ec5c97

The median CPU cost per edit would need to fall by another 38.9% to reach 1.8 ms per edit. The package gate recorded 15 failed checks. These checks include absolute limits and comparisons against the control. The gate treats any increase as a regression, even when the difference is small. The live memory target is tracked separately.

- `live: live exact coverage below 599/600 or misreported`
- `edit_cpu_pct 32.3625 must be <= 18`
- `load_cpu_pct 30.9205 must be <= 20`
- `edit_cpu_ms 2.94418 must be <= 1.8`
- `mean_edit_cpu_ms 2.95712 must be <= 1.8`
- `edit_p95_ms 10.764 must be < 10`
- `warm_p50_ms regressed from 2.60379 to 2.65992`
- `warm_p95_ms regressed from 10.6883 to 10.6925`
- `cpu_batch_edit_ms regressed from 73.871 to 74.068`
- `edit_p50_ms regressed from 6.2975 to 6.67`
- `batch_load_ms regressed from 57.4365 to 58.169`
- `batch_edit_ms regressed from 60.3215 to 60.446`
- `loaded_mib regressed from 13.6192 to 13.627`
- `peak_p95_mib regressed from 15.891 to 15.9379`
- `peak_max_mib regressed from 16.4536 to 16.891`

- Candidate SHA-256 `d1caec0d2585a29a9dd20b6305e52986a43ec56344dde07b2b7570663f707292`
- Control SHA-256 `5f1a49a183cd6aeb47b01b57f5fb25b9976fcdb8c83813b122d915b5a503cde7`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## December 31, 2026 · Crimson Agent 5bc6626

**Crimson 958/1,000 · Blood Browser 907/1,000 · Package gate blocked.** [Task ledger](5bc6626-results.csv) · [Candidate 5bc6626](https://github.com/nyfeblade/crimson-agent/commit/5bc6626aee16d9bb3ccccd79c08677c522b2e775) · [Control 6c17860](https://github.com/nyfeblade/crimson-agent/commit/6c1786010d84a3279aff4e8a8769d8c013b32ded) · [Release rules](RELEASE-GATE.md)

Measured on Apple M1 Pro, macOS 27.2.1, with Blood Browser 0.1.12, Playwright 1.66.1 and Chromium 161.0.8219.4. The candidate is 7,201,638 bytes. We used Blood 0.0.25 with runtime scrubbing. The sessions use disposable local identities. The tests exclude agent inference and real accounts.

### Head-to-head benchmark · 5bc6626

The frozen suite has 600 public HTTPS reads without scripts across 378 URLs on 61 hosts, 300 local application workflows and 100 local authenticated sessions. We accept either the normalized DOM answer or the normalized visible-text answer. The stricter visible-text score below is lower for Crimson. Sessions also require the expected server-side sequence. We reuse these tasks during development, so these scores cannot establish accuracy on unseen sites.

| Workload | Crimson | Blood Browser | Both | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| HTTPS | 558/600 | 507/600 | 507 | 163.78 / 534.63 | 457.46 / 792.65 |
| Local apps | 300/300 | 300/300 | 300 | 23.52 / 126.11 | 90.63 / 191.35 |
| Local sessions | 100/100 | 100/100 | 100 | 3.26 / 4.31 | 10.35 / 73.36 |
| Saved HTML, separate | 600/600 | 560/600 | 560 | 8.63 / 20.44 | 12.45 / 33.78 |

Crimson finished first on 893/907 shared passes. Blood Browser finished first on 14. Timings are median / p95 among shared passes. Cold HTTPS includes startup, transfer, source serialization for offline checks and exit. For local tasks we start timing after MCP initialization and stop after the final read, before verification. Saved HTML is unscored.

| Reference | Crimson | Blood Browser |
| --- | ---: | ---: |
| Either complete answer | 958/1,000 | 907/1,000 |
| DOM | 958/1,000 | 765/1,000 |
| Visible text | 805/1,000 | 905/1,000 |

**Why did Crimson miss 42 public answers?** For 40 of them, Chromium returned the same DOM answer on the HTML Crimson received. For the other two, neither engine found the selector. That leaves 598/600 exact matches with Chromium and 558/600 against the original answer key. We kept the original scores.

Compared with the previous live run, 14 previously accepted answers dropped out. All 14 response bodies had changed. All 286 tasks with byte-identical responses across the two runs produced identical answers.

**Same-input comparison.** Independent transfers succeeded on 378/378 URLs, taking 122.35 ms at the median and 458.55 ms at p95. On identical transferred HTML, the candidate agreed with the control on 600/600 answers. It agreed with the archived control on 400/400 local workflows.

### Enter and React performance · 5bc6626

The CPU comparison used 18 rounds of 20 local React browsers per build. Each browser performed eight edits. Each edit filled the input, pressed Enter and read the resulting list. A separate 24-pair comparison verified each resulting ordered list. The warm test used 729 saved tasks in three rotated rounds. All builds used the same allocator settings within each comparison.

| Measurement | 6c17860 | 5bc6626 |
| --- | ---: | ---: |
| Median CPU ms per edit | 3.136 | 3.086 |
| Mean CPU ms per edit | 3.146 | 3.093 |
| Editing, % of one core | 27.918 | 30.017 |
| Loading, % of one core | 26.433 | 30.056 |
| Median edit latency, ms | 10.122 | 11.115 |
| p95 edit latency, ms | 25.258 | 28.575 |
| Median batch load, ms | 86.398 | 89.017 |
| Largest individual React footprint, MiB | 17.047 | 17.172 |
| Median warm read, ms | 3.394 | 3.209 |
| p95 warm read, ms | 14.125 | 12.986 |
| Warm reads per second | 205.511 | 218.842 |
| Median warm RSS, MiB | 20.625 | 16.547 |

**Latency repeat.** We ran the same 24 alternating pairs again because shorter runs disagreed about latency. Both builds completed all 3,840 edits correctly again. The earlier build measured 7.905 / 14.181 ms median / p95 and the new build measured 7.934 / 14.837 ms. Both measurements varied between runs. The new build was slower at both percentiles in both runs. The gate uses the original test only.

A separate single-browser trace checked 96 edits. Enter accounted for **89.9%** of the CPU spent filling, pressing and extracting. A key press here includes application JavaScript and DOM updates. This trace is separate from the 20-browser CPU comparison.

Each build completed 2,880 edits in the CPU test and 3,840 edits in the latency test. For each browser, we divide its total processor time during the eight edits by eight. The CPU target applies to the median and mean of those 360 per-browser values across all 18 rounds. CPU percentages use the median of the 18 round averages.

| Additional paired measurements | `6c17860` | `5bc6626` |
| --- | ---: | ---: |
| Median CPU per React load, ms | 20.767 | 20.161 |
| Mean CPU per React load, ms | 21.027 | 20.410 |
| CPU test, wall ms per 160 edits | 90.303 | 83.275 |
| CPU test, wall ms per 20 loads | 79.719 | 68.468 |
| Latency test, wall ms per 160 edits | 113.386 | 106.405 |
| Median per browser after load, MiB | 13.729 | 13.751 |
| Median individual peak footprint, MiB | 15.079 | 15.102 |
| p95 individual peak footprint, MiB | 16.188 | 16.219 |

On a separate 72-run jQuery control, Crimson completed 72/72 workflows correctly and won 72/72 timing pairs. Median / p95 elapsed times were 35.97 / 144.87 ms versus 95.48 / 205.75 ms for Blood Browser.

### Memory by local JavaScript workload · 5bc6626

These are process-tree RSS snapshots after each workflow, taken before closing the client. Median and maximum are in MiB. The count in parentheses shows how many Blood Browser snapshots were available. The 300 app tasks are already included in the 1,000-task score. These samples measure memory after interaction and can miss earlier peaks.

| App | Crimson passed | Crimson below 64 MiB | Crimson median / max | Blood Browser median / max (count) |
| --- | ---: | ---: | ---: | ---: |
| Backbone | 12/12 | 12/12 | 13.40 / 14.05 | 220.17 / 224.78 (12) |
| htmx inventory | 60/60 | 60/60 | 9.41 / 9.86 | 205.50 / 210.81 (60) |
| JavaScript ES5 | 12/12 | 12/12 | 8.06 / 8.27 | 214.35 / 221.09 (12) |
| JavaScript ES6 | 12/12 | 12/12 | 7.51 / 7.94 | 214.70 / 219.17 (12) |
| jQuery | 12/12 | 12/12 | 17.12 / 17.88 | 223.07 / 226.84 (12) |
| React TodoMVC (Playwright fixture) | 12/12 | 12/12 | 18.66 / 20.02 | 220.46 / 227.23 (12) |
| Preact | 12/12 | 12/12 | 8.59 / 8.89 | 214.45 / 222.27 (12) |
| React | 12/12 | 12/12 | 14.18 / 14.52 | 218.74 / 226.33 (12) |
| React Redux | 12/12 | 12/12 | 14.71 / 15.02 | 216.05 / 220.17 (12) |
| Simple-DataTables | 60/60 | 60/60 | 15.24 / 16.08 | 208.80 / 215.34 (60) |
| Svelte | 12/12 | 12/12 | 11.99 / 14.70 | 214.54 / 220.00 (12) |
| Vue | 12/12 | 12/12 | 17.74 / 19.89 | 219.16 / 222.03 (12) |
| Vue catalog | 60/60 | 60/60 | 17.01 / 18.03 | 208.27 / 228.34 (60) |
| All app tasks | 300/300 | 300/300 | 14.96 / 20.02 | 209.62 / 228.34 (300) |

### Hydrogen storefront · 5bc6626

We verified 38/40 first attempts on four live public routes. We checked initialization, route, normalized text, headings, title, link destinations and applicable price or policy fields. No cart changes or purchases were attempted.

| Route | Matches | Crimson cold ms | Chromium cold ms | Crimson RSS MiB | Chromium RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home | 9/10 | 1,997.63 | 718.03 | 47.60 | 312.02 |
| Products | 10/10 | 2,044.85 | 674.53 | 46.84 | 309.56 |
| Snowboard | 10/10 | 1,987.62 | 689.82 | 48.62 | 313.26 |
| Privacy policy | 9/10 | 1,964.87 | 617.76 | 47.62 | 298.97 |

Chromium reported `ERR_INTERNET_DISCONNECTED` on the eighth Home and Privacy policy reference loads. Both Crimson reads initialized and returned data. Each matched all nine available Chromium references from the other rounds for its route. This secondary check does not change the 38/40 score. All 40 live reads reported pending work. CSS-aware labels matched all 1,268 link labels on the 38 comparable pages. Three of the 40 separate script-disabled Crimson reads failed with network errors. One other script-disabled read flagged an unavailable stylesheet.

The table reports medians over usable responses. RSS snapshots cover the browser process tree after the read. All 40 Crimson snapshots fell below 64 MiB. The median was 47.77 MiB and the largest was 52.89 MiB. Snapshots cannot establish the maximum during execution. Chromium used DOMContentLoaded. Crimson checked application initialization and the requested route.

### Offline JavaScript memory and speed · 5bc6626

A separate loopback server replayed three saved captures of each of the four routes with local modules. Each capture ran twice per build with reversed order. The builds returned identical field values, sorted destinations and warning lists in 24/24 pairs after initialization and route checks. Every replay reported pending work and unavailable external styles. The live Chromium check above supplies the external reference.

| Browser | Returned | Style warnings | Pending | Peak RSS below 64 MiB | Highest RSS MiB | CPU ms | Cold ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6c17860 | 24/24 | 24 | 24 | 0/24 | 99.98 | 75.92 / 82.74 | 79.84 / 88.33 |
| 5bc6626 | 24/24 | 24 | 24 | 24/24 | 35.55 | 59.83 / 65.58 | 67.86 / 74.90 |

RSS is the high-water mark from macOS wait4 at process exit. Median / p95 CPU includes browser startup and teardown. Cold elapsed time runs from process creation through reading links. Timing compares pairs with identical outputs and warnings, including provisional results. These local replays omit public DNS, TLS and network delays.

### Release decision · 5bc6626

The integrated build passed 1,725 tests with runtime scrubbing, all seven release-checker tests, the integration suite and the Playwright locator checks. There were no lint findings. The previous and current builds agreed on 95 keyboard replies in 23 scenarios and 960 JavaScript comparisons. In 100 synthetic delayed-price cases, both candidates returned 80 correct prices on the default read and signaled that 20 were pending. Waiting for the requested element yielded 100 correct prices on the new build. Six PNG and PDF comparisons matched byte for byte across the initial page, a color change and a resize. A separate first-export check clicked a scripted button before creating the first PDF. All 1,600 pixels of the SVG square used the updated color.

Both builds obtained all 2,187 correct answers across three rounds of the 729-task warm suite. Peak React memory remained under 20 MiB for all 480 processes per build, but several footprint measurements increased.

The package gate recorded 14 failed checks, including absolute thresholds and comparisons with the prior build. For live coverage, 598 exact answers fell short of the required 599. We track the 64 MiB goal for script-heavy pages separately. The public preview remains unchanged.

| Failed checks | Count | Requirement | Measured |
| --- | ---: | --- | --- |
| Same-response live DOM matches | 1 | At least 599/600 | 598/600 |
| CPU share while editing and loading | 2 | At most 18% and 20% of one core | 30.02% and 30.06% |
| CPU per edit, median and mean | 2 | Each at most 1.8 ms | 3.086 and 3.093 ms |
| Edit latency, median and p95 | 2 | Each below 10 ms | 11.115 and 28.575 ms |
| Edit latency compared with control | 2 | Neither percentile may increase | Both increased |
| Batch load time | 1 | No increase | 86.398 to 89.018 ms |
| Loaded footprint and median, p95 and maximum individual peaks | 4 | No increase | All four increased |

**Executable hashes**

- Candidate SHA-256 `5f1a49a183cd6aeb47b01b57f5fb25b9976fcdb8c83813b122d915b5a503cde7`
- Control SHA-256 `a4036f666d55dec9f3a8ddf6baaf5b616b0b0b9722afbf629b878eb82d93c7ab`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## December 30, 2026 · Crimson Agent 6c17860

**Crimson 972/1,000 · Blood Browser 919/1,000 · Package gate blocked.** [Task ledger](rill-results.csv) · [Candidate 6c17860](https://github.com/nyfeblade/crimson-agent/commit/6c1786010d84a3279aff4e8a8769d8c013b32ded) · [Control 32d5a21](https://github.com/nyfeblade/crimson-agent/commit/32d5a21f8737182cc10cd744817b9a698c37d876) · [Release rules](RELEASE-GATE.md)

This experimental macOS arm64 build and the control ran on the same hardware. The 1,000-task comparison uses fixed questions and answers, including unchanged public selectors. A separate offline replay checks what Chromium extracted from the exact HTML Crimson received. This evidence covers the tested tasks and cannot establish compatibility with arbitrary websites.

**Live reads.** Crimson matched 572/600 saved answers and Blood Browser matched 519/600. All 600 Crimson attempts returned HTML for comparison with Chromium. On identical HTML, 598 selected DOM answers matched and 2 queries had no matching element in either engine. These comparisons use static HTML without page scripts.

**Timing.** Crimson was faster on 908 of 919 tasks both engines passed. On the separate warm workload, Crimson’s median was 2.65 ms. Those timings do not predict cold web requests.

**Answer quality.** Using only the frozen visible-text reference, Crimson matched 818/1,000 and Blood Browser matched 917/1,000. The build failed 6 release checks.

**Separate Hydrogen checks.** The live field check matched on 40/40 first attempts, including 40 with work pending. On saved pages, Crimson opened the Community menu on 12/12 attempts. Across the six-action sessions, it completed 12/12 sequences and confirmed 72/72 planned transitions. Timers remained pending on 62 confirmed transitions.

### What counts as a correct answer

The score accepts either complete frozen reference, based on DOM content or rendered text. Session tasks also require a verified server-side sequence. One answer can match both references. All columns use the same first attempts.

| Workload | Crimson either | Blood Browser either | Crimson DOM | Blood Browser DOM | Crimson visible | Blood Browser visible |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Public reads (600) | 572 | 519 | 572 | 460 | 502 | 517 |
| App tasks (300) | 300 | 300 | 300 | 216 | 216 | 300 |
| Synthetic sessions (100) | 100 | 100 | 100 | 100 | 100 | 100 |
| Total (1,000) | 972 | 919 | 972 | 776 | 818 | 917 |

The ledger shows each reference match separately. Counting only `ok` would exclude 59 accepted Blood Browser web responses labeled `visible`. The app runner uses `ok` for either match. Of those app responses, 84 matched only the visible reference for Blood Browser. Neither reference measures screenshot fidelity. The later CSS-aware comparison uses a separate request on captured HTML.

### Visible text on frozen inputs

On the same 1,000 offline inputs, 6c17860 matched 844 normalized visible-text references with default reads and 1,000 with CSS-aware reads. The explicit mode gained 156 matches and lost 0. These diagnostics do not change the scored live comparison or package decision.

| Offline workload | Default | CSS-aware | Missing CSS | Clear matches |
| --- | ---: | ---: | ---: | ---: |
| Saved reads | 528/600 | 600/600 | 595 | 5/600 |
| Local app workflows | 216/300 | 300/300 | 120 | 180/300 |
| Synthetic sessions | 100/100 | 100/100 | 0 | 100/100 |
| Total | 844/1,000 | 1,000/1,000 | 715 | 285/1,000 |

Clear matches exclude final replies with warnings, pending signals, errors or empty results. Final replies had 715 warnings, 0 pending signals, 0 errors and 0 empty results. Crimson itself marked 1,000 final replies as unverified, including 285 clear matches. Earlier steps signaled pending work in 0 workflows. The local server verified 100/100 synthetic sessions. External stylesheet downloads were disabled. Text agreement cannot establish visual accuracy.

### Styled controls and covered targets

We embedded 15 local stylesheets into ten TodoMVC fixtures in memory and repeated 120 workflows. These altered inputs are separate from the 1,000 tasks. Crimson completed 110/110 expected click calls. The archived Chromium 161.0.8219.4 run used identical styled fixtures for the 60 click workflows, with ordinary Playwright clicks and no forced input.

| Workflow | Crimson matches | Clear matches | Prior Chromium |
| --- | ---: | ---: | ---: |
| Without clicks | 60/60 | 60/60 | Not repeated |
| With clicks | 60/60 | 60/60 | 60/60 |

Styled matches require the expected final visible answer and all planned actions. Clear styled matches exclude any pending signal or final warning. The repeated workflows used transparent checkboxes that received pointer hits in Chromium.

Separately, 48/48 synthetic cases agreed with headless Chromium 161.0.8219.4 on geometry and behavior. A match requires each box coordinate and dimension within 0.01 CSS pixels, plus the expected click or refusal and the final state.

| Synthetic control | Geometry | Full match | Activated | Refused as covered |
| --- | ---: | ---: | ---: | ---: |
| Uncovered | 24/24 | 24/24 | 24/24 | 0/24 |
| Covered | 24/24 | 24/24 | 0/24 | 24/24 |

### What strict reads withhold

This separate offline replay adds `requireSettled: true` to each CSS-aware final read. The 600 saved pages use JSONL. The local apps and test sessions use MCP. Earlier actions run unchanged. Every warning about unavailable stylesheets and every pending timer in a final reply should cause a refusal. The table counts one outcome per task. The original scores stay unchanged.

| Frozen inputs | Clear visible match | Other answer | Withheld for CSS | Withheld for pending work | Other failure |
| --- | ---: | ---: | ---: | ---: | ---: |
| Saved web pages | 5 | 0 | 595 | 0 | 0 |
| Local app workflows | 180 | 0 | 120 | 0 | 0 |
| Synthetic sessions | 100 | 0 | 0 | 0 | 0 |
| Total | 285 | 0 | 715 | 0 | 0 |

External stylesheet downloads were disabled. A refused read may have contained the right value. A clear match only verifies the requested output at the time of the read. It cannot prove that the page will remain unchanged.

Across 24 synthetic requests covering six read types, the guard withheld 17 provisional answers. It preserved all 7 other answers. Each unguarded reply matched the prior build byte for byte. The guard does not authorize actions, add a wait or download missing resources.

### JavaScript object semantics

On 711 additional checks against Node v24.22.2, the previous build matched 711 and this build matched 711. Of these, 650 combine a range of record sizes with ten variations on descriptors, inheritance and extensibility. The other 61 cover properties, proxies and related behavior. These checks carry no points in the main score.

### How styles affected strict reads

With the saved styles embedded, strict reads matched on all 120 previously withheld local app workflows. All 110 clicks succeeded. These modified inputs test the effect of supplying CSS. Their results stay separate from both 1,000-task scores.

The withheld web reads covered 375 distinct saved pages. We used a separate HTML parser to estimate the origin and count of the stylesheet links in their original markup. No CSS was fetched.

| Linked stylesheet inventory | Distinct pages |
| --- | ---: |
| Up to eight links on the page’s HTTPS origin | 279 |
| Up to eight links on one other HTTPS origin | 17 |
| Up to eight links across several HTTPS origins | 38 |
| More than eight links, all HTTPS | 41 |
| Other schemes, ports or unsupported URLs | 0 |
| No eligible links found by this parser | 0 |

The candidate requires an explicit grant for one HTTPS style origin and limits loading to eight anonymous requests and 2 MiB of CSS. A page that fits the link limits can still fail because of policy, redirects, response types, nested dependencies or changes after loading. This inventory cannot predict the number of live recoveries.

#### A missing price stylesheet

In an offline example, a page contained `$99` and an unresolved `@import`. With `visible` and `requireSettled` enabled, this build returned `stylesheet_unavailable` and omitted the value. A second example with embedded CSS hid the old price and returned `$24`. The check identifies imports the parser recognizes as applicable to this viewport. It does not fetch imported CSS or verify the whole cascade.

The optimized build met 320 of 320 expectations, compared with 320 on the previous build. The matrix reused 16 synthetic fixtures across five operations, two page modes and two strictness settings.

#### A live check with explicit stylesheet permissions

We selected one public page per host from a list of documentation, reference and public information sites. Each saved page had triggered a stylesheet warning on 4eb494d and linked at most eight stylesheets on its own HTTPS origin. We fixed the 32 task IDs before running the test. On this build, 32/32 were withheld when replayed from saved HTML with external styles disabled.

We made one fresh static read on each of 32 eligible sites with strict CSS-aware extraction and permission to load anonymous styles from that same origin. We disabled scripts and made one attempt per page. We compared returned values to the saved visible-text references.

| Live outcome | Attempts |
| --- | ---: |
| Matched saved value | 19 |
| Different from saved value | 5 |
| Withheld for unavailable styles | 8 |
| Other outcomes | 0 |

Live content can change between captures. Five pages returned a value different from the saved reference without a warning. The runner retained only answer digests, so we cannot distinguish changed pages from extraction errors on those five reads. They cannot isolate the benefit of granting CSS access or establish current browser parity. The 32 selections contribute no points to the main benchmark.

No HTTPS request timed out in this separate sample. The frozen 600-task runner stores the error code only. The phase of an earlier timeout cannot be inferred from a later attempt.

#### When a visible button rejected a click

A stylesheet inside a template could change the order used for hit testing. Crimson would show the button but refuse the click. The fix keeps stylesheet order consistent between what agents read and what they can click. It also stops treating names such as `notstylesheet` as a stylesheet relation.

In a separate test with simulated HTTPS, the CSS patch passed 37/37 sessions, up from 16/37. These sessions reused 15 synthetic pages. Chromium supplied the reference text and button display. The click checks used expected page state. Seven additional checks withheld results when CSS was unavailable or outside the allowed limits. The final build also matches the `alternate` relation as a whole word. These tests do not measure live site compatibility.

#### Global variables in classic scripts

The candidate matched Chromium on 36 of 36 targeted examples, up from 19 on 9c3d4df. After `var price=7; globalThis.price=8;`, a subsequent script reading `price` now gets 8. The examples include property descriptors, writes through a closure and separate top-level `let` and `const` bindings. These synthetic cases share underlying mechanisms. They do not add points to the 1,000-task score or prove general JavaScript compatibility.

In a broader offline comparison, Crimson matched Chromium on **212 of 225** scripts, up from 67. The 36 targeted examples overlap with this larger set. Thirteen cases still differed, covering changes to the Window object, assignment to constants, deleting a bare identifier and an eval call inside a catch block.

Two earlier matches became misses. Chromium rejected a change to the Window prototype. Both Crimson versions allowed it. The older version failed later when reading an inherited name, which counted as a match because this comparison groups all script errors together. The candidate read the name successfully. The Window restriction remains missing.

### Readiness and delayed changes

These separate, synthetic checks vary timer delays, frame ordering, promises and edits. JSONL and MCP exercise the same cases. The CLI uses a smaller subset. Each row counts a response as pending if the receipt reports unsettled work or the CLI warned about pending timers. Pending responses receive no credit even when the price happens to match. The expected final price is $24. A match describes the observed value and does not certify that the page has fully settled.

| Interface | Checks | Final value matched | Pending signal | Explicit error | Unflagged mismatch |
| --- | ---: | ---: | ---: | ---: | ---: |
| JSONL | 141 | 112 | 29 | 0 | 0 |
| MCP | 141 | 112 | 29 | 0 | 0 |
| CLI | 15 | 10 | 5 | 0 | 0 |

The engine matched 6/6 expected timer and animation-frame sequences. The repeating timer case returned an explicit not_ready with two timers outstanding. On four additional property descriptor probes, 4/4 matched Node and 0/4 improved on the prior profiled build. These development probes add no scored tasks.

A separate synthetic price grid uses 100 cases with hidden or stale prices and delayed updates. The two rows replay the same inputs. A warning counts as flagged even when the value matches. These checks cannot estimate the frequency of silent errors on arbitrary websites.

| Price check | Matched | Flagged | Refused | Silent mismatch |
| --- | ---: | ---: | ---: | ---: |
| Default | 80 | 20 | 0 | 0 |
| Explicit wait | 100 | 0 | 0 | 0 |

### Combined Enter experiment

One MCP call fills the field, dispatches Enter, then reads back the ordered labels. Each arm of this local comparison used a profiled executable. All six execution orders ran four times with 20 new workers and eight verified edits each. The timer excludes startup and the final memory query. Peak memory includes startup through the last edit. The ordinary three-call path remains the release check.

| Twenty React browsers | 9c3d4df, 3 calls | 6c17860, 3 calls | 6c17860, 1 call |
| --- | ---: | ---: | ---: |
| Verified edits | 3840 | 3840 | 3840 |
| Client calls per edit | 3 | 3 | 1 |
| Median elapsed ms | 5.406 | 5.304 | 4.425 |
| p95 elapsed ms | 8.742 | 8.656 | 8.769 |
| Max elapsed ms | 33.184 | 41.972 | 42.149 |
| Median CPU ms per edit | 2.559 | 2.502 | 2.385 |
| Mean CPU ms per edit | 2.604 | 2.512 | 2.409 |
| CPU p95 ms per edit | 3.008 | 2.831 | 2.847 |
| One core % per browser | 40.050 | 39.752 | 41.967 |
| Batch median ms | 52.140 | 48.510 | 45.200 |
| Batch p95 ms | 56.072 | 57.269 | 57.711 |
| Peak median MiB | 14.907 | 14.922 | 14.922 |
| Peak p95 MiB | 16.000 | 16.094 | 16.000 |
| Highest peak MiB | 17.000 | 17.110 | 16.657 |
| Peaks below 20 MiB out of 480 | 480 | 480 | 480 |

Median throughput across 20 workers was 3,068.7 edits/s on the prior profiled build, 3,299.0 on the new three-call path and 3,539.9 with one call. These local times include controller scheduling and verification. The agent cannot intervene between filling and submitting in the combined call.

On the same build, combining the calls changed the median by -16.56%, p95 by +1.30% and mean CPU cost by -4.11%. The combined call won 19/24 paired rounds by median elapsed time. CPU costs here are eight-edit averages per worker. Utilization is the median fraction of one core per worker over each group batch. A shorter batch can raise utilization even if CPU cost per edit falls.

### Enter and React performance

Twenty independent browser processes loaded a local React app. Each submitted eight edits. The targets are at most 18% of one core while editing, 20% loading, 1.8 ms of CPU per edit at both median and mean, and under 10 ms at both median and p95 elapsed time. Every edit required an exact match of the entire ordered list so far. The extended run checked 3,840 edits in 480 processes. 480/480 stayed below 20 MiB from startup through the last measurement.

| Measurement | Control | Candidate | Relative change |
| --- | ---: | ---: | ---: |
| Edit CPU, % of one core | 37.517 | 35.651 | -4.97% |
| Load CPU, % of one core | 34.760 | 31.485 | -9.42% |
| Edit CPU median, ms | 4.244 | 3.270 | -22.95% |
| Edit CPU mean, ms | 4.292 | 3.277 | -23.66% |
| Load CPU median, ms | 24.121 | 16.492 | -31.63% |
| Load CPU mean, ms | 25.043 | 17.531 | -30.00% |
| CPU series batch of 160 edits, ms | 91.111 | 75.102 | -17.57% |
| CPU series batch of 20 loads, ms | 71.185 | 55.489 | -22.05% |
| Sampled group peak per worker, MiB | 17.452 | 14.982 | -14.15% |
| Edit latency median, ms | 7.492 | 5.641 | -24.70% |
| Edit latency p95, ms | 12.304 | 9.776 | -20.55% |
| Batch of 160 edits, ms | 71.304 | 54.255 | -23.91% |
| Batch of 20 loads, ms | 68.328 | 53.151 | -22.21% |
| Loaded footprint, MiB | 14.727 | 13.570 | -7.86% |
| Lifetime peak median, MiB | 17.641 | 14.875 | -15.68% |
| Lifetime peak p95, MiB | 18.500 | 15.985 | -13.60% |
| Highest peak, MiB | 19.438 | 17.032 | -12.38% |
| Warm reads per second | 229.992 | 257.885 | +12.13% |
| Warm read median, ms | 2.936 | 2.646 | -9.86% |
| Warm read p95, ms | 13.024 | 11.545 | -11.36% |
| Warm RSS, MiB | 20.406 | 20.609 | +1.00% |

Counts include every slow response among the 3,840 individual edits per build.

| Build | Under 10 ms | Over 50 ms | Over 100 ms | p99 ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Control 32d5a21 | 3248 | 0 | 0 | 17.200 | 36.495 |
| Candidate | 3662 | 0 | 0 | 12.962 | 26.928 |

The process with the largest peak held 15.719 MiB after load. Median growth from load to the final sample was 1.367 MiB across 480 processes. These measurements include allocator behavior.

The CPU measurements use 18 rounds per build. Each batch divides total browser CPU time by 20 times the batch duration. The percentage shown is the median across batches. A shorter batch can raise this percentage even when each edit uses less CPU. The release rules check both. Latency and physical memory come from a separate series of 24 paired rounds. Warm reads use 729 saved tasks over three rotated rounds. Their RSS and individual browser footprints measure different things. The gate also checks for regressions against the control on CPU cost, elapsed time, memory and warm throughput.

In a separate 1,920-edit run per build, Enter accounted for 87.4% of action CPU. Its median CPU cost fell in 12/12 paired rounds. The last column is candidate elapsed time, median / p95.

| Operation | Control CPU ms | Candidate CPU ms | Candidate CPU share | Elapsed ms |
| --- | ---: | ---: | ---: | ---: |
| Fill | 0.274 | 0.204 | 11.4% | 1.21 / 3.81 |
| Enter | 2.721 | 2.020 | 87.4% | 3.03 / 6.18 |
| Read back | 0.034 | 0.027 | 1.2% | 0.86 / 3.23 |

One long-lived offline static browser processed 1,800 requests from three capture sets. It matched 1,797 projected answers and recorded 3 other results. Peak footprint was 17.204 MiB, compared with 17.188 MiB for the prior 9c3d4df experiment. Median request time was 2.935 ms versus 2.633 ms in that experiment. These are separate runs.

### How memory changes in a long session

Each run uses one fresh process and the local React task list. We compare the last scored executable and this candidate, both profile-optimized. The first workload adds an item, marks it complete and clears it. One original item remains after every cycle. The second workload keeps all 64 new items. The last two workloads keep the same list size. Four runs per build alternate execution order. Labels and list contents are checked after each action sequence.

The runner stops a session after a cycle if its physical high-water mark reaches 64 MiB. This can overshoot the threshold. Common checkpoint values use the last cycle that **all eight sessions** in a workload reached. Peak columns use each individual run’s actual end. The timing includes verification and uses process CPU time. All memory columns are MiB. These probes are separate from the 480-session release check.

| Workload | Commit | Finished | Common cycle | Loaded | At 8 | At 64 | At common | Median peak | Highest peak | CPU ms/cycle |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Add, check, remove | 9c3d4df | 4/4 | 256 | 13.37 | 14.20 | 15.00 | 16.70 | 16.70 | 17.84 | 4.21 |
| Add, check, remove | 6c17860 | 4/4 | 256 | 13.16 | 14.12 | 14.80 | 17.04 | 17.04 | 18.11 | 3.99 |
| Keep adding | 9c3d4df | 4/4 | 64 | 12.67 | 13.95 | 18.41 | 18.41 | 18.41 | 18.44 | 2.46 |
| Keep adding | 6c17860 | 4/4 | 64 | 12.66 | 13.92 | 18.41 | 18.41 | 18.41 | 18.44 | 2.40 |
| Toggle one item | 9c3d4df | 4/4 | 256 | 13.16 | 13.68 | 13.85 | 14.02 | 14.02 | 14.06 | 1.29 |
| Toggle one item | 6c17860 | 4/4 | 256 | 13.15 | 13.66 | 13.80 | 13.95 | 13.95 | 14.00 | 1.24 |
| Replace input | 9c3d4df | 4/4 | 256 | 13.16 | 13.28 | 13.28 | 13.29 | 13.29 | 14.50 | 0.09 |
| Replace input | 6c17860 | 4/4 | 256 | 13.15 | 13.27 | 13.27 | 13.27 | 13.27 | 13.28 | 0.09 |

At cycle 256, with just one remaining item, median footprint went from 16.70 to 17.04 MiB. The new build finished 4/4 runs of 256 cycles. With a growing list, the new build’s median Enter CPU went from 1.46 ms in the first eight additions to 3.17 ms in the final eight at the common checkpoint.

The measurements cover these workloads and lengths only.

Earlier profiled build 9c3d4df SHA-256 `df13c4cac04f79d5cd228c7095e88daf55a7bedf2f53bd2f2f361bf8f02b1d97`. The new build is the scored 6c17860 executable.

### Hydrogen storefront

**40/40** live first attempts matched all fields. **0/40** matched without a pending-work signal. This independent comparison contributes no points to the 1,000 tasks and does not affect the package gate. The previous profiled build 9c3d4df matched 40/40 in a separate run. Crimson returned usable live results on 40/40 attempts.

**Pending work.** 40/40 live attempts returned at least one primary response to inspect. 40 attempts signaled pending work during extraction, router checks or link reading. Of the 40 matching live attempts, 40 signaled pending work and 0 did not. The separate projected-label probe signaled pending work on 40 attempts. Script-disabled reads reported pending work on 0/40 attempts. These observations do not change the first-attempt score. A response without a pending signal does not establish that the page was fully settled.

| Route | Field matches | Matched with pending work | Matched without pending signal |
| --- | ---: | ---: | ---: |
| Home | 10/10 | 10 | 0 |
| Products | 10/10 | 10 | 0 |
| Snowboard | 10/10 | 10 | 0 |
| Privacy policy | 10/10 | 10 | 0 |

Playwright supplied 40/40 usable references with a 2xx response at the expected address. Main text matched a second observation on 40 of those pages. These samples cannot certify that all hydration or background work finished.

Ten rounds used four public routes. Each live match required initialization, the expected pathname, normalized body and main text, title, heading, sorted destinations with duplicates and the applicable price or policy fields. The separate script-disabled reads matched Chromium’s live body on 29/40 attempts. They do not count toward the live target. No cart write, sign-in or purchase was attempted.

| Mode | Route | Usable | Cold ms | After startup ms | RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crimson live | Home | 10/10 | 1,448.22 | 1,434.21 | 111.19 |
| Crimson live | Products | 10/10 | 1,478.73 | 1,467.32 | 111.26 |
| Crimson live | Snowboard | 10/10 | 1,496.17 | 1,486.24 | 113.85 |
| Crimson live | Privacy policy | 10/10 | 1,450.30 | 1,436.79 | 111.88 |
| Playwright / Chromium live | Home | 10/10 | 421.04 | 245.96 | 309.85 |
| Playwright / Chromium live | Products | 10/10 | 387.05 | 212.85 | 313.88 |
| Playwright / Chromium live | Snowboard | 10/10 | 390.95 | 220.07 | 314.00 |
| Playwright / Chromium live | Privacy policy | 10/10 | 391.30 | 222.06 | 300.11 |
| Crimson scripts disabled | Home | 10/10 | 204.59 | 194.57 | 18.16 |
| Crimson scripts disabled | Products | 10/10 | 200.42 | 188.82 | 18.22 |
| Crimson scripts disabled | Snowboard | 10/10 | 222.02 | 208.97 | 18.88 |
| Crimson scripts disabled | Privacy policy | 10/10 | 205.85 | 195.25 | 18.34 |

The timing and RSS columns use medians across usable responses, including provisional reads with pending work. Cold time includes process startup and network activity. RSS is a process-tree snapshot after the read. The clients made independent requests. Chromium used DOMContentLoaded. Live Crimson required the route and initialization checks. A dash means no usable measurement.

#### Field agreement with live Chromium

| Crimson mode | Route | Body | Main | Title | H1 | Destinations | Price | Former price | Policy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live | Home | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Live | Products | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Live | Snowboard | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — |
| Live | Privacy policy | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | 10/10 |
| Scripts disabled | Home | 9/10 | 9/10 | 10/10 | 10/10 | 9/10 | — | — | — |
| Scripts disabled | Products | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Scripts disabled | Snowboard | 0/10 | 0/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — |
| Scripts disabled | Privacy policy | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | 10/10 |

Fractions show matches over comparisons for which both values were present, including provisional responses. A dash means the field was unavailable or did not apply. Missing values never count as agreements. Static results measure separate script-disabled requests.

| Label policy | Page pairs | Reference anchors | Destinations matched | Extra | Normalized match | Spacing | Content |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default DOM text | 40/40 | 1330 | 1330 | 0 | 940 | 310 | 80 |
| CSS projection | 40/40 | 1330 | 1330 | 0 | 1330 | 0 | 0 |

Labels use Playwright innerText and matching absolute destinations in the same position. Expected anchors include all usable reference pages. Label matches do not establish clickability. Reference anchors were available for 40/40 Playwright attempts.

### Did a Hydrogen control work?

The Community footer button opened on **12/12** saved pages in Crimson and **12/12** in headless Chromium. Crimson reported the expected route and an initialized router on 12/12, with pending work on 12/12 initial reads. A stopped script can already have changed the page. A failed command is no guarantee that nothing happened.

This independent check used three saved captures of each of four routes at 390 × 844. Each successful action had to change `aria-expanded` from false to true and open the associated panel after a single click. Both engines used the saved HTML and JavaScript on loopback. Remote requests were blocked. The main stylesheet and route manifest were unavailable, so this measures logical state on incomplete snapshots. It cannot establish live behavior, visual fidelity or cart support.

Crimson made 12 manifest requests when the server returned HTTP 404. When we served an empty JSON object with HTTP 200, it made 12 requests and confirmed 12/12 opens. Neither test contributes points to the 40 live reads or the 1,000-task benchmark.

**Repeated interactions.** A separate replay on each of the same 12 captures opened and closed Community, Resources and Templates in order. We checked the expanded attribute and panel state after every action. Both engines completed every sequence. Crimson confirmed 72/72 planned transitions across 72 attempts and completed 12/12 sequences. Chromium confirmed 72/72 across 72 attempts and completed 12/12. Crimson reported pending timers on 62 confirmed transitions. The snapshots lack the stylesheet and route manifest. These are logical state checks, separate from the headline score.

#### Repeated actions and extra reads

On the same 12 saved pages, the previous profiled build 9c3d4df verified 72/72 planned menu changes and completed 12/12 sequences. The following checks use those captures again. They add no tasks to the main score.

| Check | Crimson transitions | Chromium transitions | Crimson sessions completed | Crimson sessions with warnings | Crimson sessions with pending timers at end |
| --- | ---: | ---: | ---: | ---: | ---: |
| Three extra reads after each transition | 72/72 | 72/72 | 12/12 | 12 | 10 |
| Three cycles per page without reloads | 72/72 | 72/72 | 4/4 | 4 | 2 |

The first check validated 216 extra Crimson state reads. The second used the first capture from each of four routes. The same 390 × 844 viewport and recorded modules were used throughout. These tests cover menu state. They do not test checkout or transactions.

### Offline documentation links

A separate offline control checked 4,259 links in 23 saved documents. Projected link reads reported warnings on 21 pages and 0 pages lacked at least one usable link result. Projected labels matched 4,259 individual labels and all labels on 23 pages. Default labels matched 4,226 labels and all labels on 18 pages. CSS projection corrected 33 labels and lost 0 previously matching labels. This set was used for development. These counts pair anchor destinations after URL parsing and removal of empty trailing fragments. Before normalization, 4,192 of 4,259 absolute URL strings matched when preserving duplicate destinations and ignoring order. Whole-body comparisons matched 23/23, with 1 mutually empty. The number of body replies marked unverified was 23/23.

### Historical Hydrogen CPU diagnostic · 6f907d8

These separate observations describe the older 6f907d8 binary. No current CPU comparison is implied.

A separate read-only diagnostic ran three fresh Crimson processes per route with the earlier executable after the head-to-head tests. It checked the route and initialized flag and matched the normalized body, main text, title, heading and link count to an earlier capture. The clock starts after the process handshake. Each column shows medians over successful checks.

| Route | Matched | Elapsed ms | CPU ms | One core % | Open and extract ms | Open CPU ms | Router checks and links CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| / | 3/3 | 1634.04 | 123.81 | 8.10 | 1632.84 | 122.74 | 1.03 |
| /products | 3/3 | 1689.01 | 139.55 | 8.35 | 1687.52 | 138.52 | 1.14 |
| /products/v2-snowboard | 3/3 | 1830.24 | 137.99 | 7.74 | 1828.85 | 136.63 | 1.24 |
| /policies/privacy-policy | 3/3 | 1537.73 | 113.59 | 7.64 | 1536.28 | 112.28 | 1.31 |
| All | 12/12 | 1644.03 | 128.08 | 7.92 | 1642.62 | 127.03 | 1.15 |

CPU includes the worker’s native networking, script execution and extraction. Elapsed time also includes waits and scheduling. Subtracting the two cannot isolate network time. The [HTTPS client](https://github.com/nyfeblade/crimson-agent/blob/6f907d838d0d51b80a98a476c23a919e3eb27159/apps/crimson-agent/https.c#L162-L188) limits a process to 16 request starts per rolling second. This diagnostic did not time rate-limit waits separately.


### Head-to-head benchmark

The original 1,000 questions use fixed expected answers. Scoring accepts a matching result even if background work remains. The local app and session clocks stop at the final read, before the runner checks the answer and verifies server state. The 600 live reads cover 378 public URLs on 61 hosts with scripts disabled. The other 400 run locally. They cover 120 TodoMVC scenarios, 180 catalog, grid and inventory tasks, and five session workflows for each of 20 synthetic identities. The suite repeats workflows across these inputs. The separate saved-page control repeats each question three times.

Elapsed time in milliseconds shows median / p95 on tasks both engines answered correctly. The cold public reads include process creation, network and extraction. Blood Browser is version 0.1.12.

| Workload | Crimson | Blood Browser | Shared successes | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Live HTTPS | 572/600 | 519/600 | 519 | 137.58 / 379.63 | 367.83 / 671.97 |
| Local app workflows | 300/300 | 300/300 | 300 | 19.65 / 122.20 | 72.81 / 178.13 |
| Local authenticated workflows | 100/100 | 100/100 | 100 | 2.70 / 3.46 | 8.59 / 58.87 |
| Saved HTML (unscored) | 600/600 | 560/600 | 560 | 6.85 / 18.35 | 9.61 / 26.87 |

Crimson was faster on 908 of 919 shared successes. The previous run (9c3d4df) scored 718 for Crimson and 707 for Blood Browser. Crimson gained 255 public matches and lost one. Live responses may change between runs. Crimson passed 53 tasks that Blood Browser missed. Both missed the other 28. Independent transfers succeeded on 378/378 URLs. Transfer time was 125.36 / 445.35 ms median / p95. Network measurements are separate from engine comparisons.

| Workload | Measure | Crimson median / p95 | Blood Browser median / p95 |
| --- | ---: | ---: | ---: |
| Live HTTPS | CPU ms | 17.29 / 33.74 | 105.06 / 126.92 |
| Saved HTML | CPU ms | 4.97 / 16.20 | 7.59 / 24.68 |
| Local apps | RSS MiB | 14.94 / 17.73 | 207.43 / 220.22 |
| Local sessions | RSS MiB | 5.50 / 5.86 | 25.27 / 199.36 |

The live runner requested a source copy from Crimson with `--with-source` to check the exact response offline. Its serialization time is included. Across the 519 live successes shared by both engines, median stdout was 226,950 bytes for Crimson and 1,088 for Blood Browser. The actual extracted answers were 1,100 and 1,077 bytes respectively. Reply sizes for live reads include the extra copy. These measurements do not count model tokens.

#### Where Blood Browser won

| Host | Question | Crimson result | Crimson ms | Blood Browser ms | Crimson CPU ms | Blood Browser CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| www.gov.uk | navigation | ok | 630.60 | 422.89 | 14.56 | 99.72 |
| www.usa.gov | links | ok | 352.25 | 322.00 | 14.09 | 99.09 |
| www.gov.uk | outline | ok | 593.53 | 435.97 | 14.65 | 107.03 |
| www.postgresql.org | metadata | ok | 490.65 | 489.98 | 14.43 | 102.66 |
| www.notion.com | outline | ok | 1338.72 | 1197.72 | 17.18 | 94.94 |
| www.mozilla.org | metadata | ok | 358.65 | 287.46 | 13.76 | 100.44 |
| science.nasa.gov | outline | ok | 379.63 | 281.28 | 33.74 | 101.34 |
| www.notion.com | images | ok | 637.08 | 377.62 | 17.10 | 100.87 |
| www.notion.com | metadata | ok | 432.24 | 373.57 | 18.53 | 108.87 |
| fr.wikipedia.org | citations | ok | 401.71 | 327.69 | 22.33 | 100.82 |
| html.spec.whatwg.org | citations | ok | 628.88 | 451.36 | 18.63 | 107.87 |

The live tasks use independent requests. Lower process CPU alone does not guarantee a faster response. A mismatch against a saved answer can also reflect a changed page. Cases where neither engine passed remain in the ledger.

### How often a task succeeds within a time budget

Each deadline column counts correct results that arrived within the limit. All attempts stay in the denominator, including failures. Percentiles and maxima use successful attempts only. A cold live read includes the command and network. For local apps and synthetic sessions, cold adds that run’s client startup to navigation and the final read. We checked expected answers and server state after stopping the clock. A matching response may still have pending work. Ready starts with a running client and includes the page load. Neither local clock measures a single edit.

| Clock | Engine | Attempts | Correct | ≤5 ms | ≤10 ms | ≤20 ms | ≤100 ms | Median ms | p95 ms | p99 ms | Max ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live cold | Crimson | 600 | 572 | 0 | 0 | 0 | 149 | 138.738 | 434.786 | 637.082 | 1338.719 |
| Live cold | Blood Browser | 600 | 519 | 0 | 0 | 0 | 0 | 367.831 | 671.965 | 870.943 | 1197.72 |
| App cold | Crimson | 300 | 300 | 0 | 13 | 100 | 270 | 24.105 | 127.314 | 140.281 | 147.889 |
| App ready | Crimson | 300 | 300 | 10 | 54 | 160 | 270 | 19.65 | 122.197 | 135.987 | 143.552 |
| App cold | Blood Browser | 300 | 300 | 0 | 0 | 0 | 226 | 77.681 | 183.006 | 192.442 | 198.818 |
| App ready | Blood Browser | 300 | 300 | 0 | 0 | 0 | 249 | 72.806 | 178.134 | 187.936 | 194.428 |
| Auth cold | Crimson | 100 | 100 | 0 | 100 | 100 | 100 | 7.099 | 8.154 | 8.366 | 9.136 |
| Auth ready | Crimson | 100 | 100 | 100 | 100 | 100 | 100 | 2.697 | 3.458 | 3.558 | 3.643 |
| Auth cold | Blood Browser | 100 | 100 | 0 | 0 | 80 | 99 | 13.239 | 63.379 | 64.05 | 501.329 |
| Auth ready | Blood Browser | 100 | 100 | 0 | 79 | 80 | 99 | 8.585 | 58.869 | 59.514 | 496.382 |

#### How concentrated are the misses?

A host or page counts once. Each column describes its results on the frozen public questions. A page may have changed since the answers were recorded. This table does not measure all features of a site.

| Engine | Unit | All passed | Some passed | None passed | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crimson | Hosts | 50 | 11 | 0 | 61 |
| Crimson | Pages | 355 | 10 | 13 | 378 |
| Blood Browser | Hosts | 37 | 23 | 1 | 61 |
| Blood Browser | Pages | 312 | 27 | 39 | 378 |

### Accuracy checks and limits

- Crimson missed 28 public tasks against frozen answers. Live statuses were 26 `mismatch`, 2 `no_match`. Same-response comparisons for those misses recorded 26 `exact`, 2 `selector_absent`. An exact replay match leaves the original miss unchanged. The release gate requires at least 599 exact answers out of 600 on the same responses. The only allowed exception is one selector absent in both browsers. Frozen reference misses still count against the score.
- On the same 598 captures with a matching element, Crimson’s default reads matched all 598 Chromium DOM answers and 527 visible-text answers. CSS-aware reads matched all 598 visible-text answers, although 593 included a warning or a pending signal. Two other tasks lacked a visible-text reference. Each same-response check runs without page scripts. These reads do not establish live JavaScript compatibility.
- Candidate and control 32d5a21 returned identical answer records on 600/600 independently captured web tasks and 400/400 interactive tasks. The candidate matched 598/600 fresh references and the control matched 598/600.
- 72/72 jQuery timing comparisons favored Crimson over Blood Browser. The jQuery median / p95 was 28.05 / 142.88 ms for Crimson and 73.93 / 186.96 ms for Blood Browser. Across task medians the count was 12/12.
- Matches against Node on targeted development probes were scope 16/16, script 46/46, accessor 140/140, matrix2 526/526, String search 6,720/6,720, Numeric character reads and length 408/408, Binary expressions and patterns 1,224/1,224. These cases do not measure general JavaScript support.
- Both browsers missed the same two table selectors. Separate offline probes using the table captions and ordered headers matched Chromium on eight GOV.UK bank holiday rows and 15 Wikipedia GDP rows. A matching table structure cannot independently verify the data. The original results remain unchanged.

No Crimson request timed out in this run, compared with 268 timeouts on 9c3d4df. Both engines improved as public responses became available again. These measurements cannot establish that the HTTPS changes fixed the earlier timeouts.

Codex passed three unscored MCP checks covering local extraction, an HTTPS title and denial of a request to an unapproved origin.

### Release decision

**Packaging stopped.** The candidate failed 6 release checks. CPU percentages measure one core per browser with 20 browsers active.

| Check | Measured | Required |
| --- | ---: | ---: |
| Live capture coverage | 600/600 captured, 598 exact | Capture all 600 and match at least 599 |
| CPU while editing | 35.65100% | At most 18% |
| CPU while loading React | 31.48523% | At most 20% |
| Median CPU time per edit | 3.26997 ms | At most 1.8 ms |
| Mean CPU time per edit | 3.27679 ms | At most 1.8 ms |
| Median RSS during warm reads | 20.60938 MiB | At most 20.40625 MiB (paired control) |

The single-call Enter experiment is scored separately. Warm reads use resident set size. The React trial measures physical footprint through the last edit.

**How much work is left?** If batch durations stayed the same, reaching the CPU targets would require about 50% less CPU time per edit and 36% less per load, assuming the same proportional improvement in every round. Faster batches would require larger reductions. The gate also checks elapsed time and CPU milliseconds so delaying replies cannot qualify a build.

Built with Blood 0.0.25 on Apple M1 Pro, macOS 27.2.1. The control was 7,314,913 bytes. The candidate was 7,185,126 bytes. The scrubbed suite passed 1,715/1,715 with no lint findings. All 960 generated JavaScript comparisons matched. The 23 keyboard scenarios returned the same 95 replies as 9c3d4df. Local integration checks passed for Playwright, Puppeteer and Selenium. The optional `make profiled` build for this candidate reported zero stale functions and 1,807 unprofiled functions.

- Candidate SHA-256 `a4036f666d55dec9f3a8ddf6baaf5b616b0b0b9722afbf629b878eb82d93c7ab`
- Control SHA-256 `aa6672aaa83d995352748b244435963c22a94a01aa2ddce656dc7983a9a7575e`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## December 30, 2026 · Crimson Agent 9c3d4df

**Crimson 718/1,000 · Blood Browser 707/1,000 · Package gate blocked.** [Task ledger](quill-results.csv) · [Candidate 9c3d4df](https://github.com/nyfeblade/crimson-agent/commit/9c3d4dfe849040824247fc0a9930b37a0cd117e5) · [Control 32d5a21](https://github.com/nyfeblade/crimson-agent/commit/32d5a21f8737182cc10cd744817b9a698c37d876) · [Release rules](RELEASE-GATE.md)

This experimental macOS arm64 build and the control ran on the same hardware. The 1,000-task comparison uses fixed questions and answers, including unchanged public selectors. A separate offline replay checks what Chromium extracted from the exact HTML Crimson received. This evidence covers the tested tasks and cannot establish compatibility with arbitrary websites.

**Live requests accounted for all 282 Crimson misses.** Both engines passed all 400 local tasks. On 600 live requests, Crimson matched 318 saved answers and Blood Browser matched 307. Crimson timed out 268 times. Of the 332 responses we could compare on identical HTML, 331 matched Chromium on the requested DOM answer and one selector was absent in both engines. Thirteen of those 331 answers differed from the older reference. This comparison checks the selected fields on static HTML. It cannot establish JavaScript or visual parity.

**Timing.** Crimson was faster on 582 of 641 tasks both engines passed. On the separate warm workload, Crimson’s median was 2.64 ms. Those timings do not predict cold web requests.

**Answer quality.** Using only the frozen visible-text reference, Crimson matched 598/1,000 and Blood Browser matched 705/1,000. The build failed 8 release checks.

**Separate Hydrogen checks.** The live field check matched on 40/40 first attempts, including 40 with work pending. On saved pages, Crimson opened the Community menu on 12/12 attempts. Across the six-action sessions, it completed 12/12 sequences and confirmed 72/72 planned transitions. Timers remained pending on 62 confirmed transitions.

### What counts as a correct answer

The score accepts either complete frozen reference, based on DOM content or rendered text. Session tasks also require a verified server-side sequence. One answer can match both references. All columns use the same first attempts.

| Workload | Crimson either | Blood Browser either | Crimson DOM | Blood Browser DOM | Crimson visible | Blood Browser visible |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Public reads (600) | 318 | 307 | 318 | 272 | 282 | 305 |
| App tasks (300) | 300 | 300 | 300 | 216 | 216 | 300 |
| Synthetic sessions (100) | 100 | 100 | 100 | 100 | 100 | 100 |
| Total (1,000) | 718 | 707 | 718 | 588 | 598 | 705 |

The ledger shows each reference match separately. Counting only `ok` would exclude 35 accepted Blood Browser web responses labeled `visible`. The app runner uses `ok` for either match. Of those app responses, 84 matched only the visible reference for Blood Browser. Neither reference measures screenshot fidelity. The later CSS-aware comparison uses a separate request on captured HTML.

### Visible text on frozen inputs

On the same 1,000 offline inputs, 9c3d4df matched 844 normalized visible-text references with default reads and 1,000 with CSS-aware reads. The explicit mode gained 156 matches and lost 0. These diagnostics do not change the scored live comparison or package decision.

| Offline workload | Default | CSS-aware | Missing CSS | Clear matches |
| --- | ---: | ---: | ---: | ---: |
| Saved reads | 528/600 | 600/600 | 595 | 5/600 |
| Local app workflows | 216/300 | 300/300 | 120 | 180/300 |
| Synthetic sessions | 100/100 | 100/100 | 0 | 100/100 |
| Total | 844/1,000 | 1,000/1,000 | 715 | 285/1,000 |

Clear matches exclude final replies with warnings, pending signals, errors or empty results. Final replies had 715 warnings, 0 pending signals, 0 errors and 0 empty results. Crimson itself marked 1,000 final replies as unverified, including 285 clear matches. Earlier steps signaled pending work in 0 workflows. The local server verified 100/100 synthetic sessions. External stylesheet downloads were disabled. Text agreement cannot establish visual accuracy.

### Styled controls and covered targets

We embedded 15 local stylesheets into ten TodoMVC fixtures in memory and repeated 120 workflows. These altered inputs are separate from the 1,000 tasks. Crimson completed 110/110 expected click calls. The archived Chromium 161.0.8219.4 run used identical styled fixtures for the 60 click workflows, with ordinary Playwright clicks and no forced input.

| Workflow | Crimson matches | Clear matches | Prior Chromium |
| --- | ---: | ---: | ---: |
| Without clicks | 60/60 | 60/60 | Not repeated |
| With clicks | 60/60 | 60/60 | 60/60 |

Styled matches require the expected final visible answer and all planned actions. Clear styled matches exclude any pending signal or final warning. The repeated workflows used transparent checkboxes that received pointer hits in Chromium.

Separately, 48/48 synthetic cases agreed with headless Chromium 161.0.8219.4 on geometry and behavior. A match requires each box coordinate and dimension within 0.01 CSS pixels, plus the expected click or refusal and the final state.

| Synthetic control | Geometry | Full match | Activated | Refused as covered |
| --- | ---: | ---: | ---: | ---: |
| Uncovered | 24/24 | 24/24 | 24/24 | 0/24 |
| Covered | 24/24 | 24/24 | 0/24 | 24/24 |

### What strict reads withhold

This separate offline replay adds `requireSettled: true` to each CSS-aware final read. The 600 saved pages use JSONL. The local apps and test sessions use MCP. Earlier actions run unchanged. Every warning about unavailable stylesheets and every pending timer in a final reply should cause a refusal. The table counts one outcome per task. The original scores stay unchanged.

| Frozen inputs | Clear visible match | Other answer | Withheld for CSS | Withheld for pending work | Other failure |
| --- | ---: | ---: | ---: | ---: | ---: |
| Saved web pages | 5 | 0 | 595 | 0 | 0 |
| Local app workflows | 180 | 0 | 120 | 0 | 0 |
| Synthetic sessions | 100 | 0 | 0 | 0 | 0 |
| Total | 285 | 0 | 715 | 0 | 0 |

External stylesheet downloads were disabled. A refused read may have contained the right value. A clear match only verifies the requested output at the time of the read. It cannot prove that the page will remain unchanged.

Across 24 synthetic requests covering six read types, the guard withheld 17 provisional answers. It preserved all 7 other answers. Each unguarded reply matched the prior build byte for byte. The guard does not authorize actions, add a wait or download missing resources.

### JavaScript object semantics

On 711 additional checks against Node v24.22.2, the previous build matched 711 and this build matched 711. Of these, 650 combine a range of record sizes with ten variations on descriptors, inheritance and extensibility. The other 61 cover properties, proxies and related behavior. These checks carry no points in the main score.

### How styles affected strict reads

With the saved styles embedded, strict reads matched on all 120 previously withheld local app workflows. All 110 clicks succeeded. These modified inputs test the effect of supplying CSS. Their results stay separate from both 1,000-task scores.

The withheld web reads covered 375 distinct saved pages. We used a separate HTML parser to estimate the origin and count of the stylesheet links in their original markup. No CSS was fetched.

| Linked stylesheet inventory | Distinct pages |
| --- | ---: |
| Up to eight links on the page’s HTTPS origin | 279 |
| Up to eight links on one other HTTPS origin | 17 |
| Up to eight links across several HTTPS origins | 38 |
| More than eight links, all HTTPS | 41 |
| Other schemes, ports or unsupported URLs | 0 |
| No eligible links found by this parser | 0 |

The candidate requires an explicit grant for one HTTPS style origin and limits loading to eight anonymous requests and 2 MiB of CSS. A page that fits the link limits can still fail because of policy, redirects, response types, nested dependencies or changes after loading. This inventory cannot predict the number of live recoveries.

#### A missing price stylesheet

In an offline example, a page contained `$99` and an unresolved `@import`. Build 4eb494d returned the price. With `visible` and `requireSettled` enabled, this build returned `stylesheet_unavailable` and omitted the value. A second example with embedded CSS hid the old price and returned `$24`. The check identifies imports the parser recognizes as applicable to this viewport. It does not fetch imported CSS or verify the whole cascade.

The optimized build met 320 of 320 expectations, compared with 208 on the previous build. The matrix reused 16 synthetic fixtures across five operations, two page modes and two strictness settings.

#### A live check with explicit stylesheet permissions

We selected one public page per host from a list of documentation, reference and public information sites. Each saved page had triggered a stylesheet warning on 4eb494d and linked at most eight stylesheets on its own HTTPS origin. We fixed the 32 task IDs before running the test. On this build, 32/32 were withheld when replayed from saved HTML with external styles disabled.

We made one fresh static read on each of 32 eligible sites with strict CSS-aware extraction and permission to load anonymous styles from that same origin. The runner made one attempt per page with scripting disabled. We compared returned values to the saved visible-text references.

| Live outcome | Attempts |
| --- | ---: |
| Matched saved value | 19 |
| Different from saved value | 5 |
| Withheld for unavailable styles | 8 |
| Other outcomes | 0 |

Live content can change between captures. These results measure agreement with earlier answers. They cannot isolate the benefit of granting CSS access or establish current browser parity. The 32 selections contribute no points to the main benchmark.

#### Global variables in classic scripts

Both builds matched Chromium on 19 of 36 targeted examples. The 17 differences cover several ways of observing the same problem. A classic script can read a top-level `var` or function by name while the corresponding property on `window` or `globalThis` is missing. For example, after `var price=7; globalThis.price=8;`, a subsequent script reading `price` got 7 in Crimson and 8 in Chromium. Top-level `let` and `const` correctly stayed off the global object in these examples. This offline diagnostic uses synthetic scripts and contributes no points to the main score.

### Readiness and delayed changes

These separate, synthetic checks vary timer delays, frame ordering, promises and edits. JSONL and MCP exercise the same cases. The CLI uses a smaller subset. Each row counts a response as pending if the receipt reports unsettled work or the CLI warned about pending timers. Pending responses receive no credit even when the price happens to match. The expected final price is $24. A match describes the observed value and does not certify that the page has fully settled.

| Interface | Checks | Final value matched | Pending signal | Explicit error | Unflagged mismatch |
| --- | ---: | ---: | ---: | ---: | ---: |
| JSONL | 141 | 112 | 29 | 0 | 0 |
| MCP | 141 | 112 | 29 | 0 | 0 |
| CLI | 15 | 10 | 5 | 0 | 0 |

The engine matched 6/6 expected timer and animation-frame sequences. The repeating timer case returned an explicit not_ready with two timers outstanding. On four additional property descriptor probes, 4/4 matched Node and 0/4 improved on the prior profiled build. These development probes add no scored tasks.

A separate synthetic price grid uses 100 cases with hidden or stale prices and delayed updates. The two rows replay the same inputs. A warning counts as flagged even when the value matches. These checks cannot estimate the frequency of silent errors on arbitrary websites.

| Price check | Matched | Flagged | Refused | Silent mismatch |
| --- | ---: | ---: | ---: | ---: |
| Default | 80 | 20 | 0 | 0 |
| Explicit wait | 100 | 0 | 0 | 0 |

### Combined Enter experiment

One MCP call fills the field, dispatches Enter, then reads back the ordered labels. Each arm of this local comparison used a profiled executable. All six execution orders ran four times with 20 new workers and eight verified edits each. The timer excludes startup and the final memory query. Peak memory includes startup through the last edit. The ordinary three-call path remains the release check.

| Twenty React browsers | 4eb494d, 3 calls | 9c3d4df, 3 calls | 9c3d4df, 1 call |
| --- | ---: | ---: | ---: |
| Verified edits | 3840 | 3840 | 3840 |
| Client calls per edit | 3 | 3 | 1 |
| Median elapsed ms | 5.265 | 5.116 | 4.459 |
| p95 elapsed ms | 8.496 | 8.584 | 8.407 |
| Max elapsed ms | 46.280 | 28.127 | 24.097 |
| Median CPU ms per edit | 2.541 | 2.504 | 2.386 |
| Mean CPU ms per edit | 2.592 | 2.575 | 2.473 |
| CPU p95 ms per edit | 3.059 | 3.055 | 3.059 |
| One core % per browser | 42.017 | 43.287 | 44.107 |
| Batch median ms | 49.183 | 47.661 | 44.658 |
| Batch p95 ms | 55.005 | 53.117 | 48.196 |
| Peak median MiB | 14.907 | 14.985 | 14.922 |
| Peak p95 MiB | 16.063 | 16.094 | 16.000 |
| Highest peak MiB | 16.875 | 16.922 | 16.875 |
| Peaks below 20 MiB out of 480 | 480 | 480 | 480 |

Median throughput across 20 workers was 3,253.3 edits/s on the prior profiled build, 3,357.0 on the new three-call path and 3,582.8 with one call. These local times include controller scheduling and verification. The agent cannot intervene between filling and submitting in the combined call.

On the same build, combining the calls changed the median by -12.84%, p95 by -2.06% and mean CPU cost by -3.95%. The combined call won 19/24 paired rounds by median elapsed time. CPU costs here are eight-edit averages per worker. Utilization is the median fraction of one core per worker over each group batch. A shorter batch can raise utilization even if CPU cost per edit falls.

### Enter and React performance

Twenty independent browser processes loaded a local React app. Each submitted eight edits. The targets are at most 18% of one core while editing, 20% loading, 1.8 ms of CPU per edit at both median and mean, and under 10 ms at both median and p95 elapsed time. Every edit required an exact match of the entire ordered list so far. The extended run checked 3,840 edits in 480 processes. 480/480 stayed below 20 MiB from startup through the last measurement.

| Measurement | Control | Candidate | Relative change |
| --- | ---: | ---: | ---: |
| Edit CPU, % of one core | 37.212 | 35.309 | -5.11% |
| Load CPU, % of one core | 36.163 | 33.024 | -8.68% |
| Edit CPU median, ms | 4.246 | 3.360 | -20.87% |
| Edit CPU mean, ms | 4.291 | 3.379 | -21.25% |
| Load CPU median, ms | 24.459 | 16.709 | -31.69% |
| Load CPU mean, ms | 25.332 | 17.785 | -29.79% |
| CPU series batch of 160 edits, ms | 91.849 | 76.974 | -16.19% |
| CPU series batch of 20 loads, ms | 69.617 | 53.463 | -23.20% |
| Sampled group peak per worker, MiB | 17.556 | 15.048 | -14.28% |
| Edit latency median, ms | 7.488 | 6.090 | -18.68% |
| Edit latency p95, ms | 13.491 | 10.521 | -22.01% |
| Batch of 160 edits, ms | 74.385 | 56.895 | -23.51% |
| Batch of 20 loads, ms | 70.620 | 53.713 | -23.94% |
| Loaded footprint, MiB | 14.852 | 13.612 | -8.35% |
| Lifetime peak median, MiB | 17.688 | 14.954 | -15.46% |
| Lifetime peak p95, MiB | 18.532 | 15.969 | -13.83% |
| Highest peak, MiB | 19.110 | 16.579 | -13.25% |
| Warm reads per second | 228.929 | 256.850 | +12.20% |
| Warm read median, ms | 2.961 | 2.644 | -10.72% |
| Warm read p95, ms | 13.104 | 11.560 | -11.79% |
| Warm RSS, MiB | 20.391 | 20.625 | +1.15% |

Counts include every slow response among the 3,840 individual edits per build.

| Build | Under 10 ms | Over 50 ms | Over 100 ms | p99 ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Control 32d5a21 | 3084 | 0 | 0 | 18.372 | 29.345 |
| Candidate | 3592 | 0 | 0 | 13.145 | 24.861 |

The process with the largest peak held 15.063 MiB after load. Median growth from load to the final sample was 1.375 MiB across 480 processes. These measurements include allocator behavior.

The CPU measurements use 18 rounds per build. Each batch divides total browser CPU time by 20 times the batch duration. The percentage shown is the median across batches. A shorter batch can raise this percentage even when each edit uses less CPU. The release rules check both. Latency and physical memory come from a separate series of 24 paired rounds. Warm reads use 729 saved tasks over three rotated rounds. Their RSS and individual browser footprints measure different things. The gate also checks for regressions against the control on CPU cost, elapsed time, memory and warm throughput.

In a separate 1,920-edit run per build, Enter accounted for 87.4% of action CPU. Its median CPU cost fell in 12/12 paired rounds. The last column is candidate elapsed time, median / p95.

| Operation | Control CPU ms | Candidate CPU ms | Candidate CPU share | Elapsed ms |
| --- | ---: | ---: | ---: | ---: |
| Fill | 0.307 | 0.228 | 11.3% | 1.22 / 3.88 |
| Enter | 2.755 | 2.078 | 87.4% | 3.15 / 6.39 |
| Read back | 0.034 | 0.029 | 1.3% | 0.89 / 3.09 |

One long-lived offline static browser processed 1,800 requests from three capture sets. It matched 1,797 projected answers and recorded 3 other results. Peak footprint was 17.188 MiB, compared with 17.203 MiB for the prior 4eb494d experiment. Median request time was 2.633 ms versus 3.179 ms in that experiment. These are separate runs.

### How memory changes in a long session

Each run uses one fresh process and the local React task list. We compare the last scored executable and this candidate, both profile-optimized. The first workload adds an item, marks it complete and clears it. One original item remains after every cycle. The second workload keeps all 64 new items. The last two workloads keep the same list size. Four runs per build alternate execution order. Labels and list contents are checked after each action sequence.

The runner stops a session after a cycle if its physical high-water mark reaches 64 MiB. This can overshoot the threshold. Common checkpoint values use the last cycle that **all eight sessions** in a workload reached. Peak columns use each individual run’s actual end. The timing includes verification and uses process CPU time. All memory columns are MiB. These probes are separate from the 480-session release check.

| Workload | Commit | Finished | Common cycle | Loaded | At 8 | At 64 | At common | Median peak | Highest peak | CPU ms/cycle |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Add, check, remove | 4eb494d | 4/4 | 256 | 13.16 | 13.98 | 14.59 | 16.29 | 16.29 | 16.30 | 3.99 |
| Add, check, remove | 9c3d4df | 4/4 | 256 | 13.17 | 14.01 | 14.65 | 16.45 | 16.45 | 17.83 | 4.04 |
| Keep adding | 4eb494d | 4/4 | 64 | 12.67 | 13.95 | 18.56 | 18.56 | 18.56 | 19.83 | 2.55 |
| Keep adding | 9c3d4df | 4/4 | 64 | 12.67 | 13.95 | 18.42 | 18.42 | 18.42 | 18.44 | 2.45 |
| Toggle one item | 4eb494d | 4/4 | 256 | 13.16 | 13.68 | 13.82 | 14.04 | 14.04 | 15.45 | 1.32 |
| Toggle one item | 9c3d4df | 4/4 | 256 | 13.16 | 13.67 | 13.82 | 14.01 | 14.01 | 14.20 | 1.30 |
| Replace input | 4eb494d | 4/4 | 256 | 13.15 | 13.27 | 13.27 | 13.27 | 13.27 | 13.28 | 0.09 |
| Replace input | 9c3d4df | 4/4 | 256 | 13.16 | 13.29 | 13.29 | 13.29 | 13.29 | 13.33 | 0.09 |

At cycle 256, with just one remaining item, median footprint went from 16.29 to 16.45 MiB. The new build finished 4/4 runs of 256 cycles. With a growing list, the new build’s median Enter CPU went from 1.51 ms in the first eight additions to 3.21 ms in the final eight at the common checkpoint.

The measurements cover these workloads and lengths only.

Earlier profiled build 4eb494d SHA-256 `270124a00921becd8f4ef1ac9d28c21327fcb6662934ec5b3ba31abbfc056672`. The new build is the scored 9c3d4df executable.

### Hydrogen storefront

**40/40** live first attempts matched all fields. **0/40** matched without a pending-work signal. This independent comparison contributes no points to the 1,000 tasks and does not affect the package gate. The previous profiled build 4eb494d matched 40/40 in a separate run. Crimson returned usable live results on 40/40 attempts.

**Pending work.** 40/40 live attempts returned at least one primary response to inspect. 40 attempts signaled pending work during extraction, router checks or link reading. Of the 40 matching live attempts, 40 signaled pending work and 0 did not. The separate projected-label probe signaled pending work on 40 attempts. Script-disabled reads reported pending work on 0/40 attempts. These observations do not change the first-attempt score. A response without a pending signal does not establish that the page was fully settled.

| Route | Field matches | Matched with pending work | Matched without pending signal |
| --- | ---: | ---: | ---: |
| Home | 10/10 | 10 | 0 |
| Products | 10/10 | 10 | 0 |
| Snowboard | 10/10 | 10 | 0 |
| Privacy policy | 10/10 | 10 | 0 |

Playwright supplied 40/40 usable references with a 2xx response at the expected address. Main text matched a second observation on 40 of those pages. These samples cannot certify that all hydration or background work finished.

Ten rounds used four public routes. Each live match required initialization, the expected pathname, normalized body and main text, title, heading, sorted destinations with duplicates and the applicable price or policy fields. The separate script-disabled reads matched Chromium’s live body on 28/40 attempts. They do not count toward the live target. No cart write, sign-in or purchase was attempted.

| Mode | Route | Usable | Cold ms | After startup ms | RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crimson live | Home | 10/10 | 1,570.55 | 1,560.72 | 112.09 |
| Crimson live | Products | 10/10 | 1,497.34 | 1,488.62 | 112.28 |
| Crimson live | Snowboard | 10/10 | 1,691.96 | 1,682.21 | 114.34 |
| Crimson live | Privacy policy | 10/10 | 1,447.66 | 1,438.50 | 112.41 |
| Playwright / Chromium live | Home | 10/10 | 502.97 | 319.68 | 319.52 |
| Playwright / Chromium live | Products | 10/10 | 395.11 | 218.57 | 310.74 |
| Playwright / Chromium live | Snowboard | 10/10 | 401.18 | 219.82 | 318.26 |
| Playwright / Chromium live | Privacy policy | 10/10 | 444.87 | 280.54 | 304.45 |
| Crimson scripts disabled | Home | 10/10 | 180.65 | 172.94 | 18.21 |
| Crimson scripts disabled | Products | 10/10 | 182.57 | 172.25 | 17.97 |
| Crimson scripts disabled | Snowboard | 10/10 | 201.81 | 189.27 | 18.39 |
| Crimson scripts disabled | Privacy policy | 10/10 | 220.33 | 212.58 | 18.27 |

The timing and RSS columns use medians across usable responses, including provisional reads with pending work. Cold time includes process startup and network activity. RSS is a process-tree snapshot after the read. The clients made independent requests. Chromium used DOMContentLoaded. Live Crimson required the route and initialization checks. A dash means no usable measurement.

#### Field agreement with live Chromium

| Crimson mode | Route | Body | Main | Title | H1 | Destinations | Price | Former price | Policy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live | Home | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Live | Products | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Live | Snowboard | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — |
| Live | Privacy policy | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | 10/10 |
| Scripts disabled | Home | 8/10 | 8/10 | 10/10 | 10/10 | 9/10 | — | — | — |
| Scripts disabled | Products | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Scripts disabled | Snowboard | 0/10 | 0/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — |
| Scripts disabled | Privacy policy | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | 10/10 |

Fractions show matches over comparisons for which both values were present, including provisional responses. A dash means the field was unavailable or did not apply. Missing values never count as agreements. Static results measure separate script-disabled requests.

| Label policy | Page pairs | Reference anchors | Destinations matched | Extra | Normalized match | Spacing | Content |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default DOM text | 40/40 | 1330 | 1330 | 0 | 940 | 310 | 80 |
| CSS projection | 40/40 | 1330 | 1330 | 0 | 1330 | 0 | 0 |

Labels use Playwright innerText and matching absolute destinations in the same position. Expected anchors include all usable reference pages. Label matches do not establish clickability. Reference anchors were available for 40/40 Playwright attempts.

### Did a Hydrogen control work?

The Community footer button opened on **12/12** saved pages in Crimson and **12/12** in headless Chromium. Crimson reported the expected route and an initialized router on 12/12, with pending work on 12/12 initial reads. A stopped script can already have changed the page. A failed command is no guarantee that nothing happened.

This independent check used three saved captures of each of four routes at 390 × 844. Each successful action had to change `aria-expanded` from false to true and open the associated panel after a single click. Both engines used the saved HTML and JavaScript on loopback. Remote requests were blocked. The main stylesheet and route manifest were unavailable, so this measures logical state on incomplete snapshots. It cannot establish live behavior, visual fidelity or cart support.

Crimson made 12 manifest requests when the server returned HTTP 404. When we served an empty JSON object with HTTP 200, it made 12 requests and confirmed 12/12 opens. Neither test contributes points to the 40 live reads or the 1,000-task benchmark.

**Repeated interactions.** A separate replay on each of the same 12 captures opened and closed Community, Resources and Templates in order. We checked the expanded attribute and panel state after every action. Both engines completed every sequence. Crimson confirmed 72/72 planned transitions across 72 attempts and completed 12/12 sequences. Chromium confirmed 72/72 across 72 attempts and completed 12/12. Crimson reported pending timers on 62 confirmed transitions. The snapshots lack the stylesheet and route manifest. These are logical state checks, separate from the headline score.

#### Repeated actions and extra reads

On the same 12 saved pages, the previous profiled build 4eb494d verified 72/72 planned menu changes and completed 12/12 sequences. The following checks use those captures again. They add no tasks to the main score.

| Check | Crimson transitions | Chromium transitions | Crimson sessions completed | Crimson sessions with warnings | Crimson sessions with pending timers at end |
| --- | ---: | ---: | ---: | ---: | ---: |
| Three extra reads after each transition | 72/72 | 72/72 | 12/12 | 12 | 10 |
| Three cycles per page without reloads | 72/72 | 72/72 | 4/4 | 4 | 2 |

The first check validated 216 extra Crimson state reads. The second used the first capture from each of four routes. The same 390 × 844 viewport and recorded modules were used throughout. These tests cover menu state. They do not test checkout or transactions.

### Offline documentation links

A separate offline control checked 4,259 links in 23 saved documents. Projected link reads reported warnings on 21 pages and 0 pages lacked at least one usable link result. Projected labels matched 4,259 individual labels and all labels on 23 pages. Default labels matched 4,226 labels and all labels on 18 pages. CSS projection corrected 33 labels and lost 0 previously matching labels. This set was used for development. These counts pair anchor destinations after URL parsing and removal of empty trailing fragments. Before normalization, 4,192 of 4,259 absolute URL strings matched when preserving duplicate destinations and ignoring order. Whole-body comparisons matched 23/23, with 1 mutually empty. The number of body replies marked unverified was 23/23.

### Historical Hydrogen CPU diagnostic · 6f907d8

These separate observations describe the older 6f907d8 binary. No current CPU comparison is implied.

A separate read-only diagnostic ran three fresh Crimson processes per route with the earlier executable after the head-to-head tests. It checked the route and initialized flag and matched the normalized body, main text, title, heading and link count to an earlier capture. The clock starts after the process handshake. Each column shows medians over successful checks.

| Route | Matched | Elapsed ms | CPU ms | One core % | Open and extract ms | Open CPU ms | Router checks and links CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| / | 3/3 | 1634.04 | 123.81 | 8.10 | 1632.84 | 122.74 | 1.03 |
| /products | 3/3 | 1689.01 | 139.55 | 8.35 | 1687.52 | 138.52 | 1.14 |
| /products/v2-snowboard | 3/3 | 1830.24 | 137.99 | 7.74 | 1828.85 | 136.63 | 1.24 |
| /policies/privacy-policy | 3/3 | 1537.73 | 113.59 | 7.64 | 1536.28 | 112.28 | 1.31 |
| All | 12/12 | 1644.03 | 128.08 | 7.92 | 1642.62 | 127.03 | 1.15 |

CPU includes the worker’s native networking, script execution and extraction. Elapsed time also includes waits and scheduling. Subtracting the two cannot isolate network time. The [HTTPS client](https://github.com/nyfeblade/crimson-agent/blob/6f907d838d0d51b80a98a476c23a919e3eb27159/apps/crimson-agent/https.c#L162-L188) limits a process to 16 request starts per rolling second. This diagnostic did not time rate-limit waits separately.


### Head-to-head benchmark

The original 1,000 questions use fixed expected answers. Scoring accepts a matching result even if background work remains. The local app and session clocks stop at the final read, before the runner checks the answer and verifies server state. The 600 live reads cover 378 public URLs on 61 hosts with scripts disabled. The other 400 run locally. They cover 120 TodoMVC scenarios, 180 catalog, grid and inventory tasks, and five session workflows for each of 20 synthetic identities. The suite repeats workflows across these inputs. The separate saved-page control repeats each question three times.

Elapsed time in milliseconds shows median / p95 on tasks both engines answered correctly. The cold public reads include process creation, network and extraction. Blood Browser is version 0.1.12.

| Workload | Crimson | Blood Browser | Shared successes | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Live HTTPS | 318/600 | 307/600 | 241 | 428.26 / 2558.22 | 713.20 / 4794.15 |
| Local app workflows | 300/300 | 300/300 | 300 | 20.14 / 121.25 | 79.59 / 180.71 |
| Local authenticated workflows | 100/100 | 100/100 | 100 | 2.85 / 3.94 | 9.29 / 65.24 |
| Saved HTML (unscored) | 600/600 | 560/600 | 560 | 7.25 / 18.43 | 10.06 / 28.25 |

Crimson was faster on 582 of 641 shared successes. The previous run (4eb494d) scored 973 for Crimson and 919 for Blood Browser. The number of public tasks moving from miss to pass was 1, and 256 moved from pass to miss. Live responses may change between runs. Crimson alone passed 77, Blood Browser alone passed 66 and both missed 216. Independent transfers succeeded on 376/378 URLs. Transfer time was 324.14 / 1080.95 ms median / p95. Network measurements are separate from engine comparisons.

| Workload | Measure | Crimson median / p95 | Blood Browser median / p95 |
| --- | ---: | ---: | ---: |
| Live HTTPS | CPU ms | 25.65 / 48.14 | 108.50 / 150.82 |
| Saved HTML | CPU ms | 5.12 / 15.54 | 7.78 / 25.72 |
| Local apps | RSS MiB | 14.90 / 17.95 | 207.88 / 221.02 |
| Local sessions | RSS MiB | 5.53 / 5.91 | 25.27 / 202.52 |

The live runner requested a source copy from Crimson with `--with-source` to check the exact response offline. Its serialization time is included. Across the 241 live successes shared by both engines, median stdout was 209,499 bytes for Crimson and 1,248 for Blood Browser. The actual extracted answers were 1,238 and 1,211 bytes respectively. Reply sizes for live reads include the extra copy. These measurements do not count model tokens.

#### Where Blood Browser won

| Host | Question | Crimson result | Crimson ms | Blood Browser ms | Crimson CPU ms | Blood Browser CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| docs.rs | anchors | timeout | 12013.85 | 515.07 | 25.79 | 95.19 |
| docs.docker.com | links | ok | 546.30 | 545.91 | 17.95 | 97.03 |
| www.postgresql.org | table1 | ok | 1697.83 | 788.88 | 39.33 | 113.58 |
| www.raycast.com | metadata | ok | 1288.86 | 769.58 | 16.88 | 112.86 |
| pkg.go.dev | links | network_timeout | 4030.90 | 9507.82 | 38.08 | 140.48 |
| doc.rust-lang.org | links | timeout | 12014.20 | 481.10 | 25.61 | 95.12 |
| docs.python.org | links | ok | 502.69 | 407.34 | 22.05 | 94.15 |
| en.wikipedia.org | outline | ok | 716.76 | 388.25 | 35.28 | 105.59 |
| www.figma.com | metadata | network_timeout | 7866.23 | 965.22 | 25.11 | 135.27 |
| pandas.pydata.org | sections | ok | 1571.02 | 837.36 | 33.75 | 109.32 |
| docs.python.org | sections | network_timeout | 4029.83 | 8400.51 | 22.09 | 141.04 |
| numpy.org | sections | ok | 1022.90 | 635.02 | 33.21 | 100.76 |
| doc.rust-lang.org | images | network_timeout | 5240.24 | 413.72 | 20.36 | 114.24 |
| en.wikivoyage.org | images | ok | 2522.88 | 2147.91 | 58.86 | 136.44 |
| quotes.toscrape.com | quotation | ok | 3939.03 | 1549.23 | 31.96 | 106.84 |
| obsidian.md | list | timeout | 12009.77 | 494.79 | 21.53 | 104.97 |
| www.usa.gov | images | ok | 761.47 | 319.70 | 29.73 | 95.89 |
| nodejs.org | table2 | network_timeout | 8715.30 | 438.16 | 26.62 | 98.34 |
| html.spec.whatwg.org | crossrefs | network_timeout | 4020.57 | 1589.17 | 16.50 | 110.83 |
| www.postgresql.org | crossrefs | network_timeout | 4021.79 | 646.00 | 26.64 | 105.53 |
| numpy.org | crossrefs | network_timeout | 4031.43 | 419.11 | 22.48 | 108.90 |
| www.nobelprize.org | anchors | ok | 1141.53 | 457.80 | 32.20 | 103.86 |
| www.usps.com | records | ok | 661.62 | 491.39 | 21.17 | 100.13 |
| openstax.org | metadata | ok | 480.22 | 376.48 | 14.38 | 98.15 |
| ourworldindata.org | media | ok | 2810.84 | 1901.29 | 42.07 | 116.53 |
| numpy.org | crossrefs | timeout | 12010.85 | 561.76 | 17.76 | 111.68 |
| en.wikipedia.org | crossrefs | network_timeout | 4039.88 | 1947.96 | 49.99 | 138.73 |
| pypi.org | examples | network_timeout | 4039.50 | 438.93 | 32.36 | 128.23 |
| developer.mozilla.org | examples | ok | 1388.30 | 1183.94 | 27.09 | 115.40 |
| www.sqlite.org | navigation | ok | 2141.43 | 1849.88 | 56.11 | 153.58 |
| linear.app | metadata | ok | 1633.82 | 560.92 | 42.95 | 113.85 |
| www.unicode.org | index | network_timeout | 4028.13 | 8929.89 | 19.74 | 117.10 |
| books.toscrape.com | outline | ok | 510.18 | 444.11 | 17.24 | 100.22 |
| nodejs.org | records | network_timeout | 4020.36 | 3754.22 | 11.83 | 114.61 |
| developer.mozilla.org | crossrefs | network_timeout | 4025.16 | 8320.24 | 17.15 | 141.07 |
| docs.rs | anchors | ok | 3481.28 | 1107.75 | 39.24 | 98.27 |
| www.nps.gov | metadata | ok | 1321.45 | 396.05 | 25.06 | 96.55 |
| www.w3.org | definitions | network_timeout | 5041.91 | 11777.51 | 25.17 | 143.67 |
| ourworldindata.org | media | timeout | 12012.76 | 532.07 | 23.87 | 111.66 |
| www.nps.gov | navigation | timeout | 12005.31 | 590.16 | 10.17 | 110.18 |
| www.rfc-editor.org | navigation | ok | 354.95 | 350.14 | 23.48 | 106.28 |
| docs.github.com | metadata | ok | 646.85 | 455.88 | 15.87 | 100.63 |
| react.dev | metadata | timeout | 12005.47 | 483.58 | 10.44 | 115.09 |
| quotes.toscrape.com | records | ok | 546.41 | 541.92 | 29.31 | 102.63 |
| www.notion.com | metadata | network_timeout | 4022.82 | 2944.74 | 13.54 | 120.08 |
| www.w3.org | table2 | ok | 1214.76 | 982.32 | 28.62 | 118.24 |
| en.wikivoyage.org | crossrefs | network_timeout | 4020.04 | 502.13 | 14.36 | 121.35 |
| obsidian.md | navigation | ok | 1795.59 | 1187.16 | 39.37 | 101.02 |
| docs.djangoproject.com | examples | network_timeout | 8901.25 | 539.22 | 16.44 | 114.22 |
| www.usa.gov | metadata | ok | 1008.75 | 737.94 | 27.39 | 112.11 |
| html.spec.whatwg.org | definitions | network_timeout | 4038.20 | 8640.18 | 41.54 | 173.32 |
| pandas.pydata.org | sections | ok | 1745.02 | 1004.24 | 34.85 | 97.04 |
| www.postgresql.org | crossrefs | network_timeout | 4024.29 | 519.21 | 19.12 | 97.34 |
| pkg.go.dev | examples | ok | 1232.44 | 689.61 | 26.87 | 107.04 |
| www.w3.org | definitions | ok | 791.45 | 715.91 | 33.37 | 135.60 |
| de.wikipedia.org | index | ok | 1058.62 | 969.52 | 48.20 | 181.77 |
| www.postgresql.org | table1 | ok | 721.69 | 642.00 | 24.90 | 95.99 |
| arxiv.org | links | network_timeout | 4034.94 | 2019.73 | 40.34 | 115.89 |
| www.iana.org | links | ok | 1118.85 | 476.47 | 68.38 | 123.66 |
| developer.mozilla.org | index | network_timeout | 4038.09 | 1143.79 | 33.19 | 108.75 |
| www.unicode.org | outline | network_timeout | 4027.72 | 708.72 | 29.45 | 113.41 |
| aclanthology.org | index | network_timeout | 4027.82 | 1248.11 | 66.93 | 127.97 |
| go.dev | list | timeout | 12015.01 | 857.57 | 28.37 | 109.68 |
| numpy.org | index | ok | 1269.18 | 711.27 | 37.08 | 111.88 |
| www.gutenberg.org | records | network_timeout | 4049.47 | 6168.36 | 33.59 | 109.99 |
| vuejs.org | examples | network_timeout | 4021.13 | 1959.25 | 12.16 | 122.03 |
| aclanthology.org | crossrefs | timeout | 12010.90 | 5895.82 | 17.75 | 148.63 |
| nodejs.org | sections | ok | 1773.49 | 1645.50 | 38.08 | 119.84 |
| en.wikipedia.org | index | network_timeout | 4023.51 | 10691.73 | 16.45 | 113.93 |
| en.wikivoyage.org | images | ok | 2558.22 | 1574.59 | 43.91 | 156.41 |
| git-scm.com | list | ok | 862.89 | 510.03 | 22.09 | 96.86 |
| www.gov.uk | list | timeout | 12009.89 | 918.85 | 15.82 | 95.54 |
| html.spec.whatwg.org | definitions | network_timeout | 4043.52 | 622.72 | 25.18 | 107.90 |
| pandas.pydata.org | table1 | network_timeout | 4020.78 | 428.62 | 17.35 | 109.48 |
| docs.djangoproject.com | table1 | network_timeout | 4035.77 | 3267.03 | 36.75 | 142.05 |
| de.wikipedia.org | crossrefs | timeout | 12014.01 | 656.87 | 22.14 | 128.13 |
| www.unicode.org | list | ok | 2675.79 | 1670.62 | 35.74 | 123.29 |
| pkg.go.dev | table1 | ok | 742.82 | 445.09 | 21.50 | 99.69 |
| stripe.com | metadata | ok | 3711.05 | 524.61 | 35.03 | 107.67 |
| www.iana.org | list | timeout | 12012.52 | 447.88 | 18.97 | 100.41 |
| kubernetes.io | images | network_timeout | 4020.64 | 383.58 | 14.10 | 117.39 |
| developer.mozilla.org | records | ok | 1572.62 | 1255.15 | 32.45 | 117.65 |
| www.nps.gov | navigation | timeout | 12009.33 | 5001.73 | 18.09 | 124.00 |
| books.toscrape.com | index | ok | 2716.64 | 413.96 | 16.22 | 99.71 |
| www.w3.org | metadata | ok | 3613.98 | 588.23 | 72.32 | 127.10 |
| www.mozilla.org | metadata | network_timeout | 6154.80 | 443.20 | 13.43 | 100.15 |
| vercel.com | records | network_timeout | 4034.00 | 7497.57 | 41.03 | 138.30 |
| kubernetes.io | metadata | network_timeout | 4030.10 | 559.46 | 22.25 | 109.17 |
| ja.wikipedia.org | sections | ok | 1806.32 | 512.50 | 67.66 | 132.63 |
| developer.mozilla.org | records | timeout | 12013.05 | 620.19 | 25.40 | 95.30 |
| git-scm.com | navigation | timeout | 12011.32 | 442.27 | 23.43 | 102.05 |
| fr.wikipedia.org | table2 | network_timeout | 11826.49 | 416.17 | 19.55 | 101.52 |
| quotes.toscrape.com | links | network_timeout | 4023.58 | 6476.88 | 26.11 | 127.19 |
| react.dev | examples | ok | 1334.10 | 604.62 | 43.45 | 117.21 |
| pkg.go.dev | crossrefs | network_timeout | 4037.82 | 890.63 | 39.92 | 127.94 |
| science.nasa.gov | outline | network_timeout | 4023.83 | 1004.38 | 26.18 | 120.57 |
| stripe.com | images | network_timeout | 4037.70 | 9157.95 | 55.45 | 218.90 |
| es.wikipedia.org | table2 | ok | 761.18 | 528.13 | 37.00 | 107.99 |
| ourworldindata.org | index | network_timeout | 4032.18 | 456.69 | 17.95 | 107.91 |
| es.wikipedia.org | index | network_timeout | 4031.08 | 11479.61 | 42.39 | 204.39 |
| docs.rs | records | ok | 491.84 | 455.94 | 15.02 | 100.95 |
| formulae.brew.sh | metadata | network_timeout | 4024.04 | 8360.29 | 22.70 | 111.13 |
| www.rfc-editor.org | examples | network_timeout | 4028.40 | 10062.47 | 30.36 | 148.72 |
| www.figma.com | images | ok | 1244.81 | 940.06 | 63.19 | 121.33 |
| doc.rust-lang.org | index | network_timeout | 4024.83 | 6148.65 | 24.95 | 141.94 |
| pkg.go.dev | index | ok | 761.71 | 645.21 | 18.32 | 118.50 |
| developer.mozilla.org | table1 | network_timeout | 4031.08 | 530.62 | 26.39 | 111.17 |
| pkg.go.dev | sections | ok | 503.72 | 488.77 | 17.21 | 90.94 |
| pandas.pydata.org | sections | timeout | 12013.24 | 446.39 | 24.38 | 92.23 |
| www.mozilla.org | images | ok | 786.30 | 412.00 | 31.11 | 104.51 |
| obsidian.md | navigation | ok | 2216.80 | 1313.09 | 30.94 | 108.82 |
| books.toscrape.com | index | ok | 644.62 | 593.20 | 16.79 | 109.38 |
| nodejs.org | table1 | network_timeout | 4035.53 | 6314.42 | 29.05 | 148.34 |
| doc.rust-lang.org | list | network_timeout | 4031.33 | 2967.36 | 38.17 | 116.53 |
| en.wikipedia.org | index | ok | 797.46 | 641.00 | 32.05 | 134.98 |
| www.rfc-editor.org | table2 | network_timeout | 4033.13 | 1754.72 | 23.74 | 131.00 |
| books.toscrape.com | list | ok | 1726.95 | 1685.27 | 16.27 | 99.34 |
| docs.djangoproject.com | crossrefs | ok | 1496.05 | 766.94 | 31.68 | 107.92 |
| www.w3.org | table1 | ok | 2720.66 | 1234.96 | 35.26 | 124.73 |
| en.wikivoyage.org | table2 | network_timeout | 4028.24 | 1383.10 | 35.19 | 127.63 |
| science.nasa.gov | links | ok | 1972.01 | 1221.27 | 43.94 | 100.22 |
| www.notion.com | outline | ok | 2989.13 | 1811.40 | 42.46 | 127.43 |
| vercel.com | navigation | network_timeout | 4020.35 | 1030.51 | 16.78 | 104.60 |
| openstax.org | title | ok | 3609.50 | 642.38 | 33.73 | 91.44 |
| www.rfc-editor.org | crossrefs | network_timeout | 5640.06 | 664.40 | 17.89 | 116.49 |

The live tasks use independent requests. Lower process CPU alone does not guarantee a faster response. A mismatch against a saved answer can also reflect a changed page. Cases where neither engine passed remain in the ledger.

### How often a task succeeds within a time budget

Each deadline column counts correct results that arrived within the limit. All attempts stay in the denominator, including failures. Percentiles and maxima use successful attempts only. A cold live read includes the command and network. For local apps and synthetic sessions, cold adds that run’s client startup to navigation and the final read. We checked expected answers and server state after stopping the clock. A matching response may still have pending work. Ready starts with a running client and includes the page load. Neither local clock measures a single edit.

| Clock | Engine | Attempts | Correct | ≤5 ms | ≤10 ms | ≤20 ms | ≤100 ms | Median ms | p95 ms | p99 ms | Max ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live cold | Crimson | 600 | 318 | 0 | 0 | 0 | 3 | 428.655 | 2844.791 | 3665.428 | 3939.028 |
| Live cold | Blood Browser | 600 | 307 | 0 | 0 | 0 | 0 | 719.731 | 7036.825 | 10062.468 | 11777.508 |
| App cold | Crimson | 300 | 300 | 0 | 6 | 92 | 270 | 25.394 | 126.347 | 140.755 | 146.838 |
| App ready | Crimson | 300 | 300 | 7 | 55 | 148 | 270 | 20.143 | 121.245 | 135.007 | 141.504 |
| App cold | Blood Browser | 300 | 300 | 0 | 0 | 0 | 207 | 84.948 | 186.084 | 201.73 | 228.001 |
| App ready | Blood Browser | 300 | 300 | 0 | 0 | 0 | 226 | 79.588 | 180.71 | 196.519 | 222.875 |
| Auth cold | Crimson | 100 | 100 | 0 | 99 | 100 | 100 | 7.558 | 9.424 | 9.996 | 10.048 |
| Auth ready | Crimson | 100 | 100 | 100 | 100 | 100 | 100 | 2.848 | 3.941 | 4.306 | 4.67 |
| Auth cold | Blood Browser | 100 | 100 | 0 | 0 | 80 | 99 | 14.515 | 70.064 | 76.95 | 529.581 |
| Auth ready | Blood Browser | 100 | 100 | 0 | 70 | 80 | 99 | 9.286 | 65.236 | 71.285 | 523.512 |

#### How concentrated are the misses?

A host or page counts once. Each column describes its results on the frozen public questions. A page may have changed since the answers were recorded. This table does not measure all features of a site.

| Engine | Unit | All passed | Some passed | None passed | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crimson | Hosts | 5 | 56 | 0 | 61 |
| Crimson | Pages | 142 | 111 | 125 | 378 |
| Blood Browser | Hosts | 6 | 54 | 1 | 61 |
| Blood Browser | Pages | 139 | 98 | 141 | 378 |

### Accuracy checks and limits

- Crimson missed 282 public tasks against frozen answers. Live statuses were 13 `mismatch`, 210 `network_timeout`, 1 `no_match`, 58 `timeout`. Same-response comparisons for those misses recorded 268 `capture_missing`, 13 `exact`, 1 `selector_absent`. An exact replay match leaves the original miss unchanged. The release gate requires at least 599 exact answers out of 600 on the same responses. The only allowed exception is one selector absent in both browsers. Frozen reference misses still count against the score.
- Chromium agreed on the DOM answer in all 331 cases with a comparable field. Using a visible-text reference, 37 of those answers differed. Another 269 attempts produced no comparable visible reference. For 331 captures with a visible-text reference, default Chromium-visible matches totaled 294 and CSS-projected matches totaled 331. Only the projection matched on 37 tasks and only the default matched on 0. The projection had a warning or pending signal on 327 matching answers. Each same-response check runs without page scripts. These reads do not establish live JavaScript compatibility.
- Candidate and control 32d5a21 returned identical answer records on 596/600 independently captured web tasks and 400/400 interactive tasks. The candidate matched 594/600 fresh references and the control matched 594/600.
- 72/72 jQuery timing comparisons favored Crimson over Blood Browser. The jQuery median / p95 was 28.76 / 142.94 ms for Crimson and 75.49 / 189.27 ms for Blood Browser. Across task medians the count was 12/12.
- Matches against Node on targeted development probes were scope 15/16, script 46/46, accessor 140/140, matrix2 526/526, String search 6,720/6,720, Numeric character reads and length 408/408, Binary expressions and patterns 1,224/1,224. These cases do not measure general JavaScript support.
- For the missing selector, a separate probe using the table caption and ordered headers returned the same eight rows as Chromium. A matching table structure cannot independently verify the data. The original results remain unchanged.

Crimson timed out on 268 of 600 live reads across 56 hosts. The transport returned `network_timeout` 210 times. The test runner hit its 12-second limit 58 times. None of these requests produced HTML for comparison. Pair completion timestamps cannot identify the cause. Independent curl transfers with a 12-second limit supplied usable HTML for 266/268 affected tasks. Crimson matched 265/265 comparable replays against fresh Chromium DOM references. Tasks without a comparable replay totaled 3. Crimson matched the frozen answer on 804/804 separate saved-page attempts.

On those same 268 attempts, Blood Browser recorded 15 `mismatch`, 57 `ok`, 172 `process_exit`, 15 `timeout`, 9 `visible`. Each engine made its own live request. An exit or timeout on both sides does not identify a shared cause. Subsequent transfers and replays leave the original scores unchanged.

Unscored Codex MCP checks. Validation log matched all three checks for local extraction, HTTPS title and origin denial. These checks do not affect scored results.

### Release decision

**Packaging stopped.** The candidate failed 8 release checks. CPU percentages measure one core per browser with 20 browsers active.

| Check | Measured | Required |
| --- | ---: | ---: |
| Fresh replay coverage | 596/600 | All 600 queries on matching inputs |
| Live capture coverage | 332/600 captured, 331 exact | Capture all 600 and match at least 599 |
| CPU while editing | 35.30947% | At most 18% |
| CPU while loading React | 33.02392% | At most 20% |
| Median CPU time per edit | 3.35972 ms | At most 1.8 ms |
| Mean CPU time per edit | 3.37933 ms | At most 1.8 ms |
| Edit latency p95 | 10.52100 ms | Under 10 ms |
| Median RSS during warm reads | 20.62500 MiB | At most 20.39062 MiB (paired control) |

The single-call Enter experiment is scored separately. Warm reads use resident set size. The React trial measures physical footprint through the last edit.

Built with Blood 0.0.25 on Apple M1 Pro, macOS 27.2.1. The control was 7,314,913 bytes. The candidate was 7,152,054 bytes. The scrubbed suite passed 1,700/1,700 with no lint findings. All 960 generated JavaScript comparisons matched. The 23 keyboard scenarios returned the same 95 replies as 4eb494d. Local integration checks passed for Playwright, Puppeteer and Selenium. The optional `make profiled` build for this candidate reported zero stale functions and 1,805 unprofiled functions.

- Candidate SHA-256 `df13c4cac04f79d5cd228c7095e88daf55a7bedf2f53bd2f2f361bf8f02b1d97`
- Control SHA-256 `aa6672aaa83d995352748b244435963c22a94a01aa2ddce656dc7983a9a7575e`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## December 30, 2026 · Crimson Agent 4eb494d

**Crimson 973/1,000 · Blood Browser 919/1,000 · Package gate blocked.** [Task ledger](jet-results.csv) · [Candidate 4eb494d](https://github.com/nyfeblade/crimson-agent/commit/4eb494de67201ddb89174b0b6ee9973ec8c6ed47) · [Control 32d5a21](https://github.com/nyfeblade/crimson-agent/commit/32d5a21f8737182cc10cd744817b9a698c37d876) · [Release rules](RELEASE-GATE.md)

This experimental macOS arm64 build and the control ran on the same hardware. The 1,000-task comparison uses fixed questions and answers, including unchanged public selectors. A separate response replay checks what Chromium extracted from the exact HTML Crimson received. This evidence covers the tested tasks and cannot establish compatibility with arbitrary websites.

**Timing.** Crimson was faster on 913 of 919 tasks both engines passed. On the separate warm workload, Crimson’s median was 3.26 ms. Those timings do not predict cold web requests.

**Answer quality.** Using only the frozen visible-text reference, Crimson matched 819/1,000 and Blood Browser matched 917/1,000. The build failed seven release checks.

**Separate Hydrogen checks.** The live field check matched on 40/40 first attempts, including 40 with work pending. On saved pages, Crimson opened the Community menu on 12/12 attempts. Across the six-action sessions, it completed 12/12 sequences and confirmed 72/72 planned transitions. Timers remained pending on 62 confirmed transitions.

### What counts as a correct answer

The score accepts either complete frozen reference, based on DOM content or rendered text. Session tasks also require a verified server-side sequence. One answer can match both references. All columns use the same first attempts.

| Workload | Crimson either | Blood Browser either | Crimson DOM | Blood Browser DOM | Crimson visible | Blood Browser visible |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Public reads (600) | 573 | 519 | 573 | 460 | 503 | 517 |
| App tasks (300) | 300 | 300 | 300 | 216 | 216 | 300 |
| Synthetic sessions (100) | 100 | 100 | 100 | 100 | 100 | 100 |
| Total (1,000) | 973 | 919 | 973 | 776 | 819 | 917 |

The ledger shows each reference match separately. Counting only `ok` would exclude 59 accepted Blood Browser web responses labeled `visible`. The app runner uses `ok` for either match. Of those app responses, 84 matched only the visible reference for Blood Browser. Neither reference measures screenshot fidelity. The later CSS-aware comparison uses a separate request on captured HTML.

### Visible text on frozen inputs

On the same 1,000 offline inputs, 4eb494d matched 844 normalized visible-text references with default reads and 1,000 with CSS-aware reads. The explicit mode gained 156 matches and lost 0. These diagnostics do not change the scored live comparison or package decision.

| Offline workload | Default | CSS-aware | Missing CSS | Clear matches |
| --- | ---: | ---: | ---: | ---: |
| Saved reads | 528/600 | 600/600 | 595 | 5/600 |
| Local app workflows | 216/300 | 300/300 | 120 | 180/300 |
| Synthetic sessions | 100/100 | 100/100 | 0 | 100/100 |
| Total | 844/1,000 | 1,000/1,000 | 715 | 285/1,000 |

Clear matches exclude final replies with warnings, pending signals, errors or empty results. Final replies had 715 warnings, 0 pending signals, 0 errors and 0 empty results. Crimson itself marked 1,000 final replies as unverified, including 285 clear matches. Earlier steps signaled pending work in 0 workflows. The local server verified 100/100 synthetic sessions. External stylesheet downloads were disabled. Text agreement cannot establish visual accuracy.

### Styled controls and covered targets

We embedded 15 local stylesheets into ten TodoMVC fixtures in memory and repeated 120 workflows. These altered inputs are separate from the 1,000 tasks. Crimson completed 110/110 expected click calls. The archived Chromium 161.0.8219.4 run used identical styled fixtures for the 60 click workflows, with ordinary Playwright clicks and no forced input.

| Workflow | Crimson matches | Clear matches | Prior Chromium |
| --- | ---: | ---: | ---: |
| Without clicks | 60/60 | 60/60 | Not repeated |
| With clicks | 60/60 | 60/60 | 60/60 |

Styled matches require the expected final visible answer and all planned actions. Clear styled matches exclude any pending signal or final warning. The repeated workflows used transparent checkboxes that received pointer hits in Chromium.

Separately, 48/48 synthetic cases agreed with headless Chromium 161.0.8219.4 on geometry and behavior. A match requires each box coordinate and dimension within 0.01 CSS pixels, plus the expected click or refusal and the final state.

| Synthetic control | Geometry | Full match | Activated | Refused as covered |
| --- | ---: | ---: | ---: | ---: |
| Uncovered | 24/24 | 24/24 | 24/24 | 0/24 |
| Covered | 24/24 | 24/24 | 0/24 | 24/24 |

### What strict reads withhold

This separate offline replay adds `requireSettled: true` to each CSS-aware final read. The 600 saved pages use JSONL. The local apps and test sessions use MCP. Earlier actions run unchanged. Every warning about unavailable stylesheets and every pending timer in a final reply should cause a refusal. The table counts one outcome per task. The original scores stay unchanged.

| Frozen inputs | Clear visible match | Other answer | Withheld for CSS | Withheld for pending work | Other failure |
| --- | ---: | ---: | ---: | ---: | ---: |
| Saved web pages | 5 | 0 | 595 | 0 | 0 |
| Local app workflows | 180 | 0 | 120 | 0 | 0 |
| Synthetic sessions | 100 | 0 | 0 | 0 | 0 |
| Total | 285 | 0 | 715 | 0 | 0 |

External stylesheet downloads were disabled. A refused read may have contained the right value. A clear match only verifies the requested output at the time of the read. It cannot prove that the page will remain unchanged.

Across 24 synthetic requests covering six read types, the guard withheld 17 provisional answers. It preserved all 7 other answers. Each unguarded reply matched the prior build byte for byte. The guard does not authorize actions, add a wait or download missing resources.

### JavaScript object semantics

On 711 additional checks against Node v24.22.2, the previous build matched 580 and this build matched 711. Of these, 650 combine a range of record sizes with ten variations on descriptors, inheritance and extensibility. The other 61 cover properties, proxies and related behavior. These checks carry no points in the main score.

### How the available styles affected strict reads

With the saved styles embedded, strict reads matched on all 120 previously withheld local app workflows. All 110 clicks succeeded. These modified inputs test the effect of supplying CSS. Their results stay separate from both 1,000-task scores.

The withheld web reads covered 375 distinct saved pages. We used a separate HTML parser to estimate the origin and count of the stylesheet links in their original markup. No CSS was fetched.

| Linked stylesheet inventory | Distinct pages |
| --- | ---: |
| Up to eight links on the page’s HTTPS origin | 279 |
| Up to eight links on one other HTTPS origin | 17 |
| Up to eight links across several HTTPS origins | 38 |
| More than eight links, all HTTPS | 41 |
| Other schemes, ports or unsupported URLs | 0 |
| No eligible links found by this parser | 0 |

The candidate requires an explicit grant for one HTTPS style origin and limits loading to eight anonymous requests and 2 MiB of CSS. A page that fits the link limits can still fail because of policy, redirects, response types, nested dependencies or changes after loading. This inventory cannot predict the number of live recoveries.

### Readiness and delayed changes

These separate, synthetic checks vary timer delays, frame ordering, promises and edits. JSONL and MCP exercise the same cases. The CLI uses a smaller subset. Each row counts a response as pending if the receipt reports unsettled work or the CLI warned about pending timers. Pending responses receive no credit even when the price happens to match. The expected final price is $24. A match describes the observed value and does not certify that the page has fully settled.

| Interface | Checks | Final value matched | Pending signal | Explicit error | Unflagged mismatch |
| --- | ---: | ---: | ---: | ---: | ---: |
| JSONL | 141 | 112 | 29 | 0 | 0 |
| MCP | 141 | 112 | 29 | 0 | 0 |
| CLI | 15 | 10 | 5 | 0 | 0 |

The engine matched 6/6 expected timer and animation-frame sequences. The repeating timer case returned an explicit not_ready with two timers outstanding. On four additional property descriptor probes, 4/4 matched Node and 0/4 improved on the prior profiled build. These development probes add no scored tasks.

A separate synthetic price grid uses 100 cases with hidden or stale prices and delayed updates. The two rows replay the same inputs. A warning counts as flagged even when the value matches. These checks cannot estimate the frequency of silent errors on arbitrary websites.

| Price check | Matched | Flagged | Refused | Silent mismatch |
| --- | ---: | ---: | ---: | ---: |
| Default | 80 | 20 | 0 | 0 |
| Explicit wait | 100 | 0 | 0 | 0 |

### Combined Enter experiment

One MCP call fills the field, dispatches Enter, then reads back the ordered labels. Each arm of this local comparison used a profiled executable. All six execution orders ran four times with 20 new workers and eight verified edits each. The timer excludes startup and the final memory query. Peak memory includes startup through the last edit. The ordinary three-call path remains the release check.

| Twenty React browsers | 1c3f23d, 3 calls | 4eb494d, 3 calls | 4eb494d, 1 call |
| --- | ---: | ---: | ---: |
| Verified edits | 3840 | 3840 | 3840 |
| Client calls per edit | 3 | 3 | 1 |
| Median elapsed ms | 6.058 | 5.887 | 5.309 |
| p95 elapsed ms | 10.246 | 10.463 | 9.495 |
| Max elapsed ms | 37.532 | 44.383 | 33.218 |
| Median CPU ms per edit | 2.872 | 2.827 | 2.737 |
| Mean CPU ms per edit | 2.920 | 2.858 | 2.783 |
| CPU p95 ms per edit | 3.328 | 3.225 | 3.239 |
| One core % per browser | 41.149 | 41.120 | 43.028 |
| Batch median ms | 56.558 | 55.461 | 51.537 |
| Batch p95 ms | 63.787 | 68.284 | 56.778 |
| Peak median MiB | 14.883 | 15.032 | 15.016 |
| Peak p95 MiB | 16.032 | 15.954 | 16.078 |
| Highest peak MiB | 17.032 | 16.610 | 17.032 |
| Peaks below 20 MiB out of 480 | 480 | 480 | 480 |

Median throughput across 20 workers was 2,829.1 edits/s on the prior profiled build, 2,884.9 on the new three-call path and 3,104.6 with one call. These local times include controller scheduling and verification. The agent cannot intervene between filling and submitting in the combined call.

On the same build, combining the calls changed the median by -9.82%, p95 by -9.25% and mean CPU cost by -2.64%. The combined call won 18/24 paired rounds by median elapsed time. CPU costs here are eight-edit averages per worker. Utilization is the median fraction of one core per worker over each group batch. A shorter batch can raise utilization even if CPU cost per edit falls.

### Enter and React performance

Twenty independent browser processes loaded a local React app. Each submitted eight edits. The targets are at most 18% of one core while editing, 20% loading, 1.8 ms of CPU per edit at both median and mean, and under 10 ms at both median and p95 elapsed time. Every edit required an exact match of the entire ordered list so far. The extended run checked 3,840 edits in 480 processes. 480/480 stayed below 20 MiB from startup through the last measurement.

| Measurement | Control | Candidate | Relative change |
| --- | ---: | ---: | ---: |
| Edit CPU, % of one core | 34.878 | 34.484 | -1.13% |
| Load CPU, % of one core | 35.395 | 32.804 | -7.32% |
| Edit CPU median, ms | 4.333 | 3.465 | -20.02% |
| Edit CPU mean, ms | 4.353 | 3.493 | -19.74% |
| Load CPU median, ms | 27.701 | 19.136 | -30.92% |
| Load CPU mean, ms | 28.092 | 19.749 | -29.70% |
| CPU series batch of 160 edits, ms | 100.249 | 80.853 | -19.35% |
| CPU series batch of 20 loads, ms | 79.501 | 59.730 | -24.87% |
| Sampled group peak per worker, MiB | 17.440 | 15.127 | -13.26% |
| Edit latency median, ms | 8.831 | 6.945 | -21.36% |
| Edit latency p95, ms | 14.645 | 11.995 | -18.09% |
| Batch of 160 edits, ms | 83.976 | 64.926 | -22.69% |
| Batch of 20 loads, ms | 78.479 | 60.469 | -22.95% |
| Loaded footprint, MiB | 14.811 | 13.708 | -7.45% |
| Lifetime peak median, MiB | 17.500 | 15.055 | -13.97% |
| Lifetime peak p95, MiB | 18.547 | 16.047 | -13.48% |
| Highest peak, MiB | 19.594 | 16.922 | -13.64% |
| Warm reads per second | 189.078 | 211.887 | +12.06% |
| Warm read median, ms | 3.666 | 3.259 | -11.10% |
| Warm read p95, ms | 15.743 | 13.984 | -11.17% |
| Warm RSS, MiB | 20.453 | 20.609 | +0.76% |

Counts include every slow response among the 3,840 individual edits per build.

| Build | Under 10 ms | Over 50 ms | Over 100 ms | p99 ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Control 32d5a21 | 2560 | 0 | 0 | 20.529 | 41.528 |
| Candidate | 3378 | 0 | 0 | 15.928 | 27.691 |

The process with the largest peak held 15.594 MiB after load. Median growth from load to the final sample was 1.406 MiB across 480 processes. These measurements include allocator behavior.

The CPU measurements use 18 rounds per build. Each batch divides total browser CPU time by 20 times the batch duration. The percentage shown is the median across batches. A shorter batch can raise this percentage even when each edit uses less CPU. The release rules check both. Latency and physical memory come from a separate series of 24 paired rounds. Warm reads use 729 saved tasks over three rotated rounds. Their RSS and individual browser footprints measure different things. The gate also checks for regressions against the control on CPU cost, elapsed time, memory and warm throughput.

In a separate 1,920-edit run per build, Enter accounted for 87.5% of action CPU. Its median CPU cost fell in 12/12 paired rounds. The last column is candidate elapsed time, median / p95.

| Operation | Control CPU ms | Candidate CPU ms | Candidate CPU share | Elapsed ms |
| --- | ---: | ---: | ---: | ---: |
| Fill | 0.417 | 0.252 | 11.2% | 1.48 / 4.22 |
| Enter | 3.099 | 2.372 | 87.5% | 3.77 / 6.60 |
| Read back | 0.037 | 0.032 | 1.3% | 1.10 / 3.51 |

One long-lived offline static browser processed 1,800 requests from three capture sets. It matched 1,797 projected answers and recorded 3 other results. Peak footprint was 17.203 MiB, compared with 17.219 MiB for the prior 1c3f23d experiment. Median request time was 3.179 ms versus 2.603 ms in that experiment. These are separate runs.

### How memory changes in a long session

Each run uses one fresh process and the local React task list. We compare the last scored executable and this candidate, both profile-optimized. The first workload adds an item, marks it complete and clears it. One original item remains after every cycle. The second workload keeps all 64 new items. The last two workloads keep the same list size. Four runs per build alternate execution order. Labels and list contents are checked after each action sequence.

The runner stops a session after a cycle if its physical high-water mark reaches 64 MiB. This can overshoot the threshold. Common checkpoint values use the last cycle that **all eight sessions** in a workload reached. Peak columns use each individual run’s actual end. The timing includes verification and uses process CPU time. All memory columns are MiB. These probes are separate from the 480-session release check.

| Workload | Commit | Finished | Common cycle | Loaded | At 8 | At 64 | At common | Median peak | Highest peak | CPU ms/cycle |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Add, check, remove | 1c3f23d | 4/4 | 256 | 13.27 | 14.16 | 15.05 | 17.00 | 17.00 | 17.11 | 5.04 |
| Add, check, remove | 4eb494d | 4/4 | 256 | 13.15 | 14.05 | 15.08 | 17.14 | 17.14 | 17.70 | 4.96 |
| Keep adding | 1c3f23d | 4/4 | 64 | 12.87 | 14.33 | 20.64 | 20.64 | 20.64 | 22.27 | 3.15 |
| Keep adding | 4eb494d | 4/4 | 64 | 12.67 | 14.15 | 19.01 | 19.01 | 19.01 | 20.31 | 3.11 |
| Toggle one item | 1c3f23d | 4/4 | 256 | 13.34 | 13.88 | 14.06 | 14.37 | 14.37 | 14.64 | 1.66 |
| Toggle one item | 4eb494d | 4/4 | 256 | 13.16 | 13.75 | 13.89 | 14.29 | 14.29 | 14.94 | 1.60 |
| Replace input | 1c3f23d | 4/4 | 256 | 13.27 | 13.39 | 13.39 | 13.39 | 13.39 | 14.13 | 0.11 |
| Replace input | 4eb494d | 4/4 | 256 | 13.16 | 13.28 | 13.28 | 13.28 | 13.28 | 13.53 | 0.11 |

At cycle 256, with just one remaining item, median footprint went from 17.00 to 17.14 MiB. The new build finished 4/4 runs of 256 cycles. With a growing list, the new build’s median Enter CPU went from 1.94 ms in the first eight additions to 4.01 ms in the final eight at the common checkpoint.

At least one tested long session reached or exceeded 20 MiB. Do not size a fleet using only the short benchmark.

Earlier profiled build 1c3f23d SHA-256 `bb1f342fa8dd9c4a2d3d7f8f4f77d030bc6d621cf1899c4c98651cdb9201a812`. The new build is the scored 4eb494d executable.

### Hydrogen storefront

**40/40** live first attempts matched all fields. **0/40** matched without a pending-work signal. This independent comparison contributes no points to the 1,000 tasks and does not affect the package gate. The previous profiled build 1c3f23d matched 40/40 in a separate run. Crimson returned usable live results on 40/40 attempts.

**Pending work.** 40/40 live attempts returned at least one primary response to inspect. 40 attempts signaled pending work during extraction, router checks or link reading. Of the 40 matching live attempts, 40 signaled pending work and 0 did not. The separate projected-label probe signaled pending work on 40 attempts. Script-disabled reads reported pending work on 0/40 attempts. These observations do not change the first-attempt score. A response without a pending signal does not establish that the page was fully settled.

| Route | Field matches | Matched with pending work | Matched without pending signal |
| --- | ---: | ---: | ---: |
| Home | 10/10 | 10 | 0 |
| Products | 10/10 | 10 | 0 |
| Snowboard | 10/10 | 10 | 0 |
| Privacy policy | 10/10 | 10 | 0 |

Playwright supplied 40/40 usable references with a 2xx response at the expected address. Main text matched a second observation on 40 of those pages. These samples cannot certify that all hydration or background work finished.

Ten rounds used four public routes. Each live match required initialization, the expected pathname, normalized body and main text, title, heading, sorted destinations with duplicates and the applicable price or policy fields. The separate script-disabled reads matched Chromium’s live body on 29/40 attempts. They do not count toward the live target. No cart write, sign-in or purchase was attempted.

| Mode | Route | Usable | Cold ms | After startup ms | RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crimson live | Home | 10/10 | 1,458.53 | 1,452.56 | 110.95 |
| Crimson live | Products | 10/10 | 1,514.24 | 1,506.99 | 110.81 |
| Crimson live | Snowboard | 10/10 | 1,545.96 | 1,537.14 | 112.41 |
| Crimson live | Privacy policy | 10/10 | 1,494.38 | 1,487.12 | 111.58 |
| Playwright / Chromium live | Home | 10/10 | 402.21 | 227.21 | 314.92 |
| Playwright / Chromium live | Products | 10/10 | 405.74 | 213.05 | 310.76 |
| Playwright / Chromium live | Snowboard | 10/10 | 456.54 | 268.76 | 316.61 |
| Playwright / Chromium live | Privacy policy | 10/10 | 398.14 | 218.42 | 305.25 |
| Crimson scripts disabled | Home | 10/10 | 199.45 | 188.78 | 18.18 |
| Crimson scripts disabled | Products | 10/10 | 211.22 | 200.86 | 18.05 |
| Crimson scripts disabled | Snowboard | 10/10 | 207.51 | 197.98 | 18.41 |
| Crimson scripts disabled | Privacy policy | 10/10 | 193.37 | 184.27 | 18.30 |

The timing and RSS columns use medians across usable responses, including provisional reads with pending work. Cold time includes process startup and network activity. RSS is a process-tree snapshot after the read. The clients made independent requests. Chromium used DOMContentLoaded. Live Crimson required the route and initialization checks. A dash means no usable measurement.

#### Field agreement with live Chromium

| Crimson mode | Route | Body | Main | Title | H1 | Destinations | Price | Former price | Policy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live | Home | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Live | Products | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Live | Snowboard | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — |
| Live | Privacy policy | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | 10/10 |
| Scripts disabled | Home | 9/10 | 9/10 | 10/10 | 10/10 | 9/10 | — | — | — |
| Scripts disabled | Products | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Scripts disabled | Snowboard | 0/10 | 0/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — |
| Scripts disabled | Privacy policy | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | 10/10 |

Fractions show matches over comparisons for which both values were present, including provisional responses. A dash means the field was unavailable or did not apply. Missing values never count as agreements. Static results measure separate script-disabled requests.

| Label policy | Page pairs | Reference anchors | Destinations matched | Extra | Normalized match | Spacing | Content |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default DOM text | 40/40 | 1330 | 1330 | 0 | 940 | 310 | 80 |
| CSS projection | 40/40 | 1330 | 1330 | 0 | 1330 | 0 | 0 |

Labels use Playwright innerText and matching absolute destinations in the same position. Expected anchors include all usable reference pages. Label matches do not establish clickability. Reference anchors were available for 40/40 Playwright attempts.

### Did a Hydrogen control work?

The Community footer button opened on **12/12** saved pages in Crimson and **12/12** in headless Chromium. Crimson reported the expected route and an initialized router on 12/12, with pending work on 12/12 initial reads. A stopped script can already have changed the page. A failed command is no guarantee that nothing happened.

This independent check used three saved captures of each of four routes at 390 × 844. Each successful action had to change `aria-expanded` from false to true and open the associated panel after a single click. Both engines used the saved HTML and JavaScript on loopback. Remote requests were blocked. The main stylesheet and route manifest were unavailable, so this measures logical state on incomplete snapshots. It cannot establish live behavior, visual fidelity or cart support.

Crimson made 12 manifest requests when the server returned HTTP 404. When we served an empty JSON object with HTTP 200, it made 12 requests and confirmed 12/12 opens. Neither test contributes points to the 40 live reads or the 1,000-task benchmark.

**Repeated interactions.** A separate replay on each of the same 12 captures opened and closed Community, Resources and Templates in order. We checked the expanded attribute and panel state after every action. Both engines completed every sequence. Crimson confirmed 72/72 planned transitions across 72 attempts and completed 12/12 sequences. Chromium confirmed 72/72 across 72 attempts and completed 12/12. Crimson reported pending timers on 62 confirmed transitions. The snapshots lack the stylesheet and route manifest. These are logical state checks, separate from the headline score.

#### Repeated actions and extra reads

On the same 12 saved pages, the previous profiled build 1c3f23d verified 72/72 planned menu changes and completed 12/12 sequences. The following checks use those captures again. They add no tasks to the main score.

| Check | Crimson transitions | Chromium transitions | Crimson sessions completed | Crimson sessions with warnings | Crimson sessions with pending timers at end |
| --- | ---: | ---: | ---: | ---: | ---: |
| Three extra reads after each transition | 72/72 | 72/72 | 12/12 | 12 | 10 |
| Three cycles per page without reloads | 72/72 | 72/72 | 4/4 | 4 | 2 |

The first check validated 216 extra Crimson state reads. The second used the first capture from each of four routes. The same 390 × 844 viewport and recorded modules were used throughout. These tests cover menu state. They do not test checkout or transactions.

The earlier failure involved size and scroll position. A ratio-only SVG inherited its drawing coordinates as a fixed size. Reflow above a focused control also moved it up the screen, bringing an observed section into view and triggering a request for missing data. The candidate resolves the SVG from the available width, anchors visible focused controls during reflow and allows deeper JavaScript calls while retaining an explicit error at the nesting limit.

### Offline documentation links

A separate offline control checked 4,259 links in 23 saved documents. Projected link reads reported warnings on 21 pages and 0 pages lacked at least one usable link result. Projected labels matched 4,259 individual labels and all labels on 23 pages. Default labels matched 4,226 labels and all labels on 18 pages. CSS projection corrected 33 labels and lost 0 previously matching labels. This set was used for development. These counts pair anchor destinations after URL parsing and removal of empty trailing fragments. Before normalization, 4,192 of 4,259 absolute URL strings matched when preserving duplicate destinations and ignoring order. Whole-body comparisons matched 23/23, with 1 mutually empty. The number of body replies marked unverified was 23/23.

### Historical Hydrogen CPU diagnostic · 6f907d8

These separate observations describe the older 6f907d8 binary. No current CPU comparison is implied.

A separate read-only diagnostic ran three fresh Crimson processes per route with the earlier executable after the head-to-head tests. It checked the route and initialized flag and matched the normalized body, main text, title, heading and link count to an earlier capture. The clock starts after the process handshake. Each column shows medians over successful checks.

| Route | Matched | Elapsed ms | CPU ms | One core % | Open and extract ms | Open CPU ms | Router checks and links CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| / | 3/3 | 1634.04 | 123.81 | 8.10 | 1632.84 | 122.74 | 1.03 |
| /products | 3/3 | 1689.01 | 139.55 | 8.35 | 1687.52 | 138.52 | 1.14 |
| /products/v2-snowboard | 3/3 | 1830.24 | 137.99 | 7.74 | 1828.85 | 136.63 | 1.24 |
| /policies/privacy-policy | 3/3 | 1537.73 | 113.59 | 7.64 | 1536.28 | 112.28 | 1.31 |
| All | 12/12 | 1644.03 | 128.08 | 7.92 | 1642.62 | 127.03 | 1.15 |

CPU includes the worker’s native networking, script execution and extraction. Elapsed time also includes waits and scheduling. Subtracting the two cannot isolate network time. The [HTTPS client](https://github.com/nyfeblade/crimson-agent/blob/6f907d838d0d51b80a98a476c23a919e3eb27159/apps/crimson-agent/https.c#L162-L188) limits a process to 16 request starts per rolling second. This diagnostic did not time rate-limit waits separately.


### Head-to-head benchmark

The original 1,000 questions use fixed expected answers. Scoring accepts a matching result even if background work remains. The local app and session clocks stop at the final read, before the runner checks the answer and verifies server state.  The 600 live reads cover 378 public URLs on 61 hosts with scripts disabled. The other 400 run locally. They cover 120 TodoMVC scenarios, 180 catalog, grid and inventory tasks, and five session workflows for each of 20 synthetic identities. The suite repeats workflows across these inputs. The separate saved-page control repeats each question three times.

Elapsed time in milliseconds shows median / p95 on tasks both engines answered correctly. The cold public reads include process creation, network and extraction. Blood Browser is version 0.1.12.

| Workload | Crimson | Blood Browser | Shared successes | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Live HTTPS | 573/600 | 519/600 | 519 | 146.02 / 399.18 | 419.02 / 689.81 |
| Local app workflows | 300/300 | 300/300 | 300 | 23.25 / 125.33 | 84.90 / 185.10 |
| Local authenticated workflows | 100/100 | 100/100 | 100 | 2.97 / 3.90 | 10.13 / 67.33 |
| Saved HTML (unscored) | 600/600 | 560/600 | 560 | 8.02 / 20.57 | 11.35 / 31.48 |

Crimson was faster on 913 of 919 shared successes. The previous run (1c3f23d) scored 972 for Crimson and 920 for Blood Browser. The number of public tasks moving from miss to pass was 1, and 0 moved from pass to miss. Live responses may change between runs. Crimson alone passed 54, Blood Browser alone passed 0 and both missed 27. Independent transfers succeeded on 378/378 URLs. Transfer time was 127.08 / 447.00 ms median / p95. Network measurements are separate from engine comparisons.

| Workload | Measure | Crimson median / p95 | Blood Browser median / p95 |
| --- | ---: | ---: | ---: |
| Live HTTPS | CPU ms | 19.96 / 39.00 | 123.05 / 148.91 |
| Saved HTML | CPU ms | 5.65 / 17.78 | 8.94 / 29.46 |
| Local apps | RSS MiB | 15.05 / 18.14 | 209.97 / 222.47 |
| Local sessions | RSS MiB | 5.58 / 5.94 | 25.27 / 205.47 |

The live runner requested a source copy from Crimson with `--with-source` to check the exact response offline. Its serialization time is included. Across the 519 live successes shared by both engines, median stdout was 224,582 bytes for Crimson and 1,088 for Blood Browser. The actual extracted answers were 1,100 and 1,077 bytes respectively. Reply sizes for live reads include the extra copy. These measurements do not count model tokens.

#### Where Blood Browser won

| Host | Question | Crimson result | Crimson ms | Blood Browser ms | Crimson CPU ms | Blood Browser CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| www.postgresql.org | crossrefs | ok | 608.28 | 514.48 | 17.99 | 127.66 |
| www.gov.uk | outline | ok | 599.19 | 471.48 | 18.49 | 121.71 |
| www.gov.uk | metadata | ok | 708.28 | 331.00 | 17.72 | 112.46 |
| www.gov.uk | list | ok | 596.90 | 553.27 | 16.43 | 117.25 |
| www.mozilla.org | metadata | ok | 389.20 | 378.14 | 16.01 | 116.33 |
| www.usps.com | links | ok | 665.83 | 443.38 | 19.97 | 123.08 |

The live tasks use independent requests. Lower process CPU alone does not guarantee a faster response. A mismatch against a saved answer can also reflect a changed page. Cases where neither engine passed remain in the ledger.

### How often a task succeeds within a time budget

Each deadline column counts correct results that arrived within the limit. All attempts stay in the denominator, including failures. Percentiles and maxima use successful attempts only. A cold live read includes the command and network. For local apps and synthetic sessions, cold adds that run’s client startup to navigation and the final read. We checked expected answers and server state after stopping the clock. A matching response may still have pending work. Ready starts with a running client and includes the page load. Neither local clock measures a single edit.

| Clock | Engine | Attempts | Correct | ≤5 ms | ≤10 ms | ≤20 ms | ≤100 ms | Median ms | p95 ms | p99 ms | Max ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live cold | Crimson | 600 | 573 | 0 | 0 | 0 | 100 | 147.112 | 469.31 | 665.834 | 794.576 |
| Live cold | Blood Browser | 600 | 519 | 0 | 0 | 0 | 0 | 419.024 | 689.807 | 910.626 | 8131.695 |
| App cold | Crimson | 300 | 300 | 0 | 6 | 88 | 270 | 28.396 | 129.758 | 141.885 | 150.876 |
| App ready | Crimson | 300 | 300 | 7 | 38 | 108 | 270 | 23.255 | 125.334 | 136.629 | 144.584 |
| App cold | Blood Browser | 300 | 300 | 0 | 0 | 0 | 202 | 90.308 | 190.474 | 201.333 | 209.979 |
| App ready | Blood Browser | 300 | 300 | 0 | 0 | 0 | 209 | 84.901 | 185.099 | 196.142 | 204.299 |
| Auth cold | Crimson | 100 | 100 | 0 | 100 | 100 | 100 | 8.144 | 9.219 | 9.575 | 9.734 |
| Auth ready | Crimson | 100 | 100 | 100 | 100 | 100 | 100 | 2.971 | 3.905 | 4.001 | 4.346 |
| Auth cold | Blood Browser | 100 | 100 | 0 | 0 | 80 | 99 | 15.495 | 72.622 | 73.108 | 271.654 |
| Auth ready | Blood Browser | 100 | 100 | 0 | 45 | 80 | 99 | 10.13 | 67.335 | 67.803 | 263.864 |

#### How concentrated are the misses?

A host or page counts once. Each column describes its results on the frozen public questions. A page may have changed since the answers were recorded. This table does not measure all features of a site.

| Engine | Unit | All passed | Some passed | None passed | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crimson | Hosts | 51 | 10 | 0 | 61 |
| Crimson | Pages | 356 | 9 | 13 | 378 |
| Blood Browser | Hosts | 38 | 22 | 1 | 61 |
| Blood Browser | Pages | 313 | 25 | 40 | 378 |

### Accuracy checks and limits

- Crimson missed 27 public tasks against frozen answers. Live statuses were 25 `mismatch`, 2 `no_match`. Same-response comparisons for those misses recorded 25 `exact`, 2 `selector_absent`. An exact replay match leaves the original miss unchanged. The release gate requires at least 599 exact answers out of 600 on the same responses. The only allowed exception is one selector absent in both browsers. Frozen reference misses still count against the score.
- Across all 600 tasks, Chromium agreed on 598 raw DOM answers. If the original answers are interpreted as visible text, 71 differ and 2 explicitly failed. For 598 captures with a visible-text reference, default Chromium-visible matches totaled 527 and CSS-projected matches totaled 598. Only the projection matched on 71 tasks and only the default matched on 0. The projection had a warning or pending signal on 593 matching answers. Another 2 tasks lacked a visible reference. Each same-response check runs without page scripts. These reads do not establish live JavaScript compatibility.
- Candidate and control 32d5a21 returned identical answer records on 600/600 independently captured web tasks and 400/400 interactive tasks. The candidate matched 598/600 fresh references and the control matched 598/600.
- 72/72 jQuery timing comparisons favored Crimson over Blood Browser. The jQuery median / p95 was 34.03 / 142.35 ms for Crimson and 84.80 / 192.61 ms for Blood Browser. Across task medians the count was 12/12.
- Matches against Node on targeted development probes were scope 15/16, script 46/46, accessor 140/140, matrix2 526/526, String search 6,720/6,720, Numeric character reads and length 408/408, Binary expressions and patterns 1,224/1,224. These cases do not measure general JavaScript support.
- Among 2 absent selectors, 2 separate caption and ordered-header probes matched Chromium, returning 23 rows in total. A matching table structure cannot independently verify the data. The original results remain unchanged.

Crimson timeout statuses on 600 live reads totaled 0.

Unscored Codex MCP checks. Validation log matched all three checks for local extraction, HTTPS title and origin denial. These checks do not affect scored results.

### Release decision

**Packaging stopped.** The candidate failed seven release checks. CPU percentages measure one core per browser with 20 browsers active.

| Check | Measured | Required |
| --- | ---: | ---: |
| Same HTML as Chromium, original selector | 598/600 | At least 599/600 |
| CPU while editing | 34.48388% | At most 18% |
| CPU while loading React | 32.80358% | At most 20% |
| Median CPU time per edit | 3.46528 ms | At most 1.8 ms |
| Mean CPU time per edit | 3.49343 ms | At most 1.8 ms |
| Edit latency p95 | 11.99500 ms | Under 10 ms |
| Median RSS during warm reads | 20.60938 MiB | At most 20.45312 MiB (paired control) |

The single-call Enter experiment is scored separately. Warm reads use resident set size. The React trial measures physical footprint through the last edit.

Built with Blood 0.0.25 on Apple M1 Pro, macOS 27.2.1. The control was 7,314,913 bytes. The candidate was 7,135,526 bytes. The scrubbed suite passed 1,696/1,696 with no lint findings. All 960 generated JavaScript comparisons matched. The 23 keyboard scenarios returned the same 95 replies as 1c3f23d. Local integration checks passed for Playwright, Puppeteer and Selenium. The optional `make profiled` build for this candidate reported zero stale functions and 1,802 unprofiled functions.

- Candidate SHA-256 `270124a00921becd8f4ef1ac9d28c21327fcb6662934ec5b3ba31abbfc056672`
- Control SHA-256 `aa6672aaa83d995352748b244435963c22a94a01aa2ddce656dc7983a9a7575e`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## December 30, 2026 · Crimson Agent 1c3f23d

**Crimson 972/1,000 · Blood Browser 920/1,000 · Package gate blocked.** [Task ledger](orbit-results.csv) · [Candidate 1c3f23d](https://github.com/nyfeblade/crimson-agent/commit/1c3f23da7e74ad889137daaa9005659504b93d91) · [Control 32d5a21](https://github.com/nyfeblade/crimson-agent/commit/32d5a21f8737182cc10cd744817b9a698c37d876) · [Release rules](RELEASE-GATE.md)

This experimental macOS arm64 build and the control ran on the same hardware. The 1,000-task comparison uses fixed questions and answers, including unchanged public selectors. A separate response replay checks what Chromium extracted from the exact HTML Crimson received. This evidence covers the tested tasks and cannot establish compatibility with arbitrary websites.

**Timing.** Crimson was faster on 913 of 920 tasks both engines passed. On the separate warm workload, Crimson’s median was 2.65 ms. Those timings do not predict cold web requests.

**Answer quality.** Using only the frozen visible-text reference, Crimson matched 818/1,000 and Blood Browser matched 918/1,000. The build failed seven release checks.

**Separate Hydrogen checks.** The live field check matched on 40/40 first attempts, including 40 with work pending. On saved pages, Crimson opened the Community menu on 12/12 attempts. Across the six-action sessions, it completed 12/12 sequences and confirmed 72/72 planned transitions. Timers remained pending on 62 confirmed transitions.

### What counts as a correct answer

The score accepts either complete frozen reference, based on DOM content or rendered text. Session tasks also require a verified server-side sequence. One answer can match both references. All columns use the same first attempts.

| Workload | Crimson either | Blood Browser either | Crimson DOM | Blood Browser DOM | Crimson visible | Blood Browser visible |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Public reads (600) | 572 | 521 | 572 | 462 | 502 | 519 |
| App tasks (300) | 300 | 299 | 300 | 215 | 216 | 299 |
| Synthetic sessions (100) | 100 | 100 | 100 | 100 | 100 | 100 |
| Total (1,000) | 972 | 920 | 972 | 777 | 818 | 918 |

The ledger shows each reference match separately. Counting only `ok` would exclude 59 accepted Blood Browser web responses labeled `visible`. The app runner uses `ok` for either match. Of those app responses, 84 matched only the visible reference for Blood Browser. Neither reference measures screenshot fidelity. The later CSS-aware comparison uses a separate request on captured HTML.

### Visible text on frozen inputs

On the same 1,000 offline inputs, 1c3f23d matched 844 normalized visible-text references with default reads and 1,000 with CSS-aware reads. The explicit mode gained 156 matches and lost 0. These diagnostics do not change the scored live comparison or package decision.

| Offline workload | Default | CSS-aware | Missing CSS | Clear matches |
| --- | ---: | ---: | ---: | ---: |
| Saved reads | 528/600 | 600/600 | 595 | 5/600 |
| Local app workflows | 216/300 | 300/300 | 120 | 180/300 |
| Synthetic sessions | 100/100 | 100/100 | 0 | 100/100 |
| Total | 844/1,000 | 1,000/1,000 | 715 | 285/1,000 |

Clear matches exclude final replies with warnings, pending signals, errors or empty results. Final replies had 715 warnings, 0 pending signals, 0 errors and 0 empty results. Crimson itself marked 1,000 final replies as unverified, including 285 clear matches. Earlier steps signaled pending work in 0 workflows. The local server verified 100/100 synthetic sessions. External stylesheet downloads were disabled. Text agreement cannot establish visual accuracy.

### Styled controls and covered targets

We embedded 15 local stylesheets into ten TodoMVC fixtures in memory and repeated 120 workflows. These altered inputs are separate from the 1,000 tasks. Crimson completed 110/110 expected click calls. The archived Chromium 161.0.8219.4 run used identical styled fixtures for the 60 click workflows, with ordinary Playwright clicks and no forced input.

| Workflow | Crimson matches | Clear matches | Prior Chromium |
| --- | ---: | ---: | ---: |
| Without clicks | 60/60 | 60/60 | Not repeated |
| With clicks | 60/60 | 60/60 | 60/60 |

Styled matches require the expected final visible answer and all planned actions. Clear styled matches exclude any pending signal or final warning. The repeated workflows used transparent checkboxes that received pointer hits in Chromium.

Separately, 48/48 synthetic cases agreed with headless Chromium 161.0.8219.4 on geometry and behavior. A match requires each box coordinate and dimension within 0.01 CSS pixels, plus the expected click or refusal and the final state.

| Synthetic control | Geometry | Full match | Activated | Refused as covered |
| --- | ---: | ---: | ---: | ---: |
| Uncovered | 24/24 | 24/24 | 24/24 | 0/24 |
| Covered | 24/24 | 24/24 | 0/24 | 24/24 |

### Readiness and delayed changes

These separate, synthetic checks vary timer delays, frame ordering, promises and edits. JSONL and MCP exercise the same cases. The CLI uses a smaller subset. Each row counts a response as pending if the receipt reports unsettled work or the CLI warned about pending timers. Pending responses receive no credit even when the price happens to match. The expected final price is $24. A match describes the observed value and does not certify that the page has fully settled.

| Interface | Checks | Final value matched | Pending signal | Explicit error | Unflagged mismatch |
| --- | ---: | ---: | ---: | ---: | ---: |
| JSONL | 141 | 112 | 29 | 0 | 0 |
| MCP | 141 | 112 | 29 | 0 | 0 |
| CLI | 15 | 10 | 5 | 0 | 0 |

The engine matched 6/6 expected timer and animation-frame sequences. The repeating timer case returned an explicit not_ready with two timers outstanding. On four additional property descriptor probes, 4/4 matched Node and 0/4 improved on the prior profiled build. These development probes add no scored tasks.

A separate synthetic price grid uses 100 cases with hidden or stale prices and delayed updates. The two rows replay the same inputs. A warning counts as flagged even when the value matches. These checks cannot estimate the frequency of silent errors on arbitrary websites.

| Price check | Matched | Flagged | Refused | Silent mismatch |
| --- | ---: | ---: | ---: | ---: |
| Default | 80 | 20 | 0 | 0 |
| Explicit wait | 100 | 0 | 0 | 0 |

### Combined Enter experiment

One MCP call fills the field, dispatches Enter, then reads back the ordered labels. Each arm of this local comparison used a profiled executable. All six execution orders ran four times with 20 new workers and eight verified edits each. The timer excludes startup and the final memory query. Peak memory includes startup through the last edit. The ordinary three-call path remains the release check.

| Twenty React browsers | b45d682, 3 calls | 1c3f23d, 3 calls | 1c3f23d, 1 call |
| --- | ---: | ---: | ---: |
| Verified edits | 3840 | 3840 | 3840 |
| Client calls per edit | 3 | 3 | 1 |
| Median elapsed ms | 5.397 | 4.999 | 4.628 |
| p95 elapsed ms | 8.856 | 9.134 | 8.621 |
| Max elapsed ms | 39.848 | 42.589 | 36.148 |
| Median CPU ms per edit | 2.657 | 2.555 | 2.418 |
| Mean CPU ms per edit | 2.680 | 2.613 | 2.521 |
| CPU p95 ms per edit | 3.110 | 3.108 | 3.179 |
| One core % per browser | 41.094 | 42.827 | 44.174 |
| Batch median ms | 51.755 | 49.124 | 46.083 |
| Batch p95 ms | 57.475 | 54.879 | 55.606 |
| Peak median MiB | 14.868 | 14.844 | 14.813 |
| Peak p95 MiB | 16.110 | 16.078 | 16.094 |
| Highest peak MiB | 17.172 | 17.047 | 16.563 |
| Peaks below 20 MiB out of 480 | 480 | 480 | 480 |

Median throughput across 20 workers was 3,091.8 edits/s on the prior profiled build, 3,257.1 on the new three-call path and 3,472.0 with one call. These local times include controller scheduling and verification. The agent cannot intervene between filling and submitting in the combined call.

On the same build, combining the calls changed the median by -7.41%, p95 by -5.62% and mean CPU cost by -3.50%. The combined call won 16/24 paired rounds by median elapsed time. CPU costs here are eight-edit averages per worker. Utilization is the median fraction of one core per worker over each group batch. A shorter batch can raise utilization even if CPU cost per edit falls.

### Enter and React performance

Twenty independent browser processes loaded a local React app. Each submitted eight edits. The targets are at most 18% of one core while editing, 20% loading, 1.8 ms of CPU per edit at both median and mean, and under 10 ms at both median and p95 elapsed time. Every edit required an exact match of the entire ordered list so far. The extended run checked 3,840 edits in 480 processes. 480/480 stayed below 20 MiB from startup through the last measurement.

| Measurement | Control | Candidate | Relative change |
| --- | ---: | ---: | ---: |
| Edit CPU, % of one core | 36.641 | 35.337 | -3.56% |
| Load CPU, % of one core | 36.177 | 32.423 | -10.38% |
| Edit CPU median, ms | 4.209 | 3.414 | -18.90% |
| Edit CPU mean, ms | 4.240 | 3.441 | -18.84% |
| Load CPU median, ms | 24.295 | 16.621 | -31.59% |
| Load CPU mean, ms | 25.117 | 17.662 | -29.68% |
| CPU series batch of 160 edits, ms | 93.832 | 78.840 | -15.98% |
| CPU series batch of 20 loads, ms | 69.092 | 54.070 | -21.74% |
| Sampled group peak per worker, MiB | 17.450 | 14.968 | -14.22% |
| Edit latency median, ms | 7.576 | 5.954 | -21.40% |
| Edit latency p95, ms | 13.090 | 10.068 | -23.09% |
| Batch of 160 edits, ms | 72.136 | 57.317 | -20.54% |
| Batch of 20 loads, ms | 69.555 | 53.486 | -23.10% |
| Loaded footprint, MiB | 14.757 | 13.543 | -8.23% |
| Lifetime peak median, MiB | 17.641 | 14.719 | -16.56% |
| Lifetime peak p95, MiB | 18.500 | 16.094 | -13.01% |
| Highest peak, MiB | 19.110 | 16.329 | -14.55% |
| Warm reads per second | 229.070 | 257.767 | +12.53% |
| Warm read median, ms | 2.962 | 2.646 | -10.66% |
| Warm read p95, ms | 13.004 | 11.541 | -11.26% |
| Warm RSS, MiB | 20.359 | 20.484 | +0.61% |

Counts include every slow response among the 3,840 individual edits per build.

| Build | Under 10 ms | Over 50 ms | Over 100 ms | p99 ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Control 32d5a21 | 3083 | 0 | 0 | 17.443 | 28.886 |
| Candidate | 3638 | 0 | 0 | 12.816 | 33.247 |

The process with the largest peak held 15.032 MiB after load. Median growth from load to the final sample was 1.422 MiB across 480 processes. These measurements include allocator behavior.

The CPU measurements use 18 rounds per build. Each batch divides total browser CPU time by 20 times the batch duration. The percentage shown is the median across batches. A shorter batch can raise this percentage even when each edit uses less CPU. The release rules check both. Latency and physical memory come from a separate series of 24 paired rounds. Warm reads use 729 saved tasks over three rotated rounds. Their RSS and individual browser footprints measure different things. The gate also checks for regressions against the control on CPU cost, elapsed time, memory and warm throughput.

In a separate 1,920-edit run per build, Enter accounted for 87.6% of action CPU. Its median CPU cost fell in 12/12 paired rounds. The last column is candidate elapsed time, median / p95.

| Operation | Control CPU ms | Candidate CPU ms | Candidate CPU share | Elapsed ms |
| --- | ---: | ---: | ---: | ---: |
| Fill | 0.376 | 0.213 | 11.1% | 1.38 / 3.69 |
| Enter | 2.739 | 2.141 | 87.6% | 3.26 / 6.31 |
| Read back | 0.034 | 0.029 | 1.3% | 0.98 / 3.13 |

One long-lived offline static browser processed 1,800 requests from three capture sets. It matched 1,797 projected answers and recorded 3 other results. Peak footprint was 17.219 MiB, compared with 17.203 MiB for the prior b45d682 experiment. Median request time was 2.603 ms versus 2.791 ms in that experiment. These are separate runs.

### How memory changes in a long session

Each run uses one fresh process and the local React task list. We compare the last scored executable and this candidate, both profile-optimized. The first workload adds an item, marks it complete and clears it. One original item remains after every cycle. The second workload keeps all 64 new items. The last two workloads keep the same list size. Four runs per build alternate execution order. Labels and list contents are checked after each action sequence.

The runner stops a session after a cycle if its physical high-water mark reaches 64 MiB. This can overshoot the threshold. Common checkpoint values use the last cycle that **all eight sessions** in a workload reached. Peak columns use each individual run’s actual end. The timing includes verification and uses process CPU time. All memory columns are MiB. These probes are separate from the 480-session release check.

| Workload | Commit | Finished | Common cycle | Loaded | At 8 | At 64 | At common | Median peak | Highest peak | CPU ms/cycle |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Add, check, remove | b45d682 | 4/4 | 256 | 13.23 | 14.06 | 14.73 | 16.48 | 16.48 | 16.56 | 4.15 |
| Add, check, remove | 1c3f23d | 4/4 | 256 | 13.26 | 14.09 | 14.73 | 16.50 | 16.50 | 17.05 | 4.08 |
| Keep adding | b45d682 | 4/4 | 64 | 12.79 | 14.05 | 20.17 | 20.17 | 20.17 | 20.64 | 2.59 |
| Keep adding | 1c3f23d | 4/4 | 64 | 12.77 | 14.03 | 20.19 | 20.19 | 20.19 | 20.19 | 2.53 |
| Toggle one item | b45d682 | 4/4 | 256 | 13.23 | 13.80 | 13.92 | 14.09 | 14.09 | 14.17 | 1.35 |
| Toggle one item | 1c3f23d | 4/4 | 256 | 13.27 | 13.80 | 13.94 | 14.16 | 14.16 | 14.19 | 1.35 |
| Replace input | b45d682 | 4/4 | 256 | 13.22 | 13.36 | 13.36 | 13.37 | 13.37 | 13.38 | 0.09 |
| Replace input | 1c3f23d | 4/4 | 256 | 13.27 | 13.39 | 13.39 | 13.39 | 13.39 | 13.41 | 0.09 |

At cycle 256, with just one remaining item, median footprint went from 16.48 to 16.50 MiB. The new build finished 4/4 runs of 256 cycles. With a growing list, the new build’s median Enter CPU went from 1.57 ms in the first eight additions to 3.29 ms in the final eight at the common checkpoint.

At least one tested long session reached or exceeded 20 MiB. Do not size a fleet using only the short benchmark.

Earlier profiled build b45d682 SHA-256 `58dab3600404fc14e1fc3137dff99cae5cfd164ce690bd9bed179cc8e75f53e8`. The new build is the scored 1c3f23d executable.

### Hydrogen storefront

**40/40** live first attempts matched all fields. **0/40** matched without a pending-work signal. This independent comparison contributes no points to the 1,000 tasks and does not affect the package gate. The previous profiled build b45d682 matched 40/40 in a separate run. Crimson returned usable live results on 40/40 attempts.

**Pending work.** 40/40 live attempts returned at least one primary response to inspect. 40 attempts signaled pending work during extraction, router checks or link reading. Of the 40 matching live attempts, 40 signaled pending work and 0 did not. The separate projected-label probe signaled pending work on 40 attempts. Script-disabled reads reported pending work on 0/40 attempts. These observations do not change the first-attempt score. A response without a pending signal does not establish that the page was fully settled.

| Route | Field matches | Matched with pending work | Matched without pending signal |
| --- | ---: | ---: | ---: |
| Home | 10/10 | 10 | 0 |
| Products | 10/10 | 10 | 0 |
| Snowboard | 10/10 | 10 | 0 |
| Privacy policy | 10/10 | 10 | 0 |

Playwright supplied 40/40 usable references with a 2xx response at the expected address. Main text matched a second observation on 40 of those pages. These samples cannot certify that all hydration or background work finished.

Ten rounds used four public routes. Each live match required initialization, the expected pathname, normalized body and main text, title, heading, sorted destinations with duplicates and the applicable price or policy fields. The separate script-disabled reads matched Chromium’s live body on 28/40 attempts. They do not count toward the live target. No cart write, sign-in or purchase was attempted.

| Mode | Route | Usable | Cold ms | After startup ms | RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crimson live | Home | 10/10 | 1,569.96 | 1,560.55 | 111.34 |
| Crimson live | Products | 10/10 | 1,571.81 | 1,560.60 | 111.26 |
| Crimson live | Snowboard | 10/10 | 1,576.33 | 1,566.02 | 113.25 |
| Crimson live | Privacy policy | 10/10 | 1,519.96 | 1,509.13 | 111.50 |
| Playwright / Chromium live | Home | 10/10 | 407.26 | 234.59 | 314.61 |
| Playwright / Chromium live | Products | 10/10 | 388.41 | 224.47 | 313.25 |
| Playwright / Chromium live | Snowboard | 10/10 | 407.10 | 224.71 | 315.49 |
| Playwright / Chromium live | Privacy policy | 10/10 | 391.06 | 217.91 | 300.26 |
| Crimson scripts disabled | Home | 10/10 | 196.88 | 187.79 | 17.88 |
| Crimson scripts disabled | Products | 10/10 | 198.73 | 187.17 | 18.13 |
| Crimson scripts disabled | Snowboard | 10/10 | 219.08 | 207.46 | 18.27 |
| Crimson scripts disabled | Privacy policy | 10/10 | 196.33 | 185.10 | 18.20 |

The timing and RSS columns use medians across usable responses, including provisional reads with pending work. Cold time includes process startup and network activity. RSS is a process-tree snapshot after the read. The clients made independent requests. Chromium used DOMContentLoaded. Live Crimson required the route and initialization checks. A dash means no usable measurement.

#### Field agreement with live Chromium

| Crimson mode | Route | Body | Main | Title | H1 | Destinations | Price | Former price | Policy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live | Home | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Live | Products | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Live | Snowboard | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — |
| Live | Privacy policy | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | 10/10 |
| Scripts disabled | Home | 8/10 | 8/10 | 10/10 | 10/10 | 8/10 | — | — | — |
| Scripts disabled | Products | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Scripts disabled | Snowboard | 0/10 | 0/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — |
| Scripts disabled | Privacy policy | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | 10/10 |

Fractions show matches over comparisons for which both values were present, including provisional responses. A dash means the field was unavailable or did not apply. Missing values never count as agreements. Static results measure separate script-disabled requests.

| Label policy | Page pairs | Reference anchors | Destinations matched | Extra | Normalized match | Spacing | Content |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default DOM text | 40/40 | 1330 | 1330 | 0 | 940 | 310 | 80 |
| CSS projection | 40/40 | 1330 | 1330 | 0 | 1330 | 0 | 0 |

Labels use Playwright innerText and matching absolute destinations in the same position. Expected anchors include all usable reference pages. Label matches do not establish clickability. Reference anchors were available for 40/40 Playwright attempts.

### Did a Hydrogen control work?

The Community footer button opened on **12/12** saved pages in Crimson and **12/12** in headless Chromium. Crimson reported the expected route and an initialized router on 12/12, with pending work on 12/12 initial reads. A stopped script can already have changed the page. A failed command is no guarantee that nothing happened.

This independent check used three saved captures of each of four routes at 390 × 844. Each successful action had to change `aria-expanded` from false to true and open the associated panel after a single click. Both engines used the saved HTML and JavaScript on loopback. Remote requests were blocked. The main stylesheet and route manifest were unavailable, so this measures logical state on incomplete snapshots. It cannot establish live behavior, visual fidelity or cart support.

Crimson made 12 manifest requests when the server returned HTTP 404. When we served an empty JSON object with HTTP 200, it made 12 requests and confirmed 12/12 opens. Neither test contributes points to the 40 live reads or the 1,000-task benchmark.

**Repeated interactions.** A separate replay on each of the same 12 captures opened and closed Community, Resources and Templates in order. We checked the expanded attribute and panel state after every action. Both engines completed every sequence. Crimson confirmed 72/72 planned transitions across 72 attempts and completed 12/12 sequences. Chromium confirmed 72/72 across 72 attempts and completed 12/12. Crimson reported pending timers on 62 confirmed transitions. The snapshots lack the stylesheet and route manifest. These are logical state checks, separate from the headline score.

#### Repeated actions and extra reads

On the same 12 saved pages, the previous profiled build b45d682 verified 24/72 planned menu changes and completed 0/12 sequences. The following checks use those captures again. They add no tasks to the main score.

| Check | Crimson transitions | Chromium transitions | Crimson sessions completed | Crimson sessions with warnings | Crimson sessions with pending timers at end |
| --- | ---: | ---: | ---: | ---: | ---: |
| Three extra reads after each transition | 72/72 | 72/72 | 12/12 | 12 | 10 |
| Three cycles per page without reloads | 72/72 | 72/72 | 4/4 | 4 | 2 |

The first check validated 216 extra Crimson state reads. The second used the first capture from each of four routes. The same 390 × 844 viewport and recorded modules were used throughout. These tests cover menu state. They do not test checkout or transactions.

The earlier failure involved size and scroll position. A ratio-only SVG inherited its drawing coordinates as a fixed size. Reflow above a focused control also moved it up the screen, bringing an observed section into view and triggering a request for missing data. The candidate resolves the SVG from the available width, anchors visible focused controls during reflow and allows deeper JavaScript calls while retaining an explicit error at the nesting limit.

### Offline documentation links

A separate offline control checked 4,259 links in 23 saved documents. Projected link reads reported warnings on 21 pages and 0 pages lacked at least one usable link result. Projected labels matched 4,259 individual labels and all labels on 23 pages. Default labels matched 4,226 labels and all labels on 18 pages. CSS projection corrected 33 labels and lost 0 previously matching labels. This set was used for development. These counts pair anchor destinations after URL parsing and removal of empty trailing fragments. Before normalization, 4,192 of 4,259 absolute URL strings matched when preserving duplicate destinations and ignoring order. Whole-body comparisons matched 23/23, with 1 mutually empty. The number of body replies marked unverified was 23/23.

### Historical Hydrogen CPU diagnostic · 6f907d8

These separate observations describe the older 6f907d8 binary. No current CPU comparison is implied.

A separate read-only diagnostic ran three fresh Crimson processes per route with the earlier executable after the head-to-head tests. It checked the route and initialized flag and matched the normalized body, main text, title, heading and link count to an earlier capture. The clock starts after the process handshake. Each column shows medians over successful checks.

| Route | Matched | Elapsed ms | CPU ms | One core % | Open and extract ms | Open CPU ms | Router checks and links CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| / | 3/3 | 1634.04 | 123.81 | 8.10 | 1632.84 | 122.74 | 1.03 |
| /products | 3/3 | 1689.01 | 139.55 | 8.35 | 1687.52 | 138.52 | 1.14 |
| /products/v2-snowboard | 3/3 | 1830.24 | 137.99 | 7.74 | 1828.85 | 136.63 | 1.24 |
| /policies/privacy-policy | 3/3 | 1537.73 | 113.59 | 7.64 | 1536.28 | 112.28 | 1.31 |
| All | 12/12 | 1644.03 | 128.08 | 7.92 | 1642.62 | 127.03 | 1.15 |

CPU includes the worker’s native networking, script execution and extraction. Elapsed time also includes waits and scheduling. Subtracting the two cannot isolate network time. The [HTTPS client](https://github.com/nyfeblade/crimson-agent/blob/6f907d838d0d51b80a98a476c23a919e3eb27159/apps/crimson-agent/https.c#L162-L188) limits a process to 16 request starts per rolling second. This diagnostic did not time rate-limit waits separately.


### Head-to-head benchmark

The original 1,000 questions use fixed expected answers. Scoring accepts a matching result even if background work remains. The local app and session clocks stop at the final read, before the runner checks the answer and verifies server state.  The 600 live reads cover 378 public URLs on 61 hosts with scripts disabled. The other 400 run locally. They cover 120 TodoMVC scenarios, 180 catalog, grid and inventory tasks, and five session workflows for each of 20 synthetic identities. The suite repeats workflows across these inputs. The separate saved-page control repeats each question three times.

Elapsed time in milliseconds shows median / p95 on tasks both engines answered correctly. The cold public reads include process creation, network and extraction. Blood Browser is version 0.1.12.

| Workload | Crimson | Blood Browser | Shared successes | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Live HTTPS | 572/600 | 521/600 | 521 | 144.61 / 313.53 | 373.67 / 636.26 |
| Local app workflows | 300/300 | 299/300 | 299 | 19.96 / 121.12 | 74.73 / 180.29 |
| Local authenticated workflows | 100/100 | 100/100 | 100 | 2.81 / 3.55 | 8.65 / 60.74 |
| Saved HTML (unscored) | 600/600 | 560/600 | 560 | 6.88 / 17.36 | 9.57 / 27.10 |

Crimson was faster on 913 of 920 shared successes. The previous run (b45d682) scored 972 for Crimson and 921 for Blood Browser. The number of public tasks moving from miss to pass was 0, and 0 moved from pass to miss. Live responses may change between runs. Crimson alone passed 52, Blood Browser alone passed 0 and both missed 28. Independent transfers succeeded on 378/378 URLs. Transfer time was 117.65 / 332.98 ms median / p95. Network measurements are separate from engine comparisons.

| Workload | Measure | Crimson median / p95 | Blood Browser median / p95 |
| --- | ---: | ---: | ---: |
| Live HTTPS | CPU ms | 17.37 / 33.07 | 105.83 / 126.51 |
| Saved HTML | CPU ms | 4.86 / 15.05 | 7.52 / 25.00 |
| Local apps | RSS MiB | 14.88 / 17.83 | 207.83 / 220.91 |
| Local sessions | RSS MiB | 5.55 / 5.83 | 25.27 / 200.58 |

The live runner requested a source copy from Crimson with `--with-source` to check the exact response offline. Its serialization time is included. Across the 521 live successes shared by both engines, median stdout was 224,806 bytes for Crimson and 1,094 for Blood Browser. The actual extracted answers were 1,132 and 1,077 bytes respectively. Reply sizes for live reads include the extra copy. These measurements do not count model tokens.

#### Where Blood Browser won

| Host | Question | Crimson result | Crimson ms | Blood Browser ms | Crimson CPU ms | Blood Browser CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| www.figma.com | images | ok | 755.42 | 542.50 | 29.85 | 110.83 |
| ourworldindata.org | index | ok | 617.65 | 388.93 | 16.93 | 95.91 |
| www.mozilla.org | links | ok | 362.91 | 275.16 | 14.12 | 95.31 |
| html.spec.whatwg.org | examples | ok | 417.24 | 397.48 | 28.14 | 116.31 |
| www.gov.uk | links | ok | 583.77 | 535.94 | 16.20 | 105.24 |
| ourworldindata.org | hierarchy | ok | 608.85 | 381.61 | 15.81 | 101.09 |
| www.mozilla.org | metadata | ok | 313.53 | 310.28 | 14.22 | 101.55 |

The live tasks use independent requests. Lower process CPU alone does not guarantee a faster response. A mismatch against a saved answer can also reflect a changed page. Cases where neither engine passed remain in the ledger.

### How often a task succeeds within a time budget

Each deadline column counts correct results that arrived within the limit. All attempts stay in the denominator, including failures. Percentiles and maxima use successful attempts only. A cold live read includes the command and network. For local apps and synthetic sessions, cold adds that run’s client startup to navigation and the final read. We checked expected answers and server state after stopping the clock. A matching response may still have pending work. Ready starts with a running client and includes the page load. Neither local clock measures a single edit.

| Clock | Engine | Attempts | Correct | ≤5 ms | ≤10 ms | ≤20 ms | ≤100 ms | Median ms | p95 ms | p99 ms | Max ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live cold | Crimson | 600 | 572 | 0 | 0 | 0 | 121 | 145.988 | 396.363 | 648.985 | 2315.531 |
| Live cold | Blood Browser | 600 | 521 | 0 | 0 | 0 | 0 | 373.674 | 636.262 | 785.388 | 1296.02 |
| App cold | Crimson | 300 | 300 | 0 | 12 | 99 | 270 | 24.399 | 125.411 | 141.311 | 149.517 |
| App ready | Crimson | 300 | 300 | 11 | 54 | 152 | 270 | 19.965 | 120.941 | 136.842 | 144.754 |
| App cold | Blood Browser | 300 | 299 | 0 | 0 | 0 | 214 | 79.922 | 184.798 | 191.95 | 196.32 |
| App ready | Blood Browser | 300 | 299 | 0 | 0 | 0 | 241 | 74.733 | 180.292 | 187.289 | 191.64 |
| Auth cold | Crimson | 100 | 100 | 0 | 100 | 100 | 100 | 7.395 | 8.412 | 8.635 | 9.28 |
| Auth ready | Crimson | 100 | 100 | 100 | 100 | 100 | 100 | 2.809 | 3.552 | 3.748 | 3.754 |
| Auth cold | Blood Browser | 100 | 100 | 0 | 0 | 80 | 99 | 13.419 | 65.649 | 69.793 | 498.164 |
| Auth ready | Blood Browser | 100 | 100 | 0 | 79 | 80 | 99 | 8.654 | 60.738 | 64.883 | 492.629 |

#### How concentrated are the misses?

A host or page counts once. Each column describes its results on the frozen public questions. A page may have changed since the answers were recorded. This table does not measure all features of a site.

| Engine | Unit | All passed | Some passed | None passed | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crimson | Hosts | 51 | 10 | 0 | 61 |
| Crimson | Pages | 355 | 10 | 13 | 378 |
| Blood Browser | Hosts | 38 | 22 | 1 | 61 |
| Blood Browser | Pages | 314 | 25 | 39 | 378 |

### Accuracy checks and limits

- Crimson missed 28 public tasks against frozen answers. Live statuses were 26 `mismatch`, 2 `no_match`. Same-response comparisons for those misses recorded 26 `exact`, 2 `selector_absent`. An exact replay match leaves the original miss unchanged. The release gate requires at least 599 exact answers out of 600 on the same responses. The only allowed exception is one selector absent in both browsers. Frozen reference misses still count against the score.
- Across all 600 tasks, Chromium agreed on 598 raw DOM answers. If the original answers are interpreted as visible text, 71 differ and 2 explicitly failed. For 598 captures with a visible-text reference, default Chromium-visible matches totaled 527 and CSS-projected matches totaled 598. Only the projection matched on 71 tasks and only the default matched on 0. The projection had a warning or pending signal on 593 matching answers. Another 2 tasks lacked a visible reference. Each same-response check runs without page scripts. These reads do not establish live JavaScript compatibility.
- Candidate and control 32d5a21 returned identical answer records on 600/600 independently captured web tasks and 400/400 interactive tasks. The candidate matched 598/600 fresh references and the control matched 598/600.
- 72/72 jQuery timing comparisons favored Crimson over Blood Browser. The jQuery median / p95 was 28.55 / 143.01 ms for Crimson and 74.52 / 187.77 ms for Blood Browser. Across task medians the count was 12/12.
- Matches against Node on targeted development probes were scope 15/16, script 46/46, accessor 140/140, matrix2 526/526, String search 6,720/6,720, Numeric character reads and length 408/408, Binary expressions and patterns 1,224/1,224. These cases do not measure general JavaScript support.
- Among 2 absent selectors, 2 separate caption and ordered-header probes matched Chromium, returning 23 rows in total. A matching table structure cannot independently verify the data. The original results remain unchanged.

Crimson timeout statuses on 600 live reads totaled 0.

Unscored Codex MCP checks. Validation log matched all three checks for local extraction, HTTPS title and origin denial. These checks do not affect scored results.

### Release decision

**Packaging stopped.** Seven checks missed their thresholds. CPU percentages measure one core per browser with 20 browsers active.

| Check | Measured | Required |
| --- | ---: | ---: |
| Same HTML as Chromium, original selector | 598/600 | At least 599/600 |
| CPU while editing | 35.34% | At most 18% |
| CPU while loading React | 32.42% | At most 20% |
| Median CPU time per edit | 3.414 ms | At most 1.8 ms |
| Mean CPU time per edit | 3.441 ms | At most 1.8 ms |
| Edit latency, p95 | 10.068 ms | Under 10 ms |
| Warm read process, median RSS | 20.4844 MiB | At most 20.3594 MiB in the paired control |

The two missing selectors count against coverage even though Chromium also missed them. The faster one-call Enter experiment is scored separately. The memory comparison here uses resident set size during warm reads. The React test separately measures peak physical footprint.

Built with Blood 0.0.25 on Apple M1 Pro, macOS 27.2.1. The control was 7,314,913 bytes. The candidate was 7,152,038 bytes. The scrubbed suite passed 1,690/1,690 with no lint findings. All 960 generated JavaScript comparisons matched. The 23 keyboard scenarios returned the same 95 replies as b45d682. Local integration checks passed for Playwright, Puppeteer and Selenium. The optional `make profiled` build for this candidate reported zero stale functions and 1,802 unprofiled functions.

- Candidate SHA-256 `bb1f342fa8dd9c4a2d3d7f8f4f77d030bc6d621cf1899c4c98651cdb9201a812`
- Control SHA-256 `aa6672aaa83d995352748b244435963c22a94a01aa2ddce656dc7983a9a7575e`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## December 30, 2026 · Crimson Agent b45d682

**Crimson 972/1,000 · Blood Browser 921/1,000 · Package gate blocked.** [Task ledger](fair-results.csv) · [Candidate b45d682](https://github.com/nyfeblade/crimson-agent/commit/b45d6823e1fe6c50348a9651ebb8c03452efe878) · [Control 32d5a21](https://github.com/nyfeblade/crimson-agent/commit/32d5a21f8737182cc10cd744817b9a698c37d876) · [Release rules](RELEASE-GATE.md)

This experimental macOS arm64 build and the control ran on the same hardware. The 1,000-task comparison uses fixed questions and answers, including unchanged public selectors. A separate response replay checks what Chromium extracted from the exact HTML Crimson received. This evidence covers the tested tasks and cannot establish compatibility with arbitrary websites.

**Timing.** Crimson was faster on 915 of 921 tasks both engines passed. On the separate warm workload, Crimson’s median was 3.05 ms. Those timings do not predict cold web requests.

**Answer quality.** Using only the frozen visible-text reference, Crimson matched 818/1,000 and Blood Browser matched 919/1,000. The Hydrogen field check matched on 40/40 first attempts, including 40 with work pending. Crimson opened the Community menu on 12/12 saved pages. In a separate six-action replay, it completed 0/12 sequences. The package gate blocked this candidate.

### What counts as a correct answer

The score accepts either complete frozen reference, based on DOM content or rendered text. Session tasks also require a verified server-side sequence. One answer can match both references. All columns use the same first attempts.

| Workload | Crimson either | Blood Browser either | Crimson DOM | Blood Browser DOM | Crimson visible | Blood Browser visible |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Public reads (600) | 572 | 521 | 572 | 462 | 502 | 519 |
| App tasks (300) | 300 | 300 | 300 | 216 | 216 | 300 |
| Synthetic sessions (100) | 100 | 100 | 100 | 100 | 100 | 100 |
| Total (1,000) | 972 | 921 | 972 | 778 | 818 | 919 |

The ledger shows each reference match separately. Counting only `ok` would exclude 59 accepted Blood Browser web responses labeled `visible`. The app runner uses `ok` for either match. Of those app responses, 84 matched only the visible reference for Blood Browser. Neither reference measures screenshot fidelity. The later CSS-aware comparison uses a separate request on captured HTML.

### Visible text on frozen inputs

On the same 1,000 offline inputs, b45d682 matched 844 normalized visible-text references with default reads and 1,000 with CSS-aware reads. The explicit mode gained 156 matches and lost 0. These diagnostics do not change the scored live comparison or package decision.

| Offline workload | Default | CSS-aware | Missing CSS | Clear matches |
| --- | ---: | ---: | ---: | ---: |
| Saved reads | 528/600 | 600/600 | 595 | 5/600 |
| Local app workflows | 216/300 | 300/300 | 120 | 180/300 |
| Synthetic sessions | 100/100 | 100/100 | 0 | 100/100 |
| Total | 844/1,000 | 1,000/1,000 | 715 | 285/1,000 |

Clear matches exclude final replies with warnings, pending signals, errors or empty results. Final replies had 715 warnings, 0 pending signals, 0 errors and 0 empty results. Crimson itself marked 1,000 final replies as unverified, including 285 clear matches. Earlier steps signaled pending work in 0 workflows. The local server verified 100/100 synthetic sessions. External stylesheet downloads were disabled. Text agreement cannot establish visual accuracy.

### Styled controls and covered targets

We embedded 15 local stylesheets into ten TodoMVC fixtures in memory and repeated 120 workflows. These altered inputs are separate from the 1,000 tasks. Crimson completed 110/110 expected click calls. The archived Chromium 161.0.8219.4 run used identical styled fixtures for the 60 click workflows, with ordinary Playwright clicks and no forced input.

| Workflow | Crimson matches | Clear matches | Prior Chromium |
| --- | ---: | ---: | ---: |
| Without clicks | 60/60 | 60/60 | Not repeated |
| With clicks | 60/60 | 60/60 | 60/60 |

Styled matches require the expected final visible answer and all planned actions. Clear styled matches exclude any pending signal or final warning. The repeated workflows used transparent checkboxes that received pointer hits in Chromium.

Separately, 48/48 synthetic cases agreed with headless Chromium 161.0.8219.4 on geometry and behavior. A match requires each box coordinate and dimension within 0.01 CSS pixels, plus the expected click or refusal and the final state.

| Synthetic control | Geometry | Full match | Activated | Refused as covered |
| --- | ---: | ---: | ---: | ---: |
| Uncovered | 24/24 | 24/24 | 24/24 | 0/24 |
| Covered | 24/24 | 24/24 | 0/24 | 24/24 |

### Readiness and delayed changes

These separate, synthetic checks vary timer delays, frame ordering, promises and edits. JSONL and MCP exercise the same cases. The CLI uses a smaller subset. Each row counts a response as pending if the receipt reports unsettled work or the CLI warned about pending timers. Pending responses receive no credit even when the price happens to match. The expected final price is $24. A match describes the observed value and does not certify that the page has fully settled.

| Interface | Checks | Final value matched | Pending signal | Explicit error | Unflagged mismatch |
| --- | ---: | ---: | ---: | ---: | ---: |
| JSONL | 141 | 112 | 29 | 0 | 0 |
| MCP | 141 | 112 | 29 | 0 | 0 |
| CLI | 15 | 10 | 5 | 0 | 0 |

The engine matched 6/6 expected timer and animation-frame sequences. The repeating timer case returned an explicit not_ready with two timers outstanding. On four additional property descriptor probes, 4/4 matched Node and 0/4 improved on the prior profiled build. These development probes add no scored tasks.

A separate synthetic price grid uses 100 cases with hidden or stale prices and delayed updates. The two rows replay the same inputs. A warning counts as flagged even when the value matches. These checks cannot estimate the frequency of silent errors on arbitrary websites.

| Price check | Matched | Flagged | Refused | Silent mismatch |
| --- | ---: | ---: | ---: | ---: |
| Default | 80 | 20 | 0 | 0 |
| Explicit wait | 100 | 0 | 0 | 0 |

### Combined Enter experiment

One MCP call fills the field, dispatches Enter, then reads back the ordered labels. Each arm of this local comparison used a profiled executable. All six execution orders ran four times with 20 new workers and eight verified edits each. The timer excludes startup and the final memory query. Peak memory includes startup through the last edit. The ordinary three-call path remains the release check.

| Twenty React browsers | 098e3f6, 3 calls | b45d682, 3 calls | b45d682, 1 call |
| --- | ---: | ---: | ---: |
| Verified edits | 3840 | 3840 | 3840 |
| Client calls per edit | 3 | 3 | 1 |
| Median elapsed ms | 6.180 | 5.675 | 4.956 |
| p95 elapsed ms | 11.011 | 11.346 | 10.575 |
| Max elapsed ms | 45.149 | 40.166 | 40.436 |
| Median CPU ms per edit | 2.840 | 2.655 | 2.536 |
| Mean CPU ms per edit | 2.896 | 2.695 | 2.606 |
| CPU p95 ms per edit | 3.342 | 3.145 | 3.164 |
| One core % per browser | 38.271 | 36.827 | 39.157 |
| Batch median ms | 60.552 | 59.174 | 52.615 |
| Batch p95 ms | 68.389 | 69.493 | 65.260 |
| Peak median MiB | 15.547 | 14.727 | 14.750 |
| Peak p95 MiB | 16.813 | 16.094 | 16.078 |
| Highest peak MiB | 17.532 | 16.907 | 16.828 |
| Peaks below 20 MiB out of 480 | 480 | 480 | 480 |

Median throughput across 20 workers was 2,642.4 edits/s on the prior profiled build, 2,703.9 on the new three-call path and 3,041.0 with one call. These local times include controller scheduling and verification. The agent cannot intervene between filling and submitting in the combined call.

On the same build, combining the calls changed the median by -12.67%, p95 by -6.80% and mean CPU cost by -3.29%. The combined call won 17/24 paired rounds by median elapsed time. CPU costs here are eight-edit averages per worker. Utilization is the median fraction of one core per worker over each group batch. A shorter batch can raise utilization even if CPU cost per edit falls.

### Enter and React performance

Twenty independent browser processes loaded a local React app. Each submitted eight edits. The targets are at most 18% of one core while editing, 20% loading, 1.8 ms of CPU per edit at both median and mean, and under 10 ms at both median and p95 elapsed time. Every edit required an exact match of the entire ordered list so far. The extended run checked 3,840 edits in 480 processes. 480/480 stayed below 20 MiB from startup through the last measurement.

| Measurement | Control | Candidate | Relative change |
| --- | ---: | ---: | ---: |
| Edit CPU, % of one core | 36.749 | 35.755 | -2.70% |
| Load CPU, % of one core | 35.311 | 31.159 | -11.76% |
| Edit CPU median, ms | 4.187 | 3.446 | -17.69% |
| Edit CPU mean, ms | 4.189 | 3.441 | -17.85% |
| Load CPU median, ms | 23.821 | 16.447 | -30.96% |
| Load CPU mean, ms | 24.990 | 17.462 | -30.12% |
| CPU series batch of 160 edits, ms | 91.178 | 79.032 | -13.32% |
| CPU series batch of 20 loads, ms | 70.455 | 56.204 | -20.23% |
| Sampled group peak per worker, MiB | 17.398 | 14.898 | -14.37% |
| Edit latency median, ms | 7.610 | 6.337 | -16.73% |
| Edit latency p95, ms | 15.135 | 14.860 | -1.82% |
| Batch of 160 edits, ms | 72.793 | 58.860 | -19.14% |
| Batch of 20 loads, ms | 72.951 | 57.151 | -21.66% |
| Loaded footprint, MiB | 14.729 | 13.456 | -8.65% |
| Lifetime peak median, MiB | 17.579 | 14.719 | -16.27% |
| Lifetime peak p95, MiB | 18.563 | 16.110 | -13.22% |
| Highest peak, MiB | 19.891 | 16.782 | -15.63% |
| Warm reads per second | 190.351 | 201.418 | +5.81% |
| Warm read median, ms | 3.382 | 3.049 | -9.86% |
| Warm read p95, ms | 13.577 | 12.519 | -7.79% |
| Warm RSS, MiB | 20.391 | 20.578 | +0.92% |

Counts include every slow response among the 3,840 individual edits per build.

| Build | Under 10 ms | Over 50 ms | Over 100 ms | p99 ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Control 32d5a21 | 2860 | 0 | 0 | 23.648 | 41.091 |
| Candidate | 3271 | 0 | 0 | 25.491 | 38.408 |

The process with the largest peak held 15.282 MiB after load. Median growth from load to the final sample was 1.430 MiB across 480 processes. These measurements include allocator behavior.

The CPU measurements use 18 rounds per build. Each batch divides total browser CPU time by 20 times the batch duration. The percentage shown is the median across batches. A shorter batch can raise this percentage even when each edit uses less CPU. The release rules check both. Latency and physical memory come from a separate series of 24 paired rounds. Warm reads use 729 saved tasks over three rotated rounds. Their RSS and individual browser footprints measure different things. The gate also checks for regressions against the control on CPU cost, elapsed time, memory and warm throughput.

In a separate 1,920-edit run per build, Enter accounted for 86.4% of action CPU. Its median CPU cost fell in 12/12 paired rounds. The last column is candidate elapsed time, median / p95.

| Operation | Control CPU ms | Candidate CPU ms | Candidate CPU share | Elapsed ms |
| --- | ---: | ---: | ---: | ---: |
| Fill | 0.372 | 0.268 | 12.3% | 1.91 / 9.55 |
| Enter | 2.850 | 2.213 | 86.4% | 4.22 / 13.74 |
| Read back | 0.037 | 0.030 | 1.3% | 1.40 / 7.38 |

One long-lived offline static browser processed 1,800 requests from three capture sets. It matched 1,797 projected answers and recorded 3 other results. Peak footprint was 17.203 MiB, compared with 17.188 MiB for the prior 098e3f6 experiment. Median request time was 2.791 ms versus 3.135 ms in that experiment. These are separate runs.

### How memory changes in a long session

Each run uses one fresh process and the local React task list. We compare the last scored executable and this candidate, both profile-optimized. The first workload adds an item, marks it complete and clears it. One original item remains after every cycle. The second workload keeps all 64 new items. The last two workloads keep the same list size. Four runs per build alternate execution order. Labels and list contents are checked after each action sequence.

The runner stops a session after a cycle if its physical high-water mark reaches 64 MiB. This can overshoot the threshold. Common checkpoint values use the last cycle that **all eight sessions** in a workload reached. Peak columns use each individual run’s actual end. The timing includes verification and uses process CPU time. All memory columns are MiB. These probes are separate from the 480-session release check.

| Workload | Commit | Finished | Common cycle | Loaded | At 8 | At 64 | At common | Median peak | Highest peak | CPU ms/cycle |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Add, check, remove | 098e3f6 | 4/4 | 256 | 13.45 | 14.56 | 15.41 | 17.74 | 17.74 | 18.56 | 4.96 |
| Add, check, remove | b45d682 | 4/4 | 256 | 13.54 | 14.39 | 15.29 | 18.05 | 18.05 | 19.20 | 4.78 |
| Keep adding | 098e3f6 | 4/4 | 64 | 13.69 | 15.61 | 23.90 | 23.90 | 23.90 | 25.06 | 4.08 |
| Keep adding | b45d682 | 4/4 | 64 | 12.84 | 14.24 | 21.46 | 21.46 | 21.46 | 23.88 | 3.49 |
| Toggle one item | 098e3f6 | 4/4 | 256 | 14.29 | 14.95 | 15.14 | 15.55 | 15.55 | 16.30 | 2.14 |
| Toggle one item | b45d682 | 4/4 | 256 | 15.22 | 15.79 | 16.02 | 16.20 | 16.20 | 16.81 | 1.80 |
| Replace input | 098e3f6 | 4/4 | 256 | 13.56 | 13.70 | 13.71 | 13.71 | 13.71 | 15.03 | 0.12 |
| Replace input | b45d682 | 4/4 | 256 | 13.34 | 13.48 | 13.50 | 13.50 | 13.50 | 13.53 | 0.12 |

At cycle 256, with just one remaining item, median footprint went from 17.74 to 18.05 MiB. The new build finished 4/4 runs of 256 cycles. With a growing list, the new build’s median Enter CPU went from 2.05 ms in the first eight additions to 4.32 ms in the final eight at the common checkpoint.

At least one tested long session exceeded 20 MiB. Do not size a fleet using only the short benchmark.

Earlier profiled build 098e3f6 SHA-256 `829077c2f67413a3b4e66a86965c05bbca00017c97e1b459f0ff58fe1647fab9`. The new build is the scored b45d682 executable.

### Hydrogen storefront

**40/40** live first attempts matched all fields. **0/40** matched without a pending-work signal. This independent comparison contributes no points to the 1,000 tasks and does not affect the package gate. The previous profiled build 098e3f6 matched 40/40 in a separate run. Crimson returned usable live results on 40/40 attempts.

**Pending work.** 40/40 live attempts returned at least one primary response to inspect. 40 attempts signaled pending work during extraction, router checks or link reading. Of the 40 matching live attempts, 40 signaled pending work and 0 did not. The separate projected-label probe signaled pending work on 40 attempts. Script-disabled reads reported pending work on 0/40 attempts. These observations do not change the first-attempt score. A response without a pending signal does not establish that the page was fully settled.

| Route | Field matches | Matched with pending work | Matched without pending signal |
| --- | ---: | ---: | ---: |
| Home | 10/10 | 10 | 0 |
| Products | 10/10 | 10 | 0 |
| Snowboard | 10/10 | 10 | 0 |
| Privacy policy | 10/10 | 10 | 0 |

Playwright supplied 40/40 usable references with a 2xx response at the expected address. Main text matched a second observation on 40 of those pages. These samples cannot certify that all hydration or background work finished.

Ten rounds used four public routes. Each live match required initialization, the expected pathname, normalized body and main text, title, heading, sorted destinations with duplicates and the applicable price or policy fields. The separate script-disabled reads matched Chromium’s live body on 28/40 attempts. They do not count toward the live target. No cart write, sign-in or purchase was attempted.

| Mode | Route | Usable | Cold ms | After startup ms | RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crimson live | Home | 10/10 | 1,466.80 | 1,458.80 | 46.82 |
| Crimson live | Products | 10/10 | 1,519.62 | 1,507.28 | 47.27 |
| Crimson live | Snowboard | 10/10 | 1,519.82 | 1,510.21 | 49.71 |
| Crimson live | Privacy policy | 10/10 | 1,477.58 | 1,465.66 | 47.59 |
| Playwright / Chromium live | Home | 10/10 | 414.53 | 228.37 | 312.08 |
| Playwright / Chromium live | Products | 10/10 | 433.16 | 234.77 | 314.01 |
| Playwright / Chromium live | Snowboard | 10/10 | 424.59 | 231.94 | 318.86 |
| Playwright / Chromium live | Privacy policy | 10/10 | 396.94 | 213.87 | 302.44 |
| Crimson scripts disabled | Home | 10/10 | 179.13 | 173.50 | 17.82 |
| Crimson scripts disabled | Products | 10/10 | 175.24 | 168.84 | 17.80 |
| Crimson scripts disabled | Snowboard | 10/10 | 195.02 | 186.54 | 18.24 |
| Crimson scripts disabled | Privacy policy | 10/10 | 187.19 | 181.23 | 18.11 |

The timing and RSS columns use medians across usable responses, including provisional reads with pending work. Cold time includes process startup and network activity. RSS is a process-tree snapshot after the read. The clients made independent requests. Chromium used DOMContentLoaded. Live Crimson required the route and initialization checks. A dash means no usable measurement.

#### Field agreement with live Chromium

| Crimson mode | Route | Body | Main | Title | H1 | Destinations | Price | Former price | Policy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live | Home | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Live | Products | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Live | Snowboard | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — |
| Live | Privacy policy | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | 10/10 |
| Scripts disabled | Home | 8/10 | 8/10 | 10/10 | 10/10 | 8/10 | — | — | — |
| Scripts disabled | Products | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Scripts disabled | Snowboard | 0/10 | 0/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — |
| Scripts disabled | Privacy policy | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | 10/10 |

Fractions show matches over comparisons for which both values were present, including provisional responses. A dash means the field was unavailable or did not apply. Missing values never count as agreements. Static results measure separate script-disabled requests.

| Label policy | Page pairs | Reference anchors | Destinations matched | Extra | Normalized match | Spacing | Content |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default DOM text | 40/40 | 1330 | 1330 | 0 | 940 | 310 | 80 |
| CSS projection | 40/40 | 1330 | 1330 | 0 | 1330 | 0 | 0 |

Labels use Playwright innerText and matching absolute destinations in the same position. Expected anchors include all usable reference pages. Label matches do not establish clickability. Reference anchors were available for 40/40 Playwright attempts.

### Did a Hydrogen control work?

The Community footer button opened on **12/12** saved pages in Crimson and **12/12** in headless Chromium. Crimson reported the expected route and an initialized router on 12/12, with pending work on 12/12 initial reads. Its outcomes were 12 `opened`. A stopped script can already have changed the page. A failed command is no guarantee that nothing happened.

This independent check used three saved captures of each of four routes at 390 × 844. Each successful action had to change `aria-expanded` from false to true and open the associated panel after a single click. Both engines used the saved HTML and JavaScript on loopback. Remote requests were blocked. The main stylesheet and route manifest were unavailable, so this measures logical state on incomplete snapshots. It cannot establish live behavior, visual fidelity or cart support.

The missing manifest returned HTTP 404. In a separate diagnostic, returning an empty JSON object with HTTP 200 left the number of manifest requests unchanged at 24. It confirmed 12/12 opens in that diagnostic. Neither test contributes points to the 40 live reads or the 1,000-task benchmark.

**Repeated interactions.** Each of the 12 replays attempted to open and close Community, Resources and Templates in order. We checked the expanded attribute and panel state after every action, stopping each sequence at its first failure. Crimson confirmed 24/72 planned transitions across 36 attempts and completed 0/12 sequences. Chromium confirmed 72/72 across 72 attempts and completed 12/12. Crimson reported pending timers on 24 confirmed transitions. The snapshots lack the stylesheet and route manifest. These are logical state checks, separate from the headline score. Crimson stopped on 12 `not_ready`.

#### Unscored follow-up on JavaScript errors

The [call-depth check at `604db6c`](https://github.com/nyfeblade/crimson-agent/commit/604db6c8ceb2a8dbddb48b01a3188961f71058ef) exposes a failure the first menu test missed. An over-depth call previously returned without running the requested operation. JavaScript can now catch a `RangeError`. The uncaught error on the first click in all 12 replays produced `script_error`. Count the earlier menu opens as observed UI changes only. No six-action sequence finished. The branch retains the original depth limit.

The follow-up passed 1,683 scrubbed tests and matched all 1,000 stored control results offline. It has no new live score. In 128 paired local React sessions, both unprofiled builds verified all 1,024 edits. Median CPU time per edit was 2.186 ms for b45d682 and 2.191 ms for the follow-up. Load p95 rose from 27.72 to 29.13 ms. Maximum physical footprint was 17.11 and 16.47 MiB, respectively. This single-browser comparison does not establish performance with 20 concurrent browsers.

Three discarded experiments used the same 12 replays. Aligning the clock with frame timestamps alone led to nine script-limit errors. Adding a smaller per-instruction time cost confirmed 30 of 72 planned transitions. Raising the call-depth limit from 96 to 128 with the error check enabled confirmed 24 of 72. None completed a sequence. The scored binary remains b45d682.

### Offline documentation links

A separate offline control checked 4,259 links in 23 saved documents. Projected link reads reported warnings on 21 pages and 0 pages lacked at least one usable link result. Projected labels matched 4,259 individual labels and all labels on 23 pages. Default labels matched 4,226 labels and all labels on 18 pages. CSS projection corrected 33 labels and lost 0 previously matching labels. This set was used for development. These counts pair anchor destinations after URL parsing and removal of empty trailing fragments. Before normalization, 4,192 of 4,259 absolute URL strings matched when preserving duplicate destinations and ignoring order. Whole-body comparisons matched 23/23, with 1 mutually empty. The number of body replies marked unverified was 23/23.

### Historical Hydrogen CPU diagnostic · 6f907d8

These separate observations describe the older 6f907d8 binary. No current CPU comparison is implied.

A separate read-only diagnostic ran three fresh Crimson processes per route with the earlier executable after the head-to-head tests. It checked the route and initialized flag and matched the normalized body, main text, title, heading and link count to an earlier capture. The clock starts after the process handshake. Each column shows medians over successful checks.

| Route | Matched | Elapsed ms | CPU ms | One core % | Open and extract ms | Open CPU ms | Router checks and links CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| / | 3/3 | 1634.04 | 123.81 | 8.10 | 1632.84 | 122.74 | 1.03 |
| /products | 3/3 | 1689.01 | 139.55 | 8.35 | 1687.52 | 138.52 | 1.14 |
| /products/v2-snowboard | 3/3 | 1830.24 | 137.99 | 7.74 | 1828.85 | 136.63 | 1.24 |
| /policies/privacy-policy | 3/3 | 1537.73 | 113.59 | 7.64 | 1536.28 | 112.28 | 1.31 |
| All | 12/12 | 1644.03 | 128.08 | 7.92 | 1642.62 | 127.03 | 1.15 |

CPU includes the worker’s native networking, script execution and extraction. Elapsed time also includes waits and scheduling. Subtracting the two cannot isolate network time. The [HTTPS client](https://github.com/nyfeblade/crimson-agent/blob/6f907d838d0d51b80a98a476c23a919e3eb27159/apps/crimson-agent/https.c#L162-L188) limits a process to 16 request starts per rolling second. This diagnostic did not time rate-limit waits separately.


### Head-to-head benchmark

The original 1,000 questions use fixed expected answers. Scoring accepts a matching result even if background work remains. The local app and session clocks stop at the final read, before the runner checks the answer and verifies server state. The 600 live reads cover 378 public URLs on 61 hosts with scripts disabled. The other 400 run locally. They cover 120 TodoMVC scenarios, 180 catalog, grid and inventory tasks, and five session workflows for each of 20 synthetic identities. The suite repeats workflows across these inputs. The separate saved-page control repeats each question three times.

Elapsed time in milliseconds shows median / p95 on tasks both engines answered correctly. The cold public reads include process creation, network and extraction. Blood Browser is version 0.1.12.

| Workload | Crimson | Blood Browser | Shared successes | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Live HTTPS | 572/600 | 521/600 | 521 | 148.69 / 435.06 | 426.83 / 715.10 |
| Local app workflows | 300/300 | 300/300 | 300 | 23.31 / 126.02 | 84.51 / 184.49 |
| Local authenticated workflows | 100/100 | 100/100 | 100 | 3.11 / 4.25 | 9.88 / 66.34 |
| Saved HTML (unscored) | 600/600 | 560/600 | 560 | 7.75 / 19.75 | 10.99 / 32.08 |

Crimson was faster on 915 of 921 shared successes. The previous run (098e3f6) scored 962 for Crimson and 915 for Blood Browser. The number of public tasks moving from miss to pass was 12, and 2 moved from pass to miss. Live responses may change between runs. Crimson alone passed 51, Blood Browser alone passed 0 and both missed 28. Independent transfers succeeded on 378/378 URLs. Transfer time was 117.88 / 403.08 ms median / p95. Network measurements are separate from engine comparisons.

| Workload | Measure | Crimson median / p95 | Blood Browser median / p95 |
| --- | ---: | ---: | ---: |
| Live HTTPS | CPU ms | 19.66 / 38.07 | 123.75 / 151.97 |
| Saved HTML | CPU ms | 5.49 / 17.46 | 8.72 / 29.70 |
| Local apps | RSS MiB | 15.14 / 18.19 | 210.73 / 222.81 |
| Local sessions | RSS MiB | 5.70 / 5.97 | 25.27 / 205.44 |

The live runner requested a source copy from Crimson with `--with-source` to check the exact response offline. Its serialization time is included. Across the 521 live successes shared by both engines, median stdout was 224,806 bytes for Crimson and 1,094 for Blood Browser. The actual extracted answers were 1,132 and 1,077 bytes respectively. Reply sizes for live reads include the extra copy. These measurements do not count model tokens.

#### Where Blood Browser won

| Host | Question | Crimson result | Crimson ms | Blood Browser ms | Crimson CPU ms | Blood Browser CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| deno.com | list | ok | 584.24 | 534.36 | 20.74 | 119.85 |
| www.gov.uk | metadata | ok | 707.53 | 531.88 | 17.29 | 113.32 |
| www.postgresql.org | table1 | ok | 525.07 | 503.92 | 17.94 | 113.47 |
| vercel.com | links | ok | 508.42 | 440.41 | 28.48 | 141.91 |
| en.wikipedia.org | records | ok | 683.71 | 490.15 | 42.87 | 160.41 |
| cookie-renew | auth | ok | 15.93 | 9.77 | — | — |

The live tasks use independent requests. Lower process CPU alone does not guarantee a faster response. A mismatch against a saved answer can also reflect a changed page. Cases where neither engine passed remain in the ledger.

### How often a task succeeds within a time budget

Each deadline column counts correct results that arrived within the limit. All attempts stay in the denominator, including failures. Percentiles and maxima use successful attempts only. A cold live read includes the command and network. For local apps and synthetic sessions, cold adds that run’s client startup to navigation and the final read. We checked expected answers and server state after stopping the clock. A matching response may still have pending work. Ready starts with a running client and includes the page load. Neither local clock measures a single edit.

| Clock | Engine | Attempts | Correct | ≤5 ms | ≤10 ms | ≤20 ms | ≤100 ms | Median ms | p95 ms | p99 ms | Max ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live cold | Crimson | 600 | 572 | 0 | 0 | 0 | 100 | 149.567 | 498.706 | 688.822 | 854.337 |
| Live cold | Blood Browser | 600 | 521 | 0 | 0 | 0 | 0 | 426.83 | 715.096 | 864.342 | 1911.649 |
| App cold | Crimson | 300 | 300 | 0 | 4 | 81 | 270 | 28.652 | 131.424 | 141.357 | 151.07 |
| App ready | Crimson | 300 | 300 | 7 | 39 | 108 | 270 | 23.306 | 126.018 | 136.322 | 145.409 |
| App cold | Blood Browser | 300 | 300 | 0 | 0 | 0 | 200 | 90.135 | 189.917 | 201.414 | 256.021 |
| App ready | Blood Browser | 300 | 300 | 0 | 0 | 0 | 209 | 84.511 | 184.49 | 195.833 | 248.674 |
| Auth cold | Crimson | 100 | 100 | 0 | 95 | 99 | 100 | 8.501 | 9.918 | 19.597 | 31.601 |
| Auth ready | Crimson | 100 | 100 | 97 | 98 | 100 | 100 | 3.109 | 4.25 | 10.515 | 15.925 |
| Auth cold | Blood Browser | 100 | 100 | 0 | 0 | 80 | 99 | 15.547 | 71.935 | 73.645 | 164.902 |
| Auth ready | Blood Browser | 100 | 100 | 0 | 54 | 80 | 99 | 9.876 | 66.336 | 67.501 | 155.591 |

#### How concentrated are the misses?

A host or page counts once. Each column describes its results on the frozen public questions. A page may have changed since the answers were recorded. This table does not measure all features of a site.

| Engine | Unit | All passed | Some passed | None passed | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crimson | Hosts | 51 | 10 | 0 | 61 |
| Crimson | Pages | 355 | 10 | 13 | 378 |
| Blood Browser | Hosts | 38 | 22 | 1 | 61 |
| Blood Browser | Pages | 314 | 25 | 39 | 378 |

### Accuracy checks and limits

- Crimson missed 28 public tasks against frozen answers. Live statuses were 26 `mismatch`, 2 `no_match`. Same-response comparisons for those misses recorded 26 `exact`, 2 `selector_absent`. An exact replay match leaves the original miss unchanged. The release gate requires at least 599 exact current answers out of 600. Missing selectors are counted as failures.
- Across all 600 tasks, Chromium agreed on 598 raw DOM answers. If the original answers are interpreted as visible text, 71 differ and 2 explicitly failed. For 598 captures with a visible-text reference, default Chromium-visible matches totaled 527 and CSS-projected matches totaled 598. Only the projection matched on 71 tasks and only the default matched on 0. The projection had a warning or pending signal on 593 matching answers. Another 2 tasks lacked a visible reference. Each same-response check runs without page scripts. These reads do not establish live JavaScript compatibility.
- Candidate and control 32d5a21 returned identical answer records on 600/600 independently captured web tasks and 400/400 interactive tasks. The candidate matched 598/600 fresh references and the control matched 598/600.
- 72/72 jQuery timing comparisons favored Crimson over Blood Browser. The jQuery median / p95 was 28.44 / 142.46 ms for Crimson and 74.43 / 187.36 ms for Blood Browser. Across task medians the count was 12/12.
- Matches against Node on targeted development probes were scope 15/16, script 46/46, accessor 140/140, matrix2 526/526, String search 6,720/6,720, Numeric character reads and length 408/408, Binary expressions and patterns 1,224/1,224. These cases do not measure general JavaScript support.
- Among 2 absent selectors, 2 separate caption and ordered-header probes matched Chromium, returning 23 rows in total. A matching table structure cannot independently verify the data. The original results remain unchanged.

Crimson timeout statuses on 600 live reads totaled 0.

Unscored Codex MCP checks. Validation log matched all three checks for local extraction, HTTPS title and origin denial. These checks do not affect scored results.

### Release decision

The package gate blocked the candidate on these checks.

- live: live exact coverage below 599/600 or misreported
- edit_cpu_pct 35.7553 must be <= 18
- load_cpu_pct 31.1588 must be <= 20
- edit_cpu_ms 3.44619 must be <= 1.8
- mean_edit_cpu_ms 3.4414 must be <= 1.8
- edit_p95_ms 14.86 must be < 10
- warm_rss_mib regressed from 20.3906 to 20.5781

Built with Blood 0.0.25 on Apple M1 Pro, macOS 27.2.1. The control was 7,314,913 bytes. The candidate was 7,152,038 bytes. The scrubbed suite passed 1,682/1,682 with no lint findings. All 960 generated JavaScript comparisons matched. The 23 keyboard scenarios returned the same 95 replies as 098e3f6. Local integration checks passed for Playwright, Puppeteer and Selenium. The optional `make profiled` build for this candidate reported zero stale functions and 1,800 unprofiled functions.

- Candidate SHA-256 `58dab3600404fc14e1fc3137dff99cae5cfd164ce690bd9bed179cc8e75f53e8`
- Control SHA-256 `aa6672aaa83d995352748b244435963c22a94a01aa2ddce656dc7983a9a7575e`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## December 30, 2026 · Crimson Agent 098e3f6

**Crimson 962/1,000 · Blood Browser 915/1,000 · Package gate blocked.** [Task ledger](session-results.csv) · [Candidate 098e3f6](https://github.com/nyfeblade/crimson-agent/commit/098e3f67a4bdf2c106dc3a30e6b3cec9be3e2754) · [Control 32d5a21](https://github.com/nyfeblade/crimson-agent/commit/32d5a21f8737182cc10cd744817b9a698c37d876) · [Release rules](RELEASE-GATE.md)

This experimental macOS arm64 build and the control ran on the same hardware. The 1,000-task comparison uses fixed questions and answers, including unchanged public selectors. A separate response replay checks what Chromium extracted from the exact HTML Crimson received. This evidence covers the tested tasks and cannot establish compatibility with arbitrary websites.

**Where the candidate fits.** Use it for repeated field reads and controlled workflows on trusted inputs. On the 908 tasks both engines passed, Crimson was faster on 884. For the separate warm workload, its median was 3.27 ms. Those timings do not predict cold web requests.

**Where it falls short.** With visible text as the only accepted answer, the score reverses to 810 versus 913. The Hydrogen field check passed 40/40 with work pending. Crimson opened the menu on 0/12 saved pages. The CPU, tail latency, network and warm memory checks below blocked packaging. The downloadable preview is an earlier build.

### What counts as a correct answer

The score accepts either complete frozen reference, based on DOM content or rendered text. Session tasks also require a verified server-side sequence. One answer can match both references. All columns use the same first attempts.

| Workload | Crimson either | Blood Browser either | Crimson DOM | Blood Browser DOM | Crimson visible | Blood Browser visible |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Public reads (600) | 562 | 516 | 562 | 459 | 494 | 514 |
| App tasks (300) | 300 | 299 | 300 | 215 | 216 | 299 |
| Synthetic sessions (100) | 100 | 100 | 100 | 100 | 100 | 100 |
| Total (1,000) | 962 | 915 | 962 | 774 | 810 | 913 |

The ledger shows each reference match separately. Counting only `ok` would exclude 57 accepted Blood Browser web responses labeled `visible`. The app runner uses `ok` for either match. Of those app responses, 84 matched only the visible reference for Blood Browser. Neither reference measures screenshot fidelity. The later CSS-aware comparison uses a separate request on captured HTML.

### Visible text on frozen inputs

On the same 1,000 offline inputs, 098e3f6 matched 844 normalized visible-text references with default reads and 1,000 with CSS-aware reads. The explicit mode gained 156 matches and lost 0. These diagnostics do not change the scored live comparison or package decision.

| Offline workload | Default | CSS-aware | Missing CSS | Clear matches |
| --- | ---: | ---: | ---: | ---: |
| Saved reads | 528/600 | 600/600 | 595 | 5/600 |
| Local app workflows | 216/300 | 300/300 | 120 | 180/300 |
| Synthetic sessions | 100/100 | 100/100 | 0 | 100/100 |
| Total | 844/1,000 | 1,000/1,000 | 715 | 285/1,000 |

Clear matches exclude final replies with warnings, pending signals, errors or empty results. Final replies had 715 warnings, 0 pending signals, 0 errors and 0 empty results. Crimson itself marked 1,000 final replies as unverified, including 285 clear matches. Earlier steps signaled pending work in 0 workflows. The local server verified 100/100 synthetic sessions. External stylesheet downloads were disabled. Text agreement cannot establish visual accuracy.

### Styled controls and covered targets

We embedded 15 local stylesheets into ten TodoMVC fixtures in memory and repeated 120 workflows. These altered inputs are separate from the 1,000 tasks. Crimson completed 110/110 expected click calls. The archived Chromium 161.0.8219.4 run used identical styled fixtures for the 60 click workflows, with ordinary Playwright clicks and no forced input.

| Workflow | Crimson matches | Clear matches | Prior Chromium |
| --- | ---: | ---: | ---: |
| Without clicks | 60/60 | 60/60 | Not repeated |
| With clicks | 60/60 | 60/60 | 60/60 |

Styled matches require the expected final visible answer and all planned actions. Clear styled matches exclude any pending signal or final warning. The repeated workflows used transparent checkboxes that received pointer hits in Chromium.

Separately, 48/48 synthetic cases agreed with headless Chromium 161.0.8219.4 on geometry and behavior. A match requires each box coordinate and dimension within 0.01 CSS pixels, plus the expected click or refusal and the final state.

| Synthetic control | Geometry | Full match | Activated | Refused as covered |
| --- | ---: | ---: | ---: | ---: |
| Uncovered | 24/24 | 24/24 | 24/24 | 0/24 |
| Covered | 24/24 | 24/24 | 0/24 | 24/24 |

### Readiness and delayed changes

These separate, synthetic checks vary timer delays, frame ordering, promises and edits. JSONL and MCP exercise the same cases. The CLI uses a smaller subset. Each row counts a response as pending if the receipt reports unsettled work or the CLI warned about pending timers. Pending responses receive no credit even when the price happens to match. The expected final price is $24. A match describes the observed value and does not certify that the page has fully settled.

| Interface | Checks | Final value matched | Pending signal | Explicit error | Unflagged mismatch |
| --- | ---: | ---: | ---: | ---: | ---: |
| JSONL | 141 | 112 | 29 | 0 | 0 |
| MCP | 141 | 112 | 29 | 0 | 0 |
| CLI | 15 | 10 | 5 | 0 | 0 |

The engine matched 6/6 expected timer and animation-frame sequences. The repeating timer case returned an explicit not_ready with two timers outstanding. On four additional property descriptor probes, 4/4 matched Node and 0/4 improved on the prior profiled build. These development probes add no scored tasks.

A separate synthetic price grid uses 100 cases with hidden or stale prices and delayed updates. The two rows replay the same inputs. A warning counts as flagged even when the value matches. These checks cannot estimate the frequency of silent errors on arbitrary websites.

| Price check | Matched | Flagged | Refused | Silent mismatch |
| --- | ---: | ---: | ---: | ---: |
| Default | 80 | 20 | 0 | 0 |
| Explicit wait | 100 | 0 | 0 | 0 |

### Combined Enter experiment

One MCP call fills the field, dispatches Enter, then reads back the ordered labels. Each arm of this local comparison used a profiled executable. All six execution orders ran four times with 20 new workers and eight verified edits each. The timer excludes startup and the final memory query. Peak memory includes startup through the last edit. The ordinary three-call path remains the release check.

| Twenty React browsers | 019dd10, 3 calls | 098e3f6, 3 calls | 098e3f6, 1 call |
| --- | ---: | ---: | ---: |
| Verified edits | 3840 | 3840 | 3840 |
| Client calls per edit | 3 | 3 | 1 |
| Median elapsed ms | 7.246 | 7.181 | 5.941 |
| p95 elapsed ms | 11.690 | 11.136 | 11.661 |
| Max elapsed ms | 41.111 | 39.744 | 52.034 |
| Median CPU ms per edit | 3.179 | 3.104 | 2.965 |
| Mean CPU ms per edit | 3.204 | 3.136 | 2.995 |
| CPU p95 ms per edit | 3.507 | 3.431 | 3.360 |
| One core % per browser | 39.241 | 38.384 | 39.977 |
| Batch median ms | 65.954 | 65.336 | 61.899 |
| Batch p95 ms | 72.546 | 71.962 | 69.936 |
| Peak median MiB | 16.360 | 15.641 | 15.625 |
| Peak p95 MiB | 17.344 | 16.735 | 16.782 |
| Highest peak MiB | 18.328 | 17.657 | 17.641 |
| Peaks below 20 MiB out of 480 | 480 | 480 | 480 |

Median throughput across 20 workers was 2,425.9 edits/s on the prior profiled build, 2,449.1 on the new three-call path and 2,584.8 with one call. These local times include controller scheduling and verification. The agent cannot intervene between filling and submitting in the combined call.

On the same build, combining the calls changed the median by -17.27%, p95 by +4.71% and mean CPU cost by -4.52%. The combined call won 22/24 paired rounds by median elapsed time. CPU costs here are eight-edit averages per worker. Utilization is the median fraction of one core per worker over each group batch. A shorter batch can raise utilization even if CPU cost per edit falls.

### Enter and React performance

Twenty independent browser processes loaded a local React app. Each submitted eight edits. The targets are at most 18% of one core while editing, 20% loading, 1.8 ms of CPU per edit at both median and mean, and under 10 ms at both median and p95 elapsed time. Every edit required an exact match of the entire ordered list so far. The extended run checked 3,840 edits in 480 processes. 480/480 stayed below 20 MiB from startup through the last measurement.

| Measurement | Control | Candidate | Relative change |
| --- | ---: | ---: | ---: |
| Edit CPU, % of one core | 33.924 | 33.268 | -1.93% |
| Load CPU, % of one core | 33.703 | 31.364 | -6.94% |
| Edit CPU median, ms | 4.196 | 3.606 | -14.08% |
| Edit CPU mean, ms | 4.177 | 3.615 | -13.44% |
| Load CPU median, ms | 27.740 | 19.446 | -29.90% |
| Load CPU mean, ms | 27.934 | 19.713 | -29.43% |
| CPU series batch of 160 edits, ms | 101.091 | 88.877 | -12.08% |
| CPU series batch of 20 loads, ms | 81.974 | 62.068 | -24.28% |
| Sampled group peak per worker, MiB | 17.455 | 15.552 | -10.90% |
| Edit latency median, ms | 9.290 | 7.885 | -15.13% |
| Edit latency p95, ms | 15.520 | 12.620 | -18.69% |
| Batch of 160 edits, ms | 87.530 | 73.120 | -16.46% |
| Batch of 20 loads, ms | 81.948 | 62.630 | -23.57% |
| Loaded footprint, MiB | 14.825 | 13.785 | -7.02% |
| Lifetime peak median, MiB | 17.438 | 15.625 | -10.39% |
| Lifetime peak p95, MiB | 18.594 | 16.782 | -9.75% |
| Highest peak, MiB | 19.625 | 17.594 | -10.35% |
| Warm reads per second | 188.278 | 211.114 | +12.13% |
| Warm read median, ms | 3.693 | 3.268 | -11.49% |
| Warm read p95, ms | 15.836 | 13.929 | -12.04% |
| Warm RSS, MiB | 20.422 | 20.656 | +1.15% |

Counts include every slow response among the 3,840 individual edits per build.

| Build | Under 10 ms | Over 50 ms | Over 100 ms | p99 ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Control 32d5a21 | 2278 | 0 | 0 | 30.029 | 44.834 |
| Candidate | 3090 | 0 | 0 | 17.563 | 37.518 |

The process with the largest peak held 15.907 MiB after load. Median growth from load to the final sample was 1.781 MiB across 480 processes. These measurements include allocator behavior.

The CPU measurements use 18 rounds per build. Each batch divides total browser CPU time by 20 times the batch duration. The percentage shown is the median across batches. A shorter batch can raise this percentage even when each edit uses less CPU. The release rules check both. Latency and physical memory come from a separate series of 24 paired rounds. Warm reads use 729 saved tasks over three rotated rounds. Their RSS and individual browser footprints measure different things. The gate also checks for regressions against the control on CPU cost, elapsed time, memory and warm throughput.

In a separate 1,920-edit run per build, Enter accounted for 87.0% of action CPU. Its median CPU cost fell in 12/12 paired rounds. The last column is candidate elapsed time, median / p95.

| Operation | Control CPU ms | Candidate CPU ms | Candidate CPU share | Elapsed ms |
| --- | ---: | ---: | ---: | ---: |
| Fill | 0.310 | 0.266 | 11.9% | 1.63 / 5.49 |
| Enter | 3.113 | 2.647 | 87.0% | 4.23 / 8.52 |
| Read back | 0.037 | 0.032 | 1.2% | 1.07 / 4.95 |

One long-lived offline static browser processed 1,800 requests from three capture sets. It matched 1,797 projected answers and returned explicit no-match errors on 3 absent selectors. Peak footprint was 17.188 MiB, compared with 17.219 MiB for the prior 019dd10 experiment. Median request time was 3.135 ms versus 3.094 ms in that experiment. These are separate runs.

### How memory changes in a long session

Each run uses one fresh process and the local React task list. We compare the last scored executable and this candidate, both profile-optimized. The first workload adds an item, marks it complete and clears it. One original item remains after every cycle. The second workload keeps all 64 new items. The last two workloads keep the same list size. Four runs per build alternate execution order. Labels and list contents are checked after each action sequence.

The runner stops a session after a cycle if its physical high-water mark reaches 64 MiB. This can overshoot the threshold. Common checkpoint values use the last cycle that **all eight sessions** in a workload reached. Peak columns use each individual run’s actual end. The timing includes verification and uses process CPU time. All memory columns are MiB. These probes are separate from the 480-session release check.

| Workload | Commit | Finished | Common cycle | Loaded | At 8 | At 64 | At common | Median peak | Highest peak | CPU ms/cycle |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Add, check, remove | 019dd10 | 4/4 | 256 | 14.16 | 15.44 | 16.15 | 21.81 | 21.81 | 22.92 | 5.55 |
| Add, check, remove | 098e3f6 | 4/4 | 256 | 14.14 | 15.16 | 16.09 | 18.25 | 18.25 | 19.06 | 5.38 |
| Keep adding | 019dd10 | 4/4 | 64 | 14.13 | 16.19 | 27.77 | 27.77 | 27.77 | 28.31 | 3.54 |
| Keep adding | 098e3f6 | 4/4 | 64 | 13.02 | 14.58 | 22.74 | 22.74 | 22.74 | 23.73 | 3.47 |
| Toggle one item | 019dd10 | 4/4 | 256 | 14.56 | 15.31 | 15.53 | 15.84 | 15.84 | 16.81 | 1.74 |
| Toggle one item | 098e3f6 | 4/4 | 256 | 13.56 | 14.14 | 14.40 | 14.80 | 14.80 | 15.64 | 1.77 |
| Replace input | 019dd10 | 4/4 | 256 | 13.77 | 13.97 | 13.98 | 13.98 | 13.98 | 15.02 | 0.12 |
| Replace input | 098e3f6 | 4/4 | 256 | 12.84 | 12.93 | 12.95 | 12.95 | 12.95 | 14.36 | 0.11 |

At cycle 256, with just one remaining item, median footprint went from 21.81 to 18.25 MiB. The new build finished 4/4 runs of 256 cycles. With a growing list, the new build’s median Enter CPU went from 2.01 ms in the first eight additions to 4.47 ms in the final eight at the common checkpoint.

At least one tested long session exceeded 20 MiB. Do not size a fleet using only the short benchmark.

Earlier profiled build 019dd10 SHA-256 `5f745a7f9b510c4ca9f46c1645b52c3fe34822bd97c60fc46cd7286d50547b31`. The new build is the scored 098e3f6 executable.

### Hydrogen storefront

**40/40** live first attempts matched all fields. **0/40** matched without a pending-work signal. This independent comparison contributes no points to the 1,000 tasks and does not affect the package gate. The previous profiled build 019dd10 matched 0/40 in a separate run. Crimson returned usable live results on 40/40 attempts.

**Pending work.** 40/40 live attempts returned at least one primary response to inspect. 40 attempts signaled pending work during extraction, router checks or link reading. Of the 40 matching live attempts, 40 signaled pending work and 0 did not. The separate projected-label probe signaled pending work on 40 attempts. Script-disabled reads reported pending work on 0/40 attempts. These observations do not change the first-attempt score. A response without a pending signal does not establish that the page was fully settled.

| Route | Field matches | Matched with pending work | Matched without pending signal |
| --- | ---: | ---: | ---: |
| Home | 10/10 | 10 | 0 |
| Products | 10/10 | 10 | 0 |
| Snowboard | 10/10 | 10 | 0 |
| Privacy policy | 10/10 | 10 | 0 |

Playwright supplied 40/40 usable references with a 2xx response at the expected address. Main text matched a second observation on 40 of those pages. These samples cannot certify that all hydration or background work finished.

Ten rounds used four public routes. Each live match required initialization, the expected pathname, normalized body and main text, title, heading, sorted destinations with duplicates and the applicable price or policy fields. The separate script-disabled reads matched Chromium’s live body on 29/40 attempts. They do not count toward the live target. No cart write, sign-in or purchase was attempted.

| Mode | Route | Usable | Cold ms | After startup ms | RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crimson live | Home | 10/10 | 1,562.89 | 1,555.59 | 47.52 |
| Crimson live | Products | 10/10 | 1,557.51 | 1,546.97 | 47.15 |
| Crimson live | Snowboard | 10/10 | 1,587.36 | 1,580.69 | 50.14 |
| Crimson live | Privacy policy | 10/10 | 1,474.82 | 1,464.83 | 47.12 |
| Playwright / Chromium live | Home | 10/10 | 444.12 | 247.72 | 314.69 |
| Playwright / Chromium live | Products | 10/10 | 423.27 | 232.26 | 313.87 |
| Playwright / Chromium live | Snowboard | 10/10 | 464.18 | 259.56 | 320.64 |
| Playwright / Chromium live | Privacy policy | 10/10 | 425.84 | 236.63 | 304.56 |
| Crimson scripts disabled | Home | 10/10 | 216.20 | 204.13 | 18.07 |
| Crimson scripts disabled | Products | 10/10 | 196.94 | 187.88 | 18.09 |
| Crimson scripts disabled | Snowboard | 10/10 | 197.57 | 186.28 | 18.70 |
| Crimson scripts disabled | Privacy policy | 10/10 | 191.94 | 184.76 | 18.29 |

The timing and RSS columns use medians across usable responses, including provisional reads with pending work. Cold time includes process startup and network activity. RSS is a process-tree snapshot after the read. The clients made independent requests. Chromium used DOMContentLoaded. Live Crimson required the route and initialization checks. A dash means no usable measurement.

#### Field agreement with live Chromium

| Crimson mode | Route | Body | Main | Title | H1 | Destinations | Price | Former price | Policy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live | Home | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Live | Products | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Live | Snowboard | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — |
| Live | Privacy policy | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | 10/10 |
| Scripts disabled | Home | 9/10 | 9/10 | 10/10 | 10/10 | 7/10 | — | — | — |
| Scripts disabled | Products | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Scripts disabled | Snowboard | 0/10 | 0/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — |
| Scripts disabled | Privacy policy | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | 10/10 |

Fractions show matches over comparisons for which both values were present, including provisional responses. A dash means the field was unavailable or did not apply. Missing values never count as agreements. Static results measure separate script-disabled requests.

| Label policy | Page pairs | Reference anchors | Destinations matched | Extra | Normalized match | Spacing | Content |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default DOM text | 40/40 | 1330 | 1330 | 0 | 940 | 310 | 80 |
| CSS projection | 40/40 | 1330 | 1330 | 0 | 1330 | 0 | 0 |

Labels use Playwright innerText and matching absolute destinations in the same position. Expected anchors include all usable reference pages. Label matches do not establish clickability. Reference anchors were available for 40/40 Playwright attempts.

### Did a Hydrogen control work?

The Community footer button opened on **0/12** saved pages in Crimson and **12/12** in headless Chromium. Crimson reported the expected route and an initialized router on 12/12, with pending work on 12/12 initial reads. Its outcomes were 9 `request_limit`, 3 `script_limit`. A stopped script can already have changed the page. A failed command is no guarantee that nothing happened.

This independent check used three saved captures of each of four routes at 390 × 844. Each successful action had to change `aria-expanded` from false to true and open the associated panel after a single click. Both engines used the saved HTML and JavaScript on loopback. Remote requests were blocked. The main stylesheet and route manifest were unavailable, so this measures logical state on incomplete snapshots. It cannot establish live behavior, visual fidelity or cart support.

The missing manifest returned HTTP 404. Substituting an empty JSON object with HTTP 200 in a separate diagnostic changed Crimson’s manifest requests from 144 to 18. It confirmed 0/12 opens in that diagnostic. Neither test contributes points to the 40 live reads or the 1,000-task benchmark.

### Offline documentation links

A separate offline control checked 4,259 links in 23 saved documents. Projected link reads reported warnings on 21 pages and 0 pages lacked at least one usable link result. Projected labels matched 4,259 individual labels and all labels on 23 pages. Default labels matched 4,226 labels and all labels on 18 pages. CSS projection corrected 33 labels and lost 0 previously matching labels. This set was used for development. These counts pair anchor destinations after URL parsing and removal of empty trailing fragments. Before normalization, 4,192 of 4,259 absolute URL strings matched when preserving duplicate destinations and ignoring order. Whole-body comparisons matched 23/23, with 1 mutually empty. The number of body replies marked unverified was 23/23.

### Historical Hydrogen CPU diagnostic · 6f907d8

These separate observations describe the older 6f907d8 binary. No current CPU comparison is implied.

A separate read-only diagnostic ran three fresh Crimson processes per route with the earlier executable after the head-to-head tests. It checked the route and initialized flag and matched the normalized body, main text, title, heading and link count to an earlier capture. The clock starts after the process handshake. Each column shows medians over successful checks.

| Route | Matched | Elapsed ms | CPU ms | One core % | Open and extract ms | Open CPU ms | Router checks and links CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| / | 3/3 | 1634.04 | 123.81 | 8.10 | 1632.84 | 122.74 | 1.03 |
| /products | 3/3 | 1689.01 | 139.55 | 8.35 | 1687.52 | 138.52 | 1.14 |
| /products/v2-snowboard | 3/3 | 1830.24 | 137.99 | 7.74 | 1828.85 | 136.63 | 1.24 |
| /policies/privacy-policy | 3/3 | 1537.73 | 113.59 | 7.64 | 1536.28 | 112.28 | 1.31 |
| All | 12/12 | 1644.03 | 128.08 | 7.92 | 1642.62 | 127.03 | 1.15 |

CPU includes the worker’s native networking, script execution and extraction. Elapsed time also includes waits and scheduling. Subtracting the two cannot isolate network time. The [HTTPS client](https://github.com/nyfeblade/crimson-agent/blob/6f907d838d0d51b80a98a476c23a919e3eb27159/apps/crimson-agent/https.c#L162-L188) limits a process to 16 request starts per rolling second. This diagnostic did not time rate-limit waits separately.


### Head-to-head benchmark

The original 1,000 questions use fixed expected answers. Scoring accepts a matching result even if background work remains. The local app and session clocks stop at the final read, before the runner checks the answer and verifies server state.  The 600 live reads cover 378 public URLs on 61 hosts with scripts disabled. The other 400 run locally. They cover 120 TodoMVC scenarios, 180 catalog, grid and inventory tasks, and five session workflows for each of 20 synthetic identities. The suite repeats workflows across these inputs. The separate saved-page control repeats each question three times.

Elapsed time in milliseconds shows median / p95 on tasks both engines answered correctly. The cold public reads include process creation, network and extraction. Blood Browser is version 0.1.12.

| Workload | Crimson | Blood Browser | Shared successes | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Live HTTPS | 562/600 | 516/600 | 509 | 158.07 / 596.46 | 450.57 / 873.24 |
| Local app workflows | 300/300 | 299/300 | 299 | 23.45 / 125.67 | 83.64 / 187.53 |
| Local authenticated workflows | 100/100 | 100/100 | 100 | 3.01 / 4.02 | 10.30 / 67.12 |
| Saved HTML (unscored) | 600/600 | 560/600 | 560 | 8.52 / 20.85 | 12.03 / 33.36 |

Crimson was faster on 884 of 908 shared successes. The previous run scored 971 for Crimson and 920 for Blood Browser. Of the 600 public tasks, one former miss passed and 10 former successes failed. Live responses may change between runs. Crimson alone passed 54, Blood Browser alone passed 7 and both missed 31. Independent transfers succeeded on 378/378 URLs. Transfer time was 118.24 / 479.01 ms median / p95. Network measurements are separate from engine comparisons.

| Workload | Measure | Crimson median / p95 | Blood Browser median / p95 |
| --- | ---: | ---: | ---: |
| Live HTTPS | CPU ms | 20.15 / 38.52 | 125.44 / 150.58 |
| Saved HTML | CPU ms | 5.96 / 18.04 | 9.35 / 30.90 |
| Local apps | RSS MiB | 16.56 / 19.16 | 211.00 / 223.94 |
| Local sessions | RSS MiB | 5.66 / 5.83 | 25.30 / 206.33 |

The live runner requested a source copy from Crimson with `--with-source` to check the exact response offline. Its serialization time is included. Across the 509 live successes shared by both engines, median stdout was 227,016 bytes for Crimson and 1,088 for Blood Browser. The actual extracted answers were 1,097 and 1,066 bytes respectively. Reply sizes for live reads include the extra copy. These measurements do not count model tokens.

#### Where Blood Browser won

| Host | Question | Crimson result | Crimson ms | Blood Browser ms | Crimson CPU ms | Blood Browser CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| docs.docker.com | links | ok | 2452.42 | 684.45 | 19.95 | 115.79 |
| www.postgresql.org | table1 | ok | 544.11 | 517.67 | 18.00 | 116.53 |
| docs.julialang.org | resources | network_timeout | 4657.13 | 537.31 | 11.81 | 119.54 |
| www.sqlite.org | outline | ok | 2082.05 | 595.45 | 27.26 | 118.02 |
| obsidian.md | metadata | ok | 1146.31 | 412.09 | 33.25 | 116.50 |
| deno.com | outline | ok | 1530.72 | 496.03 | 23.18 | 116.47 |
| docs.julialang.org | anchors | ok | 413.77 | 358.52 | 19.79 | 117.86 |
| bun.sh | outline | ok | 472.37 | 431.43 | 20.68 | 122.50 |
| en.wikivoyage.org | images | network_timeout | 4023.75 | 463.12 | 10.80 | 141.93 |
| www.raycast.com | outline | network_timeout | 4026.27 | 505.59 | 11.99 | 113.14 |
| www.gov.uk | metadata | ok | 480.63 | 361.47 | 17.00 | 116.76 |
| numpy.org | sections | ok | 2272.87 | 406.59 | 21.23 | 112.55 |
| www.postgresql.org | table1 | network_timeout | 4023.04 | 829.58 | 17.17 | 112.79 |
| ourworldindata.org | hierarchy | ok | 1065.15 | 556.30 | 19.81 | 128.77 |
| docs.python.org | examples | ok | 2246.65 | 374.21 | 17.96 | 120.89 |
| www.gutenberg.org | records | mismatch | 126.91 | 433.92 | 17.62 | 124.17 |
| www.scrapethissite.com | metadata | ok | 1864.68 | 477.46 | 17.47 | 110.35 |
| es.wikipedia.org | navigation | ok | 2121.95 | 444.35 | 22.78 | 126.35 |
| de.wikipedia.org | hierarchy | ok | 493.13 | 463.36 | 41.41 | 164.34 |
| aclanthology.org | crossrefs | ok | 696.52 | 638.33 | 36.61 | 135.98 |
| www.nps.gov | list | ok | 2253.98 | 448.24 | 19.40 | 118.48 |
| en.wikivoyage.org | links | ok | 684.78 | 470.47 | 36.61 | 132.80 |
| www.postgresql.org | examples | ok | 762.80 | 556.55 | 19.75 | 124.95 |
| ourworldindata.org | index | ok | 836.40 | 476.98 | 19.06 | 126.87 |
| www.w3.org | table2 | ok | 3436.09 | 385.10 | 22.13 | 121.03 |
| kubernetes.io | metadata | ok | 441.55 | 425.70 | 28.62 | 122.32 |
| aclanthology.org | index | network_timeout | 4016.78 | 501.99 | 20.01 | 122.44 |
| react.dev | outline | network_timeout | 4024.55 | 418.83 | 11.20 | 121.94 |
| git-scm.com | list | ok | 2032.09 | 662.94 | 20.83 | 118.25 |
| www.usa.gov | images | ok | 404.31 | 382.00 | 16.69 | 120.31 |
| cookie-switch | auth | ok | 18.79 | 10.11 | — | — |

These are independent live requests. Lower process CPU alone does not guarantee a faster response. A mismatch against a saved answer can also reflect a changed page. Cases where neither engine passed remain in the ledger.

### How often a task succeeds within a time budget

Each deadline column counts correct results that arrived within the limit. All attempts stay in the denominator, including failures. Percentiles and maxima use successful attempts only. A cold live read includes the command and network. For local apps and synthetic sessions, cold adds that run’s client startup to navigation and the final read. We checked expected answers and server state after stopping the clock. A matching response may still have pending work. Ready starts with a running client and includes the page load. Neither local clock measures a single edit.

| Clock | Engine | Attempts | Correct | ≤5 ms | ≤10 ms | ≤20 ms | ≤100 ms | Median ms | p95 ms | p99 ms | Max ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live cold | Crimson | 600 | 562 | 0 | 0 | 0 | 73 | 161.033 | 649.142 | 2246.649 | 3436.085 |
| Live cold | Blood Browser | 600 | 516 | 0 | 0 | 0 | 0 | 451.69 | 873.241 | 1990.43 | 6439.744 |
| App cold | Crimson | 300 | 300 | 0 | 3 | 77 | 269 | 29.141 | 130.392 | 146.577 | 162.541 |
| App ready | Crimson | 300 | 300 | 6 | 39 | 107 | 269 | 23.448 | 125.222 | 141.658 | 153.547 |
| App cold | Blood Browser | 300 | 299 | 0 | 0 | 0 | 200 | 89.62 | 192.916 | 202.479 | 208.93 |
| App ready | Blood Browser | 300 | 299 | 0 | 0 | 0 | 207 | 83.643 | 187.529 | 196.256 | 203.638 |
| Auth cold | Crimson | 100 | 100 | 0 | 91 | 99 | 100 | 8.44 | 10.973 | 12.757 | 56.394 |
| Auth ready | Crimson | 100 | 100 | 99 | 99 | 100 | 100 | 3.013 | 4.018 | 4.318 | 18.79 |
| Auth cold | Blood Browser | 100 | 100 | 0 | 0 | 75 | 99 | 16.112 | 73.999 | 75.74 | 874.759 |
| Auth ready | Blood Browser | 100 | 100 | 0 | 43 | 80 | 99 | 10.302 | 67.119 | 69.821 | 868.349 |

#### How concentrated are the misses?

A host or page counts once. Each column describes its results on the frozen public questions. A page may have changed since the answers were recorded. This table does not measure all features of a site.

| Engine | Unit | All passed | Some passed | None passed | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crimson | Hosts | 43 | 18 | 0 | 61 |
| Crimson | Pages | 345 | 13 | 20 | 378 |
| Blood Browser | Hosts | 35 | 25 | 1 | 61 |
| Blood Browser | Pages | 309 | 28 | 41 | 378 |

### Accuracy checks and limits

- Of 38 public misses against the frozen answers, Chromium returned the same answer on 29 of the exact responses and found no matching element on 2. There were 7 network timeouts with no HTML to compare. The original scores include every miss. The release gate requires at least 599 exact current answers out of 600. Missing selectors are counted as failures.
- Across all 600 tasks, Chromium agreed on 591 raw DOM answers. If the original answers are interpreted as visible text, 70 differ and 9 explicitly failed. For 591 captures with a visible-text reference, default Chromium-visible matches totaled 521 and CSS-projected matches totaled 591. Only the projection matched on 70 tasks and only the default matched on 0. The projection had a warning or pending signal on 586 matching answers. Another 9 tasks lacked a visible reference. Each same-response check runs without page scripts. These reads do not establish live JavaScript compatibility.
- Candidate and control 32d5a21 returned identical answer records on 600/600 independently captured web tasks and 400/400 interactive tasks. The candidate matched 598/600 fresh references and the control matched 598/600.
- 72/72 jQuery timing comparisons favored Crimson over Blood Browser. The jQuery median / p95 was 35.38 / 149.30 ms for Crimson and 87.13 / 197.60 ms for Blood Browser. Across task medians the count was 12/12.
- Matches against Node on targeted development probes were scope 15/16, script 46/46, accessor 140/140, matrix2 526/526, String search 6,720/6,720, Numeric character reads and length 408/408, Binary expressions and patterns 1,224/1,224. These cases do not measure general JavaScript support.
- Among 2 absent selectors, 2 separate caption and ordered-header probes matched Chromium, returning 23 rows in total. A matching table structure cannot independently verify the data. The original results remain unchanged.

The seven timeouts affected seven different hosts. The completion times for the two-browser pairs fall within three consecutive clock seconds. Those timestamps do not tell us when each request stalled or why. A later independent transfer with curl and a 12-second limit returned HTML on 7/7. Crimson matched Chromium on 7/7 replays of those separate responses and returned the original answer on 21/21 frozen replays for the same tasks. These checks give no credit to the scored four-second requests.

An unscored Codex MCP smoke test timed out on the first HTTPS request to example.com. A separate retry returned the title and correctly refused an ungranted origin. This happened before the storefront and scored runs. No scored answers were replaced.

### Follow-up checks on [3ee0b24](https://github.com/nyfeblade/crimson-agent/tree/3ee0b2467b9ce9b4599fb9a57cc73b7888e9e436)

This [source build](https://github.com/nyfeblade/crimson-agent/blob/3ee0b2467b9ce9b4599fb9a57cc73b7888e9e436/README.md#reject-a-provisional-result) adds `--require-settled` for live CLI reads. A pending timer now gives callers who opt in an exit code of 2 and no answer on stdout. The engine also checks interrupted frames, stops subsequent input events and queued requests after script exhaustion, and supports buffered Fetch readers and same-origin media types. Already executed actions cannot be rolled back.

Blood 0.0.25 with runtime scrubbing passed 1,668 tests. The integration suite passed. The 600 saved reads and 400 local workflows preserved all 1,000 answer digests, sizes and outcomes. The saved Hydrogen disclosure test still failed 12 times, with nine request limits and three script limits. Chromium opened the panel on all 12 saved pages. The live 1,000-task score and 40 storefront reads above belong to 098e3f6. The follow-up has no new live score or package approval.

For a separate cost check we alternated 80 pairs of fresh single-process sessions with the same local React app. Both executables used release builds with symbols, without profile training. Each returned 640 correct edits. Each value below is a median across sessions. Edit CPU averages the eight edits per session. These results cannot establish equivalence at 20 concurrent browsers.

| Commit | Load elapsed ms | Load CPU ms | CPU ms per edit | Lifetime peak MiB |
| --- | ---: | ---: | ---: | ---: |
| 098e3f6 | 22.951 | 21.462 | 2.714 | 15.930 |
| 3ee0b24 | 22.931 | 21.444 | 2.704 | 15.649 |

### Release decision

The package gate blocked the candidate on these checks.

- live: bbecf5d2574c-resources missing or mismatched live capture
- edit_cpu_pct 33.2679 must be <= 18
- load_cpu_pct 31.3644 must be <= 20
- edit_cpu_ms 3.60554 must be <= 1.8
- mean_edit_cpu_ms 3.61502 must be <= 1.8
- edit_p95_ms 12.62 must be < 10
- warm_rss_mib regressed from 20.4219 to 20.6562

Built with Blood 0.0.25 on Apple M1 Pro, macOS 27.2.1. The control was 7,314,913 bytes. The candidate was 7,085,958 bytes. The scrubbed suite passed 1,653/1,653 with no lint findings. All 960 generated JavaScript comparisons matched. The 23 keyboard scenarios returned the same 95 replies as 019dd10. Local integration checks passed for Playwright, Puppeteer, Selenium and the MCP client. The optional `make profiled` build for this candidate reported zero stale functions and 1,803 unprofiled functions.

- Candidate SHA-256 `829077c2f67413a3b4e66a86965c05bbca00017c97e1b459f0ff58fe1647fab9`
- Control SHA-256 `aa6672aaa83d995352748b244435963c22a94a01aa2ddce656dc7983a9a7575e`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## December 30, 2026 · Crimson Agent 019dd10

**Crimson 971/1,000 · Blood Browser 920/1,000 · Package gate blocked.** [Task ledger](turn-results.csv) · [Candidate 019dd10](https://github.com/nyfeblade/crimson-agent/commit/019dd100ebfe1e8180aa0e59608d56bbf25384e3) · [Control 32d5a21](https://github.com/nyfeblade/crimson-agent/commit/32d5a21f8737182cc10cd744817b9a698c37d876) · [Release rules](RELEASE-GATE.md)

This experimental macOS arm64 build and the control ran on the same hardware. The 1,000-task comparison uses fixed questions and answers, including unchanged public selectors. A separate response replay checks what Chromium extracted from the exact HTML Crimson received. This evidence covers the tested tasks and cannot establish compatibility with arbitrary websites.

### Styled control follow-up on [aaac7f7](https://github.com/nyfeblade/crimson-agent/commit/aaac7f7f30d60856b1340bf6ce03c086f561c1ac)

**120/120 styled workflows passed, including all 110 clicks.** The original 019dd10 build passed 60/120. We embedded the same 15 local CSS files into ten TodoMVC implementations in memory. The 60 workflows requiring clicks went from 0/60 to 60/60. All 60 workflows without clicks still passed. Chromium completed the same 60 click workflows without forced input. These are repeated control patterns on local applications.

Two changes fixed the failures. Crimson now uses the final containing block to place positioned descendants through static wrappers. An unset supported inline style reads as an empty string, and clearing a style removes earlier declarations. The intermediate version fixed 54 failures but left six Vue workflows unable to find a layout box. Clearing the old display declaration fixed those six. The click guard still checks what is actually under the pointer.

The updated build matched 48/48 further synthetic Chromium comparisons of geometry and interaction, including 24/24 successful clicks and 24/24 correctly refused overlays. It passed 23 geometry and input checks, ten image comparisons with and without wrappers, 1,643 scrubbed tests and seven release-check tests. This test covers explicit inline changes made by scripts. Synchronizing style attributes from the original markup and JavaScript property reflection still have gaps. The 1,000 saved and local outcomes, answer lengths and digests were unchanged. No fresh public-site or Hydrogen score is assigned to this build.

#### Matched development builds

These figures compare two Apple Silicon release builds with symbols and no profile-guided optimization. The reference is [050189b](https://github.com/nyfeblade/crimson-agent/commit/050189b4763c0e215552e4d1815ec7497ccda319). They have a different build configuration from the timed 1,000-task comparison. The React results used 20 processes, 24 paired rounds of 160 edits and 18 separate CPU rounds per build. CPU percentages describe one core per browser during the batch.

| Measure | Reference | Updated |
| --- | ---: | ---: |
| Correct React edits | 3840 | 3840 |
| Median edit ms | 9.434 | 9.158 |
| Edit p95 ms | 16.065 | 15.357 |
| Maximum edit ms | 46.767 | 93.030 |
| Median batch ms | 86.975 | 85.710 |
| Maximum batch ms | 102.518 | 235.380 |
| Median process peak MiB | 16.360 | 16.344 |
| Process peak p95 MiB | 17.438 | 17.375 |
| Maximum process peak MiB | 18.219 | 18.454 |
| Processes below 20 MiB | 480 | 480 |
| Editing CPU % | 32.354 | 31.339 |
| Loading CPU % | 31.229 | 32.053 |
| Median CPU ms per edit | 3.920 | 3.937 |
| Mean CPU ms per edit | 3.983 | 3.958 |
| Median CPU ms per load | 22.620 | 22.870 |
| Correct in three warm runs / 729 | 729 | 729 |
| Warm median ms | 4.170 | 4.216 |
| Warm p95 ms | 17.942 | 17.725 |
| Warm RSS MiB | 20.891 | 20.812 |
| Correct warm reads/s | 161.296 | 160.616 |

The highest edit time and the maximum footprint both rose. All short React sessions stayed under 20 MiB. The tail-latency and CPU goals remain open. Warm throughput fell by 0.42% and loading CPU rose by 0.82 percentage points. These observations do not isolate the cause of the differences. The earlier long-session and live results use different binaries. Nothing in this follow-up changes the blocked package decision.

Reference SHA-256 `60c09bb3710ac2e915c2d7f62ed429e17d064b58c9f7391701f99a2d692e852e`. Updated SHA-256 `1c71d73ac6db1cba56115aa5e9958fb40b57df545e2404e3aa6c596905bcdff0`.

### Hydrogen follow-up on [050189b](https://github.com/nyfeblade/crimson-agent/commit/050189b4763c0e215552e4d1815ec7497ccda319)

The scored 019dd10 build rejected all 40 live checks before reading the router property. A page can keep a zero-delay timer running even when its router has initialized. The follow-up checks whether reading the property itself queued immediate work. Earlier callbacks remain visible as pending, and the agent still refuses a failed predicate. A separate table guard now rejects missing cells and merged rows when ordered headers are required.

**40/40 routes initialized, 40/40 matched the checked fields and 0/40 matched without pending work.** 40 initialized routes still reported work in progress. These observations cannot certify that the page finished updating.

| Hydrogen page | Initialized / 10 | Matched / 10 | Pending | Crimson cold ms | Chromium cold ms | Crimson RSS MiB | Chromium RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Home | 10 | 10 | 10 | 1,535.25 | 419.53 | 47.65 | 311.15 |
| Products | 10 | 10 | 10 | 1,586.16 | 404.00 | 47.64 | 310.91 |
| Snowboard | 10 | 10 | 10 | 1,549.64 | 423.28 | 49.62 | 315.28 |
| Privacy policy | 10 | 10 | 10 | 1,500.36 | 387.08 | 48.00 | 299.67 |

Each run used a fresh process. The table shows medians for usable reads including startup and network time, with process-tree RSS sampled after reading. Crimson and Playwright with Chromium made separate live requests. The checks cover the initialized flag, route, title, heading, normalized body and main text and all link destinations including duplicates. Current and previous prices matched in 10/10 and 10/10 trials. Policy wording matched in 10/10. No cart, login or payment action was tested in this run. The checks happen in sequence and can see different moments of the page.

Link labels were checked separately. Of 1,330 expected links, 1,330 destinations matched in order. Default labels matched after whitespace normalization on 940 links. The optional CSS-aware link query matched 1,330 labels after normalization, with 0 spacing differences and 0 content differences.

The follow-up matched the control’s answer digests, lengths and outcomes on all 1,000 saved and local tasks. It passed 1,636 scrubbed tests and seven release-check tests. The [Python session client](https://github.com/nyfeblade/crimson-agent/commit/52bb0349a26a1d52f4f671f165801811ea42df59) now preserves pending warnings on opens, action receipts, checkpoints and forks. Its 11 tests passed against the follow-up binary.

The timed 1,000-task comparison and release decision below still apply to **019dd10**. The follow-up had no new timed head-to-head run. Its macOS arm64 executable was 7,069,398 bytes, SHA-256 `b03db975060b64c1cb8a7d77165e2040299a5ef86e6847874f53ce45e0add243`. No new download was published.

### What counts as a correct answer

The benchmark accepts either of two frozen references, one based on DOM content and the other on rendered text. Session tasks also require a verified change on the server. The same answer can match both references. The columns overlap. All three comparisons below use the same 1,000 first attempts.

| Workload | Crimson either | Blood Browser either | Crimson DOM | Blood Browser DOM | Crimson visible | Blood Browser visible |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Public reads (600) | 571 | 520 | 571 | 461 | 501 | 518 |
| App tasks (300) | 300 | 300 | 300 | 216 | 216 | 300 |
| Synthetic sessions (100) | 100 | 100 | 100 | 100 | 100 | 100 |
| Total (1,000) | 971 | 920 | 971 | 777 | 817 | 918 |

The choice matters for agents that need visible text. Blood Browser matched the frozen visible reference more often. Crimson matched the DOM reference more often. Neither score measures the fidelity of a rendered screenshot. The later comparison on identical HTML uses a different input and checks a separate CSS-aware read.

The task ledger shows both matches for each engine. Counting only the status string `ok` would exclude 59 accepted Blood Browser web responses labeled `visible`. Among the local app tasks, 84 of its `ok` responses matched only the visible reference. The totals above were recomputed from answer digests.

### Explicit visible text on saved inputs

The default read matched the visible reference on 844 of 1,000 offline attempts. Requesting `visible: true` matched all 1,000 normalized answers. **715 of those replies warned that stylesheets were unavailable.** Only 285 matched without a warning. The agent could compare against a reference in this test. In ordinary use, a matching string cannot be assumed.

| Offline workload | Default matches | Visible mode matches | Missing stylesheets | Matches without warnings |
| --- | ---: | ---: | ---: | ---: |
| Saved pages | 528 | 600 | 595 | 5 |
| App workflows | 216 | 300 | 120 | 180 |
| Synthetic sessions | 100 | 100 | 0 | 100 |

Both offline modes used the same saved pages and local workflows. The gain was 156 matches, including 72 on saved pages and 84 on local apps. The 817 visible matches in the scored run used fresh responses for the web portion. They are a different baseline. This diagnostic changes neither the original 971 score nor the release decision.

The offline run had no permission to fetch external stylesheets. The engine warned before attempting those requests. That warning covered 595 saved reads and all 120 TodoMVC workflows. All 100 synthetic sessions passed server verification. The final reads had no pending flags, errors or empty results. CSS-aware extraction is still an approximation of the rendered text.

### Original styled control failures on 019dd10

The 1,000-task benchmark passed all 120 TodoMVC workflows without loading their external stylesheets. We repeated these workflows after embedding the original 15 local CSS files in memory. This changes the input, so these results are reported separately.

| With the fixture styles applied | Crimson 019dd10 | Chromium 161 via Playwright |
| --- | ---: | ---: |
| Workflows without a click | 60/60 | Not repeated |
| Workflows requiring clicks | 0/60 | 60/60 |

Crimson stopped at the first checkbox in all 60 failures. It reported an obstruction in 54 and could not find a layout box in six. In Chromium, the first target was a transparent 40 × 40 pixel checkbox in every case. The checkbox itself received the center hit. All 110 clicks completed without forced input. The 60 workflows repeat a common control pattern in ten implementations.

This is a launch risk for agents using custom-styled form controls. Treat a missing or covered target as a failed action. A successful text read alone gives no evidence that a control can be clicked.

### Readiness and delayed changes

These separate, synthetic checks vary timer delays, frame ordering, promises and edits. JSONL and MCP exercise the same cases. The CLI uses a smaller subset. Each row counts a response as pending if the receipt reports unsettled work or the CLI warned about pending timers. Pending responses receive no credit even when the price happens to match. The expected final price is $24. A match describes the observed value and does not certify that the page has fully settled.

| Interface | Checks | Final value matched | Pending signal | Explicit error | Unflagged mismatch |
| --- | ---: | ---: | ---: | ---: | ---: |
| JSONL | 141 | 112 | 29 | 0 | 0 |
| MCP | 141 | 112 | 29 | 0 | 0 |
| CLI | 15 | 10 | 5 | 0 | 0 |

The engine matched 6/6 expected timer and animation-frame sequences. The repeating timer case returned an explicit not_ready with two timers outstanding. On four additional property descriptor probes, 4/4 matched Node and 4/4 improved on the prior profiled build. These development probes add no scored tasks.

A separate synthetic price grid uses 100 cases with hidden or stale prices and delayed updates. The two rows replay the same inputs. A warning counts as flagged even when the value matches. These checks cannot estimate the frequency of silent errors on arbitrary websites.

| Price check | Matched | Flagged | Refused | Silent mismatch |
| --- | ---: | ---: | ---: | ---: |
| Default | 80 | 20 | 0 | 0 |
| Explicit wait | 100 | 0 | 0 | 0 |

### Combined Enter experiment

One MCP call fills the field, dispatches Enter, then reads back the ordered labels. Each arm of this local comparison used a profiled executable. All six execution orders ran four times with 20 new workers and eight verified edits each. The timer excludes startup and the final memory query. Peak memory includes startup through the last edit. The ordinary three-call path remains the release check.

| Twenty React browsers | 6f907d8, 3 calls | 019dd10, 3 calls | 019dd10, 1 call |
| --- | ---: | ---: | ---: |
| Verified edits | 3840 | 3840 | 3840 |
| Client calls per edit | 3 | 3 | 1 |
| Median elapsed ms | 6.499 | 6.300 | 5.515 |
| p95 elapsed ms | 10.718 | 10.999 | 10.358 |
| Max elapsed ms | 42.508 | 44.664 | 39.687 |
| Median CPU ms per edit | 3.174 | 3.116 | 2.995 |
| Mean CPU ms per edit | 3.225 | 3.183 | 3.065 |
| CPU p95 ms per edit | 3.760 | 3.689 | 3.671 |
| One core % per browser | 42.600 | 42.068 | 43.866 |
| Batch median ms | 60.071 | 61.223 | 55.861 |
| Batch p95 ms | 67.722 | 70.682 | 61.861 |
| Peak median MiB | 16.266 | 16.336 | 16.297 |
| Peak p95 MiB | 17.266 | 17.297 | 17.360 |
| Highest peak MiB | 18.157 | 18.016 | 17.922 |
| Peaks below 20 MiB out of 480 | 480 | 480 | 480 |

Median throughput across 20 workers was 2,663.5 edits/s on the prior profiled build, 2,613.5 on the new three-call path and 2,864.3 with one call. These local times include controller scheduling and verification. The agent cannot intervene between filling and submitting in the combined call.

On the same build, combining the calls changed the median by -12.46%, p95 by -5.82% and mean CPU cost by -3.72%. The combined call won 18/24 paired rounds by median elapsed time. CPU costs here are eight-edit averages per worker. Utilization is the median fraction of one core per worker over each group batch. A shorter batch can raise utilization even if CPU cost per edit falls.

### Enter and React performance

Twenty independent browser processes loaded a local React app. Each submitted eight edits. The targets are at most 18% of one core while editing, 20% loading, 1.8 ms of CPU per edit at both median and mean, and under 10 ms at both median and p95 elapsed time. Every edit required an exact match of the entire ordered list so far. The extended run checked 3,840 edits in 480 processes. 480/480 stayed below 20 MiB from startup through the last measurement.

| Measurement | Control | Candidate | Relative change |
| --- | ---: | ---: | ---: |
| Edit CPU, % of one core | 35.659 | 35.617 | -0.12% |
| Load CPU, % of one core | 35.643 | 32.428 | -9.02% |
| Edit CPU median, ms | 4.303 | 3.790 | -11.92% |
| Edit CPU mean, ms | 4.313 | 3.806 | -11.76% |
| Load CPU median, ms | 28.138 | 19.824 | -29.55% |
| Load CPU mean, ms | 28.311 | 20.241 | -28.50% |
| CPU series batch of 160 edits, ms | 97.439 | 86.176 | -11.56% |
| CPU series batch of 20 loads, ms | 79.305 | 62.526 | -21.16% |
| Sampled group peak per worker, MiB | 17.585 | 16.338 | -7.09% |
| Edit latency median, ms | 9.116 | 7.884 | -13.51% |
| Edit latency p95, ms | 14.897 | 13.228 | -11.20% |
| Batch of 160 edits, ms | 84.144 | 74.299 | -11.70% |
| Batch of 20 loads, ms | 80.031 | 63.314 | -20.89% |
| Loaded footprint, MiB | 14.922 | 14.285 | -4.27% |
| Lifetime peak median, MiB | 17.625 | 16.352 | -7.23% |
| Lifetime peak p95, MiB | 18.610 | 17.297 | -7.05% |
| Highest peak, MiB | 19.563 | 18.454 | -5.67% |
| Warm reads per second | 194.026 | 218.783 | +12.76% |
| Warm read median, ms | 3.476 | 3.090 | -11.09% |
| Warm read p95, ms | 15.461 | 13.535 | -12.45% |
| Warm RSS, MiB | 20.406 | 20.641 | +1.15% |

Counts include every slow response among the 3,840 individual edits per build.

| Build | Under 10 ms | Over 50 ms | Over 100 ms | p99 ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Control 32d5a21 | 2392 | 0 | 0 | 20.097 | 37.352 |
| Candidate | 2966 | 0 | 0 | 17.606 | 26.580 |

The process with the largest peak held 16.219 MiB after load. Median growth from load to the final sample was 2.047 MiB across 480 processes. These measurements include allocator behavior.

The CPU measurements use 18 rounds per build. Each batch divides total browser CPU time by 20 times the batch duration. The percentage shown is the median across batches. A shorter batch can raise this percentage even when each edit uses less CPU. The release rules check both. Latency and physical memory come from a separate series of 24 paired rounds. Warm reads use 729 saved tasks over three rotated rounds. Their RSS and individual browser footprints measure different things. The gate also checks for regressions against the control on CPU cost, elapsed time, memory and warm throughput.

In a separate 1,920-edit run per build, Enter accounted for 86.2% of action CPU. Its median CPU cost fell in 12/12 paired rounds. The last column is candidate elapsed time, median / p95.

| Operation | Control CPU ms | Candidate CPU ms | Candidate CPU share | Elapsed ms |
| --- | ---: | ---: | ---: | ---: |
| Fill | 0.377 | 0.384 | 12.6% | 1.69 / 4.83 |
| Enter | 3.083 | 2.629 | 86.2% | 4.13 / 7.30 |
| Read back | 0.038 | 0.033 | 1.2% | 1.10 / 3.82 |

One long-lived offline static browser processed 1,800 requests from three capture sets. It matched 1,797 projected answers and returned explicit no-match errors on 3 absent selectors. Peak footprint was 17.219 MiB, compared with 17.250 MiB for the prior 6f907d8 experiment. Median request time was 3.094 ms versus 2.678 ms in that experiment. These are separate runs.

### How memory changes in a long session

Each run uses one fresh process and the local React task list. We compare the two profiled executables immediately before and after the style buffer change. The first workload adds an item, marks it complete and clears it. One original item remains after every cycle. The second workload keeps all 64 new items. The last two workloads keep the same list size. Four runs per build alternate execution order. Labels and list contents are checked after each action sequence.

The runner stops a session after a cycle if its physical high-water mark reaches 64 MiB. This can overshoot the threshold. Common checkpoint values use the last cycle that **all eight sessions** in a workload reached. Peak columns use each individual run’s actual end. The timing includes verification and uses process CPU time. All memory columns are MiB. These probes are separate from the 480-session release check.

| Workload | Commit | Finished | Common cycle | Loaded | At 8 | At 64 | At common | Median peak | Highest peak | CPU ms/cycle |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Add, check, remove | db7c1e1 | 0/4 | 232 | 13.75 | 14.84 | 16.21 | 60.73 | 65.54 | 68.09 | 5.42 |
| Add, check, remove | 019dd10 | 4/4 | 232 | 13.77 | 14.84 | 15.56 | 19.91 | 20.29 | 20.92 | 5.19 |
| Keep adding | db7c1e1 | 4/4 | 64 | 13.10 | 14.94 | 25.33 | 25.33 | 25.33 | 27.20 | 3.33 |
| Keep adding | 019dd10 | 4/4 | 64 | 13.08 | 14.91 | 24.05 | 24.05 | 24.05 | 24.06 | 3.27 |
| Toggle one item | db7c1e1 | 4/4 | 256 | 13.75 | 14.50 | 14.66 | 14.84 | 14.84 | 14.88 | 1.67 |
| Toggle one item | 019dd10 | 4/4 | 256 | 13.77 | 14.50 | 14.66 | 14.84 | 14.84 | 15.00 | 1.65 |
| Replace input | db7c1e1 | 4/4 | 256 | 14.09 | 14.31 | 14.32 | 14.32 | 14.32 | 14.89 | 0.11 |
| Replace input | 019dd10 | 4/4 | 256 | 13.77 | 13.97 | 13.98 | 13.98 | 13.98 | 14.00 | 0.11 |

At cycle 232, with just one remaining item, median footprint went from 60.73 to 19.91 MiB. The new build finished 4/4 runs of 256 cycles. With a growing list, the new build’s median Enter CPU went from 1.92 ms in the first eight additions to 4.37 ms in the final eight at the common checkpoint.

The old layout path allocated a fresh style for every DOM slot on every relayout, including removed nodes. Profiling traced a large allocation to this operation. On a separate diagnostic run macOS reported 93.6 MiB in empty large allocator regions at cycle 256. The fix reuses the previous buffer and resets every slot to avoid stale styles. The document still retains node IDs and the buffer can grow. At least one tested long session exceeded 20 MiB. Do not size a fleet using only the short benchmark.

Earlier profiled build [db7c1e1](https://github.com/nyfeblade/crimson-agent/commit/db7c1e1903a36b1c6d7322e5390e2eee29ce2d54) SHA-256 `22c718fddf944e21a09ca6aee94f6860f3b6aac5d0f1a8cea93d623807a6402e`. The new build is the scored 019dd10 executable.

### Hydrogen storefront on the original scored build

The independent Hydrogen target failed with 0/40 complete matches. These 40 trials contribute no points to the 1,000 scored tasks or the package decision. The previous profiled build 6f907d8 matched 40/40 in a separate run. All 40 first attempts returned `not_ready`. Crimson produced no usable live page, text digest, price, policy or link result. There is no successful live latency or memory sample to compare with Chromium.

Ten rounds used four public routes. Each live match required initialization, the expected pathname, normalized body and main text, title, heading, sorted destinations with duplicates and the applicable price or policy fields. The separate script-disabled reads matched Chromium’s live body on 28/40 attempts. They do not count toward the live target. No cart write, sign-in or purchase was attempted.

| Mode | Route | Usable | Cold ms | After startup ms | RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crimson live | Home | 0/10 | — | — | — |
| Crimson live | Products | 0/10 | — | — | — |
| Crimson live | Snowboard | 0/10 | — | — | — |
| Crimson live | Privacy policy | 0/10 | — | — | — |
| Playwright / Chromium live | Home | 10/10 | 467.74 | 276.65 | 306.69 |
| Playwright / Chromium live | Products | 10/10 | 428.27 | 250.88 | 311.48 |
| Playwright / Chromium live | Snowboard | 10/10 | 452.20 | 275.28 | 314.87 |
| Playwright / Chromium live | Privacy policy | 10/10 | 421.86 | 246.53 | 299.74 |
| Crimson scripts disabled | Home | 10/10 | 205.91 | 196.61 | 18.05 |
| Crimson scripts disabled | Products | 10/10 | 223.45 | 214.76 | 18.18 |
| Crimson scripts disabled | Snowboard | 10/10 | 226.28 | 213.56 | 18.70 |
| Crimson scripts disabled | Privacy policy | 10/10 | 204.30 | 194.03 | 18.25 |

The timing and RSS columns use medians across usable responses only. Cold time includes process startup and network activity. RSS is a process-tree snapshot after the read. The clients made independent requests. Chromium used DOMContentLoaded. Live Crimson required the route and initialization checks. A dash means no usable measurement.

#### Failed live attempts

| Route | Unusable | Status counts | Until failure ms | RSS at failure MiB |
| --- | ---: | ---: | ---: | ---: |
| Home | 10/10 | not_ready (10) | 1,542.45 | 47.75 |
| Products | 10/10 | not_ready (10) | 1,542.46 | 47.97 |
| Snowboard | 10/10 | not_ready (10) | 1,603.65 | 51.03 |
| Privacy policy | 10/10 | not_ready (10) | 1,536.89 | 48.61 |

These medians describe the cost of returning an unusable result. They are excluded from usable page timings. The failed attempts remain in the 40-trial denominator.

#### Field agreement with live Chromium

| Crimson mode | Route | Body | Main | Title | H1 | Destinations | Price | Former price | Policy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live | Home | — | — | — | — | — | — | — | — |
| Live | Products | — | — | — | — | — | — | — | — |
| Live | Snowboard | — | — | — | — | — | — | — | — |
| Live | Privacy policy | — | — | — | — | — | — | — | — |
| Scripts disabled | Home | 8/10 | 8/10 | 10/10 | 10/10 | 9/10 | — | — | — |
| Scripts disabled | Products | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | — |
| Scripts disabled | Snowboard | 0/10 | 0/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — |
| Scripts disabled | Privacy policy | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — | — | 10/10 |

Fractions show matches over comparisons for which both values were present. A dash means the field was unavailable or did not apply. Missing values never count as agreements. Static results measure separate script-disabled requests.

Playwright recorded 1,330 reference anchors. Neither the default nor the CSS-projected live link check had a usable Crimson response. Link-label agreement is unavailable.

### Offline documentation links

A separate offline control checked 4,259 links in 23 saved documents. Projected link reads reported warnings on 21 pages and 0 pages lacked at least one usable link result. Projected labels matched 4,259 individual labels and all labels on 23 pages. Default labels matched 4,226 labels and all labels on 18 pages. CSS projection corrected 33 labels and lost 0 previously matching labels. This set was used for development. These counts pair anchor destinations after URL parsing and removal of empty trailing fragments. Before normalization, 4,192 of 4,259 absolute URL strings matched when preserving duplicate destinations and ignoring order. Whole-body comparisons matched 23/23, with 1 mutually empty. The number of body replies marked unverified was 23/23.

### Historical Hydrogen CPU diagnostic · 6f907d8

These separate observations describe the prior profiled binary. No current CPU comparison is implied.

A separate read-only diagnostic ran three fresh Crimson processes per route with the earlier executable after the head-to-head tests. It checked the route and initialized flag and matched the normalized body, main text, title, heading and link count to an earlier capture. The clock starts after the process handshake. Each column shows medians over successful checks.

| Route | Matched | Elapsed ms | CPU ms | One core % | Open and extract ms | Open CPU ms | Router checks and links CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| / | 3/3 | 1634.04 | 123.81 | 8.10 | 1632.84 | 122.74 | 1.03 |
| /products | 3/3 | 1689.01 | 139.55 | 8.35 | 1687.52 | 138.52 | 1.14 |
| /products/v2-snowboard | 3/3 | 1830.24 | 137.99 | 7.74 | 1828.85 | 136.63 | 1.24 |
| /policies/privacy-policy | 3/3 | 1537.73 | 113.59 | 7.64 | 1536.28 | 112.28 | 1.31 |
| All | 12/12 | 1644.03 | 128.08 | 7.92 | 1642.62 | 127.03 | 1.15 |

CPU includes the worker’s native networking, script execution and extraction. Elapsed time also includes waits and scheduling. Subtracting the two cannot isolate network time. The [HTTPS client](https://github.com/nyfeblade/crimson-agent/blob/6f907d838d0d51b80a98a476c23a919e3eb27159/apps/crimson-agent/https.c#L162-L188) limits a process to 16 request starts per rolling second. This diagnostic did not time rate-limit waits separately.


### Head-to-head benchmark

The original 1,000 questions use fixed expected answers. The 600 live reads cover 378 public URLs on 61 hosts with scripts disabled. The other 400 run locally. They cover 120 TodoMVC scenarios, 180 catalog, grid and inventory tasks, and five session workflows for each of 20 synthetic identities. The suite repeats workflows across these inputs. The separate saved-page control repeats each question three times.

Elapsed time in milliseconds shows median / p95 on tasks both engines answered correctly. The cold public reads include process creation, network and extraction. Blood Browser is version 0.1.12.

| Workload | Crimson | Blood Browser | Shared successes | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Live HTTPS | 571/600 | 520/600 | 520 | 150.98 / 402.46 | 424.96 / 736.30 |
| Local app workflows | 300/300 | 300/300 | 300 | 23.62 / 130.36 | 82.48 / 184.68 |
| Local authenticated workflows | 100/100 | 100/100 | 100 | 3.03 / 3.95 | 9.89 / 65.53 |
| Saved HTML (unscored) | 600/600 | 560/600 | 560 | 8.09 / 20.17 | 11.37 / 31.88 |

Crimson was faster on 910 of 920 shared successes. The previous run scored 974 for Crimson and 922 for Blood Browser. Of the 600 public tasks, 0 prior misses now passed and 3 prior successes now missed. Live responses may change between runs. Crimson alone passed 51, Blood Browser alone passed 0 and both missed 29. Independent transfers succeeded on 378/378 URLs. Transfer time was 120.33 / 437.98 ms median / p95. Network measurements are separate from engine comparisons.

| Workload | Measure | Crimson median / p95 | Blood Browser median / p95 |
| --- | ---: | ---: | ---: |
| Live HTTPS | CPU ms | 19.44 / 37.52 | 122.98 / 147.11 |
| Saved HTML | CPU ms | 5.73 / 17.63 | 9.04 / 29.76 |
| Local apps | RSS MiB | 17.66 / 20.12 | 210.67 / 224.25 |
| Local sessions | RSS MiB | 5.58 / 5.84 | 25.30 / 206.48 |

The live runner requested a source copy from Crimson with `--with-source` to check the exact response offline. Its serialization time is included. Across the 520 live successes shared by both engines, median stdout was 225,878.0 bytes for Crimson and 1,091.0 for Blood Browser. The actual extracted answers were 1,116.0 and 1,077.0 bytes respectively. Reply sizes for live reads include the extra copy. These measurements do not count model tokens.

#### Where Blood Browser won

| Host | Question | Crimson result | Crimson ms | Blood Browser ms | Crimson CPU ms | Blood Browser CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| www.mozilla.org | links | ok | 426.95 | 420.26 | 16.37 | 130.43 |
| ourworldindata.org | media | ok | 723.00 | 499.96 | 18.68 | 119.71 |
| en.wikipedia.org | citations | ok | 1687.36 | 457.23 | 29.22 | 129.18 |
| www.usps.com | records | ok | 602.87 | 373.92 | 16.26 | 116.76 |
| www.scrapethissite.com | records | ok | 388.85 | 388.62 | 16.69 | 117.67 |
| www.postgresql.org | table1 | ok | 516.19 | 515.79 | 16.63 | 116.65 |
| numpy.org | index | ok | 383.22 | 361.08 | 17.95 | 124.24 |
| www.mozilla.org | metadata | ok | 390.25 | 325.03 | 16.76 | 118.92 |
| www.mozilla.org | images | ok | 336.63 | 314.88 | 17.32 | 120.66 |
| ourworldindata.org | hierarchy | ok | 486.78 | 475.09 | 17.14 | 118.40 |

These are independent live requests. Lower process CPU alone does not guarantee a faster response. A mismatch against a saved answer can also reflect a changed page. Cases where neither engine passed remain in the ledger.

### How often a task succeeds within a time budget

Each deadline column counts correct results that arrived within the limit. All attempts stay in the denominator, including failures. Percentiles and maxima use successful attempts only. A cold live read includes the command and network. For local apps and synthetic sessions, cold adds that run’s client startup to navigation and verification. Ready starts with a running client and includes the page load. Neither local clock measures a single edit.

| Clock | Engine | Attempts | Correct | ≤5 ms | ≤10 ms | ≤20 ms | ≤100 ms | Median ms | p95 ms | p99 ms | Max ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live cold | Crimson | 600 | 571 | 0 | 0 | 0 | 90 | 152.602 | 486.779 | 727.914 | 1687.359 |
| Live cold | Blood Browser | 600 | 520 | 0 | 0 | 0 | 0 | 424.964 | 736.298 | 929.836 | 2293.907 |
| App cold | Crimson | 300 | 300 | 0 | 4 | 84 | 270 | 28.872 | 135.63 | 145.942 | 153.316 |
| App ready | Crimson | 300 | 300 | 5 | 39 | 107 | 270 | 23.615 | 130.361 | 140.89 | 148.237 |
| App cold | Blood Browser | 300 | 300 | 0 | 0 | 0 | 203 | 87.856 | 190.102 | 201.14 | 209.513 |
| App ready | Blood Browser | 300 | 300 | 0 | 0 | 0 | 209 | 82.484 | 184.681 | 195.487 | 204.095 |
| Auth cold | Crimson | 100 | 100 | 0 | 100 | 100 | 100 | 8.111 | 9.142 | 9.608 | 9.61 |
| Auth ready | Crimson | 100 | 100 | 100 | 100 | 100 | 100 | 3.032 | 3.95 | 4.129 | 4.135 |
| Auth cold | Blood Browser | 100 | 100 | 0 | 0 | 80 | 99 | 15.334 | 70.704 | 74.151 | 547.338 |
| Auth ready | Blood Browser | 100 | 100 | 0 | 54 | 80 | 99 | 9.895 | 65.534 | 69.276 | 540.995 |

#### How concentrated are the misses?

A host or page counts once. Each column describes its results on the frozen public questions. A page may have changed since the answers were recorded. This table does not measure all features of a site.

| Engine | Unit | All passed | Some passed | None passed | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crimson | Hosts | 50 | 11 | 0 | 61 |
| Crimson | Pages | 354 | 11 | 13 | 378 |
| Blood Browser | Hosts | 37 | 23 | 1 | 61 |
| Blood Browser | Pages | 313 | 26 | 39 | 378 |

### Accuracy checks and limits

- Of 29 public misses against the frozen answers, Chromium returned the same answer on 27 of the exact responses and found no matching element on 2. The remaining 0 had another outcome. The original scores include every miss. The release gate requires at least 599 exact current answers out of 600. Missing selectors are counted as failures.
- Across all 600 tasks, Chromium agreed on 598 raw DOM answers. If the original answers are interpreted as visible text, 71 differ and 2 explicitly failed. With CSS projection, 527 visible answers stayed correct, 71 improved, 0 still differed and 0 regressed. 2 selectors were absent and 0 other cases lacked a usable comparison. Each same-response check runs without page scripts. These reads do not establish live JavaScript compatibility.
- Candidate and control 32d5a21 returned identical answer records on 600/600 independently captured web tasks and 400/400 interactive tasks. The candidate matched 598/600 fresh references and the control matched 598/600.
- 72/72 jQuery timing comparisons favored Crimson over Blood Browser. The jQuery median / p95 was 33.05 / 141.10 ms for Crimson and 83.06 / 190.19 ms for Blood Browser. Across task medians the count was 12/12.
- Matches against Node on targeted development probes were scope 15/16, script 46/46, accessor 140/140, matrix2 526/526, String search 6,720/6,720, Numeric character reads and length 408/408, Binary expressions and patterns 1,224/1,224. These cases do not measure general JavaScript support.
- Among 2 absent selectors, 2 separate caption and ordered-header probes matched Chromium, returning 23 rows in total. A matching table structure cannot independently verify the data. The original results remain unchanged.

### Release decision

The package gate blocked the candidate on these checks.

- live: live exact coverage below 599/600 or misreported
- edit_cpu_pct 35.6172 must be <= 18
- load_cpu_pct 32.4281 must be <= 20
- edit_cpu_ms 3.79004 must be <= 1.8
- mean_edit_cpu_ms 3.80614 must be <= 1.8
- edit_p95_ms 13.228 must be < 10
- warm_rss_mib regressed from 20.4062 to 20.6406

Built with Blood 0.0.25 on Apple M1 Pro, macOS 27.2.1. The control was 7,314,913 bytes. The candidate was 7,069,398 bytes. The scrubbed suite passed 1,636/1,636 with no lint findings. All 960 generated JavaScript comparisons matched. The 23 keyboard scenarios returned the same 95 replies as 6f907d8. Local integration checks passed for Playwright, Puppeteer, Selenium and the MCP client. The optional `make profiled` build for this candidate reported zero stale functions and 1,799 unprofiled functions.

- Candidate SHA-256 `5f745a7f9b510c4ca9f46c1645b52c3fe34822bd97c60fc46cd7286d50547b31`
- Control SHA-256 `aa6672aaa83d995352748b244435963c22a94a01aa2ddce656dc7983a9a7575e`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## December 30, 2026 · Session reuse and link destinations

[Experimental build 54e9e5c](https://github.com/nyfeblade/crimson-agent/commit/54e9e5c6e1867af5b355a63110607f54bae1e924) passed the original 1,000 tasks on saved inputs with identical answer hashes, sizes and outcomes to the control. The preceding scored live comparison was 974/1,000 against 922/1,000. This follow-up has no new live 1,000-task score or release approval. The download remains 0.4.5-preview.

**Hydrogen follow-up visits took 283.98 ms at the median, down from 1,650.41 ms (5.81× faster).** This result requires the same browser session and an explicitly granted module origin. Both builds passed 20/20 read checks, including their first and post-reset visits.

| Build and visit | Checks | Wall ms | Slowest ms | CPU ms | Footprint MiB | Max peak MiB | RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6f907d8 · first | 4 | 1,468.92 | 1,660.94 | 126.31 | 33.55 | 37.45 | 48.13 |
| 54e9e5c · first | 4 | 1,499.11 | 1,639.73 | 142.08 | 33.99 | 35.27 | 48.53 |
| 6f907d8 · next three | 12 | 1,650.41 | 1,799.65 | 110.19 | 38.37 | 42.16 | 53.02 |
| 54e9e5c · next three | 12 | 283.98 | 358.87 | 89.42 | 39.21 | 42.64 | 53.76 |
| 6f907d8 · after reset | 4 | 1,500.81 | 1,647.05 | 107.29 | 42.28 | 44.72 | 56.92 |
| 54e9e5c · after reset | 4 | 1,473.38 | 1,510.30 | 124.83 | 42.52 | 43.53 | 57.08 |

Each of four pairs rotated the same four public routes. The first route ran again after a reset. The two builds alternated order. Each page had to match the existing title, heading, normalized body and main text, applicable prices and policy text, link count and sorted destination list with duplicates. JavaScript also had to initialize and report the requested route. No cart or account action was performed. There was no fresh Chromium run in this comparison.

The timer covers opening the page, checking the router and reading links after worker startup. It includes network and any pacing delay. CPU covers process work over the same interval. Footprint and RSS are samples after reading, and max peak is the highest physical footprint so far in the process. A reset clears session data but cannot reset the operating system's lifetime peak. All times and memory figures are medians unless marked as maxima. These are small live samples on an Apple M1 Pro using Blood 0.0.25 release builds with symbols, without profile-guided optimization. The results apply only to the measured paths. Hydrogen used substantially more than 20 MiB.

### Where the time went

A separate timer build of 6f907d8 made 306 HTTPS requests over 12 first visits. All 12 matched main and body text hashes, title, heading, link count and router checks. Across total elapsed time, 48.52% went to the existing rate limiter, 45.74% to transfer calls, 0.58% to other native request work and 5.16% to everything outside the HTTPS bridge. Transfer calls include DNS, TLS, decoding, callbacks and scheduling. CPU overlaps elapsed time. The median visit was 1,398.01 ms and median process work was 96.17 ms.

In a separate paired experiment using HTTPS timers on 6f907d8 and a2b8222, the 12 subsequent visits per build went from 306 to 42 requests. Both builds made 102 requests on four first visits and another 102 on four post-reset visits. No rate limit was changed. This experiment used an earlier cache prototype. It measured 1,686.22 versus 263.14 ms at the median on those subsequent visits. Its highest physical footprint after reset increased from 42.17 to 44.22 MiB. The table above uses the later build with no request timers.

### Link fidelity

The extra checks measure URL resolution. They use Node's URL parser as the oracle and retain empty delimiters. The first row starts with 374 saved tasks whose raw fields matched Chromium on the same HTML. The second uses Crimson's raw anchors from 268 saved documents. Thirteen more documents exceeded the 4,096-row limit and were excluded. These groups overlap.

| Check | Control destinations | Updated destinations | Updated exact strings |
| --- | ---: | ---: | ---: |
| HTTP(S) absolute fields | 9,754/9,841 | 9,841/9,841 | 9,465/9,841 |
| Whole-document links | 167,073/168,164 | 168,164/168,164 | 158,155/168,164 |
| Focused URL cases | 164/400 | 400/400 | 390/400 |

The original transformation lost repeated path separators on 21 HTTP(S) fields across eight tasks and five hosts. It also lost empty query or fragment markers. The whole-document set included telephone links and archive URLs. Equivalent destinations can still have different serialized strings. These checks do not prove full anchor discovery or complete URL-standard conformance.

### React and release checks

| React · 20 browsers | Edits | p50 ms | p95 ms | Mean CPU ms | % core | Batch ms | Max peak MiB | Below 20 MiB / 480 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6f907d8 · 3 calls | 3840 | 6.27 | 15.89 | 3.36 | 37.79 | 69.74 | 18.75 | 480 |
| 54e9e5c · 3 calls | 3840 | 6.72 | 15.61 | 3.40 | 40.09 | 67.03 | 18.38 | 480 |
| 54e9e5c · 1 call | 3840 | 6.32 | 12.35 | 3.29 | 39.87 | 65.26 | 18.36 | 480 |

| Build | Load % core | Load p50 CPU ms | Load mean CPU ms | 20 loads ms | Edit p50 CPU ms | Under 10 ms / 3,840 | p99 ms | Slowest ms | Peak p50 MiB | Peak p95 MiB | Edits/s at median batch |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6f907d8 · 3 calls | 34.63 | 22.14 | 22.47 | 65.08 | 3.31 | 3127 | 25.23 | 52.02 | 16.43 | 17.36 | 2,294.18 |
| 54e9e5c · 3 calls | 34.25 | 22.10 | 22.49 | 66.48 | 3.36 | 3214 | 25.80 | 42.25 | 16.49 | 17.41 | 2,386.84 |
| 54e9e5c · 1 call | 33.57 | 22.08 | 22.51 | 66.89 | 3.24 | 3328 | 19.14 | 44.81 | 16.44 | 17.34 | 2,451.59 |

The comparison ran each of the six possible orderings four times. Every edit required an exact ordered list. One call combines fill, Enter and readback. The batch contains 160 edits, and CPU percentage is per browser over a batch. Median edit time rose 7.1% and mean CPU per edit rose 1.2% in the three-call comparison. Across the 12 follow-up Hydrogen visits, median physical footprint increased by 0.84 MiB. Memory varied by workload. The three-call release targets remain below 10 ms at both median and p95, no more than 1.8 ms per edit at both mean and median, and at most 18% of one core for editing. This diagnostic leaves the existing release decision unchanged.

All 1,631 scrubbed tests passed with zero lint findings. A separate nine-test offline suite verified policy and grant checks, reset, byte accounting and eviction with the network bridge replaced. The integration suite and ten launch probes passed. The new source is on an experimental branch. A separate regular-expression prototype regressed a lone surrogate capture and is excluded.

### Build inventory

The regular macOS arm64 executable from 54e9e5c is **7,331,532 bytes** (7.332 MB, 6.992 MiB). It used the repository's `--release --opt 3 --lto full` settings and passed smoke checks and the ten launch probes. Timings above used the separate `--release --symbols` build (12,798,674 bytes). The full scored campaign below used a separate profile-guided build of 6f907d8.

The follow-up branch has 175,553 physical lines across 336 Blood files. Including C, headers, Python and CommonJS gives 179,993 lines in 368 files. These totals include tests, comments and blank lines.

- Regular build SHA-256 `cb06f8282bf8f15790e2a747e6cd13abedae02adc65aefb023c73324a40f14b5`
- Timed build SHA-256 `b3f705ecb2319a98d565ddd2d77d55f007d39a6cce0f0ed41e89dae6b7e80218`
- Timed control SHA-256 `97472387072348d35d6c7950be001e7ac4d9fe4882f89046710abcf32d7750df`

## December 30, 2026 · JavaScript parsing, string offsets and guarded extraction

**Crimson 974/1,000 · Blood Browser 922/1,000 · Release blocked.** [Task ledger](runtime-results.csv) · [Candidate 6f907d8](https://github.com/nyfeblade/crimson-agent/commit/6f907d838d0d51b80a98a476c23a919e3eb27159) · [Control 32d5a21](https://github.com/nyfeblade/crimson-agent/commit/32d5a21f8737182cc10cd744817b9a698c37d876) · [Release rules](RELEASE-GATE.md)

Crimson 6f907d8 is an experimental macOS arm64 build on the [parser and runtime branch](https://github.com/nyfeblade/crimson-agent/tree/perf/agent-parser-and-runtime). It parses binary expressions by precedence and reuses results of repeated stateless regular expression tests within a session. String searches, numeric character reads and length use UTF-16 offsets. Classic scripts reject conflicting declarations before executing statements. The optional table header check requires the user to supply a caption and ordered names. The scored requests retain their original selectors. The installer remains at 0.4.5-preview.

### Combined Enter experiment

One MCP call fills the field, dispatches Enter, then reads back the ordered labels. Each arm of this local comparison used a profiled executable. All six execution orders ran four times with 20 new workers and eight verified edits each. The timer excludes startup and the final memory query. Peak memory includes startup through the last edit. The ordinary three-call path remains the release check.

| Twenty React browsers | 614f949, 3 calls | 6f907d8, 3 calls | 6f907d8, 1 call |
| --- | ---: | ---: | ---: |
| Verified edits | 3840 | 3840 | 3840 |
| Client calls per edit | 3 | 3 | 1 |
| Median elapsed ms | 7.041 | 7.011 | 5.686 |
| p95 elapsed ms | 13.845 | 12.508 | 12.415 |
| Max elapsed ms | 58.267 | 52.555 | 48.663 |
| Median CPU ms per edit | 3.197 | 3.118 | 2.958 |
| Mean CPU ms per edit | 3.214 | 3.154 | 2.989 |
| CPU p95 ms per edit | 3.681 | 3.614 | 3.485 |
| One core % per browser | 38.968 | 39.540 | 40.836 |
| Batch median ms | 64.286 | 61.984 | 58.662 |
| Batch p95 ms | 87.097 | 91.598 | 75.197 |
| Peak median MiB | 16.360 | 16.391 | 16.313 |
| Peak p95 MiB | 17.282 | 17.297 | 17.360 |
| Highest peak MiB | 18.047 | 18.703 | 18.391 |
| Peaks below 20 MiB out of 480 | 480 | 480 | 480 |

Median throughput across 20 workers was 2,488.9 edits/s on the prior build, 2,581.9 on the new three-call path and 2,728.5 with one call. These local times include controller scheduling and verification. The agent cannot intervene between filling and submitting in the combined call.

On the same build, combining the calls changed the median by -18.89%, p95 by -0.74% and mean CPU cost by -5.25%. The combined call won 21/24 paired rounds by median elapsed time. CPU costs here are eight-edit averages per worker. Utilization is the median fraction of one core per worker over each group batch. A shorter batch can raise utilization even if CPU cost per edit falls.

### Enter and React performance

Twenty independent browser processes loaded a local React app. Each submitted eight edits. The targets are at most 18% of one core while editing, 20% loading, 1.8 ms of CPU per edit at both median and mean, and under 10 ms at both median and p95 elapsed time. Every edit required an exact match of the entire ordered list so far. The extended run checked 3,840 edits in 480 processes. 480/480 stayed below 20 MiB for their lifetime.

| Measurement | Main | Candidate | Relative change |
| --- | ---: | ---: | ---: |
| Edit CPU, % of one core | 33.550 | 33.994 | +1.32% |
| Load CPU, % of one core | 34.336 | 32.919 | -4.13% |
| Edit CPU median, ms | 4.094 | 3.521 | -13.98% |
| Edit CPU mean, ms | 4.100 | 3.539 | -13.68% |
| Load CPU median, ms | 25.272 | 20.057 | -20.64% |
| Load CPU mean, ms | 25.592 | 20.348 | -20.49% |
| CPU series batch of 160 edits, ms | 96.840 | 84.107 | -13.15% |
| CPU series batch of 20 loads, ms | 74.386 | 62.142 | -16.46% |
| Sampled group peak per worker, MiB | 17.490 | 16.292 | -6.85% |
| Edit latency median, ms | 7.981 | 7.442 | -6.75% |
| Edit latency p95, ms | 13.895 | 12.318 | -11.35% |
| Batch of 160 edits, ms | 79.093 | 68.938 | -12.84% |
| Batch of 20 loads, ms | 71.766 | 61.870 | -13.79% |
| Loaded footprint, MiB | 14.844 | 14.179 | -4.48% |
| Lifetime peak median, MiB | 17.563 | 16.329 | -7.03% |
| Lifetime peak p95, MiB | 18.625 | 17.282 | -7.21% |
| Highest peak, MiB | 19.297 | 18.094 | -6.23% |
| Warm reads per second | 195.417 | 214.546 | +9.79% |
| Warm read median, ms | 3.434 | 3.110 | -9.44% |
| Warm read p95, ms | 13.989 | 12.769 | -8.72% |
| Warm RSS, MiB | 20.414 | 20.641 | +1.11% |

Counts include every slow response among the 3,840 individual edits per build.

| Build | Under 10 ms | Over 50 ms | Over 100 ms | p99 ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Main | 2886 | 1 | 0 | 23.325 | 51.086 |
| Candidate | 3231 | 2 | 0 | 20.071 | 61.715 |

The process with the largest peak held 15.641 MiB after load. Median growth from load to the final sample was 2.109 MiB across 480 processes. These measurements include allocator behavior.

The CPU measurements use 18 rounds per build. Percentage of one core is the sum of process CPU time divided by 20 times the batch duration. A shorter batch can raise this percentage even when each edit uses less CPU. The release rules check both. Latency and physical memory come from a separate series of 24 paired rounds. Warm reads use 729 saved tasks over three rotated rounds. Their RSS and individual browser footprints measure different things.

In a separate 1,920-edit run per build, Enter accounted for 85.9% of action CPU. Its median CPU cost fell in 12/12 paired rounds. The last column is candidate elapsed time, median / p95.

| Operation | Main CPU ms | Candidate CPU ms | Candidate CPU share | Elapsed ms |
| --- | ---: | ---: | ---: | ---: |
| Fill | 0.290 | 0.278 | 12.9% | 1.67 / 4.85 |
| Enter | 2.876 | 2.458 | 85.9% | 3.88 / 6.79 |
| Read back | 0.036 | 0.032 | 1.2% | 1.17 / 3.75 |

One long-lived offline browser processed 1,800 requests from three capture sets. It matched 1,797 projected answers and returned explicit no-match errors on 3 absent selectors. Peak footprint was 17.250 MiB, compared with 17.250 MiB for the prior 614f949 experiment. Median request time was 2.678 ms versus 3.142 ms in that experiment. These are separate runs.

### Hydrogen storefront

**40/40 first-attempt comparisons** matched the requested route, JavaScript initialization, normalized page and main text, title, heading, anchor destinations including duplicates, and the price and policy fields where applicable. Ten rounds used four public pages with independent Chromium requests. Times are medians including process startup and network time. RSS is sampled after reading the page across the process tree. Script-disabled document reads separately matched the full body on 29/40 trials. No sign-in, cart change or purchase was attempted. The two live series used different readiness checks. Crimson checked the router and read the links. Playwright used DOMContentLoaded and extracted the fields. These times include separate network requests.

| Route | Initialized | All checks | Crimson ms | Playwright ms | Crimson RSS MiB | Playwright RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Home | 10/10 | 10/10 | 1550.26 | 440.22 | 48.10 | 306.61 |
| Products | 10/10 | 10/10 | 1535.47 | 408.20 | 46.34 | 311.58 |
| Snowboard | 10/10 | 10/10 | 1612.28 | 448.62 | 49.83 | 316.12 |
| Privacy policy | 10/10 | 10/10 | 1555.62 | 447.68 | 47.53 | 299.36 |

The current price matched 10/10 times, the crossed-out price 10/10 and privacy policy wording 10/10. The original links call returned 1,330 of 1,330 expected destinations in order, with 0 extras.

After the timed reads, a separate visible links request projected CSS text on the same DOM. The link-label comparison uses Playwright’s `innerText`. Both modes preserve duplicates and can include links hidden by a container. Label agreement does not prove that a link can be clicked.

| Link label policy | Matching after whitespace normalization | Spacing differences | Content differences | Usable page pairs |
| --- | ---: | ---: | ---: | ---: |
| Default DOM text | 940 | 310 | 80 | 40 |
| CSS projection | 1330 | 0 | 0 | 40 |

A separate offline control checked 4,259 links in 23 saved documents. External stylesheets were unavailable on 21 pages. Projected labels matched 4,259 individual labels and all labels on 23 pages. Default labels matched 4,226 labels and all labels on 18 pages. CSS projection corrected 33 labels and lost 0 previously matching labels. This set was used for development. These counts pair anchor destinations after URL parsing and removal of empty trailing fragments. Raw destinations matched on 4,166 of 4,259. Whole-body comparisons matched 23/23, including one empty page. All body replies were marked unverified.

### Hydrogen CPU and elapsed time

A separate read-only diagnostic ran three fresh Crimson processes per route with the same executable after the head-to-head tests. It checked the route and initialized flag and matched the normalized body, main text, title, heading and link count to an earlier capture. The clock starts after the process handshake. Each column shows medians over successful checks.

| Route | Matched | Elapsed ms | CPU ms | One core % | Open and extract ms | Open CPU ms | Router checks and links CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| / | 3/3 | 1634.04 | 123.81 | 8.10 | 1632.84 | 122.74 | 1.03 |
| /products | 3/3 | 1689.01 | 139.55 | 8.35 | 1687.52 | 138.52 | 1.14 |
| /products/v2-snowboard | 3/3 | 1830.24 | 137.99 | 7.74 | 1828.85 | 136.63 | 1.24 |
| /policies/privacy-policy | 3/3 | 1537.73 | 113.59 | 7.64 | 1536.28 | 112.28 | 1.31 |
| All | 12/12 | 1644.03 | 128.08 | 7.92 | 1642.62 | 127.03 | 1.15 |

CPU includes the worker’s native networking, script execution and extraction. Elapsed time also includes waits and scheduling. Subtracting the two cannot isolate network time. The [HTTPS client](https://github.com/nyfeblade/crimson-agent/blob/6f907d838d0d51b80a98a476c23a919e3eb27159/apps/crimson-agent/https.c#L162-L188) limits a process to 16 request starts per rolling second. This diagnostic did not time rate-limit waits separately.

### Head-to-head benchmark

The original 1,000 questions use fixed expected answers. The 600 live reads cover 378 public URLs on 61 hosts with scripts disabled. The other 400 run locally. They cover 120 TodoMVC scenarios, 180 catalog, grid and inventory tasks, and five session workflows for each of 20 synthetic identities. The suite repeats workflows across these inputs. The separate saved-page control repeats each question three times.

Elapsed time in milliseconds shows median / p95 on tasks both engines answered correctly. The cold public reads include process creation, network and extraction. Blood Browser is version 0.1.12.

| Workload | Crimson | Blood Browser | Shared successes | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Live HTTPS | 574/600 | 523/600 | 523 | 156.96 / 468.21 | 424.67 / 832.39 |
| Local app workflows | 300/300 | 299/300 | 299 | 22.84 / 124.89 | 84.69 / 187.23 |
| Local authenticated workflows | 100/100 | 100/100 | 100 | 2.98 / 4.03 | 10.20 / 71.30 |
| Saved HTML (unscored) | 600/600 | 560/600 | 560 | 7.28 / 18.04 | 10.23 / 28.54 |

Crimson was faster on 907 of 922 shared successes. The previous run scored 974 for Crimson and 921 for Blood Browser. Of the 600 public tasks, 0 prior misses now passed and 0 prior successes now missed. Live responses may change between runs. Crimson alone passed 52, Blood Browser alone passed 0 and both missed 26. Independent transfers succeeded on 378/378 URLs. Transfer time was 120.31 / 391.87 ms median / p95. Network measurements are separate from engine comparisons.

| Workload | Measure | Crimson median / p95 | Blood Browser median / p95 |
| --- | ---: | ---: | ---: |
| Live HTTPS | CPU ms | 18.38 / 34.40 | 113.12 / 138.47 |
| Saved HTML | CPU ms | 5.05 / 15.63 | 7.98 / 26.58 |
| Local apps | RSS MiB | 17.41 / 19.64 | 208.89 / 222.17 |
| Local sessions | RSS MiB | 5.70 / 5.86 | 25.30 / 203.91 |

The live runner requested a source copy from Crimson with `--with-source` to check the exact response offline. Its serialization time is included. Across the 523 live successes shared by both engines, median stdout was 224,582 bytes for Crimson and 1,095 for Blood Browser. The actual extracted answers were 1,133 and 1,084 bytes respectively. Reply sizes for live reads include the extra copy. These measurements do not count model tokens.

#### Where Blood Browser won

| Host | Question | Crimson result | Crimson ms | Blood Browser ms | Crimson CPU ms | Blood Browser CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| nodejs.org | table1 | ok | 654.10 | 590.15 | 32.02 | 146.46 |
| www.figma.com | metadata | ok | 684.00 | 404.62 | 37.32 | 120.80 |
| ourworldindata.org | media | ok | 798.59 | 528.23 | 19.60 | 118.35 |
| docs.rs | definitions | ok | 1608.08 | 526.30 | 16.90 | 118.07 |
| en.wikipedia.org | outline | ok | 468.21 | 438.83 | 26.29 | 131.85 |
| ourworldindata.org | sections | ok | 599.87 | 386.63 | 16.12 | 105.80 |
| www.figma.com | links | ok | 582.95 | 490.12 | 30.97 | 121.95 |
| www.postgresql.org | table1 | ok | 502.94 | 474.87 | 15.59 | 102.66 |
| www.mozilla.org | outline | ok | 490.44 | 361.00 | 14.91 | 102.97 |
| www.gov.uk | list | ok | 624.92 | 498.84 | 15.73 | 105.12 |
| de.wikipedia.org | crossrefs | ok | 464.37 | 400.70 | 29.21 | 126.59 |
| science.nasa.gov | outline | ok | 537.67 | 331.42 | 26.83 | 118.49 |
| html.spec.whatwg.org | images | ok | 824.91 | 609.84 | 20.41 | 129.83 |
| books.toscrape.com | list | ok | 1293.31 | 661.64 | 19.66 | 124.33 |
| pkg.go.dev | metadata | ok | 619.82 | 613.41 | 19.55 | 136.02 |

These are independent live requests. Lower process CPU alone does not guarantee a faster response. A mismatch against a saved answer can also reflect a changed page. Cases where neither engine passed remain in the ledger.

### How often a task succeeds within a time budget

Each deadline column counts correct results that arrived within the limit. All attempts stay in the denominator, including failures. Percentiles and maxima use successful attempts only. A cold live read includes the command and network. For local apps and synthetic sessions, cold adds that run’s client startup to navigation and verification. Ready starts with a running client and includes the page load. Neither local clock measures a single edit.

| Clock | Engine | Attempts | Correct | ≤5 ms | ≤10 ms | ≤20 ms | ≤100 ms | Median ms | p95 ms | p99 ms | Max ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live cold | Crimson | 600 | 574 | 0 | 0 | 0 | 86 | 159.364 | 532.961 | 726.533 | 1608.081 |
| Live cold | Blood Browser | 600 | 523 | 0 | 0 | 0 | 0 | 424.671 | 832.392 | 1196.739 | 2234.693 |
| App cold | Crimson | 300 | 300 | 0 | 4 | 76 | 270 | 29.22 | 129.947 | 142.308 | 173.53 |
| App ready | Crimson | 300 | 300 | 4 | 42 | 109 | 270 | 22.901 | 124.792 | 136.975 | 165.022 |
| App cold | Blood Browser | 300 | 299 | 0 | 0 | 0 | 192 | 91.034 | 192.222 | 210.51 | 219.047 |
| App ready | Blood Browser | 300 | 299 | 0 | 0 | 0 | 210 | 84.689 | 187.231 | 201.598 | 213.79 |
| Auth cold | Crimson | 100 | 100 | 0 | 90 | 100 | 100 | 8.175 | 11.524 | 13.006 | 15.77 |
| Auth ready | Crimson | 100 | 100 | 98 | 100 | 100 | 100 | 2.984 | 4.028 | 5.169 | 5.544 |
| Auth cold | Blood Browser | 100 | 100 | 0 | 0 | 76 | 99 | 16.883 | 78.51 | 80.596 | 811.056 |
| Auth ready | Blood Browser | 100 | 100 | 0 | 48 | 80 | 99 | 10.202 | 71.298 | 75.152 | 804.065 |

#### How concentrated are the misses?

A host or page counts once. Each column describes its results on the frozen public questions. A page may have changed since the answers were recorded. This table does not measure all features of a site.

| Engine | Unit | All passed | Some passed | None passed | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crimson | Hosts | 52 | 9 | 0 | 61 |
| Crimson | Pages | 357 | 8 | 13 | 378 |
| Blood Browser | Hosts | 39 | 21 | 1 | 61 |
| Blood Browser | Pages | 316 | 23 | 39 | 378 |

### Accuracy checks and limits

- Of 26 public misses against the frozen answers, Chromium returned the same answer on 24 of the exact responses and found no matching element on 2. The original scores above include every miss. The release gate requires at least 599 exact current answers out of 600. Missing selectors are counted as failures.
- For the full 600, Chromium agreed on 598 raw DOM answers. With CSS projection, 527 visible answers stayed correct and 71 additional answers matched Chromium’s rendered text. 2 selectors were absent. Public reads do not establish JavaScript compatibility on arbitrary live sites.
- Candidate and main returned identical answer records on 600/600 independently captured web tasks and 400/400 interactive tasks. The candidate matched 598/600 fresh references and main matched 598/600.
- 72/72 jQuery timing comparisons favored Crimson over Blood Browser. The jQuery median / p95 was 31.11 / 140.99 ms for Crimson and 80.16 / 189.27 ms for Blood Browser. Across task medians the count was 12/12.
- The separate Node probes matched 46/46 script rollback cases, 140/140 property cases and 15/16 scope cases. Reading a global variable through the global object still failed. On targeted development cases, 526/526 declaration checks, 1,224/1,224 expression checks and 7,128/7,128 string checks matched. These targeted comparisons do not measure general JavaScript support.
- UK bank holidays and a Wikipedia GDP table changed IDs. With explicit caption and header checks, two separate reads recovered 8 and 15 rows on those same responses and matched Chromium. Neither changed the score. A matching table structure cannot verify the data itself.

### Release decision

The packaging check rejected this candidate. Its complete list of failures follows.

- live: live exact coverage below 599/600 or misreported
- edit_cpu_pct 33.9935 must be <= 18
- load_cpu_pct 32.9194 must be <= 20
- edit_cpu_ms 3.52108 must be <= 1.8
- mean_edit_cpu_ms 3.53914 must be <= 1.8
- edit_p95_ms 12.318 must be < 10
- warm_rss_mib regressed from 20.4141 to 20.6406

Built with Blood 0.0.25 on Apple M1 Pro, macOS 27.2.1. The control was 7,314,913 bytes. The candidate was 7,052,870 bytes. The scrubbed suite passed 1,625/1,625 with no lint findings. All 960 generated JavaScript comparisons and 140 Node property cases matched. The 23 keyboard scenarios returned the same 95 replies as the previous build. Local integration checks passed for Playwright, Puppeteer, Selenium and the MCP client. The optional `make profiled` build on the candidate branch reported zero stale functions and 1,796 unprofiled functions.

- Candidate SHA-256 `0d5c043a78278b21c02d2d6e2d6fbbe8fc5acbd65779882c5029ea0edee084ac`
- Main SHA-256 `aa6672aaa83d995352748b244435963c22a94a01aa2ddce656dc7983a9a7575e`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## December 30, 2026 · Offline follow-up

[Source f102261](https://github.com/nyfeblade/crimson-agent/commit/f102261654e0aa031f6a9eb9992bdd310db95797) follows the 614f949 measurements below. The build used ordinary release flags with symbols. Its tests used runtime memory scrubbing. This follow-up has no new live score, Hydrogen result or release decision.

| Check | 614f949 | f102261 |
| --- | ---: | ---: |
| Scrubbed tests | 1,603/1,603 | 1,616/1,616 |
| Document body text vs Chromium | 19/23 | 23/23 |
| CSS-projected link labels | 4,259/4,259 | 4,259/4,259 |
| Nonempty Markdown documents | 21/23 | 22/23 |
| JavaScript scope probes vs Node | 6/16 | 11/16 |
| Append and rollback | 46/46 | 46/46 |
| Property semantics | 140/140 | 140/140 |

On a separate offline replay, the follow-up matched the control's answer digests and lengths on all 600 saved questions and 400 local workflows. All 12 control names and visibility checks passed in both static and scripted modes. The same 95 keyboard responses matched across 23 scenarios.

Text projection now separates dropdown options and fieldset labels and includes fallback body content with scripting disabled. These pages informed the changes. One empty body matched, and 21/23 pages lacked external stylesheets. All body replies remained marked unverified. Nonempty Markdown measures output presence only.

The JavaScript changes keep eval lexical declarations local, make nullish property errors catchable and implement live Map and Set iterators. Four conflicting global declarations and one missing global object property still differ from Node. Other forms of eval, including inherited strictness and indirect calls, need more testing.

### Follow-up performance check

All three columns use ordinary release builds with symbols on the same local React fixture. Each arm ran 24 rounds of 20 browsers × 8 edits. All six execution orders occurred four times. No intermediate memory polling ran during the edits. Compare the three-call columns for the source change and the last two columns for the MCP change. The official release measurements further down use a different build and sampling schedule.

| 20 React browsers | 614f949, 3 calls | f102261, 3 calls | f102261, 1 call |
| --- | ---: | ---: | ---: |
| Verified edits | 3840 | 3840 | 3840 |
| Median edit, ms | 7.269 | 7.418 | 6.421 |
| p95 edit, ms | 12.583 | 13.701 | 11.873 |
| Maximum edit, ms | 40.207 | 45.490 | 43.522 |
| Mean CPU per edit, ms | 3.457 | 3.486 | 3.358 |
| CPU per browser, % of a core | 41.737 | 42.613 | 42.719 |
| Median lifetime peak, MiB | 16.438 | 16.453 | 16.422 |
| Highest peak, MiB | 17.875 | 18.407 | 18.313 |
| Below 20 MiB out of 480 | 480 | 480 | 480 |

Three-call p95 increased from 12.58 to 13.70 ms. The combined call on the follow-up reduced it to 11.87 ms. This is still above the 10 ms goal. The follow-up had lower median edit time than 614f949 in 12/24 three-call pairs. In a separate 72-pair single-browser test, median load CPU was 20.994 vs 21.047 ms. Median CPU per edit was 2.295 vs 2.311 ms, using each process’s eight-edit average. These measurements cover a single fixture.

We excluded a prototype property lookup cache. In its own 72-pair comparison against f102261, median edit CPU moved from 2.430 to 2.412 ms, load time from 22.766 to 23.093 ms and peak footprint from 15.868 to 16.102 MiB.

## December 30, 2026 · Compact JavaScript properties and combined Enter

**Crimson 974/1,000 · Blood Browser 921/1,000 · Release blocked.** [Task ledger](compact-results.csv) · [Candidate 614f949](https://github.com/nyfeblade/crimson-agent/commit/614f9495e8f5f93b413585cc33f18fd5afa5b39f) · [Control 32d5a21](https://github.com/nyfeblade/crimson-agent/commit/32d5a21f8737182cc10cd744817b9a698c37d876) · [Release rules](RELEASE-GATE.md)

This macOS arm64 development build allocates getter and setter pairs only for properties that use them. It appends compiled functions directly with rollback on failure and checks whether the field changed before delivering Enter. The optional profile uses generated local training pages. The installer remains at 0.4.5-preview. External Blood callers using the former public PropEntry fields may need source updates.

### Combined Enter experiment

One MCP call fills the field, dispatches Enter, then reads back the ordered labels. Each arm of this local comparison used a profiled executable. All six execution orders ran four times with 20 new workers and eight verified edits each. The timer excludes startup and the final memory query. Peak memory includes startup through the last edit. The ordinary three-call path remains the release check.

| Twenty React browsers | ead1bff, 3 calls | 614f949, 3 calls | 614f949, 1 call |
| --- | ---: | ---: | ---: |
| Verified edits | 3840 | 3840 | 3840 |
| Client calls per edit | 3 | 3 | 1 |
| Median elapsed ms | 9.054 | 8.340 | 6.968 |
| p95 elapsed ms | 26.116 | 21.138 | 19.212 |
| Max elapsed ms | 59.887 | 58.877 | 55.764 |
| Median CPU ms per edit | 3.581 | 3.308 | 3.207 |
| Mean CPU ms per edit | 3.610 | 3.334 | 3.224 |
| CPU p95 ms per edit | 4.071 | 3.764 | 3.660 |
| One core % per browser | 29.964 | 30.426 | 31.141 |
| Batch median ms | 94.074 | 86.365 | 82.987 |
| Batch p95 ms | 138.692 | 129.175 | 106.875 |
| Peak median MiB | 17.641 | 16.516 | 16.446 |
| Peak p95 MiB | 18.813 | 17.579 | 17.594 |
| Highest peak MiB | 19.860 | 19.063 | 18.453 |
| Peaks below 20 MiB out of 480 | 480 | 480 | 480 |

Median throughput across 20 workers was 1,701.0 edits/s on the prior build, 1,853.1 on the new three-call path and 1,928.0 with one call. These local times include controller scheduling and verification. The agent cannot intervene between filling and submitting in the combined call.

On the same build, combining the calls changed the median by -16.45%, p95 by -9.11% and mean CPU cost by -3.31%. The combined call won 18/24 paired rounds by median elapsed time. CPU costs here are eight-edit averages per worker. Utilization is the median fraction of one core per worker over each group batch. A shorter batch can raise utilization even if CPU cost per edit falls.

### Enter and React performance

Twenty independent browser processes loaded a local React app. Each submitted eight edits. The targets are at most 18% of one core while editing, 20% loading, 1.8 ms of CPU per edit at both median and mean, and under 10 ms at both median and p95 elapsed time. Every edit required an exact match of the entire ordered list so far. The extended run checked 3,840 edits in 480 processes. 480/480 stayed below 20 MiB for their lifetime.

| Measurement | Main | Candidate | Relative change |
| --- | ---: | ---: | ---: |
| Edit CPU, % of one core | 35.624 | 34.370 | -3.52% |
| Load CPU, % of one core | 34.505 | 34.240 | -0.77% |
| Edit CPU median, ms | 4.261 | 3.820 | -10.36% |
| Edit CPU mean, ms | 4.292 | 3.843 | -10.46% |
| Load CPU median, ms | 27.963 | 23.985 | -14.23% |
| Load CPU mean, ms | 28.330 | 24.187 | -14.63% |
| CPU series batch of 160 edits, ms | 98.938 | 90.472 | -8.56% |
| CPU series batch of 20 loads, ms | 82.647 | 70.763 | -14.38% |
| Sampled group peak per worker, MiB | 17.669 | 16.454 | -6.87% |
| Edit latency median, ms | 9.508 | 9.037 | -4.95% |
| Edit latency p95, ms | 23.021 | 19.935 | -13.41% |
| Batch of 160 edits, ms | 91.092 | 81.743 | -10.26% |
| Batch of 20 loads, ms | 88.228 | 75.723 | -14.17% |
| Loaded footprint, MiB | 15.000 | 14.334 | -4.44% |
| Lifetime peak median, MiB | 17.672 | 16.407 | -7.16% |
| Lifetime peak p95, MiB | 18.672 | 17.485 | -6.36% |
| Highest peak, MiB | 20.047 | 18.500 | -7.72% |
| Warm reads per second | 157.485 | 181.176 | +15.04% |
| Warm read median, ms | 3.985 | 3.498 | -12.22% |
| Warm read p95, ms | 16.193 | 14.296 | -11.71% |
| Warm RSS, MiB | 20.453 | 20.625 | +0.84% |

The candidate improved median and p95 latency. The worst outliers increased. Counts below use the 3,840 individual edits per build, including every slow response.

| Build | Under 10 ms | Over 50 ms | Over 100 ms | p99 ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Main | 2124 | 22 | 0 | 43.536 | 79.196 |
| Candidate | 2372 | 32 | 5 | 44.314 | 147.289 |

The process with the largest peak held 16.063 MiB after load. Median growth from load to the final sample was 2.125 MiB across 480 processes. These measurements include allocator behavior.

The CPU measurements use 18 rounds per build. Percentage of one core is the sum of process CPU time divided by 20 times the batch duration. A shorter batch can raise this percentage even when each edit uses less CPU. The release rules check both. Latency and physical memory come from a separate series of 24 paired rounds. Warm reads use 729 saved tasks over three rotated rounds. Their RSS and individual browser footprints measure different things.

In a separate 1,920-edit run per build, Enter accounted for 86.9% of action CPU. Its median CPU cost fell in 12/12 paired rounds. The last column is candidate elapsed time, median / p95.

| Operation | Main CPU ms | Candidate CPU ms | Candidate CPU share | Elapsed ms |
| --- | ---: | ---: | ---: | ---: |
| Fill | 0.319 | 0.303 | 12.0% | 2.03 / 10.01 |
| Enter | 3.126 | 2.770 | 86.9% | 5.35 / 18.10 |
| Read back | 0.038 | 0.033 | 1.1% | 1.39 / 7.70 |

One long-lived offline browser processed 1,800 requests from three capture sets. It matched 1,797 projected answers and returned explicit no-match errors on 3 absent selectors. Peak footprint was 17.250 MiB, compared with 17.282 MiB for the prior ead1bff experiment. Median request time was 3.142 ms versus 3.295 ms in that experiment. These are separate runs.

### Hydrogen storefront

**40/40 first-attempt comparisons** matched the requested route, JavaScript initialization, normalized page and main text, title, heading, anchor destinations including duplicates, and the price and policy fields where applicable. Ten rounds used four public pages with independent Chromium requests. Times are medians including process startup and network time. RSS is sampled after reading the page across the process tree. Script-disabled document reads separately matched the full body on 29/40 trials. No sign-in, cart change or purchase was attempted.

| Route | Initialized | All checks | Crimson ms | Playwright ms | Crimson RSS MiB | Playwright RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Home | 10/10 | 10/10 | 1603.02 | 449.19 | 48.09 | 319.35 |
| Products | 10/10 | 10/10 | 1564.58 | 401.69 | 48.00 | 312.82 |
| Snowboard | 10/10 | 10/10 | 1625.79 | 432.95 | 51.05 | 316.38 |
| Privacy policy | 10/10 | 10/10 | 1518.87 | 434.92 | 47.73 | 300.79 |

The current price matched 10/10 times, the crossed-out price 10/10 and privacy policy wording 10/10. The original links call returned 1,330 of 1,330 expected destinations in order, with 0 extras.

After the timed reads, a separate visible links request projected CSS text on the same DOM. The link-label comparison uses Playwright’s `innerText`. Both modes preserve duplicates and can include links hidden by a container. Label agreement does not prove that a link can be clicked.

| Link label policy | Matching after whitespace normalization | Spacing differences | Content differences | Usable page pairs |
| --- | ---: | ---: | ---: | ---: |
| Default DOM text | 940 | 310 | 80 | 40 |
| CSS projection | 1330 | 0 | 0 | 40 |

A separate offline control checked 4,259 links in 23 saved documents. External stylesheets were unavailable on 21 pages. Projected labels matched 4,259 individual labels and all labels on 23 pages. Default labels matched 4,226 labels and all labels on 18 pages. CSS projection corrected 33 labels and lost 0 previously matching labels. This set was used for development. These counts pair anchor destinations after URL parsing and removal of empty trailing fragments. Raw destinations matched on 4,166 of 4,259. Separate whole-body comparisons matched 19/23, including one empty page. Three differences involved spacing at form controls and one was a missing no-script notice. All body replies were marked unverified. Three of the four differences included a missing stylesheet warning.

### Head-to-head benchmark

The original 1,000 questions use fixed expected answers. The 600 live reads cover 378 public URLs on 61 hosts with scripts disabled. The other 400 run locally. They cover 120 TodoMVC scenarios, 180 catalog, grid and inventory tasks, and five session workflows for each of 20 synthetic identities. The suite repeats workflows across these inputs. The separate saved-page control repeats each question three times.

Elapsed time in milliseconds shows median / p95 on tasks both engines answered correctly. The cold public reads include process creation, network and extraction. Blood Browser is version 0.1.12.

| Workload | Crimson | Blood Browser | Shared successes | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Live HTTPS | 574/600 | 521/600 | 521 | 144.92 / 359.05 | 430.80 / 801.13 |
| Local app workflows | 300/300 | 300/300 | 300 | 30.42 / 125.36 | 88.99 / 189.28 |
| Local authenticated workflows | 100/100 | 100/100 | 100 | 3.13 / 4.44 | 10.17 / 76.06 |
| Saved HTML (unscored) | 600/600 | 560/600 | 560 | 8.39 / 20.83 | 11.70 / 32.96 |

Crimson was faster on 916 of 921 shared successes. The previous run scored 972 for Crimson and 922 for Blood Browser. All 572 previously passing public Crimson answers remained accepted. Two prior misses now passed. The same-input check below found no advantage over the control on accuracy. Live responses may change between runs. Crimson alone passed 53, Blood Browser alone passed 0 and both missed 26. Independent transfers succeeded on 378/378 URLs. Transfer time was 127.44 / 423.68 ms median / p95. Network measurements are separate from engine comparisons.

| Workload | Measure | Crimson median / p95 | Blood Browser median / p95 |
| --- | ---: | ---: | ---: |
| Live HTTPS | CPU ms | 20.43 / 39.63 | 126.68 / 167.79 |
| Saved HTML | CPU ms | 5.89 / 18.10 | 9.24 / 30.92 |
| Local apps | RSS MiB | 17.49 / 20.05 | 211.14 / 226.53 |
| Local sessions | RSS MiB | 5.67 / 5.84 | 25.33 / 206.47 |

#### Where Blood Browser won

| Host | Question | Crimson result | Crimson ms | Blood Browser ms | Crimson CPU ms | Blood Browser CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| www.figma.com | images | ok | 601.48 | 385.85 | 37.80 | 133.13 |
| www.usps.com | navigation | ok | 443.07 | 407.23 | 18.79 | 122.94 |
| www.usps.com | records | ok | 427.89 | 375.59 | 17.90 | 122.65 |
| ourworldindata.org | sections | ok | 683.62 | 491.78 | 20.08 | 130.19 |
| www.gov.uk | links | ok | 594.39 | 537.32 | 18.25 | 131.02 |

These are independent live requests. Lower process CPU alone does not guarantee a faster response. A mismatch against a saved answer can also reflect a changed page. Cases where neither engine passed remain in the ledger.

### Accuracy checks and limits

- Of 26 public misses against the frozen answers, Chromium returned the same answer on 24 of the exact responses and found no matching element on 2. The two missing selectors target UK bank holidays and a Wikipedia GDP table. The original scores above include every miss. The release gate requires at least 599 exact current answers out of 600. Missing selectors are counted as failures.
- For the full 600, Chromium agreed on 598 raw DOM answers. With CSS projection, 527 visible answers stayed correct and 71 additional answers matched Chromium’s rendered text. 2 selectors were absent. The default DOM route therefore has 71 different answers if its results are interpreted as visible text. Public reads do not establish JavaScript compatibility on arbitrary live sites.
- Candidate and main returned identical answer records on 600/600 independently captured web tasks and 400/400 interactive tasks. The candidate matched 598/600 fresh references and main matched 598/600.
- 72/72 jQuery timing comparisons favored Crimson over Blood Browser. The jQuery median / p95 was 44.34 / 172.03 ms for Crimson and 130.51 / 254.80 ms for Blood Browser. Across task medians the count was 12/12.
- On additional Node comparisons, 46/46 compilation and rollback cases passed. Only 6/16 scope cases passed. All three tested builds leaked bindings in five eval cases, mishandled four duplicate declarations, and missed one global object property. These counts are separate from the 1,000-task score.

### Release decision

The packaging check rejected this candidate. Its complete list of failures follows.

- live: live exact coverage below 599/600 or misreported
- edit_cpu_pct 34.3698 must be <= 18
- load_cpu_pct 34.2403 must be <= 20
- edit_cpu_ms 3.81956 must be <= 1.8
- mean_edit_cpu_ms 3.84296 must be <= 1.8
- edit_p95_ms 19.935 must be < 10
- warm_rss_mib regressed from 20.4531 to 20.625

Built with Blood 0.0.25 on Apple M1 Pro, macOS 27.2.1. The control was 7,314,913 bytes. The candidate was 7,036,358 bytes. The scrubbed suite passed 1,603/1,603 with no lint findings. All 960 generated JavaScript comparisons and 140 Node property cases matched. The 23 keyboard scenarios returned the same 95 replies as the previous build. Local integration checks passed for Playwright, Puppeteer, Selenium and the MCP client. The optional `make profiled` build on the candidate branch reported zero stale functions and 1,797 unprofiled functions.

- Candidate SHA-256 `a51de862490d600bc28ac229b18e5ed118f8960494241f70681db63948700c11`
- Main SHA-256 `aa6672aaa83d995352748b244435963c22a94a01aa2ddce656dc7983a9a7575e`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## December 30, 2026 · Combined Enter experiment

[Source 2494153](https://github.com/nyfeblade/crimson-agent/commit/2494153b22d62eec94a0bbff297d5c94b925a657)

One MCP call combines fill, the actual Enter event and an ordered result read. All three arms use ordinary release builds with symbols, independent of the profile build below. A separate loopback experiment rotated all six orders four times. Each arm completed 24 rounds of 20 workers × 8 edits. The clock excludes intermediate memory sampling. Compare these rows with one another only.

| 20 React browsers | Prior source, 3 calls | New source, 3 calls | New source, 1 call |
| --- | ---: | ---: | ---: |
| Verified edits | 3840 | 3840 | 3840 |
| Calls per edit | 3 | 3 | 1 |
| Median edit ms | 10.194 | 10.372 | 8.292 |
| p95 ms | 27.423 | 26.469 | 23.333 |
| Max ms | 101.989 | 104.255 | 91.212 |
| Median CPU ms | 4.009 | 4.118 | 3.967 |
| Mean CPU ms | 4.048 | 4.162 | 4.003 |
| CPU p95 ms | 4.575 | 4.647 | 4.510 |
| One core % | 30.958 | 31.192 | 32.917 |
| Batch median ms | 103.980 | 105.747 | 96.367 |
| Batch p95 ms | 176.551 | 186.226 | 153.648 |
| Lifetime median MiB | 17.790 | 17.672 | 17.672 |
| Lifetime p95 MiB | 18.922 | 18.703 | 18.672 |
| Highest MiB | 19.625 | 19.578 | 19.594 |
| Below 20 MiB out of 480 | 480 | 480 | 480 |

The single call saved 2 of 3 client calls and 20.1% of median elapsed time on the same build. CPU utilization rose despite lower CPU time per edit. The old three-call path did not consistently improve. The experiment passed 1,597 scrubbed tests, integration, 7 release-gate unit tests and 95 matching JSON replies in 23 keyboard cases. This newer build has not completed a fresh public 1,000-task run.

## December 30, 2026 · Profile-guided build and CSS link labels

**Crimson 972/1,000 · Blood Browser 922/1,000 · Release blocked.** [Task ledger](profiled-results.csv) · [Candidate ead1bff](https://github.com/nyfeblade/crimson-agent/commit/ead1bfffbaa9048bf63bb1ebfeb4c8358f83496c) · [Control 32d5a21](https://github.com/nyfeblade/crimson-agent/commit/32d5a21f8737182cc10cd744817b9a698c37d876) · [Release rules](RELEASE-GATE.md)

This is an experimental macOS arm64 build. The existing installer and release are unchanged. The comparison uses a fresh build of main on the same machine. Changes include JavaScript parser and optimizer work, fewer DOM copies and an optional LLVM profile trained on generated local pages. Neither the Hydrogen captures nor the benchmark inputs were training data.

### Enter and React performance

Twenty independent browser processes loaded a local React app. Each submitted eight edits. The targets are at most 18% of one core while editing, 20% loading, 1.8 ms of CPU per edit at both median and mean, and under 10 ms at both median and p95 elapsed time. Every edit required an exact match of the entire ordered list so far. The extended run checked 3,840 edits in 480 processes. 479/480 stayed below 20 MiB for their lifetime.

| Measurement | Main | Candidate | Relative change |
| --- | ---: | ---: | ---: |
| Edit CPU, % of one core | 33.003 | 30.433 | -7.79% |
| Load CPU, % of one core | 33.126 | 31.376 | -5.28% |
| Edit CPU median, ms | 4.192 | 3.965 | -5.40% |
| Edit CPU mean, ms | 4.216 | 3.983 | -5.54% |
| Load CPU median, ms | 28.839 | 25.101 | -12.96% |
| Load CPU mean, ms | 29.180 | 25.248 | -13.47% |
| Edit latency median, ms | 10.349 | 10.732 | +3.71% |
| Edit latency p95, ms | 24.048 | 21.546 | -10.40% |
| Batch of 160 edits, ms | 108.638 | 106.103 | -2.33% |
| Batch of 20 loads, ms | 92.183 | 82.880 | -10.09% |
| Loaded footprint, MiB | 14.893 | 14.900 | +0.05% |
| Lifetime peak median, MiB | 17.516 | 17.539 | +0.13% |
| Lifetime peak p95, MiB | 18.625 | 18.797 | +0.92% |
| Highest peak, MiB | 19.516 | 20.157 | +3.28% |
| Warm reads per second | 180.084 | 202.465 | +12.43% |
| Warm read median, ms | 3.797 | 3.420 | -9.93% |
| Warm read p95, ms | 16.044 | 14.710 | -8.32% |
| Warm RSS, MiB | 20.453 | 20.641 | +0.92% |

The largest process already held 17.532 MiB at load. Its 2.625 MiB increase across eight edits equaled the median increase across all 480 processes. The extra memory was already in use at load. These measurements cannot distinguish live object size from allocator behavior.

The CPU measurements use 18 rounds per build. Percentage of one core is the sum of process CPU time divided by 20 times the batch duration. A shorter batch can raise this percentage even when each edit uses less CPU. The release rules check both. Latency and physical memory come from a separate series of 24 paired rounds. Warm reads use 729 saved tasks over three rotated rounds. Their RSS and individual browser footprints measure different things.

In a separate 1,920-edit run per build, Enter accounted for 86.6% of action CPU. Its median CPU cost fell in 12/12 paired rounds. The last column is candidate elapsed time, median / p95.

| Operation | Main CPU ms | Candidate CPU ms | Candidate CPU share | Elapsed ms |
| --- | ---: | ---: | ---: | ---: |
| Fill | 0.402 | 0.360 | 12.4% | 1.95 / 5.74 |
| Enter | 3.285 | 3.085 | 86.6% | 5.06 / 9.24 |
| Read back | 0.040 | 0.034 | 1.0% | 1.32 / 4.69 |

Six alternating single-browser trials each used 12 fresh loads and 96 checked edits per build. The figures below are medians of trial medians. They do not replace the concurrent release checks.

| Operation | Main CPU ms | Candidate CPU ms | Trials with lower CPU |
| --- | ---: | ---: | ---: |
| Load | 26.619 | 22.773 | 6/6 |
| Enter | 2.434 | 2.340 | 5/6 |
| Complete edit | 2.691 | 2.588 | 5/6 |

One long-lived offline browser processed 1,800 requests from three capture sets. It matched 1,797 projected answers and returned explicit no-match errors on 3 absent selectors. Peak footprint was 17.282 MiB, up from 17.219 MiB for the earlier c005190 experiment. Median request time was 3.295 ms versus 3.676 ms in that experiment. These are separate runs.

### Hydrogen storefront

**40/40 first-attempt comparisons** matched the requested route, JavaScript initialization, normalized page and main text, title, heading, anchor destinations including duplicates, and the price and policy fields where applicable. Ten rounds used four public pages with independent Chromium requests. Times are medians including process startup and network time. RSS is sampled after reading the page across the process tree. Script-disabled document reads separately matched the full body on 26/40 trials. No sign-in, cart change or purchase was attempted.

| Route | Initialized | All checks | Crimson ms | Playwright ms | Crimson RSS MiB | Playwright RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Home | 10/10 | 10/10 | 1421.14 | 480.95 | 48.06 | 317.41 |
| Products | 10/10 | 10/10 | 1444.61 | 429.40 | 49.30 | 313.82 |
| Snowboard | 10/10 | 10/10 | 1458.20 | 482.10 | 51.20 | 317.00 |
| Privacy policy | 10/10 | 10/10 | 1414.83 | 423.83 | 48.20 | 299.79 |

The current price matched 10/10 times, the crossed-out price 10/10 and privacy policy wording 10/10. The original links call returned 1,330 of 1,330 expected destinations in order, with 0 extras.

After the timed reads, the new `links --visible` option projected CSS text on the same DOM. The link-label comparison uses Playwright’s `innerText`. Both modes preserve duplicates and can include links hidden by a container. Label agreement does not prove that a link can be clicked.

| Link label policy | Matching after whitespace normalization | Spacing differences | Content differences | Usable page pairs |
| --- | ---: | ---: | ---: | ---: |
| Default DOM text | 940 | 310 | 80 | 40 |
| CSS projection | 1330 | 0 | 0 | 40 |

A separate offline control checked 4,259 links in 23 saved documents. External stylesheets were unavailable on 21 pages. Projected labels matched 4,099 individual labels and all labels on 22 pages. Default labels matched 4,226 labels and all labels on 18 pages. The projection corrected 33 labels but lost 160 previously matching labels inside closed disclosures on the Astro documentation page. This is a limitation of the scored build.

### Head-to-head benchmark

The original 1,000 questions use fixed expected answers. The 600 live reads cover 378 public URLs on 61 hosts with scripts disabled. The other 400 run against local applications with generated accounts and sessions. The suite repeats workflows across these inputs. The separate saved-page control repeats each question three times.

Elapsed time in milliseconds shows median / p95 on tasks both engines answered correctly. The cold public reads include process creation, network and extraction. Blood Browser is version 0.1.12.

| Workload | Crimson | Blood Browser | Shared successes | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Live HTTPS | 572/600 | 522/600 | 521 | 140.55 / 360.31 | 441.78 / 749.12 |
| Local app workflows | 300/300 | 300/300 | 300 | 31.23 / 128.51 | 90.41 / 192.01 |
| Local authenticated workflows | 100/100 | 100/100 | 100 | 3.35 / 4.34 | 10.66 / 75.97 |
| Saved HTML (unscored) | 600/600 | 560/600 | 560 | 8.45 / 20.95 | 11.90 / 32.55 |

Crimson was faster on 918 of 921 shared successes. The previous run scored 975 for Crimson and 923 for Blood Browser. The frozen score fell by three for Crimson despite identical outputs from both Crimson builds on the new same-input replay. Crimson alone passed 51, Blood Browser alone passed 1 and both missed 27. Independent fetches succeeded on 378/378 URLs. Transfer time was 118.29 / 352.33 ms median / p95. Network measurements are separate from engine comparisons.

| Workload | Measure | Crimson median / p95 | Blood Browser median / p95 |
| --- | ---: | ---: | ---: |
| Live HTTPS | CPU ms | 20.93 / 39.51 | 132.64 / 161.75 |
| Saved HTML | CPU ms | 5.91 / 18.12 | 9.28 / 30.46 |
| Local apps | RSS MiB | 18.28 / 20.67 | 210.53 / 223.94 |
| Local sessions | RSS MiB | 5.72 / 5.89 | 25.30 / 206.00 |

#### Where Blood Browser won

| Host | Question | Crimson result | Crimson ms | Blood Browser ms | Crimson CPU ms | Blood Browser CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| www.gutenberg.org | records | mismatch | 78.50 | 419.58 | 15.01 | 125.09 |
| www.sqlite.org | navigation | ok | 580.84 | 427.88 | 18.56 | 121.73 |
| obsidian.md | metadata | ok | 433.97 | 335.54 | 19.63 | 121.73 |
| www.postgresql.org | examples | ok | 621.89 | 573.80 | 21.43 | 121.31 |

These are independent live requests. Lower process CPU alone does not guarantee a faster response. A mismatch against a saved answer can also reflect a changed page. Cases where neither engine passed remain in the ledger.

### Accuracy checks and limits

- Of 28 public misses against the frozen answers, Chromium returned the same answer on 26 of the exact responses and found no matching element on 2. The original scores above include every miss. The release gate requires at least 599 exact current answers out of 600. A missing selector returned an explicit no-match response.
- For the full 600, Chromium agreed on 598 raw DOM answers. With CSS projection, 527 visible answers stayed correct and 71 additional answers matched Chromium’s rendered text. Both selectors were still absent. Public reads do not establish JavaScript compatibility on arbitrary live sites.
- Candidate and main returned identical answer records on 600/600 independently captured web tasks and 400/400 interactive tasks. The candidate matched 598/600 fresh references and main matched 598/600.
- 71/72 jQuery timing comparisons favored Crimson over Blood Browser. Across task medians the count was 12/12.

### Release decision

The packaging check rejected this candidate. Its complete list of failures follows.

- live: live exact coverage below 599/600 or misreported
- edit_cpu_pct 30.4332 must be <= 18
- load_cpu_pct 31.3764 must be <= 20
- edit_cpu_ms 3.96549 must be <= 1.8
- mean_edit_cpu_ms 3.98282 must be <= 1.8
- edit_p50_ms 10.7325 must be < 10
- edit_p95_ms 21.546 must be < 10
- peak_max_mib 20.1567 must be < 20
- warm_rss_mib regressed from 20.4531 to 20.6406
- cpu_batch_edit_ms regressed from 101.529 to 104.353
- edit_p50_ms regressed from 10.3485 to 10.7325
- loaded_mib regressed from 14.893 to 14.9
- sampled_peak_mib regressed from 17.534 to 17.6028
- peak_p50_mib regressed from 17.516 to 17.5395
- peak_p95_mib regressed from 18.6254 to 18.7973
- peak_max_mib regressed from 19.516 to 20.1567

Built with Blood 0.0.25 on Apple M1 Pro, macOS 27.2.1. The control was 7,314,913 bytes. The candidate was 7,036,326 bytes. The scrubbed suite passed 1,593/1,593 with no lint findings. All 960 generated JavaScript comparisons matched. Local integration checks passed for Playwright, Puppeteer, Selenium and the MCP client. The optional `make profiled` build on the candidate branch reported zero stale functions and 1,791 unprofiled functions.

- Candidate SHA-256 `c969d988e999f9f87c7634342b14f9d70e4ea655a7228fe2226811b6392faac2`
- Main SHA-256 `aa6672aaa83d995352748b244435963c22a94a01aa2ddce656dc7983a9a7575e`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## December 30, 2026 · JavaScript execution and session reliability

[Task ledger](candidate-results.csv) · [Reading pages](AGENT-READS.md) · [Branching](SESSIONS.md) · [Release rules](RELEASE-GATE.md)

**Crimson 975/1,000 · Blood Browser 923/1,000.** The paired performance controls compare [development source c005190](https://github.com/nyfeblade/crimson-agent/commit/c005190b4f92e2a43c68d465b4ef20eafad88731) with [8c28c02](https://github.com/nyfeblade/crimson-agent/commit/8c28c02). **Packaging was blocked.** The [session handoff fix](https://github.com/nyfeblade/crimson-agent/commit/d54a0a895f371a11e84e8b58b4230db2ccc51ed8) reached `main`. The JavaScript changes are on [perf/enter-and-react](https://github.com/nyfeblade/crimson-agent/tree/perf/enter-and-react). These measurements cover the combined candidate. The public preview remains 0.4.5.

- Enter CPU and elapsed medians improved in all 12 paired rounds. Enter CPU fell from 3.266 to 3.084 ms. The 95th percentile for the complete edit rose from 31.89 to 33.85 ms. Warm reads per second fell from 181.96 to 181.37.
- Hydrogen matched Playwright on 40/40 first-attempt live reads. Price, policy, body text and destinations are checked separately from link labels below.
- The 20-browser React workload used 33.83% of a core per browser while editing and 32.67% while loading. Targets are 18% and 20%. Median CPU time per edit changed by -1.1% and per load by -2.3%.
- Each build reproduced all 3,840 ordered edit results in the extended test. 480/480 candidate processes peaked below 20 MiB. Live shop reads use more memory, measured separately as RSS below.

### React with 20 browsers

| Measurement | Prior candidate | Current candidate | Change |
| --- | ---: | ---: | ---: |
| Editing, % of a core | 31.917 | 33.833 | +1.916 |
| Loading, % of a core | 33.857 | 32.670 | -1.187 |
| Edit CPU median, ms | 4.149 | 4.103 | -0.046 |
| Edit CPU mean, ms | 4.178 | 4.127 | -0.050 |
| Load CPU median, ms | 28.238 | 27.594 | -0.644 |
| Load CPU mean, ms | 28.846 | 27.843 | -1.002 |
| CPU series, 160 edits, ms | 105.980 | 98.573 | -7.406 |
| CPU series, 20 loads, ms | 83.570 | 84.975 | +1.404 |
| Edit elapsed median, ms | 11.843 | 11.692 | -0.150 |
| Edit elapsed p95, ms | 31.890 | 33.847 | +1.957 |
| Extended series, 160 edits, ms | 134.861 | 128.892 | -5.969 |
| Extended series, 20 loads, ms | 108.933 | 103.150 | -5.782 |
| Loaded footprint per browser, MiB | 14.993 | 14.819 | -0.174 |
| Sampled peak per browser, MiB | 17.655 | 17.339 | -0.316 |
| Lifetime peak median, MiB | 17.657 | 17.407 | -0.250 |
| Lifetime peak p95, MiB | 18.844 | 18.516 | -0.328 |
| Lifetime peak maximum, MiB | 19.719 | 19.782 | +0.063 |

The 18 CPU rounds per build measure process user and kernel time with 20 workers continuously busy during the timed phase. Percentage is the median of total worker CPU time divided by elapsed time and 20. Finishing sooner can raise that percentage even when CPU milliseconds fall. Median idle CPU was 0.000% of one core. The independent 24-pair series measures physical footprint and latency. Both builds had slower tails than in the previous campaign. The system one-minute load average was 23.95 shortly after these measurements, so use the paired comparison. The release thresholds remain unchanged. Each worker verifies the complete list after each of eight edits. No sleeps were added to the measured workload. At the current batch times, the targets allow about 2.22 CPU ms per edit and 17.00 CPU ms per load. The separate per-edit limit is 1.80 ms for both the mean and median.

#### Where the edit time went

| Action | Prior CPU ms | Current CPU ms | Prior elapsed ms | Current elapsed ms | Current CPU share |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fill | 0.37 / 0.96 | 0.35 / 0.94 | 2.36 / 7.97 | 1.66 / 7.40 | 12.4% |
| Enter | 3.27 / 4.70 | 3.08 / 4.46 | 5.98 / 12.92 | 4.94 / 14.31 | 86.4% |
| Read back | 0.04 / 0.08 | 0.04 / 0.08 | 1.65 / 6.76 | 0.91 / 6.63 | 1.1% |

Enter used 86.4% of measured action CPU. Its median CPU time went from 3.266 to 3.084 ms. The interpreter now reuses verified binding slots, combines adjacent loads when safe and skips work for certain anchored regular expressions. The parser reuses token spans after comparing the full text. The arm64 JavaScript object record shrank from 584 to 512 bytes in symbol builds by sharing storage across mutually exclusive object types.

Values are median / p95 in a separate, instrumented run of 12 alternating pairs and 1,920 verified edits per build. The Enter interval includes application JavaScript, DOM changes and the response to the agent. Crimson still runs the site's event handlers. Per-step timings include process communication and use separate samples from the release gate.

#### How often the candidate improved

Each row compares the two builds within a round. Negative changes mean lower time or memory.

| Metric | Rounds lower | Median change | Middle half of changes |
| --- | ---: | ---: | ---: |
| Fill CPU | 6/12 | +0.1% | -19.7% to +14.2% |
| Fill elapsed | 9/12 | -23.3% | -54.4% to +2.1% |
| Enter CPU | 12/12 | -4.7% | -8.0% to -3.9% |
| Enter elapsed | 12/12 | -18.1% | -22.7% to -7.1% |
| Read back CPU | 10/12 | -4.8% | -6.7% to -1.4% |
| Read back elapsed | 10/12 | -43.4% | -70.8% to -10.3% |
| Load batch | 13/24 | -1.1% | -12.5% to +5.5% |
| Edit batch | 13/24 | -1.8% | -9.5% to +5.1% |
| Edit median | 13/24 | -2.9% | -15.3% to +6.5% |
| Edit p95 | 10/24 | +8.3% | -16.7% to +19.6% |
| Median peak footprint | 19/24 | -1.2% | -2.1% to -0.5% |
| Highest peak footprint | 15/24 | -0.8% | -4.0% to +1.5% |

The action checks use 12 pairs of instrumented runs. The other rows use 24 pairs with 160 verified edits per build in each pair. These describe run-to-run variation. The release check still applies the original limits to the pooled measurements.

### Hydrogen

Ten trials per route. Cold medians include startup. RSS was sampled after reading.

| Page | JS checks | Crimson JS ms | Document ms | Playwright ms | Crimson JS MiB | Document MiB | Playwright MiB | Anchors | Unique |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Home](https://hydrogen.shop/) | 10/10 | 1439 | 194 | 504 | 48.22 | 17.98 | 319.78 | 34 | 28 |
| [Products](https://hydrogen.shop/products) | 10/10 | 1439 | 189 | 401 | 47.73 | 18.06 | 314.26 | 30 | 26 |
| [Snowboard](https://hydrogen.shop/products/v2-snowboard) | 10/10 | 1481 | 229 | 452 | 49.76 | 18.38 | 319.35 | 41 | 35 |
| [Privacy policy](https://hydrogen.shop/policies/privacy-policy) | 10/10 | 1451 | 203 | 438 | 48.24 | 18.16 | 302.97 | 28 | 22 |

Crimson checked the Remix initialized flag and pathname, whitespace-normalized title, heading, body and main text, anchor destinations including duplicates, both snowboard prices and policy copy where applicable. Current and previous prices matched 10/10 and 10/10 times respectively. Policy text matched 10/10 times. This does not certify checkout, full script support or visual parity.

The ordered link check matched 1,330/1,330 destinations and found 0 additional anchors. On those paired links, 940 labels matched after collapsing whitespace, 310 differed only in spacing and 80 differed in content. The content differences came from hidden “Login” text and the hidden “Bag” prefix on a cart count. Without scripts, body text matched 28/40 times and destination multisets matched 39/40. No checkout or live cart changes were attempted.

Pooling successful JavaScript reads, median cold time changed from 1460.80 ms to 1454.67 ms. Median RSS moved from 47.97 to 48.30 MiB. These live requests include network time and can vary between runs.

### 1,000 fixed tasks

Median / p95 on shared successes, in milliseconds.

| Workload | Crimson | Blood Browser | Shared | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Public HTTPS | 575/600 | 523/600 | 523 | 142.50 / 322.47 | 437.85 / 742.14 |
| Local apps | 300/300 | 300/300 | 300 | 30.03 / 129.95 | 90.84 / 191.28 |
| Synthetic sessions | 100/100 | 100/100 | 100 | 3.38 / 4.24 | 10.52 / 72.77 |
| Saved HTML, unscored | 600/600 | 560/600 | 560 | 8.05 / 22.08 | 11.05 / 32.62 |

Resource use for the same shared successes, median / p95.

| Workload | Measure | Pairs | Crimson | Blood Browser |
| --- | ---: | ---: | ---: | ---: |
| Public HTTPS | CPU ms | 523 | 20.87 / 40.54 | 129.63 / 158.58 |
| Saved HTML | CPU ms | 560 | 5.80 / 19.53 | 8.82 / 30.11 |
| Local apps | RSS MiB | 300 | 17.92 / 20.56 | 210.21 / 222.97 |
| Synthetic sessions | RSS MiB | 100 | 6.17 / 6.36 | 25.30 / 204.62 |

The public and saved measurements count CPU time per invocation. The interactive workflows sample RSS in live processes. They use a different measurement from the 20-browser physical footprint test.

On 923 shared successes Crimson was faster 922 times and slower once. Crimson alone passed 52, Blood Browser alone passed 0 and both missed 25. The last run scored 969 and 916 respectively. Of the 31 earlier Crimson misses, 6 recovered and 25 remained. There were 0 new misses. Of 600 live responses, 494 had identical input hashes across runs and all 494 kept the same answer digest and status. All six recoveries had different inputs or previously lacked a response. The score increase alone does not establish a faster or more accurate parser.

- The only slower shared result was [Shanghai page metadata](https://zh.wikipedia.org/wiki/%E4%B8%8A%E6%B5%B7%E5%B8%82). Crimson took 561.4 ms to Blood Browser’s 451.2 ms. Process CPU was 44.1 versus 161.3 ms. The live timing includes the network.
- Crimson had 23 changed answers and two missing selectors against the frozen references. Of these, 23 matched Chromium's DOM answer on the exact received page. No second attempt replaces an initial failure.
- The 600 public tasks cover 378 URLs on 61 hosts. Cold time includes process launch, network and extraction. Public scoring uses static reads. Local workflows use 13 example apps and 20 synthetic identities with known actions. These are development fixtures. Results do not establish accuracy on unseen sites or personal accounts.
- Independent transfers succeeded on 378/378 URLs, with 119.06 / 403.53 ms median / p95. On the 485 shared inline successes, fresh HTML replay measured 9.13 / 20.34 ms for Crimson and 11.14 / 21.86 ms for Blood Browser. Transfer and replay times were measured separately.
- The default text path matched 598 same-response DOM answers. It differed from visible text 71 times. Visible mode matched 598 answers, including 71 corrected hidden-text cases. There were 2 missing selectors and 0 missing responses.
- Identical-input checks matched the prior build on 600/600 fresh replays and 400/400 interactive cases. The candidate matched 598/600 independent fresh references, with 598/600 for the prior build. Agreement between versions alone cannot establish correctness.

### Warm extraction on 729 tasks over three rounds

| Measurement | Prior candidate | Current candidate | Change |
| --- | ---: | ---: | ---: |
| Median, ms | 3.771 | 3.836 | +0.065 |
| p95, ms | 16.234 | 16.212 | -0.022 |
| Successful reads per second | 181.964 | 181.368 | -0.596 |
| Sampled RSS, MiB | 20.438 | 20.500 | +0.062 |

For the separate memory test, the harness replayed a complete 600-page archive from an earlier run with the same inputs for every configuration. The long-lived Python transport served 1,800 offline requests with a 17.22 MiB lifetime physical peak. It matched 1,797 answers and identified three missing selectors. Direct visible-mode replay over one 600-document set three times peaked at 62.30 MiB under the native allocator and 17.23 MiB with compact allocation.

### Additional checks

- All 1,589 Blood tests passed with runtime scrubbing enabled. Lint had zero findings. All ten preview probes, the integration suite and Selenium, Playwright and Puppeteer smoke checks passed on macOS arm64. Linux was not measured here.
- In the offline price test, 80/100 answers matched immediately and 20 were flagged as pending. Explicitly waiting for the ready selector matched 100/100.
- Separate checks with five 50-child batches per run passed 6/6 for this candidate and 6/6 for the prior build. The stress test below adds concurrent loopback workflows.
- In 72 paired jQuery runs, Crimson matched 72/72 answers and won 72 timings against Blood Browser. Its median / p95 was 41.75 / 150.07 ms versus 92.87 / 198.96 ms.

### Live session handoff

The updated client confirms receipt of each new socket. The parent releases its copy after the child signals readiness. Each side waits at most two seconds for its confirmation. The protocol does not retry an action. Older peers can use the original protocol without confirmation.

Same updated Python client, alternating four 25-batch blocks under local action load. Each batch contains 50 branches.

| Build | Batches passed | Failures | Fork 50 ms | Actions ms | Group MiB | After edits MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| previous | 48/50 | 2 | 46.123 | 16.718 | 55.766 | 86.204 |
| current | 50/50 | 0 | 47.471 | 14.738 | 56.516 | 85.391 |

Each successful batch verified 50 reads, 99 clicks and one replay with exactly two fixture requests. Medians exclude failed batches. Group measurements sum the physical footprint of the parent and children. These are synthetic sessions on macOS. In a separate earlier stress run using the socket fix alone, the prior build passed 44 of 50 batches and the isolated fix passed 50 of 50. Intermittent failures can be absent in short checks.

### Release blockers

The two live selectors that returned no rows used IDs from an older [UK bank holidays table](https://www.gov.uk/bank-holidays) and a [GDP table](https://en.wikipedia.org/wiki/List_of_countries_by_GDP_%28nominal%29). Neither engine found those rows on the captured responses. The gate requires 599 exact matches out of 600 and allows at most one absent selector. A separate offline check of alternative table selectors produced one more verifiable answer. Both original misses remain in the score.

The 20-worker workload keeps every browser busy. The per-browser utilization depends on the available cores, concurrency and time spent waiting. CPU milliseconds measure work directly. Both measures count toward the release decision.

The packaging check rejected this candidate under the existing thresholds. It compares unrounded measurements and flags even small differences that may reflect noise.

- Live exact coverage was 598/600. The minimum is 599/600.
- `edit_cpu_pct` 33.8328 must be ≤ 18
- `load_cpu_pct` 32.6697 must be ≤ 20
- `edit_cpu_ms` 4.10255 must be ≤ 1.8
- `mean_edit_cpu_ms` 4.12724 must be ≤ 1.8
- `edit_p50_ms` 11.6925 must be < 10
- `edit_p95_ms` 33.847 must be < 10
- `warm_p50_ms` regressed from 3.77129 to 3.83613
- `warm_rss_mib` regressed from 20.4375 to 20.5
- `reads_per_second` regressed from 181.964 to 181.368
- `cpu_batch_load_ms` regressed from 83.5705 to 84.975
- `edit_p95_ms` regressed from 31.89 to 33.847
- `peak_max_mib` regressed from 19.7192 to 19.7817

Tested with Blood 0.0.25 on Apple M1 Pro running macOS 27.2.1. The candidate was 7,298,433 bytes. Blood Browser 0.1.12 was 25,660,512 bytes.

Candidate SHA-256 `ab6eb3c4e55053d1941e1bf4f785e2d6bc52b60a6575736c6e67214efa804c4e`

Baseline SHA-256 `9175fa2eef9e00bf9934d68996f642fe58ebce81dc91cde309d268d18211a273`

---

## December 30, 2026 · Enter and Hydrogen

[Task ledger](enter-results.csv) · [Reading pages](AGENT-READS.md) · [Branching](SESSIONS.md) · [Release rules](RELEASE-GATE.md)

**Crimson 969/1,000 · Blood Browser 916/1,000.** The [measured source](https://github.com/nyfeblade/crimson-agent/commit/9e67a87ecb8024af71157152a471c96408758767) is a development build compared with [6bc4c2c](https://github.com/nyfeblade/crimson-agent/commit/6bc4c2c). The public preview stays at 0.4.5. **Packaging was blocked.**

- All 40 first-attempt Hydrogen JavaScript reads matched Playwright on the selected fields. The last run reached 36. The additional link-label check found differences.
- The 20-browser React workload used 35.66% of a core per browser while editing and 34.52% while loading. Targets are 18% and 20%. Median CPU time per edit changed by -2.3% and per load by -5.6%.
- Each build reproduced all 3,840 ordered edit results in the extended test. 480/480 candidate processes peaked below 20 MiB. Live shop reads use more memory, measured separately as RSS below.

### React with 20 browsers

| Measurement | Prior candidate | Current candidate | Change |
| --- | ---: | ---: | ---: |
| Editing, % of a core | 34.441 | 35.664 | +1.223 |
| Loading, % of a core | 34.776 | 34.524 | -0.252 |
| Edit CPU median, ms | 4.273 | 4.175 | -0.098 |
| Edit CPU mean, ms | 4.265 | 4.179 | -0.086 |
| Load CPU median, ms | 26.290 | 24.831 | -1.459 |
| Load CPU mean, ms | 26.496 | 25.159 | -1.338 |
| CPU series, 160 edits, ms | 100.328 | 94.678 | -5.650 |
| CPU series, 20 loads, ms | 76.425 | 73.065 | -3.361 |
| Edit elapsed median, ms | 8.794 | 8.622 | -0.172 |
| Edit elapsed p95, ms | 14.405 | 14.179 | -0.226 |
| Extended series, 160 edits, ms | 81.370 | 81.803 | +0.433 |
| Extended series, 20 loads, ms | 78.291 | 74.639 | -3.651 |
| Loaded footprint per browser, MiB | 14.938 | 14.914 | -0.024 |
| Sampled peak per browser, MiB | 17.656 | 17.542 | -0.114 |
| Lifetime peak median, MiB | 17.696 | 17.594 | -0.102 |
| Lifetime peak p95, MiB | 18.625 | 18.563 | -0.062 |
| Lifetime peak maximum, MiB | 19.547 | 19.782 | +0.234 |

The 18 CPU rounds per build measure process user and kernel time with 20 workers continuously busy during the timed phase. Percentage is the median of total worker CPU time divided by elapsed time and 20. Finishing sooner can raise that percentage even when CPU milliseconds fall. Median idle CPU was 0.000% of one core. The independent 24-pair series measures physical footprint and latency. Each worker verifies the complete list after each of eight edits. No sleeps were added to the measured workload. At the current batch times, the targets allow about 2.13 CPU ms per edit and 14.61 CPU ms per load. The separate per-edit limit is 1.80 ms for both the mean and median.

#### Where the edit time went

| Action | Prior CPU ms | Current CPU ms | Prior elapsed ms | Current elapsed ms | Current CPU share |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fill | 0.45 / 1.00 | 0.32 / 0.86 | 2.20 / 6.20 | 1.70 / 6.23 | 12.5% |
| Enter | 2.89 / 4.18 | 2.89 / 4.28 | 4.96 / 9.70 | 4.81 / 9.70 | 86.3% |
| Read back | 0.04 / 0.08 | 0.04 / 0.08 | 1.34 / 5.44 | 1.13 / 5.48 | 1.1% |

Enter remains the bottleneck. It used 86.3% of action CPU. Its median CPU time went from 2.886 to 2.889 ms. The measurable saving came from filling the input (0.451 to 0.323 ms). The smaller six-pair check also showed variance, with elapsed edit p95 rising from 13.79 to 15.29 ms. These results do not establish a consistent speedup.

Values are median / p95 in a separate, instrumented run of 12 alternating pairs and 1,920 verified edits per build. The Enter interval includes application JavaScript, DOM changes and the response to the agent. Crimson still runs the site's event handlers. Per-step timings include process communication and use separate samples from the release gate.

### Hydrogen

Ten trials per route. Cold medians include startup. RSS was sampled after reading.

| Page | JS checks | Crimson JS ms | Document ms | Playwright ms | Crimson JS MiB | Document MiB | Playwright MiB | Anchors | Unique |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Home](https://hydrogen.shop/) | 10/10 | 1502 | 187 | 449 | 47.97 | 17.95 | 316.29 | 34 | 28 |
| [Products](https://hydrogen.shop/products) | 10/10 | 1476 | 174 | 425 | 47.58 | 17.94 | 316.01 | 30 | 26 |
| [Snowboard](https://hydrogen.shop/products/v2-snowboard) | 10/10 | 1441 | 188 | 410 | 49.33 | 18.59 | 314.85 | 41 | 35 |
| [Privacy policy](https://hydrogen.shop/policies/privacy-policy) | 10/10 | 1414 | 183 | 469 | 47.72 | 18.04 | 300.53 | 28 | 22 |

Crimson checked the Remix initialized flag and pathname along with the title, heading, body and main text after whitespace normalization. The snowboard prices ($500 and $649.95) matched 10/10 times. The privacy policy matched 10/10. The 1,330 hrefs matched in order, including duplicates. Of 1,330 raw link labels, 940 matched, 310 differed only in spacing and 80 included extra text (“Login” or “Bag”). On the home page, 34 anchors collapse to 27 unique destinations after dropping fragments.

Without scripts, body text matched 28/40 times and href multisets matched 38/40. The document missed related products on all snowboard reads and featured items on two home reads. These tests cover navigation and reading, with no checkout or cart changes.

Pooling successful live reads, median cold time changed from 2327.20 ms to 1460.80 ms. Median RSS moved from 47.91 to 47.97 MiB. The candidate can reuse an anonymous HTTPS connection within one command. This time Hydrogen, scored public reads and independent transfers ran in separate blocks. The earlier run overlapped them. Network conditions and concurrency changed, so this comparison cannot isolate the effect of reuse.

### 1,000 fixed tasks

Median / p95 on shared successes, in milliseconds.

| Workload | Crimson | Blood Browser | Shared | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Public HTTPS | 569/600 | 518/600 | 518 | 146.39 / 359.08 | 420.45 / 745.24 |
| Local apps | 300/300 | 298/300 | 298 | 26.47 / 129.38 | 84.15 / 184.09 |
| Synthetic sessions | 100/100 | 100/100 | 100 | 3.18 / 7.82 | 10.02 / 68.66 |
| Saved HTML, unscored | 600/600 | 560/600 | 560 | 7.92 / 19.86 | 10.77 / 28.34 |

On 916 shared successes Crimson was faster 907 times and slower 9 times. Crimson alone passed 53, Blood Browser alone passed 0 and both missed 31. The last run scored 967 and 921 respectively. Of the 33 earlier Crimson misses, 8 recovered and 25 remained. There were 6 new misses.

- Crimson's frozen-score misses included 28 mismatch, 1 network timeout, 2 no match. Of these, 28 matched Chromium's DOM answer on the exact received page. No second attempt replaces an initial failure.
- The 600 public tasks cover 378 URLs on 61 hosts. Cold time includes process launch, network and extraction. Public scoring uses static reads. Local workflows use 13 example apps and 20 synthetic identities with known actions. These are development fixtures. Results do not establish accuracy on unseen sites or personal accounts.
- Independent transfers succeeded on 378/378 URLs, with 112.08 / 405.12 ms median / p95. On the 485 shared inline successes, fresh HTML replay measured 7.67 / 16.44 ms for Crimson and 9.14 / 17.77 ms for Blood Browser. Transfer and replay times were measured separately.
- The default text path matched 597 same-response DOM answers. It differed from visible text 71 times. Visible mode matched 597 answers, including 71 corrected hidden-text cases. There were 2 missing selectors and 1 missing responses.
- Identical-input checks matched the prior build on 600/600 fresh replays and 400/400 interactive cases. The candidate matched 598/600 independent fresh references, with 598/600 for the prior build. Agreement between versions alone cannot establish correctness.

### Warm extraction on 729 tasks over three rounds

| Measurement | Prior candidate | Current candidate | Change |
| --- | ---: | ---: | ---: |
| Median, ms | 3.275 | 3.278 | +0.004 |
| p95, ms | 13.672 | 13.751 | +0.079 |
| Successful reads per second | 210.484 | 210.764 | +0.280 |
| Sampled RSS, MiB | 20.562 | 20.438 | -0.125 |

The long-lived Python transport served 1,800 offline requests with a 17.27 MiB lifetime physical peak. It matched 1,797 answers and identified three missing selectors. Direct visible-mode replay over one 600-document set three times peaked at 63.66 MiB under the native allocator and 17.28 MiB with compact allocation.

### Additional checks

- The candidate passed 1,583 Blood tests with memory scrubbing, zero lint findings, 10/10 release probes and Selenium, Playwright and Puppeteer smoke checks on macOS arm64. The HTTPS bridge and its tests compiled to Linux x64 and arm64 objects. This run did not test a linked Linux executable.
- In the offline price test, 80/100 answers matched immediately and 20 were flagged as pending. Explicitly waiting for the ready selector matched 100/100.
- During concurrent work, a local session-copy test failed on the first text read from a clone. The client reported `bad_response`. The previous campaign saw the same symptom. Subsequent separate five-batch runs with 50 children per batch passed 6/6 for this candidate and 6/6 for the prior build. This remains a reliability risk.
- In 72 paired jQuery runs, Crimson matched 72/72 answers and won 72 timings against Blood Browser. Its median / p95 was 35.28 / 143.61 ms versus 79.22 / 187.31 ms.

### Follow-up experiments

These tests ran after the scored campaign, each with a new control using the measured source. Each row covers 3,840 verified React edits across 480 browser processes. Enter CPU comes from another 1,920 edits per row. The two trials stayed off `main` because median edit latency increased. The control timings also varied between runs.

| Build | Enter CPU median, ms | Edit median, ms | Edit p95, ms | Highest physical peak, MiB |
| --- | ---: | ---: | ---: | ---: |
| Form state · control | 2.904 | 9.056 | 18.895 | 19.547 |
| Form state · trial | 3.014 | 9.512 | 17.872 | 19.485 |
| Collector buffers · control | 2.902 | 8.502 | 16.616 | 19.969 |
| Collector buffers · trial | 2.878 | 8.823 | 15.938 | 19.438 |

The [form-state branch](https://github.com/nyfeblade/crimson-agent/commit/850382c8e836df8979e7b1878404b10cf32ffd74) separates current values from HTML attributes for detached controls, textarea defaults, clones and reused element IDs. It passed 1,586 tests, 400 local interactive workflows and 600 saved-page reads. The private collector experiment reused temporary stack storage and passed 415 JavaScript tests. Neither received an additional live score.

### Release blockers

A four-second public request to packages.debian.org timed out. This left no response to compare on that task. Two original selectors also had no matching row. An alternate table selector recovered one answer in a separate check without changing the score.

The packaging check rejected this candidate under the existing thresholds. It compares unrounded measurements and flags even small differences that may reflect noise.

- live: 59b0f6834b94-crossrefs missing or mismatched live capture
- `edit_cpu_pct` 35.6642 must be <= 18
- `load_cpu_pct` 34.524 must be <= 20
- `edit_cpu_ms` 4.17491 must be <= 1.8
- `mean_edit_cpu_ms` 4.17875 must be <= 1.8
- `edit_p95_ms` 14.179 must be < 10
- `warm_p50_ms` regressed from 3.27471 to 3.27833
- `warm_p95_ms` regressed from 13.6717 to 13.751
- `batch_edit_ms` regressed from 81.37 to 81.803
- `peak_max_mib` regressed from 19.5473 to 19.7817

Tested with Blood 0.0.25 on Apple M1 Pro running macOS 27.2.1. The candidate was 7,314,929 bytes. Blood Browser 0.1.12 was 25,660,512 bytes.

Candidate SHA-256 `9175fa2eef9e00bf9934d68996f642fe58ebce81dc91cde309d268d18211a273`

Baseline SHA-256 `f724954a527dc59ab1359961056f1939dc1426ecf5d73969ff7ea286864d55d0`

---

## Launch candidate 0.4.6-dev · 30 December 2026

**Crimson Agent 967/1,000 · Blood Browser 0.1.12 921/1,000.** This measures source commit [a6ef616](https://github.com/nyfeblade/crimson-agent/commit/a6ef6160314a59ba28e8517a53ef54d285375291) on Apple Silicon. The release gate blocked packaging. The downloadable preview is older.

**Hold the candidate.** All 400 local app and simulated session tasks passed. The public run lost eight requests to timeouts. At 20 simultaneous React sessions, median edit time moved from 10.09 to 10.04 ms. The p95 worsened from 21.91 to 24.26 ms. Every browser stayed under 20 MiB in that test. Load CPU time fell but the percentage of a core rose as the batches completed faster.

[Current ledger](launch-results.csv) · [Page API](AGENT-READS.md) · [Branching](SESSIONS.md) · [Release rules](RELEASE-GATE.md)

### What someone can install

The installer and npx each passed twice in an isolated home on Apple Silicon. The downloaded binary matched the published SHA-256. A Docker image built from the preview recipe returned `Ready` without networking. These paths still install **0.4.5-preview**. On the source build, `crimson --version` and MCP identify **0.4.6-dev**.

The Mac build passed the CLI and integration suites. Both Linux builds passed smoke, readiness, 400 loopback reads and worker recovery in Ubuntu 24.04 on an arm64 guest. Linux x64 used QEMU. The release remains unsigned by a publisher. The networked engine is unaudited. Use trusted inputs and disposable sessions.

### What works today

- On Hydrogen, **36/40** native JavaScript reads returned usable data on the correct route. **36/40** also matched all selected Chromium values. Full React interactivity remains unverified.
- On the same 600 saved pages in long-lived processes, median DOM time went from **2.48 to 2.45 ms**. The visible text path returned 599 correct answers and one explicit no-match. Its highest physical footprint was **17.25 MiB** with the macOS allocator preference and **61.44 MiB** without it.
- All 400 local app and simulated authenticated workflows passed. Real account login, payments and arbitrary websites remain outside the evidence. The public tasks are static reads, and this test set informed development. The experiment measures regression risk on known inputs.

### Where the engines lost points

The preceding source run scored 975 to Blood Browser’s 923. Of its 25 Crimson misses, 0 recovered and 25 remained. There were 8 new misses.

| Reason for a frozen-score miss | Count | What the independent check found |
| --- | ---: | --- |
| Changed answer | 24 | Chromium returned the same DOM value from the exact response. |
| Network timeout | 8 | There was no HTML to check. All eight passed later on both source builds. First attempts remain failures. |
| Missing selector | 1 | Chromium also found no row. |

The public tests reuse 378 URLs across 61 hosts. Local tasks reuse 13 example apps and 20 synthetic identities. These tasks informed development. On **identical inputs** the previous and current binaries agreed on all 1,000 outcomes. Chromium supplied 598 independently checkable answers on the 600 fresh replay tasks and both builds matched all 598. Two tasks had no fresh reference. Agreement with the baseline alone does not imply correctness.

### Head-to-head results

| Workload | Crimson | Blood Browser | Both succeeded | Crimson median / p95 ms | Blood Browser median / p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Public HTTPS | 567/600 | 522/600 | 515 | 155.90 / 560.42 | 425.33 / 1385.50 |
| Local apps | 300/300 | 299/300 | 299 | 26.24 / 126.54 | 81.41 / 183.53 |
| Synthetic sessions | 100/100 | 100/100 | 100 | 2.81 / 4.10 | 9.14 / 64.26 |
| Saved HTML, unscored | 600/600 | 560/600 | 560 | 7.89 / 20.04 | 11.04 / 29.86 |

On 914 shared successes, Crimson was faster on 891 and slower on 23. Crimson alone passed 53. Blood Browser alone passed seven. Both missed 26.

Public timing includes a cold process, network and extraction. Crimson also returned its decoded HTML for the independent audit. Local tasks time the workflow after MCP initialization. The frozen scorer accepts exact DOM or normalized visible answers. Explicit visible mode and the Hydrogen trial do not change the score.

Independent network checks succeeded on 378/378 URLs. Median transfer time was 136.42 ms, p95 1387.17 ms. Replaying fresh HTML inline took a median 7.68 ms for Crimson and 9.14 ms for Blood Browser. These are separate requests and clocks.

### Visible text and long-lived processes

The default JSONL result includes hidden DOM text. Of the 592 HTML responses actually received, Chromium matched all 591 returned DOM values and found no row for the last selector. With the explicit `visible` option, 519 already matching visible values stayed correct and all 72 text differences were resolved. The same 72 were fixed on the prior 600 saved responses. Eight timeouts lacked a capture and count as missing. Chromium used offline static HTML with no external resources.

The same-input comparison used separate fresh HTML captures, including the eight URLs with timeouts. It did not replace any scored live responses. Retesting the eight failed reads once each gave eight frozen matches on both Crimson builds and seven on Blood Browser. The measurements cannot isolate the cause of the initial timeouts.

### Looking for silent failures

- The combined macOS candidate passed 10/10 launch probes. The prior source passed 5/10 and the public release 3/10.
- In a separate synthetic grid of ten hidden-price patterns by ten timing cases, 80/100 matched and 20/100 flagged pending work. The prior source returned 80 stale answers without a pending signal. Waiting for the explicit ready class produced 100/100 matches on the candidate. These are constructed cases, not 100 stores. The public build ignored the unsupported `visible` option on all 100 of these deliberately difficult inputs.
- On 23 saved documentation pages outside the benchmark, whole-body projected text matched Chromium on 19. Twenty-one pages flagged unavailable styles. All 4,259 link destinations matched after URL normalization and removing an empty trailing fragment. Only 4,166 matched literally. Five pages required raising the default row limit. Two pages produced empty Markdown and the candidate now identifies that state.
- An isolated Codex MCP client discovered `browse`, extracted a local price and a public title and rejected another origin. Actual Playwright tests covered locator reads, role lookup, Unicode replacement, primary clicks and reload. Selenium and Puppeteer smoke checks passed. These checks do not establish general protocol compatibility.

#### Three rounds of 600 offline documents each

| Allocator | Query | Visible matches / 599 | Median / p95 ms | Median footprint MiB | Highest lifetime MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Native | Prior DOM | 527 | 2.48 / 14.21 | 59.55 | 61.00 |
| Native | Current DOM | 527 | 2.45 / 14.09 | 59.50 | 60.97 |
| Native | Current visible | 599 | 2.63 / 16.26 | 59.53 | 61.44 |
| Compact | Prior DOM | 527 | 2.87 / 16.55 | 1.27 | 17.08 |
| Compact | Current DOM | 527 | 2.86 / 16.16 | 1.23 | 17.03 |
| Compact | Current visible | 599 | 3.07 / 17.93 | 1.44 | 17.25 |

One persistent worker per mode per round received full HTML on stdin. The order rotated for each task. Timing includes the pipe transfer and reply, excludes client serialization and overlaps the earlier benchmark. The two allocator profiles ran in separate blocks. Compact uses `MallocSpaceEfficient=1`, the default for the source Python client and Node launcher on macOS when unset. The two launchers can run different executables. The table uses the binary hashes below. Direct native launches inherit their environment. The preference is neither a hard limit nor a measurement of live JavaScript memory.

A second check used the Python client’s own transport with no manual allocator override. **One worker handled 1,800 consecutive requests**, taking the same 600 queries through the same three archived capture sets used for the previous candidate, without restarting. It matched 1,797 visible answers, explicitly reported three missing selectors and peaked at 17.22 MiB. Median request time was 3.32 ms. This is offline static content. Real script-heavy pages can use substantially more memory.

[Reproduce the price grid](../tests/prices.cjs) · [Playwright checks](../tests/playwright.cjs)

### Hydrogen · ten fresh processes per page per mode

| Page | JS checks | JS ms | Document ms | Chromium ms | JS MiB | Document MiB | Chromium MiB | Anchors | Unique URLs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Home](https://hydrogen.shop/) | 9/10 | 2297 | 232 | 548 | 47.36 | 17.93 | 308.77 | 34 | 28 |
| [Products](https://hydrogen.shop/products) | 10/10 | 2543 | 213 | 495 | 47.54 | 17.88 | 311.38 | 30 | 26 |
| [Snowboard](https://hydrogen.shop/products/v2-snowboard) | 9/10 | 2334 | 196 | 418 | 49.83 | 18.33 | 315.17 | 41 | 35 |
| [Privacy policy](https://hydrogen.shop/policies/privacy-policy) | 8/10 | 2212 | 207 | 409 | 47.80 | 18.07 | 300.49 | 28 | 22 |

The live runner granted Shopify CDN modules and styles, required the expected router state and path, and compared title, first heading, body, main and all anchor destinations. Both snowboard prices matched on 9/10 live attempts and policy text matched on 8/10. Script-free document reads matched both prices ($500 and $649.95) and policy text in 10/10 attempts each. Body and main matched 30/40 times. Every script-free snowboard read omitted Related Products from the text. Anchor destinations matched 39/40 times. The home page had 27 distinct destinations after dropping fragments in the first successful document read.

Each median above includes only successful reads. The three modes used independent network requests. In the JavaScript run, two navigations timed out, a third exceeded the harness deadline and one reported an unavailable stylesheet. All four separate follow-ups matched the original Playwright fields. They are excluded from the 36/40 result.

These were read-only checks. A route flag and matching text cannot establish that a React handler or checkout works. No live cart writes were attempted.

### What session copies can do

Over five trials on a small synthetic signed-in page, the median time to create 50 live copies was **22.85 ms**. With eight client threads the median for 50 reads and 99 independent clicks was **11.02 ms**. The parent and all children together measured 56.53 MiB of summed physical footprint after branching and 86.19 MiB after editing. These samples can count shared memory more than once. They describe a tiny counter fixture. Each trial made two GETs in total including bootstrap and replay.

An earlier attempt at this separate branch test lost a child response. Five rerun batches succeeded, followed by another 30 batches per binary without recurrence. The cause remains unknown. Each child uses an offline copy of the local state. Branching requires explicit trust and has no OS sandbox.

### CPU per browser with 20 concurrent React sessions

| Measurement | Prior candidate | Current candidate | Change |
| --- | ---: | ---: | ---: |
| Edit · % of one core | 32.965 | 35.206 | +2.241 |
| Load · % of one core | 34.127 | 36.030 | +1.903 |
| Edit · CPU ms | 4.249 | 4.306 | +0.056 |
| Load · CPU ms | 27.833 | 26.983 | -0.851 |
| Mean edit · CPU ms | 4.264 | 4.334 | +0.070 |
| Mean load · CPU ms | 27.992 | 27.145 | -0.847 |

Each build ran 18 rounds and 2,880 checked edits. Utilization is process CPU time divided by batch elapsed time and 20 processes. The first two changes are percentage points. The targets are 18% editing and 20% loading.

### Latency and physical memory

| Measurement | Prior candidate | Current candidate | Change |
| --- | ---: | ---: | ---: |
| Median edit · ms | 10.089 | 10.040 | -0.049 |
| p95 edit · ms | 21.912 | 24.262 | +2.350 |
| Loaded · MiB | 14.865 | 14.827 | -0.037 |
| Median lifetime peak · MiB | 17.539 | 17.469 | -0.070 |
| p95 lifetime peak · MiB | 18.579 | 18.719 | +0.141 |
| Maximum lifetime peak · MiB | 19.563 | 19.688 | +0.125 |

The extended series checked 3,840 edits per build over 24 alternating pairs. 480/480 candidate processes stayed strictly below 20 MiB of lifetime physical footprint. Each edit includes fill, Enter and read-back. The target is under 10 ms at p95. A second independent 24-pair check kept the original gate result intact. All 3,840 candidate edits passed again. The median was 9.06 ms against 9.57 ms previously, and p95 was 18.91 ms against 18.07 ms. The maximum peak in the second run was 19.61 MiB. A separate 96-edit CPU breakdown attributed 87.3% of edit CPU to Enter, 11.9% to filling and 0.8% to extraction. This measures the entire press operation including page event handlers.

### Warm extraction · 729 tasks, three rounds

| Measurement | Prior candidate | Current candidate | Change |
| --- | ---: | ---: | ---: |
| Correct reads/s | 205.551 | 205.220 | -0.331 |
| Median · ms | 3.419 | 3.410 | -0.010 |
| p95 · ms | 13.745 | 13.937 | +0.192 |
| Sampled RSS · MiB | 20.453 | 20.531 | +0.078 |

All 2,187 warm trials per executable agreed on the answer digest. On 72 additional jQuery trials per engine, Crimson had a median of 37.91 ms and Blood Browser 89.65 ms. Crimson won 72/72 individual pairs and 12/12 task medians.

### Release checks

The packaging command rejected this binary. The gate names the first missing capture. All eight are counted in the live results above. No performance thresholds were relaxed. All 1,578 Blood tests passed with runtime scrubbing enabled. Lint reported zero findings.

- `live: c0c745b10eef-images missing or mismatched live capture`
- `edit_cpu_pct 35.2065 must be <= 18`
- `load_cpu_pct 36.0302 must be <= 20`
- `edit_cpu_ms 4.30582 must be <= 1.8`
- `mean_edit_cpu_ms 4.33414 must be <= 1.8`
- `edit_p50_ms 10.04 must be < 10`
- `edit_p95_ms 24.262 must be < 10`
- `warm_p95_ms regressed from 13.7448 to 13.9372`
- `warm_rss_mib regressed from 20.4531 to 20.5312`
- `reads_per_second regressed from 205.551 to 205.22`
- `edit_cpu_ms regressed from 4.24943 to 4.30582`
- `mean_edit_cpu_ms regressed from 4.26369 to 4.33414`
- `edit_p95_ms regressed from 21.912 to 24.262`
- `batch_load_ms regressed from 89.1615 to 89.703`
- `peak_p95_mib regressed from 18.5785 to 18.7192`
- `peak_max_mib regressed from 19.5629 to 19.6879`

The locally tested macOS arm64 executable contains **7,298,321 bytes**. The previous candidate contained 7,232,241 bytes. This source build uses commit `a6ef616`, Blood 0.0.25, optimization level 3 and full LTO. The executable reports 0.4.6-dev.

Current SHA-256 `f724954a527dc59ab1359961056f1939dc1426ecf5d73969ff7ea286864d55d0`

Baseline SHA-256 `5bfe4d6b464a383404e24b18d63f92c10c2afd3a39f4692c47f1506d16f01df4`

---

## Module loading, memory and launch readiness · 30 December 2026

**Crimson Agent 975/1,000 · Blood Browser 0.1.12 923/1,000.** This measures source commit [149494f](https://github.com/nyfeblade/crimson-agent/commit/149494fa84953a2b72347f0e4301a22b67352d1b) on Apple Silicon. The release gate blocked packaging. The downloadable preview is older.

At 20 concurrent React sessions, median per-browser CPU was **29.94%** of one core for edits and **32.87%** for loads. The targets were 18% and 20%. Edit latency at p95 rose from 14.34 to 14.92 ms, above the 10 ms target. Warm extraction improved from 196.5 to 212.0 correct reads per second, while sampled RSS increased by 1.02 MiB.

[Current ledger](pace-results.csv) · [Page API](AGENT-READS.md) · [Branching](SESSIONS.md) · [Release rules](RELEASE-GATE.md)

### What someone can install

A clean-cache run of the README’s `npx` command returned `Ready` on macOS arm64. The downloaded binary matched its published SHA-256. In a second test both the preview and this source build executed inline JavaScript to change the text. The follow-up `check` operation returned `invalid_request` on 0.4.5-preview and `true` on the source build. This test covered the public macOS quick start only.

### What works today

- On Hydrogen, **40/40** native JavaScript reads initialized the router on the right route. **40/40** also matched all selected Chromium values. Full React interactivity remains unverified.
- On the same 600 saved pages in long-lived processes, median DOM time went from **2.74 to 2.51 ms**. The visible text path returned 599 correct answers and one explicit no-match. Its highest physical footprint was **17.27 MiB** with the macOS allocator preference and **66.09 MiB** without it.
- All 400 local app and simulated authenticated workflows passed. Real account login, payments and arbitrary websites remain outside the evidence. The public tasks are static reads, and this test set informed development. The experiment measures regression risk on known inputs.

### Where the engines lost points

The previous source build scored 976 to Blood Browser’s 924. Of 24 prior Crimson misses, 2 recovered and 22 remained. There were 3 new misses. This run keeps all 25 Crimson misses across 20 URLs and 8 hosts in the score. In 24 cases the returned DOM value matched Chromium on the very same response but differed from the saved expectation. The last query matched no row in either engine. A separate diagnostic verified an alternative selector using a table caption and column check. With that query change on fresh saved responses, Crimson matched 600/600 and Blood Browser 560/600. This earned no extra points.

### Head-to-head results

| Workload | Crimson | Blood Browser | Both succeeded | Crimson median / p95 ms | Blood Browser median / p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Public HTTPS | 575/600 | 524/600 | 524 | 135.68 / 298.95 | 420.99 / 717.13 |
| Local apps | 300/300 | 299/300 | 299 | 28.54 / 128.01 | 87.32 / 186.71 |
| Synthetic sessions | 100/100 | 100/100 | 100 | 3.22 / 4.71 | 10.07 / 69.58 |
| Saved HTML, unscored | 600/600 | 560/600 | 560 | 7.94 / 20.42 | 10.94 / 29.31 |

Crimson was faster on all 923 tasks both engines completed. Crimson alone completed 52 tasks. Both missed 25. The 600 public questions reuse 378 URLs across 61 hosts. The local cases reuse 13 example apps and 20 synthetic identities. The test set informed development. No private profiles or real accounts were used.

Public timing includes a cold process, network and extraction. Crimson also returned its decoded HTML for the independent audit. Local tasks time the workflow after MCP initialization. The frozen scorer accepts exact DOM or normalized visible answers. Explicit visible mode and the Hydrogen trial do not change the score.

Independent network checks succeeded on 378/378 URLs. Median transfer time was 116.73 ms, p95 419.95 ms. Replaying fresh HTML inline took a median 8.74 ms for Crimson and 10.49 ms for Blood Browser. These are separate requests and clocks.

### Visible text and long-lived processes

The default JSONL text API reads DOM text, including hidden content. On each of two sets of 600 exact responses, 527 DOM answers already matched Chromium’s whitespace-normalized `innerText`. The opt-in `visible: true` path fixed the other 72 answers, and both engines found no row on one GOV.UK selector. That leaves **0 disagreements among 599 returned answers per set**. Chromium ran offline with scripts and subresources disabled. This does not estimate the rate of silently wrong answers on unfamiliar live applications.

#### Three rounds of 600 offline documents each

| Allocator | Query | Visible matches / 599 | Median / p95 ms | Median footprint MiB | Highest lifetime MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Native | Prior DOM | 527 | 2.74 / 16.78 | 79.81 | 87.27 |
| Native | Current DOM | 527 | 2.51 / 14.67 | 59.64 | 63.20 |
| Native | Current visible | 599 | 2.71 / 16.48 | 61.20 | 66.09 |
| Compact | Prior DOM | 527 | 3.00 / 17.94 | 4.25 | 21.31 |
| Compact | Current DOM | 527 | 2.77 / 16.15 | 1.27 | 17.05 |
| Compact | Current visible | 599 | 2.95 / 17.99 | 1.47 | 17.27 |

One persistent worker per mode per round received full HTML on stdin. The order rotated for each task. Timing includes the pipe transfer and reply, excludes client serialization and overlaps the earlier benchmark. The two allocator profiles ran in separate blocks. Compact uses `MallocSpaceEfficient=1`, the default for the source Python client and Node launcher on macOS when unset. The two launchers can run different executables. The table uses the binary hashes below. Direct native launches inherit their environment. The preference is neither a hard limit nor a measurement of live JavaScript memory.

A second check used the Python client’s own transport with no manual allocator override. **One worker handled 1,800 consecutive requests**, taking the same 600 queries through three captures without restarting. It matched 1,797 visible answers, explicitly reported three missing selectors and peaked at 17.23 MiB. Median request time was 3.23 ms. This is offline static content. Real script-heavy pages can use substantially more memory.



### Hydrogen · ten fresh processes per page per mode

| Page | JS checks | JS ms | Document ms | Chromium ms | JS MiB | Document MiB | Chromium MiB | Anchors | Unique URLs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Home](https://hydrogen.shop/) | 10/10 | 1905 | 166 | 488 | 47.93 | 17.84 | 323.26 | 34 | 28 |
| [Products](https://hydrogen.shop/products) | 10/10 | 1847 | 161 | 378 | 47.45 | 17.79 | 313.10 | 30 | 26 |
| [Snowboard](https://hydrogen.shop/products/v2-snowboard) | 10/10 | 1770 | 191 | 422 | 49.11 | 18.31 | 324.87 | 41 | 35 |
| [Privacy policy](https://hydrogen.shop/policies/privacy-policy) | 10/10 | 2050 | 167 | 413 | 47.86 | 18.02 | 306.47 | 28 | 22 |

Crimson ran native JavaScript with explicit Shopify CDN module and stylesheet grants. It checked that the Remix router was initialized on the requested path and compared title, first heading, body, main content and all resolved link destinations including duplicates. Applicable checks included both prices and the full privacy policy. The product showed **$500** with **$649.95** crossed out. All ten live privacy policy comparisons matched. The homepage had **27** distinct destinations after removing fragments. Script-free document mode matched body, main text and links in all 40 pairs. Chromium used Playwright with JavaScript enabled. Times include startup, network and queries. The JS block ran separately. RSS after the read differs from peak physical footprint. Chromium process-tree sums can count shared memory twice.

Across all four pages, median cold time was **1,848 ms** with Crimson JavaScript, **170 ms** with scripts disabled and **426 ms** with Playwright. Median RSS after the read was 48.2, 18.0 and 314.0 MiB respectively. The trials measured time to the specified read, without a common full-hydration milestone.

An earlier module loader completed 18/40 attempts and rejected 22 at its own request ceiling. GET requests now wait for a slot within the same 16-per-second limit. Longer timer processing on retained pages still exposed React DOM mismatches. An initialized router cannot establish that controls have working event handlers. The earlier 158 cm, $600 cart check used a separately authorized HTML form. This run made no cart changes. Crimson did not delegate any page to another browser.

### What session copies can do

Over five trials on a small synthetic signed-in page, the median time to create 50 live copies was **23.78 ms**. With eight client threads the median for 50 reads and 99 independent clicks was **11.08 ms**. The parent and all children together measured 56.55 MiB of summed physical footprint after branching and 86.20 MiB after editing. These samples can count shared memory more than once. They describe a tiny counter fixture. Each trial made two GETs in total including bootstrap and replay.

Each child uses an offline copy of the local state. It cannot perform server writes. Branching requires explicit trust and has no OS sandbox. The redacted trace omits inputs and the private replay depends on the open session.

### CPU per browser with 20 concurrent React sessions

| Measurement | Prior candidate | Current candidate | Change |
| --- | ---: | ---: | ---: |
| Edit · % of one core | 29.718 | 29.944 | +0.225 |
| Load · % of one core | 31.692 | 32.875 | +1.183 |
| Edit · CPU ms | 4.044 | 4.078 | +0.034 |
| Load · CPU ms | 30.302 | 28.031 | -2.271 |
| Mean edit · CPU ms | 4.057 | 4.077 | +0.021 |
| Mean load · CPU ms | 30.487 | 28.103 | -2.384 |

Each build ran 18 rounds and 2,880 checked edits. Utilization is process CPU time divided by batch elapsed time and 20 processes. The first two changes are percentage points. The targets are 18% editing and 20% loading.

### Latency and physical memory

| Measurement | Prior candidate | Current candidate | Change |
| --- | ---: | ---: | ---: |
| Median edit · ms | 8.228 | 7.996 | -0.232 |
| p95 edit · ms | 14.337 | 14.917 | +0.580 |
| Loaded · MiB | 15.067 | 14.838 | -0.230 |
| Median lifetime peak · MiB | 17.766 | 17.594 | -0.172 |
| p95 lifetime peak · MiB | 18.829 | 18.610 | -0.219 |
| Maximum lifetime peak · MiB | 19.797 | 19.610 | -0.188 |

The extended series checked 3,840 edits per build over 24 alternating pairs. 480/480 candidate processes stayed strictly below 20 MiB of lifetime physical footprint. Each edit includes fill, Enter and read-back. The target is under 10 ms at p95.

### Warm extraction · 729 tasks, three rounds

| Measurement | Prior candidate | Current candidate | Change |
| --- | ---: | ---: | ---: |
| Correct reads/s | 196.451 | 212.006 | +15.555 |
| Median · ms | 3.454 | 3.252 | -0.202 |
| p95 · ms | 15.240 | 13.744 | -1.495 |
| Sampled RSS · MiB | 19.391 | 20.406 | +1.016 |

All 2,187 warm trials per executable agreed on the answer digest. On 72 additional jQuery trials per engine, Crimson had a median of 37.51 ms and Blood Browser 89.76 ms. Crimson won 72/72 individual pairs and 12/12 task medians.

### Release checks

The local packaging command rejected this binary. No performance thresholds were relaxed. All 1,575 Blood tests passed with runtime scrubbing enabled. Lint reported zero findings.

- `edit_cpu_pct 29.9439 must be <= 18`
- `load_cpu_pct 32.8748 must be <= 20`
- `edit_cpu_ms 4.07811 must be <= 1.8`
- `mean_edit_cpu_ms 4.07747 must be <= 1.8`
- `edit_p95_ms 14.917 must be < 10`
- `warm_rss_mib regressed from 19.3906 to 20.4062`
- `edit_cpu_ms regressed from 4.04388 to 4.07811`
- `mean_edit_cpu_ms regressed from 4.05651 to 4.07747`
- `edit_p95_ms regressed from 14.337 to 14.917`

The locally tested macOS arm64 executable contains **7,232,241 bytes**. The previous candidate contained 7,199,201 bytes. This source build uses commit `149494f`, Blood 0.0.25, optimization level 3 and full LTO. The executable reports the preview version. Identify it by its hash.

Current SHA-256 `5bfe4d6b464a383404e24b18d63f92c10c2afd3a39f4692c47f1506d16f01df4`

Baseline SHA-256 `a4aff9a775cd992bd0b6838137d5a672189b61ed990dd93ae89a883cc9cd6862`

---

## Agent actions and visible text · 30 December 2026 · unreleased

**Crimson scored 976/1,000 and Blood Browser 0.1.12 scored 924/1,000.** The explicit CSS text mode fixed all 72 known discrepancies. Crimson completed the Hydrogen cart flow using the storefront’s own HTML form. Its live JavaScript mode still failed on a module import. **The release gate blocked packaging.**

[Current ledger](proof-results.csv) · [Page API](AGENT-READS.md) · [Branching](SESSIONS.md) · [Release rules](RELEASE-GATE.md)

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
