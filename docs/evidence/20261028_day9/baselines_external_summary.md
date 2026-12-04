# Baselines versus the gate (2026-10-28T17:27:20)

Gallery 962 works; 661 suspects; relations {'platform': 360, 'classical': 229, 'ai_heavy': 29, 'ai_medium': 37, 'ai_light': 6}.
Negatives: 0 siblings + 0 unrelated + 611 leave-one-out distractors (2 distractor queries left out because of an alias or a near-duplicate in the gallery) = 611 negatives, which set every threshold. Held out: 2000 extra unrelated photos (0 left out as near-duplicates of a gallery work); thresholds are never fitted on them. FPR resolution of the thresholds is 1/611.

Correct detection = the best match is the true work and its score exceeds the threshold; thresholds are set from the negatives.

## Headline, plain (as-is view only; how these tools are normally used)

| method | top-1 correct | recall@3 | AUC | TPR @ 1% FPR | TPR @ 0.1% FPR | TPR @ 0 false positives (all 611 negatives) | TPR @ 0 false positives (the 0 labelled negatives, the gate's own test) | micro AP |
|---|---|---|---|---|---|---|---|---|
| pHash | 66.6% | 68.9% | 0.815 | 63.0% | 62.5% | 62.5% | - | 0.661 |
| PDQ | 66.0% | 66.7% | 0.803 | 64.5% | 62.5% | 62.5% | - | 0.659 |
| CLIP ViT-B/32 | 87.3% | 91.5% | 0.807 | 61.1% | 57.6% | 57.6% | - | 0.797 |
| DINOv2-small | 91.0% | 94.9% | 0.862 | 65.9% | 62.1% | 62.1% | - | 0.850 |
| SSCD (disc_mixup) | 96.3% | 97.3% | 0.957 | 76.7% | 69.1% | 69.1% | - | 0.948 |

## Headline, orient3 (best of as-is, mirrored, flipped)

| method | top-1 correct | recall@3 | AUC | TPR @ 1% FPR | TPR @ 0.1% FPR | TPR @ 0 false positives (all 611 negatives) | TPR @ 0 false positives (the 0 labelled negatives, the gate's own test) | micro AP |
|---|---|---|---|---|---|---|---|---|
| pHash | 65.5% | 69.4% | 0.806 | 62.5% | 62.5% | 62.5% | - | 0.652 |
| PDQ | 65.9% | 66.2% | 0.798 | 64.2% | 62.5% | 62.5% | - | 0.657 |
| CLIP ViT-B/32 | 86.8% | 90.8% | 0.811 | 61.3% | 58.1% | 58.1% | - | 0.796 |
| DINOv2-small | 90.7% | 94.1% | 0.864 | 65.7% | 62.1% | 62.1% | - | 0.848 |
| SSCD (disc_mixup) | 96.1% | 97.1% | 0.957 | 77.1% | 69.1% | 69.1% | - | 0.947 |

## Negatives above the 1% threshold, by kind (orient3)

| method | same-scene siblings | unrelated | leave-one-out distractors | held-out extra photos |
|---|---|---|---|---|
| pHash | - | - | 0.0% | 0.0% |
| PDQ | - | - | 0.7% | 0.2% |
| CLIP ViT-B/32 | - | - | 0.8% | 0.1% |
| DINOv2-small | - | - | 1.0% | 0.1% |
| SSCD (disc_mixup) | - | - | 1.0% | 0.2% |

## False positives on 2000 held-out unrelated photos, with thresholds fixed on the 611 other negatives (orient3)

| method | above the 1% threshold | above the zero-false-positive threshold |
|---|---|---|
| pHash | 0.0% | 0 of 2000 (0.0%) |
| PDQ | 0.2% | 0 of 2000 (0.0%) |
| CLIP ViT-B/32 | 0.1% | 2 of 2000 (0.1%) |
| DINOv2-small | 0.1% | 2 of 2000 (0.1%) |
| SSCD (disc_mixup) | 0.2% | 4 of 2000 (0.2%) |

These photos were not used to choose any threshold, so these rates are unbiased estimates for everyday photographs. They are an easier population than the dataset (no art, logos or siblings), so they show the floor, not the hard cases.

## Correct detection at 1% FPR by edit, plain

| edit / relation | n | pHash | PDQ | CLIP ViT-B/32 | DINOv2-small | SSCD (disc_mixup) |
|---|---|---|---|---|---|---|
| copydays_strong | 229 | 4.8% | 8.7% | 3.5% | 12.2% | 40.2% |
| platform | 360 | 100.0% | 100.0% | 97.8% | 100.0% | 100.0% |
| ai_light | 6 | 33.3% | 66.7% | 16.7% | 33.3% | 66.7% |
| ai_medium | 37 | 70.3% | 97.3% | 35.1% | 70.3% | 100.0% |
| ai_heavy | 29 | 79.3% | 93.1% | 37.9% | 69.0% | 96.6% |

## Correct detection at 1% FPR by edit, orient3

| edit / relation | n | pHash | PDQ | CLIP ViT-B/32 | DINOv2-small | SSCD (disc_mixup) |
|---|---|---|---|---|---|---|
| copydays_strong | 229 | 3.5% | 7.9% | 3.5% | 11.8% | 41.0% |
| platform | 360 | 100.0% | 100.0% | 98.1% | 100.0% | 100.0% |
| ai_light | 6 | 33.3% | 66.7% | 16.7% | 33.3% | 66.7% |
| ai_medium | 37 | 59.5% | 97.3% | 48.6% | 70.3% | 100.0% |
| ai_heavy | 29 | 62.1% | 93.1% | 41.4% | 69.0% | 96.6% |

## Correct detection with zero false positives on the labelled negatives, orient3 (the gate's own test: 0 of 70)

| edit / relation | n | pHash | PDQ | CLIP ViT-B/32 | DINOv2-small | SSCD (disc_mixup) |
|---|---|---|---|---|---|---|
| copydays_strong | 229 | - | - | - | - | - |
| platform | 360 | - | - | - | - | - |
| ai_light | 6 | - | - | - | - | - |
| ai_medium | 37 | - | - | - | - | - |
| ai_heavy | 29 | - | - | - | - | - |

Note the different questions: a baseline answers "is this image related to a registered work"; the gate's evidence grade answers "can the pixel-level derivation be shown", which is stricter (a locally edited image can be related without being pixel evidence).

## Reading this honestly

- Baselines use their usual settings with no tuning; the gate's limits were tuned on the dev split of this dataset, so the gate has a data advantage.
- The gate's cost is time (seconds per check) against milliseconds for hashes; see the latency figure (Day 14).
- Negatives other than the 70 labelled ones are leave-one-out distractors: they are other works in the registry, not independent images.
- These are results on our own dataset; a public benchmark comparison is a separate step.
