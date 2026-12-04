# Gate evaluation (2026-10-28T16:15:33)

72 suspects (0 errored) against a registry of 685 works. Gate config `59d26cfa7b1c`, pipeline 1.3.0.

## Alterations that must be caught (copy / classical / platform)

| relation | n | retrieved (in top-k) | Tier 1 (natural) | Tier 1/2 (natural) | any claim reported | evidence claim reported | evidence on WRONG work |
|---|---|---|---|---|---|---|---|

## AI-edited copies

| relation | n | retrieved | evidence claim | lead claim | no claim |
|---|---|---|---|---|---|
| ai_heavy | 29 | 100.0% | 65.5% | 34.5% | 0.0% |
| ai_light | 6 | 100.0% | 33.3% | 66.7% | 0.0% |
| ai_medium | 37 | 100.0% | 54.1% | 45.9% | 0.0% |

Heavy regeneration is expected to end as *no claim* (an information limit); a hit there is a bonus.

## What must NOT be claimed as evidence (false-evidence rate, 95% upper bound)

| relation | n | false evidence claims | upper bound | natural Tier1/2 on any candidate | lead claims |
|---|---|---|---|---|---|
| **all negatives** | 0 | 0 (-) | <= nan% |  |  |

A *lead* on a sibling / same-template pair is acceptable (it asks a human to look); a lead on an `unrelated` image is a false lead.

## Gate vs classic fingerprint scores

Operating points as deployed (positives = copy/classical/platform):

| system | detects positives | fires on hard negatives | fires on unrelated |
|---|---|---|---|
| classic fused >= likely (0.996) | - | - | - |
| classic fused >= possible (0.27) | - | - | - |
| gate: evidence claim (Tier 1/2) on the right work | - | - | - |
| gate: any claim (evidence or lead) on the right work | - | - | - |

## Latency (seconds, CPU)

| stage | p50 | p95 | max |
|---|---|---|---|
| g0_normalize | 0.08 | 0.09 | 0.10 |
| g1_retrieve | 1.05 | 1.68 | 4.50 |
| g2_verify | 3.62 | 7.99 | 11.78 |
| g3_dense | 0.74 | 1.26 | 2.30 |
| g4_classify | 0.00 | 0.00 | 0.00 |
| candidates_wall | 1.53 | 3.05 | 4.44 |
| g5_evidence | 0.00 | 0.00 | 0.00 |
| total | 2.96 | 4.33 | 8.13 |

Candidates verified per check: median 4, max 5. g2-g4 are sums over candidates; `candidates_wall` is the elapsed time (they run concurrently).

Per-candidate metrics: `per_candidate.csv`. Every false-evidence case, false lead and missed positive: `failures.csv`.
