"""Create the booth gallery from a folder of images:

    python -m app.booth_setup path/to/folder [--owner "Artist name"]

Creates the account named in BOOTH_GALLERY_USERNAME if it doesn't exist (it has no password, so nobody
can log into it) and registers every image in the folder through the running backend
(BOOTH_API, default http://localhost:8000), exactly as a normal registration would. The work title is
the file name. Start the backend first; it needs a few seconds per image.
"""
import asyncio
import os
import sys
from pathlib import Path

import httpx

from app.api.auth import create_access_token, utcnow
from app.config import settings
from app.db import db

IMAGE_TYPES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}


async def ensure_gallery_user(database) -> dict:
    name = settings.BOOTH_GALLERY_USERNAME.strip().lower()
    if not name:
        raise SystemExit("Set BOOTH_GALLERY_USERNAME in backend/.env first (for example: booth).")
    user = await database.users.find_one({"username": name})
    if user is None:
        user = {"username": name, "full_name": "Booth gallery", "hashed_password": "", "created_at": utcnow(), "failed_logins": 0}
        user["_id"] = (await database.users.insert_one(user)).inserted_id
        print(f"Created gallery account '{name}'.")
    return user


async def main(folder: Path, owner: str) -> None:
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in IMAGE_TYPES)
    if not files:
        raise SystemExit(f"No .jpg/.png/.webp images in {folder}")
    user = await ensure_gallery_user(db)
    headers = {"Authorization": f"Bearer {create_access_token(str(user['_id']))}"}
    base = os.environ.get("BOOTH_API", "http://localhost:8000")
    async with httpx.AsyncClient(base_url=base, headers=headers, timeout=180) as client:
        for path in files:
            r = await client.post("/api/works/register",
                                  files={"image": (path.name, path.read_bytes(), IMAGE_TYPES[path.suffix.lower()])},
                                  data={"owner_name": owner, "title": path.stem.replace("_", " ").replace("-", " ").strip().title()})
            print(("ok     " if r.status_code == 200 else f"FAILED {r.status_code} ") + path.name,
                  "" if r.status_code == 200 else r.text[:160])


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    owner = sys.argv[sys.argv.index("--owner") + 1] if "--owner" in sys.argv else "Provenance team"
    if "--owner" in sys.argv:
        args = [a for a in args if a != owner]
    if len(args) != 1:
        raise SystemExit(__doc__)
    asyncio.run(main(Path(args[0]), owner))
