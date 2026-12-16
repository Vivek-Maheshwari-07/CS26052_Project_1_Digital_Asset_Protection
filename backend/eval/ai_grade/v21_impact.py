"""Re-grade every stored per-candidate row under v2.0.0 and v2.1.0 (classification is a pure function of the stored measurements)."""
import csv, os, sys, collections, yaml
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, os.pardir, os.pardir))  # repository root
sys.path.insert(0, os.path.join(REPO, "backend"))
from app.gate import classify as cl
from app.gate.settings import GateSettings
G = os.path.dirname(cl.__file__)
R = os.path.join(REPO, "backend/eval/results_gate")
cfg = {v: GateSettings(**yaml.safe_load(open(os.path.join(G, f), encoding="utf-8"))) for v, f in [("v2.0", "config_v2.yaml"), ("v2.1", "config_v2_1.yaml")]}
def f(x):
    try: return float(x)
    except: return None
def grade(r, v):
    cl.settings = cfg[v]
    if r["credible"] != "True" or f(r["flow_median_px"]) is None: return None
    return cl.classify_candidate(credible=True, lead_score=0, lead_margin=0, residual_p90=f(r["residual_p90"]), flow_median=f(r["flow_median_px"]),
        edge_corr=f(r["edge_corr_fine"]), residual_median=f(r["residual_median"]), changed_frac=f(r["changed_frac"]),
        low_information=r["low_information"] == "True", hp_ncc=f(r["hp_ncc"]), tight_frac=f(r["tight_inlier_frac"])).active_grade
runs = ["20261109_final_main", "20261109_final_f1_loo", "20261109_final_orig_loo", "20261028_magicbrush", "20261112_blind_v2"]
for run in runs:
    true_up = collections.Counter(); false_up = collections.Counter(); changed_other = 0
    for r in csv.DictReader(open(os.path.join(R, run, "per_candidate.csv"))):
        a, b = grade(r, "v2.0"), grade(r, "v2.1")
        if a == b: continue
        if b == "AI_DERIVATIVE" and a in ("TIER2", "RELATED_DIFFERENT_CAPTURE"):
            (true_up if r["is_true"] == "1" else false_up)[r["relation"]] += 1
        else:
            changed_other += 1
    print(f"{run:24s} true-work leads upgraded: {dict(true_up)} | false pairs upgraded: {dict(false_up)} | other changes: {changed_other}")
