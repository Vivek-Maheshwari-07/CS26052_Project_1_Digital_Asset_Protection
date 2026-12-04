"""Does the real classifier, run with config_v2dev.yaml, give the same Tier 1 verdicts as the offline study's rule?

    set GATE_CONFIG=backend/app/gate/config_v2dev.yaml  then  python tier1_v2_equivalence.py
Also prints the v2-dev numbers per source from the actual code path (in-sample: the rule was selected on these data)."""
import os
import sys
from collections import Counter, defaultdict

ROOT = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset"
os.environ["GATE_CONFIG"] = ROOT + r"\backend\app\gate\config_v2dev.yaml"
sys.path.insert(0, ROOT + r"\backend")
from app.gate.classify import classify_candidate  # noqa: E402
from app.gate.settings import config_hash, settings  # noqa: E402
from eval import tier1_study as T  # noqa: E402

print("config in use:", settings.version, config_hash[:12])
rows = T.load_pool()
prm = dict(T.V13, A_flow=0.35, A_hp=0.1, B_hp=0.9, EDGE_FLAT=0.95)
mismatch = 0
true_ok, true_n, false_checks, checks = Counter(), Counter(), defaultdict(set), defaultdict(set)
for r in rows:
    m = r["m"]
    res = classify_candidate(bool(m.get("credible")), m.get("lead_score", 0.0) or 0.0, m.get("lead_margin", 0.0) or 0.0,
                             m.get("residual_p90"), m.get("flow_median_px"), m.get("edge_corr_fine"),
                             residual_median=m.get("residual_median"), changed_frac=m.get("changed_frac"),
                             low_information=bool(m.get("low_information")), hp_ncc=m.get("hp_ncc"))
    code = res.grade == "TIER1"
    study = T.tier1(m, prm)
    mismatch += code != study
    checks[r["src"]].add(r["check"])
    if r["true"]:
        true_n[r["src"]] += 1
        true_ok[r["src"]] += code
    elif code:
        false_checks[r["src"]].add(r["check"])
print(f"{len(rows)} stored candidates: classifier (v2-dev config) against the study's rule: {mismatch} mismatches")
print("\n| source | checks | true Tier 1 (v2-dev) | checks with false evidence (v2-dev) |\n|---|---|---|---|")
for s in checks:
    tn = true_n[s]
    print(f"| {s} | {len(checks[s])} | {true_ok[s]} of {tn} | {len(false_checks[s])} |" if tn else f"| {s} | {len(checks[s])} | - | {len(false_checks[s])} |")
print(f"\nall: {sum(true_ok.values())} of {sum(true_n.values())} true Tier 1; {sum(len(v) for v in false_checks.values())} checks of {sum(len(v) for v in checks.values())} with false evidence")
