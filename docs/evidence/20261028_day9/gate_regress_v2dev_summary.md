# Gate evaluation (2026-11-07T17:11:29)

270 suspects (0 errored) against a registry of 890 works. Gate config `d3c0a70c5abb`, pipeline 2.0.0-dev.1.

## Alterations that must be caught (copy / classical / platform)

| relation | n | retrieved (in top-k) | Tier 1 (natural) | Tier 1/2 (natural) | any claim reported | evidence claim reported | evidence on WRONG work |
|---|---|---|---|---|---|---|---|
| classical | 270 | 100.0% | 87.4% | 99.6% | 99.6% | 87.4% | 0.0% |

### Per edit (worst first)

| edit | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| blur_s1 | 30 | 100.0% | 56.7% | 100.0% | graded_TIER2 x13 |
| o10_blur_region | 30 | 100.0% | 73.3% | 100.0% | graded_TIER2 x8 |
| resize_25 | 30 | 100.0% | 80.0% | 100.0% | graded_TIER2 x6 |
| s08_chat_chain | 30 | 100.0% | 80.0% | 100.0% | graded_TIER2 x6 |
| s01_social_crop | 30 | 100.0% | 96.7% | 96.7% | not_credible:insufficient_coverage x1 |
| jpeg_q15 | 30 | 100.0% | 100.0% | 100.0% |  |
| s03_mirror_crop_bright | 30 | 100.0% | 100.0% | 100.0% |  |
| s07_gray_crop | 30 | 100.0% | 100.0% | 100.0% |  |
| o05_border_frame | 30 | 100.0% | 100.0% | 100.0% |  |

### Per image category (worst first)

| category | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| ladder_D06 | 30 | 100.0% | 63.3% | 100.0% | graded_TIER2 x11 |
| ladder_D02 | 30 | 100.0% | 80.0% | 100.0% | graded_TIER2 x6 |
| overlay_D02 | 20 | 100.0% | 85.0% | 100.0% | graded_TIER2 x3 |
| overlay_D03 | 20 | 100.0% | 85.0% | 100.0% | graded_TIER2 x3 |
| stacked_D06 | 40 | 100.0% | 87.5% | 100.0% | graded_TIER2 x5 |
| overlay_D06 | 20 | 100.0% | 90.0% | 100.0% | graded_TIER2 x2 |
| ladder_D03 | 30 | 100.0% | 93.3% | 100.0% | graded_TIER2 x2 |
| stacked_D02 | 40 | 100.0% | 97.5% | 100.0% | graded_TIER2 x1 |
| stacked_D03 | 40 | 100.0% | 97.5% | 97.5% | not_credible:insufficient_coverage x1 |

### Why positives were not Tier 1

| reason | count |
|---|---|
| graded_TIER2 | 33 |
| not_credible:insufficient_coverage | 1 |

## What must NOT be claimed as evidence (false-evidence rate, 95% upper bound)

| relation | n | false evidence claims | upper bound | natural Tier1/2 on any candidate | lead claims |
|---|---|---|---|---|---|
| **all negatives** | 0 | 0 (-) | <= nan% |  |  |

A *lead* on a sibling / same-template pair is acceptable (it asks a human to look); a lead on an `unrelated` image is a false lead.

## Gate vs classic fingerprint scores

Operating points as deployed (positives = copy/classical/platform):

| system | detects positives | fires on hard negatives | fires on unrelated |
|---|---|---|---|
| classic fused >= likely (0.996) | 79.3% | - | - |
| classic fused >= possible (0.27) | 97.0% | - | - |
| gate: evidence claim (Tier 1/2) on the right work | 87.4% | - | - |
| gate: any claim (evidence or lead) on the right work | 99.6% | - | - |

## Latency (seconds, CPU)

| stage | p50 | p95 | max |
|---|---|---|---|
| g0_normalize | 0.12 | 0.31 | 0.46 |
| g1_retrieve | 1.52 | 4.65 | 6.85 |
| g2_verify | 8.01 | 13.74 | 20.06 |
| g3_dense | 2.18 | 4.43 | 11.81 |
| g4_classify | 0.00 | 0.00 | 0.00 |
| candidates_wall | 4.06 | 5.78 | 7.27 |
| g5_evidence | 0.00 | 0.00 | 0.00 |
| total | 6.00 | 9.36 | 12.09 |

Candidates verified per check: median 4, max 6. g2-g4 are sums over candidates; `candidates_wall` is the elapsed time (they run concurrently).

Per-candidate metrics: `per_candidate.csv`. Every false-evidence case, false lead and missed positive: `failures.csv`.
