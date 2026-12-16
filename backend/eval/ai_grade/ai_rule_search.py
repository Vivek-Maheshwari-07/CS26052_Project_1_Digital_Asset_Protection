"""Choose an 'AI-derivative' rule on DEV, test once on TEST. Positives: true AI edits not yet Tier 1. Negatives: false credible pairs not Tier 1.
DEV  = Gemini edits (20261109_final_main) vs false pairs from final_main, final_f1_loo, final_orig_loo.
TEST = MagicBrush edits (20261028_magicbrush) vs false pairs from the sealed test (20261112_blind_v2), never used for this question."""
import csv, os, sys, itertools
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, os.pardir, os.pardir))  # repository root
os.environ["GATE_CONFIG"] = "config_v2.yaml"
sys.path.insert(0, os.path.join(REPO, "backend"))
from app.gate.classify import classify_candidate
R = os.path.join(REPO, "backend/eval/results_gate")
def f(x):
    try: return float(x)
    except: return None
def tier(r):
    return classify_candidate(credible=True, lead_score=0, lead_margin=0, residual_p90=f(r["residual_p90"]), flow_median=f(r["flow_median_px"]),
                              edge_corr=f(r["edge_corr_fine"]), residual_median=f(r["residual_median"]), changed_frac=f(r["changed_frac"]),
                              low_information=r["low_information"] == "True", hp_ncc=f(r["hp_ncc"])).grade
def load(run, keep):
    return [r for r in csv.DictReader(open(os.path.join(R, run, "per_candidate.csv")))
            if r["credible"] == "True" and f(r["flow_median_px"]) is not None and f(r["hp_ncc"]) is not None and keep(r) and tier(r) != "TIER1"]
dev_pos = load("20261109_final_main", lambda r: r["relation"].startswith("ai_") and r["is_true"] == "1")
dev_neg = sum([load(x, lambda r: r["is_true"] == "0") for x in ["20261109_final_main", "20261109_final_f1_loo", "20261109_final_orig_loo"]], [])
test_pos = load("20261028_magicbrush", lambda r: r["is_true"] == "1")
test_neg = load("20261112_blind_v2", lambda r: r["is_true"] == "0")
print(f"DEV {len(dev_pos)} AI vs {len(dev_neg)} false | TEST {len(test_pos)} AI vs {len(test_neg)} false")
def rule(r, t, h, fl, ch):
    return f(r["tight_inlier_frac"]) >= t and f(r["hp_ncc"]) >= h and f(r["flow_median_px"]) <= fl and (f(r["changed_frac"]) or 0) <= ch
best = []
for t, h, fl, ch in itertools.product([0.95, 0.97, 0.98, 0.99], [0.4, 0.5, 0.6, 0.7, 0.8], [0.75, 1.0, 1.5, 2.0, 3.0], [0.15, 0.25, 0.35]):
    tp = sum(rule(r, t, h, fl, ch) for r in dev_pos); fp = sum(rule(r, t, h, fl, ch) for r in dev_neg)
    if fp == 0:
        best.append((tp, -t, -h, fl, ch, t, h))
best.sort(reverse=True)
print("DEV rules with 0 false (top 8 by AI recovered):")
for tp, _, _, fl, ch, t, h in best[:8]:
    print(f"  tight>={t} hp>={h} shift<={fl} changed<={ch}: dev AI {tp}/{len(dev_pos)}")
tp, _, _, fl, ch, t, h = best[0]
# prefer the most conservative among ties at the top recall
ties = [b for b in best if b[0] == tp]
ties.sort(key=lambda b: (-b[5], -b[6], b[3], b[4]), reverse=False)
tp, _, _, fl, ch, t, h = max(ties, key=lambda b: (b[5], b[6], -b[3], -b[4]))
print(f"CHOSEN (most conservative at top dev recall): tight>={t} hp>={h} shift<={fl} changed<={ch}")
ttp = sum(rule(r, t, h, fl, ch) for r in test_pos); tfp = sum(rule(r, t, h, fl, ch) for r in test_neg)
print(f"TEST (once): MagicBrush AI recovered {ttp}/{len(test_pos)}; sealed-test false pairs wrongly upgraded {tfp}/{len(test_neg)}")
for r in test_neg:
    if rule(r, t, h, fl, ch): print("   FALSE:", r["file"], "->", r["work_id"], r["relation"], "hp", r["hp_ncc"][:5], "flow", r["flow_median_px"][:5])
