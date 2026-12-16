"""Credible-but-not-Tier-1 pairs: true AI derivatives (Gemini dev, MagicBrush) vs false pairs (same-scene / wrong work / negatives)."""
import csv, os, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, os.pardir, os.pardir))  # repository root
os.environ["GATE_CONFIG"] = "config_v2.yaml"
sys.path.insert(0, os.path.join(REPO, "backend"))
from app.gate.classify import classify_candidate
R = os.path.join(REPO, "backend/eval/results_gate")
F = ["flow_median_px", "hp_ncc", "edge_corr_fine", "residual_median", "residual_p90", "changed_frac", "tight_inlier_frac", "dino_sim"]
def f(x):
    try: return float(x)
    except: return None
def tier(r):
    return classify_candidate(credible=True, lead_score=0, lead_margin=0, residual_p90=f(r["residual_p90"]), flow_median=f(r["flow_median_px"]),
                              edge_corr=f(r["edge_corr_fine"]), residual_median=f(r["residual_median"]), changed_frac=f(r["changed_frac"]),
                              low_information=r["low_information"] == "True", hp_ncc=f(r["hp_ncc"])).grade
def load(run, keep):
    out = []
    for r in csv.DictReader(open(os.path.join(R, run, "per_candidate.csv"))):
        if r["credible"] == "True" and f(r["flow_median_px"]) is not None and keep(r) and tier(r) != "TIER1":
            out.append(r)
    return out
pos = load("20261109_final_main", lambda r: r["relation"].startswith("ai_") and r["is_true"] == "1") \
    + load("20261028_magicbrush", lambda r: r["is_true"] == "1")
neg = []
for run in ["20261109_final_main", "20261109_final_f1_loo", "20261109_final_orig_loo", "20261112_blind_v2"]:
    neg += load(run, lambda r: r["is_true"] == "0")
print("AI derivatives not yet Tier1:", len(pos), " false credible pairs not Tier1:", len(neg))
def q(v, p):
    v = sorted(v); return v[min(len(v) - 1, int(p * len(v)))]
for k in F:
    a = [f(r[k]) for r in pos if f(r[k]) is not None]; b = [f(r[k]) for r in neg if f(r[k]) is not None]
    print(f"{k:18s} AI  p10 {q(a,.1):7.3f} med {q(a,.5):7.3f} p90 {q(a,.9):7.3f} | false p10 {q(b,.1):7.3f} med {q(b,.5):7.3f} p90 {q(b,.9):7.3f}")
