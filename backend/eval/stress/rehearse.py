"""Round 3 demo rehearsal: build a fresh demo pack from the Commons stress photos and run it through the LIVE backend.

    python -m eval.stress.rehearse --src ../dataset_external/stress_src --pack ../dataset_external/demo_pack_r3

1. Writes 1_register/ (six originals, no two of the same photograph) and 2_check/ (suspects with the grade we expect).
2. Creates a local rehearsal account directly in the database (no sign-up e-mail is sent), registers the six originals
   through /api/works/register/start and runs every suspect through /api/works/check/start, exactly as the website does.
3. Prints a timed table and writes rehearsal.json beside the pack. The session token for the browser goes to
   <pack>/.rehearsal_token (git-ignored folder), never to the console.
"""
import argparse
import asyncio
import json
import os
import random
import shutil
import time
from pathlib import Path

import httpx
from PIL import Image, ImageOps

from app.api.auth import create_access_token, utcnow
from app.db import db
from eval.stress.make_stress_set import EXPECT

ORIGINALS = {  # file -> title
    "eiffel_01.jpg": "Eiffel tower in spring",
    "goldengate_04.jpg": "Golden Gate in the fog",
    "hawamahal_00.jpg": "Hawa Mahal facade",
    "market_01.jpg": "Vegetable sellers",
    "painting_02.jpg": "Reclining lady (scan)",
    "cat_03.jpg": "Tabby close-up",
}
# name, source, recipe (None = the file as is), expected
SUSPECTS = [
    ("1_crop_10pct.jpg", "eiffel_01.jpg", "r03_crop_10pct", "evidence"),
    ("2_insta_screenshot.jpg", "goldengate_04.jpg", "r02_insta_screenshot", "evidence"),
    ("3_reshared_10x.jpg", "market_01.jpg", "r17_recompress_x10", "evidence"),
    ("4_meme.jpg", "cat_03.jpg", "r13_meme_text", "evidence"),
    ("5_story_post.jpg", "painting_02.jpg", "r23_story_blurfill", "evidence"),
    ("6_rotated_17.jpg", "hawamahal_00.jpg", "r05_rotate_17", "evidence"),
    ("7_photo_of_screen.jpg", "eiffel_01.jpg", "r01_photo_of_screen", "lead or evidence"),
    ("8_pixelated.jpg", "cat_03.jpg", "r12_pixelate_8", "lead or nothing"),
    ("9_same_facade_other_photographer.jpg", "hawamahal_05.jpg", None, "no evidence (lead at most)"),
    ("10_unrelated_beach.jpg", "beach_02.jpg", None, "nothing"),
]
USERNAME = "rehearsal_r3"


def build_pack(src: Path, pack: Path):
    (pack / "1_register").mkdir(parents=True, exist_ok=True)
    (pack / "2_check").mkdir(parents=True, exist_ok=True)
    for f, title in ORIGINALS.items():
        dst = pack / "1_register" / f"{title}.jpg"
        if not dst.exists():
            shutil.copy2(src / f, dst)
    for name, f, code, _ in SUSPECTS:
        dst = pack / "2_check" / name
        if dst.exists():
            continue
        img = ImageOps.exif_transpose(Image.open(src / f)).convert("RGB")
        if code:
            img = EXPECT[code][1](img, random.Random(f"rehearse:{name}"))
        img.save(dst, "JPEG", quality=92)


async def ensure_user():
    user = await db.users.find_one({"username": USERNAME})
    if user is None:
        user = {"username": USERNAME, "full_name": "Round 3 rehearsal", "hashed_password": "", "created_at": utcnow(),
                "failed_logins": 0}
        user["_id"] = (await db.users.insert_one(user)).inserted_id
    return user


async def run_job(client, path, start_url, data=None):
    t0 = time.monotonic()
    r = await client.post(start_url, files={"image": (path.name, path.read_bytes(), "image/jpeg")}, data=data or {})
    r.raise_for_status()
    job = r.json()["job_id"]
    while True:
        await asyncio.sleep(0.5)
        s = (await client.get(f"/api/jobs/{job}")).json()
        if s["status"] in ("done", "error", "failed"):
            return s, time.monotonic() - t0


def summarize(result):
    if not result:
        return "no result"
    matches = result.get("matches") or result.get("claims") or []
    if not matches:
        return result.get("verdict") or result.get("summary") or "nothing found"
    parts = []
    for m in matches[:3]:
        parts.append(f"{m.get('grade') or m.get('classification')} -> {m.get('title') or m.get('work_id')}")
    return "; ".join(parts)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--pack", required=True)
    ap.add_argument("--api", default="http://localhost:8000")
    a = ap.parse_args()
    src, pack = Path(a.src), Path(a.pack)
    build_pack(src, pack)
    user = await ensure_user()
    token = create_access_token(str(user["_id"]))
    (pack / ".rehearsal_token").write_text(token)
    out = {"register": [], "check": []}
    async with httpx.AsyncClient(base_url=a.api, headers={"Authorization": f"Bearer {token}"}, timeout=300) as client:
        existing = {w.get("title") for w in (await client.get("/api/works")).json()}
        for p in sorted((pack / "1_register").glob("*.jpg")):
            if p.stem in existing:
                print(f"register  {p.name:40s} already registered")
                continue
            s, dt = await run_job(client, p, "/api/works/register/start",
                                  {"owner_name": "Rehearsal team", "title": p.stem})
            print(f"register  {p.name:40s} {s['status']:6s} {dt:5.1f} s  {s.get('error') or ''}")
            out["register"].append({"file": p.name, "status": s["status"], "seconds": round(dt, 1), "error": s.get("error")})
        for name, _, _, expected in SUSPECTS:
            p = pack / "2_check" / name
            s, dt = await run_job(client, p, "/api/works/check/start")
            res = s.get("result") or {}
            print(f"check     {name:40s} {dt:5.1f} s  expected: {expected:26s} got: {summarize(res)}")
            out["check"].append({"file": name, "expected": expected, "seconds": round(dt, 1), "status": s["status"],
                                 "error": s.get("error"), "result": res})
    (pack / "rehearsal.json").write_text(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    asyncio.run(main())
