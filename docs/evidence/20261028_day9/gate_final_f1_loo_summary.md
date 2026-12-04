# Gate evaluation (2026-11-10T08:15:29)

210 suspects (0 errored) against a registry of 1100 works. Gate config `0b389d25bd85`, pipeline 2.0.0-dev.1.

## Alterations that must be caught (copy / classical / platform)

| relation | n | retrieved (in top-k) | Tier 1 (natural) | Tier 1/2 (natural) | any claim reported | evidence claim reported | evidence on WRONG work |
|---|---|---|---|---|---|---|---|

## What must NOT be claimed as evidence (false-evidence rate, 95% upper bound)

| relation | n | false evidence claims | upper bound | natural Tier1/2 on any candidate | lead claims |
|---|---|---|---|---|---|
| unrelated | 210 | 1 (0.5%) | <= 2.2% | 70 | 80 (38.1%) |
| **all negatives** | 210 | 1 (0.5%) | <= 2.2% |  |  |

A *lead* on a sibling / same-template pair is acceptable (it asks a human to look); a lead on an `unrelated` image is a false lead.

## Gate vs classic fingerprint scores

Operating points as deployed (positives = copy/classical/platform):

| system | detects positives | fires on hard negatives | fires on unrelated |
|---|---|---|---|
| classic fused >= likely (0.996) | - | - | 100.0% |
| classic fused >= possible (0.27) | - | - | 100.0% |
| gate: evidence claim (Tier 1/2) on the right work | - | - | 0.5% |
| gate: any claim (evidence or lead) on the right work | - | - | 38.6% |

## Latency (seconds, CPU)

| stage | p50 | p95 | max |
|---|---|---|---|
| g0_normalize | 0.18 | 0.22 | 0.26 |
| g1_retrieve | 2.19 | 2.83 | 9.66 |
| g2_verify | 5.22 | 12.08 | 19.84 |
| g3_dense | 0.00 | 9.40 | 19.57 |
| g4_classify | 0.00 | 0.00 | 0.00 |
| candidates_wall | 2.61 | 5.11 | 6.67 |
| g5_evidence | 0.00 | 0.00 | 0.00 |
| total | 4.75 | 7.39 | 13.28 |

Candidates verified per check: median 4, max 6. g2-g4 are sums over candidates; `candidates_wall` is the elapsed time (they run concurrently).

Per-candidate metrics: `per_candidate.csv`. Every false-evidence case, false lead and missed positive: `failures.csv`.
