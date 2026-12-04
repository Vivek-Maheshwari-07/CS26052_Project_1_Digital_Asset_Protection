"""A gate-evaluation dataset that keeps only some suspects of another one (same registry), hard-linked.

    python -m eval.subset_dataset --src DIR --out DIR --edits o07_collage_2up,o08_collage_4grid,o09_picture_in_pic
    python -m eval.subset_dataset --src DIR --out DIR --relations unrelated --limit 300 --seed 7
"""
import argparse
import csv
import os
import random
import shutil


def put(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst):
        return
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--edits", default="", help="comma list of manifest `edit` values to keep")
    ap.add_argument("--relations", default="", help="comma list of manifest `relation` values to keep")
    ap.add_argument("--limit", type=int, default=0, help="keep a seeded random sample of at most N of the selected suspects")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()

    with open(os.path.join(a.src, "manifest.csv"), newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    edits = {e for e in a.edits.split(",") if e}
    rels = {e for e in a.relations.split(",") if e}
    keep = [r for r in rows if (not edits or r["edit"] in edits) and (not rels or r["relation"] in rels)]
    if a.limit and len(keep) > a.limit:
        keep = random.Random(a.seed).sample(keep, a.limit)
        keep.sort(key=lambda r: r["file"])
    for sub in ("originals", "distractors"):
        d = os.path.join(a.src, sub)
        for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            put(os.path.join(d, fn), os.path.join(a.out, sub, fn))
    for r in keep:
        src = os.path.join(a.src, r["file"])
        if not os.path.isfile(src):
            src = os.path.join(a.src, "suspects", r["file"])
        put(src, os.path.join(a.out, r["file"]))
    shutil.copy(os.path.join(a.src, "originals.csv"), os.path.join(a.out, "originals.csv"))
    with open(os.path.join(a.out, "manifest.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0].keys()))
        w.writeheader()
        w.writerows(keep)
    print(f"{len(keep)} of {len(rows)} suspects kept in {a.out}")


if __name__ == "__main__":
    main()
