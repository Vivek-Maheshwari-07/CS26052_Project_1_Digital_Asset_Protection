# Baselines versus the gate (2026-11-01T12:30:00)

Gallery 890 works; 1110 suspects; relations {'classical': 1110}.
Negatives: 0 siblings + 0 unrelated + 611 leave-one-out distractors (2 distractor queries left out because of an alias or a near-duplicate in the gallery) = 611 negatives, which set every threshold. FPR resolution of the thresholds is 1/611.

Correct detection = the best match is the true work and its score exceeds the threshold; thresholds are set from the negatives.

## Headline, plain (as-is view only; how these tools are normally used)

| method | top-1 correct | recall@3 | AUC | TPR @ 1% FPR | TPR @ 0.1% FPR | TPR @ 0 false positives (all 611 negatives) | TPR @ 0 false positives (the 0 labelled negatives, the gate's own test) | micro AP |
|---|---|---|---|---|---|---|---|---|
| pHash | 69.1% | 71.7% | 0.826 | 63.0% | 61.4% | 61.4% | - | 0.686 |
| PDQ | 67.8% | 69.5% | 0.819 | 65.3% | 64.1% | 64.1% | - | 0.674 |
| CLIP ViT-B/32 | 88.8% | 93.0% | 0.813 | 45.5% | 39.1% | 39.1% | - | 0.829 |
| DINOv2-small | 91.6% | 93.9% | 0.878 | 71.6% | 61.8% | 61.8% | - | 0.891 |
| SSCD (disc_mixup) | 97.6% | 98.6% | 0.979 | 87.6% | 84.0% | 84.0% | - | 0.972 |

## Headline, orient3 (best of as-is, mirrored, flipped)

| method | top-1 correct | recall@3 | AUC | TPR @ 1% FPR | TPR @ 0.1% FPR | TPR @ 0 false positives (all 611 negatives) | TPR @ 0 false positives (the 0 labelled negatives, the gate's own test) | micro AP |
|---|---|---|---|---|---|---|---|---|
| pHash | 68.6% | 71.4% | 0.822 | 61.4% | 61.4% | 61.4% | - | 0.681 |
| PDQ | 67.3% | 68.9% | 0.802 | 65.2% | 64.1% | 64.1% | - | 0.669 |
| CLIP ViT-B/32 | 88.4% | 92.2% | 0.831 | 46.2% | 39.7% | 39.7% | - | 0.837 |
| DINOv2-small | 91.5% | 93.7% | 0.881 | 72.3% | 61.7% | 61.7% | - | 0.892 |
| SSCD (disc_mixup) | 97.7% | 98.5% | 0.978 | 87.6% | 84.1% | 84.1% | - | 0.973 |

## Negatives above the 1% threshold, by kind (orient3)

| method | same-scene siblings | unrelated | leave-one-out distractors |
|---|---|---|---|
| pHash | - | - | 0.0% |
| PDQ | - | - | 0.7% |
| CLIP ViT-B/32 | - | - | 0.8% |
| DINOv2-small | - | - | 1.0% |
| SSCD (disc_mixup) | - | - | 1.0% |

## Correct detection at 1% FPR by edit, plain

| edit / relation | n | pHash | PDQ | CLIP ViT-B/32 | DINOv2-small | SSCD (disc_mixup) |
|---|---|---|---|---|---|---|
| blur_s1 | 30 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| blur_s2 | 30 | 100.0% | 100.0% | 70.0% | 100.0% | 100.0% |
| blur_s3 | 30 | 100.0% | 100.0% | 0.0% | 66.7% | 100.0% |
| jpeg_q10 | 30 | 100.0% | 100.0% | 73.3% | 96.7% | 100.0% |
| jpeg_q15 | 30 | 100.0% | 100.0% | 83.3% | 100.0% | 100.0% |
| jpeg_q30 | 30 | 100.0% | 100.0% | 96.7% | 100.0% | 100.0% |
| jpeg_q5 | 30 | 100.0% | 100.0% | 36.7% | 60.0% | 93.3% |
| jpeg_q50 | 30 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| noise_s1 | 30 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| noise_s2 | 30 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| noise_s3 | 30 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| o01_caption_bar | 30 | 6.7% | 3.3% | 16.7% | 93.3% | 100.0% |
| o02_text_overlay | 30 | 100.0% | 100.0% | 3.3% | 96.7% | 100.0% |
| o03_watermark_tile | 30 | 96.7% | 100.0% | 23.3% | 100.0% | 100.0% |
| o04_logo_corner | 30 | 90.0% | 100.0% | 0.0% | 100.0% | 100.0% |
| o05_border_frame | 30 | 0.0% | 6.7% | 30.0% | 96.7% | 100.0% |
| o06_stickers | 30 | 93.3% | 100.0% | 13.3% | 90.0% | 100.0% |
| o07_collage_2up | 30 | 0.0% | 0.0% | 0.0% | 0.0% | 26.7% |
| o08_collage_4grid | 30 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| o09_picture_in_pic | 30 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| o10_blur_region | 30 | 100.0% | 100.0% | 36.7% | 86.7% | 100.0% |
| o11_redaction_box | 30 | 40.0% | 100.0% | 23.3% | 96.7% | 100.0% |
| resize_10 | 30 | 100.0% | 100.0% | 20.0% | 93.3% | 100.0% |
| resize_15 | 30 | 100.0% | 100.0% | 86.7% | 100.0% | 100.0% |
| resize_25 | 30 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| resize_35 | 30 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| resize_50 | 30 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| s01_social_crop | 30 | 0.0% | 0.0% | 6.7% | 10.0% | 93.3% |
| s02_rot90_jpeg | 30 | 0.0% | 0.0% | 16.7% | 10.0% | 100.0% |
| s03_mirror_crop_bright | 30 | 0.0% | 0.0% | 46.7% | 46.7% | 100.0% |
| s04_straighten | 30 | 3.3% | 6.7% | 96.7% | 90.0% | 100.0% |
| s05_thumb_filter | 30 | 100.0% | 100.0% | 10.0% | 96.7% | 100.0% |
| s06_small_region | 30 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| s07_gray_crop | 30 | 0.0% | 0.0% | 0.0% | 16.7% | 100.0% |
| s08_chat_chain | 30 | 100.0% | 100.0% | 83.3% | 100.0% | 100.0% |
| s09_rot_mirror_resize | 30 | 0.0% | 0.0% | 10.0% | 3.3% | 100.0% |
| s10_heavy | 30 | 0.0% | 0.0% | 0.0% | 0.0% | 26.7% |

## Correct detection at 1% FPR by edit, orient3

| edit / relation | n | pHash | PDQ | CLIP ViT-B/32 | DINOv2-small | SSCD (disc_mixup) |
|---|---|---|---|---|---|---|
| blur_s1 | 30 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| blur_s2 | 30 | 100.0% | 100.0% | 73.3% | 100.0% | 100.0% |
| blur_s3 | 30 | 100.0% | 100.0% | 0.0% | 66.7% | 100.0% |
| jpeg_q10 | 30 | 100.0% | 100.0% | 73.3% | 93.3% | 100.0% |
| jpeg_q15 | 30 | 100.0% | 100.0% | 83.3% | 100.0% | 100.0% |
| jpeg_q30 | 30 | 100.0% | 100.0% | 96.7% | 100.0% | 100.0% |
| jpeg_q5 | 30 | 100.0% | 100.0% | 36.7% | 60.0% | 93.3% |
| jpeg_q50 | 30 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| noise_s1 | 30 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| noise_s2 | 30 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| noise_s3 | 30 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| o01_caption_bar | 30 | 0.0% | 3.3% | 20.0% | 93.3% | 100.0% |
| o02_text_overlay | 30 | 96.7% | 100.0% | 3.3% | 96.7% | 100.0% |
| o03_watermark_tile | 30 | 96.7% | 100.0% | 23.3% | 100.0% | 100.0% |
| o04_logo_corner | 30 | 76.7% | 100.0% | 0.0% | 100.0% | 100.0% |
| o05_border_frame | 30 | 0.0% | 6.7% | 30.0% | 93.3% | 100.0% |
| o06_stickers | 30 | 80.0% | 100.0% | 13.3% | 90.0% | 100.0% |
| o07_collage_2up | 30 | 0.0% | 0.0% | 0.0% | 0.0% | 26.7% |
| o08_collage_4grid | 30 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| o09_picture_in_pic | 30 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| o10_blur_region | 30 | 100.0% | 100.0% | 36.7% | 86.7% | 100.0% |
| o11_redaction_box | 30 | 16.7% | 100.0% | 23.3% | 96.7% | 100.0% |
| resize_10 | 30 | 100.0% | 100.0% | 20.0% | 93.3% | 100.0% |
| resize_15 | 30 | 100.0% | 100.0% | 90.0% | 100.0% | 100.0% |
| resize_25 | 30 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| resize_35 | 30 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| resize_50 | 30 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| s01_social_crop | 30 | 0.0% | 0.0% | 6.7% | 10.0% | 93.3% |
| s02_rot90_jpeg | 30 | 0.0% | 0.0% | 20.0% | 10.0% | 100.0% |
| s03_mirror_crop_bright | 30 | 3.3% | 3.3% | 53.3% | 70.0% | 100.0% |
| s04_straighten | 30 | 3.3% | 0.0% | 96.7% | 90.0% | 100.0% |
| s05_thumb_filter | 30 | 100.0% | 100.0% | 10.0% | 96.7% | 100.0% |
| s06_small_region | 30 | 0.0% | 0.0% | 0.0% | 0.0% | 3.3% |
| s07_gray_crop | 30 | 0.0% | 0.0% | 0.0% | 16.7% | 100.0% |
| s08_chat_chain | 30 | 100.0% | 100.0% | 86.7% | 100.0% | 100.0% |
| s09_rot_mirror_resize | 30 | 0.0% | 0.0% | 13.3% | 10.0% | 100.0% |
| s10_heavy | 30 | 0.0% | 0.0% | 0.0% | 0.0% | 23.3% |

## Correct detection with zero false positives on the labelled negatives, orient3 (the gate's own test: 0 of 70)

| edit / relation | n | pHash | PDQ | CLIP ViT-B/32 | DINOv2-small | SSCD (disc_mixup) |
|---|---|---|---|---|---|---|
| blur_s1 | 30 | - | - | - | - | - |
| blur_s2 | 30 | - | - | - | - | - |
| blur_s3 | 30 | - | - | - | - | - |
| jpeg_q10 | 30 | - | - | - | - | - |
| jpeg_q15 | 30 | - | - | - | - | - |
| jpeg_q30 | 30 | - | - | - | - | - |
| jpeg_q5 | 30 | - | - | - | - | - |
| jpeg_q50 | 30 | - | - | - | - | - |
| noise_s1 | 30 | - | - | - | - | - |
| noise_s2 | 30 | - | - | - | - | - |
| noise_s3 | 30 | - | - | - | - | - |
| o01_caption_bar | 30 | - | - | - | - | - |
| o02_text_overlay | 30 | - | - | - | - | - |
| o03_watermark_tile | 30 | - | - | - | - | - |
| o04_logo_corner | 30 | - | - | - | - | - |
| o05_border_frame | 30 | - | - | - | - | - |
| o06_stickers | 30 | - | - | - | - | - |
| o07_collage_2up | 30 | - | - | - | - | - |
| o08_collage_4grid | 30 | - | - | - | - | - |
| o09_picture_in_pic | 30 | - | - | - | - | - |
| o10_blur_region | 30 | - | - | - | - | - |
| o11_redaction_box | 30 | - | - | - | - | - |
| resize_10 | 30 | - | - | - | - | - |
| resize_15 | 30 | - | - | - | - | - |
| resize_25 | 30 | - | - | - | - | - |
| resize_35 | 30 | - | - | - | - | - |
| resize_50 | 30 | - | - | - | - | - |
| s01_social_crop | 30 | - | - | - | - | - |
| s02_rot90_jpeg | 30 | - | - | - | - | - |
| s03_mirror_crop_bright | 30 | - | - | - | - | - |
| s04_straighten | 30 | - | - | - | - | - |
| s05_thumb_filter | 30 | - | - | - | - | - |
| s06_small_region | 30 | - | - | - | - | - |
| s07_gray_crop | 30 | - | - | - | - | - |
| s08_chat_chain | 30 | - | - | - | - | - |
| s09_rot_mirror_resize | 30 | - | - | - | - | - |
| s10_heavy | 30 | - | - | - | - | - |

Note the different questions: a baseline answers "is this image related to a registered work"; the gate's evidence grade answers "can the pixel-level derivation be shown", which is stricter (a locally edited image can be related without being pixel evidence).

## Reading this honestly

- Baselines use their usual settings with no tuning; the gate's limits were tuned on the dev split of this dataset, so the gate has a data advantage.
- The gate's cost is time (seconds per check) against milliseconds for hashes; see the latency figure (Day 14).
- Negatives other than the 70 labelled ones are leave-one-out distractors: they are other works in the registry, not independent images.
- These are results on our own dataset; a public benchmark comparison is a separate step.
