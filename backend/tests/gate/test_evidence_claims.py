"""Visible proof (user rule 9 Nov 2026): every claimed candidate gets its own evidence images, not only the strongest."""
from app.gate.pipeline import claimed_evidence_targets
from app.gate.settings import settings
from app.gate.verdict import Verdict


class _C:
    def __init__(self, work_id):
        self.work_id = work_id


def _p(rank, claim=True, best=True, tag=None):
    return {"claim": object() if claim else None,
            "best": ((rank, 10.0), tag, f"verify-{tag}", f"dense-{tag}") if best else None}


def test_other_claimed_candidates_get_evidence_strongest_first():
    cands = [_C("a"), _C("b"), _C("c"), _C("d")]
    proc = [_p(3, tag="a"), _p(1, tag="b"), _p(2, tag="c"), _p(1, claim=False, tag="d")]
    got = claimed_evidence_targets(cands, proc, "a", limit=3)
    assert [g[1] for g in got] == ["c", "b"]                     # "a" already has its images, "d" made no claim
    assert got[0][2:] == ("verify-c", "dense-c") or got[0][2] == "verify-c"
    assert [g[1] for g in claimed_evidence_targets(cands, proc, "a", limit=2)] == ["c"]


def test_limit_one_keeps_the_v130_behaviour_and_unverified_candidates_are_skipped():
    cands = [_C("a"), _C("b")]
    proc = [_p(3, tag="a"), _p(2, tag="b")]
    assert claimed_evidence_targets(cands, proc, "a", limit=1) == []
    assert claimed_evidence_targets(cands, [_p(3, tag="a"), _p(2, best=False, tag="b")], "a", limit=3) == []
    assert settings.evidence_max_claims == 1                      # the frozen config keeps one set of images


def test_verdict_carries_the_images_of_every_claim_and_stays_backward_compatible():
    v = Verdict(check_id="x", claims=[], candidates=[], metrics={}, shadow={}, origin={}, evidence_paths={}, timings={},
                pipeline_version="t", config_hash="h", config_snapshot="{}")
    assert v.evidence_by_work == {}
    v2 = Verdict(check_id="x", claims=[], candidates=[], metrics={}, shadow={}, origin={}, evidence_paths={"overlay": "e/x/o.png"},
                 evidence_by_work={"w1": {"overlay": "e/x/o.png"}, "w2": {"overlay": "e/x-2/o.png"}}, timings={},
                 pipeline_version="t", config_hash="h", config_snapshot="{}")
    assert set(v2.evidence_by_work) == {"w1", "w2"}
