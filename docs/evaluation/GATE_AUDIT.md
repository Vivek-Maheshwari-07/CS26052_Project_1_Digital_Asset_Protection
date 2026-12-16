# Gate audit: AI images that still got registered, and the thresholds (15 Dec 2026)

Tool: `backend/eval/gate_audit.py` (corpus, API driver, report) and `backend/eval/gate_audit_sweep.py` (offline threshold replay).
Raw tables: `docs/evidence/gate_audit/before_fix.md`, `after_fix.md`. Run on a scratch backend and database, deployed config `config_v2.yaml`.

## What was wrong

1. **Registration never read the AI declaration.** The gate already reads C2PA / IPTC `DigitalSourceType` and the evidence page shows
   "AI-generated" (`verdict.origin.ai_generated_declared`), but `register.py` ignored `verdict.origin`. An image that declared itself
   AI-generated was registered as an original work. Baseline: 6 of 9 fresh AI-declared images registered (the other 3 were refused
   only because they resembled a jersey work already in the registry).
2. **Innocent lookalikes were refused (2 of 14).** One by the pHash-only duplicate rule (pHash 0.94, embedding 0.76); one because
   registration merged the gate's *Tier 2* (an edited copy) and *RELATED_DIFFERENT_CAPTURE* (a different photo of a similar scene)
   into one label, since Tier 2 runs in shadow mode.
3. **No pixel-level AI detector exists** (`MLDetectorPlugin` is a stub; the detectors tried in the spike failed validation). So AI
   content whose metadata is gone cannot be recognised. This is not fixed here; it is a limit.

## What changed

| change | where |
|---|---|
| Registration refuses an AI-declared file with a 409 unless the creator confirms; a confirmed registration is stored with `ai_generated_declared` and a notice. Policy `AI_DECLARED_POLICY` = `block` (default) / `label` / `off`. The label sits beside the hash-chained fields, so no `entry_hash` changes. | `app/api/register.py`, `app/api/jobs.py`, `app/config.py`, Register page |
| Registration blocks on another creator's work only when the gate's *natural* grade is Tier 1 or Tier 2 (or a "related" match with too little structure to compare). A natural RELATED_DIFFERENT_CAPTURE no longer refuses. | `_is_derived_copy` in `register.py` |
| A pHash-only duplicate also needs embedding >= 0.80 (`DUPLICATE_PHASH_MIN_EMBEDDING`). | `find_duplicate`, `config.py` |

The frozen gate config (`config_v2.yaml`) is untouched.

## Results (242 images, 32 registered works; same corpus before and after)

| group | n | before: refused / registered | after: refused / registered |
|---|---|---|---|
| copy_classical (scripted edits of registered photos) | 180 | 180 / 0 | 180 / 0 |
| simulated AI light + medium, metadata kept | 12 | 12 / 0 | 12 / 0 |
| simulated AI light + medium, metadata stripped | 12 | 12 / 0 | 12 / 0 |
| simulated AI heavy, metadata kept | 6 | 1 / 5 | **6 / 0** |
| simulated AI heavy, metadata stripped | 6 | (not comparable, see note) | 0 / 6 |
| fresh image declaring AI generation | 9 | 3 / **6** (by accident) | **9 / 0** |
| fresh image declaring a camera / human edit | 3 | 0 / 3 | 0 / 3 |
| lookalike product shots by another creator (must register) | 14 | 2 / 12 | **0 / 14** |

Note: in the baseline the stripped-heavy files were refused only because the identical pixels from the metadata-kept file had been
registered a moment earlier by the same account. The true baseline for heavy is 5 of 6 distinct images registered; it is 6 of 6 now
when the metadata is stripped.

## Thresholds: what the sweep showed

Replaying the stored metrics of every candidate through `classify_candidate` while moving each Tier 1 / Tier 2 threshold
(`tier1_flow_median_max_px` 0.2-1.0, `tier1_hp_ncc_min` 0.1-0.8, `tier1_residual_p90_max` 12-30, `tier1_changed_frac_max` 0.05-0.3,
`tier2_flow_median_max_px` 2-20, `tier2_edge_corr_min` 0.2-0.7): **180 of 180 copies and 24 of 24 light/medium AI edits stay
claimed everywhere, Tier 1 moves by at most 4 of 180, and the 3 false claims on lookalikes never change.** The gate thresholds
are on a plateau; retuning them gains nothing here and would void the sealed-test claim, so they were left alone.
The errors came from what registration did with the gate's output, not from the gate's thresholds.

Separation that the fix relies on: every edited copy was natural Tier 2 (shift <= 3 px, edge correlation >= 0.45, >= 254 aligned
points); every lookalike was natural RELATED_DIFFERENT_CAPTURE (shift 13-45 px, edge correlation <= 0.23).

## Limits (read before quoting numbers)

- **The AI "edits" are simulated** with OpenCV (inpaint, stylise, re-grade), not output of a real model. The AI metadata is the
  IPTC tag real tools write, but no C2PA manifest was tested. Real Gemini edits (75 in the earlier eval) behave like the light /
  medium simulations; real heavy regenerations are not linked by pixels (documented in the final report, F3).
- **Metadata is the only AI signal.** A screenshot, a re-save, a chat app or deliberate stripping removes it, and the image then
  registers (6 of 6 stripped heavy copies, and any stripped fresh AI image). Confirming the override is also possible by design.
- **Small sample for the false-refusal fix:** 14 lookalikes from one style (jersey shots), 6 base photos. It separates cleanly, but
  it is not a measured false-positive rate. The earlier sealed set (2,000 unrelated, 160 same-scene frames) was not re-run.
- The pHash floor trades one catch for one false refusal: a stripped heavy restyle with pHash 0.91 / embedding 0.62 used to be
  refused by pHash alone and now registers. pHash 0.91 (that copy) and 0.94 (the lookalike) cannot be separated by any pHash threshold.
- C2PA reading depends on the optional `c2pa` library being installed in the deployment.

## Reproduce

```
python -I backend/eval/gate_audit.py build  <workdir>
python -I backend/eval/gate_audit.py run    <workdir> http://127.0.0.1:8011 all
python -I backend/eval/gate_audit.py report <workdir> report.md
GATE_CONFIG=config_v2.yaml python -I backend/eval/gate_audit_sweep.py <workdir>
```
Run it only against a scratch backend (own `MONGO_DB` and `UPLOAD_DIR`, started from a folder with no `.env`, so no SMTP settings load).
