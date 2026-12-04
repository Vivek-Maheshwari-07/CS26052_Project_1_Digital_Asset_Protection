"""Image storage. Local disk for now; keep the interface small so it can move to S3/Cloudinary."""
import hashlib
import hmac
import os
import time
import uuid

from app.config import settings

FORMAT_EXT = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp", "GIF": "gif", "BMP": "bmp", "TIFF": "tiff"}


def upload_dir() -> str:
    path = settings.UPLOAD_DIR or os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
    os.makedirs(path, exist_ok=True)
    return path


def save_image(image_bytes: bytes, image_format: str | None, name: str | None = None, folder: str = "") -> str:
    """Save bytes and return the relative path served under /uploads."""
    ext = FORMAT_EXT.get((image_format or "").upper(), "jpg")
    rel = f"{folder + '/' if folder else ''}{name or uuid.uuid4()}.{ext}"
    full = os.path.join(upload_dir(), rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "wb") as f:
        f.write(image_bytes)
    return rel


def read_image(rel: str) -> bytes | None:
    full = os.path.join(upload_dir(), rel)
    if not os.path.isfile(full):
        return None
    with open(full, "rb") as f:
        return f.read()


def _signature(rel: str, exp: int) -> str:
    key = f"media:{settings.JWT_SECRET}".encode()
    return hmac.new(key, f"{rel}|{exp}".encode(), hashlib.sha256).hexdigest()[:32]


def image_url(rel: str | None, ttl: int | None = None) -> str | None:
    """A signed, expiring link to a stored image. Files are not listed or served without a valid signature."""
    if not rel:
        return None
    exp = int(time.time()) + int(ttl or settings.MEDIA_URL_TTL_SECONDS)
    return f"/uploads/{rel}?exp={exp}&sig={_signature(rel, exp)}"


def verify_signature(rel: str, exp: str | int | None, sig: str | None) -> bool:
    try:
        exp_i = int(exp)
    except (TypeError, ValueError):
        return False
    return exp_i >= time.time() and hmac.compare_digest(str(sig or ""), _signature(rel, exp_i))


def safe_path(rel: str) -> str | None:
    """Absolute path of a stored file, or None when `rel` would leave the upload folder."""
    base = os.path.realpath(upload_dir())
    full = os.path.realpath(os.path.join(base, rel))
    return full if full.startswith(base + os.sep) else None
