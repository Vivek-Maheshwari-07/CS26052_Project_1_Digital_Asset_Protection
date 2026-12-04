"""Tier 1 candidate rule (v2-dev, flaw F1): same-scene photographs must not reach Tier 1, v1.3.0 must stay unchanged."""
import os
from pathlib import Path

from app.gate import settings as gate_settings
from app.gate.classify import classify_candidate
from app.gate.settings import settings

V2_CONFIG = Path(gate_settings.__file__).parent / "config_v2dev.yaml"


def _flat(edge, hp=None, flow=0.2):
    # flat art / transparency: aligned, small residual, no pixel-correlation measure
    return classify_candidate(True, 0, 0, 10.0, flow, edge, residual_median=1.0, changed_frac=0.01, hp_ncc=hp)


def test_frozen_config_is_unchanged_by_the_new_option():
    # the hash that every v1.3.0 result was recorded under (gate config 59d26cfa7b1c)
    assert settings.version == "1.3.0"
    assert gate_settings.config_hash.startswith("59d26cfa7b1c")
    assert settings.tier1_flat_edge_corr_min is None


def test_flat_art_rule_is_off_by_default():
    assert _flat(edge=0.80).grade == "TIER1"


def test_flat_art_needs_edge_agreement_when_configured(monkeypatch):
    monkeypatch.setattr(settings, "tier1_flat_edge_corr_min", 0.95)
    assert _flat(edge=0.80).grade != "TIER1"      # an icon matching a sibling icon
    assert _flat(edge=0.97).grade == "TIER1"      # a real copy of the icon
    # where a pixel-correlation measure exists the condition does not apply
    assert _flat(edge=0.80, hp=0.9).grade == "TIER1"


def test_stricter_flow_and_route_b_correlation_demote_a_different_shot(monkeypatch):
    # a different photograph of the same scene: aligned by geometry, but moving about a pixel and only moderately correlated
    args = {"residual_median": 1.0, "changed_frac": 0.01, "hp_ncc": 0.5}
    assert classify_candidate(True, 0, 0, 10.0, 0.9, 0.9, **args).grade == "TIER1"   # v1.3.0 lets it through
    monkeypatch.setattr(settings, "tier1_flow_median_max_px", 0.35)
    monkeypatch.setattr(settings, "tier1b_hp_ncc_min", 0.9)
    assert classify_candidate(True, 0, 0, 10.0, 0.9, 0.9, **args).grade != "TIER1"
    # a real copy: sub-pixel motion, near-perfect fine-detail correlation
    assert classify_candidate(True, 0, 0, 5.0, 0.04, 0.99, residual_median=1.0, changed_frac=0.0, hp_ncc=0.98).grade == "TIER1"


def test_candidate_config_differs_from_the_frozen_one_only_where_intended(monkeypatch):
    frozen = gate_settings.load_settings()[0]
    monkeypatch.setenv("GATE_CONFIG", str(V2_CONFIG))
    cand, cand_hash, _ = gate_settings.load_settings()
    monkeypatch.delenv("GATE_CONFIG")
    assert cand.version.startswith("2.0.0-dev") and cand_hash != gate_settings.config_hash
    changed = {k for k in frozen.model_dump() if frozen.model_dump()[k] != cand.model_dump()[k]}
    # (the tile limits in the candidate file equal the code defaults, so only the switch itself counts as a difference)
    assert changed == {"version", "tier1_flow_median_max_px", "tier1b_hp_ncc_min", "tier1_flat_edge_corr_min", "query_tiles",
                       "query_tile_scales", "query_tile_max", "evidence_max_claims"}
    assert cand.evidence_max_claims == 3 and settings.evidence_max_claims == 1
    assert cand.query_tiles is True and settings.query_tiles is False   # tiles only in the candidate; the frozen config is unchanged
    assert (cand.query_tile_trigger, cand.query_tile_scales, cand.query_tile_max) == (0.85, (0.5,), 6)
    assert cand.tier1_flow_median_max_px == 0.35 and cand.tier1b_hp_ncc_min == 0.9 and cand.tier1_flat_edge_corr_min == 0.95
    assert os.environ.get("GATE_CONFIG") is None
