"""Registry-scale comparison (flaw survey test 5): the same 390 checks at 2,890 works against the earlier 890-work results."""
import json
import statistics
from collections import Counter

R = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset\backend\eval\results_gate"
OLD = ["20261028_platform", "20261029_stacked", "20261029_ladder", "20261031_overlay"]


def load(folder):
    out = {}
    for line in open(f"{R}\\{folder}\\runs.jsonl", encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            out[r["file"]] = r
    return out


new = load("20261031_scale")
old = {}
for f in OLD:
    old.update(load(f))


def outcome(r):
    g = r["gate"]
    got = any(c["work_id"] == r["original_id"] for c in g["candidates"])
    ok = [c for c in g["claims"] if c["work_id"] == r["original_id"]]
    grade = "evidence" if any(c["grade"] == "evidence" for c in ok) else "lead" if ok else "none"
    return got, grade


print(f"{len(new)} checks at 2,890 works, {sum('error' in r for r in new.values())} errors; matched with the 890-work run: "
      f"{sum(f in old for f in new)}")
rows = Counter()
trans = Counter()
by_edit = {}
for f, r in new.items():
    if "error" in r or f not in old or "error" in old[f]:
        continue
    g0, e0 = outcome(old[f])
    g1, e1 = outcome(r)
    trans[(e0, e1)] += 1
    k = r["edit"]
    d = by_edit.setdefault(k, dict(n=0, ret0=0, ret1=0, ev0=0, ev1=0))
    d["n"] += 1
    d["ret0"] += g0
    d["ret1"] += g1
    d["ev0"] += e0 == "evidence"
    d["ev1"] += e1 == "evidence"
print("\n| edit | n | retrieved at 890 | retrieved at 2,890 | evidence at 890 | evidence at 2,890 |")
print("|---|---|---|---|---|---|")
for k in sorted(by_edit):
    d = by_edit[k]
    n = d["n"]
    print(f"| {k} | {n} | {d['ret0']}/{n} | {d['ret1']}/{n} | {d['ev0']}/{n} | {d['ev1']}/{n} |")
tot = {k: sum(d[k] for d in by_edit.values()) for k in ("n", "ret0", "ret1", "ev0", "ev1")}
print(f"| **all** | {tot['n']} | {tot['ret0']} | {tot['ret1']} | {tot['ev0']} | {tot['ev1']} |")
print("\ngrade transitions (890 -> 2,890):", dict(trans))

xtra_ev = [(f, c["work_id"], c["grade"]) for f, r in new.items() if "gate" in r for c in r["gate"]["claims"] if c["work_id"].startswith("xtra_")]
print("\nclaims on the 2,000 extra works (all false by definition):", len(xtra_ev), xtra_ev[:5])
wrong = Counter((r["original_id"], c["work_id"]) for r in new.values() if "gate" in r for c in r["gate"]["claims"]
                if c["grade"] == "evidence" and c["work_id"] != r["original_id"])
print("wrong-work evidence claims:", sum(wrong.values()), dict(wrong))


def t(rs, key):
    v = [r["gate"]["timings"][key] for r in rs if "gate" in r]
    v.sort()
    return statistics.median(v), v[int(0.95 * (len(v) - 1))]


common = [f for f in new if f in old and "gate" in new[f] and "gate" in old[f]]
print("\nlatency (s), same checks: stage | median 890 | p95 890 | median 2,890 | p95 2,890")
for key in ("g1_retrieve", "total"):
    a = t([old[f] for f in common], key)
    b = t([new[f] for f in common], key)
    print(f"  {key}: {a[0]:.2f} | {a[1]:.2f} | {b[0]:.2f} | {b[1]:.2f}")
cand0 = statistics.mean(len(old[f]["gate"]["candidates"]) for f in common)
cand1 = statistics.mean(len(new[f]["gate"]["candidates"]) for f in common)
print(f"  mean candidates verified per check: {cand0:.2f} -> {cand1:.2f}")
