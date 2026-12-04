# Gate evaluation (2026-10-31T16:54:14)

390 suspects (0 errored) against a registry of 2890 works. Gate config `59d26cfa7b1c`, pipeline 1.3.0.

## Alterations that must be caught (copy / classical / platform)

| relation | n | retrieved (in top-k) | Tier 1 (natural) | Tier 1/2 (natural) | any claim reported | evidence claim reported | evidence on WRONG work |
|---|---|---|---|---|---|---|---|
| classical | 330 | 87.0% | 75.8% | 86.7% | 86.7% | 75.8% | 6.4% |
| platform | 60 | 100.0% | 85.0% | 100.0% | 100.0% | 85.0% | 3.3% |

### Per edit (worst first)

| edit | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| o08_collage_4grid | 30 | 6.7% | 6.7% | 6.7% | not_retrieved x28 |
| o07_collage_2up | 30 | 50.0% | 36.7% | 50.0% | not_retrieved x15; graded_TIER2 x4 |
| blur_s1 | 30 | 100.0% | 60.0% | 100.0% | graded_TIER2 x12 |
| facebook_low | 30 | 100.0% | 70.0% | 100.0% | graded_TIER2 x9 |
| o10_blur_region | 30 | 100.0% | 73.3% | 100.0% | graded_TIER2 x8 |
| s08_chat_chain | 30 | 100.0% | 80.0% | 100.0% | graded_TIER2 x6 |
| resize_25 | 30 | 100.0% | 80.0% | 100.0% | graded_TIER2 x6 |
| s01_social_crop | 30 | 100.0% | 96.7% | 96.7% | not_credible:insufficient_coverage x1 |
| s03_mirror_crop_bright | 30 | 100.0% | 100.0% | 100.0% |  |
| s07_gray_crop | 30 | 100.0% | 100.0% | 100.0% |  |
| jpeg_q15 | 30 | 100.0% | 100.0% | 100.0% |  |
| o05_border_frame | 30 | 100.0% | 100.0% | 100.0% |  |
| whatsapp | 30 | 100.0% | 100.0% | 100.0% |  |

### Per platform (worst first)

| platform | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| facebook_low | 30 | 100.0% | 70.0% | 100.0% | graded_TIER2 x9 |
| whatsapp | 30 | 100.0% | 100.0% | 100.0% |  |

### Per image category (worst first)

| category | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| overlay_D03 | 40 | 60.0% | 52.5% | 60.0% | not_retrieved x16; graded_TIER2 x3 |
| overlay_D02 | 40 | 67.5% | 55.0% | 67.5% | not_retrieved x13; graded_TIER2 x5 |
| overlay_D06 | 40 | 65.0% | 55.0% | 65.0% | not_retrieved x14; graded_TIER2 x4 |
| ladder_D06 | 30 | 100.0% | 63.3% | 100.0% | graded_TIER2 x11 |
| vision_D06_Apple_iPhone6 | 20 | 100.0% | 70.0% | 100.0% | graded_TIER2 x6 |
| ladder_D02 | 30 | 100.0% | 83.3% | 100.0% | graded_TIER2 x5 |
| stacked_D06 | 40 | 100.0% | 87.5% | 100.0% | graded_TIER2 x5 |
| vision_D03_Huawei_P9 | 20 | 100.0% | 90.0% | 100.0% | graded_TIER2 x2 |
| ladder_D03 | 30 | 100.0% | 93.3% | 100.0% | graded_TIER2 x2 |
| vision_D02_Apple_iPhone4s | 20 | 100.0% | 95.0% | 100.0% | graded_TIER2 x1 |
| stacked_D02 | 40 | 100.0% | 97.5% | 100.0% | graded_TIER2 x1 |
| stacked_D03 | 40 | 100.0% | 97.5% | 97.5% | not_credible:insufficient_coverage x1 |

### Why positives were not Tier 1

| reason | count |
|---|---|
| graded_TIER2 | 45 |
| not_retrieved | 43 |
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
| classic fused >= likely (0.996) | 70.3% | - | - |
| classic fused >= possible (0.27) | 84.1% | - | - |
| gate: evidence claim (Tier 1/2) on the right work | 77.2% | - | - |
| gate: any claim (evidence or lead) on the right work | 88.7% | - | - |

## Latency (seconds, CPU)

| stage | p50 | p95 | max |
|---|---|---|---|
| g0_normalize | 0.05 | 0.28 | 0.40 |
| g1_retrieve | 1.27 | 1.84 | 11.49 |
| g2_verify | 6.40 | 12.58 | 17.71 |
| g3_dense | 2.08 | 4.55 | 14.17 |
| g4_classify | 0.00 | 0.00 | 0.03 |
| candidates_wall | 3.39 | 5.52 | 8.04 |
| g5_evidence | 0.00 | 0.00 | 0.00 |
| total | 4.90 | 7.10 | 17.91 |

Candidates verified per check: median 5, max 6. g2-g4 are sums over candidates; `candidates_wall` is the elapsed time (they run concurrently).

Per-candidate metrics: `per_candidate.csv`. Every false-evidence case, false lead and missed positive: `failures.csv`.
