# Crimson Agent benchmark results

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
