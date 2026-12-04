# Gate evaluation (2026-10-28T17:40:23)

277 suspects (0 errored) against a registry of 890 works. Gate config `59d26cfa7b1c`, pipeline 1.3.0.

## Alterations that must be caught (copy / classical / platform)

| relation | n | retrieved (in top-k) | Tier 1 (natural) | Tier 1/2 (natural) | any claim reported | evidence claim reported | evidence on WRONG work |
|---|---|---|---|---|---|---|---|

## What must NOT be claimed as evidence (false-evidence rate, 95% upper bound)

| relation | n | false evidence claims | upper bound | natural Tier1/2 on any candidate | lead claims |
|---|---|---|---|---|---|
| unrelated | 277 | 3 (1.1%) | <= 2.8% | 7 | 7 (2.5%) |
| **all negatives** | 277 | 3 (1.1%) | <= 2.8% |  |  |

A *lead* on a sibling / same-template pair is acceptable (it asks a human to look); a lead on an `unrelated` image is a false lead.

## Gate vs classic fingerprint scores

Operating points as deployed (positives = copy/classical/platform):

| system | detects positives | fires on hard negatives | fires on unrelated |
|---|---|---|---|
| classic fused >= likely (0.996) | - | - | 100.0% |
| classic fused >= possible (0.27) | - | - | 100.0% |
| gate: evidence claim (Tier 1/2) on the right work | - | - | 1.1% |
| gate: any claim (evidence or lead) on the right work | - | - | 3.6% |

## Latency (seconds, CPU)

| stage | p50 | p95 | max |
|---|---|---|---|
| g0_normalize | 0.17 | 0.30 | 0.35 |
| g1_retrieve | 1.46 | 1.90 | 9.35 |
| g2_verify | 9.15 | 15.51 | 24.25 |
| g3_dense | 0.00 | 0.00 | 6.21 |
| g4_classify | 0.00 | 0.00 | 0.00 |
| candidates_wall | 3.37 | 5.21 | 6.80 |
| g5_evidence | 0.00 | 0.00 | 0.00 |
| total | 5.03 | 7.31 | 10.65 |

Candidates verified per check: median 5, max 6. g2-g4 are sums over candidates; `candidates_wall` is the elapsed time (they run concurrently).

Per-candidate metrics: `per_candidate.csv`. Every false-evidence case, false lead and missed positive: `failures.csv`.
