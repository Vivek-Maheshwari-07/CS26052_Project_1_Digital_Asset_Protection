"""Build the extra negative image set from the COCO val2017 archive.

    python -I make_negatives.py <val2017.zip> <out_dir> [--n 2000] [--seed 20261026]

Standalone on purpose (standard library + Pillow only) so it can be run in isolated mode (`python -I`) on a downloaded archive.
Nothing is extracted to disk except the selected images, written byte for byte (no re-encoding).

What it does:
  1. checks every member's CRC (detects a corrupt download; it cannot prove authenticity, the archive is served over plain HTTP);
  2. draws a seeded random sample of the images, skips files that do not decode, are smaller than 200 px on a side, or repeat a byte-identical image;
  3. writes <out_dir>/images/coco_<id>.jpg, <out_dir>/manifest.csv (relation `unrelated`, split `test`) and <out_dir>/source.json.

These images are negatives only: they are not part of the registry. They are everyday photographs at most 640 px on the long side, so they are an
easier and different population than the dataset (illustrations, logos, art, phone photos); results on them show false-positive behaviour on
unrelated photos, nothing more. Images come from Flickr under their own licences (see https://cocodataset.org/#termsofuse): use for evaluation only and do not redistribute.
"""
import argparse
import csv
import hashlib
import io
import json
import os
import random
import sys
import zipfile

from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zip_path")
    ap.add_argument("out_dir")
    ap.add_argument("--n", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=20261026)
    ap.add_argument("--min-side", type=int, default=200)
    args = ap.parse_args()

    if os.path.exists(args.out_dir) and os.listdir(args.out_dir):
        sys.exit(f"{args.out_dir} is not empty; refusing to overwrite")
    os.makedirs(os.path.join(args.out_dir, "images"), exist_ok=True)

    h = hashlib.sha256()
    with open(args.zip_path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    zip_sha = h.hexdigest()
    print("archive sha256", zip_sha, "bytes", os.path.getsize(args.zip_path))

    with zipfile.ZipFile(args.zip_path) as z:
        bad = z.testzip()
        if bad:
            sys.exit(f"corrupt member: {bad}")
        names = sorted(n for n in z.namelist() if n.lower().endswith(".jpg"))
        print(len(names), "jpg members, all CRCs ok")
        order = names[:]
        random.Random(args.seed).shuffle(order)

        rows, seen, skipped = [], set(), {"undecodable": 0, "too_small": 0, "duplicate": 0}
        for name in order:
            if len(rows) >= args.n:
                break
            data = z.read(name)
            digest = hashlib.sha256(data).hexdigest()
            if digest in seen:
                skipped["duplicate"] += 1
                continue
            try:
                with Image.open(io.BytesIO(data)) as im:
                    im.load()
                    w, hgt = im.size
            except Exception:
                skipped["undecodable"] += 1
                continue
            if min(w, hgt) < args.min_side:
                skipped["too_small"] += 1
                continue
            seen.add(digest)
            out_name = "coco_" + os.path.splitext(os.path.basename(name))[0] + ".jpg"
            with open(os.path.join(args.out_dir, "images", out_name), "wb") as out:
                out.write(data)
            rows.append({"file": "images/" + out_name, "original_id": "", "relation": "unrelated", "category": "coco_photo",
                         "edit": "", "tool": "coco_val2017", "platform": "", "notes": f"{w}x{hgt}", "split": "test"})

    with open(os.path.join(args.out_dir, "manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["file", "original_id", "relation", "category", "edit", "tool", "platform", "notes", "split"])
        w.writeheader()
        w.writerows(rows)
    json.dump({"source": "COCO val2017 (http://images.cocodataset.org/zips/val2017.zip)", "archive_sha256": zip_sha,
               "archive_bytes": os.path.getsize(args.zip_path), "pool": len(names), "selected": len(rows), "seed": args.seed,
               "min_side": args.min_side, "skipped": skipped,
               "terms": "https://cocodataset.org/#termsofuse (images are from Flickr under their own licences; evaluation use only)"},
              open(os.path.join(args.out_dir, "source.json"), "w"), indent=1)
    print(f"wrote {len(rows)} images, skipped {skipped}")


if __name__ == "__main__":
    main()
