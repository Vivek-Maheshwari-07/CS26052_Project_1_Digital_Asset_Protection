# Gate evaluation (2026-10-31T10:51:03)

330 suspects (0 errored) against a registry of 890 works. Gate config `59d26cfa7b1c`, pipeline 1.3.0.

## Alterations that must be caught (copy / classical / platform)

| relation | n | retrieved (in top-k) | Tier 1 (natural) | Tier 1/2 (natural) | any claim reported | evidence claim reported | evidence on WRONG work |
|---|---|---|---|---|---|---|---|
| classical | 330 | 84.5% | 72.4% | 84.2% | 84.2% | 72.4% | 0.9% |

### Per edit (worst first)

| edit | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| o09_picture_in_pic | 30 | 20.0% | 3.3% | 16.7% | not_retrieved x24; graded_TIER2 x4 |
| o08_collage_4grid | 30 | 40.0% | 26.7% | 40.0% | not_retrieved x18; graded_TIER2 x4 |
| o07_collage_2up | 30 | 70.0% | 36.7% | 70.0% | graded_TIER2 x10; not_retrieved x9 |
| o10_blur_region | 30 | 100.0% | 73.3% | 100.0% | graded_TIER2 x8 |
| o11_redaction_box | 30 | 100.0% | 83.3% | 100.0% | graded_TIER2 x5 |
| o04_logo_corner | 30 | 100.0% | 90.0% | 100.0% | graded_TIER2 x3 |
| o01_caption_bar | 30 | 100.0% | 93.3% | 100.0% | graded_TIER2 x2 |
| o02_text_overlay | 30 | 100.0% | 93.3% | 100.0% | graded_TIER2 x2 |
| o06_stickers | 30 | 100.0% | 96.7% | 100.0% | graded_TIER2 x1 |
| o03_watermark_tile | 30 | 100.0% | 100.0% | 100.0% |  |
| o05_border_frame | 30 | 100.0% | 100.0% | 100.0% |  |

### Per image category (worst first)

| category | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| overlay_D03 | 110 | 80.9% | 70.0% | 80.0% | not_retrieved x21; graded_TIER2 x11 |
| overlay_D06 | 110 | 86.4% | 70.0% | 86.4% | graded_TIER2 x18; not_retrieved x15 |
| overlay_D02 | 110 | 86.4% | 77.3% | 86.4% | not_retrieved x15; graded_TIER2 x10 |

### Why positives were not Tier 1

| reason | count |
|---|---|
| not_retrieved | 51 |
| graded_TIER2 | 39 |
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
| classic fused >= likely (0.996) | 64.8% | - | - |
| classic fused >= possible (0.27) | 73.9% | - | - |
| gate: evidence claim (Tier 1/2) on the right work | 72.4% | - | - |
| gate: any claim (evidence or lead) on the right work | 84.2% | - | - |

## Latency (seconds, CPU)

| stage | p50 | p95 | max |
|---|---|---|---|
| g0_normalize | 0.22 | 0.48 | 1.06 |
| g1_retrieve | 1.94 | 3.39 | 11.12 |
| g2_verify | 9.89 | 22.44 | 31.04 |
| g3_dense | 2.87 | 6.70 | 27.62 |
| g4_classify | 0.00 | 0.00 | 0.04 |
| candidates_wall | 4.77 | 8.74 | 15.78 |
| g5_evidence | 0.00 | 0.00 | 0.00 |
| total | 7.13 | 12.18 | 19.26 |

Candidates verified per check: median 5, max 6. g2-g4 are sums over candidates; `candidates_wall` is the elapsed time (they run concurrently).

Per-candidate metrics: `per_candidate.csv`. Every false-evidence case, false lead and missed positive: `failures.csv`.
