# Data card: what the numbers were measured on

Written 12 Nov 2026. Sources, sizes, checksums and licences of every third-party download are in `docs/evaluation/THIRD_PARTY_DOWNLOADS.md`; rules for our own dataset in `docs/technical/DATASET_SPEC.md`. Datasets are git-ignored and not redistributed.

| Set | What it is | Size used | Role | Licence / credit |
|---|---|---|---|---|
| Our own dataset | 100 originals in 18 categories (art, illustration, logos, transparent sprites, night and portrait photos, documents, others); 1,200 scripted edits (12 types x 100); 13 byte-level copies; 41 real WhatsApp round-trips; 75 Gemini AI edits; 20 same-template siblings; 50 unrelated; 613 distractor works | 1,399 checks, registry of 713 | Development and a held-out split by original | Our own and team-collected images; label audit in `label_fixes_applied.md` |
| VISION (phones D02, D03, D06, D05, D09, D19) | Native phone photographs with real Facebook and WhatsApp versions | about 1.4 GB over all pulls | Platform-copy tests, same-scene (sibling) tests, flaw survey | CC BY-SA 4.0; Shullani et al., EURASIP J. Info. Security 2017 |
| VISION blind-set phones (D15, D27, D28, D31) | 40 native photographs per phone, and real Facebook-low and WhatsApp copies of the first 20 | 320 files, 487.0 MB | **Sealed blind set**: 160 platform copies, 960 single-photo edits, 120 collages and 160 same-scene checks, run once per version | same |
| INRIA Copydays | Originals and strong attacks (print-and-scan, paint, heavy blur) | 157 originals, 229 strong copies | External check of heavy attacks (flaw F2) | INRIA copyright, research use; Jegou, Douze, Schmid, ECCV 2008; archives from Meta's copy because the INRIA host was unreachable |
| MagicBrush (dev shard) | 72 real instruction-guided AI edits, COCO photographs at 512 px | 72 pairs | AI-edit test (flaw F3) | CC BY 4.0; Zhang et al., NeurIPS 2023 |
| COCO val2017 | Everyday photographs | 2,000 held-out unrelated photographs, plus the negatives for baselines | Held-out false-claim test; thresholds never fitted on it | Flickr licences, see cocodataset.org/#termsofuse |
| Generated edits | Degradation ladder, stacked edits, overlays and collages, scale sets, made from fixed seeds by `backend/eval/make_*_set.py` | see `docs/evaluation/FLAW_CATALOGUE.md` | Flaw survey and blind edits | Derived from the sources above |

## How leakage was prevented
- The blind phones and their photographs were not opened, tuned on or looked at before the frozen run; the protocol and checksums were written first (`docs/evaluation/BLIND_PROTOCOL.md`).
- Leave-one-out: a photograph used as a same-scene suspect is removed from the registry for that check, so it cannot match itself (verified on all 800 baseline rows).
- Baseline thresholds come from negatives only, never from the 2,000 held-out photographs.
- After the blind run, nothing was tuned; the blind set is spent for the questions asked of it. Any later analysis is labelled post hoc.

## Known biases and gaps
- Phone photographs come from one public dataset (older phones, 2017 platform processing); modern platform pipelines may differ.
- Many edits are scripted or synthetic; the blind collages are synthetic recipes; real AI editors are represented by 75 Gemini edits and 72 MagicBrush pairs.
- The blind native photographs are burst-heavy: 154 of 160 have another native from the same phone within 60 seconds, so the same-scene test is dominated by near-identical frames.
- People appear in some photographs; no analysis by person or skin tone was done, and no claim about fairness across groups is made.
- Our own dataset is small (100 originals), and its distractors are placeholder content.
