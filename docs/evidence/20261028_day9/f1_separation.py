"""Descriptive only (no tuning): how do the gate's own measurements differ between false Tier 1 claims on same-scene photos
and true Tier 1 claims (the right work) in the earlier runs?  False claims: 20261101_f1_loo.  True claims: platform, ladder,
stacked, overlay and scale runs (the right work only).  Percentiles of each measurement, plus overlap counts for a few round
reference values (not chosen from the data)."""
import json

import numpy as np

R = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset\backend\eval\results_gate"
KEYS = ["flow_median_px", "hp_ncc", "dino_sim", "inlier_coverage_q", "residual_p90", "ssim", "edge_corr_fine"]


def claims(run, want_true):
    out = []
    for line in open(f"{R}\\{run}\\runs.jsonl", encoding="utf-8"):
        if not line.strip():
            continue
        r = json.loads(line)
        cand = {c["work_id"]: c for c in r["gate"]["candidates"]}
        for c in r["gate"]["claims"]:
            if c["grade"] != "evidence":
                continue
            is_true = c["work_id"] == r["original_id"]
            if is_true == want_true:
                out.append(cand[c["work_id"]]["metrics"])
    return out


false = claims("20261101_f1_loo", False)
true = []
for run in ("20261028_platform", "20261029_ladder", "20261029_stacked", "20261031_overlay", "20261031_scale"):
    true += claims(run, True)
print(f"false Tier 1 claims (same-scene run): {len(false)}   true Tier 1 claims (earlier runs): {len(true)}")


def col(ms, k):
    return np.array([m[k] for m in ms if m.get(k) is not None], float)


print("\n| measurement | false: p5 / median / p95 | true: p5 / median / p95 |")
print("|---|---|---|")
for k in KEYS:
    f, t = col(false, k), col(true, k)
    q = lambda a: " / ".join(f"{np.percentile(a, p):.2f}" for p in (5, 50, 95))  # noqa: E731
    print(f"| {k} | {q(f)} | {q(t)} |")
print("\nround reference values (overlap, descriptive): share of false claims / share of true claims on the 'strict' side")
for k, op, v in [("flow_median_px", "<=", 0.25), ("flow_median_px", "<=", 0.5), ("hp_ncc", ">=", 0.9), ("hp_ncc", ">=", 0.8), ("dino_sim", ">=", 0.95),
                 ("inlier_coverage_q", ">=", 0.9)]:
    f, t = col(false, k), col(true, k)
    ok = (lambda a: (a <= v) if op == "<=" else (a >= v))  # noqa: E731
    print(f"  {k} {op} {v}: false {100 * ok(f).mean():.0f}%   true {100 * ok(t).mean():.0f}%")
