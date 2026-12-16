"""Blind-run numbers for the landing page / report, straight from the stored runs (no model, no network).

usage: collect_blind_numbers.py <results.json to update> 
Adds results['blind'] with, for v2.0.0 (deployed) and v1.3.0 (reference): per-group counts of evidence / any claim, the 160 same-scene
false-evidence count, wrong-work evidence, the 2,000-photograph false claims and the median latency. Definitions are the ones of
docs/evidence/20261028_day9/blind_components.py (a claim counts for a check only if it is on the true work)."""
import json
import os
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, os.pardir))  # repository root
import statistics
import sys

from scipy.stats import beta

R = os.path.join(REPO, "backend/eval/results_gate")
COL = {"o07_collage_2up", "o08_collage_4grid", "o09_picture_in_pic"}


def load(folder):
    return [json.loads(line) for line in open(os.path.join(R, folder, "runs.jsonl"), encoding="utf-8") if line.strip()]


def cp_upper(k, n, a=0.05):
    return 1.0 if k >= n else float(beta.ppf(1 - a, k + 1, n - k))   # one-sided, as eval/gate_eval.cp_upper


def kind(r):
    if r["relation"] == "platform":
        return "platform"
    if r["relation"] == "unrelated":
        return "same_scene"
    return "collage" if r["edit"] in COL else "edit"


def summarise(rows, rows2000):
    g = {}
    for r in rows:
        claims = r["gate"]["claims"]
        oid = r.get("original_id", "")
        on_true = [c for c in claims if c["work_id"] == oid]
        s = g.setdefault(kind(r), dict(n=0, found=0, evidence=0, any_claim=0, false_evidence=0, wrong_work_evidence=0))
        s["n"] += 1
        s["found"] += bool(oid) and any(c["work_id"] == oid for c in r["gate"]["candidates"])   # original among the candidates
        s["evidence"] += any(c["grade"] == "evidence" for c in on_true)
        s["any_claim"] += bool(on_true)
        s["false_evidence"] += any(c["grade"] == "evidence" for c in claims)
        s["wrong_work_evidence"] += any(c["grade"] == "evidence" and c["work_id"] != oid for c in claims)
    ss = g["same_scene"]
    ss["false_evidence_upper95_pct"] = round(100 * cp_upper(ss["false_evidence"], ss["n"]), 1)
    wrong = sum(g[k]["wrong_work_evidence"] for k in ("platform", "edit", "collage"))
    fc = sum(bool(r["gate"]["claims"]) for r in rows2000)
    return {"groups": {k: v for k, v in g.items()},
            "wrong_work_evidence_checks": wrong, "wrong_work_denominator": sum(g[k]["n"] for k in ("platform", "edit", "collage")),
            "unrelated_2000": {"n": len(rows2000), "false_claims": fc, "upper95_pct": round(100 * cp_upper(fc, len(rows2000)), 3)},
            "median_seconds": round(statistics.median(r["gate"]["timings"]["total"] for r in rows), 2)}


out = sys.argv[1]
d = json.load(open(out, encoding="utf-8"))
v2 = summarise(load("20261112_blind_v2"), load("20261112_unrelated2000_v2"))
v1 = summarise(load("20261112_blind_v130"), [])      # the 2,000 run was done for v2.0.0 only
v1.pop("unrelated_2000")
d["blind"] = {"note": "Sealed blind set, 1,400 checks, run once per version; v2.0.0 is deployed by a post-hoc judgement (see docs/evaluation/BLIND_RESULTS.md).",
              "v2_0_0": v2, "v1_3_0": v1}
json.dump(d, open(out, "w", encoding="utf-8", newline="\n"), indent=1)
print(json.dumps(d["blind"], indent=1))
