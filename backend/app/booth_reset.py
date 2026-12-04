"""Delete every booth guest and everything they uploaded. Run it at the end of each booth day:

    python -m app.booth_reset

Removes guest accounts, their checks, the suspect images they uploaded and the evidence images
generated for those checks. Registered works (the booth gallery included) are never touched.
"""
import asyncio
import shutil
from pathlib import Path

from app import storage
from app.gate.evidence import evidence_root


def _unlink(image_path) -> bool:
    path = Path(storage.upload_dir()) / image_path if image_path else None
    if path and path.is_file():
        path.unlink()
        return True
    return False


async def reset(db, scoreboard: bool = False) -> dict:
    """The scoreboard rows (`booth_attempts`) stay, so the tally runs across days, and so do the
    images of visitors who agreed to let us keep theirs. `scoreboard=True` (`--scoreboard`) clears
    those too."""
    guests = [str(u["_id"]) async for u in db.users.find({"is_guest": True}, {"_id": 1})]
    kept = {a["check_id"] async for a in db.booth_attempts.find({"keep": True}, {"check_id": 1})}
    files = 0
    async for check in db.checks.find({"user_id": {"$in": guests}}, {"id": 1, "image_path": 1}):
        if check["id"] not in kept:
            files += _unlink(check.get("image_path"))
        shutil.rmtree(evidence_root() / check["id"], ignore_errors=True)
    checks = (await db.checks.delete_many({"user_id": {"$in": guests}})).deleted_count
    users = (await db.users.delete_many({"is_guest": True})).deleted_count
    if scoreboard:
        async for a in db.booth_attempts.find({"keep": True}, {"image_path": 1}):
            files += _unlink(a.get("image_path"))
        await db.booth_attempts.delete_many({})
        kept = set()
    return {"guests": users, "checks": checks, "images": files, "kept": len(kept)}


if __name__ == "__main__":
    import sys
    from app.db import db as _db
    print("Booth reset:", asyncio.run(reset(_db, scoreboard="--scoreboard" in sys.argv)))
