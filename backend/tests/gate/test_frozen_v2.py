"""The frozen v2.0.0 configuration (12 Nov 2026): the sealed blind run and the deployment use exactly this file."""
from pathlib import Path

import yaml

from app.gate import settings as gate_settings

GATE_DIR = Path(gate_settings.__file__).parent


def _load(name):
    return yaml.safe_load((GATE_DIR / name).read_text(encoding="utf-8"))


def test_frozen_v2_differs_from_the_measured_candidate_only_by_its_version():
    frozen, cand = _load("config_v2.yaml"), _load("config_v2dev.yaml")
    assert frozen["version"] == "2.0.0" and cand["version"] == "2.0.0-dev.1"
    assert {k: v for k, v in frozen.items() if k != "version"} == {k: v for k, v in cand.items() if k != "version"}


def test_frozen_v2_hash_is_pinned(monkeypatch):
    monkeypatch.setenv("GATE_CONFIG", str(GATE_DIR / "config_v2.yaml"))
    settings, config_hash, _ = gate_settings.load_settings()
    assert settings.version == "2.0.0"
    assert config_hash == "105d144423201d0bbb60ee4e9a8a5d1519b14813a424f4049251a71578b59322"   # recorded in docs/archive/PLAN_LOG.md on 12 Nov 2026
    assert (settings.tier1_flow_median_max_px, settings.tier1b_hp_ncc_min, settings.tier1_flat_edge_corr_min) == (0.35, 0.9, 0.95)
    assert settings.query_tiles and settings.query_tile_scales == (0.5,) and settings.query_tile_max == 6 and settings.evidence_max_claims == 3


def test_a_bare_config_name_resolves_next_to_the_module_from_any_working_directory(monkeypatch, tmp_path):
    """The Docker image sets GATE_CONFIG=config_v2.yaml and runs from /app, not from the gate folder."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GATE_CONFIG", "config_v2.yaml")
    settings, config_hash, _ = gate_settings.load_settings()
    assert settings.version == "2.0.0" and config_hash.startswith("105d144423201d0b")


def test_the_reference_v130_config_is_still_the_default():
    assert gate_settings.settings.version == "1.3.0" and gate_settings.config_hash.startswith("59d26cfa7b1c")
