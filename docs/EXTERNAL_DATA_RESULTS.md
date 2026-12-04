# External-data results: real platform copies, print-and-scan, AI edits (Day 8-9, 28 Oct 2026)

Data: VISION subset (Facebook high/low, WhatsApp copies of native phone photos), Copydays strong, MagicBrush dev turn-1 pairs. Sources, licences and checksums: `THIRD_PARTY_DOWNLOADS.md`.
Gate: final configuration 1.3.0, unchanged. Results: `backend/eval/results_gate/20261028_platform/` (589 suspects, 890-work registry) and `.../20261028_magicbrush/` (72 suspects, 685-work registry). Datasets built by `backend/eval/make_platform_set.py` and `make_magicbrush_set.py`. Baselines on these sets: pending.

## Real platform copies and print-and-scan (gate)

| set | n | original retrieved | Tier 1 (evidence) | any claim |
|---|---|---|---|---|
| WhatsApp (VISION) | 120 | 100% | 100% | 100% |
| Facebook high (VISION) | 120 | 100% | 100% | 100% |
| Facebook low (VISION) | 120 | 100% | 79.2% (25 graded Tier 2) | 100% |
| Copydays strong | 229 | 92.1% | 25.8% | 74.2% |

Copydays strong (variants by file code 01/02/03/04/05: 157/62/8/1/1 images) is the hardest set: print-and-scan, paint and heavy blur. The work is identified for 74%, evidence for 26%, 18 images are not retrieved. That is a stated limit. The platform shares date from 2017 (VISION), not today's apps. Latency: median 3.7 s per check, p95 5.5 s (CPU).

## New weakness: false evidence on same-scene shots

10 evidence-grade claims on the wrong work (8 of 360 platform checks), all among three different photographs of the same hall by one phone (`vis_D03_0019`, `0027`, `0028`; different camera positions, pixel correlation about 0). The true work is also reported correctly. The wrong claims have clearly weaker agreement (high-pass correlation 0.76-0.83 against 0.99, flow 1.2-1.9 px against under 0.06, DINO similarity 0.70-0.75 against 0.999, inlier coverage 0.52-0.61 against 0.96-0.98) but pass the Tier 1 limits, because a shared planar poster and arch align well. Consequence for claims: "0 false evidence in 680 negatives" holds for that set but not for same-scene shots from one device. Not tuned away (v1.3.0 stays frozen); candidate fix for Phase 2: demote a weaker Tier 1 candidate when another candidate in the same check agrees far more strongly (dominance rule), and test it on this set held out.

## AI edits (MagicBrush, 72 pairs, 512 px)

The original is retrieved for 72 of 72. Labels in the manifest came from annotator mask coverage (rule fixed in advance), which turned out to be a poor, even inverted, proxy for how much the pixels changed (median changed-pixel fraction: ai_light 0.12, ai_medium 0.05, ai_heavy 0.03). Read the table by measured change instead (pixels whose grey value moved by more than 25 levels; an exploratory binning after seeing the results, not used for any tuning):

| changed pixels | n | evidence | lead only | no claim |
|---|---|---|---|---|
| under 5% | 36 | 35 | 1 | 0 |
| 5-15% | 22 | 6 | 16 | 0 |
| 15-30% | 11 | 0 | 11 | 0 |
| over 30% | 3 | 0 | 3 | 0 |

Reading: the gate always finds the source and either gives evidence (small edits) or a lead (larger edits); no AI edit ended with no claim. Evidence falls to zero once more than about 15% of the pixels change, which is the designed behaviour (pixel agreement is what evidence means). By the stored mask labels the rates are light 33% (n=6), medium 54%, heavy 66% evidence, which must not be quoted as "light edits are harder".
Limits: one generator family and instruction-based edits, 512 px COCO photographs, 72 pairs, no unrelated negatives in this run.

## Head-to-head with the five baselines (Day 9)

Baseline run: ackend/eval/results_baselines/20261028_external/ (gallery 962 works, 661 suspects, 2,000 held-out photos). Regenerate: docs/evidence/20261028_day9/head_to_head.py. Held-out false-positive rate at the 1% threshold: pHash 0.0%, PDQ 0.2%, CLIP 0.1%, DINOv2 0.1%, SSCD 0.2% (2,000 photos).



Baseline thresholds (orient3) set on 611 leave-one-out negatives: 1% FPR = pHash 0.844, PDQ 0.664, CLIP 0.922, DINOv2 0.889, SSCD 0.493

### Baselines at the 1% false-positive threshold

| set | n | pHash | PDQ | CLIP | DINOv2 | SSCD | gate evidence | gate any claim |
|---|---|---|---|---|---|---|---|---|
| whatsapp | 120 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| facebook_high | 120 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| facebook_low | 120 | 100.0% | 100.0% | 94.2% | 100.0% | 100.0% | 79.2% | 100.0% |
| copydays_strong | 229 | 3.5% | 7.9% | 3.5% | 11.8% | 41.0% | 25.8% | 74.2% |
| MagicBrush: <5% changed | 36 | 88.9% | 100.0% | 66.7% | 86.1% | 100.0% | 97.2% | 100.0% |
| MagicBrush: 5-15% | 22 | 40.9% | 95.5% | 18.2% | 50.0% | 100.0% | 27.3% | 100.0% |
| MagicBrush: >15% | 14 | 7.1% | 71.4% | 21.4% | 42.9% | 78.6% | 0.0% | 100.0% |

### Baselines at zero false positives on the 611 negatives

| set | n | pHash | PDQ | CLIP | DINOv2 | SSCD | gate evidence | gate any claim |
|---|---|---|---|---|---|---|---|---|
| whatsapp | 120 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| facebook_high | 120 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| facebook_low | 120 | 100.0% | 100.0% | 80.8% | 100.0% | 100.0% | 79.2% | 100.0% |
| copydays_strong | 229 | 3.5% | 3.5% | 2.2% | 2.6% | 20.5% | 25.8% | 74.2% |
| MagicBrush: <5% changed | 36 | 88.9% | 97.2% | 50.0% | 69.4% | 100.0% | 97.2% | 100.0% |
| MagicBrush: 5-15% | 22 | 40.9% | 59.1% | 18.2% | 36.4% | 100.0% | 27.3% | 100.0% |
| MagicBrush: >15% | 14 | 7.1% | 35.7% | 7.1% | 35.7% | 57.1% | 0.0% | 100.0% |

## Reading the head-to-head (Day 9)

- **Real platform copies are easy for everyone.** All five baselines detect 100% of WhatsApp and Facebook-high copies (CLIP 94% on Facebook low at the 1% threshold); the gate gives evidence for 100%, 100% and 79% and a claim for 100%. Recompression alone is not where the gate earns its place.
- **Print-and-scan / paint (Copydays strong) is hard for everyone.** SSCD detects 41% at the 1% threshold (20.5% at zero false positives); the other baselines 3 to 12%. The gate: evidence 25.8%, any claim 74.2%. At zero false positives the gate's evidence rate (25.8%) is slightly above SSCD (20.5%), but SSCD is clearly ahead of the gate's *evidence* at the 1% threshold, and the gate's any-claim figure mixes in leads (its false-lead rate was 0 of 2,000 held-out photos, but it is not measured here at an equal false-positive rate), so the 74% is not a like-for-like win.
- **AI edits (MagicBrush):** SSCD detects 100% of edits that change under 15% of the pixels and 78.6% above that; PDQ 100 / 95 / 71%. The gate's *evidence* falls to 0% once more than 15% of the pixels change (by design: it asks for pixel agreement), but it always finds the source and says "related, review needed" (any claim 100%).
- **This narrows the Day 7 sentence.** "The gate's evidence rate is above every baseline at every false-positive level" holds on the main dataset, where crops, rotations and screenshots decide the outcome. On recompression and local AI edits the strongest baselines (SSCD, PDQ) match or beat the gate's evidence rate. The accurate statement: the gate wins where geometry matters and gives checkable evidence; hashes and SSCD are at least as good at plain relatedness, in milliseconds. That is the cascade argument, now with data on both sides.
- **Threshold caveat.** These thresholds come from the 611 leave-one-out distractors only (this dataset has no labelled sibling negatives), so they are more permissive than Day 6's (SSCD 1% threshold 0.493 against 0.676 with the 70 labelled siblings included). That favours the baselines slightly in this table.
