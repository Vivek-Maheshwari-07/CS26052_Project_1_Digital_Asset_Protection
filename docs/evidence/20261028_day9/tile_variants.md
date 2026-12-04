# Query-tile variants, retrieval only (2026-11-09 18:49)

Registry: 890 works (from 20261028_platform); 90 collage checks; 100 unrelated photographs. Candidates = union of the top 3 by CLIP and by DINO.

| variant | 2-up found | 2 x 2 grid found | inset found | any collage found | unrelated: median retrieval s | p95 s | collage: median retrieval s | windows for a 640 x 480 image |
|---|---|---|---|---|---|---|---|---|
| off (v1.3.0 retrieval) | 21/30 | 12/30 | 6/30 | 39/90 | 0.94 | 1.04 | 1.20 | 0 |
| current: scales 1.0 + 0.5, at most 24 | 30/30 | 30/30 | 28/30 | 88/90 | 3.87 | 5.71 | 3.99 | 17 |
| scale 0.5 only, at most 12 | 30/30 | 30/30 | 28/30 | 88/90 | 2.86 | 3.24 | 3.45 | 12 |
| scale 0.5 only, at most 6 | 30/30 | 30/30 | 28/30 | 88/90 | 1.93 | 2.29 | 2.27 | 6 |
| scale 1.0 only, at most 3 | 30/30 | 13/30 | 6/30 | 49/90 | 1.72 | 2.87 | 1.60 | 2 |
| scales 1.0 + 0.5, at most 12 | 30/30 | 30/30 | 28/30 | 88/90 | 2.68 | 2.80 | 3.03 | 12 |
