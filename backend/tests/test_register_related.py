"""Registration refuses an image that aligns onto ANOTHER creator's work, even when it is too changed for
pixel evidence (an AI-edited or retouched copy). The caller's own related works only produce a notice."""
import asyncio
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.api import register
from app.config import settings


@pytest.fixture(autouse=True)
def gate_on(monkeypatch):
    # conftest turns the gate off for every test; this check is only reached with it on.
    monkeypatch.setattr(settings, "GATE_ENABLED", True)


class FakeWorks:
    def __init__(self, docs):
        self.docs = {d["id"]: d for d in docs}

    async def find_one(self, query, projection=None):
        return self.docs.get(query["id"])


def run(grade, owner_id, caller_id="me"):
    db = SimpleNamespace(works=FakeWorks([{"id": "w1", "user_id": owner_id, "title": "Fort photo"}]))
    verdict = SimpleNamespace(claims=[SimpleNamespace(candidate_work_id="w1", classification=grade)])

    async def fake_gate(*a, **k):
        return verdict

    original = register.run_gate
    register.run_gate = fake_gate
    try:
        return asyncio.run(register.gate_registration_check(db, b"img", caller_id, allow_similar_own=False))
    finally:
        register.run_gate = original


@pytest.mark.parametrize("grade", ["TIER1", "TIER2", "RELATED_DIFFERENT_CAPTURE"])
def test_related_to_another_creator_is_refused(grade):
    with pytest.raises(HTTPException) as e:
        run(grade, owner_id="someone-else")
    assert e.value.status_code == 409
    assert e.value.detail["is_own"] is False and e.value.detail["can_override"] is False


def test_weak_similarity_to_another_creator_is_allowed():
    assert run("TIER3", owner_id="someone-else") == []


def test_related_to_own_work_only_warns():
    notices = run("RELATED_DIFFERENT_CAPTURE", owner_id="me")
    assert notices and "your registered work" in notices[0]
