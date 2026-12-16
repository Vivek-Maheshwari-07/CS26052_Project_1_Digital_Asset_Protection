# The "likely edited copy" grade (gate v2.1.0), 15 Dec 2026

## Why

Light AI edits were often graded only as a Lead, and the question was whether the "30 matched points" rule was the cause.
It is not. Measured on the stored runs (no new model runs; grading is a pure function of the stored measurements):

| Gemini AI edits, development set, v2.0.0 | Evidence | Lead | Did not line up | Original not found |
|---|---|---|---|---|
| Light (25) | 17 | 8 | 0 | 0 |
| Medium (25) | 0 | 10 | 12 | 3 |
| Heavy (25) | 0 | 0 | 11 | 14 |

- Of the AI edits that did not line up, 17 had 0 to 9 matched points and only 3 had 20 to 29. The AI redrew the pixels, so
  lowering the 30-point minimum would not recover them and would let chance matches through. The 30-point rule is unchanged.
- The leads fail on pixel closeness (90th-percentile difference, median difference, leftover shift of 0.5 to 1 px), because
  the editor re-renders the whole picture, not only the edited area.

## What separates a re-rendered copy from a different photo

Credible-but-not-Tier-1 pairs: 53 true AI derivatives (Gemini dev + MagicBrush) against 416 false pairs (different photos
that still lined up), medians:

| Measure | AI derivatives | False pairs |
|---|---|---|
| Inliers fitting within 2 px | 99.7% | 87% |
| Fine-detail (high-pass) correlation | 0.73 | 0.18 |
| Leftover shift | 0.63 px | 2.65 px |

## The rule, chosen on development data, tested once

Rule: at least 97% of inliers fit tightly, leftover shift at most 0.3 px, fine-detail correlation at least 0.4.

| | Development (Gemini edits vs false pairs from final_main, F1 and originals leave-one-out) | Held-out test, checked once (MagicBrush edits vs sealed-test false pairs) |
|---|---|---|
| AI edits upgraded from Lead | 6 of 14 (light Gemini 17 to 21 of 25) | 10 of 35 (MagicBrush evidence-or-strong 37 to 47 of 72) |
| False pairs upgraded | 0 of 187 | 2 of 106, both shared copies of the known burst pair vis_D15_0004 / 0026 (0.1 s apart) |

Across every stored run, the grade upgrades 29 true-work leads and 0 false pairs on development data, and 92 true-work leads
(88 scripted edits such as heavy blur and JPEG, 4 platform copies) against 2 false pairs on the sealed test. It therefore also
catches heavily blurred or recompressed copies, so it is labelled "likely an edited copy (AI or retouch)".

No threshold could reach zero false pairs on development data with looser limits: the one development false pair closest to
the AI edits (vis_D05_0032 / 0051, two photos of one place) has shift 0.356 px and fine-detail 0.89, where AI re-renders also
sit. Pixel statistics cannot fully separate a re-rendered copy from a frame shot moments later.

## Decision (user, 15 Dec)

- A separate grade, AI_DERIVATIVE, shown as "Likely an edited copy (AI or retouch), review needed" with a "Strong lead" badge.
  It is a lead, never "Evidence", so the Evidence record (0 of 2,000 unrelated, stated same-scene limit) is unchanged.
- New configuration `backend/app/gate/config_v2_1.yaml` (v2.1.0) = frozen v2.0.0 + this grade. v2.0.0 and its hash are unchanged.
  Deployment (docker-compose, Dockerfile) now uses v2.1.0.
- Medium and heavy AI edits mostly do not line up at all; no threshold fixes that. A learned matcher is future work.

## Registration of another creator's work

An upload that lines up with another creator's earlier work but is not pixel evidence (AI_DERIVATIVE, Tier 2, related) is no
longer refused outright (which could block a genuine second photo of the same place) or accepted with a notice: it is held,
the owner is notified (dashboard, and email when configured) and approves or rejects. Nothing reaches the registry before
approval; a rejected upload's file is deleted; the uploader never learns who the owner is. Code: `backend/app/api/reviews.py`;
tests: `backend/tests/test_reviews.py`, `backend/tests/test_register_related.py`.

Scripts: `backend/eval/ai_grade/` (ai_failure_analysis.py, ai_vs_samescene.py, ai_rule_search.py, v21_impact.py). They read only
`backend/eval/results_gate/*/per_candidate.csv`; run each with the backend virtual environment's Python.

## Tried and rejected (15 Dec, later): "declared AI + similar-looking" as a lead

Every Gemini edit carries a signed C2PA "AI-generated" label, so for AI edits that do not line up at all the idea was to raise
a lead when the upload declares AI and the search similarity (DINOv2) to a registered work is high. Measured on the 75 Gemini
edits (development run 20261109_final_main): for the 12 medium and 11 heavy edits that were found but did not line up, the
similarity to the TRUE original is 0.15 to 0.88, while the best WRONG work reaches up to 0.90 for these same images. No
threshold separates them, so this would create false leads against other people's similar-looking works. Not added.
Medium and heavy AI edits that redraw the picture remain a stated limit; a learned matcher (for example LightGlue or LoFTR)
is the next thing to evaluate, with fresh data.


## Merged with main's registration audit (docs/evaluation/GATE_AUDIT.md, 15 Dec)

Main (gate audit of 242 images through the real API) and this work were combined, keeping both:
- **AI-declared uploads** (main): a file whose own signed C2PA / IPTC metadata says it is AI-generated is not registered as an
  original unless the creator confirms; it is then labelled (`AI_DECLARED_POLICY`, default block). A confirmed upload that is
  then held for review keeps that confirmation when the owner approves it.
- **Edited copy or lookalike** (main's test, extended): against another creator's work, a natural Tier 2, the v2.1 "likely edited
  copy" grade, or a match too blank to compare counts as an edited copy; a natural RELATED match with real structure (the audit's
  lookalike product shots, shift 13-45 px) is a different photo and is registered without involving the other creator.
- **What happens to an edited copy** (this work): the owner's per-work permission, ask (held for review), allow (registered with
  credit) or deny (refused). main refused all of them outright; refusing is now the owner's "deny".
- **Duplicates** (main): a perceptual-hash-only duplicate also needs embedding >= 0.80.
