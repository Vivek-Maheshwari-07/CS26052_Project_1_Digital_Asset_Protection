"""Registry for the same-scene test (flaw F1): the platform registry plus extra VISION native photos.

    python -m eval.make_vision_extra_set --base DIR --extra DIR --out DIR

--base  a dataset with originals/, distractors/ and originals.csv (platform_set)
--extra the vision_extra folder (<device>/nat/<D05_I_nat_0001.jpg>)
Writes originals/ = base originals + the extra photos as `vis_D05_0001` etc., distractors/ = base distractors, originals.csv.
No suspects: follow with `python -m eval.make_original_loo_set --src OUT --out DIR2 --only-prefix vis_D05_ ...`.
Files are hard-linked (read only).
"""
import argparse
import csv
import os
import re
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
    ap.add_argument("--base", required=True)
    ap.add_argument("--extra", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    for sub in ("originals", "distractors"):
        d = os.path.join(a.base, sub)
        for f in sorted(os.listdir(d)):
            put(os.path.join(d, f), os.path.join(a.out, sub, f))
    with open(os.path.join(a.base, "originals.csv"), newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    n = 0
    for dev in sorted(os.listdir(a.extra)):
        nat = os.path.join(a.extra, dev, "nat")
        if not os.path.isdir(nat):
            continue
        short = dev.split("_")[0]  # D05
        for f in sorted(os.listdir(nat)):
            m = re.search(r"_(\d{4})\.jpe?g$", f, re.IGNORECASE)
            if not m:
                continue
            oid = f"vis_{short}_{m.group(1)}"
            put(os.path.join(nat, f), os.path.join(a.out, "originals", oid + ".jpg"))
            rows.append({"original_id": oid, "category": "vision_" + dev, "group": oid})
            n += 1
    with open(os.path.join(a.out, "originals.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, ["original_id", "category", "group"])
        w.writeheader()
        w.writerows(rows)
    print(f"{n} extra originals added; registry source ready in {a.out}")


if __name__ == "__main__":
    main()
