"""Build a gate-evaluation dataset from the downloaded VISION subset and Copydays (Day 8).

    python -m eval.make_platform_set --vision DIR --copydays DIR --base-dataset DIR --out DIR

Gallery (originals/):  VISION native photos (`nat`) + Copydays originals.
Registry noise (distractors/): the distractors of --base-dataset, so the registry has the same scale as the main evaluation.
Suspects:  VISION natFBH / natFBL / natWA   -> relation `platform` (real Facebook high, Facebook low, WhatsApp)
           Copydays strong                  -> relation `classical`, edit `copydays_strong` (print-and-scan, blur, paint, ...)
Files are hard-linked where possible (read-only use), so the sources are never modified and little disk is used.
"""
import argparse
import csv
import os
import re
import shutil

IMG = (".jpg", ".jpeg", ".png")
PLATFORM_NAME = {"natFBH": "facebook_high", "natFBL": "facebook_low", "natWA": "whatsapp"}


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
    ap.add_argument("--vision", required=True)
    ap.add_argument("--copydays", required=True)
    ap.add_argument("--base-dataset", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    rows, orig_rows = [], []
    # VISION: <device>/<nat|natFBH|natFBL|natWA>/<Dxx_I_nat_0001.jpg>; pair by device + number
    for dev in sorted(os.listdir(a.vision)):
        dev_dir = os.path.join(a.vision, dev)
        if not os.path.isdir(dev_dir):
            continue
        short = dev.split("_")[0]  # D06
        nat_dir = os.path.join(dev_dir, "nat")
        for f in sorted(os.listdir(nat_dir)):
            num = re.search(r"_(\d{4})\.jpe?g$", f, re.IGNORECASE).group(1)
            oid = f"vis_{short}_{num}"
            put(os.path.join(nat_dir, f), os.path.join(a.out, "originals", oid + ".jpg"))
            orig_rows.append({"original_id": oid, "category": "vision_" + dev, "group": oid})
            for kind, plat in PLATFORM_NAME.items():
                sf = os.path.join(dev_dir, kind, f.replace("_nat_", f"_{kind}_"))
                if not os.path.isfile(sf):
                    print("missing", sf)
                    continue
                rel = f"suspects/{oid}__{plat}.jpg"
                put(sf, os.path.join(a.out, rel))
                rows.append({"file": rel, "original_id": oid, "relation": "platform", "category": "vision_" + dev,
                             "edit": plat, "tool": "VISION (2017)", "platform": plat, "notes": "", "split": ""})

    # Copydays: originals NNNN00.jpg, strong variants NNNNkk.jpg (kk != 00) belong to block NNNN
    orig_dir = os.path.join(a.copydays, "copydays_original")
    strong_dir = os.path.join(a.copydays, "copydays_strong")
    known = set()
    for root, _, files in os.walk(orig_dir):
        for f in sorted(files):
            if f.lower().endswith(IMG) and re.fullmatch(r"\d{6}", os.path.splitext(f)[0]):
                oid = "cd_" + os.path.splitext(f)[0][:4]
                put(os.path.join(root, f), os.path.join(a.out, "originals", oid + ".jpg"))
                orig_rows.append({"original_id": oid, "category": "copydays", "group": oid})
                known.add(oid)
    for root, _, files in os.walk(strong_dir):
        for f in sorted(files):
            stem = os.path.splitext(f)[0]
            if not f.lower().endswith(IMG) or not re.fullmatch(r"\d{6}", stem) or stem.endswith("00"):
                continue
            oid = "cd_" + stem[:4]
            if oid not in known:
                print("no original for", f)
                continue
            rel = f"suspects/cd_{stem}.jpg"
            put(os.path.join(root, f), os.path.join(a.out, rel))
            rows.append({"file": rel, "original_id": oid, "relation": "classical", "category": "copydays",
                         "edit": "copydays_strong", "tool": "Copydays (INRIA)", "platform": "", "notes": "", "split": ""})

    base = os.path.join(a.base_dataset, "distractors")
    for f in sorted(os.listdir(base)):
        if f.lower().endswith(IMG + (".webp", ".bmp")):
            put(os.path.join(base, f), os.path.join(a.out, "distractors", f))

    cols = ["file", "original_id", "relation", "category", "edit", "tool", "platform", "notes", "split"]
    with open(os.path.join(a.out, "manifest.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cols)
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(a.out, "originals.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, ["original_id", "category", "group"])
        w.writeheader()
        w.writerows(orig_rows)
    print(f"{len(orig_rows)} originals, {len(rows)} suspects written to {a.out}")


if __name__ == "__main__":
    main()
