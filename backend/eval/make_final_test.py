"""Build the final hands-on test: one original to register, six edited copies and two controls to check, and verify each
expected grade with the gate's own code (G0 normalise, G2 align, G3 compare, G4 grade, frozen v2.0.0).

    python -I backend/eval/make_final_test.py [path/to/your_own_photo.jpg]

With no argument the original is vis_D28_0006 from the sealed-test sources (a phone photo never used to build or tune the
gate). Pass your own photo to build the same set from it. Writes dataset_external/final_test/ (git-ignored) with
EXPECTED.md and overview.jpg. Retrieval (G1, CLIP/DINOv2) is not exercised here: the live run on the platform confirms
that the original is found. Nothing is written to any database; caches go to a temporary folder."""
import math
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["UPLOAD_DIR"] = tempfile.mkdtemp(prefix="final_test_verify_")
os.environ["GATE_CONFIG"] = "config_v2.yaml"
sys.path.insert(0, os.path.join(ROOT, "backend"))

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps  # noqa: E402

from app import storage  # noqa: E402
from app.gate.classify import classify_candidate  # noqa: E402
from app.gate.dense import compute_dense_evidence  # noqa: E402
from app.gate.features import load_target_with_alpha  # noqa: E402
from app.gate.normalize import normalize_image  # noqa: E402
from app.gate.settings import settings  # noqa: E402
from app.gate.verify import FEATURE_VERSION, get_cached_features, verify_geometry  # noqa: E402

X = os.path.join(ROOT, "dataset_external")
SRC = os.path.join(X, "blind_src", "originals")
OUT = os.path.join(X, "final_test")
DEFAULT_ORIGINAL = os.path.join(SRC, "vis_D28_0006.jpg")
SAME_PLACE = os.path.join(SRC, "vis_D28_0004.jpg")  # same courtyard, a different photograph
UNRELATED = os.path.join(ROOT, "dataset_negatives", "images", "coco_000000005477.jpg")
FONT = r"C:\Windows\Fonts\arialbd.ttf"
FONT_R = r"C:\Windows\Fonts\arial.ttf"


def font(size, bold=True):
    try:
        return ImageFont.truetype(FONT if bold else FONT_R, size)
    except OSError:
        return ImageFont.load_default()


def fit_long(im, n):
    im = im.copy()
    im.thumbnail((n, n), Image.LANCZOS)
    return im


def e1_crop(o):
    w, h = o.size  # about a quarter of the frame, then resized like a repost
    return fit_long(o.crop((int(.08 * w), int(.18 * h), int(.58 * w), int(.72 * h))), 1200), "JPEG", 88


def e2_screenshot(o):
    W, H = 1080, 2340
    c = Image.new("RGB", (W, H), (18, 18, 20))
    d = ImageDraw.Draw(c)
    d.text((48, 34), "9:41", font=font(40), fill="white")
    d.text((W - 190, 34), "5G  86%", font=font(36, False), fill="white")
    d.ellipse((40, 150, 130, 240), fill=(90, 90, 100))
    d.text((150, 160), "reposter_daily", font=font(40), fill="white")
    d.text((150, 210), "Sponsored", font=font(30, False), fill=(170, 170, 175))
    p = o.resize((W, round(W * o.height / o.width)), Image.LANCZOS)
    c.paste(p, (0, 280))
    y = 280 + p.height + 40
    d.text((40, y), "\u2665  12.4k     \u25ef  318     \u27a4", font=font(44), fill="white")
    d.text((40, y + 90), "reposter_daily  look at this view \u2728 #travel #italy", font=font(34, False), fill=(230, 230, 230))
    return c, "PNG", None


def e3_filter(o):
    im = fit_long(o, 1600)
    im = ImageEnhance.Brightness(im).enhance(1.10)
    im = ImageEnhance.Contrast(im).enhance(1.25)
    im = ImageEnhance.Color(im).enhance(1.45)
    r, g, b = im.split()  # warm "vintage" tint
    im = Image.merge("RGB", (r.point(lambda v: min(255, int(v * 1.07))), g, b.point(lambda v: int(v * 0.90))))
    return im, "JPEG", 30


def e4_mirror_rotate(o):
    im = ImageOps.mirror(fit_long(o, 1800)).rotate(7, resample=Image.BICUBIC)
    w, h = im.size  # trim the black corners the rotation leaves
    m = math.sin(math.radians(7))
    return im.crop((int(m * h), int(m * w), w - int(m * h), h - int(m * w))), "JPEG", 85


def e5_watermark(o):
    im = fit_long(o, 1600).convert("RGBA")
    w, h = im.size
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((int(.62 * w), int(.06 * h), int(.95 * w), int(.30 * h)), radius=24, fill=(220, 38, 38, 255))
    d.text((int(.65 * w), int(.10 * h)), "50% OFF", font=font(int(.07 * h)), fill="white")
    d.text((int(.65 * w), int(.20 * h)), "prints today only", font=font(int(.035 * h), False), fill="white")
    d.text((int(.05 * w), int(.86 * h)), "\u00a9 repost_page", font=font(int(.06 * h)), fill=(255, 255, 255, 170))
    return Image.alpha_composite(im, layer).convert("RGB"), "JPEG", 85


def e6_blur(o):
    return fit_long(o, 1600).filter(ImageFilter.GaussianBlur(6)), "JPEG", 85


EDITS = [  # file, builder, what it is, what we expect on screen, why
    ("01_cropped.jpg", e1_crop, "Crop to about a quarter of the frame, resized to 1200 px", "Evidence",
     "Only the cropped part has to line up; the unchanged pixels match."),
    ("02_social_screenshot.png", e2_screenshot, "Screenshot of a social-media post: status bar, account name, caption", "Lead (borderline)",
     "Alignment finds the photo inside the app frame, but shrinking a 13-megapixel photo to a 1080-px phone screen leaves a "
     "90th-percentile difference of 23 against an evidence limit of 20, so the gate stays cautious and calls it a lead."),
    ("03_filter_recompressed.jpg", e3_filter, "Brighter, more contrast and saturation, warm tint, JPEG quality 30", "Evidence",
     "Colour filters and heavy compression change values, not structure."),
    ("04_mirrored_rotated.jpg", e4_mirror_rotate, "Mirrored, rotated 7 degrees, corners trimmed", "Evidence",
     "The gate tries the mirrored orientation and undoes the rotation."),
    ("05_watermark_sticker.jpg", e5_watermark, "Red \"50% OFF\" sticker and a \u00a9 watermark painted on", "Lead (borderline)",
     "The untouched area matches, but the sticker covers enough of the frame to push the 90th-percentile difference to 22 "
     "(limit 20). Changed regions should outline the sticker and the text."),
    ("06_heavy_blur.jpg", e6_blur, "Strong Gaussian blur (radius 6 at 1600 px)", "Lead",
     "Blur destroys the fine detail pixel evidence needs, so it is a lead for review, not proof."),
]
CONTROLS = [
    ("07_same_place_other_photo.jpg", SAME_PLACE, "A different photograph of the same courtyard (same camera, same day)", "Nothing found (or Lead)",
     "Related scene, not a copy. Stated limit: nearly identical frames can still match pixel for pixel."),
    ("08_unrelated.jpg", UNRELATED, "An unrelated photograph", "Nothing found",
     "No claim at all; it must not be flagged."),
]


def grade(orig_path, susp_path, wid):
    ob, sb = open(orig_path, "rb").read(), open(susp_path, "rb").read()
    t_img, _, _ = normalize_image(ob)
    path = storage.save_image(ob, "JPEG")
    kps, descs = get_cached_features(wid, FEATURE_VERSION, t_img)
    q_img, _, _ = normalize_image(sb)
    v = verify_geometry(q_img, kps, descs, t_img.size[0], t_img.size[1])
    d = None
    if v.credible:
        target_img, alpha = load_target_with_alpha(path)
        d = compute_dense_evidence(target_img, q_img, v, alpha)
    c = classify_candidate(credible=v.credible, lead_score=0.0, lead_margin=0.0,
                           residual_p90=d.residual_p90 if d else None, flow_median=d.flow_median_px if d else None,
                           edge_corr=d.edge_corr_fine if d else None, residual_median=d.residual_median if d else None,
                           changed_frac=d.changed_frac if d else None, low_information=d.low_information if d else False,
                           hp_ncc=d.hp_ncc if d else None)
    shown = {"TIER1": "Evidence", "TIER2": "Evidence", "RELATED_DIFFERENT_CAPTURE": "Lead", "TIER3": "Lead"}.get(c.active_grade, "Nothing found")
    return shown, c.grade, v.inlier_count, v.flip, (round(d.flow_median_px, 2) if d else None), (round(d.changed_frac, 3) if d else None)


def overview(files, dst):
    W, H, P = 420, 315, 34
    sheet = Image.new("RGB", (W * 3, (H + P) * 3), "white")
    d = ImageDraw.Draw(sheet)
    for k, (f, label) in enumerate(files):
        im = Image.open(os.path.join(OUT, f)).convert("RGB")
        im.thumbnail((W - 8, H - 8))
        x, y = (k % 3) * W, (k // 3) * (H + P)
        sheet.paste(im, (x + (W - im.width) // 2, y + (H - im.height) // 2))
        d.text((x + 8, y + H + 6), label, font=font(18), fill=(30, 41, 59))
    sheet.save(dst, quality=85)


def main():
    assert settings.version == "2.0.0", settings.version
    src = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_ORIGINAL
    os.makedirs(OUT, exist_ok=True)
    orig_name = "00_ORIGINAL_register_this" + os.path.splitext(src)[1].lower()
    orig_path = os.path.join(OUT, orig_name)
    shutil.copyfile(src, orig_path)  # byte-for-byte, so the camera's capture time stays in the file
    o = ImageOps.exif_transpose(Image.open(orig_path)).convert("RGB")
    rows = []
    for k, (name, build, what, expected, why) in enumerate(EDITS, 1):
        im, fmt, q = build(o)
        dst = os.path.join(OUT, name)
        im.save(dst, fmt, **({"quality": q} if q else {"optimize": True}))
        rows.append((name, what, expected, why, *grade(orig_path, dst, f"ft{k}")))
    for k, (name, csrc, what, expected, why) in enumerate(CONTROLS, 7):
        dst = os.path.join(OUT, name)
        shutil.copyfile(csrc, dst)
        rows.append((name, what, expected, why, *grade(orig_path, dst, f"ft{k}")))

    md = ["# Final hands-on test", "",
          f"Original: `{orig_name}` (source `{os.path.basename(src)}`). Gate v{settings.version}, checked with G2-G4 only "
          "(the pair is given; the live platform also has to find the original).", "",
          "1. Sign up with a fresh account and register `00_ORIGINAL_register_this` (any title).",
          "2. Run a check for each file 01 to 08, one at a time, and take a screenshot of each result page.", "",
          "| # | file | what was done | expect on screen | gate offline | internal grade | matched points | mirrored | leftover shift px | changed area |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    print("| file | expected | gate | grade | inliers | flip | flow | changed |")
    for k, (name, what, expected, why, shown, g, inl, flip, flow, ch) in enumerate(rows, 1):
        ok = "" if expected.startswith(shown) else "  <-- differs"
        print(f"| {name} | {expected} | {shown} | {g} | {inl} | {flip or '-'} | {flow} | {ch} |{ok}")
        md.append(f"| {k} | `{name}` | {what} | **{expected}** | {shown} | {g} | {inl} | {'yes' if flip else 'no'} | {flow if flow is not None else '-'} | "
                  f"{f'{ch:.1%}' if ch is not None else '-'} |")
    md += ["", "Why each one should come out that way:", ""]
    md += [f"- **{name}**: {why}" for name, _, _, why, *_ in rows]
    md += ["", "\"Gate offline\" is the frozen gate's answer for the given pair. If the live result differs, the difference is in "
           "retrieval (finding the original), which is exactly what the live run tests.", ""]
    open(os.path.join(OUT, "EXPECTED.md"), "w", encoding="utf-8").write("\n".join(md))
    overview([(orig_name, "00 original (register)")] + [(r[0], r[0][:-4]) for r in rows], os.path.join(OUT, "overview.jpg"))
    print("written to", OUT)


if __name__ == "__main__":
    try:
        main()
    finally:
        shutil.rmtree(os.environ["UPLOAD_DIR"], ignore_errors=True)  # the verification cache (about 30 MB)
