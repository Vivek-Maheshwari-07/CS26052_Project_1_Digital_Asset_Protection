"""A work the gate made a claim about must be in the check's result list (collage tiles are found by the gate, not by the whole-image search)."""
import asyncio

from app.api.check import _with_claimed_works


def row(wid, verdict="no_match"):
    return {"work_id": wid, "title": wid, "verdict": verdict}


def work(wid):
    return {"id": wid, "title": wid, "owner_name": "o", "created_at": __import__("datetime").datetime(2026, 1, 1),
            "image_path": None, "phash": "0" * 16, "entry_hash": "h"}


class FakeWorks:
    def __init__(self, docs):
        self.docs = docs

    async def find_one(self, q, projection=None):
        return self.docs.get(q["id"])


class FakeDb:
    def __init__(self, docs=()):
        self.works = FakeWorks({d["id"]: d for d in docs})


def run(results, claims, hits, works, db=None):
    gate = {"claims": [{"classification": c, "candidate_work_id": w} for w, c in claims]}
    return asyncio.run(_with_claimed_works(db or FakeDb(), results, gate, hits, works, True))


HIT = {"phash_score": 0.4, "embedding_score": 0.5}


def test_claimed_work_missing_from_results_is_added_with_its_real_scores():
    out = run([row("a")], [("b", "RELATED_DIFFERENT_CAPTURE")], [{"work_id": "b", **HIT}], {"b": work("b")})
    assert [r["work_id"] for r in out] == ["b", "a"]
    assert out[0]["phash_score"] == 0.4 and out[0]["embedding_score"] == 0.5


def test_every_claim_is_kept_strongest_first():
    works = {"b": work("b"), "c": work("c")}
    hits = [{"work_id": "b", **HIT}, {"work_id": "c", **HIT}]
    out = run([row("a")], [("b", "RELATED_DIFFERENT_CAPTURE"), ("c", "TIER1")], hits, works)
    assert [r["work_id"] for r in out] == ["c", "b", "a"]


def test_no_claims_leaves_results_untouched():
    results = [row("a"), row("b")]
    assert run(results, [], [], {}) == [row("a"), row("b")]


def test_claimed_work_outside_the_search_hits_is_loaded_from_the_database():
    out = run([row("a")], [("z", "TIER2")], [], {}, FakeDb([work("z")]))
    assert out[0]["work_id"] == "z"


def test_claimed_work_already_listed_is_not_duplicated():
    out = run([row("a"), row("b")], [("b", "TIER1")], [], {})
    assert [r["work_id"] for r in out] == ["b", "a"]
