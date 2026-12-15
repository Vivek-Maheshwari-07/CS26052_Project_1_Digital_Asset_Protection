from fastapi import APIRouter, BackgroundTasks, Depends, UploadFile, File, Form, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timezone
import asyncio
import hashlib
import io
import logging
import time
from PIL import Image

from app.config import settings
from app.db import get_db
from app.registry.chain import append_to_chain
from app.registry.index import index
from app.registry.anchor import anchor_work
from app.fingerprint.combine import fingerprint, PIPELINE_VERSION
from app.api.auth import get_current_user
from app.ratelimit import limit_user
from app.gate.features import compute_for_registration
from app.gate.pipeline import run_gate
from app.gate.origin import check_origin
from app import storage, ingestion

logger = logging.getLogger("uvicorn.error")
router = APIRouter()

MAX_UPLOAD_BYTES = 20 * 1024 * 1024


class RegisterResponse(BaseModel):
    id: str
    owner_name: str
    title: str
    created_at: str
    entry_hash: str
    prev_hash: str
    phash: str
    width: Optional[int] = None
    height: Optional[int] = None
    image_url: Optional[str] = None
    anchor_status: Optional[str] = None
    low_detail: Optional[bool] = None
    ai_generated_declared: Optional[bool] = None
    gate_notices: List[str] = []


def iso_utc(dt) -> str:
    if isinstance(dt, datetime):
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.isoformat()
    return str(dt)


def to_response(doc: dict) -> dict:
    return {
        "id": doc["id"],
        "owner_name": doc["owner_name"],
        "title": doc["title"],
        "created_at": iso_utc(doc["created_at"]),
        "entry_hash": doc["entry_hash"],
        "prev_hash": doc["prev_hash"],
        "phash": doc["phash"],
        "width": doc.get("width"),
        "height": doc.get("height"),
        "image_url": storage.image_url(doc.get("image_path")),
        "anchor_status": doc.get("anchor_status"),
        "low_detail": doc.get("low_detail"),
        "ai_generated_declared": doc.get("ai_generated_declared"),
    }


async def read_limited(upload: UploadFile) -> bytes:
    """Read an upload, refusing anything over the limit without buffering the rest of it."""
    data = await upload.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "Images must be 20 MB or smaller.")
    try:
        return ingestion.browser_safe(data)  # iPhone HEIC -> JPEG before anything else sees it
    except ingestion.InvalidImageError as e:
        raise HTTPException(400, str(e))


def read_upload(image_bytes: bytes) -> tuple:
    """Validate size, decode via the ingestion pipeline (bomb guard, EXIF
    orientation, RGB). Returns (normalized_image, original_format); the
    normalized image's own size is used downstream, not the raw bytes',
    so a sideways EXIF-rotated photo reports the dimensions it's shown at."""
    if len(image_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "Images must be 20 MB or smaller.")
    try:
        normalized = ingestion.normalize(image_bytes)
    except ingestion.InvalidImageError as e:
        raise HTTPException(400, str(e))
    try:
        with Image.open(io.BytesIO(image_bytes)) as probe:
            original_format = probe.format
    except Exception:
        original_format = None  # non-critical: storage.save_image falls back to .jpg
    return normalized, original_format


def duplicate_error(work: dict, is_own: bool, confidence: float) -> HTTPException:
    """409 for a registration that matches an existing work.

    For the caller's own work the details are returned so they can compare. For another creator's work
    nothing identifying is returned (no id, title, owner, date or image): only that a match exists.
    """
    if is_own:
        match = {
            "id": work["id"],
            "title": work["title"],
            "owner_name": work["owner_name"],
            "created_at": iso_utc(work["created_at"]),
            "image_url": storage.image_url(work.get("image_path")),
            "confidence": round(confidence, 4),
        }
    else:
        match = {"confidence": round(confidence, 4)}
    return HTTPException(409, {
        "message": ("You've already registered a near-identical image." if is_own else
                    "This image matches a work another creator has already registered."),
        "is_own": is_own,
        "can_override": is_own,
        "match": match,
    })


# Gate grades that refuse a registration when the matched work belongs to another creator. TIER1 (pixel
# evidence) always refuses; these "aligned but changed" grades refuse too, because an AI edit or retouch of
# someone else's photo lands here. Weak similarity (TIER3) never refuses.
BLOCK_RELATED_FROM_OTHERS = {"TIER2", "RELATED_DIFFERENT_CAPTURE"}


def _is_derived_copy(candidate) -> bool:
    """Is this lead, against another creator's work, an edited copy (refuse) rather than a different photo of a similar scene?

    The gate reports a Tier 2 match (aligned, small residual shift, edges agree: an edit of the same pixels) under the same active
    label as RELATED_DIFFERENT_CAPTURE, because Tier 2 runs in shadow mode. Registration must not merge them: in the audit every
    edited copy was natural Tier 2 (shift <= 3 px, edge correlation >= 0.45) while every lookalike product shot was natural
    RELATED_DIFFERENT_CAPTURE (shift 13-45 px, edge correlation <= 0.23) and was wrongly refused. A "related" match with too
    little image structure to compare (flat art, mostly blank) still refuses, as before. With no natural grade, refuse (old behaviour).
    """
    if candidate is None:
        return True
    if candidate.classification in ("TIER1", "TIER2"):
        return True
    return bool((candidate.metrics or {}).get("low_information"))


async def gate_registration_check(db, image_bytes: bytes, user_id: str, allow_similar_own: bool, progress=None) -> List[str]:
    """Run the gate on a new upload. Returns notices for the response; raises 409 on a Tier 1 hit, and on a
    Tier 2 / related hit against another creator's work.

    A gate failure never blocks a registration: the fingerprint duplicate check above still applies.
    """
    if not settings.GATE_ENABLED:
        return []
    try:
        verdict = await run_gate(image_bytes, db, with_evidence=False, progress=progress)
    except Exception:
        logger.exception("Gate check failed during registration; continuing without it.")
        return []

    notices: List[str] = []
    natural = {c.work_id: c for c in (getattr(verdict, "candidates", None) or [])}
    for claim in verdict.claims:
        work = await db.works.find_one({"id": claim.candidate_work_id}, {"embedding": 0, "ots_proof": 0})
        if not work:
            continue
        is_own = work.get("user_id") == user_id
        if claim.classification == "TIER1" and not (is_own and allow_similar_own):
            raise duplicate_error(work, is_own, 1.0)
        if not is_own and claim.classification in BLOCK_RELATED_FROM_OTHERS and _is_derived_copy(natural.get(claim.candidate_work_id)):
            # Aligned onto another creator's earlier work but too changed for pixel evidence: typically an
            # AI-edited or heavily retouched copy. The earlier registration wins, so this one is refused.
            raise HTTPException(409, {
                "message": "This image looks like an edited version of a work another creator has already "
                           "registered, so it can't be registered. The earlier registration wins.",
                "is_own": False, "can_override": False, "match": {}, "related": True,
            })
        if is_own:
            notices.append(f"Looks related to your registered work \"{work['title']}\".")
    return notices


async def ai_declaration_check(image_bytes: bytes, confirmed: bool, progress=None) -> Optional[List[str]]:
    """Act on what the file says about itself. Returns the provenance details when the upload declares AI generation
    and registration may go on (policy "label", or "block" with the creator's confirmation), None when it does not
    declare it; raises 409 when the policy is "block" and the creator has not confirmed.

    Only declared origin counts: a signed C2PA manifest or an IPTC DigitalSourceType of trained/algorithmic media.
    A failing metadata reader never blocks a registration."""
    policy = (settings.AI_DECLARED_POLICY or "off").lower()
    if policy not in ("block", "label"):
        return None
    try:
        origin = await asyncio.to_thread(check_origin, image_bytes)
    except Exception:
        logger.exception("Origin check failed during registration; continuing without it.")
        return None
    if not origin.ai_generated_declared:
        return None
    if progress:  # only when something is declared, so the usual stage order the UI follows is unchanged
        progress("provenance", ai_declared=True, details=origin.details)
    if policy == "block" and not confirmed:
        raise HTTPException(409, {
            "message": "This file says it was generated by AI, so it was not registered as an original work. "
                       "If you made it yourself and the label is wrong, or you want it on record as AI-generated, confirm below.",
            "is_own": True, "can_override": True, "match": {},
            "ai_generated_declared": True, "details": origin.details,
        })
    return origin.details


async def find_duplicate(db, fp: dict) -> Optional[dict]:
    await index.sync(db)
    for hit in index.search(fp["embedding"], fp["phash"], k=3):
        if (hit["embedding_score"] >= settings.DUPLICATE_EMBEDDING
                or (hit["phash_score"] >= settings.DUPLICATE_PHASH
                    and hit["embedding_score"] >= settings.DUPLICATE_PHASH_MIN_EMBEDDING)):
            return hit
    return None


# Registration is serialised at its last step: the duplicate check is repeated under this lock and the work is
# appended before the lock is released, so two registrations of the same image cannot both succeed.
_register_lock = asyncio.Lock()
# (user id, SHA-256 of the file) of registrations in progress: a double click is refused immediately.
_inflight: set = set()


async def _refuse_if_duplicate(db, fp: dict, user_id: str, allow_similar_own: bool) -> Optional[dict]:
    """Raise the 409 for a near-duplicate unless it is the caller's own work and they confirmed. Returns the hit."""
    dup = await find_duplicate(db, fp)
    if dup:
        work = await db.works.find_one({"id": dup["work_id"]}, {"embedding": 0, "ots_proof": 0})
        is_own = dup["user_id"] == user_id
        if work and not (is_own and allow_similar_own):
            raise duplicate_error(work, is_own, dup["confidence"])
    return dup


async def register_core(db, current_user, image_bytes: bytes, owner_name: str, title: str, allow_similar_own: bool,
                        schedule, progress=None, confirm_ai_declared: bool = False) -> dict:
    """Register a work (see `_register`), refusing a second identical upload from the same user while one is running."""
    key = (str(current_user["_id"]), hashlib.sha256(image_bytes).hexdigest())
    if key in _inflight:
        raise HTTPException(409, {"message": "This image is already being registered. Wait for it to finish.",
                                  "is_own": True, "can_override": False})
    _inflight.add(key)
    try:
        return await _register(db, current_user, image_bytes, owner_name, title, allow_similar_own, schedule, progress,
                               confirm_ai_declared)
    finally:
        _inflight.discard(key)


async def _register(db, current_user, image_bytes: bytes, owner_name: str, title: str, allow_similar_own: bool,
                    schedule, progress=None, confirm_ai_declared: bool = False) -> dict:
    """Register a work. `schedule(fn, *args)` runs follow-up work after the response (FastAPI background
    task, or an asyncio task inside a job); `progress(stage, **data)` reports each step to a live UI."""
    def emit(stage, **data):
        if progress:
            progress(stage, **data)

    if current_user.get("is_guest"):
        raise HTTPException(403, "Booth visitors can check images but not register them.")
    owner_name, title = owner_name.strip(), title.strip()
    if not owner_name or not title:
        raise HTTPException(400, "Title and owner name are required.")
    if len(title) > 120 or len(owner_name) > 80:
        raise HTTPException(400, "Title or owner name is too long.")

    # 1. Read, bomb-guard, EXIF-orient and RGB-normalize the upload
    t0 = time.monotonic()
    normalized, fmt = read_upload(image_bytes)
    width, height = normalized.size
    emit("read", width=width, height=height, format=fmt, bytes=len(image_bytes), seconds=round(time.monotonic() - t0, 2))

    # 1b. Provenance: a file that declares itself AI-generated is not registered as an original work without confirmation
    ai_details = await ai_declaration_check(image_bytes, confirm_ai_declared, progress)

    # 2. Fingerprint the normalized image
    t0 = time.monotonic()
    fp = await fingerprint(normalized)
    user_id = str(current_user["_id"])
    emit("fingerprint", phash=fp["phash"], low_detail=bool(fp["low_detail"]), clip_dim=len(fp["embedding"]),
         clip_preview=[round(float(v), 3) for v in fp["embedding"][:64]], seconds=round(time.monotonic() - t0, 2))

    # 3. Refuse near-duplicates of works already in the registry
    dup = await find_duplicate(db, fp)
    emit("duplicate", works_searched=len(index), duplicate=bool(dup))
    if dup:
        work = await db.works.find_one({"id": dup["work_id"]}, {"embedding": 0, "ots_proof": 0})
        is_own = dup["user_id"] == user_id
        if not (is_own and allow_similar_own):
            raise duplicate_error(work, is_own, dup["confidence"])

    # 3b. Geometric gate: pixel evidence that this is a copy of a registered work blocks it
    # (never against another creator work); weaker leads only produce a notice.
    notices = await gate_registration_check(db, image_bytes, user_id, allow_similar_own,
                                            (lambda st, **d: emit("gate_" + st, **d)) if progress else None)

    # 4. Under the lock: repeat the duplicate check (another registration may have finished while this one was
    # being fingerprinted and gated), save the original upload bytes, append to the registry, update the index.
    async with _register_lock:
        await _refuse_if_duplicate(db, fp, user_id, allow_similar_own)
        image_path = storage.save_image(image_bytes, fmt)
        record = await append_to_chain(db, {
            "owner_name": owner_name,
            "title": title,
            "phash": fp["phash"],
            "embedding": fp["embedding"],
            "low_detail": fp["low_detail"],
            "pipeline_version": PIPELINE_VERSION,
            "user_id": user_id,
            "width": width,
            "height": height,
            "image_path": image_path,
        })
        if ai_details:
            # The label sits beside the hash-chained fields (not in them), so every existing entry_hash stays valid.
            await db.works.update_one({"id": record.id}, {"$set": {"ai_generated_declared": True, "ai_declaration": ai_details}})
        index.add(db, record.id, user_id, fp["embedding"], fp["phash"])
    emit("chain", entry_hash=record.entry_hash, prev_hash=record.prev_hash, work_id=record.id)

    # 5. Timestamp the entry hash in Bitcoin via OpenTimestamps (after responding)
    schedule(anchor_work, db, record.id, record.entry_hash)
    # ...and compute the gate per-work features (DINOv2 vector + SIFT cache) so the new work is searchable
    if settings.GATE_ENABLED:
        schedule(compute_for_registration, db, record.id, image_bytes)
    emit("anchor", status="queued", gate_features=bool(settings.GATE_ENABLED))

    if ai_details:
        notices = notices + ["Registered as AI-generated, as the file's own metadata declares: " + "; ".join(ai_details)]
    return {**to_response({**record.model_dump(), "ai_generated_declared": True if ai_details else None}),
            "gate_notices": notices}


@router.post("/register", response_model=RegisterResponse, dependencies=[Depends(limit_user("register", 10, 60))])
async def register_work(
    background: BackgroundTasks,
    image: UploadFile = File(...),
    owner_name: str = Form(...),
    title: str = Form(...),
    allow_similar_own: bool = Form(False),
    confirm_ai_declared: bool = Form(False),
    db = Depends(get_db),
    current_user = Depends(get_current_user)
):
    image_bytes = await read_limited(image)
    return await register_core(db, current_user, image_bytes, owner_name, title, allow_similar_own, background.add_task,
                               confirm_ai_declared=confirm_ai_declared)


@router.get("", response_model=List[RegisterResponse])
async def list_works(db = Depends(get_db), current_user = Depends(get_current_user)):
    cursor = db.works.find({"user_id": str(current_user["_id"])}, {"embedding": 0, "ots_proof": 0}).sort("_id", -1)
    return [to_response(doc) async for doc in cursor]
