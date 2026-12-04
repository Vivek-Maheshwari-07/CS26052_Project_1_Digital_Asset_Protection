# Gate evaluation (2026-11-01T17:25:35)

210 suspects (0 errored) against a registry of 1100 works. Gate config `d3c0a70c5abb`, pipeline 2.0.0-dev.1.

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
| g0_normalize | 0.16 | 0.22 | 0.25 |
| g1_retrieve | 3.72 | 4.38 | 11.47 |
| g2_verify | 4.55 | 10.42 | 13.98 |
| g3_dense | 0.00 | 7.11 | 14.52 |
| g4_classify | 0.00 | 0.00 | 0.00 |
| candidates_wall | 2.30 | 4.25 | 5.67 |
| g5_evidence | 0.00 | 0.00 | 0.00 |
| total | 5.66 | 8.15 | 14.94 |

Candidates verified per check: median 4, max 6. g2-g4 are sums over candidates; `candidates_wall` is the elapsed time (they run concurrently).

Per-candidate metrics: `per_candidate.csv`. Every false-evidence case, false lead and missed positive: `failures.csv`.
