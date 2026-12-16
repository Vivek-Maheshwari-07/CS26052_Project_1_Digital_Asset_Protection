"""Owner review of held registrations.

When an upload lines up with ANOTHER creator's earlier work but is not pixel evidence (a likely AI-edited or retouched copy,
or a second photo of the same scene), registration does not go ahead and is not refused outright: it is held, and the
earlier owner decides. Nothing reaches the hash chain until the owner approves; a rejected upload's file is deleted.

Privacy: the requester never sees the owner's identity or image (only that a similar registered work exists). The owner sees
the held upload, the name the requester typed as creator, and their own matched work, so they can compare the two.
"""
import hashlib
import logging
import os
import uuid
from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException

from app import storage
from app.api.auth import get_current_user
from app.db import get_db
from app.mailer import send_review_email

logger = logging.getLogger("uvicorn.error")
router = APIRouter()


def _now():
    return datetime.now(timezone.utc)


def _iso(dt):
    if isinstance(dt, datetime):
        return (dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)).isoformat()
    return dt


async def create_review(db, requester: dict, image_bytes: bytes, fmt, owner_name: str, title: str, hold, schedule,
                        confirm_ai_declared: bool = False) -> str:
    """Store the held upload and open a review for the matched work's owner. Re-submitting the same image for the same work
    while a review is open returns the open review instead of creating a second one."""
    requester_id = str(requester["_id"])
    digest = hashlib.sha256(image_bytes).hexdigest()
    open_review = await db.reviews.find_one({"requester_id": requester_id, "sha256": digest,
                                             "matched_work_id": hold.work["id"], "status": "pending"})
    if open_review:
        return open_review["id"]
    review_id = str(uuid.uuid4())
    path = storage.save_image(image_bytes, fmt, name=review_id, folder="held")
    await db.reviews.insert_one({
        "id": review_id, "status": "pending", "created_at": _now(), "decided_at": None,
        "requester_id": requester_id, "owner_id": hold.work.get("user_id"), "matched_work_id": hold.work["id"],
        "classification": hold.classification, "statement": hold.statement,
        "owner_name": owner_name, "title": title, "image_path": path, "sha256": digest, "work_id": None,
        "confirm_ai_declared": bool(confirm_ai_declared),
    })
    owner = None
    try:
        owner = await db.users.find_one({"_id": ObjectId(hold.work.get("user_id"))})
    except Exception:  # noqa: BLE001 - a malformed id only means no email
        owner = None
    if owner and owner.get("email"):
        # sent now, not as a background task: the requester gets an error-status reply (held), and FastAPI skips background
        # tasks after an error response. send_review_email never raises.
        await send_review_email(owner["email"], owner.get("full_name") or owner.get("username") or "there")
    return review_id


def _delete_file(rel):
    full = storage.safe_path(rel) if rel else None
    if full and os.path.isfile(full):
        try:
            os.remove(full)
        except OSError:
            logger.warning("Could not delete held upload %s", rel)


@router.get("/reviews/incoming")
async def incoming(db=Depends(get_db), current_user=Depends(get_current_user)):
    """Held uploads that resemble the caller's works, newest first (pending first)."""
    me = str(current_user["_id"])
    out = []
    async for r in db.reviews.find({"owner_id": me}).sort("created_at", -1).limit(50):
        work = await db.works.find_one({"id": r["matched_work_id"]}, {"embedding": 0, "ots_proof": 0})
        out.append({
            "id": r["id"], "status": r["status"], "created_at": _iso(r["created_at"]), "decided_at": _iso(r.get("decided_at")),
            "classification": r["classification"], "statement": r["statement"],
            "requested_title": r["title"], "requested_owner_name": r["owner_name"],
            "upload_url": storage.image_url(r["image_path"]) if r["status"] == "pending" else None,
            "your_work": {"id": work["id"], "title": work["title"], "image_url": storage.image_url(work.get("image_path"))} if work else None,
        })
    out.sort(key=lambda x: x["status"] != "pending")
    return out


@router.get("/reviews/outgoing")
async def outgoing(db=Depends(get_db), current_user=Depends(get_current_user)):
    """The caller's own held uploads and what happened to them. Never reveals the other creator."""
    me = str(current_user["_id"])
    return [{
        "id": r["id"], "status": r["status"], "title": r["title"], "created_at": _iso(r["created_at"]),
        "decided_at": _iso(r.get("decided_at")), "work_id": r.get("work_id"),
        "upload_url": storage.image_url(r["image_path"]) if r["status"] == "pending" else None,
    } async for r in db.reviews.find({"requester_id": me}).sort("created_at", -1).limit(50)]


async def _pending_for_owner(db, review_id: str, current_user) -> dict:
    r = await db.reviews.find_one({"id": review_id})
    if not r or r.get("owner_id") != str(current_user["_id"]):
        raise HTTPException(404, "Review not found.")
    if r["status"] != "pending":
        raise HTTPException(409, f"This review was already {r['status']}.")
    return r


@router.post("/reviews/{review_id}/approve")
async def approve(review_id: str, background: BackgroundTasks, db=Depends(get_db), current_user=Depends(get_current_user)):
    """Register the held upload for its requester. Every other check still applies (duplicates, other creators' works)."""
    from app.api.register import register_core  # local import: register imports this module lazily too
    r = await _pending_for_owner(db, review_id, current_user)
    requester = await db.users.find_one({"_id": ObjectId(r["requester_id"])})
    image_bytes = storage.read_image(r["image_path"])
    if not requester or image_bytes is None:
        raise HTTPException(410, "The uploader's account or file is no longer available.")
    work = await register_core(db, requester, image_bytes, r["owner_name"], r["title"], allow_similar_own=False,
                               schedule=background.add_task, approved_work_ids=frozenset({r["matched_work_id"]}),
                               confirm_ai_declared=r.get("confirm_ai_declared", False))
    await db.reviews.update_one({"id": review_id}, {"$set": {"status": "approved", "decided_at": _now(), "work_id": work["id"]}})
    _delete_file(r["image_path"])
    return {"status": "approved", "work_id": work["id"]}


@router.post("/reviews/{review_id}/reject")
async def reject(review_id: str, db=Depends(get_db), current_user=Depends(get_current_user)):
    """Refuse the held upload: nothing is registered and the stored file is deleted."""
    r = await _pending_for_owner(db, review_id, current_user)
    await db.reviews.update_one({"id": review_id}, {"$set": {"status": "rejected", "decided_at": _now()}})
    _delete_file(r["image_path"])
    return {"status": "rejected"}


@router.get("/reviews/notices")
async def notices(db=Depends(get_db), current_user=Depends(get_current_user)):
    """Edited versions of the caller's works registered under 'allow' (no decision needed), newest first."""
    me = str(current_user["_id"])
    return [{"kind": n["kind"], "work_id": n["work_id"], "work_title": n.get("work_title"), "new_title": n.get("new_title"),
             "created_at": _iso(n["created_at"])}
            async for n in db.notices.find({"owner_id": me}).sort("created_at", -1).limit(20)]
