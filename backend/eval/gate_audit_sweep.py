"""Offline threshold sweep over the per-candidate metrics that gate_audit.py stored (no images are re-processed).

    python -I backend/eval/gate_audit_sweep.py <workdir>

For every check the gate returns metrics for each retrieved candidate. Here each candidate is labelled from the corpus manifest
(the candidate is the right work, or it is not) and re-graded with the real `classify_candidate` under changed thresholds, so a
threshold can be judged by what it would have done to the whole corpus:

  missed       a positive (an edit of a registered work) whose right work is no longer graded TIER1 / TIER2 / RELATED
  false claim  a candidate that is NOT the right work but would be graded TIER1 / TIER2 / RELATED (this is what wrongly refuses
               an innocent creator's registration)

Run it under GATE_CONFIG=config_v2.yaml like the deployment.
"""
import json
import os
import sys

os.environ.setdefault("GATE_CONFIG", "config_v2.yaml")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from app.gate import classify  # noqa: E402
from app.gate.settings import settings  # noqa: E402

KEYS = ("residual_p90", "flow_median_px", "edge_corr_fine", "residual_median", "changed_frac", "low_information", "hp_ncc")
ACTIVE = ("TIER1", "TIER2", "RELATED_DIFFERENT_CAPTURE")


def load(work):
    man = json.load(open(os.path.join(work, "manifest.json")))
    st = json.load(open(os.path.join(work, "state.json")))
    meta = {i["file"]: i for i in man["items"]}
    rows = []
    for ln in open(os.path.join(work, "results.jsonl")):
        r = json.loads(ln)
        if r["op"] != "check" or r.get("status") != "done":
            continue
        gate = (r["result"] or {}).get("gate") or {}
        it = meta[r["file"]]
        right = st["registry"].get(it["relation"]) if it["group"] != "negative_sibling" and it["relation"] not in ("fresh", "jersey") else None
        for c in gate.get("candidates") or []:
            m = c.get("metrics") or {}
            rows.append({"group": it["group"], "file": r["file"], "right": c["work_id"] == right, "has_right": right is not None,
                         "lead_score": gate.get("metrics", {}).get("lead_score", 0.0), "m": m, "natural": c["classification"]})
    return rows


def regrade(m, lead_score=0.0):
    credible = bool(m.get("credible"))
    res = classify.classify_candidate(
        credible=credible, lead_score=m.get("dino_sim", 0.0), lead_margin=1.0,
        residual_p90=m.get("residual_p90"), flow_median=m.get("flow_median_px"), edge_corr=m.get("edge_corr_fine"),
        residual_median=m.get("residual_median"), changed_frac=m.get("changed_frac"),
        low_information=bool(m.get("low_information")), hp_ncc=m.get("hp_ncc"))
    return res.active_grade


def score(rows, groups_pos, groups_neg):
    pos = [r for r in rows if r["group"] in groups_pos and r["right"]]
    pos_files = {r["file"] for r in rows if r["group"] in groups_pos}
    hit = {r["file"] for r in pos if regrade(r["m"]) in ACTIVE}
    t1 = {r["file"] for r in pos if regrade(r["m"]) == "TIER1"}
    fc = [r for r in rows if r["group"] in groups_neg and regrade(r["m"]) in ACTIVE]
    fc_t1 = [r for r in rows if r["group"] in groups_neg and regrade(r["m"]) == "TIER1"]
    # a positive's wrong-work candidates also count as false claims (the gate must name the RIGHT work)
    wrong_on_pos = [r for r in rows if r["group"] in groups_pos and not r["right"] and regrade(r["m"]) in ACTIVE]
    return {"positives": len(pos_files), "claimed": len(hit), "tier1": len(t1),
            "neg_false_claims": len(fc), "neg_false_tier1": len(fc_t1), "wrong_work_claims": len(wrong_on_pos)}


def main(work):
    rows = load(work)
    pos = {"copy_classical"}
    pos_ai = {g for g in {r["group"] for r in rows} if g.startswith("ai_sim") and g.endswith(("light_declared", "light_stripped", "medium_declared", "medium_stripped"))}
    neg = {"negative_sibling", "ai_fresh_declared", "ai_fresh_not_ai", "ai_fresh_stripped"}
    print("baseline (as deployed)")
    print(" classical:", score(rows, pos, neg))
    print(" ai light/medium:", score(rows, pos_ai, neg))
    print(" heavy:", score(rows, {g for g in {r['group'] for r in rows} if 'heavy' in g}, neg))
    print()
    base = {k: getattr(settings, k) for k in ("tier1_residual_p90_max", "tier1_residual_median_max", "tier1_changed_frac_max", "tier1_hp_ncc_min",
                                              "tier1_flow_median_max_px", "tier2_flow_median_max_px", "tier2_edge_corr_min")}
    grids = {
        "tier1_flow_median_max_px": [0.2, 0.35, 0.5, 1.0],
        "tier1_hp_ncc_min": [0.1, 0.3, 0.5, 0.8],
        "tier1_residual_p90_max": [12, 20, 30],
        "tier1_changed_frac_max": [0.05, 0.15, 0.3],
        "tier2_flow_median_max_px": [2, 5, 10, 20],
        "tier2_edge_corr_min": [0.2, 0.3, 0.5, 0.7],
    }
    for k, vals in grids.items():
        print(f"sweep {k} (deployed {base[k]})")
        for v in vals:
            setattr(settings, k, v)
            a, b = score(rows, pos, neg), score(rows, pos_ai, neg)
            print(f"  {v:>6}: classical claimed {a['claimed']}/{a['positives']} tier1 {a['tier1']}  ai(light+medium) claimed {b['claimed']}/{b['positives']}"
                  f"  | false claims on negatives {a['neg_false_claims']} (tier1 {a['neg_false_tier1']}), wrong-work {a['wrong_work_claims']}")
        setattr(settings, k, base[k])
        print()


if __name__ == "__main__":
    main(sys.argv[1])
