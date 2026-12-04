"""Build a gate-evaluation dataset of AI edits from a MagicBrush parquet shard (Day 9).

    python -m eval.make_magicbrush_set --shard FILE.parquet --base-dataset DIR --out DIR [--max N] [--pyarrow-path DIR]

Only turn 1 of each session is used: its source image is the untouched original, its target the AI edit.
The relation follows how much of the image the annotators' edit mask covers:
    < 15% of pixels -> ai_light,  15-40% -> ai_medium,  > 40% -> ai_heavy   (rule fixed before looking at any gate result)
The registry noise (distractors/) is taken from --base-dataset as in make_platform_set.
MagicBrush (Zhang et al., NeurIPS 2023) is CC BY 4.0; the source photographs are COCO images, resized to 512 px.
"""
import argparse
import csv
import io
import os
import shutil
import sys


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
    ap.add_argument("--shard", required=True)
    ap.add_argument("--base-dataset", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max", type=int, default=0, help="keep at most N pairs (0 = all turn-1 pairs in the shard)")
    ap.add_argument("--pyarrow-path", help="folder holding a pyarrow install, when it is not in the environment")
    a = ap.parse_args()
    if a.pyarrow_path:
        sys.path.insert(0, a.pyarrow_path)
    import numpy as np
    import pyarrow.parquet as pq
    from PIL import Image

    pf = pq.ParquetFile(a.shard)
    rows, origs, seen = [], [], set()
    for g in range(pf.num_row_groups):  # one row group at a time: the images are large
        t = pf.read_row_group(g).to_pylist()
        for r in t:
            if r["turn_index"] != 1 or r["img_id"] in seen:
                continue
            if a.max and len(rows) >= a.max:
                break
            seen.add(r["img_id"])
            oid = "mb_" + r["img_id"]
            src = Image.open(io.BytesIO(r["source_img"]["bytes"])).convert("RGB")
            tgt = Image.open(io.BytesIO(r["target_img"]["bytes"])).convert("RGB")
            mask = np.array(Image.open(io.BytesIO(r["mask_img"]["bytes"])).convert("L").resize(src.size))
            frac = float((mask > 127).mean())
            rel = "ai_light" if frac < 0.15 else "ai_medium" if frac < 0.40 else "ai_heavy"
            os.makedirs(os.path.join(a.out, "originals"), exist_ok=True)
            os.makedirs(os.path.join(a.out, "suspects"), exist_ok=True)
            src.save(os.path.join(a.out, "originals", oid + ".png"))
            tgt.save(os.path.join(a.out, "suspects", oid + "__edit.png"))
            rows.append({"file": f"suspects/{oid}__edit.png", "original_id": oid, "relation": rel, "category": "magicbrush",
                         "edit": f"mask_{frac:.2f}", "tool": "MagicBrush (AI edit)", "platform": "",
                         "notes": r["instruction"].replace("\n", " ")[:200], "split": ""})
            origs.append({"original_id": oid, "category": "magicbrush", "group": oid})
        if a.max and len(rows) >= a.max:
            break

    base = os.path.join(a.base_dataset, "distractors")
    for f in sorted(os.listdir(base)):
        put(os.path.join(base, f), os.path.join(a.out, "distractors", f))

    cols = ["file", "original_id", "relation", "category", "edit", "tool", "platform", "notes", "split"]
    with open(os.path.join(a.out, "manifest.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cols)
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(a.out, "originals.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, ["original_id", "category", "group"])
        w.writeheader()
        w.writerows(origs)
    from collections import Counter
    print(len(rows), "pairs;", dict(Counter(r["relation"] for r in rows)))


if __name__ == "__main__":
    main()
