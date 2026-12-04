# Gate evaluation (2026-10-29T15:19:32)

300 suspects (0 errored) against a registry of 890 works. Gate config `59d26cfa7b1c`, pipeline 1.3.0.

## Alterations that must be caught (copy / classical / platform)

| relation | n | retrieved (in top-k) | Tier 1 (natural) | Tier 1/2 (natural) | any claim reported | evidence claim reported | evidence on WRONG work |
|---|---|---|---|---|---|---|---|
| classical | 300 | 99.3% | 78.0% | 96.3% | 96.3% | 78.0% | 2.7% |

### Per edit (worst first)

| edit | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| s10_heavy | 30 | 100.0% | 33.3% | 90.0% | graded_TIER2 x17; not_credible:insufficient_coverage x2 |
| s05_thumb_filter | 30 | 100.0% | 43.3% | 100.0% | graded_TIER2 x17 |
| s09_rot_mirror_resize | 30 | 96.7% | 66.7% | 96.7% | graded_TIER2 x9; not_retrieved x1 |
| s02_rot90_jpeg | 30 | 96.7% | 80.0% | 96.7% | graded_TIER2 x5; not_retrieved x1 |
| s08_chat_chain | 30 | 100.0% | 80.0% | 100.0% | graded_TIER2 x6 |
| s06_small_region | 30 | 100.0% | 83.3% | 86.7% | not_credible:not_enough_matches x3; graded_TIER2 x1 |
| s01_social_crop | 30 | 100.0% | 96.7% | 96.7% | not_credible:insufficient_coverage x1 |
| s07_gray_crop | 30 | 100.0% | 96.7% | 96.7% | not_credible:OpenCV(4.14.0) D:\a\opencv-python\opencv-python\opencv\modules\core\src\alloc.cpp:73: error: (-4:Insufficient memory) Failed to allocate 12582912 bytes in function 'cv::OutOfMemoryError'
 x1 |
| s03_mirror_crop_bright | 30 | 100.0% | 100.0% | 100.0% |  |
| s04_straighten | 30 | 100.0% | 100.0% | 100.0% |  |

### Per image category (worst first)

| category | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| stacked_D06 | 100 | 100.0% | 70.0% | 100.0% | graded_TIER2 x30 |
| stacked_D02 | 100 | 100.0% | 80.0% | 100.0% | graded_TIER2 x20 |
| stacked_D03 | 100 | 98.0% | 84.0% | 89.0% | graded_TIER2 x5; not_credible:insufficient_coverage x4 |

### Why positives were not Tier 1

| reason | count |
|---|---|
| graded_TIER2 | 55 |
| not_credible:insufficient_coverage | 4 |
| not_credible:not_enough_matches | 4 |
| not_retrieved | 2 |
| not_credible:OpenCV(4.14.0) D:\a\opencv-python\opencv-python\opencv\modules\core\src\alloc.cpp:73: error: (-4:Insufficient memory) Failed to allocate 12582912 bytes in function 'cv::OutOfMemoryError'
 | 1 |

## What must NOT be claimed as evidence (false-evidence rate, 95% upper bound)

| relation | n | false evidence claims | upper bound | natural Tier1/2 on any candidate | lead claims |
|---|---|---|---|---|---|
| **all negatives** | 0 | 0 (-) | <= nan% |  |  |

A *lead* on a sibling / same-template pair is acceptable (it asks a human to look); a lead on an `unrelated` image is a false lead.

## Gate vs classic fingerprint scores

Operating points as deployed (positives = copy/classical/platform):

| system | detects positives | fires on hard negatives | fires on unrelated |
|---|---|---|---|
| classic fused >= likely (0.996) | 46.0% | - | - |
| classic fused >= possible (0.27) | 89.7% | - | - |
| gate: evidence claim (Tier 1/2) on the right work | 78.0% | - | - |
| gate: any claim (evidence or lead) on the right work | 96.3% | - | - |

## Latency (seconds, CPU)

| stage | p50 | p95 | max |
|---|---|---|---|
| g0_normalize | 0.03 | 0.26 | 0.54 |
| g1_retrieve | 1.85 | 3.03 | 8.95 |
| g2_verify | 10.63 | 25.12 | 43.32 |
| g3_dense | 2.78 | 6.60 | 17.37 |
| g4_classify | 0.00 | 0.00 | 0.05 |
| candidates_wall | 5.55 | 9.19 | 12.97 |
| g5_evidence | 0.00 | 0.00 | 0.00 |
| total | 7.58 | 11.92 | 15.21 |

Candidates verified per check: median 5, max 6. g2-g4 are sums over candidates; `candidates_wall` is the elapsed time (they run concurrently).

## Problems during the run

| warning | count |
|---|---|
| candidate vis_D03_0038 failed | 1 |

Per-candidate metrics: `per_candidate.csv`. Every false-evidence case, false lead and missed positive: `failures.csv`.
