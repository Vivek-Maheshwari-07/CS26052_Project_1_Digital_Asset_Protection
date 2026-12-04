# Sealed blind run: results against the pre-registered expectations

v2.0.0 (frozen, config hash 105d1444...): 1400 checks, 0 errors; v1.3.0 reference: 1400 checks, 0 errors; paired checks: 1400; unrelated photographs (v2.0.0): 2000, 0 errors.

## 1. The seven pre-registered expectations

| # | expectation (from the protocol) | v2.0.0 | v1.3.0 reference | verdict |
|---|---|---|---|---|
| 1 | same-scene leave-one-out (160): false evidence at most 3% and 95% upper bound at most 6% | 6 (3.8%, upper 7.3%) | 6 (3.8%, upper 7.3%) | **FAIL** |
| 2 | real platform copies (160): evidence at least 90% for both, any claim 100% | evidence 94.4%, any 100.0% | evidence 96.9%, any 100.0% | **PASS** |
| 3 | collages (120): original found in at least 70% (v2.0.0) | 87.5% (105) | 33.3% (40) | **PASS** |
| 4 | single-photo edits (960): any claim no lower than v1.3.0; evidence within 5 points | any 905 vs 905; evidence 76.5% vs 82.5% | (reference) | **FAIL** (any claim PASS, evidence FAIL) |
| 5 | unrelated photographs (2000): zero false claims (evidence or lead), upper bound at most 0.15% | 0 false claims (0 evidence), upper 0.15% | (v1.3.0, earlier 2,000-photo run: 0) | **PASS** |
| 6 | latency: v2.0.0 median under 6 s on this CPU laptop | median 4.16 s, p95 7.02 s | median 3.48 s, p95 5.63 s | **PASS** |
| 7 | wrong-work evidence on the true-copy checks (1240): v2.0.0 not higher than v1.3.0 | 17 checks | 29 checks | **PASS** |

**Deploy rule (Addendum A): v2.0.0 is deployed only if expectations 1, 5, 6, 7 and the any-claim part of 4 hold: E1 FAIL, E5 PASS, E6 PASS, E7 PASS, E4 any-claim PASS -> v1.3.0 STAYS DEPLOYED (v2.0.0 is reported as a documented candidate).** Expectations 2 and 3 are reported either way.

## 2. By group (original found / evidence on the true work / any claim / no claim), v1.3.0 -> v2.0.0

| group | n | found | evidence | any claim | no claim | wrong-work evidence checks |
|---|---|---|---|---|---|---|
| platform | 160 | 160 -> 160 | 155 -> 151 | 160 -> 160 | 0 -> 0 | 4 -> 3 |
| degradation | 280 | 280 -> 280 | 209 -> 184 | 278 -> 278 | 2 -> 2 | 5 -> 5 |
| stacked | 400 | 396 -> 396 | 327 -> 310 | 357 -> 357 | 43 -> 43 | 11 -> 8 |
| overlay | 280 | 280 -> 280 | 256 -> 240 | 270 -> 270 | 10 -> 10 | 7 -> 1 |
| collage | 120 | 40 -> 105 | 28 -> 61 | 36 -> 94 | 84 -> 26 | 2 -> 0 |
| same-scene (negatives) | 160 | false evidence 6 -> 6 | any false claim 17 -> 17 | leads only 11 -> 11 | | |

## 3. By recipe (evidence on the true work / any claim / original found), v1.3.0 -> v2.0.0

| recipe | n | evidence | any claim | found |
|---|---|---|---|---|
| o07_collage_2up | 40 | 18 -> 27 | 22 -> 36 | 26 -> 40 |
| o08_collage_4grid | 40 | 9 -> 27 | 12 -> 35 | 12 -> 40 |
| o09_picture_in_pic | 40 | 1 -> 7 | 2 -> 23 | 2 -> 25 |
| blur_s1 | 40 | 32 -> 30 | 40 -> 40 | 40 -> 40 |
| blur_s2 | 40 | 20 -> 10 | 40 -> 40 | 40 -> 40 |
| jpeg_q15 | 40 | 38 -> 37 | 40 -> 40 | 40 -> 40 |
| jpeg_q5 | 40 | 12 -> 7 | 38 -> 38 | 40 -> 40 |
| noise_s2 | 40 | 39 -> 38 | 40 -> 40 | 40 -> 40 |
| resize_10 | 40 | 30 -> 24 | 40 -> 40 | 40 -> 40 |
| resize_25 | 40 | 38 -> 38 | 40 -> 40 | 40 -> 40 |
| o01_caption_bar | 40 | 38 -> 38 | 38 -> 38 | 40 -> 40 |
| o03_watermark_tile | 40 | 38 -> 33 | 38 -> 38 | 40 -> 40 |
| o04_logo_corner | 40 | 35 -> 28 | 38 -> 38 | 40 -> 40 |
| o05_border_frame | 40 | 39 -> 39 | 40 -> 40 | 40 -> 40 |
| o06_stickers | 40 | 37 -> 37 | 38 -> 38 | 40 -> 40 |
| o10_blur_region | 40 | 36 -> 35 | 40 -> 40 | 40 -> 40 |
| o11_redaction_box | 40 | 33 -> 30 | 38 -> 38 | 40 -> 40 |
| facebook_low | 80 | 75 -> 73 | 80 -> 80 | 80 -> 80 |
| whatsapp | 80 | 80 -> 78 | 80 -> 80 | 80 -> 80 |
| s01_social_crop | 40 | 33 -> 32 | 33 -> 33 | 40 -> 40 |
| s02_rot90_jpeg | 40 | 38 -> 38 | 38 -> 38 | 40 -> 40 |
| s03_mirror_crop_bright | 40 | 37 -> 35 | 37 -> 37 | 40 -> 40 |
| s04_straighten | 40 | 39 -> 39 | 39 -> 39 | 40 -> 40 |
| s05_thumb_filter | 40 | 29 -> 25 | 40 -> 40 | 40 -> 40 |
| s06_small_region | 40 | 28 -> 28 | 28 -> 28 | 37 -> 37 |
| s07_gray_crop | 40 | 37 -> 37 | 37 -> 37 | 40 -> 40 |
| s08_chat_chain | 40 | 39 -> 39 | 40 -> 40 | 40 -> 40 |
| s09_rot_mirror_resize | 40 | 35 -> 33 | 38 -> 38 | 40 -> 40 |
| s10_heavy | 40 | 12 -> 4 | 27 -> 27 | 39 -> 39 |

## 4. Paired transitions on the true-copy checks (the claim on the true work), v1.3.0 -> v2.0.0

| v1.3.0 | v2.0.0 | checks |
|---|---|---|
| evidence | evidence | 913 |
| lead | lead | 126 |
| none | none | 81 |
| evidence | lead | 62 |
| none | evidence | 33 |
| none | lead | 25 |

## 5. Same-scene false evidence by phone

| phone | checks | v1.3.0 false evidence | v2.0.0 false evidence |
|---|---|---|---|
| D15 | 40 | 2 | 2 |
| D27 | 40 | 4 | 4 |
| D28 | 40 | 0 | 0 |
| D31 | 40 | 0 | 0 |

## 6. Timings

v2.0.0 blind: median 4.16 s, p95 7.02 s; v1.3.0 blind: median 3.48 s, p95 5.63 s; v2.0.0 on the 2,000 unrelated photographs: median 2.55 s, p95 4.31 s.
