import os
import sys
from contextlib import asynccontextmanager
import asyncio
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.db import db
from app import storage

from app.api.register import router as register_router
from app.api.check import router as check_router
from app.api.public import router as public_router
from app.api.jobs import router as jobs_router
from app.api.discover import router as discover_router, showcase_dir
from app.api.auth import router as auth_router, ensure_auth_indexes
from app.api.booth import router as booth_router, gallery_owner
from app.api.reviews import router as reviews_router
from app.api.mark import router as mark_router
from app.certificate.generate import router as certificate_router
from app.gate.features import ensure_gate_indexes
from app.registry.index import index
from app.registry.anchor import anchor_missing

logger = logging.getLogger("uvicorn.error")


def _warm_models():
    """Load CLIP and DINOv2 once at startup so the first live pipeline run is not a 30 s cold start."""
    from app.fingerprint.embedding import get_model
    from app.gate.retrieve import get_clip_model, get_dino_model
    try:
        get_model()
        get_clip_model()
        get_dino_model()
        logger.info("Embedding models warmed up.")
    except Exception as exc:  # warm-up is best effort
        logger.warning("Model warm-up skipped: %s", exc)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await ensure_auth_indexes(db)
    await db.jobs.create_index("id", unique=True)
    await db.jobs.create_index("created_at", expireAfterSeconds=3600)   # finished jobs are kept for an hour
    await db.works.create_index("user_id")
    await db.works.create_index("id", unique=True)
    await db.checks.create_index([("user_id", 1), ("created_at", -1)])
    await ensure_gate_indexes(db)
    await index.sync(db)
    logger.info("Similarity index loaded with %d works.", len(index))
    anchor_task = asyncio.create_task(anchor_missing(db))
    if "pytest" not in sys.modules and os.environ.get("WARMUP_MODELS", "1") != "0":
        asyncio.get_running_loop().run_in_executor(None, _warm_models)
        from app.api.mark import warm_up as _mark_warm
        asyncio.create_task(_mark_warm())
    if not settings.email_enabled:
        logger.warning("SMTP is not configured: OTP codes will be printed to this console.")
    if settings.JWT_SECRET.startswith("change-me"):
        logger.warning("JWT_SECRET is the default value. Set it in backend/.env.")
    if settings.BOOTH_MODE and await gallery_owner(db) is None:
        logger.warning("BOOTH_MODE is on but BOOTH_GALLERY_USERNAME (%r) is not an existing account: "
                       "visitors can't start sessions until it is.", settings.BOOTH_GALLERY_USERNAME)
    yield
    anchor_task.cancel()


app = FastAPI(title="Digital Asset Provenance", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN],
    # Vite moves to 5174, 5175, ... when 5173 is busy; accept any local dev port.
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    return response


@app.get("/uploads/{rel:path}")
async def serve_upload(rel: str, exp: str = "", sig: str = ""):
    """Uploaded works, suspects and evidence images are private: a valid, unexpired signature from the API is required."""
    if not storage.verify_signature(rel, exp, sig):
        raise HTTPException(403, "This link is invalid or has expired.")
    full = storage.safe_path(rel)
    if not full or not os.path.isfile(full):
        raise HTTPException(404, "Not found.")
    return FileResponse(full, headers={"Cache-Control": "private, max-age=300", "X-Content-Type-Options": "nosniff"})

# Sample works shown in the Discover feed (only mounted when the folder exists)
if os.path.isdir(showcase_dir()):
    app.mount("/showcase", StaticFiles(directory=showcase_dir()), name="showcase")

# Include Routers
app.include_router(auth_router, prefix="/api/auth")
app.include_router(register_router, prefix="/api/works")
app.include_router(check_router, prefix="/api")
app.include_router(certificate_router, prefix="/api/works")
app.include_router(public_router, prefix="/api")
app.include_router(jobs_router, prefix="/api")
app.include_router(discover_router, prefix="/api")
app.include_router(booth_router, prefix="/api")
app.include_router(reviews_router, prefix="/api")
app.include_router(mark_router, prefix="/api/mark")

@app.get("/")
async def root():
    """Friendly answer for hosts that probe the root address (Hugging Face Spaces)."""
    return {"service": "Digital Asset Provenance API", "health": "/health", "docs": "/docs"}

@app.get("/health")
async def health_check():
    return {"status": "ok"}
