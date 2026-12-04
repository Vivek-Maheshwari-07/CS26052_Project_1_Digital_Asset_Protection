"""Build the demo pack (originals to register, suspects to check) and verify each expected grade with the gate's own code.

    python -I backend/eval/make_demo_pack.py

Writes dataset_external/demo_pack/{1_register,2_check}/ (git-ignored; dataset images are not redistributed) and prints a table.
The verification runs G0 normalise, G2 align, G3 compare, G4 grade (frozen v2.0.0) for each (original, suspect) pair given directly;
retrieval (G1, CLIP/DINOv2) is not exercised here, so the live end-to-end run still has to confirm that the original is found.
Nothing is written to any database; caches go to a temporary folder."""
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["UPLOAD_DIR"] = tempfile.mkdtemp(prefix="demo_verify_")
os.environ["GATE_CONFIG"] = "config_v2.yaml"
sys.path.insert(0, os.path.join(ROOT, "backend"))

from PIL import Image  # noqa: E402

from app import storage  # noqa: E402
from app.gate.classify import classify_candidate  # noqa: E402
from app.gate.dense import compute_dense_evidence  # noqa: E402
from app.gate.features import load_target_with_alpha  # noqa: E402
from app.gate.normalize import normalize_image  # noqa: E402
from app.gate.settings import settings  # noqa: E402
from app.gate.verify import FEATURE_VERSION, get_cached_features, verify_geometry  # noqa: E402

D = os.path.join(ROOT, "dataset")
X = os.path.join(ROOT, "dataset_external")
OUT = os.path.join(X, "demo_pack")
REG, CHK = os.path.join(OUT, "1_register"), os.path.join(OUT, "2_check")

ORIGINALS = {  # file to register -> source
    "A_valley_at_sunset.jpg": os.path.join(D, "originals", "orig_061__heavyart__unsplash.png.jpg"),
    "B_seaside_guesthouse.jpg": os.path.join(D, "originals", "orig_062__heavyart__unsplash.png.jpg"),
    "C_golden_threads.jpg": os.path.join(D, "originals", "orig_063__heavyart__unsplash.png.jpg"),
    "D_phone_photo.jpg": os.path.join(X, "vision", "D06_Apple_iPhone6", "nat", "D06_I_nat_0005.jpg"),
    "E_hall_view_1.jpg": os.path.join(X, "vision", "D03_Huawei_P9", "nat", "D03_I_nat_0019.jpg"),
    "F_collage_source.jpg": os.path.join(D, "originals", "orig_064__heavyart__unsplash.png.jpg"),
}
SUSPECTS = [  # (file to check, source or builder, registered original it relates to, expected, what to say)
    ("1_cropped_copy.jpg", os.path.join(D, "classical", "orig_061__classical_edit__crop_30.jpg"), "A_valley_at_sunset.jpg",
     "Evidence", "A 30% crop: pixel evidence with the four proof images."),
    ("2_screenshot.jpg", os.path.join(D, "classical", "orig_062__classical_edit__screenshot_frame.jpg"), "B_seaside_guesthouse.jpg",
     "Evidence", "A phone screenshot with status bar and frame: still evidence."),
    ("3_whatsapp_copy.jpg", os.path.join(X, "vision", "D06_Apple_iPhone6", "natWA", "D06_I_natWA_0005.jpg"), "D_phone_photo.jpg",
     "Evidence", "A real WhatsApp round-trip of a phone photo."),
    ("4_blurred_repost.jpg", os.path.join(D, "classical", "orig_063__classical_edit__blur_gaussian.jpg"), "C_golden_threads.jpg",
     "Lead", "Blur destroys fine detail, so the system says lead, not proof."),
    ("5_same_hall_other_photo.jpg", os.path.join(X, "vision", "D03_Huawei_P9", "nat", "D03_I_nat_0027.jpg"), "E_hall_view_1.jpg",
     "Lead or nothing", "A different photo of the same hall: related, never called evidence."),
    ("6_collage.jpg", "collage", "F_collage_source.jpg",
     "Evidence or lead (found by the collage tiles)", "The work fills a quarter of a 2x2 grid; no baseline found these."),
    ("7_unrelated_photo.jpg", os.path.join(X, "..", "dataset_negatives", "images", "coco_000000000872.jpg"), "A_valley_at_sunset.jpg",
     "Nothing", "An unrelated photograph: no claim."),
]


def build_collage(dst):
    """2x2 grid: the registered work top-left, three unrelated COCO photographs elsewhere (like the o08 recipe of the survey)."""
    neg = os.path.join(ROOT, "dataset_negatives", "images")
    others = sorted(os.listdir(neg))[5:8]
    tiles = [Image.open(ORIGINALS["F_collage_source.jpg"]).convert("RGB")] + [Image.open(os.path.join(neg, f)).convert("RGB") for f in others]
    cell = 640
    out = Image.new("RGB", (cell * 2, cell * 2), "white")
    for k, im in enumerate(tiles):
        im.thumbnail((cell, cell))
        out.paste(im, ((k % 2) * cell + (cell - im.width) // 2, (k // 2) * cell + (cell - im.height) // 2))
    out.save(dst, quality=90)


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
    shown = {"TIER1": "Evidence", "TIER2": "Evidence", "RELATED_DIFFERENT_CAPTURE": "Lead", "TIER3": "Lead"}.get(c.active_grade, "Nothing")
    return shown, v.inlier_count, (round(d.flow_median_px, 2) if d else None)


def main():
    assert settings.version == "2.0.0"
    for p in (REG, CHK):
        os.makedirs(p, exist_ok=True)
    for name, src in ORIGINALS.items():
        shutil.copyfile(src, os.path.join(REG, name))
    print("| # | suspect | registered original | expected | gate (G2-G4, v2.0.0) | matched points | leftover shift px |")
    print("|---|---|---|---|---|---|---|")
    for k, (name, src, orig, expected, _) in enumerate(SUSPECTS, 1):
        dst = os.path.join(CHK, name)
        if src == "collage":
            build_collage(dst)
        else:
            shutil.copyfile(os.path.normpath(src), dst)
        shown, inl, flow = grade(os.path.join(REG, orig), dst, f"demo{k}")
        print(f"| {k} | {name} | {orig} | {expected} | {shown} | {inl} | {flow} |")


if __name__ == "__main__":
    main()
