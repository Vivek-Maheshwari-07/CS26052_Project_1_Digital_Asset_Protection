"""Head-to-head tables for Day 9: baselines (1% FPR threshold from the 611 leave-one-out negatives) against the gate.

    python -I head_to_head.py > head_to_head.md
Inputs are the stored result folders; nothing is recomputed except the changed-pixel fraction of the MagicBrush pairs.
"""
import csv
import json
from collections import defaultdict

import numpy as np
from PIL import Image

ROOT = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset"
BASE = ROOT + r"\backend\eval\results_baselines\20261028_external"
METHODS = [("phash", "pHash"), ("pdq", "PDQ"), ("clip", "CLIP"), ("dino", "DINOv2"), ("sscd", "SSCD")]

summ = json.load(open(BASE + r"\summary.json"))
thr1 = {m: summ[f"{m}|orient3"]["tpr_1_thr"] for m, _ in METHODS}
thr0 = {m: summ[f"{m}|orient3"]["thr_zero_fp"] for m, _ in METHODS}

det1 = defaultdict(dict)  # file -> method -> bool
det0 = defaultdict(dict)
meta = {}
for r in csv.DictReader(open(BASE + r"\per_suspect_scores.csv", encoding="utf-8")):
    if r["tta"] != "orient3":
        continue
    ok = r["top1_correct"] == "1"
    s = float(r["top1_score"])
    det1[r["file"]][r["method"]] = ok and s > thr1[r["method"]]
    det0[r["file"]][r["method"]] = ok and s > thr0[r["method"]]
    meta[r["file"]] = r


def gate(path):
    out = {}
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        cl = [c for c in r["gate"]["claims"] if c["work_id"] == r["original_id"]]
        out[r["file"]] = ("evidence" if any(c["grade"] == "evidence" for c in cl) else "lead" if cl else "none")
    return out


G = gate(ROOT + r"\backend\eval\results_gate\20261028_platform\runs.jsonl")
G.update(gate(ROOT + r"\backend\eval\results_gate\20261028_magicbrush\runs.jsonl"))

# MagicBrush: measured pixel change
for f in list(meta):
    if f.startswith("suspects/mb_"):
        oid = f.split("suspects/")[1].split("__")[0]
        o = np.asarray(Image.open(f"{ROOT}\\dataset_external\\magicbrush_set\\originals\\{oid}.png").convert("L"), float)
        e = np.asarray(Image.open(f"{ROOT}\\dataset_external\\magicbrush_set\\{f}").convert("L"), float)
        if o.shape != e.shape:  # some edits are stored at a larger size than their source
            e = np.asarray(Image.fromarray(e.astype("uint8")).resize(o.shape[::-1]), float)
        meta[f]["changed"] = float((np.abs(o - e) > 25).mean())

sets = {}
for f, r in meta.items():
    if r["edit"] in ("facebook_high", "facebook_low", "whatsapp", "copydays_strong"):
        sets.setdefault(r["edit"], []).append(f)
    elif f.startswith("suspects/mb_"):
        c = r["changed"]
        sets.setdefault("MagicBrush: <5% changed" if c < .05 else "MagicBrush: 5-15%" if c < .15 else "MagicBrush: >15%", []).append(f)
order = ["whatsapp", "facebook_high", "facebook_low", "copydays_strong", "MagicBrush: <5% changed", "MagicBrush: 5-15%", "MagicBrush: >15%"]


def pct(k, n):
    return f"{100 * k / n:.1f}%"


def table(title, det):
    print(f"\n### {title}\n")
    print("| set | n | " + " | ".join(n for _, n in METHODS) + " | gate evidence | gate any claim |")
    print("|---|---|" + "---|" * (len(METHODS) + 2))
    for s in order:
        fs = sets.get(s, [])
        if not fs:
            continue
        n = len(fs)
        cells = [pct(sum(det[f][m] for f in fs), n) for m, _ in METHODS]
        ev = sum(G[f] == "evidence" for f in fs)
        anyc = sum(G[f] in ("evidence", "lead") for f in fs)
        print(f"| {s} | {n} | " + " | ".join(cells) + f" | {pct(ev, n)} | {pct(anyc, n)} |")


print("# Head-to-head on the external sets (Day 9, 28 Oct 2026)")
print(f"\nBaseline thresholds (orient3) set on 611 leave-one-out negatives: 1% FPR = " + ", ".join(f"{n} {thr1[m]:.3f}" for m, n in METHODS))
table("Baselines at the 1% false-positive threshold", det1)
table("Baselines at zero false positives on the 611 negatives", det0)
