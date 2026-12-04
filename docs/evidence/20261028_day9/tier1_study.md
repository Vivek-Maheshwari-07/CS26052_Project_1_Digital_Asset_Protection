# Tier 1 study (Phase 2, step 1)

Pool: 28621 candidate rows from 6032 checks; 2850 true candidates, 25771 false candidates.

## 1. Reproduction of v1.3.0 from stored metrics

Tier 1 recomputed from the stored metrics against the recorded classification: 0 mismatches of 28621 candidates.

## 2. v1.3.0 per source

| source | checks | true candidates | true Tier 1 | checks with false evidence |
|---|---|---|---|---|
| main dataset | 1324 | 1261 | 1098 (87%) | 11 |
| platform + Copydays | 589 | 571 | 394 (69%) | 8 |
| degradation ladder | 480 | 480 | 349 (73%) | 8 |
| stacked edits | 300 | 298 | 234 (79%) | 8 |
| overlay (no collage) | 240 | 240 | 219 (91%) | 3 |
| originals leave-one-out | 277 | 0 | - | 3 |
| same-scene, 3 more phones | 210 | 0 | - | 23 |
| distractor leave-one-out | 612 | 0 | - | 1 |
| COCO photographs | 2000 | 0 | - | 0 |

All: 2294 true Tier 1 of 2850; 65 checks of 6032 with a false evidence claim.

## 3. Stricter Tier 1 rules (grid; route A flow limit and pixel-correlation limit, route B pixel-correlation limit)

Each row: true Tier 1 kept (share of the v1.3.0 count), checks with false evidence (all pooled checks), by-source detail below the table for the shortlisted rules.

| flow max | hp min (A) | hp min (B) | edge corr min (flat art only) | noise corr min | true Tier 1 kept | checks with false evidence |
|---|---|---|---|---|---|---|
| 0.35 | 0.1 | 0.9 | 0.95 | None | 2230 (97.2%) | 3 |
| 0.35 | 0.1 | 0.9 | 0.95 | 0.1 | 2219 (96.7%) | 3 |
| 0.35 | 0.5 | 0.9 | 0.95 | None | 2218 (96.7%) | 3 |
| 0.25 | 0.1 | 0.9 | 0.95 | None | 2210 (96.3%) | 3 |
| 0.35 | 0.5 | 0.9 | 0.95 | 0.1 | 2207 (96.2%) | 3 |
| 0.25 | 0.1 | 0.9 | 0.95 | 0.1 | 2200 (95.9%) | 3 |
| 0.25 | 0.5 | 0.9 | 0.95 | None | 2200 (95.9%) | 3 |
| 0.25 | 0.5 | 0.9 | 0.95 | 0.1 | 2190 (95.5%) | 3 |
| 0.35 | 0.8 | 0.9 | 0.95 | None | 2178 (94.9%) | 3 |
| 0.25 | 0.8 | 0.9 | 0.95 | None | 2169 (94.6%) | 3 |
| 0.35 | 0.8 | 0.9 | 0.95 | 0.1 | 2167 (94.5%) | 3 |
| 0.25 | 0.8 | 0.9 | 0.95 | 0.1 | 2159 (94.1%) | 3 |
| 0.5 | 0.1 | 0.9 | 0.95 | None | 2249 (98.0%) | 4 |
| 0.35 | 0.1 | 0.9 | 0.9 | None | 2241 (97.7%) | 4 |
| 0.5 | 0.1 | 0.9 | 0.95 | 0.1 | 2238 (97.6%) | 4 |
| 0.35 | 0.1 | 0.9 | 0.9 | 0.1 | 2230 (97.2%) | 4 |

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
