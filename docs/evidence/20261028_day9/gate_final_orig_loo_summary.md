# Gate evaluation (2026-11-10T08:26:48)

277 suspects (0 errored) against a registry of 890 works. Gate config `0b389d25bd85`, pipeline 2.0.0-dev.1.

## Alterations that must be caught (copy / classical / platform)

| relation | n | retrieved (in top-k) | Tier 1 (natural) | Tier 1/2 (natural) | any claim reported | evidence claim reported | evidence on WRONG work |
|---|---|---|---|---|---|---|---|

## What must NOT be claimed as evidence (false-evidence rate, 95% upper bound)

| relation | n | false evidence claims | upper bound | natural Tier1/2 on any candidate | lead claims |
|---|---|---|---|---|---|
| unrelated | 277 | 0 (0.0%) | <= 1.1% | 7 | 10 (3.6%) |
| **all negatives** | 277 | 0 (0.0%) | <= 1.1% |  |  |

A *lead* on a sibling / same-template pair is acceptable (it asks a human to look); a lead on an `unrelated` image is a false lead.

## Gate vs classic fingerprint scores

Operating points as deployed (positives = copy/classical/platform):

| system | detects positives | fires on hard negatives | fires on unrelated |
|---|---|---|---|
| classic fused >= likely (0.996) | - | - | 100.0% |
| classic fused >= possible (0.27) | - | - | 100.0% |
| gate: evidence claim (Tier 1/2) on the right work | - | - | 0.0% |
| gate: any claim (evidence or lead) on the right work | - | - | 3.6% |

## Latency (seconds, CPU)

| stage | p50 | p95 | max |
|---|---|---|---|
| g0_normalize | 0.15 | 0.26 | 0.30 |
| g1_retrieve | 2.07 | 2.57 | 8.33 |
| g2_verify | 7.41 | 12.26 | 16.51 |
| g3_dense | 0.00 | 0.00 | 4.68 |
| g4_classify | 0.00 | 0.00 | 0.00 |
| candidates_wall | 2.72 | 4.16 | 5.77 |
| g5_evidence | 0.00 | 0.00 | 0.00 |
| total | 4.91 | 6.57 | 9.71 |

Candidates verified per check: median 5, max 6. g2-g4 are sums over candidates; `candidates_wall` is the elapsed time (they run concurrently).

Per-candidate metrics: `per_candidate.csv`. Every false-evidence case, false lead and missed positive: `failures.csv`.
