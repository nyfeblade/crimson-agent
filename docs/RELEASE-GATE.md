# Release gate

Run the check on a completed measurement bundle and the two exact executables used for it. Python 3.10+ and the standard library suffice. The checker neither launches a browser nor fetches a page.

```sh
make test-release-gate
make release-gate EVIDENCE=/path/to/run BASE=/path/to/reference CANDIDATE=/path/to/candidate
python3 scripts/release-gate.py /path/to/run --base /path/to/reference \
  --candidate /path/to/candidate --json > gate.json
```

Use the exit status as the packaging prerequisite. A complete pass exits 0. Missing, malformed, inconsistent or failing evidence blocks release. The JSON report includes raw metrics, live scores and independent failures. Compare unrounded measurements. There is no tolerance for a performance regression.

## Evidence contract

Set `EVIDENCE` to the run folder or its `evidence/` subfolder. Keep both directories below together.

- `benchmark/` supplies the original `web.json` and `results/` files. The gate pins the web, app, asset and answer manifests independently, verifies the files covered by the summary and checks the candidate hash against the environment record.
- `evidence/` supplies `cpu-{BASE,CB}-{1,2,3}.json`, `peak20.jsonl`, `steady.json`, `steady.jsonl`, `baseline.json`, `parity.json` and `wire.json`. Recompute these in a single paired campaign. The two hashes identify the reference and candidate even when version names coincide.

| Workload | Acceptance rule |
| --- | --- |
| 24 alternating React pairs | Each build must complete 3,840 edits across 480 independent sessions. All 26 calls and eight ordered final labels must be present per session. Both pooled median and nearest-rank p95 edit latency must be under 10 ms. Neither may regress. |
| Memory | Each process’s lifetime physical peak through the last edit must be under 20 MiB. Loaded and sampled group medians per browser and individual peak median, p95 and maximum cannot increase. |
| 18 CPU rounds per build | Compute CPU as total process milliseconds divided by wall milliseconds and 20 browsers. The median across rounds must be at most 18% of one core per browser for editing and 20% for loading. Both median and mean process cost must stay at or below 1.8 ms per edit. Neither cost statistic may rise for loading or editing. |
| Batch time | Median wall time cannot rise for either loading or all 160 edits in either paired test. This prevents lowering CPU percentages by padding waits. |
| Warm extraction | Three runs of all 729 pinned answers. No loss of correct reads per second. No increase in median or p95 of task medians or in median sampled RSS. |
| Accuracy | 600 exact saved DOM answers in each of three rounds, 300 app workflows and 100 verified synthetic sessions. Require identical outcomes, answer digests and sizes on the 600 same-input replays and 400 interactive comparisons. Review any intentional change separately. |

The 600 live answers have two checks. The report always counts frozen reference misses. The release check compares each live answer with the offline reference browser on the same captured HTML. Require at least 599 exact answers, matching the prior preview. The only permitted exception is one selector absent in both browsers. Missing captures, network failures and answer disagreements block the package. A changing public answer alone cannot block a build. An incomplete same-input control does block it. The gate checks evidence from a trusted measurement runner. It cannot authenticate who gathered the data or guarantee that a different workload will meet these limits.

## Repeated worker use

The score checker above validates the recorded run. Packaging also runs a separate macOS memory check on the staged executable. To run that check alone, use

```sh
make -s reuse-gate CANDIDATE=/path/to/crimson EVIDENCE=/path/to/run > reuse.json
```

The check serves five pinned React TodoMVC files from `cache/apps` on loopback. Set `REACT_ASSETS` to use another local directory. The script accepts file names from its `ASSETS` table or their SHA-256 digests and verifies the bytes before starting any worker. Missing or changed assets stop the check. The script does not download dependencies.

Twenty native MCP workers stay open through 40 cycles of loading the page, making eight edits and resetting. Each edit must return the complete ordered list. The check samples all processes after loading, editing and resetting. Its JSON records physical footprint, lifetime peak and resident size in bytes for each worker. It fails if **any lifetime physical peak reaches 20 MiB**, including during the final reset. RSS is reported separately. The test clears the launchers’ allocator preferences and sets runtime scrubbing. It never restarts a worker to reduce its measured peak.

## Packaging

`make package EVIDENCE=/path/to/run BASE=/path/to/reference CANDIDATE=/path/to/candidate` stages a private copy of the executable and validates it against the measurements. It then runs the repeated worker check and the unit and integration suites. Only a passing build produces a new `.build/release/crimson.tar.gz` and `SHA256SUMS`. Check the exit status before using those files. A previous successful archive may still exist after a blocked attempt.

The package target is local and publishes nothing. This measurement suite uses macOS physical memory and CPU accounting. Its results apply to the measured executable and machine only.
