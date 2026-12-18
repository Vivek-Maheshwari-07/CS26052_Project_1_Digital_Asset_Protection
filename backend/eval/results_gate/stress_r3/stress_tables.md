# Stress test tables (360 edited registered works, 80 decoys)

| edit | expected | n | evidence | lead | miss | wrong work | met? | grades seen on true work |
|---|---|---|---|---|---|---|---|---|
| r01_photo_of_screen | L | 15 | 7 | 8 | 0 | 0 | yes | AI_DERIVATIVE 8, TIER1 7 |
| r02_insta_screenshot | E | 15 | 8 | 7 | 0 | 0 | **no** | TIER1 8, AI_DERIVATIVE 5, RELATED_DIFFERENT_CAPTURE 2 |
| r03_crop_10pct | E | 15 | 10 | 0 | 5 | 0 | **no** | TIER1 10 |
| r04_crop_4pct | L | 15 | 6 | 4 | 5 | 0 | **no** | TIER1 6, AI_DERIVATIVE 2, RELATED_DIFFERENT_CAPTURE 2 |
| r05_rotate_17 | E | 15 | 15 | 0 | 0 | 0 | yes | TIER1 15 |
| r06_rotate_45_canvas | E | 15 | 10 | 5 | 0 | 0 | **no** | TIER1 10, AI_DERIVATIVE 5 |
| r07_stretch_aspect | E | 15 | 10 | 5 | 0 | 0 | **no** | TIER1 10, RELATED_DIFFERENT_CAPTURE 5 |
| r08_hue_180 | E | 15 | 13 | 2 | 0 | 0 | yes | TIER1 13, RELATED_DIFFERENT_CAPTURE 2 |
| r09_negative | X | 15 | 0 | 0 | 15 | 0 | yes |  |
| r10_posterize | L | 15 | 2 | 13 | 0 | 0 | yes | AI_DERIVATIVE 11, RELATED_DIFFERENT_CAPTURE 2, TIER1 2 |
| r11_vintage | E | 15 | 0 | 15 | 0 | 0 | **no** | RELATED_DIFFERENT_CAPTURE 10, AI_DERIVATIVE 5 |
| r12_pixelate_8 | L | 15 | 1 | 14 | 0 | 0 | yes | RELATED_DIFFERENT_CAPTURE 14, TIER1 1 |
| r13_meme_text | E | 15 | 0 | 15 | 0 | 0 | **no** | RELATED_DIFFERENT_CAPTURE 12, AI_DERIVATIVE 3 |
| r14_cartoon | L | 15 | 0 | 0 | 15 | 0 | **no** |  |
| r15_tiny_upscaled | L | 15 | 4 | 11 | 0 | 0 | yes | RELATED_DIFFERENT_CAPTURE 11, TIER1 4 |
| r16_mirror_rot_crop | E | 15 | 13 | 2 | 0 | 0 | yes | TIER1 13, AI_DERIVATIVE 2 |
| r17_recompress_x10 | E | 15 | 1 | 14 | 0 | 0 | **no** | AI_DERIVATIVE 11, RELATED_DIFFERENT_CAPTURE 3, TIER1 1 |
| r18_lowlight | E | 15 | 1 | 14 | 0 | 0 | **no** | AI_DERIVATIVE 11, RELATED_DIFFERENT_CAPTURE 3, TIER1 1 |
| r19_gray_clahe | E | 15 | 0 | 15 | 0 | 0 | **no** | RELATED_DIFFERENT_CAPTURE 10, AI_DERIVATIVE 5 |
| r20_tile_3x3 | L | 15 | 0 | 0 | 15 | 0 | **no** |  |
| r21_halves_swapped | L | 15 | 12 | 0 | 3 | 0 | yes | TIER1 12 |
| r22_occlude_40 | E | 15 | 12 | 3 | 0 | 0 | yes | TIER1 12, RELATED_DIFFERENT_CAPTURE 3 |
| r23_story_blurfill | E | 15 | 7 | 7 | 1 | 0 | **no** | AI_DERIVATIVE 7, TIER1 7 |
| r24_print_and_photo | L | 15 | 1 | 14 | 0 | 0 | yes | AI_DERIVATIVE 11, RELATED_DIFFERENT_CAPTURE 3, TIER1 1 |
| **all edits** | | 360 | 133 (37%) | 168 | 59 | 0 | | |

## Decoys (same subject, never registered): any claim is false

| edit | n | no claim | lead | evidence |
|---|---|---|---|---|
| native | 8 | 7 | 1 | 0 |
| r01_photo_of_screen | 3 | 3 | 0 | 0 |
| r02_insta_screenshot | 3 | 3 | 0 | 0 |
| r03_crop_10pct | 3 | 3 | 0 | 0 |
| r04_crop_4pct | 3 | 3 | 0 | 0 |
| r05_rotate_17 | 3 | 3 | 0 | 0 |
| r06_rotate_45_canvas | 3 | 3 | 0 | 0 |
| r07_stretch_aspect | 3 | 3 | 0 | 0 |
| r08_hue_180 | 3 | 3 | 0 | 0 |
| r09_negative | 3 | 3 | 0 | 0 |
| r10_posterize | 3 | 2 | 1 | 0 |
| r11_vintage | 3 | 3 | 0 | 0 |
| r12_pixelate_8 | 3 | 3 | 0 | 0 |
| r13_meme_text | 3 | 3 | 0 | 0 |
| r14_cartoon | 3 | 3 | 0 | 0 |
| r15_tiny_upscaled | 3 | 3 | 0 | 0 |
| r16_mirror_rot_crop | 3 | 3 | 0 | 0 |
| r17_recompress_x10 | 3 | 3 | 0 | 0 |
| r18_lowlight | 3 | 3 | 0 | 0 |
| r19_gray_clahe | 3 | 3 | 0 | 0 |
| r20_tile_3x3 | 3 | 3 | 0 | 0 |
| r21_halves_swapped | 3 | 3 | 0 | 0 |
| r22_occlude_40 | 3 | 3 | 0 | 0 |
| r23_story_blurfill | 3 | 3 | 0 | 0 |
| r24_print_and_photo | 3 | 3 | 0 | 0 |
| **all** | 80 | 78 | 2 | 0 |

## Every wrong-work claim and every false decoy claim

- decoy `decoy__native__hawamahal_05.jpg` -> hawamahal_00 RELATED_DIFFERENT_CAPTURE (lead)
- decoy `decoy__r10_posterize__hawamahal_05.jpg` -> hawamahal_00 RELATED_DIFFERENT_CAPTURE (lead)

Latency per check: median 4.2 s, p95 7.4 s, max 9.7 s (440 checks, CPU laptop).
