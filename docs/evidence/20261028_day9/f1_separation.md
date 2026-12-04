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
