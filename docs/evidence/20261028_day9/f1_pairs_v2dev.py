"""List every claim the gate made in the same-scene run on the three extra VISION phones (each photo checked without itself)."""
import json
from collections import Counter

p = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset\backend\eval\results_gate\20261102_f1_loo_v2dev\runs.jsonl"
recs = [json.loads(line) for line in open(p, encoding="utf-8") if line.strip()]
ev, ld = [], []
for r in recs:
    q = r["file"].split("suspects/")[1].rsplit(".", 1)[0]
    for c in r["gate"]["claims"]:
        m = next((x["metrics"] for x in r["gate"]["candidates"] if x["work_id"] == c["work_id"]), {})
        row = (q, c["work_id"], c["classification"], m.get("inlier_count"), round(m.get("hp_ncc") or 0, 2),
               round(m.get("flow_median_px") or 0, 2), round(m.get("dino_sim") or 0, 2), round(m.get("inlier_coverage_q") or 0, 2))
        (ev if c["grade"] == "evidence" else ld).append(row)
print("columns: query, claimed work, class, inliers, hp_ncc, flow_px, dino_sim, coverage")
print("EVIDENCE claims:", len(ev), "on", len({x[0] for x in ev}), "queries")
for x in ev:
    print("  ", x)
print("LEAD claims:", len(ld), "on", len({x[0] for x in ld}), "queries")
for x in ld:
    print("  ", x)
cat = Counter(r["category"] for r in recs)
print("queries by category:", dict(cat))
print("evidence by category:", dict(Counter(r["category"] for r in recs for c in r["gate"]["claims"] if c["grade"] == "evidence")))
