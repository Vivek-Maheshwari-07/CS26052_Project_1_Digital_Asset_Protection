"""Resize the Living Provenance Board images into frontend/src/assets/board/.

Reads the source JPEGs from dataset/evidence-edits/, resizes the long side to
1024 px, saves JPEG quality 78, and prints the SHA-256 of the ORIGINAL file.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "dataset" / "evidence-edits"
OUT_DIR = ROOT / "frontend" / "src" / "assets" / "board"

ASSETS: list[tuple[str, Path]] = [
    ("original.jpg", DATASET / "photo1_bridge" / "ORIGINAL.jpg"),
    ("c1-crop.jpg", DATASET / "photo1_bridge" / "evidence" / "01_crop_center_80.jpg"),
    ("c2-mirror.jpg", DATASET / "photo1_bridge" / "evidence" / "08_mirror.jpg"),
    ("c3-jpeg.jpg", DATASET / "photo1_bridge" / "evidence" / "12_jpeg_q10.jpg"),
    ("c4-screenshot.jpg", DATASET / "photo1_bridge" / "evidence" / "25_screenshot.jpg"),
    ("c5-sharpen.jpg", DATASET / "photo1_bridge" / "not_evidence" / "23_sharpen.jpg"),
    ("c6-other.jpg", DATASET / "photo4_lake" / "ORIGINAL.jpg"),
]

MAX_SIDE = 1024
JPEG_QUALITY = 78
MAX_BYTES = 120 * 1024


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    orig_path = ASSETS[0][1]
    sha256 = hashlib.sha256(orig_path.read_bytes()).hexdigest()
    print(f"ORIGINAL SHA-256: {sha256}")
    print(f"shaShort (first 10): {sha256[:10]}")

    total_bytes = 0
    for out_name, src_path in ASSETS:
        if not src_path.is_file():
            raise FileNotFoundError(f"Missing source image: {src_path}")
        with Image.open(src_path) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            w, h = im.size
            long_side = max(w, h)
            if long_side > MAX_SIDE:
                scale = MAX_SIDE / long_side
                new_size = (max(1, round(w * scale)), max(1, round(h * scale)))
                im = im.resize(new_size, Image.Resampling.LANCZOS)
            out_path = OUT_DIR / out_name
            q = JPEG_QUALITY
            im.save(out_path, format="JPEG", quality=q, optimize=True)
            while out_path.stat().st_size > MAX_BYTES and q > 50:
                q -= 4
                im.save(out_path, format="JPEG", quality=q, optimize=True)
        size = out_path.stat().st_size
        total_bytes += size
        print(f"  {out_name}: {size / 1024:.1f} KB (q={q}, {im.size[0]}x{im.size[1]})")

    print(f"Total: {total_bytes / 1024:.1f} KB")


if __name__ == "__main__":
    main()
