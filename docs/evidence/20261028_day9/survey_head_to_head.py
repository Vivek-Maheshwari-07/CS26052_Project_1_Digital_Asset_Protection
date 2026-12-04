"""Gate against the five baselines on the three survey sets (degradation ladder, stacked edits, overlay/collage attacks).

Baselines: orient3 scores, threshold at 1% false positives set on the 611 leave-one-out distractor negatives
(20261031_survey/summary.json). Gate: evidence = Tier 1 on the true work; any claim = evidence or lead on the true work.
"""
import csv
import json

ROOT = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset"
BASE = ROOT + r"\backend\eval\results_baselines\20261031_survey"
METHODS = [("phash", "pHash"), ("pdq", "PDQ"), ("clip", "CLIP"), ("dino", "DINOv2"), ("sscd", "SSCD")]
summ = json.load(open(BASE + r"\summary.json"))
thr = {m: summ[f"{m}|orient3"]["tpr_1_thr"] for m, _ in METHODS}

det, meta = {}, {}
for r in csv.DictReader(open(BASE + r"\per_suspect_scores.csv", encoding="utf-8")):
    if r["tta"] != "orient3":
        continue
    det.setdefault(r["file"], {})[r["method"]] = r["top1_correct"] == "1" and float(r["top1_score"]) > thr[r["method"]]
    meta[r["file"]] = r["edit"]

gate = {}
for run in ("20261029_ladder", "20261029_stacked", "20261031_overlay"):
    for line in open(ROOT + rf"\backend\eval\results_gate\{run}\runs.jsonl", encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            ok = [c for c in r["gate"]["claims"] if c["work_id"] == r["original_id"]]
            gate[r["file"]] = ("evidence" if any(c["grade"] == "evidence" for c in ok) else "lead" if ok else "none")

groups = {
    "Degradation ladder": ["resize_50", "resize_35", "resize_25", "resize_15", "resize_10", "jpeg_q50", "jpeg_q30", "jpeg_q15", "jpeg_q10", "jpeg_q5",
                           "blur_s1", "blur_s2", "blur_s3", "noise_s1", "noise_s2", "noise_s3"],
    "Stacked edits": ["s01_social_crop", "s02_rot90_jpeg", "s03_mirror_crop_bright", "s04_straighten", "s05_thumb_filter", "s06_small_region",
                      "s07_gray_crop", "s08_chat_chain", "s09_rot_mirror_resize", "s10_heavy"],
    "Overlay and collage attacks": ["o01_caption_bar", "o02_text_overlay", "o03_watermark_tile", "o04_logo_corner", "o05_border_frame", "o06_stickers",
                                    "o07_collage_2up", "o08_collage_4grid", "o09_picture_in_pic", "o10_blur_region", "o11_redaction_box"],
}
print("# Gate against the baselines on the survey sets (1 Nov 2026)")
print("\nBaseline thresholds (1% false positives on 611 leave-one-out negatives, orient3): " + ", ".join(f"{n} {thr[m]:.3f}" for m, n in METHODS))
for title, edits in groups.items():
    print(f"\n### {title}\n")
    print("| edit | n | " + " | ".join(n for _, n in METHODS) + " | gate evidence | gate any claim |")
    print("|---|---|" + "---|" * (len(METHODS) + 2))
    for e in edits:
        fs = [f for f, ed in meta.items() if ed == e]
        n = len(fs)
        cells = [f"{100 * sum(det[f][m] for f in fs) / n:.0f}%" for m, _ in METHODS]
        ev = sum(gate[f] == "evidence" for f in fs)
        an = sum(gate[f] in ("evidence", "lead") for f in fs)
        print(f"| {e} | {n} | " + " | ".join(cells) + f" | {100 * ev / n:.0f}% | {100 * an / n:.0f}% |")
