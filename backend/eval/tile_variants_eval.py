"""Query-tile variants, retrieval only (step 2, flaw F11): how many collage originals are among the candidates, and what does it cost?

    python -m eval.tile_variants_eval --registry-cache RUN/registry_cache.json --collages DATASET --unrelated DIR --out FILE.md

No verification and no SIFT is needed for this question, so the registry is built once from the stored embeddings (the same cache the
gate evaluation uses) and each variant is run through `retrieve()` alone: whether the true work is among the candidates (collages),
whether any candidate appears at all (unrelated photographs, which must stay unclaimed) and the retrieval time.
Variants change only the tile settings of the gate (`query_tiles`, `query_tile_scales`, `query_tile_max`, `query_tile_trigger`).
Run it on an otherwise idle machine: the timings are the point.
"""
import argparse
import asyncio
import csv
import json
import os
import random
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("GATE_CONFIG", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "gate", "config_v2dev.yaml"))

VARIANTS = [
    ("off (v1.3.0 retrieval)", dict(query_tiles=False)),
    ("current: scales 1.0 + 0.5, at most 24", dict(query_tiles=True, query_tile_scales=(1.0, 0.5), query_tile_max=24)),
    ("scale 0.5 only, at most 12", dict(query_tiles=True, query_tile_scales=(0.5,), query_tile_max=12)),
    ("scale 0.5 only, at most 6", dict(query_tiles=True, query_tile_scales=(0.5,), query_tile_max=6)),
    ("scale 1.0 only, at most 3", dict(query_tiles=True, query_tile_scales=(1.0,), query_tile_max=3)),
    ("scales 1.0 + 0.5, at most 12", dict(query_tiles=True, query_tile_scales=(1.0, 0.5), query_tile_max=12)),
]


async def build_db(cache_path):
    from mongomock_motor import AsyncMongoMockClient
    db = AsyncMongoMockClient().tile_variants
    cache = json.load(open(cache_path, encoding="utf-8"))
    for wid, rec in cache.items():
        await db.works.insert_one({"id": wid, "user_id": wid, "title": wid, "embedding": rec["embedding"]})
        feat = {"work_id": wid, "model": "dinov2-small", "vector": rec["dino"]}
        if rec.get("crops"):
            feat["crop_vectors"] = rec["crops"]
        await db.gate_features.insert_one(feat)
    return db, set(cache)


def load_image(path):
    from app.gate.normalize import normalize_image
    return normalize_image(open(path, "rb").read())[0]


async def main_async(a):
    from app.gate import retrieve as R
    from app.gate.settings import settings
    db, ids = await build_db(a.registry_cache)
    with open(os.path.join(a.collages, "manifest.csv"), newline="", encoding="utf-8-sig") as f:
        col = [r for r in csv.DictReader(f)]
    col_imgs = [(r, load_image(os.path.join(a.collages, r["file"]))) for r in col]
    pool = sorted(os.path.join(a.unrelated, f) for f in os.listdir(a.unrelated) if f.lower().endswith((".jpg", ".jpeg", ".png")))
    unrel = [(p, load_image(p)) for p in random.Random(11).sample(pool, a.n_unrelated)]
    await R.retrieve(col_imgs[0][1], db)  # warm-up: loads the models and builds the index, not timed
    lines = [f"# Query-tile variants, retrieval only ({time.strftime('%Y-%m-%d %H:%M')})\n",
             f"Registry: {len(ids)} works (from {os.path.basename(os.path.dirname(a.registry_cache))}); {len(col_imgs)} collage checks; "
             f"{len(unrel)} unrelated photographs. Candidates = union of the top {settings.k_candidates} by CLIP and by DINO.\n",
             "| variant | 2-up found | 2 x 2 grid found | inset found | any collage found | unrelated: median retrieval s | p95 s | collage: median retrieval s | windows for a 640 x 480 image |",
             "|---|---|---|---|---|---|---|---|---|"]
    orig_vals = {k: getattr(settings, k) for k in ("query_tiles", "query_tile_scales", "query_tile_max", "query_tile_trigger")}
    for name, cfg in VARIANTS:
        for k, v in {**orig_vals, **cfg}.items():
            setattr(settings, k, v)
        found = {"o07_collage_2up": 0, "o08_collage_4grid": 0, "o09_picture_in_pic": 0}
        tcol = []
        for r, img in col_imgs:
            t = time.monotonic()
            cands, _ = await R.retrieve(img, db)
            tcol.append(time.monotonic() - t)
            found[r["edit"]] += any(c.work_id == r["original_id"] for c in cands)
        tun = []
        for _, img in unrel:
            t = time.monotonic()
            await R.retrieve(img, db)
            tun.append(time.monotonic() - t)
        tun.sort()
        n_win = len(R.tile_boxes((640, 480), tuple(settings.query_tile_scales), settings.query_tile_max)) if settings.query_tiles else 0
        lines.append(f"| {name} | {found['o07_collage_2up']}/30 | {found['o08_collage_4grid']}/30 | {found['o09_picture_in_pic']}/30 | "
                     f"{sum(found.values())}/90 | {statistics.median(tun):.2f} | {tun[int(0.95 * (len(tun) - 1))]:.2f} | {statistics.median(tcol):.2f} | {n_win} |")
        print(lines[-1], flush=True)
    for k, v in orig_vals.items():
        setattr(settings, k, v)
    open(a.out, "w", encoding="utf-8").write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--registry-cache", required=True)
    ap.add_argument("--collages", required=True)
    ap.add_argument("--unrelated", required=True)
    ap.add_argument("--n-unrelated", type=int, default=100)
    ap.add_argument("--out", required=True)
    asyncio.run(main_async(ap.parse_args()))


if __name__ == "__main__":
    main()
