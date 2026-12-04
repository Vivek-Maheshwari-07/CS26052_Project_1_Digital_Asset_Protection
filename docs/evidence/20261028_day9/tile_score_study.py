"""Is a cheap first pass possible for the query tiles?  Descriptive, from stored runs (no new run).

For every check run with tiles on, the best DINO score over all candidates is the best of the whole image, the crop vectors and the
query windows.  If the best score of a collage (true work found through a tile) is clearly above the best score of an unrelated
photograph, a cheap test could decide whether the full tiling is worth running.
"""
import json

import numpy as np

R = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset\backend\eval\results_gate"


def load(folder):
    return [json.loads(line) for line in open(R + "\\" + folder + "\\runs.jsonl", encoding="utf-8") if line.strip()]


def q(a):
    a = np.array(a, float)
    return " / ".join(f"{np.percentile(a, p):.2f}" for p in (5, 25, 50, 75, 95)) + f"  (n={len(a)})"


print("percentiles p5 / p25 / p50 / p75 / p95 of the DINO score\n")
col = load("20261102_collage_v2dev_890")
for edit in ("o07_collage_2up", "o08_collage_4grid", "o09_picture_in_pic"):
    v = []
    for r in col:
        if r["edit"] != edit or "gate" not in r:
            continue
        c = next((c for c in r["gate"]["candidates"] if c["work_id"] == r["original_id"]), None)
        if c is not None:
            v.append(c["metrics"]["dino_sim"])
    print(f"collage {edit}: score of the true work    {q(v)}")
for name, folder in (("unrelated COCO photographs", "20261102_coco300_v2dev"), ("same-scene photographs", "20261102_f1_loo_v2dev")):
    v = []
    for r in load(folder):
        if "gate" in r and r["gate"]["candidates"]:
            v.append(max(c["metrics"]["dino_sim"] for c in r["gate"]["candidates"]))
    print(f"{name}: best score over candidates {q(v)}")
