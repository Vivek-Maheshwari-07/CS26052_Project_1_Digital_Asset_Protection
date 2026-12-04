# Gate evaluation (2026-10-28T11:17:43)

589 suspects (0 errored) against a registry of 890 works. Gate config `59d26cfa7b1c`, pipeline 1.3.0.

## Alterations that must be caught (copy / classical / platform)

| relation | n | retrieved (in top-k) | Tier 1 (natural) | Tier 1/2 (natural) | any claim reported | evidence claim reported | evidence on WRONG work |
|---|---|---|---|---|---|---|---|
| classical | 229 | 92.1% | 25.8% | 68.6% | 74.2% | 25.8% | 0.0% |
| platform | 360 | 100.0% | 93.1% | 100.0% | 100.0% | 93.1% | 2.2% |

### Per edit (worst first)

| edit | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| copydays_strong | 229 | 92.1% | 25.8% | 74.2% | graded_TIER2 x98; not_credible:not_enough_matches x20 |
| facebook_low | 120 | 100.0% | 79.2% | 100.0% | graded_TIER2 x25 |
| facebook_high | 120 | 100.0% | 100.0% | 100.0% |  |
| whatsapp | 120 | 100.0% | 100.0% | 100.0% |  |

### Per platform (worst first)

| platform | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| facebook_low | 120 | 100.0% | 79.2% | 100.0% | graded_TIER2 x25 |
| facebook_high | 120 | 100.0% | 100.0% | 100.0% |  |
| whatsapp | 120 | 100.0% | 100.0% | 100.0% |  |

### Per image category (worst first)

| category | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| copydays | 229 | 92.1% | 25.8% | 74.2% | graded_TIER2 x98; not_credible:not_enough_matches x20 |
| vision_D06_Apple_iPhone6 | 120 | 100.0% | 87.5% | 100.0% | graded_TIER2 x15 |
| vision_D03_Huawei_P9 | 120 | 100.0% | 92.5% | 100.0% | graded_TIER2 x9 |
| vision_D02_Apple_iPhone4s | 120 | 100.0% | 99.2% | 100.0% | graded_TIER2 x1 |

### Why positives were not Tier 1

| reason | count |
|---|---|
| graded_TIER2 | 123 |
| not_credible:not_enough_matches | 20 |
| not_retrieved | 18 |
| not_credible:insufficient_coverage | 17 |
| graded_RELATED_DIFFERENT_CAPTURE | 13 |
| not_credible:insufficient_spread | 2 |
| not_credible:inconsistent_matches | 2 |

## What must NOT be claimed as evidence (false-evidence rate, 95% upper bound)

| relation | n | false evidence claims | upper bound | natural Tier1/2 on any candidate | lead claims |
|---|---|---|---|---|---|
| **all negatives** | 0 | 0 (-) | <= nan% |  |  |

A *lead* on a sibling / same-template pair is acceptable (it asks a human to look); a lead on an `unrelated` image is a false lead.

## Gate vs classic fingerprint scores

Operating points as deployed (positives = copy/classical/platform):

| system | detects positives | fires on hard negatives | fires on unrelated |
|---|---|---|---|
| classic fused >= likely (0.996) | 71.0% | - | - |
| classic fused >= possible (0.27) | 87.9% | - | - |
| gate: evidence claim (Tier 1/2) on the right work | 66.9% | - | - |
| gate: any claim (evidence or lead) on the right work | 90.0% | - | - |

## Latency (seconds, CPU)

| stage | p50 | p95 | max |
|---|---|---|---|
| g0_normalize | 0.03 | 0.13 | 0.16 |
| g1_retrieve | 0.85 | 1.03 | 3.33 |
| g2_verify | 4.45 | 9.99 | 25.82 |
| g3_dense | 1.70 | 3.21 | 7.35 |
| g4_classify | 0.00 | 0.00 | 0.00 |
| candidates_wall | 2.73 | 4.52 | 8.86 |
| g5_evidence | 0.00 | 0.00 | 0.00 |
| total | 3.66 | 5.54 | 10.34 |

Candidates verified per check: median 4, max 6. g2-g4 are sums over candidates; `candidates_wall` is the elapsed time (they run concurrently).

Per-candidate metrics: `per_candidate.csv`. Every false-evidence case, false lead and missed positive: `failures.csv`.
