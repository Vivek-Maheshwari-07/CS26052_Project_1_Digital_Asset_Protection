"""G4: PURE classification logic."""
import logging
from dataclasses import dataclass
from typing import Literal, Optional

from app.gate.settings import settings

logger = logging.getLogger(__name__)

Grade = Literal["TIER1", "AI_DERIVATIVE", "TIER2", "TIER3", "RELATED_DIFFERENT_CAPTURE", "NONE"]

# Credible-geometry grades from strongest to weakest. A candidate whose natural grade is not
# `active` is reported under the next weaker grade that is, so a shadow tier never hides a
# candidate that should at least surface as a lead.
_CHAIN = ("TIER1", "TIER2", "RELATED_DIFFERENT_CAPTURE")


@dataclass
class ClassificationResult:
    grade: Grade  # what the metrics say (always logged)
    active_grade: Grade  # what the user is told, given each component's mode
    reason: str


def _mode_of(grade: str) -> str:
    return {
        "TIER1": settings.modes.tier1,
        "TIER2": settings.modes.tier2,
        "RELATED_DIFFERENT_CAPTURE": settings.modes.related,
        "TIER3": settings.modes.tier3,
        "AI_DERIVATIVE": settings.modes.ai_derivative,
    }[grade]


def _active_from(grade: Grade) -> Grade:
    if grade == "TIER3":
        return "TIER3" if settings.modes.tier3 == "active" else "NONE"
    for g in _CHAIN[_CHAIN.index(grade):]:
        if _mode_of(g) == "active":
            return g  # type: ignore[return-value]
    return "NONE"


def classify_candidate(
    credible: bool,
    lead_score: float,
    lead_margin: float,
    residual_p90: Optional[float],
    flow_median: Optional[float],
    edge_corr: Optional[float],
    residual_median: Optional[float] = None,
    changed_frac: Optional[float] = None,
    low_information: bool = False,
    hp_ncc: Optional[float] = None,
    tight_frac: Optional[float] = None,
) -> ClassificationResult:
    """Pure function mapping metrics to a classification grade.

    The optional arguments are the stricter Tier 1 conditions (typical residual, share of changed
    pixels) and the low-information flag; when omitted they are not enforced.
    """
    if not credible:
        if lead_score >= settings.tier3_lead_score_min and lead_margin >= settings.tier3_margin_min:
            return ClassificationResult("TIER3", _active_from("TIER3"), "High lead score but no credible geometry.")
        return ClassificationResult("NONE", "NONE", "No credible geometry and low embedding score.")

    if residual_p90 is None or flow_median is None or edge_corr is None:
        return ClassificationResult("NONE", "NONE", "Missing dense metrics for credible candidate.")

    if low_information:
        # Mostly blank canvas: aligned blank pixels prove nothing, so no pixel/structure evidence.
        return ClassificationResult(
            "RELATED_DIFFERENT_CAPTURE", _active_from("RELATED_DIFFERENT_CAPTURE"),
            "Geometry aligns but the images carry too little structure for pixel evidence.",
        )

    route_a = (residual_p90 <= settings.tier1_residual_p90_max
               and flow_median <= settings.tier1_flow_median_max_px
               and (residual_median is None or residual_median <= settings.tier1_residual_median_max)
               and (changed_frac is None or changed_frac <= settings.tier1_changed_frac_max)
               and (hp_ncc is None or hp_ncc >= settings.tier1_hp_ncc_min))
    # Route B tolerates a high 90th percentile (sub-pixel edge misregistration, JPEG ringing) but demands
    # that nearly everything else is exact. It needs the extra measurements, so it never applies without them.
    route_b = (residual_median is not None and changed_frac is not None
               and residual_p90 <= settings.tier1b_residual_p90_max
               and residual_median <= settings.tier1b_residual_median_max
               and flow_median <= settings.tier1b_flow_median_max_px
               and changed_frac <= settings.tier1b_changed_frac_max
               and (hp_ncc is None or hp_ncc >= settings.tier1b_hp_ncc_min))
    tier1 = route_a or route_b
    if (tier1 and hp_ncc is None and settings.tier1_flat_edge_corr_min is not None
            and edge_corr < settings.tier1_flat_edge_corr_min):
        # Flat art or transparency has no pixel-correlation measure, so aligned blank areas must not stand in for evidence:
        # demand structural (edge) agreement as well. Off unless configured.
        tier1 = False
    if tier1:
        return ClassificationResult("TIER1", _active_from("TIER1"), "Low residual, few changed pixels and low optical flow.")

    # v2.1: geometry fits almost perfectly (tight inliers, sub-pixel leftover shift) and fine detail is shared, yet the pixels
    # differ: the signature of an AI-edited or retouched copy that was re-rendered. Never called pixel evidence, because a frame
    # shot moments later can look the same; it is reported as its own grade (a strong lead) when the mode is active.
    if (settings.modes.ai_derivative != "off" and tight_frac is not None and hp_ncc is not None
            and tight_frac >= settings.ai_derivative_min_tight_frac and flow_median <= settings.ai_derivative_max_flow_px
            and hp_ncc >= settings.ai_derivative_min_hp_ncc):
        reason = "Near-perfect geometric fit and shared fine detail, but pixels re-rendered: likely an AI-edited or retouched copy."
        if settings.modes.ai_derivative == "active":
            return ClassificationResult("AI_DERIVATIVE", "AI_DERIVATIVE", reason)
        fallback = _tier2_or_related(flow_median, edge_corr)
        return ClassificationResult("AI_DERIVATIVE", fallback.active_grade, reason)

    return _tier2_or_related(flow_median, edge_corr)


def _tier2_or_related(flow_median: float, edge_corr: float) -> ClassificationResult:
    if flow_median <= settings.tier2_flow_median_max_px and edge_corr >= settings.tier2_edge_corr_min:
        return ClassificationResult("TIER2", _active_from("TIER2"), "High edge correlation and moderate flow.")

    return ClassificationResult(
        "RELATED_DIFFERENT_CAPTURE", _active_from("RELATED_DIFFERENT_CAPTURE"),
        "Credible geometry but fails Tier 1/2 dense evidence (likely a different photograph of the same scene).",
    )
