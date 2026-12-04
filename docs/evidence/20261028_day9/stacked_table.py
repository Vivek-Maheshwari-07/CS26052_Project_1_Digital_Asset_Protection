"""Per-recipe outcome of the stacked-edit run (flaw survey test 3), plus every wrong-work evidence pair."""
import json
from collections import Counter, defaultdict

p = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset\backend\eval\results_gate\20261029_stacked\runs.jsonl"
recs = [json.loads(line) for line in open(p, encoding="utf-8") if line.strip()]
print(f"{len(recs)} results, {sum('error' in r for r in recs)} errors")
agg = defaultdict(lambda: dict(n=0, retrieved=0, evidence=0, lead=0, none=0, tier=Counter(), by_dev=Counter()))
wrong = Counter()
for r in recs:
    if "error" in r:
        continue
    a = agg[r["edit"]]
    g = r["gate"]
    a["n"] += 1
    a["retrieved"] += any(c["work_id"] == r["original_id"] for c in g["candidates"])
    ok = [c for c in g["claims"] if c["work_id"] == r["original_id"]]
    if any(c["grade"] == "evidence" for c in ok):
        a["evidence"] += 1
        a["by_dev"][r["category"]] += 1
    elif ok:
        a["lead"] += 1
    else:
        a["none"] += 1
    a["tier"][next((c["classification"] for c in g["candidates"] if c["work_id"] == r["original_id"]), "not_retrieved")] += 1
    for c in g["claims"]:
        if c["grade"] == "evidence" and c["work_id"] != r["original_id"]:
            wrong[(r["original_id"], c["work_id"], r["edit"])] += 1
print("| recipe | n | original retrieved | evidence | lead only | no claim | classification of the true work |")
print("|---|---|---|---|---|---|---|")
for s in sorted(agg):
    a = agg[s]
    n = a["n"]
    cls = ", ".join(f"{k} {v}" for k, v in a["tier"].most_common())
    print(f"| {s} | {n} | {100 * a['retrieved'] / n:.0f}% | {100 * a['evidence'] / n:.0f}% | {100 * a['lead'] / n:.0f}% | {100 * a['none'] / n:.0f}% | {cls} |")
tot = sum(a["n"] for a in agg.values())
print(f"| all | {tot} | {100 * sum(a['retrieved'] for a in agg.values()) / tot:.0f}% | {100 * sum(a['evidence'] for a in agg.values()) / tot:.0f}% "
      f"| {100 * sum(a['lead'] for a in agg.values()) / tot:.0f}% | {100 * sum(a['none'] for a in agg.values()) / tot:.0f}% | |")
print("\nwrong-work evidence claims:", sum(wrong.values()))
for k, v in sorted(wrong.items()):
    print("  ", k, v)
