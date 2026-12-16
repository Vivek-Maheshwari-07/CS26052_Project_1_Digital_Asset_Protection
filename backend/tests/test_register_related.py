"""Registration HOLDS an image that aligns onto ANOTHER creator's work without pixel evidence (a likely AI-edited or retouched
copy, or a second photo of the same scene) for that owner's review; pixel evidence (Tier 1) is still refused outright, and the
caller's own related works only produce a notice. A work the owner already approved is not held again."""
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


def run(grade, owner_id, caller_id="me", approved=frozenset()):
    db = SimpleNamespace(works=FakeWorks([{"id": "w1", "user_id": owner_id, "title": "Fort photo"}]))
    verdict = SimpleNamespace(claims=[SimpleNamespace(candidate_work_id="w1", classification=grade, statement="s")])

    async def fake_gate(*a, **k):
        return verdict

    original = register.run_gate
    register.run_gate = fake_gate
    try:
        return asyncio.run(register.gate_registration_check(db, b"img", caller_id, allow_similar_own=False, approved_work_ids=approved))
    finally:
        register.run_gate = original


def test_pixel_evidence_on_another_creators_work_is_refused():
    with pytest.raises(HTTPException) as e:
        run("TIER1", owner_id="someone-else")
    assert e.value.status_code == 409 and e.value.detail["is_own"] is False


@pytest.mark.parametrize("grade", ["AI_DERIVATIVE", "TIER2", "RELATED_DIFFERENT_CAPTURE"])
def test_related_to_another_creator_is_held_for_review(grade):
    with pytest.raises(register.HoldForReview) as e:
        run(grade, owner_id="someone-else")
    assert e.value.work["id"] == "w1" and e.value.classification == grade


def test_owner_approved_work_is_not_held_again():
    notices = run("AI_DERIVATIVE", owner_id="someone-else", approved=frozenset({"w1"}))
    assert len(notices) == 1 and "derived from" in notices[0]   # registered, crediting the original


def run_natural(natural_grade, owner_id="someone-else", **metrics):
    """The claim is the merged active label (RELATED, because Tier 2 is a shadow tier); `candidates` carry the natural grade."""
    db = SimpleNamespace(works=FakeWorks([{"id": "w1", "user_id": owner_id, "title": "Fort photo"}]))
    verdict = SimpleNamespace(
        claims=[SimpleNamespace(candidate_work_id="w1", classification="RELATED_DIFFERENT_CAPTURE")],
        candidates=[SimpleNamespace(work_id="w1", classification=natural_grade, metrics=metrics)])

    async def fake_gate(*a, **k):
        return verdict

    original = register.run_gate
    register.run_gate = fake_gate
    try:
        return asyncio.run(register.gate_registration_check(db, b"img", "me", allow_similar_own=False))
    finally:
        register.run_gate = original


def test_a_tier2_edit_of_another_creators_work_is_held_for_the_owner():
    # main refused these outright; with the derivative permission the owner decides (default "ask"), never silently registered
    with pytest.raises(register.HoldForReview):
        run_natural("TIER2")


def test_a_likely_edited_copy_is_held_for_the_owner():
    with pytest.raises(register.HoldForReview):
        run_natural("AI_DERIVATIVE")


def test_a_different_photo_of_a_similar_scene_is_not_refused():
    """Audit: lookalike product shots grade RELATED_DIFFERENT_CAPTURE (shift 13-45 px) and were wrongly refused as edited copies."""
    assert run_natural("RELATED_DIFFERENT_CAPTURE", flow_median_px=44.6, edge_corr_fine=0.17) == []


def test_aligned_but_too_blank_to_compare_is_held_for_the_owner():
    with pytest.raises(register.HoldForReview):
        run_natural("RELATED_DIFFERENT_CAPTURE", low_information=True)


def test_perceptual_hash_alone_is_not_a_duplicate(monkeypatch):
    """Audit: two different jersey photos on the same backdrop had pHash 0.94 and embedding 0.76."""
    from app.registry import index as idx

    def hits(emb, ph):
        monkeypatch.setattr(idx.index, "search", lambda *a, **k: [{"embedding_score": emb, "phash_score": ph, "work_id": "w", "user_id": "u"}])

        async def noop(_db):
            return None
        monkeypatch.setattr(idx.index, "sync", noop)
        return asyncio.run(register.find_duplicate(None, {"embedding": [0.0], "phash": "0"}))

    assert hits(0.76, 0.94) is None            # lookalike: pHash only
    assert hits(0.85, 0.94) is not None        # pHash and a real embedding agreement
    assert hits(0.96, 0.50) is not None        # embedding alone still counts


def test_weak_similarity_to_another_creator_is_allowed():
    assert run("TIER3", owner_id="someone-else") == []


def test_related_to_own_work_only_warns():
    notices = run("RELATED_DIFFERENT_CAPTURE", owner_id="me")
    assert notices and "your registered work" in notices[0]
