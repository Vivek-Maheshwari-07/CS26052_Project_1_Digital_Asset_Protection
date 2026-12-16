import json
import logging
import time
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Query

from app.config import settings
from app.db import get_db
from app.gate.pipeline import run_gate
from app.fingerprint.combine import fingerprint, combined_verdict, PIPELINE_VERSION
from app.registry.index import index
from app.api.auth import get_current_user, utcnow
from app.ratelimit import limit_user
from app.api.register import read_limited, read_upload, iso_utc
from app import storage
from app.api.booth import search_scope
from app.capture_time import capture_times_for

router = APIRouter()

# A check stores every possible match, plus the closest few for context.
KEEP_CLOSEST = 3

logger = logging.getLogger("uvicorn.error")
_CLAIM_ORDER = {"TIER1": 0, "AI_DERIVATIVE": 1, "TIER2": 2, "RELATED_DIFFERENT_CAPTURE": 3, "TIER3": 4}


async def run_gate_safely(image_bytes: bytes, db, check_id: str, progress=None, owner_id: Optional[str] = None) -> Optional[dict]:
    """The gate verdict as a JSON-able dict (evidence paths turned into URLs), or None when it is
    disabled or failed. `{"error": ...}` is returned for failures so the UI can say so."""
    if not settings.GATE_ENABLED:
        return None
    try:
        # JSON round-trip guarantees plain Python types (no numpy scalars) for Mongo and the response
        verdict = json.loads((await run_gate(image_bytes, db, check_id=check_id, progress=progress, owner_id=owner_id)).model_dump_json())
    except Exception as e:
        logger.exception("Gate failed for check %s", check_id)
        return {"error": f"{type(e).__name__}: {e}", "claims": [], "evidence_urls": {}}
    verdict["evidence_urls"] = {k: storage.image_url(v) for k, v in verdict.pop("evidence_paths").items()}
    verdict["evidence_urls_by_work"] = {w: {k: storage.image_url(v) for k, v in paths.items()}
                                        for w, paths in (verdict.pop("evidence_by_work", None) or {}).items()}
    verdict["capture_times"] = await _capture_times(db, image_bytes, verdict)
    return verdict


async def _capture_times(db, image_bytes: bytes, verdict: dict) -> dict:
    """Capture times of the suspect and of every claimed work, for DISPLAY only: they never change a grade or a claim."""
    try:
        ids = [c["candidate_work_id"] for c in verdict.get("claims") or []]
        paths = {}
        for wid in ids:
            doc = await db.works.find_one({"id": wid}, {"image_path": 1})
            paths[wid] = (doc or {}).get("image_path")
        return capture_times_for(image_bytes, ids, lambda w: storage.read_image(paths[w]) if paths.get(w) else None)
    except Exception:  # noqa: BLE001  display metadata must never break a check
        logger.exception("Capture-time lookup failed (display only)")
        return {"suspect": None, "works": {}, "gap_seconds": {}}


def _best_claim(gate: Optional[dict]) -> Optional[dict]:
    claims = (gate or {}).get("claims") or []
    return min(claims, key=lambda c: _CLAIM_ORDER.get(c["classification"], 9), default=None)


def _result_row(w: dict, verdict: dict, is_own: bool) -> dict:
    return {
        "work_id": w["id"],
        "title": w["title"],
        "owner_name": w["owner_name"],
        "is_own": is_own,
        "registered_at": iso_utc(w["created_at"]),
        "image_url": storage.image_url(w.get("image_path")),
        "work_phash": w["phash"],
        "entry_hash": w["entry_hash"],
        **verdict,
    }


async def _with_claimed_works(db, results: list, gate: Optional[dict], hits: list, works: dict, is_own: bool) -> list:
    """Every work the gate made a claim about must be in the result list, or the result page cannot show
    (or link to) it. The whole-image search drops weak scorers, which is exactly what happens to a work that
    only fills one tile of a collage: the gate finds it through the tile search. Claimed works go first, in
    claim order (strongest grade first); the rest keep their similarity order."""
    claims = sorted((gate or {}).get("claims") or [], key=lambda c: _CLAIM_ORDER.get(c["classification"], 9))
    order = [c["candidate_work_id"] for c in claims]
    if not order:
        return results
    have = {r["work_id"] for r in results}
    scores = {h["work_id"]: h for h in hits}
    for wid in order:
        if wid in have:
            continue
        w = works.get(wid) or await db.works.find_one({"id": wid}, {"embedding": 0, "ots_proof": 0})
        if not w:
            continue
        h = scores.get(wid) or {"phash_score": 0.0, "embedding_score": 0.0}
        results.append(_result_row(w, combined_verdict(h["phash_score"], h["embedding_score"]), is_own))
        have.add(wid)
    rank = {wid: i for i, wid in enumerate(order)}
    return sorted(results, key=lambda r: rank.get(r["work_id"], len(order)))  # stable: unclaimed keep their order


def _fresh_url(url):
    """A stored signed link expires; sign the same path again."""
    if isinstance(url, str) and url.startswith("/uploads/"):
        return storage.image_url(url[len("/uploads/"):].split("?", 1)[0])
    return url


def _resign_gate_urls(gate: Optional[dict]) -> Optional[dict]:
    """Evidence links stored with a check were signed when it ran and expire; sign them again for every response."""
    if not gate:
        return gate
    fresh = _fresh_url

    out = dict(gate)
    if out.get("evidence_urls"):
        out["evidence_urls"] = {k: fresh(v) for k, v in out["evidence_urls"].items()}
    if out.get("evidence_urls_by_work"):
        out["evidence_urls_by_work"] = {w: {k: fresh(v) for k, v in urls.items()} for w, urls in out["evidence_urls_by_work"].items()}
    return out


def _check_response(doc: dict, full: bool = True) -> dict:
    results = doc["results"]
    top = results[0] if results else None
    out = {
        "id": doc["id"],
        "created_at": iso_utc(doc["created_at"]),
        "query_image_url": storage.image_url(doc["image_path"]),
        "query_phash": doc["phash"],
        "query_low_detail": doc.get("low_detail"),
        "filename": doc.get("filename"),
        "top_verdict": top["verdict"] if top else "no_match",
        "top_confidence": top["confidence"] if top else 0,
        "top_title": top["title"] if top else None,
        "match_count": sum(r["verdict"] != "no_match" for r in results),
        "gate_claim": _best_claim(doc.get("gate")),
    }
    if full:
        out["results"] = [{**r, "image_url": _fresh_url(r.get("image_url"))} for r in results]
        out["gate"] = _resign_gate_urls(doc.get("gate"))
    return out


async def check_core(db, current_user, image_bytes: bytes, filename: str, progress=None) -> dict:
    """Check a suspected copy against the caller own registered works only (never anyone else).
    A booth guest has no works, so theirs are checked against the booth gallery (app/api/booth.py)."""
    scope_id = await search_scope(db, current_user)
    def emit(stage, **data):
        if progress:
            progress(stage, **data)

    # 1. Read, normalize and fingerprint the suspected image
    t0 = time.monotonic()
    normalized, fmt = read_upload(image_bytes)
    emit("read", width=normalized.size[0], height=normalized.size[1], format=fmt, bytes=len(image_bytes),
         seconds=round(time.monotonic() - t0, 2))
    t0 = time.monotonic()
    fp = await fingerprint(normalized)
    user_id = str(current_user["_id"])
    emit("fingerprint", phash=fp["phash"], low_detail=bool(fp["low_detail"]), clip_dim=len(fp["embedding"]),
         clip_preview=[round(float(v), 3) for v in fp["embedding"][:64]], seconds=round(time.monotonic() - t0, 2))

    # 2. Vectorised search across the user own works
    await index.sync(db)
    hits = index.search(fp["embedding"], fp["phash"], k=10, user_id=scope_id)
    scope_ids = {scope_id} if isinstance(scope_id, str) else set(scope_id)
    emit("search", scope=sum(1 for u in index.user_ids if u in scope_ids), hits=len(hits))

    works = {}
    if hits:
        cursor = db.works.find({"id": {"$in": [h["work_id"] for h in hits]}}, {"embedding": 0, "ots_proof": 0})
        works = {w["id"]: w async for w in cursor}

    results = []
    for h in hits:
        w = works.get(h["work_id"])
        if not w:
            continue
        v = combined_verdict(h["phash_score"], h["embedding_score"])
        if v["verdict"] == "no_match" and len(results) >= KEEP_CLOSEST:
            continue
        results.append(_result_row(w, v, scope_id == user_id))
    emit("scores", results=[{"work_id": r["work_id"], "title": r["title"], "image_url": r["image_url"],
                             "phash": r["phash_score"], "embedding": r["embedding_score"], "confidence": r["confidence"]} for r in results])

    # 3. Geometric gate: alignment-based verdict with evidence images (never breaks the check)
    check_id = str(uuid.uuid4())
    gate = await run_gate_safely(image_bytes, db, check_id, progress, scope_id)
    results = await _with_claimed_works(db, results, gate, hits, works, scope_id == user_id)

    # 4. Keep the suspect image and the result as match history
    doc = {
        "id": check_id,
        "user_id": user_id,
        "created_at": utcnow(),
        "filename": (filename or "")[:120],
        "image_path": storage.save_image(image_bytes, fmt, name=check_id, folder="checks"),
        "phash": fp["phash"],
        "low_detail": fp["low_detail"],
        "pipeline_version": PIPELINE_VERSION,
        "results": results,
        "gate": gate,
    }
    await db.checks.insert_one(doc)
    return _check_response(doc)


@router.post("/works/check", dependencies=[Depends(limit_user("check", 20, 60))])
async def check_work(image: UploadFile = File(...), db = Depends(get_db), current_user = Depends(get_current_user)):
    image_bytes = await read_limited(image)
    return await check_core(db, current_user, image_bytes, image.filename)


@router.get("/checks")
async def list_checks(limit: int = Query(50, le=200), db = Depends(get_db), current_user = Depends(get_current_user)):
    cursor = db.checks.find({"user_id": str(current_user["_id"])}).sort("created_at", -1).limit(limit)
    return [_check_response(d, full=False) async for d in cursor]


@router.get("/checks/{check_id}")
async def get_check(check_id: str, db = Depends(get_db), current_user = Depends(get_current_user)):
    doc = await db.checks.find_one({"id": check_id, "user_id": str(current_user["_id"])})
    if not doc:
        raise HTTPException(404, "Check not found")
    return _check_response(doc)
