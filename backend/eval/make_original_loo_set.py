"""Leave-one-out test on a dataset's own originals (Day 9b): same-scene / same-device false-evidence rate.

    python -m eval.make_original_loo_set --src DATASET_DIR --out DIR

Every original becomes a suspect (relation `unrelated`) that is checked against the registry WITHOUT itself
(`exclude_id`, evaluation only). Any claim on any other work is then a false claim; shots of the same scene by the same
phone are the interesting cases. Files are hard-linked, nothing in --src is modified.
"""
import argparse
import csv
import os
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
    ap.add_argument("--only-prefix", nargs="*", default=[], help="check only originals whose id starts with one of these (the rest stay registered)")
    a = ap.parse_args()

    rows = []
    with open(os.path.join(a.src, "originals.csv"), newline="", encoding="utf-8-sig") as f:
        cats = {r["original_id"]: r["category"] for r in csv.DictReader(f)}
    for sub in ("originals", "distractors"):
        d = os.path.join(a.src, sub)
        for f in sorted(os.listdir(d)):
            put(os.path.join(d, f), os.path.join(a.out, sub, f))
    for f in sorted(os.listdir(os.path.join(a.src, "originals"))):
        oid, ext = os.path.splitext(f)
        if a.only_prefix and not oid.startswith(tuple(a.only_prefix)):
            continue
        rel = f"suspects/{oid}{ext}"
        put(os.path.join(a.src, "originals", f), os.path.join(a.out, rel))
        rows.append({"file": rel, "original_id": "", "relation": "unrelated", "category": cats.get(oid, ""), "edit": "leave_one_out",
                     "tool": "", "platform": "", "notes": "", "split": "", "exclude_id": oid})
    cols = ["file", "original_id", "relation", "category", "edit", "tool", "platform", "notes", "split", "exclude_id"]
    with open(os.path.join(a.out, "manifest.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cols)
        w.writeheader()
        w.writerows(rows)
    shutil.copy(os.path.join(a.src, "originals.csv"), os.path.join(a.out, "originals.csv"))
    print(f"{len(rows)} leave-one-out suspects written to {a.out}")


if __name__ == "__main__":
    main()
