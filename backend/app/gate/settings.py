"""Settings for the gate pipeline."""
import hashlib
import json
import os
from pathlib import Path
from typing import Literal, Optional

import yaml
from pydantic import BaseModel

GateMode = Literal["off", "shadow", "active", "stub"]


class GateModes(BaseModel):
    """Execution modes for gate components."""
    tier1: GateMode
    related: GateMode
    tier2: GateMode
    tier3: GateMode
    ml_detector: GateMode
    c2pa: GateMode
    watermark: GateMode
    # v2.1: the "likely AI-edited copy" grade. Absent from older configurations, so v1.3.0 and v2.0.0 are unchanged.
    ai_derivative: GateMode = "off"


class GateSettings(BaseModel):
    """Typed settings loaded from config.yaml."""
    version: str
    modes: GateModes

    # G1
    k_candidates: int
    index_crops: bool
    max_parallel_candidates: int
    descriptor_cache_size: int
    # G2
    sift_nfeatures: int
    working_long_side: int
    ratio_test: float
    ransac_reproj_px: float
    min_inliers: int
    min_spread_cells: int
    min_inlier_coverage: float
    containment_coverage: float
    containment_min_coverage: float
    reproj_tight_px: float
    min_tight_inlier_frac: float
    low_feature_kps: int
    low_feature_min_inliers: int
    low_feature_min_spread_cells: int
    low_feature_min_tight_frac: float
    ecc_fallback: bool
    ecc_fallback_min_dino: float
    ecc_fallback_min_cc: float
    ecc_fallback_max_aspect_diff: float
    # G3
    ecc_downscale: float
    info_grad_min: float
    min_info_frac: float
    min_info_pixels: int
    change_threshold: int
    # G4
    tier1_residual_p90_max: float
    tier1_residual_median_max: float
    tier1_changed_frac_max: float
    tier1_hp_ncc_min: float
    tier1b_residual_p90_max: float
    tier1b_residual_median_max: float
    tier1b_flow_median_max_px: float
    tier1b_changed_frac_max: float
    tier1b_hp_ncc_min: float
    tier1_flow_median_max_px: float
    tier2_flow_median_max_px: float
    tier2_edge_corr_min: float
    tier3_lead_score_min: float
    tier3_margin_min: float
    # v2.1 AI-derivative grade: geometry fits almost perfectly and fine detail is shared, but pixels were regenerated or retouched.
    # Chosen on the development split (Gemini edits vs 187 false pairs: 0 false), tested once on MagicBrush + sealed-test pairs.
    ai_derivative_min_tight_frac: float = 0.97
    ai_derivative_max_flow_px: float = 0.3
    ai_derivative_min_hp_ncc: float = 0.4
    # Tier 1 candidate rule (v2): where no pixel-correlation measure exists (flat art, transparency) also demand this edge correlation.
    # None = not applied, which is the v1.3.0 behaviour.
    tier1_flat_edge_corr_min: Optional[float] = None
    # G1 candidate rule (v2): when no whole-image match is strong, also embed square windows of the query so a registered photo that is
    # only a part of the query (collage, picture-in-picture) can be found. Off by default (the v1.3.0 behaviour).
    query_tiles: bool = False
    query_tile_trigger: float = 0.85   # tiles are used only when the best whole-image DINO score is below this
    query_tile_scales: tuple[float, ...] = (1.0, 0.5)  # window side as a share of the shorter query side; stride = half a window
    query_tile_max: int = 24
    # G5: how many claimed candidates get their own evidence images (1 = only the strongest, the v1.3.0 behaviour)
    evidence_max_claims: int = 1
    # G0 / G5
    evidence_max_side: int
    uniform_std_max: float
    uniform_light_min: float
    uniform_dark_max: float


def load_settings() -> tuple[GateSettings, str, str]:
    """Load settings from config.yaml (or the file named by the GATE_CONFIG environment variable, used to evaluate a candidate
    configuration without touching the frozen one) and return (settings, hash, raw_json)."""
    chosen = os.environ.get("GATE_CONFIG")
    config_path = Path(__file__).parent / "config.yaml"
    if chosen:
        # a path that exists (absolute, or relative to the working directory) is used as given; a bare file name such as
        # "config_v2.yaml" is looked up next to this module, which is where the configurations live (also inside the Docker image)
        given = Path(chosen)
        config_path = given if given.is_absolute() or given.exists() else Path(__file__).parent / chosen
    with open(config_path, "r", encoding="utf-8") as f:
        raw_dict = yaml.safe_load(f)
    settings = GateSettings(**raw_dict)
    canonical = json.dumps(raw_dict, sort_keys=True)
    settings_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return settings, settings_hash, canonical


settings, config_hash, config_snapshot = load_settings()
