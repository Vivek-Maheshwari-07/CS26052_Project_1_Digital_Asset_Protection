"""Overlay and collage attacks (flaw survey test 4): text, logos, frames, stickers, local blur or redaction, and the photo inside a collage.

    python -m eval.make_overlay_set --src DATASET_DIR --out DIR --fillers DIR_OF_IMAGES [--per-device 10] [--seed 20261029]

Same 30 native photos as the degradation ladder and stacked tests (same seed and sampling), 11 recipes each, written as suspects
(relation `classical`, edit = recipe). Registry stays that of --src. EXIF orientation is applied first; JPEG quality 90.
Fillers for the collages are everyday photos that are NOT in the registry (the held-out COCO set), so a claim on a filler
cannot be mistaken for a claim on another registered work. Positions and fillers are seeded per photo and recipe.

    o01_caption_bar     white caption bar (12 % of the height) with black text added on top, the photo unchanged below it
    o02_text_overlay    large semi-transparent white text across the middle
    o03_watermark_tile  diagonal repeated watermark text at about 30 % opacity over the whole photo
    o04_logo_corner     opaque rounded logo block with text in the bottom-right corner (about 5 % of the area)
    o05_border_frame    white frame, 8 % of each side
    o06_stickers        six opaque coloured circles at random places (about 6 % of the area)
    o07_collage_2up     2048 x 1024 canvas: the photo (fitted) next to a filler photo
    o08_collage_4grid   2048 x 1536 canvas: the photo (fitted) in a 2 x 2 grid with three fillers
    o09_picture_in_pic  a filler photo as background, the photo as a 35 %-wide inset with a white border
    o10_blur_region     privacy-style blur over a 40 % x 35 % rectangle (14 % of the area)
    o11_redaction_box   black box over 30 % x 30 % (9 % of the area)
"""
import argparse
import csv
import os
import random
import shutil

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

FONT = r"C:\Windows\Fonts\arialbd.ttf"


def put(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst):
        return
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def font(px):
    try:
        return ImageFont.truetype(FONT, max(8, int(px)))
    except OSError:
        return ImageFont.load_default()


def fit(img, w, h, bg=(40, 40, 40)):
    s = min(w / img.size[0], h / img.size[1])
    r = img.resize((max(8, round(img.size[0] * s)), max(8, round(img.size[1] * s))), Image.LANCZOS)
    tile = Image.new("RGB", (w, h), bg)
    tile.paste(r, ((w - r.size[0]) // 2, (h - r.size[1]) // 2))
    return tile


def cover(img, w, h):
    return ImageOps.fit(img, (w, h), Image.LANCZOS)


def load_filler(path):
    with Image.open(path) as im:
        return ImageOps.exif_transpose(im).convert("RGB")


def recipes(img, rng, fillers):
    w, h = img.size
    out = {}

    # o01 caption bar
    bar = round(h * 0.12)
    c = Image.new("RGB", (w, h + bar), "white")
    c.paste(img, (0, bar))
    d = ImageDraw.Draw(c)
    txt = "WHEN THE WEEKEND FINALLY ARRIVES"
    size = bar * 0.6
    f = font(size)
    while d.textlength(txt, font=f) > w * 0.94 and size > 10:  # the caption must fit the width
        size *= 0.92
        f = font(size)
    tw = d.textlength(txt, font=f)
    d.text(((w - tw) / 2, bar * 0.18), txt, fill="black", font=f)
    out["o01_caption_bar"] = c

    # o02 centre text, semi-transparent white
    base = img.convert("RGBA")
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font(h * 0.16)
    txt = "SAMPLE"
    tw = d.textlength(txt, font=f)
    d.text(((w - tw) / 2, h * 0.42), txt, fill=(255, 255, 255, 150), font=f)
    out["o02_text_overlay"] = Image.alpha_composite(base, layer).convert("RGB")

    # o03 tiled diagonal watermark
    f = font(h * 0.06)
    tile = Image.new("RGBA", (round(h * 0.55), round(h * 0.18)), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((8, 8), "(c) STUDIO 2026", fill=(255, 255, 255, 80), font=f)
    tile = tile.rotate(30, expand=True, resample=Image.BICUBIC)
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    for y in range(-tile.size[1], h, round(tile.size[1] * 0.9)):
        for x in range(-tile.size[0], w, round(tile.size[0] * 0.9)):
            layer.paste(tile, (x, y))  # no mask: copies the semi-transparent pixels as they are, clipped at the edges
    out["o03_watermark_tile"] = Image.alpha_composite(base, layer).convert("RGB")

    # o04 logo block bottom-right (about 5 % of the area)
    c = img.copy()
    d = ImageDraw.Draw(c)
    lw, lh = round(w * 0.26), round(h * 0.19)
    x0, y0 = w - lw - round(w * 0.03), h - lh - round(h * 0.03)
    d.rounded_rectangle((x0, y0, x0 + lw, y0 + lh), radius=round(lh * 0.2), fill=(20, 60, 160))
    f = font(lh * 0.38)
    tw = d.textlength("BRAND", font=f)
    d.text((x0 + (lw - tw) / 2, y0 + lh * 0.28), "BRAND", fill="white", font=f)
    out["o04_logo_corner"] = c

    # o05 white frame
    m = round(min(w, h) * 0.08)
    c = Image.new("RGB", (w + 2 * m, h + 2 * m), "white")
    c.paste(img, (m, m))
    out["o05_border_frame"] = c

    # o06 stickers
    c = img.copy()
    d = ImageDraw.Draw(c)
    r0 = round(min(w, h) * 0.05)
    for col in ((230, 40, 40), (250, 200, 20), (30, 160, 70), (40, 110, 230), (200, 60, 200), (250, 130, 20)):
        x, y = rng.randint(r0, w - r0), rng.randint(r0, h - r0)
        d.ellipse((x - r0, y - r0, x + r0, y + r0), fill=col)
    out["o06_stickers"] = c

    # o07 collage 2-up
    c = Image.new("RGB", (2048, 1024), (40, 40, 40))
    pos = rng.choice([0, 1])
    c.paste(fit(img, 1024, 1024), (pos * 1024, 0))
    c.paste(cover(load_filler(fillers[0]), 1024, 1024), ((1 - pos) * 1024, 0))
    out["o07_collage_2up"] = c

    # o08 collage 2 x 2
    c = Image.new("RGB", (2048, 1536), (40, 40, 40))
    slot = rng.randint(0, 3)
    k = 1
    for i in range(4):
        tile = fit(img, 1024, 768) if i == slot else cover(load_filler(fillers[k]), 1024, 768)
        k += 0 if i == slot else 1
        c.paste(tile, ((i % 2) * 1024, (i // 2) * 768))
    out["o08_collage_4grid"] = c

    # o09 picture in picture
    bw, bh = 1600, 1200
    c = cover(load_filler(fillers[4]), bw, bh)
    iw = round(bw * 0.35)
    ih = round(iw * h / w)
    inset = img.resize((iw, ih), Image.LANCZOS)
    framed = Image.new("RGB", (iw + 12, ih + 12), "white")
    framed.paste(inset, (6, 6))
    c.paste(framed, (bw - framed.size[0] - 40, bh - framed.size[1] - 40))
    out["o09_picture_in_pic"] = c

    # o10 blurred rectangle
    c = img.copy()
    rw, rh = round(w * 0.40), round(h * 0.35)
    x0, y0 = rng.randint(0, w - rw), rng.randint(0, h - rh)
    region = c.crop((x0, y0, x0 + rw, y0 + rh)).filter(ImageFilter.GaussianBlur(radius=max(w, h) * 0.03))
    c.paste(region, (x0, y0))
    out["o10_blur_region"] = c

    # o11 black box
    c = img.copy()
    rw, rh = round(w * 0.30), round(h * 0.30)
    x0, y0 = rng.randint(0, w - rw), rng.randint(0, h - rh)
    ImageDraw.Draw(c).rectangle((x0, y0, x0 + rw, y0 + rh), fill="black")
    out["o11_redaction_box"] = c
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--fillers", required=True)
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
    rng = random.Random(a.seed)  # same sampling as make_ladder_set / make_stacked_set
    chosen = []
    for dev in sorted(by_dev):
        chosen += sorted(rng.sample(by_dev[dev], min(a.per_device, len(by_dev[dev]))))
    pool = sorted(os.path.join(a.fillers, f) for f in os.listdir(a.fillers) if f.lower().endswith((".jpg", ".jpeg", ".png")))

    rows = []
    os.makedirs(os.path.join(a.out, "suspects"), exist_ok=True)
    for f in chosen:
        oid = os.path.splitext(f)[0]
        with Image.open(os.path.join(a.src, "originals", f)) as im:
            base = ImageOps.exif_transpose(im).convert("RGB")
        prng = random.Random(f"{a.seed}-{oid}")
        fillers = prng.sample(pool, 5)
        for name, img in recipes(base, prng, fillers).items():
            if a.only and name not in a.only.split(","):
                continue
            rel = f"suspects/{oid}__{name}.jpg"
            img.convert("RGB").save(os.path.join(a.out, rel), "JPEG", quality=90)
            rows.append({"file": rel, "original_id": oid, "relation": "classical", "category": "overlay_" + oid.split("_")[1],
                         "edit": name, "tool": "make_overlay_set.py", "platform": "", "notes": "", "split": ""})
        print(oid, flush=True)
    cols = ["file", "original_id", "relation", "category", "edit", "tool", "platform", "notes", "split"]
    with open(os.path.join(a.out, "manifest.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cols)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(chosen)} originals x 11 recipes = {len(rows)} suspects written to {a.out}")


if __name__ == "__main__":
    main()
