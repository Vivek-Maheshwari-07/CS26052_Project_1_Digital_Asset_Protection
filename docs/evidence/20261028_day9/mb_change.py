import json
import numpy as np
from PIL import Image

root = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset"
recs = [json.loads(l) for l in open(root + r"\backend\eval\results_gate\20261028_magicbrush\runs.jsonl", encoding="utf-8") if l.strip()]
rows = []
for r in recs:
    o = np.asarray(Image.open(f"{root}\\dataset_external\\magicbrush_set\\originals\\{r['original_id']}.png").convert("L"), float)
    e = np.asarray(Image.open(f"{root}\\dataset_external\\magicbrush_set\\{r['file']}").convert("L"), float)
    if o.shape != e.shape:
        e = np.asarray(Image.fromarray(e.astype("uint8")).resize(o.shape[::-1]), float)
    changed = float((np.abs(o - e) > 25).mean())
    cl = r["gate"]["claims"]
    ok = [c for c in cl if c["work_id"] == r["original_id"]]
    ev = any(c["grade"] == "evidence" for c in ok)
    ld = any(c["grade"] == "lead" for c in ok)
    rows.append((changed, ev, ld, r["relation"]))
rows.sort()
bins = [(0, .05), (.05, .15), (.15, .30), (.30, 1.01)]
for lo, hi in bins:
    s = [x for x in rows if lo <= x[0] < hi]
    if s:
        print(f"changed pixels {lo:.2f}-{min(hi,1):.2f}: n={len(s):2d} evidence={sum(x[1] for x in s)} lead_only={sum((not x[1]) and x[2] for x in s)} none={sum((not x[1]) and (not x[2]) for x in s)}")
print("by relation, median changed fraction:")
for rel in ("ai_light", "ai_medium", "ai_heavy"):
    v = [x[0] for x in rows if x[3] == rel]
    print(rel, len(v), "median %.3f" % np.median(v))
