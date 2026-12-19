"""Round 3 unseen-input stress test: edits no earlier test used, on photos the gate has never seen.

    python -m eval.stress.make_stress_set --src ../dataset_external/stress_src --out ../dataset_external/stress_set

Source: 48 Wikimedia Commons photos, 8 subjects x 6 (see sources.csv). Photos *_00..*_04 of every subject are registered
(40 works); *_05 of every subject is held back. So every check competes with 4 other registered photos of the same
landmark / scene, and the held-back photos (plus edits of them) are "same subject, never registered" decoys: any claim
on them is a false claim.

Expectations were written down before the first run (18 Dec 2026). E = pixel evidence expected, L = at least a lead
on the true work is expected (evidence is a bonus), X = honest limit, nothing promised.

    r01_photo_of_screen    L  perspective-warped onto a dark monitor bezel, gamma, blur, JPEG q70 (a phone photo of a screen)
    r02_insta_screenshot   E  centre-square crop inside a phone screenshot: status bar, header, caption, PNG -> JPEG q85
    r03_crop_10pct         E  random crop of 10 % of the area, upscaled to 1080 px
    r04_crop_4pct          L  random crop of 4 % of the area, upscaled to 1080 px
    r05_rotate_17          E  rotate 17 degrees, crop to the inscribed rectangle
    r06_rotate_45_canvas   E  rotate 45 degrees on a black canvas
    r07_stretch_aspect     E  non-uniform resize: width x1.5, height x0.85
    r08_hue_180            E  hue rotated 180 degrees
    r09_negative           X  colour negative (inverted)
    r10_posterize          L  2-bit posterise + autocontrast
    r11_vintage            E  sepia, vignette, grain, JPEG q60
    r12_pixelate_8         L  pixelated (8 px blocks)
    r13_meme_text          E  large Impact captions top and bottom
    r14_cartoon            L  OpenCV stylisation (painterly / cartoon filter)
    r15_tiny_upscaled      L  shrunk to 240 px long side, then upscaled 4.5x
    r16_mirror_rot_crop    E  mirror, rotate 7 degrees, crop 70 %, JPEG q30
    r17_recompress_x10     E  ten re-shares: resize 0.9 and JPEG q50-75 each time
    r18_lowlight           E  brightness x0.25, sensor noise, JPEG q75
    r19_gray_clahe         E  greyscale + local contrast (CLAHE)
    r20_tile_3x3           L  the photo repeated in a 3 x 3 grid
    r21_halves_swapped     L  left and right halves swapped
    r22_occlude_40         E  a black box over 40 % of the frame
    r23_story_blurfill     E  9:16 story: blurred copy as background, photo centred, a text sticker
    r24_print_and_photo    L  printed and re-photographed: paper margin, slight perspective, warm tint, blur, JPEG q80

Each recipe is applied to 15 of the 40 registered works (seeded), and to 3 of the 8 held-back photos (decoys).
"""
import argparse
import csv
import io
import math
import os
import random
import shutil

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

FONT_DIR = "C:/Windows/Fonts"
EXPECT = {}


def font(name, size):
    for n in (name, "arialbd.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(os.path.join(FONT_DIR, n), size)
        except OSError:
            continue
    return ImageFont.load_default()


def jpeg(img, q):
    b = io.BytesIO()
    img.convert("RGB").save(b, "JPEG", quality=q)
    b.seek(0)
    return Image.open(b).convert("RGB")


def long_side(img, px):
    s = px / max(img.size)
    return img.resize((max(8, round(img.size[0] * s)), max(8, round(img.size[1] * s))), Image.LANCZOS)


def to_cv(img):
    return cv2.cvtColor(np.asarray(img.convert("RGB")), cv2.COLOR_RGB2BGR)


def to_pil(a):
    return Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB))


def recipe(code, expect):
    def deco(fn):
        EXPECT[code] = (expect, fn)
        return fn
    return deco


def rand_crop(img, area, rng):
    w, h = img.size
    side = math.sqrt(area)
    cw, ch = round(w * side), round(h * side)
    x, y = rng.randint(0, w - cw), rng.randint(0, h - ch)
    return img.crop((x, y, x + cw, y + ch))


def rotate_inscribed(img, deg):
    w, h = img.size
    r = img.rotate(deg, resample=Image.BICUBIC, expand=False)
    a = math.radians(abs(deg))
    # largest axis-aligned rectangle inside the rotated frame
    sin_a, cos_a = math.sin(a), math.cos(a)
    if w <= h:
        long_, short = h, w
    else:
        long_, short = w, h
    if short <= 2 * sin_a * cos_a * long_:
        x = 0.5 * short
        wr, hr = (x / sin_a, x / cos_a) if w >= h else (x / cos_a, x / sin_a)
    else:
        cos_2a = cos_a * cos_a - sin_a * sin_a
        wr, hr = (w * cos_a - h * sin_a) / cos_2a, (h * cos_a - w * sin_a) / cos_2a
    return r.crop(((w - wr) / 2, (h - hr) / 2, (w + wr) / 2, (h + hr) / 2))


@recipe("r01_photo_of_screen", "L")
def r01(img, rng):
    img = long_side(img, 1200)
    w, h = img.size
    canvas = np.full((round(h * 1.5), round(w * 1.5), 3), 18, np.uint8)
    H, W = canvas.shape[:2]
    j = lambda: rng.uniform(-0.06, 0.06)
    dst = np.float32([[W * (0.12 + j()), H * (0.15 + j())], [W * (0.88 + j()), H * (0.1 + j())],
                      [W * (0.9 + j()), H * (0.88 + j())], [W * (0.1 + j()), H * (0.85 + j())]])
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    M = cv2.getPerspectiveTransform(src, dst)
    screen = img.copy()
    # faint scan-line pattern, as a camera sees an LCD
    a = np.asarray(screen).astype(np.float32)
    a *= (0.92 + 0.08 * (np.arange(a.shape[0]) % 3 == 0))[:, None, None]
    warped = cv2.warpPerspective(cv2.cvtColor(a.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), M, (W, H),
                                 dst=canvas, borderMode=cv2.BORDER_TRANSPARENT)
    out = to_pil(warped)
    out = ImageEnhance.Brightness(out).enhance(1.15)
    out = out.filter(ImageFilter.GaussianBlur(1.0))
    return jpeg(long_side(out, 1600), 70)


@recipe("r02_insta_screenshot", "E")
def r02(img, rng):
    W, H = 1080, 2340
    page = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(page)
    d.text((40, 30), "9:41", font=font("arialbd.ttf", 40), fill="black")
    d.text((W - 200, 30), "5G  87%", font=font("arialbd.ttf", 36), fill="black")
    d.ellipse((40, 150, 130, 240), fill=(200, 120, 160))
    d.text((150, 170), "travel.diaries_", font=font("arialbd.ttf", 40), fill="black")
    s = min(img.size)
    sq = img.crop(((img.size[0] - s) // 2, (img.size[1] - s) // 2, (img.size[0] + s) // 2, (img.size[1] + s) // 2))
    page.paste(sq.resize((W, W), Image.LANCZOS), (0, 270))
    d.text((40, 270 + W + 40), "2,431 likes", font=font("arialbd.ttf", 40), fill="black")
    d.text((40, 270 + W + 100), "travel.diaries_ what a view!! #wanderlust #explore", font=font("arial.ttf", 36), fill="black")
    b = io.BytesIO()
    page.save(b, "PNG")
    return jpeg(Image.open(b), 85)


@recipe("r03_crop_10pct", "E")
def r03(img, rng):
    return jpeg(long_side(rand_crop(img, 0.10, rng), 1080), 85)


@recipe("r04_crop_4pct", "L")
def r04(img, rng):
    return jpeg(long_side(rand_crop(img, 0.04, rng), 1080), 85)


@recipe("r05_rotate_17", "E")
def r05(img, rng):
    return jpeg(rotate_inscribed(img, 17), 85)


@recipe("r06_rotate_45_canvas", "E")
def r06(img, rng):
    return jpeg(long_side(img, 1400).rotate(45, resample=Image.BICUBIC, expand=True), 85)


@recipe("r07_stretch_aspect", "E")
def r07(img, rng):
    img = long_side(img, 1400)
    return jpeg(img.resize((round(img.size[0] * 1.5), round(img.size[1] * 0.85)), Image.LANCZOS), 85)


@recipe("r08_hue_180", "E")
def r08(img, rng):
    hsv = np.asarray(img.convert("HSV")).copy()
    hsv[..., 0] = (hsv[..., 0].astype(int) + 128) % 256
    return jpeg(Image.fromarray(hsv, "HSV").convert("RGB"), 85)


@recipe("r09_negative", "X")
def r09(img, rng):
    return jpeg(ImageOps.invert(img.convert("RGB")), 85)


@recipe("r10_posterize", "L")
def r10(img, rng):
    return jpeg(ImageOps.autocontrast(ImageOps.posterize(img.convert("RGB"), 2)), 85)


@recipe("r11_vintage", "E")
def r11(img, rng):
    img = long_side(img, 1600)
    g = np.asarray(ImageOps.grayscale(img)).astype(np.float32)
    sep = np.stack([g * 1.07, g * 0.92, g * 0.72], -1)
    h, w = g.shape
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    sep *= np.clip(1.15 - 0.55 * r ** 2, 0.3, 1)[..., None]
    sep += np.random.default_rng(rng.randint(0, 1 << 30)).normal(0, 10, sep.shape)
    return jpeg(Image.fromarray(sep.clip(0, 255).astype(np.uint8)), 60)


@recipe("r12_pixelate_8", "L")
def r12(img, rng):
    img = long_side(img, 1600)
    small = img.resize((img.size[0] // 8, img.size[1] // 8), Image.BILINEAR)
    return jpeg(small.resize(img.size, Image.NEAREST), 85)


@recipe("r13_meme_text", "E")
def r13(img, rng):
    img = long_side(img, 1200).copy()
    d = ImageDraw.Draw(img)
    w, h = img.size
    f = font("impact.ttf", max(40, h // 7))
    for text, y in (("WHEN THE JUDGES", h * 0.02), ("BRING NEW TEST IMAGES", h * 0.80)):
        tw = d.textlength(text, font=f)
        size = f.size
        while tw > w * 0.96 and size > 20:
            size -= 4
            f2 = font("impact.ttf", size)
            tw = d.textlength(text, font=f2)
        else:
            f2 = font("impact.ttf", size)
        d.text(((w - tw) / 2, y), text, font=f2, fill="white", stroke_width=max(3, size // 15), stroke_fill="black")
    return jpeg(img, 85)


@recipe("r14_cartoon", "L")
def r14(img, rng):
    return jpeg(to_pil(cv2.stylization(to_cv(long_side(img, 1200)), sigma_s=60, sigma_r=0.45)), 85)


@recipe("r15_tiny_upscaled", "L")
def r15(img, rng):
    small = long_side(img, 240)
    return jpeg(small.resize((round(small.size[0] * 4.5), round(small.size[1] * 4.5)), Image.BICUBIC), 85)


@recipe("r16_mirror_rot_crop", "E")
def r16(img, rng):
    img = rotate_inscribed(ImageOps.mirror(img), 7)
    return jpeg(rand_crop(img, 0.49, rng), 30)


@recipe("r17_recompress_x10", "E")
def r17(img, rng):
    img = long_side(img, 1600)
    for _ in range(10):
        img = jpeg(img.resize((round(img.size[0] * 0.9), round(img.size[1] * 0.9)), Image.LANCZOS) if max(img.size) > 500 else img,
                   rng.randint(50, 75))
    return img


@recipe("r18_lowlight", "E")
def r18(img, rng):
    a = np.asarray(ImageEnhance.Brightness(img.convert("RGB")).enhance(0.25)).astype(np.float32)
    a += np.random.default_rng(rng.randint(0, 1 << 30)).normal(0, 6, a.shape)
    return jpeg(Image.fromarray(a.clip(0, 255).astype(np.uint8)), 75)


@recipe("r19_gray_clahe", "E")
def r19(img, rng):
    g = np.asarray(ImageOps.grayscale(img))
    return jpeg(Image.fromarray(cv2.createCLAHE(clipLimit=4.0, tileGridSize=(8, 8)).apply(g)).convert("RGB"), 85)


@recipe("r20_tile_3x3", "L")
def r20(img, rng):
    t = long_side(img, 600)
    w, h = t.size
    grid = Image.new("RGB", (w * 3, h * 3))
    for i in range(3):
        for j in range(3):
            grid.paste(t, (i * w, j * h))
    return jpeg(grid, 85)


@recipe("r21_halves_swapped", "L")
def r21(img, rng):
    w, h = img.size
    out = Image.new("RGB", (w, h))
    out.paste(img.crop((w // 2, 0, w, h)), (0, 0))
    out.paste(img.crop((0, 0, w // 2, h)), (w - w // 2, 0))
    return jpeg(out, 85)


@recipe("r22_occlude_40", "E")
def r22(img, rng):
    img = img.copy()
    w, h = img.size
    side = math.sqrt(0.40)
    bw, bh = round(w * side), round(h * side)
    x, y = rng.randint(0, w - bw), rng.randint(0, h - bh)
    ImageDraw.Draw(img).rectangle((x, y, x + bw, y + bh), fill="black")
    return jpeg(img, 85)


@recipe("r23_story_blurfill", "E")
def r23(img, rng):
    W, H = 1080, 1920
    bg = ImageOps.fit(img.convert("RGB"), (W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    fg = long_side(img, 1000) if img.size[0] >= img.size[1] else img.resize((round(img.size[0] * 1300 / img.size[1]), 1300), Image.LANCZOS)
    if fg.size[0] > 1000:
        fg = long_side(fg, 1000)
    bg.paste(fg, ((W - fg.size[0]) // 2, (H - fg.size[1]) // 2))
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle((260, 180, 820, 290), 30, fill="white")
    d.text((300, 200), "best day ever", font=font("arialbd.ttf", 60), fill=(220, 40, 120))
    return jpeg(bg, 80)


@recipe("r24_print_and_photo", "L")
def r24(img, rng):
    img = long_side(img, 1200)
    w, h = img.size
    m = round(max(w, h) * 0.06)
    paper = Image.new("RGB", (w + 2 * m, h + 2 * m), (245, 240, 228))
    paper.paste(ImageEnhance.Contrast(img).enhance(0.85), (m, m))
    P = to_cv(paper)
    H, W = P.shape[:2]
    j = lambda s: rng.uniform(-s, s)
    src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    dst = np.float32([[W * 0.05 + j(30), H * 0.05 + j(30)], [W * 0.95 + j(30), H * 0.03 + j(30)],
                      [W * 0.97 + j(30), H * 0.96 + j(30)], [W * 0.03 + j(30), H * 0.95 + j(30)]])
    out = cv2.warpPerspective(P, cv2.getPerspectiveTransform(src, dst), (W, H), borderValue=(60, 70, 80))
    out = to_pil(out)
    r, g, b = out.split()
    out = Image.merge("RGB", (r.point(lambda v: min(255, v * 1.06)), g, b.point(lambda v: v * 0.9)))
    return jpeg(out.filter(ImageFilter.GaussianBlur(1.2)), 80)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--per-recipe", type=int, default=15)
    ap.add_argument("--decoys-per-recipe", type=int, default=3)
    ap.add_argument("--seed", type=int, default=20261218)
    a = ap.parse_args()
    files = sorted(f for f in os.listdir(a.src) if f.endswith(".jpg"))
    registered = [f for f in files if not f.endswith("_05.jpg")]
    held = [f for f in files if f.endswith("_05.jpg")]
    os.makedirs(os.path.join(a.out, "originals"), exist_ok=True)
    os.makedirs(os.path.join(a.out, "suspects"), exist_ok=True)
    for f in registered:
        dst = os.path.join(a.out, "originals", f)
        if not os.path.exists(dst):
            shutil.copy2(os.path.join(a.src, f), dst)
    rows = []
    rng = random.Random(a.seed)
    cache = {}

    def load(f):
        if f not in cache:
            cache[f] = ImageOps.exif_transpose(Image.open(os.path.join(a.src, f))).convert("RGB")
        return cache[f]

    # the held-back photos themselves: same subject, never registered
    for f in held:
        name = "decoy__native__" + f
        shutil.copy2(os.path.join(a.src, f), os.path.join(a.out, "suspects", name))
        rows.append({"file": name, "original_id": "", "relation": "hard_negative", "category": f.split("_")[0],
                     "edit": "native", "tool": "none", "platform": "", "notes": "held-back same-subject photo"})
    for code, (expect, fn) in EXPECT.items():
        for group, pool, n, rel in (("work", registered, a.per_recipe, "classical"),
                                    ("decoy", held, a.decoys_per_recipe, "hard_negative")):
            for f in sorted(rng.sample(pool, n)):
                r = random.Random(f"{a.seed}:{code}:{f}")
                name = f"{group}__{code}__{f}"
                dst = os.path.join(a.out, "suspects", name)
                if not os.path.exists(dst):
                    fn(load(f), r).save(dst, "JPEG", quality=95)
                rows.append({"file": name, "original_id": os.path.splitext(f)[0] if rel == "classical" else "",
                             "relation": rel, "category": f.split("_")[0], "edit": code, "tool": "pil/opencv",
                             "platform": "", "notes": f"expect={expect}"})
        print(f"{code} ({expect}) done")
    with open(os.path.join(a.out, "manifest.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(a.out, "originals.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["original_id", "category", "group"])
        for f in registered:
            w.writerow([os.path.splitext(f)[0], f.split("_")[0], f.split("_")[0]])
    print(f"{len(registered)} registered works, {len(rows)} suspects -> {a.out}")


if __name__ == "__main__":
    main()
