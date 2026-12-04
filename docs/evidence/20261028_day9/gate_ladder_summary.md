# Gate evaluation (2026-10-29T11:20:08)

480 suspects (0 errored) against a registry of 890 works. Gate config `59d26cfa7b1c`, pipeline 1.3.0.

## Alterations that must be caught (copy / classical / platform)

| relation | n | retrieved (in top-k) | Tier 1 (natural) | Tier 1/2 (natural) | any claim reported | evidence claim reported | evidence on WRONG work |
|---|---|---|---|---|---|---|---|
| classical | 480 | 100.0% | 72.7% | 99.2% | 99.6% | 72.7% | 1.7% |

### Per edit (worst first)

| edit | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| blur_s3 | 30 | 100.0% | 3.3% | 93.3% | graded_TIER2 x25; graded_RELATED_DIFFERENT_CAPTURE x2 |
| jpeg_q5 | 30 | 100.0% | 6.7% | 100.0% | graded_TIER2 x28 |
| blur_s2 | 30 | 100.0% | 30.0% | 100.0% | graded_TIER2 x21 |
| resize_10 | 30 | 100.0% | 40.0% | 100.0% | graded_TIER2 x18 |
| resize_15 | 30 | 100.0% | 56.7% | 100.0% | graded_TIER2 x13 |
| blur_s1 | 30 | 100.0% | 60.0% | 100.0% | graded_TIER2 x12 |
| resize_25 | 30 | 100.0% | 80.0% | 100.0% | graded_TIER2 x6 |
| jpeg_q10 | 30 | 100.0% | 86.7% | 100.0% | graded_TIER2 x4 |
| resize_50 | 30 | 100.0% | 100.0% | 100.0% |  |
| resize_35 | 30 | 100.0% | 100.0% | 100.0% |  |
| jpeg_q50 | 30 | 100.0% | 100.0% | 100.0% |  |
| jpeg_q30 | 30 | 100.0% | 100.0% | 100.0% |  |
| jpeg_q15 | 30 | 100.0% | 100.0% | 100.0% |  |
| noise_s1 | 30 | 100.0% | 100.0% | 100.0% |  |
| noise_s2 | 30 | 100.0% | 100.0% | 100.0% |  |
| noise_s3 | 30 | 100.0% | 100.0% | 100.0% |  |

### Per image category (worst first)

| category | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| ladder_D06 | 160 | 100.0% | 65.0% | 98.8% | graded_TIER2 x54; not_credible:not_enough_inliers x1 |
| ladder_D02 | 160 | 100.0% | 71.2% | 100.0% | graded_TIER2 x44; graded_RELATED_DIFFERENT_CAPTURE x2 |
| ladder_D03 | 160 | 100.0% | 81.9% | 100.0% | graded_TIER2 x29 |

### Why positives were not Tier 1

| reason | count |
|---|---|
| graded_TIER2 | 127 |
| graded_RELATED_DIFFERENT_CAPTURE | 2 |
| not_credible:not_enough_inliers | 1 |
| not_credible:not_enough_matches | 1 |

## What must NOT be claimed as evidence (false-evidence rate, 95% upper bound)

| relation | n | false evidence claims | upper bound | natural Tier1/2 on any candidate | lead claims |
|---|---|---|---|---|---|
| **all negatives** | 0 | 0 (-) | <= nan% |  |  |

A *lead* on a sibling / same-template pair is acceptable (it asks a human to look); a lead on an `unrelated` image is a false lead.

## Gate vs classic fingerprint scores

Operating points as deployed (positives = copy/classical/platform):

| system | detects positives | fires on hard negatives | fires on unrelated |
|---|---|---|---|
| classic fused >= likely (0.996) | 100.0% | - | - |
| classic fused >= possible (0.27) | 100.0% | - | - |
| gate: evidence claim (Tier 1/2) on the right work | 72.7% | - | - |
| gate: any claim (evidence or lead) on the right work | 99.6% | - | - |

## Latency (seconds, CPU)

| stage | p50 | p95 | max |
|---|---|---|---|
| g0_normalize | 0.15 | 0.32 | 0.70 |
| g1_retrieve | 1.53 | 2.89 | 11.80 |
| g2_verify | 6.36 | 16.31 | 45.15 |
| g3_dense | 2.48 | 6.11 | 17.18 |
| g4_classify | 0.00 | 0.00 | 0.03 |
| candidates_wall | 3.86 | 7.24 | 17.03 |
| g5_evidence | 0.00 | 0.00 | 0.00 |
| total | 5.62 | 10.05 | 27.63 |

Candidates verified per check: median 4, max 5. g2-g4 are sums over candidates; `candidates_wall` is the elapsed time (they run concurrently).

Per-candidate metrics: `per_candidate.csv`. Every false-evidence case, false lead and missed positive: `failures.csv`.
