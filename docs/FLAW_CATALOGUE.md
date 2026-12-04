# Flaw catalogue (first draft, 28 Oct 2026)

Purpose: collect every weak point found by testing, with evidence, before changing the pipeline (v1.3.0 stays frozen). Fixes come after the survey ends (planned for Day 13) and are judged on a fresh blind set, because the images listed here are used up as a measure once we tune against them. Evidence files: `docs/evidence/20261028_day9/`, tables: `docs/EXTERNAL_DATA_RESULTS.md`.

Severity: A = wrong claim of evidence (hurts trust), B = misses a real copy, C = weaker grade than ideal.

| id | flaw | sev | how often (where measured) | evidence | suspected cause | candidate fix (to test later) |
|---|---|---|---|---|---|---|
| F1 | Same-scene shots from different camera positions get a Tier 1 claim on the wrong work | A | 4 claims on 3 photos of one hall; 3 of 277 originals (1.1%, 95% upper 2.8%) in leave-one-out, 8 of 360 platform checks; no other scene affected (276 of 277 clean) | `loo_pairs.txt`, `trio_same_hall_originals.png`, failures in `gate_platform_failures.csv` | a shared planar poster and arch align under one homography, and the Tier 1 limits are loose enough (hp_ncc 0.78-0.84, flow 1.2-1.5 px, DINO 0.70-0.75, coverage 0.52-0.64 pass) | dominance rule (demote a weaker candidate when another agrees far more strongly) and stricter coverage/flow limits for Tier 1; test on more same-scene data |
| F2 | Print-and-scan, paint and heavy blur copies (Copydays strong) get little evidence | B | evidence 25.8%, any claim 74.2%, original not retrieved for 18 of 229 (7.9%); SSCD 41% at 1% FPR | `gate_platform_summary.md`, `head_to_head.md` | pixel-level agreement is lost after printing/painting; retrieval misses 18 | looser Tier 2 route with calibrated grading; SSCD-assisted retrieval (Day 16 plan); learned matcher |
| F3 | Larger AI edits only get a lead | C | over 15% of pixels changed: 0 of 14 evidence, all leads; 5-15%: 6 of 22 evidence | `EXTERNAL_DATA_RESULTS.md` | evidence needs pixel agreement; design limit | keep as a stated limit; improve the lead's explanation, add localisation (Day 11) |
| F4 | Low-quality Facebook copies are graded Tier 2, not Tier 1 | C | 25 of 120 (21%), all still claimed | `gate_platform_summary.md` | heavy recompression lowers high-pass agreement | calibrate grading on recompressed pairs |
| F5 | Blurred copies are not graded as evidence | B | blur evidence 25% on the main set (Day 4) | `docs/BASELINES.md` | blur removes the high-frequency agreement the grade needs | compare against a blur-matched version (Day 22 plan) |
| F6 | Latency of seconds per check | C | median 3.7 s, p95 5.5 s on this CPU | `gate_platform_summary.md` | geometric verification dominates (g2_verify 4.5 s median) | latency work (Day 17+) |

## Known untested areas (the rest of the survey)
Degradation ladder (resize/JPEG steps), stacked edits, overlay/collage attacks, registry scale (more works), more same-scene and look-alike negatives (F1 rests on one scene), other content domains.

## Survey results

### Test 2: degradation ladder (29 Oct 2026)

30 native photos (10 per phone, seed 20261029) x 16 degraded copies = 480 checks against the 890-work registry, 0 errors. Generator ackend/eval/make_ladder_set.py; run ackend/eval/results_gate/20261029_ladder/; table script docs/evidence/20261028_day9/ladder_table.py. Steps: resize to 50/35/25/15/10% of the long side (re-saved as JPEG q90), JPEG re-save at q50/30/15/10/5 at full size, Gaussian blur sigma 0.1/0.25/0.5% of the long side (JPEG q92), Gaussian noise sigma 5/10/20 grey levels (JPEG q92). The mild extra JPEG on the resize, blur and noise steps is part of those steps. evidence = Tier 1 on the true work; lead only includes Tier 2 (a shadow tier, reported as a lead).

480 results, 0 errors
| step | n | original retrieved | evidence | lead only | no claim | wrong-work evidence | classification of the true work |
|---|---|---|---|---|---|---|---|
| resize_50 | 30 | 100% | 100% | 0% | 0% | 2 | TIER1 30 |
| resize_35 | 30 | 100% | 100% | 0% | 0% | 2 | TIER1 30 |
| resize_25 | 30 | 100% | 80% | 20% | 0% | 2 | TIER1 24, TIER2 6 |
| resize_15 | 30 | 100% | 57% | 43% | 0% | 0 | TIER1 17, TIER2 13 |
| resize_10 | 30 | 100% | 40% | 60% | 0% | 0 | TIER2 18, TIER1 12 |
| jpeg_q50 | 30 | 100% | 100% | 0% | 0% | 2 | TIER1 30 |
| jpeg_q30 | 30 | 100% | 100% | 0% | 0% | 2 | TIER1 30 |
| jpeg_q15 | 30 | 100% | 100% | 0% | 0% | 0 | TIER1 30 |
| jpeg_q10 | 30 | 100% | 87% | 13% | 0% | 0 | TIER1 26, TIER2 4 |
| jpeg_q5 | 30 | 100% | 7% | 93% | 0% | 0 | TIER2 28, TIER1 2 |
| blur_s1 | 30 | 100% | 60% | 40% | 0% | 0 | TIER1 18, TIER2 12 |
| blur_s2 | 30 | 100% | 30% | 70% | 0% | 0 | TIER2 21, TIER1 9 |
| blur_s3 | 30 | 100% | 3% | 90% | 7% | 0 | TIER2 25, RELATED_DIFFERENT_CAPTURE 2, TIER3 2, TIER1 1 |
| noise_s1 | 30 | 100% | 100% | 0% | 0% | 2 | TIER1 30 |
| noise_s2 | 30 | 100% | 100% | 0% | 0% | 2 | TIER1 30 |
| noise_s3 | 30 | 100% | 100% | 0% | 0% | 2 | TIER1 30 |

Reading:
- **Retrieval never fails:** the original is among the candidates in 480 of 480 checks, down to 10% size, JPEG q5 and the heaviest blur. The weakness is grading, not finding.
- **Holds at 100% evidence:** resize to 35%, JPEG down to q15, and noise at every level tested (sigma up to 20).
- **Cliffs:** shrinking to 25% costs 20 points of evidence, 15% costs 43, 10% costs 60 (leads instead). JPEG q10 87%, q5 7%. **Blur is the weakest:** a blur of only 0.1% of the long side gives 60% evidence, 0.25% gives 30%, 0.5% gives 3% (and the only "no claim" outcomes, 2 of 30). Small thumbnails (a 4,000 px photo at 10-15% is 400-600 px) and soft or out-of-focus copies are therefore the realistic degradations to worry about; q5 JPEG and sigma-20 noise are not.
- **No new wrong-work failure:** all 16 wrong-work evidence claims are copies of `vis_D03_0028` matching `vis_D03_0019` / `vis_D03_0027` (8 each), the known F1 pair, reproduced on every step where the copy stays sharp. F1 is therefore stable, not a one-off.
- Updates to the table above: F5 (blur) is now quantified and is the worst ladder step; new F7: resolution loss (evidence 80/57/40% at 25/15/10% size); new F8: extreme JPEG (q5 7% evidence). Both stay leads, never silence.

### Test 3: stacked edits (29 Oct 2026)

The same 30 native photos as the ladder, 10 realistic recipes each = 300 checks against the 890-work registry, 0 errors. Generator ackend/eval/make_stacked_set.py (recipes listed in its header, fixed seed; a contact sheet of one photo was checked by eye); run ackend/eval/results_gate/20261029_stacked/; table script docs/evidence/20261028_day9/stacked_table.py. Recipes: s01 social crop (60% crop, 1080 px, q75), s02 rotate 90 + q60, s03 mirror + crop + brightness, s04 rotate 5 degrees + centre crop, s05 600 px thumbnail + contrast + colour filter + q60, s06 35% crop shrunk to 25% size, s07 greyscale + crop + resize, s08 two chat re-shares (1600 px q70, then 1280 px q60), s09 rotate 270 + mirror + resize 35% + q50, s10 heavy mix (crop 50%, rotate 8, resize 25%, darker, q40). Evidence = Tier 1 on the true work; Tier 2 counts as a lead.

300 results, 0 errors
| recipe | n | original retrieved | evidence | lead only | no claim | classification of the true work |
|---|---|---|---|---|---|---|
| s01_social_crop | 30 | 100% | 97% | 0% | 3% | TIER1 29, NONE 1 |
| s02_rot90_jpeg | 30 | 97% | 80% | 17% | 3% | TIER1 24, TIER2 5, not_retrieved 1 |
| s03_mirror_crop_bright | 30 | 100% | 100% | 0% | 0% | TIER1 30 |
| s04_straighten | 30 | 100% | 100% | 0% | 0% | TIER1 30 |
| s05_thumb_filter | 30 | 100% | 43% | 57% | 0% | TIER2 17, TIER1 13 |
| s06_small_region | 30 | 100% | 83% | 3% | 13% | TIER1 25, NONE 4, TIER2 1 |
| s07_gray_crop | 30 | 100% | 97% | 0% | 3% | TIER1 29, NONE 1 |
| s08_chat_chain | 30 | 100% | 80% | 20% | 0% | TIER1 24, TIER2 6 |
| s09_rot_mirror_resize | 30 | 97% | 67% | 30% | 3% | TIER1 20, TIER2 9, not_retrieved 1 |
| s10_heavy | 30 | 100% | 33% | 57% | 10% | TIER2 17, TIER1 10, NONE 3 |
| all | 300 | 99% | 78% | 18% | 4% | |

wrong-work evidence claims: 13
   ('vis_D03_0028', 'vis_D03_0019', 's01_social_crop') 1
   ('vis_D03_0028', 'vis_D03_0019', 's02_rot90_jpeg') 1
   ('vis_D03_0028', 'vis_D03_0019', 's04_straighten') 1
   ('vis_D03_0028', 'vis_D03_0019', 's07_gray_crop') 1
   ('vis_D03_0028', 'vis_D03_0019', 's08_chat_chain') 1
   ('vis_D03_0028', 'vis_D03_0019', 's09_rot_mirror_resize') 1
   ('vis_D03_0028', 'vis_D03_0019', 's10_heavy') 1
   ('vis_D03_0028', 'vis_D03_0027', 's01_social_crop') 1
   ('vis_D03_0028', 'vis_D03_0027', 's02_rot90_jpeg') 1
   ('vis_D03_0028', 'vis_D03_0027', 's03_mirror_crop_bright') 1
   ('vis_D03_0028', 'vis_D03_0027', 's04_straighten') 1
   ('vis_D03_0028', 'vis_D03_0027', 's07_gray_crop') 1
   ('vis_D03_0028', 'vis_D03_0027', 's10_heavy') 1

Reading:
- **Overall:** original among the candidates in 99% of checks, evidence 78%, lead only 18%, **no claim on the true work 4% (11 of 300)**. Easy stacks hold up (mirror + crop + brightness and straighten: 100%; social crop and grey crop: 97%).
- **Hardest:** the heavy mix (33% evidence, 57% lead, 3 of 30 no claim), the filtered thumbnail (43% evidence, 57% lead: colour and contrast changes on a 600 px copy keep it from Tier 1 even though the original is always found), rotate + mirror + resize (67%), small crop region (83% evidence, 4 of 30 no claim).
- **All 11 "no claim" cases are Huawei P9 photos** (`vis_D03_0038` 4, `0009` 2, `0010` 2, `0017` 2, `0006` 1); none on the iPhone 4s or iPhone 6 photos. 9 of them are found by retrieval but fail verification; 2 are not retrieved at all (`vis_D03_0009` after a 90-degree rotation, with and without mirror and resize). The likely reason (low-texture scenes where a small crop leaves too few matching points) has **not been checked**; it is a hypothesis.
- **No new wrong-work failure:** all 13 wrong-work evidence claims are `vis_D03_0028` against `0019`/`0027`, the F1 pair. F1 has now been reproduced by three independent runs (platform, leave-one-out, ladder, stacked).
- New entries: **F9** colour/contrast filter plus downsizing: evidence only 43% (always found, graded as a lead). **F10** small crop regions and heavy stacks on some photos end with no claim (4% overall, all one phone) and rotation can defeat retrieval on a photo (2 of 300); a "no claim" is worse than a lead, so severity B.

### Test 4: overlay and collage attacks (31 Oct 2026)

The same 30 native photos, 11 attacks each = 330 checks against the 890-work registry, 0 errors. Generator ackend/eval/make_overlay_set.py (recipes in its header, fixed seed; contact sheet docs/evidence/20261028_day9/overlay_contact_sheet.png checked by eye, one cosmetic fix before the run: the caption is now fitted to the width); run ackend/eval/results_gate/20261031_overlay/; table script overlay_table.py. Collage fillers are everyday photos that are not in the registry (held-out COCO set). Evidence = Tier 1 on the true work; Tier 2 counts as a lead.

330 results, 0 errors
| recipe | n | original retrieved | evidence | lead only | no claim | classification of the true work |
|---|---|---|---|---|---|---|
| o01_caption_bar | 30 | 100% | 93% | 7% | 0% | TIER1 28, TIER2 2 |
| o02_text_overlay | 30 | 100% | 93% | 7% | 0% | TIER1 28, TIER2 2 |
| o03_watermark_tile | 30 | 100% | 100% | 0% | 0% | TIER1 30 |
| o04_logo_corner | 30 | 100% | 90% | 10% | 0% | TIER1 27, TIER2 3 |
| o05_border_frame | 30 | 100% | 100% | 0% | 0% | TIER1 30 |
| o06_stickers | 30 | 100% | 97% | 3% | 0% | TIER1 29, TIER2 1 |
| o07_collage_2up | 30 | 70% | 37% | 33% | 30% | TIER1 11, TIER2 10, not_retrieved 9 |
| o08_collage_4grid | 30 | 40% | 27% | 13% | 60% | not_retrieved 18, TIER1 8, TIER2 4 |
| o09_picture_in_pic | 30 | 20% | 3% | 13% | 83% | not_retrieved 24, TIER2 4, TIER1 1, NONE 1 |
| o10_blur_region | 30 | 100% | 73% | 27% | 0% | TIER1 22, TIER2 8 |
| o11_redaction_box | 30 | 100% | 83% | 17% | 0% | TIER1 25, TIER2 5 |
| all | 330 | 85% | 72% | 12% | 16% | |

wrong-work evidence claims: 4
   ('vis_D03_0028', 'vis_D03_0019', 'o04_logo_corner') 1
   ('vis_D03_0028', 'vis_D03_0019', 'o05_border_frame') 1
   ('vis_D03_0028', 'vis_D03_0027', 'o01_caption_bar') 1
   ('vis_D03_0028', 'vis_D03_0027', 'o05_border_frame') 1

Reading:
- **Overlays on the photo are mostly fine:** caption bar, centre text, tiled watermark, logo corner, border frame and stickers give 90-100% evidence and the original is always found. A privacy-style blur over 14% of the area gives 73% and a black box over 9% gives 83% (the rest are leads).
- **Collages are the biggest flaw found so far.** The share of the original found falls with the photo's share of the canvas: side by side with another photo (50% of the area) 70% retrieved, 2 x 2 grid (25%) 40%, picture-in-picture inset (about 12%) 20%. Evidence 37%, 27%, 3%; no claim at all 30%, 60%, 83%. Cause, from the code (`retrieve.py`): each registered work carries five crop vectors (four quadrants and the centre) so a small crop of a work can be found, but the **query is embedded whole**, so a query that contains the work as a part (the opposite direction) is not covered. This matches the pattern; it has not been tested by changing the code.
- **Why it matters:** collages, screenshots with the photo as one panel, and "photo in a post" are common ways images are reused; a buyer will try them. Severity B (a miss), probably the highest-impact open flaw.
- **F1 again:** 4 wrong-work evidence claims, all `vis_D03_0028` against `0019`/`0027` (the same pair, now in five runs). No other wrong-work claim, none on a filler.
- New entries: **F11** the work is a part of a larger query image (collage, 2 x 2 grid, picture-in-picture): original not found for 30% / 60% / 80% of checks, candidate fix: query-side tiling or multi-crop embedding with the registered whole-image vectors, with a latency cost to measure. **F12** local blur or redaction over 9-14% of the area costs 17-27% of evidence (leads, never silence); lower priority.

### Test 5: registry scale, 890 to 2,890 works (31 Oct 2026)

The registry grows by 2,000 everyday photos (the held-out COCO set) registered as extra works (xtra_*); 390 checks from the earlier runs (13 edit types x the same 30 photos) are re-run against it and compared one to one with their 890-work results. Generator ackend/eval/make_scale_set.py; run ackend/eval/results_gate/20261031_scale/ (390 results, 0 errors); comparison scripts docs/evidence/20261028_day9/scale_compare.py and scale_false_claims.py.

390 checks at 2,890 works, 0 errors; matched with the 890-work run: 390

| edit | n | retrieved at 890 | retrieved at 2,890 | evidence at 890 | evidence at 2,890 |
|---|---|---|---|---|---|
| blur_s1 | 30 | 30/30 | 30/30 | 18/30 | 18/30 |
| facebook_low | 30 | 30/30 | 30/30 | 21/30 | 21/30 |
| jpeg_q15 | 30 | 30/30 | 30/30 | 30/30 | 30/30 |
| o05_border_frame | 30 | 30/30 | 30/30 | 30/30 | 30/30 |
| o07_collage_2up | 30 | 21/30 | 15/30 | 11/30 | 11/30 |
| o08_collage_4grid | 30 | 12/30 | 2/30 | 8/30 | 2/30 |
| o10_blur_region | 30 | 30/30 | 30/30 | 22/30 | 22/30 |
| resize_25 | 30 | 30/30 | 30/30 | 24/30 | 24/30 |
| s01_social_crop | 30 | 30/30 | 30/30 | 29/30 | 29/30 |
| s03_mirror_crop_bright | 30 | 30/30 | 30/30 | 30/30 | 30/30 |
| s07_gray_crop | 30 | 30/30 | 30/30 | 29/30 | 30/30 |
| s08_chat_chain | 30 | 30/30 | 30/30 | 24/30 | 24/30 |
| whatsapp | 30 | 30/30 | 30/30 | 30/30 | 30/30 |
| **all** | 390 | 363 | 347 | 306 | 301 |

grade transitions (890 -> 2,890): {('evidence', 'evidence'): 300, ('lead', 'lead'): 45, ('none', 'none'): 28, ('none', 'evidence'): 1, ('evidence', 'none'): 6, ('lead', 'none'): 10}

claims on the 2,000 extra works (all false by definition): 61 [('suspects/vis_D02_0012__o07_collage_2up.jpg', 'xtra_coco_000000384949', 'lead'), ('suspects/vis_D02_0012__o08_collage_4grid.jpg', 'xtra_coco_000000255965', 'lead'), ('suspects/vis_D02_0012__o08_collage_4grid.jpg', 'xtra_coco_000000163155', 'lead'), ('suspects/vis_D02_0015__o07_collage_2up.jpg', 'xtra_coco_000000395801', 'lead'), ('suspects/vis_D02_0015__o08_collage_4grid.jpg', 'xtra_coco_000000364297', 'lead')]
wrong-work evidence claims: 29 {('vis_D03_0028', 'vis_D03_0019'): 7, ('vis_D03_0028', 'vis_D03_0027'): 6, ('vis_D02_0028', 'xtra_coco_000000121506'): 1, ('vis_D02_0029', 'xtra_coco_000000066135'): 1, ('vis_D02_0036', 'xtra_coco_000000401446'): 1, ('vis_D03_0006', 'xtra_coco_000000334417'): 1, ('vis_D03_0009', 'xtra_coco_000000100238'): 1, ('vis_D03_0010', 'xtra_coco_000000280779'): 1, ('vis_D03_0012', 'xtra_coco_000000347370'): 1, ('vis_D03_0012', 'xtra_coco_000000537812'): 1, ('vis_D03_0028', 'xtra_coco_000000098839'): 1, ('vis_D03_0038', 'xtra_coco_000000470173'): 1, ('vis_D06_0006', 'xtra_coco_000000002431'): 1, ('vis_D06_0016', 'xtra_coco_000000400044'): 1, ('vis_D06_0018', 'xtra_coco_000000134856'): 1, ('vis_D06_0021', 'xtra_coco_000000311190'): 1, ('vis_D06_0021', 'xtra_coco_000000310200'): 1, ('vis_D06_0039', 'xtra_coco_000000213171'): 1}

latency (s), same checks: stage | median 890 | p95 890 | median 2,890 | p95 2,890
  g1_retrieve: 1.61 | 2.92 | 1.27 | 1.84
  total: 6.14 | 11.37 | 4.90 | 7.10
  mean candidates verified per check: 4.51 -> 4.47

**A slip in my test design, caught in the analysis:** the collage fillers of the overlay set are the same COCO photos that are now registered as `xtra_*`, so a claim on a filler inside a collage is a *correct* match. After separating those (fillers reconstructed from the generator's seed): 330 single-photo checks produced **no claim at all** on any of the 2,000 extra works (0 false leads, 0 false evidence); the 60 collage checks produced 60 legitimate claims on their fillers and **1 false lead** (a 2 x 2 grid, one COCO photo of a different but similar scene). The 29 wrong-work evidence claims of the raw table are therefore 13 for the known hall pair (F1) plus 16 legitimate filler matches inside collages.

Reading:
- **For single photos, nothing degrades up to 2,890 works:** retrieval stays 30/30 for every edit type, evidence is unchanged (300 of 306 earlier evidence results stay evidence; the 6 losses are all collages), and no extra work attracts a claim. Mean candidates verified per check is unchanged (4.5).
- **Collages are the only scale-sensitive weakness:** the original is found 21 -> 15 of 30 (side by side) and 12 -> 2 of 30 (2 x 2 grid), so F11 gets worse as the registry grows (extra works take the three candidate slots). The collage fillers themselves (registered, cover-cropped) are recognised 29 of 30 times side by side and 31 of 90 in the grid, so the weakness is about the registered photo being only a part of the query, as in F11.
- **Latency:** the retrieval step stays about 1.3-1.6 s at both sizes and the mean number of candidates is unchanged, so no growth from the search itself is visible at this size. The totals (6.1 s at 890, 4.9 s at 2,890 median) are **not comparable**: the runs happened in different sessions with different machine load. Do not quote them as a scaling measure.
- **Limits of this test:** only 3.3 times larger (2,890 works), the extra works are everyday photos (an easy population: no same-scene or look-alike works), and it does not test a real vector index. It supports "no degradation visible to about 3,000 works", not a statement about 100,000.

### Baselines on the survey sets (1 Nov 2026)

The five baselines (pHash, PDQ, CLIP, DINOv2, SSCD) on the 1,110 ladder, stacked and overlay suspects against the same 890-work gallery: ackend/eval/results_baselines/20261031_survey/ (the run was paused once at the user's request after 100 images and resumed from its checkpoint; exit code 0). Table script docs/evidence/20261028_day9/survey_head_to_head.py. Baseline = correct top-1 above the 1% false-positive threshold (set on the 611 leave-one-out negatives, so looser than Day 6's); gate = evidence (Tier 1) or any claim (evidence or lead) on the true work.


Baseline thresholds (1% false positives on 611 leave-one-out negatives, orient3): pHash 0.844, PDQ 0.664, CLIP 0.922, DINOv2 0.889, SSCD 0.493

### Degradation ladder

| edit | n | pHash | PDQ | CLIP | DINOv2 | SSCD | gate evidence | gate any claim |
|---|---|---|---|---|---|---|---|---|
| resize_50 | 30 | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| resize_35 | 30 | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| resize_25 | 30 | 100% | 100% | 100% | 100% | 100% | 80% | 100% |
| resize_15 | 30 | 100% | 100% | 90% | 100% | 100% | 57% | 100% |
| resize_10 | 30 | 100% | 100% | 20% | 93% | 100% | 40% | 100% |
| jpeg_q50 | 30 | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| jpeg_q30 | 30 | 100% | 100% | 97% | 100% | 100% | 100% | 100% |
| jpeg_q15 | 30 | 100% | 100% | 83% | 100% | 100% | 100% | 100% |
| jpeg_q10 | 30 | 100% | 100% | 73% | 93% | 100% | 87% | 100% |
| jpeg_q5 | 30 | 100% | 100% | 37% | 60% | 93% | 7% | 100% |
| blur_s1 | 30 | 100% | 100% | 100% | 100% | 100% | 60% | 100% |
| blur_s2 | 30 | 100% | 100% | 73% | 100% | 100% | 30% | 100% |
| blur_s3 | 30 | 100% | 100% | 0% | 67% | 100% | 3% | 93% |
| noise_s1 | 30 | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| noise_s2 | 30 | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| noise_s3 | 30 | 100% | 100% | 100% | 100% | 100% | 100% | 100% |

### Stacked edits

| edit | n | pHash | PDQ | CLIP | DINOv2 | SSCD | gate evidence | gate any claim |
|---|---|---|---|---|---|---|---|---|
| s01_social_crop | 30 | 0% | 0% | 7% | 10% | 93% | 97% | 97% |
| s02_rot90_jpeg | 30 | 0% | 0% | 20% | 10% | 100% | 80% | 97% |
| s03_mirror_crop_bright | 30 | 3% | 3% | 53% | 70% | 100% | 100% | 100% |
| s04_straighten | 30 | 3% | 0% | 97% | 90% | 100% | 100% | 100% |
| s05_thumb_filter | 30 | 100% | 100% | 10% | 97% | 100% | 43% | 100% |
| s06_small_region | 30 | 0% | 0% | 0% | 0% | 3% | 83% | 87% |
| s07_gray_crop | 30 | 0% | 0% | 0% | 17% | 100% | 97% | 97% |
| s08_chat_chain | 30 | 100% | 100% | 87% | 100% | 100% | 80% | 100% |
| s09_rot_mirror_resize | 30 | 0% | 0% | 13% | 10% | 100% | 67% | 97% |
| s10_heavy | 30 | 0% | 0% | 0% | 0% | 23% | 33% | 90% |

### Overlay and collage attacks

| edit | n | pHash | PDQ | CLIP | DINOv2 | SSCD | gate evidence | gate any claim |
|---|---|---|---|---|---|---|---|---|
| o01_caption_bar | 30 | 0% | 3% | 20% | 93% | 100% | 93% | 100% |
| o02_text_overlay | 30 | 97% | 100% | 3% | 97% | 100% | 93% | 100% |
| o03_watermark_tile | 30 | 97% | 100% | 23% | 100% | 100% | 100% | 100% |
| o04_logo_corner | 30 | 77% | 100% | 0% | 100% | 100% | 90% | 100% |
| o05_border_frame | 30 | 0% | 7% | 30% | 93% | 100% | 100% | 100% |
| o06_stickers | 30 | 80% | 100% | 13% | 90% | 100% | 97% | 100% |
| o07_collage_2up | 30 | 0% | 0% | 0% | 0% | 27% | 37% | 70% |
| o08_collage_4grid | 30 | 0% | 0% | 0% | 0% | 0% | 27% | 40% |
| o09_picture_in_pic | 30 | 0% | 0% | 0% | 0% | 0% | 3% | 17% |
| o10_blur_region | 30 | 100% | 100% | 37% | 87% | 100% | 73% | 100% |
| o11_redaction_box | 30 | 17% | 100% | 23% | 97% | 100% | 83% | 100% |

Reading:
- **SSCD is very strong** on photometric and overlay changes: 100% on every resize down to 10%, JPEG down to q10 (93% at q5), all blur levels, all noise levels, the filtered thumbnail, and the six overlays on the photo. PDQ is also 100% on blur, JPEG, resize, noise and the filtered thumbnail, but collapses on any crop, rotation, border or collage (0-7%).
- **Where the gate's evidence grade is behind:** blur (3-60% against 100%), resize to 25% and below (40-80%), JPEG q5 (7% against 93%), the filtered thumbnail (43% against 100%), the two-step chat re-share (80%). The gate's *any claim* is 93-100% on all of these, so the gate does find them; what it withholds is the **evidence** grade, because pixel agreement is lost by physics when an image is blurred or shrunk. A like-for-like comparison is therefore any claim against the baselines, and there the two are level (gate any claim 100% against SSCD 100%) at similar false-positive operating points (a threshold at 1% for SSCD; the gate's false leads: 0 of 2,000 unrelated photos, 7 of 277 same-scene originals).
- **Where the gate is clearly ahead:** small cropped regions (83% evidence, 87% any claim against SSCD 3%), the heavy stack (33% evidence, 90% any claim against SSCD 23%), side-by-side collage (37% evidence, 70% any claim against SSCD 27%), 2 x 2 grid (27%, 40% against 0%), picture-in-picture (3%, 17% against 0%). SSCD also needs the rotation views to cope with rotated copies; the gate handles them by geometry.
- **Both fail on collages and small insets** (SSCD 0-27%, gate evidence 3-37%): F11 is a gap for everyone, not a gate-specific bug.
- **What this supports:** a cascade. SSCD (or PDQ) first as a fast relatedness and retrieval stage, in milliseconds, covering blur, shrinking, JPEG and overlays; the gate second, for evidence and for the geometric cases (crops, small regions, rotations, heavy stacks) where fingerprints fail. It also frames a product decision for F5, F7, F8 and F9: for blurred or shrunk copies the honest grade is probably a distinct, calibrated "strong match, not pixel evidence" label (supported by SSCD agreement plus credible geometry), not a loosened Tier 1.
- Caveats: all edits are on 30 photos from three phones (n = 30 per edit; the intervals are wide), the baseline thresholds are looser than the gate's (no sibling negatives), and a baseline detection is relatedness, not evidence.

### Test 6: same-scene photographs, three more phones (1 Nov 2026): F1 resized

Data: 210 native photos (the first 70 of an iPhone 5c, an iPhone 4 and an iPhone 6 Plus; VISION, downloaded with the user's approval, see THIRD_PARTY_DOWNLOADS.md), registered together with the 277 earlier originals and the 613 distractors (1,100 works; ackend/eval/make_vision_extra_set.py, make_original_loo_set.py --only-prefix). Each of the 210 photos is checked against the registry without itself. Run ackend/eval/results_gate/20261101_f1_loo/ (210 results, 0 errors, exit code 0); pair list docs/evidence/20261028_day9/f1_pairs.txt; image sheet 1_false_evidence_pairs.png.


| result | count | share |
|---|---|---|
| checks with a false **evidence** claim (Tier 1 on another photograph) | **23 of 210** | **11.0%** (95% upper bound 15.2%) |
| false evidence claims in total | 35 | |
| checks with a lead on another photograph | 71 of 210 | 33.8% (acceptable by design: "related, review needed") |

By phone: iPhone 4 15 of 70 (21%), iPhone 5c 6 of 70 (9%), iPhone 6 Plus 2 of 70 (3%).

Reading:
- **F1 is far bigger than the first estimate.** The earlier "3 of 277 (1.1%)" came from a mixed set in which most photos have no same-scene sibling. On consecutive shots of the same places with the same phone, which is exactly what a person who photographs a scene several times produces, **about one check in nine gives a false proof**. The rate depends on how many same-scene siblings a registry holds, so it will differ by customer; a photographer who shoots bursts or series is the most exposed.
- **These are real false claims, not near-duplicates.** Six representative pairs (including the strongest, `vis_D05_0032` and `0051` with 1,949 matching points, and the most similar framing, `vis_D09_0013` and `0033`) were viewed: each is a different photograph of the same place, with a different viewpoint, framing or light. Hash-chain evidence on such a pair would be wrong in a dispute.
- **Why it passes the Tier 1 rule:** geometry fits (hundreds to thousands of matching points under one transform) and the colour-corrected residual is small, but the measurements of the *dense* comparison are clearly different from those of a real copy:
false Tier 1 claims (same-scene run): 35   true Tier 1 claims (earlier runs): 1517

| measurement | false: p5 / median / p95 | true: p5 / median / p95 |
|---|---|---|
| flow_median_px | 0.51 / 1.35 / 2.59 | 0.02 / 0.04 / 0.27 |
| hp_ncc | 0.26 / 0.54 / 0.82 | 0.77 / 0.98 / 1.00 |
| dino_sim | 0.62 / 0.85 / 0.96 | 0.67 / 0.99 / 1.00 |
| inlier_coverage_q | 0.25 / 0.51 / 0.83 | 0.65 / 0.96 / 0.99 |
| residual_p90 | 8.00 / 12.00 / 15.00 | 3.00 / 6.00 / 15.00 |
| ssim | 0.77 / 0.87 / 0.92 | 0.89 / 0.97 / 1.00 |
| edge_corr_fine | 0.68 / 0.87 / 0.95 | 0.89 / 1.00 / 1.00 |

round reference values (overlap, descriptive): share of false claims / share of true claims on the 'strict' side
  flow_median_px <= 0.25: false 0%   true 94%
  flow_median_px <= 0.5: false 6%   true 98%
  hp_ncc >= 0.9: false 3%   true 86%
  hp_ncc >= 0.8: false 6%   true 95%
  dino_sim >= 0.95: false 11%   true 72%
  inlier_coverage_q >= 0.9: false 6%   true 72%

- **Descriptive observation, not a tuned rule:** the median motion residual after alignment is 1.35 px in the false claims and 0.04 px in true claims; no false claim has a residual of 0.25 px or less, while 94% of the true Tier 1 claims do. The same holds in the same direction for pixel agreement (hp_ncc) and coverage. A candidate fix for Phase 2 is a stricter Tier 1 test on these dense measurements (plus the dominance rule from F1's first entry), with the lost true evidence (about 2-6%, probably blurred and shrunk copies) moved to the "strong match, not pixel evidence" grade proposed earlier.
- **Discipline:** these 35 false claims and the 1,517 true claims are now the evidence from which the fix would be designed, so they are **used up as a test**. Any new limits must be validated on fresh photographs that were not used to choose them: the blind set planned for Day 10 and the final run stay untouched until the fix is frozen.
- Severity A (wrong proof), the top priority of Phase 2. Updates the F1 row: how often = 23 of 210 (11%) on consecutive same-device shots; 3 of 277 (1.1%) on a mixed set; 0 of 2,000 and 0 of 330 against unrelated photographs.

## Phase 2, step 1: the F1 candidate rule (2 Nov 2026)

Work done offline on the stored per-candidate metrics of every earlier run (no model runs): ackend/eval/tier1_study.py (output docs/evidence/20261028_day9/tier1_study.md). The pool is 28,641 candidates from 6,032 checks (2,850 true, the rest false; AI edits and collage checks left out). **Sanity check:** the study reproduces the recorded v1.3.0 verdict of every candidate (0 mismatches).

What the data showed:
- v1.3.0 gave false evidence in 65 of 6,032 checks. 23 of them were the same-scene photographs, 11 were one family of flat icon illustrations (an icon matching another icon of the same artist when no pixel-correlation measure exists), the rest were the hall pair and similar.
- Tier 1's limits were loose: motion residual up to 3 px, route-B pixel correlation 0.5, and no condition for flat art.
- Candidate rule (config ackend/app/gate/config_v2dev.yaml, version 2.0.0-dev.1, a 3-value diff of the frozen config): route-A flow limit 3.0 to **0.35 px**, route-B pixel-correlation 0.5 to **0.9**, and for candidates with no pixel-correlation measure an edge correlation of at least **0.95** (new optional setting 	ier1_flat_edge_corr_min, off by default). The rule was **chosen by a procedure fixed in advance** (fewest false-evidence checks while keeping at least 97% of the true Tier 1 count), tested by grouped cross-validation, not by looking at the test folds.

## 4. Grouped cross-validation

Groups: 3223 (source photo joined with the photos it was falsely matched to); 5 folds. Selection rule fixed in advance: on the training folds, the grid rule with the fewest checks with false evidence among those keeping at least 97% of the v1.3.0 true Tier 1 count.

Rules chosen per fold (flow max, hp min A, hp min B, edge corr min on flat art, noise corr min): (0.5, 0.1, 0.9, 0.95, None); (0.35, 0.1, 0.9, 0.9, None); (0.35, 0.1, 0.9, 0.95, None); (0.35, 0.1, 0.9, 0.95, None); (0.35, 0.1, 0.9, 0.95, None)

Rule picked on all the data by the same selection: (0.35, 0.1, 0.9, 0.95, None) (in-sample: 2230 true Tier 1 kept, 3 checks with false evidence)

| | v1.3.0 | cross-validated stricter rule |
|---|---|---|
| true Tier 1 | 2294 of 2850 | 2238 of 2850 |
| checks with false evidence | 65 of 6032 | 5 of 6032 |
| false evidence, originals leave-one-out | 3 of 277 (1.1%) | 0 of 277 (0.0%; 95% upper 1.1%) |
| false evidence, same-scene, 3 more phones | 23 of 210 (11.0%) | 2 of 210 (1.0%; 95% upper 3.0%) |

Per source with the cross-validated rule:

| source | true Tier 1 (v1.3.0) | true Tier 1 (cv rule) | false-evidence checks (v1.3.0) | false-evidence checks (cv rule) |
|---|---|---|---|---|
| main dataset | 1098 of 1261 | 1073 of 1261 | 11 | 2 |
| platform + Copydays | 394 of 571 | 388 of 571 | 8 | 0 |
| degradation ladder | 349 of 480 | 336 of 480 | 8 | 0 |
| stacked edits | 234 of 298 | 225 of 298 | 8 | 0 |
| overlay (no collage) | 219 of 240 | 216 of 240 | 3 | 0 |
| originals leave-one-out | 0 of 0 | 0 of 0 | 3 | 0 |
| same-scene, 3 more phones | 0 of 0 | 0 of 0 | 23 | 2 |
| distractor leave-one-out | 0 of 0 | 0 of 0 | 1 | 1 |
| COCO photographs | 0 of 0 | 0 of 0 | 0 | 0 |

**Verified in code:** the real classifier run with the candidate config gives the same Tier 1 verdict as the study on all 28,621 stored candidates (0 mismatches; `tier1_v2_equivalence.py/.txt`). In-sample, v2-dev.1: 3 checks of 6,032 with false evidence (v1.3.0: 65) and 2,230 of 2,850 true Tier 1 results kept (v1.3.0: 2,294; the 64 lost ones stay leads because their geometry is credible, so the any-claim rate is unchanged by construction). Tests: 142 passed (5 new in `tests/gate/test_tier1_v2.py`, including a guard that the frozen v1.3.0 config hash `59d26cfa7b1c` is unchanged); the v1.3.0 behaviour is the default and is untouched.

What is left after the rule (honest list):
- A 10% crop of an icon matching a sibling icon (15 matching points).
- `vis_D05_0051` against `0032`: a near-identical re-shot of the same scene, right at the boundary (pixel correlation 0.9004, motion 0.36 px). A distinction between such a re-shot and a re-encoded copy needs sensor-noise evidence, which `noise_ncc` can give only where it can be measured (it was measured on 827 of the 2,294 v1.3.0 Tier 1 true candidates, with a median of 0.69, and about 0 for every false claim where it was available), so this stays as a stated limit.
- `dist_0257` / `dist_0263`: a genuine duplicate pair; the claim is correct.
- The cost: 2-3% of true Tier 1 results move to a lead (the blurred and recompressed ones), which the visible-proof rule accepts.

**Status: a candidate, not frozen, and not validated.** The same data were used to choose the rule, so only the cross-validated numbers are fair estimates and even they use groups that share a scene with other groups' neighbours. The test that counts is the sealed blind set; nothing is claimed about v2 until then. Frozen v1.3.0 is the default configuration everywhere. To evaluate the candidate: set the environment variable `GATE_CONFIG` to the candidate file.

## Phase 2, step 2: query tiles for collages (F11), first result (2 Nov 2026)

Change (candidate config only, off in the frozen v1.3.0): when no whole-image match is strong (best DINO similarity below 0.85 among the searchable works), the query is also searched as square windows (side 1.0 and 0.5 of the shorter side, stepped by half a window, at most 24), each window scored against every work's whole-image vector; a work's DINO score is the best over whole image, crops and windows; candidates found that way are flagged ia_tile. Code: ackend/app/gate/retrieve.py (	ile_boxes, embed_dino_tiles), settings query_tiles, query_tile_trigger, query_tile_scales, query_tile_max; tests 	ests/gate/test_query_tiles.py (4) and the config test. One flaw found in my own first version before any run: the trigger was evaluated before the evaluation-only exclusion of the query's own work, which would have suppressed the tiles in leave-one-out tests; fixed.

Run: the 90 collage checks of the overlay set (dataset_external/collage_set, hard-linked subset by ackend/eval/subset_dataset.py) at registry size 890 under config_v2dev.yaml, run ackend/eval/results_gate/20261102_collage_v2dev_890/ (90 results, 0 errors), paired check by check with the v1.3.0 results (collage_compare.py):

90 checks in the new run, 0 errors; paired with the old results: 90

| collage | n | found (v1.3.0 -> v2-dev) | evidence (v1.3.0 -> v2-dev) | any claim (v1.3.0 -> v2-dev) | no claim (v1.3.0 -> v2-dev) | wrong-work evidence (v1.3.0 -> v2-dev) | found through a tile | median total s (v1.3.0 -> v2-dev) | median retrieval s (v1.3.0 -> v2-dev) |
|---|---|---|---|---|---|---|---|---|---|
| o07_collage_2up | 30 | 21 -> 30 | 11 -> 16 | 21 -> 30 | 9 -> 0 | 0 -> 0 | 30 | 5.9 -> 8.6 | 1.69 -> 4.55 |
| o08_collage_4grid | 30 | 12 -> 30 | 8 -> 16 | 12 -> 30 | 18 -> 0 | 0 -> 0 | 30 | 6.7 -> 8.0 | 1.71 -> 3.66 |
| o09_picture_in_pic | 30 | 6 -> 28 | 1 -> 4 | 5 -> 25 | 25 -> 5 | 0 -> 0 | 28 | 5.0 -> 7.5 | 1.63 -> 3.51 |

Reading:
- **Retrieval of the original, 21 -> 30, 12 -> 30 and 6 -> 28 of 30**, all found through a tile; checks with no claim at all 9 -> 0, 18 -> 0, 25 -> 5; **no wrong-work evidence**. Evidence on the true work rises 11 -> 16, 8 -> 16 and 1 -> 4, so most found collages end as leads (the dense comparison of a photo that is only part of the query is the next limit; under the visible-proof rule a lead must show its alignment overlay).
- **Cost:** retrieval time on these checks +2 to 3 s (1.7 -> 3.5-4.6 s median), total 5-7 s -> 7.5-8.6 s. The tiles run only when no strong whole-image match exists, so this cost applies to unrelated and collage queries, not to copies. Whether the tiles add false claims or slow ordinary checks is what the regression queue measures next.
- **Not claimed yet:** these are development numbers on the same 30 photos the flaw was found with, at registry size 890; the larger registry, the false-claim effect and the latency effect on ordinary checks are pending (runs `20261102_f1_loo_v2dev`, `20261102_coco300_v2dev`, `20261102_regress_v2dev`, `20261102_orig_loo_v2dev` via `backend/eval/results_gate/run_v2dev_queue.sh`).

### Step 1 and 2 together, live: same-scene photographs under the candidate config (2 Nov 2026)

Run ackend/eval/results_gate/20261102_f1_loo_v2dev/ (the 210 same-scene checks of test 6, registry 1,100 works, GATE_CONFIG=config_v2dev.yaml, 210 results, 0 errors, exit code 0), compared with the v1.3.0 run of the same checks (un_compare.py, 1_pairs_v2dev.txt):

| config | run | checks | errors | false evidence | lead only | no claim | median total s | p95 total s | median retrieval s | mean candidates | tile candidates |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v1.3.0 | 20261101_f1_loo | 210 | 0 | 23 (11.0%) | 58 (27.6%) | 129 | 4.0 | 6.2 | 1.32 | 4.49 | 0 |
| v2-dev | 20261102_f1_loo_v2dev | 210 | 0 | 1 (0.5%) | 80 (38.1%) | 129 | 5.7 | 8.2 | 3.72 | 4.43 | 377 |

- **False evidence 23 of 210 (11.0%) -> 1 of 210 (0.5%)**, live, as the offline study predicted (it predicted 2). The one left is `vis_D05_0051` against `0032`: a near-identical re-shot of the same scene at the rule's boundary (pixel correlation 0.9004, motion 0.36 px), a stated limit (sensor-noise evidence can only be used where it can be measured).
- **Leads rose 58 -> 80:** exactly the 22 former false-evidence checks, now shown as "related, review needed", which is the designed behaviour for a different photograph of the same scene; **no claim stayed 129**; the mean number of candidates is unchanged (4.49 -> 4.43), so the tiles added no new claims here. Under the visible-proof rule each of these leads must carry its alignment overlay.
- **Cost:** median total 4.0 -> 5.7 s (p95 6.2 -> 8.2 s), retrieval 1.32 -> 3.72 s, because the tiles run on nearly every check of this run (leave-one-out removes the strong self-match). The cost does not apply to checks with a strong whole-image match (copies).

### Step 2 regression, run 2: 300 unrelated everyday photographs under the candidate config (7 Nov 2026)

Run ackend/eval/results_gate/20261102_coco300_v2dev/ (320 images checked after a pause and resume, 0 errors, exit code 0; the sample is 300 of the held-out COCO set requested by --limit 300, the tool adds its own labelled extras), registry 890, against the v1.3.0 run on 2,000 such photos (un_compare.py):

| config | run | checks | errors | false evidence | lead only | no claim | median total s | p95 total s | median retrieval s | mean candidates | tile candidates |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v1.3.0 | 20261027_negs | 2000 | 0 | 0 (0.0%) | 0 (0.0%) | 2000 | 1.7 | 3.2 | 0.98 | 5.29 | 0 |
| v2-dev | 20261102_coco300_v2dev | 320 | 0 | 0 (0.0%) | 0 (0.0%) | 320 | 5.3 | 8.4 | 3.97 | 5.40 | 960 |

- **False claims: none.** 0 of 320 checks gave any claim at all, evidence or lead (95% upper bound 0.93%), the same as v1.3.0 on 2,000 photos. The tiles do not add false alarms on unrelated photographs.
- **Time cost, the real price of the collage fix as built: the median check rises from 1.7 s to 5.3 s (p95 3.2 s to 8.4 s)**, retrieval from 0.98 s to 3.97 s. The tiles fire on essentially every query with no strong whole-image match (unrelated photographs and collages alike), because the system cannot know in advance that the query is a collage; 960 tile candidates were produced for 320 checks. The number of candidates verified is unchanged (5.29 -> 5.40), so the extra time is the tile embedding (up to 24 windows per query), not the verification.
- **What this means for the adoption rule** (no new false evidence, ordinary checks unchanged, latency cost reported): false evidence is unchanged and the cost is reported, but a threefold increase on the most common case (an unrelated image) is too high to ship as it stands. Candidate remedies to measure, each against the collage recovery: fewer windows (one scale, at most 12), a coarser first pass of about five windows that only continues when it finds a promising work, a cheap layout cue (seams, panel aspect) to decide whether tiling is worth running, or offering the tiled search as an explicit "deep check" when the fast pass finds nothing. This is part of step 4 (latency) but gates the adoption of step 2.

### Step 2 regression, run 3: 270 ordinary single-photo edits under the candidate config (7 Nov 2026)

Run ackend/eval/results_gate/20261102_regress_v2dev/ (270 checks: nine edit types x the 30 photos, registry 890, GATE_CONFIG=config_v2dev.yaml, 0 errors, exit code 0), paired check by check with the v1.3.0 results (collage_compare.py; the first column is the edit type):

270 checks in the new run, 0 errors; paired with the old results: 270

| edit | n | found (v1.3.0 -> v2-dev) | evidence (v1.3.0 -> v2-dev) | any claim (v1.3.0 -> v2-dev) | no claim (v1.3.0 -> v2-dev) | wrong-work evidence (v1.3.0 -> v2-dev) | found through a tile | median total s (v1.3.0 -> v2-dev) | median retrieval s (v1.3.0 -> v2-dev) |
|---|---|---|---|---|---|---|---|---|---|
| blur_s1 | 30 | 30 -> 30 | 18 -> 17 | 30 -> 30 | 0 -> 0 | 0 -> 0 | 0 | 5.6 -> 6.4 | 1.71 -> 1.59 |
| jpeg_q15 | 30 | 30 -> 30 | 30 -> 30 | 30 -> 30 | 0 -> 0 | 0 -> 0 | 0 | 5.6 -> 6.2 | 1.67 -> 1.62 |
| o05_border_frame | 30 | 30 -> 30 | 30 -> 30 | 30 -> 30 | 0 -> 0 | 2 -> 0 | 0 | 7.7 -> 6.3 | 2.31 -> 1.67 |
| o10_blur_region | 30 | 30 -> 30 | 22 -> 22 | 30 -> 30 | 0 -> 0 | 0 -> 0 | 2 | 7.2 -> 6.1 | 2.32 -> 1.56 |
| resize_25 | 30 | 30 -> 30 | 24 -> 24 | 30 -> 30 | 0 -> 0 | 2 -> 0 | 0 | 4.7 -> 5.0 | 0.99 -> 1.03 |
| s01_social_crop | 30 | 30 -> 30 | 29 -> 29 | 29 -> 29 | 1 -> 1 | 2 -> 0 | 3 | 8.3 -> 5.7 | 1.83 -> 1.07 |
| s03_mirror_crop_bright | 30 | 30 -> 30 | 30 -> 30 | 30 -> 30 | 0 -> 0 | 1 -> 0 | 3 | 8.3 -> 6.3 | 2.24 -> 1.51 |
| s07_gray_crop | 30 | 30 -> 30 | 29 -> 30 | 29 -> 30 | 1 -> 0 | 2 -> 0 | 11 | 7.8 -> 7.6 | 1.62 -> 4.41 |
| s08_chat_chain | 30 | 30 -> 30 | 24 -> 24 | 30 -> 30 | 0 -> 0 | 1 -> 0 | 0 | 7.7 -> 5.3 | 1.67 -> 1.07 |

- **No regression on ordinary edits:** the original is found in 270 of 270 (as before), evidence is **236 -> 236 in total** (blur_s1 18 -> 17, greyscale crop 29 -> 30, the rest equal), any claim 269 -> 270, no claim 2 -> 1.
- **Wrong-work evidence 10 -> 0:** the known hall pair, now demoted to leads by the stricter Tier 1 rule.
- **The stricter Tier 1 rule cost almost nothing here** (one evidence result of 270); its larger cost on the main dataset (about 2-3% of true Tier 1 results, mostly recompressed and blurred copies) is in the offline study.
- **Tiles on ordinary checks:** they fired only where the whole-image match is weak: found through a tile in 11 of 30 greyscale crops (retrieval 1.62 -> 4.41 s median there), 3 of 30 for two other crops, 2 of 30 for the blurred-region edit, none for the others. Retrieval time is otherwise unchanged (about 1.0-1.7 s). Total times are not comparable across sessions (different machine load), so no scaling claim is made from them.

### Step 2: the tile cost study and the chosen setting (9 Nov 2026)

Retrieval-only comparison of six tiling variants on an idle machine (ackend/eval/tile_variants_eval.py; registry 890 works built once from the stored embeddings; the 90 collage checks and 100 unrelated photographs; exit code 0; output docs/evidence/20261028_day9/tile_variants.md):

Registry: 890 works (from 20261028_platform); 90 collage checks; 100 unrelated photographs. Candidates = union of the top 3 by CLIP and by DINO.

| variant | 2-up found | 2 x 2 grid found | inset found | any collage found | unrelated: median retrieval s | p95 s | collage: median retrieval s | windows for a 640 x 480 image |
|---|---|---|---|---|---|---|---|---|
| off (v1.3.0 retrieval) | 21/30 | 12/30 | 6/30 | 39/90 | 0.94 | 1.04 | 1.20 | 0 |
| current: scales 1.0 + 0.5, at most 24 | 30/30 | 30/30 | 28/30 | 88/90 | 3.87 | 5.71 | 3.99 | 17 |
| scale 0.5 only, at most 12 | 30/30 | 30/30 | 28/30 | 88/90 | 2.86 | 3.24 | 3.45 | 12 |
| scale 0.5 only, at most 6 | 30/30 | 30/30 | 28/30 | 88/90 | 1.93 | 2.29 | 2.27 | 6 |
| scale 1.0 only, at most 3 | 30/30 | 13/30 | 6/30 | 49/90 | 1.72 | 2.87 | 1.60 | 2 |
| scales 1.0 + 0.5, at most 12 | 30/30 | 30/30 | 28/30 | 88/90 | 2.68 | 2.80 | 3.03 | 12 |


- **Rule fixed in advance:** the cheapest variant that keeps at least 90% of the current recovery (at least 80 of 90 collages found).
- **Chosen: one scale (0.5), at most 6 windows** (`config_v2dev.yaml`): 88 of 90 collages found (v1.3.0: 39) at 1.93 s median retrieval on unrelated photographs against 0.94 s with tiles off, so **the added cost is about 1.0 s, a third of the earlier setting's 2.9 s**, with the same recovery. The one-scale, 3-window variant is cheaper but loses the grid and inset collages (49 of 90).
- The runs reported earlier (collages 90, same-scene 210, unrelated 320, single-photo 270, originals leave-one-out 277) used the earlier 24-window setting; the final-config queue (`run_final_queue.sh`, started 9 Nov 19:42) repeats them with the chosen setting, plus the full main dataset.
- **Originals leave-one-out under the earlier tile setting (run 4, 7 Nov to 9 Nov):** 0 false evidence in 275 checks (v1.3.0: 3 of 277), leads 7 -> 11, no claim 267 -> 264, median total 5.0 -> 7.5 s; **2 checks errored with `OSError 1455: the paging file is too small`** (a Windows memory-commit shortage right after the resume: environmental, not a data or code fault; re-run in the final-config queue). Deployment note: the pipeline needs a host with memory headroom (models, feature caches and the registry together).

## Sprint D2: full main-dataset regression, v1.3.0 against the final candidate config (11 Nov 2026)

Run ackend/eval/results_gate/20261109_final_main/ (the original 1,399-suspect dataset, registry 713, 0 errors, exit code 0 at 10:40, one uninterrupted sweep of about 2 hours; config hash $hash, pipeline 2.0.0-dev.1) against the stored v1.3.0 run 20261011_final, paired check by check with the evaluation's own definitions (docs/evidence/20261028_day9/main_regression.py):

## Positive checks (copy, classical, platform): the claim on the true work, v1.3.0 -> final

| v1.3.0 | final | checks |
|---|---|---|
| evidence | evidence | 1059 |
| lead | lead | 110 |
| none | none | 55 |
| evidence | lead | 30 |

evidence kept: 1059 of 1089 v1.3.0 evidence results; claims on the true work lost altogether: 0; claims gained: 0

## Evidence (Tier 1/2 claim on the true work) per edit

| edit | n | v1.3.0 | final | lost -> lead | lost -> none | gained |
|---|---|---|---|---|---|---|
| blur_gaussian | 100 | 25 | 14 | 11 | 0 | 0 |
| rotate_180 | 100 | 90 | 83 | 7 | 0 | 0 |
| jpeg_q10 | 100 | 87 | 81 | 6 | 0 | 0 |
| rotate_90 | 100 | 95 | 93 | 2 | 0 | 0 |
| screenshot_frame | 100 | 95 | 94 | 1 | 0 | 0 |
| crop_50 | 100 | 96 | 95 | 1 | 0 | 0 |
| jpeg_q30 | 100 | 100 | 99 | 1 | 0 | 0 |
| resize_50 | 100 | 98 | 97 | 1 | 0 | 0 |
| crop_10 | 100 | 61 | 61 | 0 | 0 | 0 |
| crop_30 | 100 | 90 | 90 | 0 | 0 | 0 |
| whatsapp_roundtrip | 41 | 40 | 40 | 0 | 0 | 0 |
| copy | 1 | 0 | 0 | 0 | 0 | 0 |
| byte_identical_reupload | 12 | 12 | 12 | 0 | 0 | 0 |
| grayscale | 100 | 100 | 100 | 0 | 0 | 0 |
| hflip | 100 | 100 | 100 | 0 | 0 | 0 |

## What the lost evidence turned into (the true work's classification in the final run)

{'TIER2': 30}

## Negatives: false evidence and leads (siblings, unrelated, other negatives)

| relation | n | false evidence v1.3.0 | false evidence final | any lead v1.3.0 | any lead final |
|---|---|---|---|---|---|
| sibling | 20 | 0 | 0 | 9 | 9 |
| unrelated | 50 | 0 | 0 | 0 | 0 |

Positive checks with evidence on ANOTHER work (wrong-work evidence): v1.3.0 11 -> final 1


Headline (the two summaries): scripted edits Tier 1 86.5% -> 84.0%, any claim 95.4% -> 95.4%, evidence on the wrong work 0.9% -> 0.1%; copies 92.3% and WhatsApp copies 97.6% unchanged; siblings 0 of 20 false evidence (9 leads) and unrelated 0 of 50 unchanged; AI edits light 72% -> 68% evidence (one check of 25), medium and heavy unchanged; **median check 4.30 -> 4.39 s, p95 8.68 -> 8.65 s** (the tiles fire only when no strong match exists).

Reading:
- **The cost is 30 of 1,089 evidence results (2.8%)**, all of which became Tier 2 and are still reported as a claim, with visible proof. They are the recompressed, blurred and rotated-by-180 copies where pixel agreement is the weakest, which is where the stricter test should be careful. **No claim on the true work was lost and none was gained.**
- **The gain is in the false claims:** same-scene photographs 11.0% -> 0.5% (test 6), originals leave-one-out 3 -> 0, wrong-work evidence on the main dataset's positive checks 11 -> 1; unrelated photographs 0 false claims; collages found 39 -> 88 of 90.
- **Freeze criteria set on 9 Nov, all met:** (1) false evidence not higher: lower or equal everywhere; (2) any claim not lower: 0 lost, 0 gained; (3) latency inside the budget: median 4.39 s (under 6 s) on this CPU laptop.
