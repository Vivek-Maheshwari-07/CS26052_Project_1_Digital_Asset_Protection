"""Merge gate-evaluation datasets into one (Day 9), so the baseline comparison runs once over every external set.

    python -m eval.merge_datasets --out DIR SET1 SET2 ...
    python -m eval.merge_datasets --out DIR --seed-gallery OLD_GALLERY.pkl --seed-out NEW_CACHE_DIR SET1 SET2 ...

Originals, distractors and suspects are hard-linked (copied if linking fails); manifest.csv and originals.csv are concatenated.
Colliding names must hold identical bytes (distractors do); anything else is an error.
--seed-gallery keeps only the descriptors of an earlier gallery.pkl that belong to the merged gallery, so a baseline run
extracts just the images that are new.
"""
import argparse
import csv
import filecmp
import os
import pickle
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def put(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst):
        if not filecmp.cmp(src, dst, shallow=False):
            raise SystemExit(f"name collision with different bytes: {dst}")
        return
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sets", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed-gallery")
    ap.add_argument("--seed-out")
    a = ap.parse_args()

    manifest, originals = [], []
    for s in a.sets:
        for sub in ("originals", "distractors", "suspects"):
            d = os.path.join(s, sub)
            for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
                put(os.path.join(d, f), os.path.join(a.out, sub, f))
        manifest += read(os.path.join(s, "manifest.csv"))
        originals += read(os.path.join(s, "originals.csv"))
    cols = list(manifest[0].keys())
    with open(os.path.join(a.out, "manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols)
        w.writeheader()
        w.writerows(manifest)
    with open(os.path.join(a.out, "originals.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["original_id", "category", "group"])
        w.writeheader()
        w.writerows(originals)
    print(f"{len(originals)} originals, {len(manifest)} suspects merged into {a.out}")

    if a.seed_gallery:
        from eval import gate_eval as G
        entries, _, _ = G.registry_entries(a.out)
        want = {wid for wid, _, _ in entries}
        with open(a.seed_gallery, "rb") as f:
            st = pickle.load(f)
        keep = [i for i, k in enumerate(st["keys"]) if k in want]
        new = {"keys": [st["keys"][i] for i in keep], "arrays": {m: [v[i] for i in keep] for m, v in st["arrays"].items()}}
        os.makedirs(a.seed_out, exist_ok=True)
        with open(os.path.join(a.seed_out, "gallery.pkl"), "wb") as f:
            pickle.dump(new, f)
        print(f"seeded gallery cache: {len(keep)} of {len(want)} gallery works already have descriptors")


if __name__ == "__main__":
    main()
