# Board cards 5 and 6: real gate run (14 Dec 2026)

Command (no MongoDB, one pair each, from `backend/`):

    python -m app.gate.run --original ../dataset/evidence-edits/photo1_bridge/ORIGINAL.jpg --suspect <SUSPECT> --out <DIR>

Gate pipeline_version 1.3.0, config_hash 59d26cfa7b1caa173d5871b9a4c28f64ea9b86cc55418ec137659625dfb81739.

| Card | Suspect | Result | Key numbers |
|---|---|---|---|
| c5 Sharpened | photo1_bridge/not_evidence/23_sharpen.jpg | claim RELATED_DIFFERENT_CAPTURE, grade `lead`, human review required (candidate class TIER2) | inliers 689, residual median 5.0 px, changed fraction 0.00003, DINO 0.988, CLIP 0.953 |
| c6 A different photo | photo4_lake/ORIGINAL.jpg | no claims: "Nothing found" (candidate class NONE) | SIFT inliers 4 (min 30), reason `not_enough_matches`, not credible, DINO 0.377, CLIP 0.725, no dense stage run |

Notes
- The board shows 679 matched points for c5 (from `dataset/evidence-edits/photo1_bridge/report.json`); this run found 689. SIFT/RANSAC is not exactly repeatable, residual 5.0 px is the same and is above `tier1_residual_median_max` 4.0, so the Lead grade is the same.
- Verdict files here have `config_snapshot` removed for size; everything else is as printed by the CLI.
