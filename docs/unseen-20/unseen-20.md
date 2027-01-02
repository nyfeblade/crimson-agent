# Crimson Agent on 20 new sites

January 2, 2027 · [Crimson 9afc3cc](https://github.com/nyfeblade/crimson-agent/tree/9afc3cc3f11a8a77c9d7cc6a628600ee305a46f8) · blood-browser 0.1.12 · Chromium 161.0.8219.4

[All screenshot attempts](unseen-20.csv) · [All text attempts](unseen-20-text.csv) · [Site list](sites.json) · [Run settings and hashes](lock.json)

**Crimson used less memory on every comparable site. blood-browser rendered every comparable site closer to Chromium.** Crimson was faster at capturing 12 of 14 saved pages. It also returned the exact visible text faster on all eight pages where both engines matched. Full-page text accuracy favored blood-browser when asked to evaluate `document.body.innerText`.

The same Crimson executable previously passed the 1% image threshold on [14 familiar saved pages](https://github.com/nyfeblade/crimson-agent/blob/perf/visual-capture/docs/capture-default.md). It passed on **1 of 14 new saved pages**. The previous [1,000-task benchmark](https://github.com/nyfeblade/crimson-agent/blob/perf/visual-capture/docs/agent-9afc3cc.md) evaluated specific reads, app workflows and sessions. Those tasks have different success criteria from whole-page text and screenshots. This run did not repeat them.

## Screenshots

These are medians across sites where all three engines returned comparable frames, including partial output. Each live site contributed one visit per engine. Each saved site contributed the median of three fresh runs per engine. A lower mismatch percentage means fewer pixels differ from Chromium. Higher edge F1 and structural similarity (SSIM) mean a closer match.

| Input | Engine | Matched sites | Time to PNG | Peak RSS | Mismatch | Under 1% | Edge F1 | SSIM |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Live | Crimson | 13/20 | 2,681.1 ms | 62.5 MiB | 44.11% | 0/13 | 42.48% | 0.635 |
| Live | blood-browser | 13/20 | 2,178.2 ms | 406.1 MiB | 0.88% | 7/13 | 99.62% | 0.984 |
| Live | Chromium | 13/20 | 1,635.2 ms | 534.6 MiB | Reference | — | — | — |
| Saved | Crimson | 14/20 | 141.5 ms | 62.6 MiB | 12.89% | 1/14 | 55.43% | 0.742 |
| Saved | blood-browser | 14/20 | 218.6 ms | 283.1 MiB | 0.69% | 10/14 | 99.76% | 0.991 |
| Saved | Chromium | 14/20 | 501.2 ms | 437.4 MiB | Reference | — | — | — |

Crimson finished first against blood-browser on 8 of 13 live visits but had the higher overall median. Paired wins count sites, while each browser’s median measures the middle duration across the same 13 sites. Basecamp took 7.25 seconds in Crimson and 1.10 seconds in blood-browser. A fast partial frame can also hide a failure. On Tailscale, Crimson took just 190 ms to return a largely unstyled page.

### What came back

- **Crimson** wrote 15 live PNGs and marked all 15 partial. Eleven reported unavailable scripts and four reported script errors. Thirteen also reported unavailable images and five reported unavailable stylesheets. Four other visits returned HTTP 403 and NYC.gov stopped at a blocked redirect.
- **blood-browser** wrote 20 live PNGs. Letterboxd showed a verification screen. The other 19 showed site content on inspection, with no assumption of completeness. Fourteen PNGs had pending-request diagnostics, including Letterboxd.
- **Chromium** supplied 13 live references. Six HTTP 403 responses and the Godot timeout remain in the table. No blocked response, verification screen or absent reference earned a pixel score.
- **Saved replay** produced 42 PNGs per engine from 14 sources. Crimson marked 36 partial. blood-browser reported no pending requests. Crimson came in under 1% on 3/42 frames and blood-browser on 30/42. All 54 slots without a source remain in the CSV. We made 186 timed screenshot attempts in total and saved 180 PNGs, including error pages.

### Every site

Time and memory pairs are **Crimson / blood-browser**. The two mismatch columns are percentages. A dash means no valid comparison. The CSV records individual timings and resource costs even for failed attempts.

| Site | Live Crimson % | Live blood % | Live ms | Live MiB | Saved Crimson % | Saved blood % | Saved ms | Saved MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Resend](https://resend.com/) | 8.92 | 0.26 | 3285 / 4116 | 131.4 / 543.3 | 8.92 | 0.26 | 463 / 764 | 105.3 / 348.1 |
| [Allbirds](https://www.allbirds.com/) | 83.18 | 6.59 | 2004 / 4998 | 96.9 / 671.5 | 31.09 | 0.17 | 852 / 928 | 137.9 / 319.0 |
| [WebAIM](https://webaim.org/) | 11.33 | 0.81 | 1187 / 1483 | 32.1 / 237.9 | 10.19 | 0.81 | 54 / 127 | 20.3 / 206.3 |
| [Ableton](https://www.ableton.com/en/) | 81.41 | 0.60 | 589 / 2093 | 30.1 / 406.1 | 73.77 | 0.58 | 1110 / 452 | 67.9 / 230.8 |
| [US EPA](https://www.epa.gov/) | 61.58 | 1.30 | 2972 / 3214 | 82.2 / 362.2 | 61.58 | 1.29 | 146 / 192 | 75.0 / 247.1 |
| [Cal.com](https://cal.com/) | 4.87 | 4.69 | 4294 / 3983 | 84.1 / 630.0 | 11.12 | 0.73 | 200 / 318 | 50.0 / 385.8 |
| [Kottke](https://kottke.org/) | 64.40 | 3.99 | 2918 / 2178 | 46.9 / 417.5 | 64.42 | 0.68 | 240 / 350 | 54.8 / 376.0 |
| [Sonos](https://www.sonos.com/en-us/home) | — | — | — | — | — | — | — | — |
| [Godot](https://godotengine.org/) | — | — | — | — | 9.27 | 1.46 | 95 / 191 | 63.8 / 341.8 |
| [SBB](https://www.sbb.ch/en) | — | — | — | — | — | — | — | — |
| [Tailscale](https://tailscale.com/) | 79.51 | 0.50 | 190 / 1944 | 32.7 / 500.8 | 0.76 | 0.50 | 113 / 184 | 42.6 / 349.7 |
| [Smithsonian Magazine](https://www.smithsonianmag.com/) | — | — | — | — | — | — | — | — |
| [Basecamp](https://basecamp.com/) | 30.85 | 0.88 | 7252 / 1101 | 80.1 / 280.7 | 14.66 | 0.70 | 123 / 190 | 61.5 / 227.5 |
| [NYC.gov](https://www.nyc.gov/) | — | — | — | — | — | — | — | — |
| [Letterboxd](https://letterboxd.com/) | — | — | — | — | — | — | — | — |
| [Fly.io](https://fly.io/) | 31.11 | 0.46 | 2266 / 940 | 62.5 / 307.0 | 30.63 | 0.46 | 130 / 220 | 35.0 / 244.5 |
| [Design Museum](https://designmuseum.org/) | 89.35 | 3.63 | 6831 / 5336 | 35.2 / 332.3 | 1.42 | 1.04 | 137 / 217 | 68.9 / 236.5 |
| [PostHog](https://posthog.com/) | 44.11 | 16.54 | 2681 / 4750 | 145.8 / 698.8 | 56.10 | 2.72 | 1050 / 346 | 80.8 / 330.8 |
| [Omakase](https://omakase.in/) | — | — | — | — | — | — | — | — |
| [Teenage Engineering](https://teenage.engineering/) | 26.81 | 0.15 | 441 / 1248 | 34.5 / 266.8 | 2.66 | 0.15 | 106 / 167 | 55.4 / 209.6 |

| No live pixel score | Crimson | blood-browser | Chromium |
| --- | --- | --- | --- |
| Sonos | Unstyled, partial | Product promotion | HTTP 403 |
| Godot | Partial, missing artwork | Page with artwork | 15 s timeout |
| SBB | HTTP 403 | Booking page and privacy prompt | HTTP 403 |
| Smithsonian Magazine | HTTP 403 | Magazine content | HTTP 403 |
| NYC.gov | Redirect blocked | City homepage | HTTP 403 |
| Letterboxd | HTTP 403 | Verification screen | HTTP 403 |
| Omakase | HTTP 403 | Restaurant booking page | HTTP 403 |

### What the saved pages reveal

On just the 13 sites available in both modes, Crimson’s median mismatch fell from 44.11% live to 14.66% saved. blood-browser went from 0.88% to 0.68%. The separate saved run also included Godot. A saved page changes the network, DOM state, script execution and sometimes the content at the same time, so the difference cannot be assigned to one cause.

1. **Loading and page state matter.** Tailscale improved from 79.51% to 0.76% and Design Museum from 89.35% to 1.42%. The saved Design Museum reference also lacks the live consent dialog.
2. **Layout and painting still diverge.** In saved replay, Ableton’s hero collapses, Kottke’s center column extends across the sidebar, and a white rectangle obscures the Resend heading. The EPA header pushes content down. Crimson emitted no partial-frame warning for EPA at 61.58% mismatch.
3. **The gap survives a stricter comparison.** On the five saved sites where every engine’s logged asset requests resolved locally in all rounds, blood-browser still had lower mismatch on all five. They were Resend, Allbirds, WebAIM, Basecamp and Teenage Engineering. The engines requested different resources.

## Whole-page text

These supplementary checks used the same 14 script-free snapshots and an independent 1280 × 800 Chromium `document.body.innerText` reference. We collapsed whitespace and required the entire string in order, including repeated words, case and punctuation. This is deliberately stricter than checking an individual price or field.

| Paired test | Crimson exact | blood-browser exact | Crimson median | blood-browser median |
| --- | ---: | ---: | ---: | ---: |
| Static JSONL text vs `extract` | 0/14 | 0/14 | 6.44 ms | 29.41 ms |
| CSS-aware live mode vs `extract` | 8/14 | 0/14 | 43.38 ms | 39.55 ms |
| CSS-aware live mode vs `eval` of `document.body.innerText` | **8/14** | **13/14** | **34.61 ms** | **136.88 ms** |

The table includes mismatched replies in elapsed time. **On the eight shared exact answers in the last comparison**, Crimson finished faster on all eight, with medians of 45.35 ms against 126.51 ms. The two methods did different work. The median number of HTTP requests to the replay server, including the document, was 5 for Crimson and 33.5 for blood-browser in that comparison.

Crimson’s static command requested just the document in every trial. It flagged 13 of 14 pages. Live mode lets Crimson request styles from the local origin, with a limit of eight stylesheet requests and 2 MiB for a read. Live mode here still used a snapshot without scripts. Four of its six mismatches carried warnings. **Cal.com and PostHog differed without a JSON warning field**. Absence of a warning cannot validate the answer.

The blood-browser `text --selector body` results and `extract` results had identical normalized hashes. Its `eval` command exposed a much more accurate path. In a separate three-round check of `text` against `eval`, they matched 0 and 14 pages respectively. **Chromium returned two different references for Kottke.** The Chromium reference had 3,148 words in that check and 3,448 in the other three checks, with identical input hashes. The same `eval` answer matched the shorter one. For each site, every method produced a consistent answer across its repetitions. We kept the original 13/14 in the paired comparison. Excluding Kottke gives 8/13 and 13/13.

| Saved site | Crimson live mode | blood-browser eval | Crimson ms | blood-browser ms |
| --- | --- | --- | ---: | ---: |
| Resend | Exact | Exact | 192.39 | 294.01 |
| Allbirds | Exact | Exact | 58.99 | 124.26 |
| WebAIM | Exact | Exact | 9.39 | 87.20 |
| Ableton | Exact | Exact | 31.72 | 109.54 |
| US EPA | Mismatch with warning | Exact | 24.43 | 145.00 |
| Cal.com | Mismatch without warning | Exact | 216.59 | 316.47 |
| Kottke | Mismatch with warning | Mismatch, reference varied | 37.50 | 195.28 |
| Godot | Exact | Exact | 13.72 | 128.76 |
| Tailscale | Exact | Exact | 61.68 | 164.18 |
| Basecamp | Mismatch with warning | Exact | 13.73 | 109.12 |
| Fly.io | Exact | Exact | 60.27 | 151.96 |
| Design Museum | Exact | Exact | 26.77 | 98.59 |
| PostHog | Mismatch without warning | Exact | 1197.30 | 276.06 |
| Teenage Engineering | Mismatch with warning | Exact | 11.20 | 85.05 |

The text CSV records 336 measured replies and 144 unavailable slots in four separate comparisons. Each pair was alternated over three rounds. Chromium supplied one normalized reference per source per comparison. Timing starts at child launch and ends after stdout closes. The diagnostic word F1 counts duplicate whitespace-delimited words up to their frequency in the reference and ignores order. Exact match determines success. Timing differences between separate comparisons include run-to-run variation.

## How we ran it

- **Selection.** We chose a diverse, nonrandom set of 20 public pages. We checked their domains against 546 hosts found in 317 local benchmark inputs and reports, rejecting exact and parent/subdomain matches. This establishes novelty against those records only. The site list and executable hashes were saved before visiting the pages. No substitutions or tuning followed.
- **Hardware.** Apple M1 Pro, macOS 27.2.1, on battery with Low Power Mode enabled at the start. We used fresh processes with temporary profiles and rotated engine order. One live observation per engine per site gives a snapshot of network conditions. The timings include startup, transfer and rendering through PNG output. Both CLI timers end at process exit. Chromium’s timer ends at file write. Headless Shell used a separate CDP client. The harness is excluded from RSS.
- **Live capture.** We used `crimson screenshot URL --width 1280 --height 800 -o FILE` without extra origin grants, and `blood-browser screenshot URL --viewport 1280x800 --wait-until load --animations finish --timeout-ms 15000 -o FILE`. Each process had a 15 s deadline. Different default permissions and timing policies affect the outcome. No logins, challenge solving or retries of denied pages.
- **Chromium reference.** A separate Chromium Headless Shell process loaded the page at 1×, waited up to three seconds for fonts and visible image decoding after load, finished finite CSS animations, paused loops at zero, then waited two animation frames. Dynamic content, experiments, animation states and consent dialogs can change between visits. The live Cal.com reference lacked the headline at capture time.
- **Replay.** An independent Chromium pass collected the DOM after load and a 2.5 s wait, plus an auxiliary screenshot. Resend loaded with HTTP 200 but the auxiliary screenshot timed out waiting on fonts. We recollected that source once without the auxiliary screenshot. Godot’s separate collection succeeded after the live timeout. The original live rows stand. We skipped the six sites denied to Chromium. Snapshots removed scripts, event handlers and active embeds. We rewrote asset URLs and served the same hash-checked bundle over loopback with a restrictive content policy. Only captured resources were available, limited to 8 MiB per file and 45 MiB per site. On nine sites, at least one engine requested a missing local resource. The CSV records request and miss counts. Each replay round used its own Chromium reference. The largest round-to-round Chromium mismatch was 0.0362%.
- **Scoring.** A pixel differs when any RGB channel differs by more than 32/255 after compositing transparency over white. We scored the entire 1280 × 800 viewport. Edge F1 compares luminance transitions over 32 within two pixels. SSIM averages luminance similarity across 8 × 8 blocks. Memory is the peak sum of resident bytes in each sampled process tree, polled about every 2 ms. It can miss spikes and count shared pages multiple times. These figures measure capture cost. Steady-state browser memory requires a separate test.
- **Text commands.** Crimson ran with `--origin ORIGIN` and JSONL `op=text`, `selector=body`, `mode=static` or `mode=live` and viewport 1280 × 800. blood-browser used the same viewport with `--no-js --wait-until load` and either `extract --spec '{"answer":"body"}'`, `text --selector body` or `eval --script 'document.body.innerText'`. The CSP prevented page scripts during local replay. We kept raw page content and screenshots local.

| Executable | Bytes | SHA-256 |
| --- | ---: | --- |
| Crimson 0.4.6-dev | 7,978,342 | `854dea85b8ec4ffb7969dae532ece816cb4eef14f37330f4708048f30a3bf4ac` |
| blood-browser 0.1.12 | 25,660,512 | `99c524a7a932ea9b488ee0bec560ad8a389326d085e4774e954b72915f71bd84` |
| Google Chrome for Testing 161.0.8219.4 | 184,091,072 | `b2385885acf7cf1ce8623b8e47eb8512b148a5ba48faa821f2da0bbaad70fb3b` |
