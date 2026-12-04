"""Registry-scale test: separate legitimate claims from false ones on the 2,000 extra registered works.

The collage fillers of the overlay set are everyday photos from dataset_negatives/, which the scale registry registers as `xtra_*`.
A claim on the filler that a collage really contains is therefore CORRECT; only other claims on `xtra_*` works are false.
Fillers are reconstructed exactly as make_overlay_set.py drew them (seeded sample of the sorted pool, first 5).
"""
import json
import os
import random
from collections import Counter

ROOT = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset"
pool = sorted(os.path.join(ROOT, "dataset_negatives", "images", f) for f in os.listdir(ROOT + r"\dataset_negatives\images")
              if f.lower().endswith((".jpg", ".jpeg", ".png")))
recs = [json.loads(line) for line in open(ROOT + r"\backend\eval\results_gate\20261031_scale\runs.jsonl", encoding="utf-8") if line.strip()]


def wid(path):
    return "xtra_" + os.path.splitext(os.path.basename(path))[0]


USES = {"o07_collage_2up": [0], "o08_collage_4grid": [1, 2, 3], "o09_picture_in_pic": [4]}
stats = Counter()
false_rows = []
true_filler_claims = 0
for r in recs:
    oid = r["original_id"]
    fill = random.Random(f"20261029-{oid}").sample(pool, 5)
    legit = {wid(fill[i]) for i in USES.get(r["edit"], [])}
    kind = "collage" if r["edit"] in USES else "single-photo"
    stats[kind + " checks"] += 1
    for c in r["gate"]["claims"]:
        w = c["work_id"]
        if not w.startswith("xtra_"):
            continue
        if w in legit:
            true_filler_claims += 1
            stats[kind + " legitimate claim on a filler"] += 1
        else:
            stats[f"{kind} FALSE claim on an extra work ({c['grade']})"] += 1
            false_rows.append((r["file"], w, c["grade"], c["classification"]))
for k in sorted(stats):
    print(f"{k}: {stats[k]}")
print("false claims on extra works:", len(false_rows))
for x in false_rows:
    print("  ", x)
# how many of the legitimate fillers did the gate recognise, per collage edit
for edit, idx in USES.items():
    rs = [r for r in recs if r["edit"] == edit]
    if not rs:
        continue
    need = hit = 0
    for r in rs:
        fill = random.Random(f"20261029-{r['original_id']}").sample(pool, 5)
        for i in idx:
            need += 1
            hit += any(c["work_id"] == wid(fill[i]) for c in r["gate"]["claims"])
    print(f"{edit}: fillers recognised {hit}/{need}")
