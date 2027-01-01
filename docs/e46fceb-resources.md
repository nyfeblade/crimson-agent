# Where Crimson Agent spends CPU and memory

**January 1, 2027 · [e46fceb](https://github.com/nyfeblade/crimson-agent/tree/e46fceb756e917913f336cee7020ed20537bdd8c) vs [c21d47f](https://github.com/nyfeblade/crimson-agent/tree/c21d47fae30f1106b23f80e1fefc0f4312655b25)**

The React workload has three distinct costs. Preparing JavaScript accounts for most of the samples during page load. During edits, running the page's event handler dominates. After repeated resets, the process retains much more physical memory than the blocks still allocated on its heap.

The most urgent finding is **28.66 MiB per worker at the median after 40 cycles**. The [release benchmark](benchmarks.md#january-1-2027--crimson-agent-e46fceb) measures fresh processes through eight edits. Its sub-20 MiB result does not hold for repeatedly reused workers. Release rules and shipping code are unchanged.

## CPU per edit

We ran the React TodoMVC release fixture locally with one and 20 browsers on an Apple M1 Pro with Blood 0.0.25, runtime scrubbing on, battery power and Low Power Mode enabled. The earlier release comparison ran on AC power. Each RAM figure uses MiB and describes a process footprint unless stated otherwise. These are separate diagnostic measurements. The two binaries alternated order across 12 rounds at each concurrency. Each fresh worker filled an input, pressed Enter and read the entire ordered list eight times. **All 4,032 edits across both builds matched.**

| Mean worker process CPU | Previous, 20 workers | Candidate, 20 workers | Candidate, 1 worker |
| --- | ---: | ---: | ---: |
| Open the local React document | 21.306 ms | 21.143 ms | 20.397 ms |
| Wait for the input | 0.046 ms | 0.042 ms | 0.042 ms |
| Fill | 0.340 ms | 0.349 ms | 0.272 ms |
| Enter | 2.529 ms | 2.475 ms | 2.147 ms |
| Read ordered labels | 0.040 ms | 0.041 ms | 0.039 ms |
| **Complete edit** | **2.910 ms** | **2.865 ms** | **2.458 ms** |

[Process measurements by action](e46fceb-resources/action-summary.csv) · [Batch timings and CPU](e46fceb-resources/paired-batches.csv)

Enter consumed **86.4%** of edit CPU. Its 2.475 ms included 2.379 ms of user CPU and 0.097 ms of kernel CPU, rounded separately. The mean round trip took 6.229 ms. Elapsed time includes client work, IPC and scheduling. The process CPU measure excludes the client, loopback server and any model inference.

The [first Enter](e46fceb-resources/enter-by-edit.csv) in each fresh candidate worker averaged 2.892 ms of CPU at 20 workers. Edits two through eight averaged 2.416 ms for Enter alone. Even if the first edit cost the same as the later ones, the complete edit would still be well above 1.8 ms.

This distinction changes how CPU percentages should be read. The candidate's median per-worker share of a core during editing was 71.38% alone and 21.21% per worker with 20 active. CPU time per edit **increased** under contention. The second number falls because the batch takes longer. In the roughly 500 ms quiet intervals after loading, the median measured worker CPU delta was zero. These pages had no background workload during the pause.

**CPU budget.** Reaching 1.8 ms from 2.865 ms requires saving about 1.065 ms per edit. With fill and read unchanged, Enter needs to fall to 1.410 ms, a 43.0% reduction. The original 46% stretch goal would leave about 1.727 ms for the whole edit in this run.

## Inside Enter

A separate diagnostic build measured the main thread's CPU clock at request boundaries. Across 800 verified Enter requests in one reused process, **98.95%** of measured request CPU was inside the page action. Target lookup cost 0.36%, settling 0.08% and the rest 0.61%. These boundaries include protocol decoding and response construction, excluding the outer pipe read and write. Removing the key name or combining API calls leaves most page work intact.

Two independent macOS stack profiles of a symbolized, profile-guided build (169 cycles, 1,352 verified edits) located the work inside [keyboard dispatch](https://github.com/nyfeblade/crimson-agent/blob/e46fceb756e917913f336cee7020ed20537bdd8c/pkg/engine/src/text_input.blood#L337). Each sample is assigned to one row.

| Enter handler | Samples | Share |
| --- | ---: | ---: |
| Interpreter loop with inlined helpers | 1,366 | 50.46% |
| Other JavaScript functions | 585 | 21.61% |
| Garbage collection | 278 | 10.27% |
| Applying mutations and updating layout | 248 | 9.16% |
| Runtime, standard library and OS | 222 | 8.20% |
| Other browser code | 8 | 0.30% |

[Thread CPU by stage](e46fceb-resources/thread-summary.csv) · [Stack groups and cross-checks](e46fceb-resources/stack-groups.csv) · [Function samples](e46fceb-resources/stack-samples.csv)

The [interpreter loop](https://github.com/nyfeblade/crimson-agent/blob/e46fceb756e917913f336cee7020ed20537bdd8c/pkg/js/src/vm.blood#L831) does substantially more than select the next opcode. Three additional source-line profiles without link-time optimization attributed 178 of 1,046 loop samples to loop bookkeeping and opcode selection, 172 to property and index operations, 89 to variables and 61 to calls and returns. Another 205 mapped to other loop code and 341 could not be assigned to a line. Compiler inlining changes these shares. They cannot be multiplied into the optimized build's timings. [Source-line summary](e46fceb-resources/loop-summary.csv)

In a separate run the garbage collector ran 11 times during eight edits. Nine occurred during Enter and two during fill. The first Enter triggered two. The collector recorded 8,407 additional reclaimed slots. These counts measure activity. The separate stack profiles estimate time spent in the collector. [Counters by action](e46fceb-resources/actions-inventory.csv)

**Scope matters.** A second React fixture showed a similar interpreter share of 49.67%. In jQuery the same category was only 14.51%, while runtime, standard library and OS functions accounted for 38.00%. Replicate any speedup across workloads before adopting it.

## Loading and compiled code

Of 3,150 samples taken inside the load function, **2,137 (67.84%)** were inside [compilation and linking](https://github.com/nyfeblade/crimson-agent/blob/e46fceb756e917913f336cee7020ed20537bdd8c/pkg/js/src/session.blood#L457), including 773 in tokenization. Script execution accounted for 457 more, other page creation for 77 and the remaining load path including local I/O for 479. These shares describe sampled stacks on a local fixture. Public network delays are outside the experiment.

| React code inventory | Ready | After edit 1 | After edit 2 | After edit 8 |
| --- | ---: | ---: | ---: | ---: |
| Compiled chunks | 1,621 | 1,621 | 1,621 | 1,621 |
| Chunks entered | 361 | 481 | 488 | 488 |
| Instructions in those chunks | 28,626 | 34,230 | 34,368 | 34,368 |
| Register sites installed | 348 | 575 | 788 | 939 |

The 1,133 chunks never entered contained 52,831 of 87,199 instructions, **60.6%**. Entry is inferred from the per-chunk cache [allocated on first execution](https://github.com/nyfeblade/crimson-agent/blob/e46fceb756e917913f336cee7020ed20537bdd8c/pkg/js/src/vm.blood#L816). An entered chunk can contain unexecuted branches. Actual savings would depend on how much work can be deferred safely. The inventory was repeated twice across nine TodoMVC implementations. [Full inventory](e46fceb-resources/inventory.csv)

## Why a reused worker crosses 20 MiB

Twenty original candidate processes stayed open for 40 cycles each. Every cycle loaded the same local application, verified eight additions and reset the document. All **6,400 edits** matched. These are physical footprints sampled after the last read in each cycle, before reset. The group sum excludes the server and driver.

| Cycle | Median worker | Largest worker | All 20 | Workers ≥20 MiB |
| --- | ---: | ---: | ---: | ---: |
| 1 | 14.80 MiB | 16.03 MiB | 297.29 MiB | 0 |
| 2 | 19.80 MiB | 21.67 MiB | 389.73 MiB | 10 |
| 5 | 22.73 MiB | 27.11 MiB | 461.16 MiB | 20 |
| 10 | 25.75 MiB | 27.73 MiB | 508.23 MiB | 20 |
| 20 | 27.69 MiB | 28.86 MiB | 549.51 MiB | 20 |
| 40 | 28.66 MiB | 30.34 MiB | 578.76 MiB | 20 |

[All 40 cycles](e46fceb-resources/cohort-summary.csv) · [Allocation sites](e46fceb-resources/allocation-sites.csv)

After the final reset the group still occupied 578.88 MiB. A separate [single-worker comparison](e46fceb-resources/retention-summary.csv) used four independent processes per build, each reused for 100 cycles. Median footprint after reset reached 26.48 MiB on the previous build and 25.83 MiB on the candidate. This behavior predates the register tier.

Two diagnostics help explain the difference.

- **Active page.** With allocation stack logging enabled on a separate symbolized build, 9,856,224 of 10,411,120 tracked allocated bytes after eight edits had a JavaScript function as their nearest Crimson caller. The largest sites were script compilation, string interning and instruction emission. Allocated bytes and resident physical memory measure different things.
- **Reset.** On [one original candidate process](e46fceb-resources/heap-snapshots.csv), macOS reported 217 allocated blocks totaling 103,424 bytes after resets 1, 11 and 40. Over the same snapshots, footprint rose from 16.8 to 22.0 to 29.8 MiB. By the last reset, the allocator reported about 25.8 MiB of dirty or swapped space beyond allocated blocks. This strongly implicates allocator retention and fragmentation. It cannot rule out other leaks.

A [four-pair diagnostic](e46fceb-resources/relief-summary.csv) tried requesting macOS allocator pressure relief after each reset. The median after cycle 60 was 25.77 MiB in both groups. The experiment stayed out of the engine.

## What to test next

1. **Edit CPU.** Measure short-lived JavaScript objects and call frames by allocation site, then test reusing storage only when it cannot escape or be observed by JavaScript. Track property lookups and GC work separately. Preserve getter, exception, event and microtask order.
2. **Load CPU.** Prototype deferred bytecode generation for unused function bodies while retaining full syntax validation and scope analysis. Charge compilation on the first interaction that triggers it. Compare load plus first edit as well as subsequent edits.
3. **Memory.** Measure right-sized compiler buffers and worker recycling at explicit session boundaries. Recycling an active worker can discard state. Include the restart cost and the 40-cycle test in any proposed release change.

## Measurement limits

The process results use the SHA-256-verified executables from the [earlier gate](e46fceb-gate.json). CPU includes user and system time converted from Darwin process accounting. The stack profiles used five-second runs at a requested 1 ms interval. Sampling captures waiting as well as execution. Stack shares estimate where the worker spent time. Exact CPU fractions require separate timers. Garbage collection and mutation handling take precedence over the leaf function in the Enter table. Each profile counted only its own synthetic worker.

The clock probe used a disposable Blood build with a macOS thread-clock bridge. Profile guidance reported one stale MCP function. The independent symbolized build used for the stack tables reported zero stale functions. The signal timer was off during clock measurements. A separate signal-based sampling trial disproportionately landed in the timing helper and was excluded. No release threshold, scored result or production executable changed.
