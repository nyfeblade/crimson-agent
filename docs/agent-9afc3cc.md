# January 2, 2027 · Crimson Agent 9afc3cc

**Crimson 952/1,000 · Blood Browser 902/1,000 · Package gate blocked.** [Task ledger](9afc3cc-results.csv) · [Candidate 9afc3cc](https://github.com/nyfeblade/crimson-agent/commit/9afc3cc3f11a8a77c9d7cc6a628600ee305a46f8) · [Control 4347627](https://github.com/nyfeblade/crimson-agent/commit/4347627e2b6c947c690db919e93d6edb6603314a) · [Release rules](RELEASE-GATE.md)

Measured on Apple M1 Pro, macOS 27.2.1, with Blood Browser 0.1.12, Playwright 1.66.1 and Chromium 161.0.8219.4. The candidate is 7,978,342 bytes. The laptop reported battery power and Low Power Mode during the capture run. Use paired comparisons within this run for performance. The sessions use disposable local identities. The tests exclude agent inference and real accounts.

## What a default read returned

On these requests, the previous source build used DOM text by default. The candidate applies the available CSS to text, row values and link labels without asking the caller to opt in. Request raw DOM text in JSONL or MCP with `"visible":false`. For CLI legacy reads use `--dom`. The installer still ships the earlier preview.

**952/1,000 visible-text matches against 900/1,000 for Blood Browser.** All 900 Blood Browser matches were also Crimson matches. For the 52 other matches only Crimson returned the visible reference. Both missed 48, spanning 43 public URLs on 17 hosts. Homebrew accounted for 15. The 400 local tasks include application and session checks.

On 45 misses, Chromium agreed with Crimson when given the exact response Crimson received. For the other three the selector was absent on GOV.UK, English Wikipedia and Japanese Wikipedia. This shows how the current documents differ from the stored answers. It cannot identify why a server returned different content. No score was adjusted. Each product made independent HTTPS requests.

## Head-to-head benchmark

The frozen suite has 600 public HTTPS reads without scripts across 378 URLs on 61 hosts, 300 local application workflows and 100 local authenticated sessions. It accepts either complete normalized reference. Sessions also require the expected server-side sequence. These recurring development examples cannot establish accuracy on unseen sites.

| Workload | Crimson | Blood Browser | Both | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| HTTPS | 552/600 | 502/600 | 502 | 150.24 / 351.51 | 563.95 / 838.83 |
| Local apps | 300/300 | 300/300 | 300 | 29.09 / 129.32 | 118.71 / 221.95 |
| Local sessions | 100/100 | 100/100 | 100 | 4.33 / 7.36 | 14.06 / 97.05 |
| Saved HTML, separate | 600/600 | 560/600 | 560 | 10.62 / 23.06 | 15.45 / 41.18 |

Crimson finished first on 899/902 shared passes. Blood Browser finished first on 3. Timings are median / p95 among shared passes. Cold HTTPS includes startup, transfer, source serialization for offline checks and exit. The local clock runs from after MCP initialization through the final read. Verification follows. Saved HTML is unscored.

| Reference | Crimson | Blood Browser |
| --- | ---: | ---: |
| Either complete answer | 952/1,000 | 902/1,000 |
| DOM | 800/1,000 | 761/1,000 |
| Visible text | 952/1,000 | 900/1,000 |

On the 600 actual responses, 526 matched Chromium’s DOM, another 71 matched only its visible answer and three had no target. All original scores stand. Independent transfers succeeded on 378/378 URLs with median / p95 of 117.78 / 430.05 ms. On identical transferred HTML, the candidate agreed with the control on 529/600 answers. It agreed with the archived control on 316/400 local workflows.

## Visible text on identical inputs

[Visible replay](9afc3cc-visible.csv) · [Guarded replay](9afc3cc-strict.csv) · [Current response replay](9afc3cc-responses.csv) · [Gate details](9afc3cc-gate.json)

The three builds ran the same suite again using default reads, scored against Chromium’s normalized visible text only. Both products received the same 378 saved documents over loopback for the 600 read tasks. The 400 local workflows ran with independent app and session state. Neither Crimson build received a visibility flag. Blood Browser used its normal extraction and MCP operations. Scripts and external resources were disabled for the saved web pages. Neither replay measures live site latency.

| Workload | Previous Crimson | Crimson | Blood Browser | Both matched | Crimson ms | Blood Browser ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Saved pages | 528/600 | 600/600 | 558/600 | 558 | 8.18 | 12.03 |
| Local apps | 216/300 | 300/300 | 300/300 | 300 | 23.50 | 91.20 |
| Local sessions | 100/100 | 100/100 | 100/100 | 100 | 3.31 | 10.21 |
| Total | 844/1,000 | 1,000/1,000 | 958/1,000 | 958 | 9.63 | 16.92 |

Median elapsed times use shared successes. The previous Crimson control here was 4347627. Crimson won 950/958 timing pairs. 595 of the 1,000 Crimson responses carried a stylesheet warning. No response indicated pending timers. With `requireSettled: true` added in a separate run, all 401 returned answers matched, and 599 were withheld. The browser withheld 478 answers because stylesheets were unavailable and 121 because the target was hidden.

A second test used the HTML that Crimson received during the public run. Both engines replayed the same bytes. Chromium supplied a fresh visible answer for 597/600 requests. Crimson at its default setting matched **597/600**. Blood Browser matched **555/600**. Missing captures and absent references remain in the denominator. 595 Crimson replies warned about unavailable styles. The same-body comparison isolates extraction from differing HTTP responses. It does not establish that the fully hydrated site showed those answers.

The separate [CSS projection test](../tests/visible_text.cjs) compared 121 synthetic pages with offline Chromium. The new build returned 118 correct, 0 wrong, and 3 explicit refusals. The previous rendering build returned 118 correct, 0 wrong and 3 refusals on the same set.

## Reused React workers

Each build ran 20 independent local workers over 40 cycles with eight edits per cycle. The physical footprint and RSS readings below come from macOS. The 20 MiB limit applies to individual peak footprint.

| Build | Verified edits | Largest footprint MiB | Workers reaching 20 MiB | Final median footprint MiB | Final median RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4347627 | 6,400 | 33.03 | 20/20 | 29.92 | 34.85 |
| 9afc3cc | 6,400 | 32.13 | 20/20 | 29.58 | 34.79 |

The current build exceeded the 20 MiB target on every worker after reuse. Median physical footprint rose from 14.52 MiB after the first eight edits to 29.58 MiB after cycle 40. This is a different workload from the single-cycle maximum below.

## Time and memory on matching visible results

These are paired medians. The first two columns compare previous and current Crimson when both matched the visible reference. The final two columns compare current Crimson with Blood Browser on their own shared passes. RSS is a process-tree sample where available.

| Set | Previous ms | Current ms | Current RSS MiB | Blood Browser RSS MiB |
| --- | ---: | ---: | ---: | ---: |
| web | 8.166 | 8.050 | — | — |
| spa | 22.646 | 22.451 | 15.062 | 208.758 |
| auth | 3.426 | 3.315 | 5.945 | 25.281 |
| all | 8.668 | 8.779 | 11.914 | 206.633 |

The all-tasks RSS figure uses only local tasks that reported RSS. HTTPS rows have no process-tree sample.

## Warm reads with and without CSS

[All timings and matches](9afc3cc-warm.csv) cover 729 saved tasks on 170 pages, three times per build in each mode. The default run included a third control to alternate order. The DOM run used that same design with explicit `"visible":false`. Accuracy requires a matching digest in all three rounds. Latency takes the middle trial for each task, then the median and nearest-rank p95 across all tasks including misses. Attempts per second divides all 2,187 operations by their total timed duration. RSS was sampled 90 times per build per mode.

| Read mode | Visible / 729 | DOM / 729 | Median ms | p95 ms | Median RSS MiB | Highest sampled MiB | Attempts/s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default · 4347627 | 641 | 729 | 2.92 | 10.97 | 17.28 | 23.80 | 243.01 |
| Default · 9afc3cc | 729 | 641 | 3.05 | 11.49 | 17.91 | 24.42 | 235.53 |
| DOM · 4347627 | 641 | 729 | 3.02 | 10.83 | 17.27 | 23.80 | 241.68 |
| DOM · 9afc3cc | 641 | 729 | 2.85 | 10.30 | 17.27 | 23.80 | 255.18 |

Each warm operation includes a page load and extraction over loopback. On the default runs, correct visible answers per second increased from 213.67 to 235.53 even as attempted reads per second fell. The frozen DOM and visible references differ on 88 tasks. The unchanged control check requires all three builds to return the DOM digest. We recorded the control failure and ran the release gate directly, keeping that failure in the decision. The table above independently scores both references. The gate has no accepted default warm timing when the answers differ.

In a second DOM-only comparison with just two builds, 4347627 matched 729/729 at 3.064 ms and 9afc3cc matched 729/729 at 2.849 ms. Both figures are medians over DOM matches.

## Enter and React performance

The CPU comparison used 18 rounds of 20 local React browsers per build, with eight fill, Enter and read operations per browser. A separate 24-pair comparison verified each resulting ordered list. The warm test used 729 saved tasks in three rotated rounds. All builds used the same allocator settings within each comparison.

| Measurement | 4347627 | 9afc3cc |
| --- | ---: | ---: |
| Median CPU ms per edit | 2.822 | 3.318 |
| Mean CPU ms per edit | 2.852 | 3.334 |
| Editing, % of one core | 26.427 | 26.662 |
| Loading, % of one core | 26.769 | 28.296 |
| Median edit latency, ms | 6.874 | 7.316 |
| p95 edit latency, ms | 12.026 | 22.502 |
| Median batch load, ms | 60.438 | 58.775 |
| Largest individual React footprint, MiB | 15.969 | 15.954 |

On a separate 72-run jQuery control, Crimson completed 72/72 workflows correctly and won 72/72 timing pairs. Median / p95 elapsed times were 38.59 / 146.58 ms versus 91.65 / 207.31 ms for Blood Browser.

## Does CSS explain the edit cost?

On a single React browser over 96 edits, the Fill, Enter and Extract calls used 10.1%, 80.5% and 9.4% of measured interaction CPU time respectively. The Enter call includes JavaScript event handlers and their effects.

A [four-way local control](9afc3cc-edit-cost.csv) alternated builds and changed only the final extraction policy for each build. Every group used six batches of 20 processes with eight edits per process. All 3,840 edits required exactly the expected ordered list. This is a separate timing run. Default and explicit settings can differ in request overhead.

| Build and extraction | Verified | Median CPU ms/edit | Mean CPU ms/edit | Median batch ms |
| --- | ---: | ---: | ---: | ---: |
| 4347627 default (DOM) | 960 | 2.877 | 2.908 | 76.77 |
| 4347627 explicit visible | 960 | 3.420 | 3.436 | 97.16 |
| 9afc3cc explicit DOM | 960 | 2.809 | 2.856 | 74.74 |
| 9afc3cc default (visible) | 960 | 3.242 | 3.264 | 96.77 |

On this build, changing only the final extract call from DOM to default raised median CPU time per edit by 0.43 ms. Comparing the same visible read on both builds, CPU time fell from 3.420 to 3.242 ms. The 1.8 ms target remains unmet.

## Synthetic price checks

These 100 documents combine stale siblings and timed updates. BASE and CB use explicit CSS reads on the previous and current builds, WAIT adds the ready selector, and CB_TARGETED waits for the marked field and reads it directly. Only the last two know the application’s ready marker. A signal means an agent still needs to confirm the result.

| Run | Matches | Signalled | Refused | Silent misses |
| --- | ---: | ---: | ---: | ---: |
| BASE | 80 | 20 | 0 | 0 |
| CB | 80 | 20 | 0 | 0 |
| WAIT | 100 | 0 | 0 | 0 |
| CB_TARGETED | 100 | 0 | 0 | 0 |

## Hydrogen storefront

Crimson matched 40/40 first attempts on four live public routes. Of those matches, 40 carried a pending-work signal. We checked initialization, route, normalized text, headings, title, link destinations and applicable price or policy fields. No cart changes or purchases were attempted.

| Route | Matches | Crimson cold ms | Chromium cold ms | Crimson RSS MiB | Chromium RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home | 10/10 | 1,555.70 | 522.43 | 48.05 | 311.88 |
| Products | 10/10 | 1,533.68 | 452.10 | 46.90 | 312.02 |
| Snowboard | 10/10 | 1,569.08 | 478.87 | 49.17 | 313.96 |
| Privacy policy | 10/10 | 1,481.14 | 451.46 | 47.97 | 299.91 |

Times and RSS are medians over usable responses. RSS snapshots cover the browser process tree after the read. Across the 40 Crimson snapshots, 40 fell below 64 MiB, with the largest at 53.31 MiB. Snapshots cannot establish the maximum during execution. Chromium used DOMContentLoaded. Crimson checked application initialization and the requested route.

## Offline JavaScript memory and speed

A separate loopback server replayed three saved captures of each of the four routes with local modules. Each capture ran twice per build with reversed order. All 24 pairs returned identical field values and sorted destinations. All 24 comparisons failed the stricter requirement that warning lists also match. The previous build warned once on extraction. The new default added the same stylesheet warning on the subsequent links read. No pair was warning-free. External styles were unavailable in this local replay. The live Chromium check above supplies the external reference.

| Browser | Returned | CSS warnings | Pending | Peak RSS below 64 MiB | Highest RSS MiB | CPU ms | Cold ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4347627 | 24/24 | 24 | 24 | 24/24 | 35.38 | — / — | — / — |
| 9afc3cc | 24/24 | 24 | 24 | 24/24 | 36.45 | — / — | — / — |

RSS is the high-water mark from macOS wait4 at process exit. Median / p95 CPU includes browser startup and teardown. Cold elapsed time runs from process creation through reading links. The timing filter requires identical outputs and warning lists. No pairs qualified, so those cells are blank. These local replays omit public DNS, TLS and network delays.

## Release decision

The unchanged package gate recorded 18 failed checks. The first three require legacy DOM agreement for saved, live or warm reads. The remaining 15 cover CPU, latency and memory. The control verifier also stopped on a warm DOM mismatch. The affected checks remain blocking. The live memory target is tracked separately.

- `accuracy: saved DOM regression`
- `live: b5e321bf9378-table1 live answer differs on identical HTML`
- `steady: steady answer mismatch`
- `edit_cpu_pct 26.6624 must be <= 18`
- `load_cpu_pct 28.2956 must be <= 20`
- `edit_cpu_ms 3.31772 must be <= 1.8`
- `mean_edit_cpu_ms 3.33387 must be <= 1.8`
- `edit_p95_ms 22.502 must be < 10`
- `edit_cpu_ms regressed from 2.82174 to 3.31772`
- `mean_edit_cpu_ms regressed from 2.85168 to 3.33387`
- `cpu_batch_edit_ms regressed from 85.272 to 99.262`
- `edit_p50_ms regressed from 6.874 to 7.3155`
- `edit_p95_ms regressed from 12.026 to 22.502`
- `batch_edit_ms regressed from 66.4095 to 82.85`
- `loaded_mib regressed from 12.9496 to 12.9735`
- `sampled_peak_mib regressed from 14.2848 to 14.418`
- `peak_p50_mib regressed from 14.2192 to 14.3285`
- `peak_p95_mib regressed from 15.2817 to 15.3598`

- Candidate SHA-256 `854dea85b8ec4ffb7969dae532ece816cb4eef14f37330f4708048f30a3bf4ac`
- Control SHA-256 `279ffc5617388b9e87d39332c461ec420ed97d515005857e71655b01bd59675f`
- Blood Browser SHA-256 `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84`

## Follow-up experiment

We kept 9afc3cc. A local build tried borrowing class tokens and inline styles, reusing base URLs, skipping pseudo-elements without matching content declarations, replacing input values in one write and asking macOS to reclaim unused allocator pages after a live reset. The changes were tested together. We cannot attribute a difference to one change.

These tests used separate runs on the same laptop. Compare the columns within this table. We rotated the builds for warm reads, edit batches and command tests. The reuse test ran 9afc3cc first. Both verified 6,400 edits, and all 20 workers exceeded 20 MiB on both builds.

| Measurement | 9afc3cc | Experiment |
| --- | ---: | ---: |
| Warm median ms | 3.712 | 3.614 |
| Warm p95 ms | 12.916 | 13.285 |
| Median warm RSS MiB | 17.969 | 17.953 |
| Median CLI text ms | 9.920 | 9.404 |
| Median CLI live text ms | 16.067 | 15.769 |
| Median PNG ms | 131.780 | 135.135 |
| Median PNG peak RSS MiB | 36.375 | 36.102 |
| Median CPU ms per React edit | 3.486 | 3.508 |
| Mean CPU ms per React edit | 3.543 | 3.511 |
| Peak footprint over 40 cycles MiB | 29.33 | 31.23 |

All 729 warm reads matched the visible reference in each of three rounds. Across five rounds per page, 70 PNGs and 140 text outputs matched byte for byte. Both builds passed 1,920 React edits in the CPU comparison. Faster median text reads came with slower p95 warm reads, slower PNG capture and a higher worker peak. This experiment did not enter the 1,000-task score or release decision.

Local experiment SHA-256 `fb3c1a80a47115dbbe6a5dd745ed71282155998ded1bef53f79e94ff5c940757`.
