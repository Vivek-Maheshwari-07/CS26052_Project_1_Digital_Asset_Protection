"""v2.1 'likely AI-edited copy' grade: a strong lead, never pixel evidence; off unless the configuration turns it on."""
from pathlib import Path

import yaml

from app.gate import classify as cl
from app.gate.settings import GateSettings
from app.gate.verdict import CLAIM_GRADE, build_statement

CONFIGS = Path(cl.__file__).parent
# A re-rendered AI edit: near-perfect geometry and shared fine detail, but pixels too different for Tier 1.
AI_LIKE = dict(credible=True, lead_score=0, lead_margin=0, residual_p90=44.0, flow_median=0.15, edge_corr=0.8,
               residual_median=6.0, changed_frac=0.07, hp_ncc=0.73, tight_frac=0.99)


def _use(monkeypatch, name):
    s = GateSettings(**yaml.safe_load(open(CONFIGS / name, encoding="utf-8")))
    monkeypatch.setattr(cl, "settings", s)
    return s


def test_v21_reports_likely_ai_edit(monkeypatch):
    s = _use(monkeypatch, "config_v2_1.yaml")
    assert s.version == "2.1.0" and s.modes.ai_derivative == "active"
    r = cl.classify_candidate(**AI_LIKE)
    assert r.grade == r.active_grade == "AI_DERIVATIVE"
    assert CLAIM_GRADE["AI_DERIVATIVE"] == "lead"                     # never called pixel evidence
    assert "not called pixel evidence" in build_statement("AI_DERIVATIVE")


def test_v20_is_unchanged(monkeypatch):
    s = _use(monkeypatch, "config_v2.yaml")
    assert s.modes.ai_derivative == "off"
    assert cl.classify_candidate(**AI_LIKE).grade in ("TIER2", "RELATED_DIFFERENT_CAPTURE")


def test_shadow_mode_is_logged_but_not_shown(monkeypatch):
    s = _use(monkeypatch, "config_v2_1.yaml")
    monkeypatch.setattr(s.modes, "ai_derivative", "shadow")
    r = cl.classify_candidate(**AI_LIKE)
    assert r.grade == "AI_DERIVATIVE" and r.active_grade in ("TIER2", "RELATED_DIFFERENT_CAPTURE")


def test_a_different_photo_of_the_scene_is_not_upgraded(monkeypatch):
    _use(monkeypatch, "config_v2_1.yaml")
    # typical same-scene pair: looser geometry, a pixel or more of leftover shift, little shared fine detail
    other = {**AI_LIKE, "flow_median": 2.6, "hp_ncc": 0.18, "tight_frac": 0.87}
    assert cl.classify_candidate(**other).grade in ("TIER2", "RELATED_DIFFERENT_CAPTURE")   # a lead, as before
    # each condition alone is enough to refuse the upgrade
    for k, v in (("flow_median", 0.31), ("hp_ncc", 0.39), ("tight_frac", 0.96)):
        assert cl.classify_candidate(**{**AI_LIKE, k: v}).grade != "AI_DERIVATIVE"


def test_pixel_evidence_still_wins(monkeypatch):
    _use(monkeypatch, "config_v2_1.yaml")
    exact = {**AI_LIKE, "residual_p90": 7.0, "residual_median": 2.0, "changed_frac": 0.0, "flow_median": 0.03}
    assert cl.classify_candidate(**exact).grade == "TIER1"
