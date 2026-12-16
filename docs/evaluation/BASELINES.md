# Baselines versus the gate (Day 4, 26 Oct 2026)

Question: how does the verification gate compare with the strongest open fingerprint methods on our dataset, using the same
gallery, labels and negatives? Raw output: `backend/eval/results_baselines/20261026_day4/` (`baselines_summary.md`,
`per_suspect_scores.csv`, `summary.json`, `roc.png`, cached descriptors). Re-derive with `scripts/reproduce.sh --baselines <dir>`.
Figure: `docs/figures/baselines_roc.png`.

## Setup

- Gallery: the 713 registered works used by the gate evaluation (100 originals + 613 distinct distractors).
- Queries: 1,399 test images (1,200 scripted edits, 13 byte-level copies, 41 WhatsApp copies, 75 AI edits, 20 same-scene siblings, 50 unrelated).
- Positives for the headline: copy + scripted + WhatsApp (1,254). AI edits are reported separately.
- Negatives (680): 20 siblings + 50 unrelated + 610 leave-one-out distractors (each distractor queried against the gallery without itself;
  3 left out because of an alias or a near-duplicate that the app itself would refuse). FPR resolution is 1/680.
- Methods: pHash (imagehash), PDQ (Meta, `pdqhash` 0.2.8), OpenCLIP ViT-B/32, DINOv2-small, SSCD `disc_mixup` (Meta). Sources and checksums:
  `docs/evaluation/THIRD_PARTY_DOWNLOADS.md`. Every method runs on a copy reduced to at most 1,024 px, on the same normalised pixels.
- Two readings: **plain** (the as-is view, how these tools are normally used) and **orient3** (best of as-is, mirrored, flipped: the
  freedom the gate's retrieval has). The text below uses orient3.
- A positive counts as **correctly detected** only if the best match is the true work and its score exceeds the threshold. Thresholds come
  from the negatives (no tuning on positives). The gate is a graded decision, shown as an operating point.

## Results (orient3)

| method | top-1 correct | recall@3 | AUC | TPR @ 1% FPR | TPR @ 0 false positives (680 negatives) | micro AP |
|---|---|---|---|---|---|---|
| pHash | 60.2% | 63.1% | 0.781 | 54.3% | 51.5% | 0.596 |
| PDQ | 60.7% | 62.3% | 0.770 | 57.7% | 53.3% | 0.602 |
| CLIP ViT-B/32 | 93.8% | 97.9% | 0.889 | 46.7% | 34.3% | 0.887 |
| DINOv2-small | 94.5% | 97.9% | 0.940 | 62.8% | 46.9% | 0.919 |
| **SSCD (disc_mixup)** | **96.2%** | 97.8% | **0.984** | **76.7%** | 44.6% | **0.954** |
| gate, evidence claim on the true work | 86.8% | (retrieved 99.7% of scripted edits) | n/a | n/a | **0 false evidence in the 680 negatives (95% upper bound 0.44%)** (Day 7) | n/a |

Where the thresholds are set at zero false positives on the 70 labelled negatives (the gate's own test), the baselines detect
34% (CLIP) to 54% (PDQ) of the positives; the gate's evidence grade detects 86.8% and any claim (evidence or lead) 95.6%.

## What the comparison says

1. **SSCD is the strongest baseline by a wide margin** on ranking quality (AUC 0.984, micro AP 0.954, top-1 96.2%), far above generic CLIP
   (0.889, 0.887, 93.8%). It confirms that a descriptor trained for copy detection is better than a general one.
2. **(Superseded by Day 7, see the last section: the gate is now measured on all 680 negatives.) The gate had not yet been shown to beat SSCD at the same false-positive rate.** The gate's 86.8% comes with only 70 negatives behind it
   (bound 4.2%); SSCD detects 76.7% at 1% false positives, 82.9% at 2% and 88.7% at 4.1% (the gate's own 95% bound is 4.2%), so at the top of the gate's possible false-positive range SSCD would be level with it. The deciding measurement is the gate
   on all 680 negatives (Day 7). Until then the honest statement is "comparable to or better than SSCD at a very low false-positive
   rate, not yet established".
3. **Where the gate is clearly ahead** (correct detection with zero false positives on the labelled negatives): crops (10%: 61% against 0% for every
   baseline; 30%: 90% against 0%; 50%: 96% against at most 3%), 90-degree rotation (95% against at most 3%), screenshots in a frame (95% against at most 47%). The
   baselines cannot match a small part of an image; geometric verification can. It is also the only method that separates same-scene
   siblings: SSCD scores 30% of the 20 siblings above its 1% threshold, DINOv2 20%, CLIP 15%, the gate called none evidence.
4. **Where the baselines are ahead:** *blur* (pHash and PDQ 100%, SSCD 80 to 98%, gate evidence 25%; the gate retrieves the original 100% of the time but fails to
   grade it as evidence); JPEG quality 10 (PDQ 100%, gate evidence 87%); *light AI edits* (PDQ 100% against the gate's 72% evidence; the gate gives a lead for the rest, so any
   claim is 100%). The gate's evidence grade is stricter by design (it wants pixel agreement), so a locally edited image can be "related"
   without being "evidence"; the table in `baselines_summary.md` shows both gate columns.
5. **Simple hashes are strong on photometric edits and useless on geometry.** pHash and PDQ are 100% on resize, JPEG, grayscale and blur, 0% on every crop and
   rotation; top-1 only about 60%. They are milliseconds, the gate is seconds.
6. **Medium and heavy AI edits:** no method detects them as evidence. The gate gives a lead for 40% of medium edits; the best baseline detects
   12% (PDQ) at zero false positives. Heavy edits: none.

## What it means for the plan

- The cascade idea is supported by data: hashes and SSCD are fast and good on photometric changes; the gate adds geometry, siblings and evidence.
  A blur rescue is cheap to try because three baselines already detect blur (Day 22): compare against a blur-matched version, and treat a strong SSCD or hash
  match plus credible geometry as a candidate for Tier 1 only if it keeps zero false evidence.
- SSCD as a retrieval or scoring stage (Day 16) is worth testing, but the gate's retrieval already includes the true work for 99.7% of scripted edits,
  so the gain would come from its score, not from recall.
- The 680-negative gate run (Day 7) is now the most important measurement for the claim.

## Caveats (read before quoting any number)

- Everything is on our own dataset. The gate's limits were tuned on its dev split; the baselines were not tuned, but their thresholds are set from the
  same negatives they are scored on, which favours them slightly. Both matter for how strongly to claim.
- The 610 leave-one-out distractor negatives are other works in the registry, not independent images; the only independent negatives are the 70 labelled ones.
- Positives with the true work retrieved at rank 1 are required for "correct detection"; a method that finds the right image at rank 2 gets no credit here
  (recall@3 is in the table).
- The gate's cost is time: seconds per check on a CPU laptop against milliseconds for hashes and about 0.1 to 0.3 s per view for the models. The latency
  figure is a separate deliverable (Day 14).
- The 1,024 px working copy and the 3-view reading are our choices, stated above; PDQ and pHash are normally run on full-size images.
- The extraction took 178 minutes of wall time because the laptop was asleep for part of it (about 2.3 s per image of CPU work).

## Day 6 addition: 2,000 held-out unrelated photos

Results folder: `backend/eval/results_baselines/20261026_day6/` (the Day 4 descriptors plus 2,000 more images, scored the same way).

- **The set:** 2,000 images drawn at random (seed 20261026) from COCO val2017 (everyday photographs, at most 640 px), kept byte for byte in
  `dataset_negatives/` (git-ignored). Source and checksum: `docs/evaluation/THIRD_PARTY_DOWNLOADS.md`. None had a near-duplicate in the gallery.
- **How they are used (and why):** as a **held-out** test. Every threshold is still set on the 680 negatives of Day 4 only; the new photos then
  measure the false-positive rate of those fixed thresholds. My first version pooled them into the thresholds; that lowered the 1% threshold,
  made almost every sibling look like a false positive and raised every detection rate (SSCD 76.7% to 87.5%), which is an artefact of mixing a
  large number of easy negatives, not an improvement. It was removed before any number was used. With the held-out method the Day 4 headline
  numbers reproduce exactly.
- **Result (orient3):** at the zero-false-positive threshold set on the 680 negatives, **0 of 2,000 photos are flagged by any of the five methods**;
  at the 1% threshold, 0 of 2,000 for every method except PDQ (4 of 2,000, 0.2%). With 0 of 2,000 the 95% upper bound on the false-positive
  rate for everyday unrelated photographs is 0.15%.
- **What it does and does not show:** unrelated everyday photographs are not a problem for any method; the false positives of fingerprint
  methods come from same-scene look-alikes (siblings), which this set does not contain, and from near-duplicates inside the registry.
  The set is the floor, not the hard case. It also gives the gate a fair test on Day 7: the same 2,000 images will be run through the gate and the
  false-evidence count reported with its bound (0 of 2,000 would bound the rate below 0.15% for unrelated photographs; the 70 labelled negatives
  remain the only hard ones).

## Day 7 addition: the gate on the same negatives

Gate runs: `backend/eval/results_gate/20261027_loo/` (612 registered distractors, each checked against the registry without itself) and
`.../20261027_negs/` (the 2,000 held-out photos). Both use the final configuration (1.3.0); only evaluation-side options were added
(`exclude_ids` in retrieval, never used by the app).

| negatives | n | false evidence (Tier 1) | 95% upper bound |
|---|---|---|---|
| labelled siblings and unrelated | 70 | 0 | 4.19% |
| leave-one-out registered distractors | 610 | 0 | 0.49% |
| **both together (the same 680 negatives that set the baselines' thresholds)** | **680** | **0** | **0.44%** |
| held-out unrelated photos | 2,000 | 0 | 0.15% (no false leads either) |

Two images had to be looked at by hand, and both were checked on the pixels:
- `dist_0257` and `dist_0263` are the **same photograph stored twice** with different file bytes (pHash and CLIP similarity 1.000, 3,191 matched points, residual 0.0,
  nothing changed). Tier 1 between them is correct. They are set aside as a genuine duplicate (new row in `dataset/work_aliases.csv`); the app's own duplicate rule would
  have refused the second one at registration. The baselines' leave-one-out set had already left both out (its near-duplicate filter).
- `dist_0060` and `dist_0816` are two different photographs of what looks like the same misty lake and trees (38 matched points, large pixel residual and flow). The gate gave a
  lead ("related image, review needed"), not evidence, which is the designed behaviour for the same scene shot twice.

**The comparison (orient3, correct detection):**

| false-positive level | pHash | PDQ | CLIP | DINOv2 | SSCD | gate (evidence) |
|---|---|---|---|---|---|---|
| zero observed | 51.5% | 53.3% | 34.3% | 46.9% | 44.6% | **86.8%** (0 of 680) |
| 0.44% (the gate's 95% upper bound) | 54.3% | 53.7% | 43.6% | 58.6% | **65.4%** | 86.8% |
| 1% | 54.3% | 57.7% | 46.7% | 62.8% | 76.7% | 86.8% |

Reading: **on this dataset, at every false-positive level the gate's evidence rate is above every baseline's.** SSCD, the strongest, needs about 5% false positives
to reach 93%. The statement "at least as good as SSCD at the same false-positive rate" is now supported here, with these caveats:
- The gate's limits were tuned on this dataset's dev split (held-out test split: 85.6% against 86.9% on dev); the baselines were not tuned, but their thresholds are chosen
  from the same negatives they are scored on, which favours them. The two effects work in opposite directions; neither is zero.
- "Correct detection" for a baseline means the best match is the true work with a score above the threshold; for the gate it means an evidence claim on the true work, which is a
  stricter and slower decision (seconds against milliseconds). They are different questions, not the same task.
- The gate's false-evidence bound uses 680 negatives of which only 70 are independent labelled images; the 610 distractors are other works of the same registry. The
  2,000 independent photos are an easy population. A broader independent hard-negative set (more same-scene pairs, other creators' look-alike art) would tighten the claim.
- The gate loses to simple hashes on blur and to some baselines on light AI edits (see the tables above); the comparison is about overall evidence at low false-positive
  rates, not about every edit type.

## Day 9 addition: real platform copies, print-and-scan, AI edits

Full tables and the reading are in docs/evaluation/EXTERNAL_DATA_RESULTS.md. In one line: on VISION Facebook/WhatsApp copies and MagicBrush AI edits the strongest baselines (SSCD, PDQ) match or beat the gate's evidence rate; on Copydays strong SSCD (41% at 1% FPR) is ahead of the gate's evidence (25.8%) but behind its any-claim figure (74.2%, not an equal-FPR comparison). The Day 7 statement that the gate is above every baseline therefore holds for the main dataset (geometry), not for recompression or local edits.


## Survey addition (1 Nov 2026): gate against the baselines on degraded, stacked and overlaid copies

Full table in docs/evaluation/FLAW_CATALOGUE.md. In short: SSCD and PDQ match the gate's *any claim* on blur, shrinking, JPEG, noise and overlays (about 100%) and beat the gate's *evidence* grade there (the gate withholds Tier 1 when pixel agreement is lost); the gate is clearly ahead on small cropped regions (any claim 87% against SSCD 3%), heavy stacked edits (90% against 23%) and collages (70% against 27% side by side); everybody fails on small insets. This supports a cascade (fingerprint first, gate for evidence and geometry).


## Blind-set addition (12 Nov 2026): the five baselines on the 1,400 blind checks

Run: `backend/eval/results_baselines/20261112_blind/` (exit code 0; 773-work gallery, 1,400 suspects, 2,000 held-out unrelated photos; same code and settings as the earlier baseline runs, no tuning; thresholds fixed on the 771 negatives, never on the 2,000). Checks in `docs/evidence/20261028_day9/blind_baselines_check.py` (output `blind_baselines_check.txt`): none of the 800 leave-one-out rows (160 suspects x 5 methods) matched its own source photo; the true-work score is minus infinity by construction.

Headline (orient3, correct detection = best match is the true work and its score clears the threshold):

| method | top-1 correct | recall@3 | AUC | TPR at 1% FPR | TPR at 0 false positives (771 negatives) |
|---|---|---|---|---|---|
| pHash | 61.5% | 66.5% | 0.779 | 53.4% | 0.0% |
| PDQ | 61.2% | 63.5% | 0.784 | 55.9% | 33.2% |
| CLIP ViT-B/32 | 85.7% | 89.3% | 0.783 | 28.5% | 7.7% |
| DINOv2-small | 87.8% | 89.6% | 0.844 | 54.7% | 36.5% |
| SSCD (disc_mixup) | 96.3% | 97.9% | 0.954 | 49.2% | 31.6% |

What it shows (read with the caveats above and below):
- **No false positives on the 2,000 unrelated photos for any method**, at either the 1% or the zero-false-positive threshold. Same floor as the gate (0 false claims of 2,000).
- **Collages and picture-in-picture: every baseline finds 0%** (o07, o08, o09), whereas the gate (v2.0.0) shows proof for 87.5% of the collage checks. This is the clearest structural difference: global descriptors and hashes cannot see a work that fills a quarter of the frame.
- **Heavy crops, rotations and small regions (s01, s02, s06, s09, s10): at most 12.5% for any method, mostly 0%** (the best cell is CLIP on the rotated JPEG, 12.5%). These are the limits stated in FLAW_CATALOGUE for the gate as well.
- **Platform copies:** pHash, PDQ, DINOv2 and SSCD catch 100% at 1% FPR; CLIP 82.5%. At zero false positives the picture changes: PDQ and DINOv2 98.8%, SSCD 83.8%, pHash 0%. The gate's evidence rate on the same copies is 94.4% (v2.0.0), because it demands pixel-level proof; the baselines only say "related".
- **Aggressive JPEG (q5), captions, borders and redaction boxes (o01, o05, o11):** the baselines are mixed (PDQ 100% on q5 and 72.5% on redaction boxes; SSCD 7.5% on q5, 12.5% on captions, 0% on borders, 67.5% on redaction boxes). No method is complete; compare the gate per edit in the blind results before quoting.
- **Same-scene photographs (the 160 labelled negatives):** 6 (pHash, PDQ, DINOv2) or 7 (CLIP, SSCD) of 160 score above the 1%-FPR threshold, i.e. every method also treats the three near-identical frame pairs as copies of one another. All five tools pick the partner frame as top-1 with scores 0.81 to 1.00. So the six false evidences of the gate are not a flaw peculiar to it; they reflect that the pairs were taken 0.1 to 3 seconds apart. Honest limit of this comparison: these thresholds are fixed so that about 1% of the 771 negatives exceed them, so 6 to 7 of 160 is largely built in; the point is which images they are, not how many.

Reading rule that still holds: the baselines answer "is this related to a registered work", the gate answers "can the pixel-level derivation be shown" and says why; they are not the same question, and the baselines are cheaper (milliseconds for the hashes against about 4 s per gate check). The gate's limits were tuned on the dev split, the baselines were not tuned at all. No claim of the best method anywhere is made; the claim is calibrated, checkable evidence with the limits stated.
