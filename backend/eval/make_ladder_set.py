"""Degradation ladder (flaw survey test 2): where does the gate's grade drop from evidence to lead to nothing?

    python -m eval.make_ladder_set --src DATASET_DIR --out DIR [--per-device 10] [--seed 20261029]

Takes native photos of --src (originals whose id starts with `vis_`, so a mix of phones), a seeded sample per device, and writes
16 degraded copies of each as suspects (relation `classical`, edit = the step name):
    resize_50 .. resize_10   long side shrunk to 50/35/25/15/10 % (saved as JPEG quality 90)
    jpeg_q50 .. jpeg_q5      full size re-saved at JPEG quality 50/30/15/10/5
    blur_s1 .. blur_s3       Gaussian blur, sigma = 0.1/0.25/0.5 % of the long side (saved as JPEG quality 92)
    noise_s1 .. noise_s3     Gaussian noise, sigma 5/10/20 grey levels (saved as JPEG quality 92)
The registry stays that of --src (originals and distractors are hard-linked), so the run is comparable with the platform run.
EXIF orientation is applied before degrading (the gate also applies it), so no copy is accidentally rotated.
"""
import argparse
import csv
import os
import random
import shutil

import numpy as np
from PIL import Image, ImageFilter, ImageOps

STEPS = ([("resize_%d" % p, ("resize", p / 100.0)) for p in (50, 35, 25, 15, 10)]
         + [("jpeg_q%d" % q, ("jpeg", q)) for q in (50, 30, 15, 10, 5)]
         + [("blur_s%d" % i, ("blur", f)) for i, f in ((1, 0.001), (2, 0.0025), (3, 0.005))]
         + [("noise_s%d" % i, ("noise", s)) for i, s in ((1, 5), (2, 10), (3, 20))])


def put(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst):
        return
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def degrade(img, kind, arg, rng):
    """Returns (image, jpeg quality to save with)."""
    if kind == "resize":
        w, h = img.size
        s = arg
        return img.resize((max(8, round(w * s)), max(8, round(h * s))), Image.LANCZOS), 90
    if kind == "jpeg":
        return img, arg
    if kind == "blur":
        return img.filter(ImageFilter.GaussianBlur(radius=arg * max(img.size))), 92
    a = np.asarray(img, dtype=np.float32) + rng.normal(0, arg, (img.size[1], img.size[0], 3)).astype(np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 92


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--per-device", type=int, default=10)
    ap.add_argument("--seed", type=int, default=20261029)
    ap.add_argument("--only", default="", help="comma list of recipe names to write (default: all)")
    a = ap.parse_args()

    for sub in ("originals", "distractors"):
        d = os.path.join(a.src, sub)
        for f in sorted(os.listdir(d)):
            put(os.path.join(d, f), os.path.join(a.out, sub, f))
    shutil.copy(os.path.join(a.src, "originals.csv"), os.path.join(a.out, "originals.csv"))

    vis = sorted(f for f in os.listdir(os.path.join(a.src, "originals")) if f.startswith("vis_"))
    by_dev = {}
    for f in vis:
        by_dev.setdefault(f.split("_")[1], []).append(f)
    rng = random.Random(a.seed)
    nrng = np.random.default_rng(a.seed)
    chosen = []
    for dev in sorted(by_dev):
        chosen += sorted(rng.sample(by_dev[dev], min(a.per_device, len(by_dev[dev]))))

    rows = []
    for f in chosen:
        oid = os.path.splitext(f)[0]
        with Image.open(os.path.join(a.src, "originals", f)) as im:
            base = ImageOps.exif_transpose(im).convert("RGB")
        for name, (kind, arg) in STEPS:
            if a.only and name not in a.only.split(","):
                continue
            img, q = degrade(base, kind, arg, nrng)
            rel = f"suspects/{oid}__{name}.jpg"
            os.makedirs(os.path.join(a.out, "suspects"), exist_ok=True)
            img.save(os.path.join(a.out, rel), "JPEG", quality=q)
            rows.append({"file": rel, "original_id": oid, "relation": "classical", "category": "ladder_" + oid.split("_")[1],
                         "edit": name, "tool": "make_ladder_set.py", "platform": "", "notes": "", "split": ""})
        print(oid, flush=True)
    cols = ["file", "original_id", "relation", "category", "edit", "tool", "platform", "notes", "split"]
    with open(os.path.join(a.out, "manifest.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cols)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(chosen)} originals x {len(STEPS)} steps = {len(rows)} suspects written to {a.out}")


if __name__ == "__main__":
    main()
