"""Step 2 (F11): the collage checks under the candidate config (query tiles + stricter Tier 1) against the v1.3.0 results.

    python collage_compare.py NEW_RUN_FOLDER [OLD_RUN_FOLDER ...]      (folders under backend/eval/results_gate)
Pairs every check by its file name; reports per collage type: original among the candidates, evidence (Tier 1) on the true
work, any claim on the true work, no claim, wrong-work evidence, share of true candidates found through a query tile, timings."""
import json
import statistics
import sys
from collections import defaultdict

R = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset\backend\eval\results_gate"


def load(folder):
    out = {}
    for line in open(f"{R}\\{folder}\\runs.jsonl", encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            out[r["file"]] = r
    return out


new = load(sys.argv[1])
old = {}
for f in sys.argv[2:]:
    old.update(load(f))


def outcome(r):
    g = r["gate"]
    true_c = next((c for c in g["candidates"] if c["work_id"] == r["original_id"]), None)
    ok = [c for c in g["claims"] if c["work_id"] == r["original_id"]]
    ev = any(c["grade"] == "evidence" for c in ok)
    wrong = sum(c["grade"] == "evidence" and c["work_id"] != r["original_id"] for c in g["claims"])
    return dict(ret=true_c is not None, ev=ev, any=bool(ok), wrong=wrong, tile=bool(true_c and true_c["metrics"].get("via_tile")),
                total=g["timings"]["total"], g1=g["timings"]["g1_retrieve"])


rows = defaultdict(lambda: defaultdict(list))
for f, r in new.items():
    if "error" in r or f not in old or "error" in old[f]:
        continue
    rows[r["edit"]]["new"].append(outcome(r))
    rows[r["edit"]]["old"].append(outcome(old[f]))
print(f"{len(new)} checks in the new run, {sum('error' in r for r in new.values())} errors; paired with the old results: {sum(f in old for f in new)}\n")
print("| collage | n | found (v1.3.0 -> v2-dev) | evidence (v1.3.0 -> v2-dev) | any claim (v1.3.0 -> v2-dev) | no claim (v1.3.0 -> v2-dev) | wrong-work evidence (v1.3.0 -> v2-dev) | found through a tile | median total s (v1.3.0 -> v2-dev) | median retrieval s (v1.3.0 -> v2-dev) |")
print("|---|---|---|---|---|---|---|---|---|---|")
tot = defaultdict(lambda: [0, 0])
for e in sorted(rows):
    o, n = rows[e]["old"], rows[e]["new"]
    k = len(n)

    def s(key):
        return f"{sum(x[key] for x in o)} -> {sum(x[key] for x in n)}"
    print(f"| {e} | {k} | {s('ret')} | {s('ev')} | {s('any')} | {sum(not x['any'] for x in o)} -> {sum(not x['any'] for x in n)} | {s('wrong')} | "
          f"{sum(x['tile'] for x in n)} | {statistics.median(x['total'] for x in o):.1f} -> {statistics.median(x['total'] for x in n):.1f} | "
          f"{statistics.median(x['g1'] for x in o):.2f} -> {statistics.median(x['g1'] for x in n):.2f} |")
