"""Registry-scale test (flaw survey test 5): the same checks against a larger registry.

    python -m eval.make_scale_set --base DIR --extra DIR_OF_IMAGES --out DIR --suspect-set NAME=DIR ...

Registry = the base dataset's works (originals + distractors) plus every image of --extra registered as an additional
distractor (`xtra_*`). Suspects = a fixed selection of suspects already measured at the base registry size, copied
(hard-linked) under the same relative names, so each result can be compared one to one with its earlier run:

    platform set   facebook_low, whatsapp       (only for the originals of the ladder/stacked/overlay sample)
    stacked set    s01_social_crop, s03_mirror_crop_bright, s07_gray_crop, s08_chat_chain
    ladder set     resize_25, jpeg_q15, blur_s1
    overlay set    o05_border_frame, o10_blur_region, o07_collage_2up, o08_collage_4grid
"""
import argparse
import csv
import os
import shutil

KEEP = {
    "platform": {"facebook_low", "whatsapp"},
    "stacked": {"s01_social_crop", "s03_mirror_crop_bright", "s07_gray_crop", "s08_chat_chain"},
    "ladder": {"resize_25", "jpeg_q15", "blur_s1"},
    "overlay": {"o05_border_frame", "o10_blur_region", "o07_collage_2up", "o08_collage_4grid"},
}


def put(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst):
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
    ap.add_argument("--base", required=True, help="platform_set: originals + distractors of the registry")
    ap.add_argument("--extra", required=True, help="folder of extra images to register as distractors")
    ap.add_argument("--out", required=True)
    ap.add_argument("--suspect-set", action="append", required=True, help="NAME=DIR with NAME in platform, stacked, ladder, overlay")
    a = ap.parse_args()

    for sub in ("originals", "distractors"):
        d = os.path.join(a.base, sub)
        for f in sorted(os.listdir(d)):
            put(os.path.join(d, f), os.path.join(a.out, sub, f))
    shutil.copy(os.path.join(a.base, "originals.csv"), os.path.join(a.out, "originals.csv"))
    n_extra = 0
    for f in sorted(os.listdir(a.extra)):
        if f.lower().endswith((".jpg", ".jpeg", ".png")):
            put(os.path.join(a.extra, f), os.path.join(a.out, "distractors", "xtra_" + f))
            n_extra += 1

    sets = dict(s.split("=", 1) for s in a.suspect_set)
    sample = {r["original_id"] for r in read(os.path.join(sets["ladder"], "manifest.csv"))}  # the 30 sampled photos
    rows = []
    for name, d in sets.items():
        for r in read(os.path.join(d, "manifest.csv")):
            if r["edit"] in KEEP[name] and r["original_id"] in sample:
                put(os.path.join(d, r["file"]), os.path.join(a.out, r["file"]))
                rows.append(r)
    cols = list(rows[0].keys())
    with open(os.path.join(a.out, "manifest.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cols)
        w.writeheader()
        w.writerows(rows)
    print(f"{n_extra} extra registry works, {len(rows)} suspects ({len(sample)} photos) written to {a.out}")


if __name__ == "__main__":
    main()
