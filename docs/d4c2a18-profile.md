# Crimson Agent resource measurements

**[d4c2a18](https://github.com/nyfeblade/crimson-agent/tree/d4c2a185601e300cabaff5125b5026971eb6e6fe) compared with [e46fceb](https://github.com/nyfeblade/crimson-agent/tree/e46fceb756e917913f336cee7020ed20537bdd8c) · January 1, 2027**

The engine now reuses temporary instruction storage across sibling functions. It keeps each completed function's own instruction list. It also interns commonly used property and binding names once per virtual machine, caches the name ID for each function and reserves room for implicit arguments and receiver slots. Each closure still gets a separate object and captures its own environment.

The first prototype waited until the first **call** to optimize a function. In 48 exploratory pairs, median load CPU fell from 21.134 to 18.297 ms but first-edit CPU rose from 2.655 to 2.996 ms. We dropped that design. The candidate prepares a function when its **closure is created**, before the first call. These exploratory builds lacked profile guidance and are excluded from release comparisons.

## How much work was deferred?

In optimized scripts of at least 128 chunks, Crimson parses all function bodies and emits initial bytecode up front. The script entry point is linked immediately. Nested functions defer their optimization pass and stack-frame linking. Parsing every body up front preserves early syntax errors. The candidate still pays the initial cost of generating bytecode for unused functions.

| React TodoMVC | Ready | After one edit | After eight edits |
| --- | ---: | ---: | ---: |
| Chunks | 1,621 | 1,621 | 1,621 |
| Not yet linked | 569 | 555 | 555 |
| Executed | 361 | 481 | 488 |
| Instructions awaiting optimization | 34,532 | 34,401 | 34,401 |
| Instruction capacity | 119,847 | 119,847 | 119,847 |

After eight edits the two builds reserved different amounts of instruction storage. Capacity fell from 150,000 to 119,847 (-20.10%). These counts measure slots. The unoptimized bodies still occupy 34,401 instructions, so deferring their optimization leaves part of the memory cost in place. A separate diagnostic build counted [nine local applications twice](d4c2a18-inventory.csv). Only the uninstrumented, profile-guided binaries supply the release timings.

## CPU and latency

| 20 concurrent browsers | e46fceb | d4c2a18 | Change |
| --- | ---: | ---: | ---: |
| Mean load CPU, ms | 20.329 | 18.476 | -9.11% |
| Mean edit CPU, ms | 2.947 | 2.956 | +0.32% |
| Median edit CPU, ms | 2.938 | 2.960 | +0.74% |
| Median edit latency, ms | 7.494 | 7.231 | -3.52% |
| p95 edit latency, ms | 13.532 | 13.132 | -2.96% |
| Highest fresh peak, MiB | 16.704 | 15.797 | -5.43% |

The [release check](d4c2a18-gate.json) uses 18 rounds per build for CPU and a separate 24 paired rounds for latency and fresh process memory. Each browser completed eight ordered edits per round. CPU is user plus kernel time for the browser process. The driver and loopback server are excluded. The machine was on battery with Low Power Mode enabled. Compare the two builds within this run.

### Per-action CPU in milliseconds

| Metric | e46fceb | d4c2a18 | Change |
| --- | ---: | ---: | ---: |
| Fill | 0.361 | 0.351 | -2.88% |
| Enter | 2.470 | 2.435 | -1.39% |
| Read back | 0.038 | 0.038 | -0.11% |
| First Enter | 3.324 | 3.282 | -1.24% |
| Enter on edits 2–8 | 2.348 | 2.314 | -1.42% |

The [separate action trace](d4c2a18-actions.csv) covers 12 alternating pairs, 20 workers and 1,920 verified edits per build. Enter made up 86.2% of the candidate’s edit CPU. This trace includes the first interaction and excludes initial page load.

At this trace's fill and read costs, the 1.8 ms budget leaves **1.411 ms for Enter**. It would need to use 42.1% less CPU. Enter's small improvement in the trace did not carry through to the full-edit release check. The latter measures whole batches separately and includes browser work between requests.

Across the 18 CPU rounds each worker used an average of 43.904 ms for load plus eight edits on e46fceb and 42.127 ms on d4c2a18, excluding startup. The savings came from loading. The median time for the group to finish its 160 edits went from 75.647 to 79.915 ms in those rounds. A longer batch can reduce the reported share of one core without reducing work per edit.

## Memory over repeated sessions

Each run kept the same 20 native MCP processes alive. Each cycle loaded the local React application, filled and pressed Enter eight times, read back the entire ordered list after each edit, then reset the document. The first comparison overlapped build and integration work. The repeat reversed build order after the timed runs. All four runs completed 6,400 verified edits each. All four runs are in the [cycle ledger](d4c2a18-reuse.csv).

| Build and cycle | Median MiB | Median RSS MiB | Group MiB | Highest peak MiB | Workers ≥20 MiB peak |
| --- | ---: | ---: | ---: | ---: | ---: |
| e46fceb, cycle 1 | 15.03 | 19.75 | 300.93 | 16.88 | 0 |
| d4c2a18, cycle 1 | 14.29 | 18.93 | 286.66 | 15.61 | 0 |
| e46fceb, cycle 2 | 19.15 | 23.88 | 383.04 | 21.63 | 5 |
| d4c2a18, cycle 2 | 18.18 | 22.83 | 367.29 | 20.02 | 1 |
| e46fceb, cycle 5 | 23.69 | 28.42 | 461.57 | 25.09 | 19 |
| d4c2a18, cycle 5 | 21.46 | 26.09 | 428.51 | 26.77 | 16 |
| e46fceb, cycle 20 | 27.30 | 32.03 | 542.46 | 29.06 | 20 |
| d4c2a18, cycle 20 | 26.10 | 30.74 | 522.98 | 28.23 | 20 |
| e46fceb, cycle 40 | 28.77 | 33.49 | 576.15 | 30.64 | 20 |
| d4c2a18, cycle 40 | 27.97 | 32.61 | 556.98 | 28.98 | 20 |

The table shows the isolated repeat immediately after each cycle's last read. The group column sums macOS physical footprints. RSS includes shared resident pages. Peaks include earlier phases. Including the last reset, maximum lifetime footprint was 30.64 MiB for e46fceb and 28.98 MiB for d4c2a18. In the first comparison those maxima were 31.06 and 33.06 MiB. The [new packaging check](RELEASE-GATE.md#repeated-worker-use) requires every peak to stay below 20 MiB. It runs separately from the recorded score checker.

## Cost of restarting a worker

| Candidate policy | CPU ms per session | Wall ms per session | Final MiB | Final RSS MiB | Peak MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reuse native process | 30.888 | 33.310 | 24.985 | 29.625 | 24.985 |
| Reuse with launcher preference | 34.302 | 36.820 | 2.750 | 19.914 | 7.391 |
| Restart after reset | 36.493 | 41.882 | 13.563 | 18.211 | 17.180 |

Each cell is the median of [six blocks](d4c2a18-policies.csv) of 40 independent local sessions in balanced order, with one browser at a time. CPU includes process creation and exit using child process accounting. Elapsed time includes the client. Final memory is measured after the last read. Peak is the highest lifetime footprint observed through reset within each block. The launcher preference sets `MallocSpaceEfficient=1` as the macOS Python and Node wrappers do. A smaller physical footprint need not imply equally low RSS. Native release measurements clear this preference. Restarting discards process state, so this experiment applies only to independent sessions. No automatic restart was added.

The isolated repeat showed lower peak memory with the candidate. The earlier comparison showed the reverse, and **both builds missed the target in every run**. The [earlier heap measurements](e46fceb-resources.md) point to allocator retention after reset. The new results do not establish a single cause.

## Correctness

An offline comparison wrapped 44 expressions in bundles large enough to exercise delayed linking. Both builds matched Node on all 15,884 expression and input combinations, including mixed types and exceptions.

All 1,781 Blood tests passed with scrubbing enabled. Lint reported zero findings. The builds returned the same 95 keyboard replies, and all ten local TodoMVC implementations completed eight verified commit actions each. New tests cover unused syntax errors, delayed nested functions, closure identity, arguments, receivers and direct eval.

Both builds agreed on 1,000 same-input tasks. The candidate matched Chromium on 598 of 600 DOM checks on its actual public response bodies. The [scored comparison](d4c2a18-results.csv) accepts a match to either saved reference. The [benchmark report](benchmarks.md#january-1-2027--crimson-agent-d4c2a18) lists every release failure.
