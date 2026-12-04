"""A small in-memory sliding-window rate limiter.

Single process only: counts live in this process, so with several workers each has its own budget and a restart
resets them. That is enough to stop accidental floods and cheap abuse of the expensive endpoints (model inference,
email sending); a deployment behind several workers should move the counters to a shared store.

Keys are the client address as seen by the server (`request.client.host`). Behind a reverse proxy configure the proxy
headers at the ASGI server (`--proxy-headers`) so that this is the real client address; X-Forwarded-For is not trusted here.
"""
import time
from collections import defaultdict, deque

from fastapi import Depends, HTTPException, Request

from app.config import settings

_hits: dict = defaultdict(deque)
_MAX_KEYS = 20000


def reset() -> None:
    """Forget every count (used by tests)."""
    _hits.clear()


def _check(key: tuple, limit: int, window: int) -> None:
    now = time.monotonic()
    q = _hits[key]
    while q and now - q[0] > window:
        q.popleft()
    if len(q) >= limit:
        retry = int(window - (now - q[0])) + 1
        raise HTTPException(429, f"Too many requests. Try again in {retry} seconds.", headers={"Retry-After": str(retry)})
    q.append(now)
    if len(_hits) > _MAX_KEYS:  # keep memory bounded: drop keys whose window has passed
        for k in [k for k, v in _hits.items() if not v or now - v[-1] > 3600]:
            _hits.pop(k, None)


def limit_ip(name: str, limit: int, window: int):
    """Dependency: at most `limit` requests per `window` seconds from one client address."""
    async def dependency(request: Request):
        if not settings.RATE_LIMIT_ENABLED:
            return
        ip = request.client.host if request.client else "unknown"
        _check((name, "ip", ip), limit, window)
    return dependency


def limit_user(name: str, limit: int, window: int):
    """Dependency: at most `limit` requests per `window` seconds for one signed-in user (401 first if not signed in)."""
    from app.api.auth import get_current_user  # imported here: auth imports this module

    async def dependency(current_user=Depends(get_current_user)):
        if not settings.RATE_LIMIT_ENABLED:
            return
        _check((name, "user", str(current_user["_id"])), limit, window)
    return dependency
