# Gate evaluation (2026-12-18T14:17:14)

440 suspects (0 errored) against a registry of 40 works. Gate config `c51c24467210`, pipeline 2.1.0.

## Alterations that must be caught (copy / classical / platform)

| relation | n | retrieved (in top-k) | Tier 1 (natural) | Tier 1/2 (natural) | any claim reported | evidence claim reported | evidence on WRONG work |
|---|---|---|---|---|---|---|---|
| classical | 360 | 100.0% | 36.9% | 57.8% | 83.6% | 36.9% | 2.5% |

### Per edit (worst first)

| edit | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| r09_negative | 15 | 100.0% | 0.0% | 0.0% | not_credible:not_enough_matches x15 |
| r11_vintage | 15 | 100.0% | 0.0% | 100.0% | graded_TIER2 x10; graded_AI_DERIVATIVE x5 |
| r19_gray_clahe | 15 | 100.0% | 0.0% | 100.0% | graded_TIER2 x9; graded_AI_DERIVATIVE x5 |
| r13_meme_text | 15 | 100.0% | 0.0% | 100.0% | graded_TIER2 x10; graded_AI_DERIVATIVE x3 |
| r14_cartoon | 15 | 100.0% | 0.0% | 0.0% | not_credible:not_enough_matches x15 |
| r20_tile_3x3 | 15 | 100.0% | 0.0% | 0.0% | not_credible:not_enough_inliers x13; not_credible:not_enough_matches x2 |
| r12_pixelate_8 | 15 | 100.0% | 6.7% | 100.0% | graded_TIER2 x14 |
| r17_recompress_x10 | 15 | 100.0% | 6.7% | 100.0% | graded_AI_DERIVATIVE x11; graded_TIER2 x3 |
| r18_lowlight | 15 | 100.0% | 6.7% | 100.0% | graded_AI_DERIVATIVE x11; graded_TIER2 x3 |
| r24_print_and_photo | 15 | 100.0% | 6.7% | 100.0% | graded_AI_DERIVATIVE x11; graded_TIER2 x3 |
| r10_posterize | 15 | 100.0% | 13.3% | 100.0% | graded_AI_DERIVATIVE x11; graded_TIER2 x2 |
| r15_tiny_upscaled | 15 | 100.0% | 26.7% | 100.0% | graded_TIER2 x11 |
| r04_crop_4pct | 15 | 100.0% | 40.0% | 66.7% | not_credible:not_enough_matches x5; graded_AI_DERIVATIVE x2 |
| r01_photo_of_screen | 15 | 100.0% | 46.7% | 100.0% | graded_AI_DERIVATIVE x8 |
| r23_story_blurfill | 15 | 100.0% | 46.7% | 93.3% | graded_AI_DERIVATIVE x7; not_credible:insufficient_coverage x1 |
| r02_insta_screenshot | 15 | 100.0% | 53.3% | 100.0% | graded_AI_DERIVATIVE x5; graded_RELATED_DIFFERENT_CAPTURE x2 |
| r03_crop_10pct | 15 | 100.0% | 66.7% | 66.7% | not_credible:not_enough_matches x3; not_credible:insufficient_coverage x2 |
| r06_rotate_45_canvas | 15 | 100.0% | 66.7% | 100.0% | graded_AI_DERIVATIVE x5 |
| r07_stretch_aspect | 15 | 100.0% | 66.7% | 100.0% | graded_TIER2 x5 |
| r21_halves_swapped | 15 | 100.0% | 80.0% | 80.0% | not_credible:insufficient_spread x3 |
| r22_occlude_40 | 15 | 100.0% | 80.0% | 100.0% | graded_TIER2 x3 |
| r08_hue_180 | 15 | 100.0% | 86.7% | 100.0% | graded_TIER2 x2 |
| r16_mirror_rot_crop | 15 | 100.0% | 86.7% | 100.0% | graded_AI_DERIVATIVE x2 |
| r05_rotate_17 | 15 | 100.0% | 100.0% | 100.0% |  |

### Per image category (worst first)

| category | n | retrieved | Tier 1 | any claim | main reasons for not Tier 1 |
|---|---|---|---|---|---|
| painting | 45 | 100.0% | 20.0% | 82.2% | graded_AI_DERIVATIVE x14; graded_TIER2 x13 |
| hawamahal | 43 | 100.0% | 27.9% | 88.4% | graded_AI_DERIVATIVE x15; graded_TIER2 x11 |
| eiffel | 45 | 100.0% | 33.3% | 84.4% | graded_AI_DERIVATIVE x14; graded_TIER2 x9 |
| beach | 48 | 100.0% | 33.3% | 72.9% | graded_AI_DERIVATIVE x9; graded_TIER2 x8 |
| tajmahal | 43 | 100.0% | 34.9% | 88.4% | graded_AI_DERIVATIVE x13; graded_TIER2 x9 |
| goldengate | 40 | 100.0% | 42.5% | 82.5% | graded_TIER2 x10; not_credible:not_enough_matches x7 |
| cat | 45 | 100.0% | 48.9% | 80.0% | graded_TIER2 x9; not_credible:not_enough_matches x6 |
| market | 51 | 100.0% | 52.9% | 90.2% | graded_AI_DERIVATIVE x13; graded_TIER2 x6 |

### Why positives were not Tier 1

| reason | count |
|---|---|
| graded_AI_DERIVATIVE | 86 |
| graded_TIER2 | 75 |
| not_credible:not_enough_matches | 40 |
| not_credible:not_enough_inliers | 13 |
| graded_RELATED_DIFFERENT_CAPTURE | 7 |
| not_credible:insufficient_coverage | 3 |
| not_credible:insufficient_spread | 3 |

## What must NOT be claimed as evidence (false-evidence rate, 95% upper bound)

| relation | n | false evidence claims | upper bound | natural Tier1/2 on any candidate | lead claims |
|---|---|---|---|---|---|
| hard_negative | 80 | 6 (7.5%) | <= 14.3% | 9 | 4 (5.0%) |
| **all negatives** | 80 | 6 (7.5%) | <= 14.3% |  |  |

A *lead* on a sibling / same-template pair is acceptable (it asks a human to look); a lead on an `unrelated` image is a false lead.

## Gate vs classic fingerprint scores

Positives = copy/classical/platform + ai_light/ai_medium (360); negatives = siblings, templates, hard and unrelated (80). TPR at a fixed false-positive rate on those negatives:

| score | TPR @ 1% FPR | TPR @ 0.1% FPR | n negatives |
|---|---|---|---|
| pHash | 0.0% | 0.0% | 80 |
| CLIP embedding | 5.6% | 0.0% | 80 |
| fused confidence | 6.4% | 0.0% | 80 |

Operating points as deployed (positives = copy/classical/platform):

| system | detects positives | fires on hard negatives | fires on unrelated |
|---|---|---|---|
| classic fused >= likely (0.996) | 53.3% | 16.2% | - |
| classic fused >= possible (0.27) | 84.2% | 66.2% | - |
| gate: evidence claim (Tier 1/2) on the right work | 36.9% | 7.5% | - |
| gate: any claim (evidence or lead) on the right work | 83.6% | 12.5% | - |

## Latency (seconds, CPU)

| stage | p50 | p95 | max |
|---|---|---|---|
| g0_normalize | 0.04 | 0.14 | 0.17 |
| g1_retrieve | 1.01 | 2.24 | 5.20 |
| g2_verify | 3.45 | 9.42 | 14.75 |
| g3_dense | 1.71 | 5.58 | 14.80 |
| g4_classify | 0.00 | 0.00 | 0.00 |
| candidates_wall | 2.77 | 5.65 | 7.49 |
| g5_evidence | 0.00 | 0.00 | 0.00 |
| total | 4.20 | 7.26 | 9.74 |

Candidates verified per check: median 4, max 6. g2-g4 are sums over candidates; `candidates_wall` is the elapsed time (they run concurrently).

Per-candidate metrics: `per_candidate.csv`. Every false-evidence case, false lead and missed positive: `failures.csv`.
