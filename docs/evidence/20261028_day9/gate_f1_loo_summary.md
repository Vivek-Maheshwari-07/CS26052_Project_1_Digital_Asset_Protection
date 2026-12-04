# Gate evaluation (2026-11-01T12:30:44)

210 suspects (0 errored) against a registry of 1100 works. Gate config `59d26cfa7b1c`, pipeline 1.3.0.

## Alterations that must be caught (copy / classical / platform)

| relation | n | retrieved (in top-k) | Tier 1 (natural) | Tier 1/2 (natural) | any claim reported | evidence claim reported | evidence on WRONG work |
|---|---|---|---|---|---|---|---|

## What must NOT be claimed as evidence (false-evidence rate, 95% upper bound)

| relation | n | false evidence claims | upper bound | natural Tier1/2 on any candidate | lead claims |
|---|---|---|---|---|---|
| unrelated | 210 | 23 (11.0%) | <= 15.2% | 70 | 71 (33.8%) |
| **all negatives** | 210 | 23 (11.0%) | <= 15.2% |  |  |

A *lead* on a sibling / same-template pair is acceptable (it asks a human to look); a lead on an `unrelated` image is a false lead.

## Gate vs classic fingerprint scores

Operating points as deployed (positives = copy/classical/platform):

| system | detects positives | fires on hard negatives | fires on unrelated |
|---|---|---|---|
| classic fused >= likely (0.996) | - | - | 100.0% |
| classic fused >= possible (0.27) | - | - | 100.0% |
| gate: evidence claim (Tier 1/2) on the right work | - | - | 11.0% |
| gate: any claim (evidence or lead) on the right work | - | - | 38.6% |

## Latency (seconds, CPU)

| stage | p50 | p95 | max |
|---|---|---|---|
| g0_normalize | 0.17 | 0.21 | 0.28 |
| g1_retrieve | 1.32 | 1.54 | 5.41 |
| g2_verify | 4.78 | 10.93 | 17.41 |
| g3_dense | 0.00 | 8.12 | 17.13 |
| g4_classify | 0.00 | 0.00 | 0.00 |
| candidates_wall | 2.48 | 4.59 | 5.85 |
| g5_evidence | 0.00 | 0.00 | 0.00 |
| total | 4.01 | 6.22 | 10.62 |

Candidates verified per check: median 4, max 6. g2-g4 are sums over candidates; `candidates_wall` is the elapsed time (they run concurrently).

Per-candidate metrics: `per_candidate.csv`. Every false-evidence case, false lead and missed positive: `failures.csv`.
