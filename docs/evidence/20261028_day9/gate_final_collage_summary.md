# Gate evaluation (2026-11-10T07:38:11)

90 suspects (0 errored) against a registry of 890 works. Gate config `0b389d25bd85`, pipeline 2.0.0-dev.1.

## Alterations that must be caught (copy / classical / platform)

| relation | n | retrieved (in top-k) | Tier 1 (natural) | Tier 1/2 (natural) | any claim reported | evidence claim reported | evidence on WRONG work |
|---|---|---|---|---|---|---|---|
| classical | 90 | 97.8% | 40.0% | 94.4% | 94.4% | 40.0% | 0.0% |

### Per edit (worst first)

| edit | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| o09_picture_in_pic | 30 | 93.3% | 13.3% | 83.3% | graded_TIER2 x21; not_retrieved x2 |
| o07_collage_2up | 30 | 100.0% | 53.3% | 100.0% | graded_TIER2 x14 |
| o08_collage_4grid | 30 | 100.0% | 53.3% | 100.0% | graded_TIER2 x14 |

### Per image category (worst first)

| category | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| overlay_D02 | 30 | 96.7% | 33.3% | 93.3% | graded_TIER2 x18; not_credible:insufficient_spread x1 |
| overlay_D06 | 30 | 100.0% | 33.3% | 100.0% | graded_TIER2 x20 |
| overlay_D03 | 30 | 96.7% | 53.3% | 90.0% | graded_TIER2 x11; not_retrieved x1 |

### Why positives were not Tier 1

| reason | count |
|---|---|
| graded_TIER2 | 49 |
| not_retrieved | 2 |
| not_credible:insufficient_spread | 1 |
| not_credible:not_enough_matches | 1 |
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
| classic fused >= likely (0.996) | 0.0% | - | - |
| classic fused >= possible (0.27) | 6.7% | - | - |
| gate: evidence claim (Tier 1/2) on the right work | 40.0% | - | - |
| gate: any claim (evidence or lead) on the right work | 94.4% | - | - |

## Latency (seconds, CPU)

| stage | p50 | p95 | max |
|---|---|---|---|
| g0_normalize | 0.06 | 0.10 | 0.12 |
| g1_retrieve | 2.16 | 4.11 | 11.10 |
| g2_verify | 9.42 | 17.54 | 37.20 |
| g3_dense | 2.82 | 6.30 | 11.58 |
| g4_classify | 0.00 | 0.00 | 0.02 |
| candidates_wall | 4.60 | 7.52 | 15.15 |
| g5_evidence | 0.00 | 0.00 | 0.00 |
| total | 6.86 | 11.61 | 18.69 |

Candidates verified per check: median 6, max 6. g2-g4 are sums over candidates; `candidates_wall` is the elapsed time (they run concurrently).

Per-candidate metrics: `per_candidate.csv`. Every false-evidence case, false lead and missed positive: `failures.csv`.
