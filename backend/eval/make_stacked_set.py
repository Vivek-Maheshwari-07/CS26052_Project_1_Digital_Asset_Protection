"""Stacked edits (flaw survey test 3): several realistic edits applied one after another to the same photo.

    python -m eval.make_stacked_set --src DATASET_DIR --out DIR [--per-device 10] [--seed 20261029]

Same 30 native photos as the degradation ladder (same seed and sampling), 10 recipes each, written as suspects
(relation `classical`, edit = recipe name). Registry stays that of --src. EXIF orientation is applied first.
Crop offsets are seeded per photo and recipe, so the set is reproducible.

    s01_social_crop        crop to 60 % of each side, long side to 1080 px, JPEG q75
    s02_rot90_jpeg         rotate 90 degrees, JPEG q60
    s03_mirror_crop_bright mirror, crop to 80 %, brightness x1.25, JPEG q80
    s04_straighten         rotate 5 degrees, centre crop 88 % (removes the corners), JPEG q85
    s05_thumb_filter       long side 600 px, contrast x1.3 and colour x1.4, JPEG q60
    s06_small_region       crop to 35 %, long side to 25 % of the original, JPEG q70
    s07_gray_crop          greyscale, crop to 70 %, resize 50 %, JPEG q75
    s08_chat_chain         long side 1600, JPEG q70, long side 1280, JPEG q60 (two chat re-shares)
    s09_rot_mirror_resize  rotate 270, mirror, resize 35 %, JPEG q50
    s10_heavy              crop 50 %, rotate 8 + centre crop 90 %, resize 25 %, brightness x0.8, JPEG q40
"""
import argparse
import csv
import io
import os
import random
import shutil

from PIL import Image, ImageEnhance, ImageOps


def put(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst):
        return
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def crop(img, frac, rng):
    w, h = img.size
    cw, ch = max(8, round(w * frac)), max(8, round(h * frac))
    x, y = rng.randint(0, w - cw), rng.randint(0, h - ch)
    return img.crop((x, y, x + cw, y + ch))


def centre(img, frac):
    w, h = img.size
    cw, ch = round(w * frac), round(h * frac)
    return img.crop(((w - cw) // 2, (h - ch) // 2, (w - cw) // 2 + cw, (h - ch) // 2 + ch))


def long_side(img, px):
    s = px / max(img.size)
    return img.resize((max(8, round(img.size[0] * s)), max(8, round(img.size[1] * s))), Image.LANCZOS)


def scale(img, s):
    return img.resize((max(8, round(img.size[0] * s)), max(8, round(img.size[1] * s))), Image.LANCZOS)


def jpeg_again(img, q):
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=q)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def recipes(img, rng):
    """name -> (final image, final JPEG quality); `img` is never modified."""
    long0 = max(img.size)
    out = {}
    out["s01_social_crop"] = (long_side(crop(img, 0.6, rng), 1080), 75)
    out["s02_rot90_jpeg"] = (img.rotate(90, expand=True), 60)
    out["s03_mirror_crop_bright"] = (ImageEnhance.Brightness(crop(ImageOps.mirror(img), 0.8, rng)).enhance(1.25), 80)
    out["s04_straighten"] = (centre(img.rotate(5, resample=Image.BICUBIC), 0.88), 85)
    t = ImageEnhance.Contrast(long_side(img, 600)).enhance(1.3)
    out["s05_thumb_filter"] = (ImageEnhance.Color(t).enhance(1.4), 60)
    out["s06_small_region"] = (long_side(crop(img, 0.35, rng), 0.25 * long0), 70)
    out["s07_gray_crop"] = (scale(crop(ImageOps.grayscale(img).convert("RGB"), 0.7, rng), 0.5), 75)
    out["s08_chat_chain"] = (long_side(jpeg_again(long_side(img, 1600), 70), 1280), 60)
    out["s09_rot_mirror_resize"] = (scale(ImageOps.mirror(img.rotate(270, expand=True)), 0.35), 50)
    h = centre(crop(img, 0.5, rng).rotate(8, resample=Image.BICUBIC), 0.9)
    out["s10_heavy"] = (ImageEnhance.Brightness(scale(h, 0.25)).enhance(0.8), 40)
    return out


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
    rng = random.Random(a.seed)  # same sampling as make_ladder_set
    chosen = []
    for dev in sorted(by_dev):
        chosen += sorted(rng.sample(by_dev[dev], min(a.per_device, len(by_dev[dev]))))

    rows = []
    os.makedirs(os.path.join(a.out, "suspects"), exist_ok=True)
    for f in chosen:
        oid = os.path.splitext(f)[0]
        with Image.open(os.path.join(a.src, "originals", f)) as im:
            base = ImageOps.exif_transpose(im).convert("RGB")
        prng = random.Random(f"{a.seed}-{oid}")
        for name, (img, q) in recipes(base, prng).items():
            if a.only and name not in a.only.split(","):
                continue
            rel = f"suspects/{oid}__{name}.jpg"
            img.save(os.path.join(a.out, rel), "JPEG", quality=q)
            rows.append({"file": rel, "original_id": oid, "relation": "classical", "category": "stacked_" + oid.split("_")[1],
                         "edit": name, "tool": "make_stacked_set.py", "platform": "", "notes": "", "split": ""})
        print(oid, flush=True)
    cols = ["file", "original_id", "relation", "category", "edit", "tool", "platform", "notes", "split"]
    with open(os.path.join(a.out, "manifest.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cols)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(chosen)} originals x 10 recipes = {len(rows)} suspects written to {a.out}")


if __name__ == "__main__":
    main()
