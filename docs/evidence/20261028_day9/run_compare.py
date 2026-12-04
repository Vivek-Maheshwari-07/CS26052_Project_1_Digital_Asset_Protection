"""Two gate runs on the same suspects, side by side: false/real claims, leads, candidates, tiles and timings.

    python run_compare.py OLD_FOLDER NEW_FOLDER [--false-all]      (folders under backend/eval/results_gate)
By default it treats every claim on a work other than `original_id` as false (leave-one-out style runs, original_id empty = unrelated)."""
import json
import statistics
import sys

R = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset\backend\eval\results_gate"


def load(folder):
    return [json.loads(line) for line in open(R + "\\" + folder + "\\runs.jsonl", encoding="utf-8") if line.strip()]


def summarise(rs):
    rs = [r for r in rs if "gate" in r]
    n = len(rs)

    def claims(r, grade):
        return [c for c in r["gate"]["claims"] if c["grade"] == grade and c["work_id"] != r.get("original_id")]
    ev = sum(bool(claims(r, "evidence")) for r in rs)
    lead_only = sum(bool(claims(r, "lead")) and not claims(r, "evidence") for r in rs)
    none = n - ev - lead_only
    t = sorted(r["gate"]["timings"]["total"] for r in rs)
    g = sorted(r["gate"]["timings"]["g1_retrieve"] for r in rs)
    cands = statistics.mean(len(r["gate"]["candidates"]) for r in rs)
    tiles = sum(bool(c["metrics"].get("via_tile")) for r in rs for c in r["gate"]["candidates"])
    return dict(n=n, ev=ev, lead=lead_only, none=none, t50=statistics.median(t), t95=t[int(0.95 * (n - 1))], g50=statistics.median(g),
                cands=cands, tiles=tiles, errors=0)


old_f, new_f = sys.argv[1], sys.argv[2]
rows = []
for name, f in (("v1.3.0", old_f), ("v2-dev", new_f)):
    rs = load(f)
    s = summarise(rs)
    s["errors"] = sum("error" in r for r in rs)
    rows.append((name, f, s))
print("| config | run | checks | errors | false evidence | lead only | no claim | median total s | p95 total s | median retrieval s | mean candidates | tile candidates |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")
for name, f, s in rows:
    print(f"| {name} | {f} | {s['n']} | {s['errors']} | {s['ev']} ({100 * s['ev'] / s['n']:.1f}%) | {s['lead']} ({100 * s['lead'] / s['n']:.1f}%) | {s['none']} | "
          f"{s['t50']:.1f} | {s['t95']:.1f} | {s['g50']:.2f} | {s['cands']:.2f} | {s['tiles']} |")
