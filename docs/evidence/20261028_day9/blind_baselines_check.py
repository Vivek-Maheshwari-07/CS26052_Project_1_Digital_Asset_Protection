"""Checks on the baselines run over the blind set (read-only; no model, no network).

1. Leave-one-out suspects (relation 'unrelated', edit 'leave_one_out') must never match their own source photo: their own
   work is removed from the gallery, so the score of the true work is -inf and the top-1 can never be that work.
2. How many of the 160 same-scene suspects does each method call 'related' at its 1% and zero-false-positive thresholds,
   and do the three known near-identical-frame pairs show up for the baselines too?
"""
import csv
import json
import os
from collections import defaultdict

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "..", "backend", "eval", "results_baselines", "20261112_blind")
OUT = os.path.normpath(OUT)
rows = list(csv.DictReader(open(os.path.join(OUT, "per_suspect_scores.csv"), encoding="utf-8")))
summ = json.load(open(os.path.join(OUT, "summary.json"), encoding="utf-8"))

# 1. self-match
bad = 0
loo = [r for r in rows if r["relation"] == "unrelated" and r["tta"] == "orient3"]
for r in loo:
    stem = os.path.splitext(os.path.basename(r["file"]))[0]
    if r["top1_work"] == stem or r["true_score"] not in ("-inf", "") and r["true_score"] != "-inf":
        bad += 1
print(f"same-scene (leave-one-out) suspect rows, orient3: {len(loo)}; rows where the suspect matched its own source or had a true-work score: {bad}")

# 2. near-identical pairs: pairs whose top-1 is another native photo with a very high score
PAIRS = [("vis_D15_0004", "vis_D15_0026"), ("vis_D27_0007", "vis_D27_0024"), ("vis_D27_0010", "vis_D27_0031")]
by = defaultdict(dict)
for r in loo:
    by[r["method"]][os.path.splitext(os.path.basename(r["file"]))[0]] = r
print("\nTop-1 match and score of the suspects that belong to the three near-identical-frame pairs (orient3):")
for m in ["phash", "pdq", "clip", "dino", "sscd"]:
    cells = []
    for a, b in PAIRS:
        for s, other in ((a, b), (b, a)):
            r = by[m].get(s)
            if r:
                cells.append(f"{s}->{r['top1_work']} {float(r['top1_score']):.3f}{'*' if r['top1_work'] == other else ''}")
    print(f"- {m}: " + "; ".join(cells))
print("(* = the baseline's top-1 is the near-identical partner frame)")
