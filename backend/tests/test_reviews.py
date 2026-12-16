"""End to end: a likely AI-edited copy of Alice's work uploaded by Bob is held, Alice sees it and decides, Bob only ever sees
the status. Nothing reaches the registry before approval; a rejected upload's file is deleted."""
import os
from types import SimpleNamespace

import pytest

from app import storage
from app.api import register as register_module
from app.config import settings
from tests.test_api import generate_sample_image, register


@pytest.fixture
def two_users(client, signup):
    alice = signup()
    bob = signup(username="bob", email="bob@example.com")
    assert register(client, alice, title="Alice's original").status_code == 200
    return alice, bob


@pytest.fixture
def gate_matches_alices_work(monkeypatch, client, two_users):
    """With the gate on, any upload 'lines up' with Alice's work as a likely AI-edited copy."""
    alice, _ = two_users
    alice_work_id = client.get("/api/works", headers=alice).json()[0]["id"]
    monkeypatch.setattr(settings, "GATE_ENABLED", True)
    sent = []

    async def fake_gate(*a, **k):
        return SimpleNamespace(claims=[SimpleNamespace(candidate_work_id=alice_work_id, classification="AI_DERIVATIVE",
                                                       statement="looks like an AI-edited copy")])

    async def fake_mail(to, name):
        sent.append(to)

    monkeypatch.setattr(register_module, "run_gate", fake_gate)
    import app.api.reviews as reviews_module
    monkeypatch.setattr(reviews_module, "send_review_email", fake_mail)
    monkeypatch.setattr(register_module, "compute_for_registration", lambda *a, **k: None)
    return alice_work_id, sent


def _bob_uploads(client, bob):
    return register(client, bob, title="Bob's version", image=generate_sample_image(variant=1))


def test_held_then_approved(client, two_users, gate_matches_alices_work):
    alice, bob = two_users
    alice_work_id, sent = gate_matches_alices_work
    r = _bob_uploads(client, bob)
    assert r.status_code == 409 and r.json()["detail"]["pending_review"] is True
    review_id = r.json()["detail"]["review_id"]
    assert client.get("/api/works", headers=bob).json() == []          # nothing registered yet
    assert sent == ["alice@example.com"]                               # the owner was told

    out = client.get("/api/reviews/outgoing", headers=bob).json()
    assert out[0]["status"] == "pending" and "owner" not in str(out[0]).lower()   # Bob never learns who the owner is
    inc = client.get("/api/reviews/incoming", headers=alice).json()
    assert inc[0]["id"] == review_id and inc[0]["your_work"]["id"] == alice_work_id and inc[0]["upload_url"]

    assert client.post(f"/api/reviews/{review_id}/approve", headers=bob).status_code == 404   # only the owner decides
    r = client.post(f"/api/reviews/{review_id}/approve", headers=alice)
    assert r.status_code == 200, r.text
    bobs = client.get("/api/works", headers=bob).json()
    assert len(bobs) == 1 and bobs[0]["id"] == r.json()["work_id"] and bobs[0]["title"] == "Bob's version"
    assert client.get("/api/reviews/outgoing", headers=bob).json()[0]["status"] == "approved"
    assert client.post(f"/api/reviews/{review_id}/approve", headers=alice).status_code == 409  # decided once


def test_resubmitting_while_pending_reuses_the_review(client, two_users, gate_matches_alices_work):
    _, bob = two_users
    first = _bob_uploads(client, bob).json()["detail"]["review_id"]
    assert _bob_uploads(client, bob).json()["detail"]["review_id"] == first


def test_rejected_upload_is_deleted_and_never_registered(client, two_users, gate_matches_alices_work):
    alice, bob = two_users
    review_id = _bob_uploads(client, bob).json()["detail"]["review_id"]
    held = [f for _, _, fs in os.walk(os.path.join(storage.upload_dir(), "held")) for f in fs]
    assert len(held) == 1
    assert client.post(f"/api/reviews/{review_id}/reject", headers=alice).json()["status"] == "rejected"
    assert [f for _, _, fs in os.walk(os.path.join(storage.upload_dir(), "held")) for f in fs] == []
    assert client.get("/api/works", headers=bob).json() == []
    assert client.get("/api/reviews/outgoing", headers=bob).json()[0]["status"] == "rejected"


def test_reviews_need_login(client, override_db):
    assert client.get("/api/reviews/incoming").status_code == 401


def _set_mode(client, headers, work_id, mode):
    return client.patch(f"/api/works/{work_id}/derivatives", json={"derivatives": mode}, headers=headers)


def test_allow_registers_at_once_and_credits_the_original(client, two_users, gate_matches_alices_work):
    alice, bob = two_users
    alice_work_id, sent = gate_matches_alices_work
    assert _set_mode(client, alice, alice_work_id, "allow").status_code == 200
    r = _bob_uploads(client, bob)
    assert r.status_code == 200, r.text                                  # no waiting
    body = r.json()
    assert body["derived_from"][0]["work_id"] == alice_work_id and "credited" in body["gate_notices"][0]
    assert client.get("/api/reviews/incoming", headers=alice).json() == []          # nothing to decide
    notes = client.get("/api/reviews/notices", headers=alice).json()
    assert notes and notes[0]["new_title"] == "Bob's version"                       # but the owner is told
    pub = client.get(f"/api/public/works/{body['id']}").json()
    assert pub["derived_from"][0]["work_id"] == alice_work_id                        # credited in public


def test_deny_refuses_without_asking(client, two_users, gate_matches_alices_work):
    alice, bob = two_users
    alice_work_id, _ = gate_matches_alices_work
    assert _set_mode(client, alice, alice_work_id, "deny").status_code == 200
    r = _bob_uploads(client, bob)
    assert r.status_code == 409 and r.json()["detail"]["derivatives"] == "deny"
    assert client.get("/api/reviews/incoming", headers=alice).json() == []
    assert client.get("/api/works", headers=bob).json() == []


def test_only_the_owner_can_change_the_setting(client, two_users, gate_matches_alices_work):
    alice, bob = two_users
    alice_work_id, _ = gate_matches_alices_work
    assert _set_mode(client, bob, alice_work_id, "allow").status_code == 404
    assert _set_mode(client, alice, alice_work_id, "everyone").status_code == 400
    assert client.get("/api/works", headers=alice).json()[0]["derivatives"] == "ask"   # default


def test_choice_at_registration_is_stored(client, signup):
    h = signup(username="carol", email="carol@example.com")
    r = register(client, h, title="Open piece", derivatives="allow")
    assert r.status_code == 200 and r.json()["derivatives"] == "allow"
    assert register(client, h, title="Bad", image=generate_sample_image(variant=1), derivatives="maybe").status_code == 400
