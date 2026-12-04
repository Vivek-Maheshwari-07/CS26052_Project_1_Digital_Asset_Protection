"""Per-step outcome of the degradation ladder run (flaw survey test 2)."""
import json
from collections import defaultdict

p = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset\backend\eval\results_gate\20261029_ladder\runs.jsonl"
recs = [json.loads(line) for line in open(p, encoding="utf-8") if line.strip()]
errs = sum("error" in r for r in recs)
order = [r["edit"] for r in recs[:16]]
order = ["resize_50", "resize_35", "resize_25", "resize_15", "resize_10", "jpeg_q50", "jpeg_q30", "jpeg_q15", "jpeg_q10", "jpeg_q5",
         "blur_s1", "blur_s2", "blur_s3", "noise_s1", "noise_s2", "noise_s3"]
agg = defaultdict(lambda: dict(n=0, retrieved=0, evidence=0, lead=0, none=0, wrong_ev=0, tier=defaultdict(int)))
for r in recs:
    if "error" in r:
        continue
    a = agg[r["edit"]]
    a["n"] += 1
    g = r["gate"]
    a["retrieved"] += any(c["work_id"] == r["original_id"] for c in g["candidates"])
    ok = [c for c in g["claims"] if c["work_id"] == r["original_id"]]
    if any(c["grade"] == "evidence" for c in ok):
        a["evidence"] += 1
    elif ok:
        a["lead"] += 1
    else:
        a["none"] += 1
    a["wrong_ev"] += sum(c["grade"] == "evidence" and c["work_id"] != r["original_id"] for c in g["claims"])
    top = next((c["classification"] for c in g["candidates"] if c["work_id"] == r["original_id"]), "not_retrieved")
    a["tier"][top] += 1
print(f"{len(recs)} results, {errs} errors")
print("| step | n | original retrieved | evidence | lead only | no claim | wrong-work evidence | classification of the true work |")
print("|---|---|---|---|---|---|---|---|")
for s in order:
    a = agg[s]
    n = a["n"]
    cls = ", ".join(f"{k} {v}" for k, v in sorted(a["tier"].items(), key=lambda kv: -kv[1]))
    print(f"| {s} | {n} | {100 * a['retrieved'] / n:.0f}% | {100 * a['evidence'] / n:.0f}% | {100 * a['lead'] / n:.0f}% | {100 * a['none'] / n:.0f}% | {a['wrong_ev']} | {cls} |")
