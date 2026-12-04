"""Booth mode: walk-up visitors at an exhibition check images without signing up.

With BOOTH_MODE on, `POST /api/booth/session` creates a throwaway guest account (no email, no
password) and returns an ordinary session. A guest has no works of their own, so their checks search
the booth gallery instead: the works registered by the BOOTH_GALLERY_USERNAME account. Each guest's
match history stays private to them, and guests cannot register works (the hash chain is permanent,
visitor uploads are not). `python -m app.booth_reset` deletes the guests and everything they uploaded.

The scoreboard. We cannot know by ourselves whether an upload really was a copy, so after each check
the visitor says which gallery work they copied (or that it was not a copy). That answer, set against
what the check said, is one row in `booth_attempts`: caught, missed, wrong_work, false_alarm or clean.
The rows hold no account and outlive the daily reset, so the tally runs for the whole exhibition. A
visitor may also agree to let us keep their image; only then does the upload survive the reset, as a
labelled example for the evaluation set. The labels are the visitors' word, so review the "fooled"
rows before quoting them.
"""
import base64
import io
import secrets
import socket
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.api.auth import _session, get_current_user, utcnow
from app.config import settings
from app.db import get_db
from app import storage

router = APIRouter()

GALLERY_MISSING = "The booth gallery isn't set up yet. Ask the team at the booth."


async def gallery_owner(db) -> Optional[dict]:
    name = settings.BOOTH_GALLERY_USERNAME.strip().lower()
    if not name:
        return None
    return await db.users.find_one({"username": name, "is_guest": {"$ne": True}})


async def search_scope(db, user: dict) -> str:
    """The user id whose works a check searches: your own, or the booth gallery's for a guest."""
    if not user.get("is_guest"):
        return str(user["_id"])
    owner = await gallery_owner(db)
    if owner is None:
        raise HTTPException(503, GALLERY_MISSING)
    return str(owner["_id"])


@router.get("/booth")
async def booth_status(db=Depends(get_db)):
    """Public: whether booth mode is on, and the gallery works visitors are invited to copy."""
    if not settings.BOOTH_MODE:
        return {"enabled": False, "ready": False, "gallery": []}
    owner = await gallery_owner(db)
    gallery = []
    if owner:
        cursor = db.works.find({"user_id": str(owner["_id"])},
                               {"id": 1, "title": 1, "owner_name": 1, "image_path": 1}).sort("_id", 1)
        gallery = [{"id": w["id"], "title": w["title"], "owner_name": w["owner_name"],
                    "image_url": storage.image_url(w.get("image_path"))} async for w in cursor]
    return {"enabled": True, "ready": owner is not None, "gallery": gallery}


@router.post("/booth/session")
async def booth_session(db=Depends(get_db)):
    if not settings.BOOTH_MODE:
        raise HTTPException(404, "Booth mode is off.")
    if await gallery_owner(db) is None:
        raise HTTPException(503, GALLERY_MISSING)
    user = {
        "username": f"guest_{secrets.token_hex(4)}",
        "full_name": "Booth visitor",
        "hashed_password": "",  # never matches, so a guest can't be logged into with a password
        "is_guest": True,
        "created_at": utcnow(),
        "failed_logins": 0,
    }
    res = await db.users.insert_one(user)
    user["_id"] = res.inserted_id
    return _session(user)


# ---------- Scoreboard ----------

FOOLED = ("missed", "wrong_work")


class AttemptLabel(BaseModel):
    check_id: str
    copied_work_id: Optional[str] = None  # the gallery work the visitor copied; None = not a copy
    keep: bool = False                    # the visitor lets us keep the image after the daily reset


def predicted(check: dict) -> dict:
    """The work the check pointed at, as the result page showed it: the gate's strongest claim, or
    failing that the top similarity match."""
    claims = (check.get("gate") or {}).get("claims") or []
    best = min(claims, key=lambda c: c["grade"] != "evidence", default=None)
    if best:
        return {"work_id": best["candidate_work_id"], "grade": best["grade"], "classification": best["classification"]}
    top = (check.get("results") or [None])[0]
    if top and top["verdict"] != "no_match":
        return {"work_id": top["work_id"], "grade": "score", "classification": top["verdict"]}
    return {"work_id": None, "grade": None, "classification": None}


def outcome(truth: Optional[str], guess: Optional[str]) -> str:
    if truth is None:
        return "false_alarm" if guess else "clean"
    if guess == truth:
        return "caught"
    return "wrong_work" if guess else "missed"


async def score(db) -> dict:
    counts = {k: 0 for k in ("caught", "missed", "wrong_work", "false_alarm", "clean")}
    async for a in db.booth_attempts.find({}, {"outcome": 1}):
        counts[a["outcome"]] = counts.get(a["outcome"], 0) + 1
    fooled = sum(counts[k] for k in FOOLED)
    return {"attempts": counts["caught"] + fooled, "caught": counts["caught"], "fooled": fooled,
            "false_alarms": counts["false_alarm"], "not_copies": counts["false_alarm"] + counts["clean"]}


@router.get("/booth/score")
async def booth_score(db=Depends(get_db)):
    """Public: the running tally of visitors' attempts (labelled by the visitors themselves)."""
    if not settings.BOOTH_MODE:
        raise HTTPException(404, "Booth mode is off.")
    return await score(db)


@router.post("/booth/attempts")
async def label_attempt(body: AttemptLabel, db=Depends(get_db), current_user=Depends(get_current_user)):
    """A visitor says what their upload really was. One row per check; answering again replaces it."""
    if not current_user.get("is_guest"):
        raise HTTPException(403, "Only booth visitors' checks count towards the scoreboard.")
    check = await db.checks.find_one({"id": body.check_id, "user_id": str(current_user["_id"])})
    if not check:
        raise HTTPException(404, "Check not found")
    if body.copied_work_id is not None:
        owner = await gallery_owner(db)
        if owner is None or not await db.works.find_one({"id": body.copied_work_id, "user_id": str(owner["_id"])}):
            raise HTTPException(400, "That work isn't in the booth gallery.")
    guess = predicted(check)
    result = outcome(body.copied_work_id, guess["work_id"])
    await db.booth_attempts.update_one({"check_id": check["id"]}, {"$set": {
        "check_id": check["id"],
        "created_at": check["created_at"],
        "labelled_at": utcnow(),
        "truth_work_id": body.copied_work_id,
        "predicted_work_id": guess["work_id"],
        "grade": guess["grade"],
        "classification": guess["classification"],
        "outcome": result,
        "keep": body.keep,
        "image_path": check.get("image_path") if body.keep else None,
    }}, upsert=True)
    return {"outcome": result, "fooled": result in FOOLED, "score": await score(db)}


# ---------- Phone link (QR code) ----------

def lan_ip() -> str:
    """The laptop's address on the Wi-Fi/hotspot network, which is what a phone can reach.
    (No packet is sent: connecting a UDP socket only makes the OS pick the outgoing interface.)"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


@router.get("/booth/link")
async def booth_link(port: int = 5173):
    """Public: the address a phone on the same network should open, and a QR code for it."""
    if not settings.BOOTH_MODE:
        raise HTTPException(404, "Booth mode is off.")
    import qrcode
    ip = lan_ip()
    url = f"http://{ip}:{port}/booth"
    img = qrcode.QRCode(box_size=12, border=2, error_correction=qrcode.constants.ERROR_CORRECT_M)
    img.add_data(url)
    img.make(fit=True)
    buf = io.BytesIO()
    img.make_image(fill_color="black", back_color="white").save(buf, format="PNG")
    return {"url": url, "ip": ip, "reachable": not ip.startswith("127."),
            "qr": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()}
