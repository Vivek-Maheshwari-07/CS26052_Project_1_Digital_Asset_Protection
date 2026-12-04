"""Day 3 security batch: registration race, what a duplicate refusal reveals, and rate limits."""
import asyncio

import httpx
import pytest
from httpx import ASGITransport

import app.api.register as register_module
import app.registry.chain as chain_module
from app import ratelimit
from app.config import settings
from app.main import app
from tests.test_api import generate_sample_image, register


@pytest.fixture
def fresh_locks(monkeypatch):
    """asyncio locks bind to the event loop they first wait on; each test here runs its own loop."""
    monkeypatch.setattr(register_module, "_register_lock", asyncio.Lock())
    monkeypatch.setattr(chain_module, "_append_lock", asyncio.Lock())
    monkeypatch.setattr(register_module, "_inflight", set())


def _concurrent_registrations(requests):
    """Send several registrations at the same moment; returns the responses in order."""
    async def go():
        async with httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            async def post(headers, title, image):
                return await c.post("/api/works/register", data={"owner_name": "Owner", "title": title},
                                    files={"image": ("a.jpg", image, "image/jpeg")}, headers=headers)
            return await asyncio.gather(*(post(h, t, i) for h, t, i in requests))
    return asyncio.run(go())


# ---------------------------------------------------------------- the race

def test_double_click_registers_the_work_once(client, signup, fresh_locks):
    headers = signup()
    image = generate_sample_image()
    r1, r2 = _concurrent_registrations([(headers, "first", image), (headers, "second", image)])
    assert sorted([r1.status_code, r2.status_code]) == [200, 409]
    assert len(client.get("/api/works", headers=headers).json()) == 1


def test_two_creators_registering_the_same_image_only_one_wins(client, signup, fresh_locks):
    alice = signup()
    bob = signup(username="bob", email="bob@example.com")
    image = generate_sample_image()
    r1, r2 = _concurrent_registrations([(alice, "alice", image), (bob, "bob", image)])
    assert sorted([r1.status_code, r2.status_code]) == [200, 409]
    loser = r1 if r1.status_code == 409 else r2
    detail = loser.json()["detail"]
    assert detail["is_own"] is False and detail["can_override"] is False
    total = len(client.get("/api/works", headers=alice).json()) + len(client.get("/api/works", headers=bob).json())
    assert total == 1


def test_identical_upload_in_progress_is_refused_immediately(client, signup, fresh_locks):
    import hashlib
    headers = signup()
    image = generate_sample_image()
    me = client.get("/api/auth/me", headers=headers).json()
    # Pretend the same user is already registering this exact file.
    register_module._inflight.add((_user_object_id(client, headers, me), hashlib.sha256(image).hexdigest()))
    r = register(client, headers, image=image)
    assert r.status_code == 409
    assert "already being registered" in r.json()["detail"]["message"]


def _user_object_id(client, headers, me):
    """The id the server uses internally (Mongo _id as a string) is the one in the signed token."""
    import jwt
    token = headers["Authorization"].split(" ", 1)[1]
    return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])["sub"]


# ---------------------------------------------------------------- what a refusal reveals

def test_refusal_for_another_creators_work_identifies_nothing(client, signup):
    alice = signup()
    bob = signup(username="bob", email="bob@example.com")
    assert register(client, alice, title="Alice private title").status_code == 200
    r = register(client, bob, title="mine")
    assert r.status_code == 409
    detail = r.json()["detail"]
    assert set(detail["match"]) == {"confidence"}  # no id, title, owner, date or image
    text = r.text
    assert "Alice" not in text and "Test Owner" not in text and "private title" not in text


def test_refusal_for_your_own_work_still_shows_details(client, signup):
    alice = signup()
    assert register(client, alice, title="Mine first").status_code == 200
    r = register(client, alice, title="Mine again")
    match = r.json()["detail"]["match"]
    assert r.status_code == 409 and match["title"] == "Mine first" and match["id"] and match["image_url"]


# ---------------------------------------------------------------- rate limits

@pytest.fixture
def limits_on(monkeypatch):
    monkeypatch.setattr(settings, "RATE_LIMIT_ENABLED", True)
    ratelimit.reset()
    yield
    ratelimit.reset()


def test_login_is_limited_per_client(client, override_db, limits_on):
    codes = [client.post("/api/auth/login", data={"username": "nobody", "password": "x"}).status_code for _ in range(22)]
    assert codes[:20] == [401] * 20
    assert codes[20] == 429
    blocked = client.post("/api/auth/login", data={"username": "nobody", "password": "x"})
    assert blocked.status_code == 429 and int(blocked.headers["Retry-After"]) > 0


def test_checks_are_limited_per_user_and_users_do_not_share_a_budget(client, signup, limits_on):
    alice = signup()
    bob = signup(username="bob", email="bob@example.com")
    junk = {"image": ("x.txt", b"not an image", "text/plain")}
    codes = [client.post("/api/works/check", files=junk, headers=alice).status_code for _ in range(21)]
    assert codes[:20] == [400] * 20 and codes[20] == 429
    assert client.post("/api/works/check", files=junk, headers=bob).status_code == 400  # Bob still has his own budget


def test_unauthenticated_requests_get_401_not_429(client, override_db, limits_on):
    junk = {"image": ("x.txt", b"x", "text/plain")}
    assert all(client.post("/api/works/check", files=junk).status_code == 401 for _ in range(25))


def test_mark_chat_is_limited(client, limits_on):
    codes = [client.post("/api/mark/chat", json={"message": "explode pixels"}).status_code for _ in range(31)]
    assert codes[:30] == [200] * 30 and codes[30] == 429


def test_window_expires(monkeypatch, limits_on):
    clock = {"t": 1000.0}
    monkeypatch.setattr(ratelimit.time, "monotonic", lambda: clock["t"])
    for _ in range(3):
        ratelimit._check(("t", "ip", "1.2.3.4"), 3, 60)
    with pytest.raises(Exception) as err:
        ratelimit._check(("t", "ip", "1.2.3.4"), 3, 60)
    assert getattr(err.value, "status_code", None) == 429
    clock["t"] += 61
    ratelimit._check(("t", "ip", "1.2.3.4"), 3, 60)  # allowed again
