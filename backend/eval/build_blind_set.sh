#!/bin/bash
# Builds the sealed blind set (12 Nov 2026) from fixed seeds. Run from backend/. Nothing here looks at results.
# Blind photos: dataset_external/vision_blind (VISION phones D15, D27, D28, D31: first 40 natives each, never used before).
# Recipes (fixed in advance): ladder resize_25,resize_10,jpeg_q15,jpeg_q5,blur_s1,blur_s2,noise_s2; stacked s01..s10 (all);
# overlay o01,o03,o04,o05,o06,o10,o11 and collages o07,o08,o09; sampling seed 20261112, 10 photos per phone.
set -e
cd /c/Users/Anisha/Desktop/Aayush/24CS051/DigitalAsset/backend
D=/c/Users/Anisha/Desktop/Aayush/24CS051/DigitalAsset; X="$D/dataset_external"; PY=./venv/Scripts/python.exe; SEED=20261112
mkdir -p "$X/_empty"
$PY -m eval.make_platform_set --vision "$X/vision_blind" --copydays "$X/_empty" --base-dataset "$D/dataset" --out "$X/blind_src"
$PY -m eval.make_original_loo_set --src "$X/blind_src" --out "$X/blind_loo"
$PY -m eval.make_ladder_set  --src "$X/blind_src" --out "$X/blind_ladder"  --per-device 10 --seed $SEED --only resize_25,resize_10,jpeg_q15,jpeg_q5,blur_s1,blur_s2,noise_s2
$PY -m eval.make_stacked_set --src "$X/blind_src" --out "$X/blind_stacked" --per-device 10 --seed $SEED
$PY -m eval.make_overlay_set --src "$X/blind_src" --out "$X/blind_overlay" --per-device 10 --seed $SEED --fillers "$D/dataset_negatives/images" \
    --only o01_caption_bar,o03_watermark_tile,o04_logo_corner,o05_border_frame,o06_stickers,o10_blur_region,o11_redaction_box,o07_collage_2up,o08_collage_4grid,o09_picture_in_pic
$PY -m eval.merge_datasets --out "$X/blind_all" "$X/blind_loo" "$X/blind_src" "$X/blind_ladder" "$X/blind_stacked" "$X/blind_overlay"
$PY -m eval.gate_eval --dataset "$X/blind_all" --validate | head -12
echo "BLIND BUILD DONE $(date -Iseconds)"
