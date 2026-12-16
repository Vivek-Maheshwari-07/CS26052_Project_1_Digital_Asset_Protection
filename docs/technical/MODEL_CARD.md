# Model card: Digital Asset Provenance gate v2.0.0

Frozen configuration `backend/app/gate/config_v2.yaml`, SHA-256 `105d144423201d0bbb60ee4e9a8a5d1519b14813a424f4049251a71578b59322` (pinned by `tests/gate/test_frozen_v2.py`). `config.yaml` (v1.3.0) is kept as the reference. Written 12 Nov 2026.

## What it is
A verification pipeline, not one trained model. It takes a suspected image and the owner's registered works and returns, per candidate work, a grade (evidence, lead, or no claim) with images a person can check. Nothing in it was trained by us: the vectors come from two public pre-trained encoders, the rest is classical geometry and pixel measurement with thresholds fixed on development data.

| Part | Component | Note |
|---|---|---|
| Retrieval | OpenCLIP ViT-B/32 (laion2b_s34b_b79k) and DINOv2-small, whole image plus 5 crop vectors per work, 3 query orientations; v2.0.0 adds query tiles (DINOv2 windows against whole-image vectors) | Public weights, unmodified |
| Verification | SIFT + MAGSAC homography, coverage, spread and reprojection guards, ECC fallback | OpenCV |
| Dense comparison | Warp, photometric normalisation, residual, optical flow, high-pass and edge correlation | Classical |
| Grading | Evidence (Tier 1) active; Tier 2 and Tier 3 in shadow, shown as leads | Thresholds in the YAML |
| Provenance | C2PA manifests and IPTC AI markers read and shown; never graded | Missing metadata is never read as real |

## Intended use
Help a creator or a rights reviewer decide whether a suspected image derives from one of their own registered works, and show why. Search is limited to the caller's own works. Output is evidence for a human to review.

## Not intended for
Deciding authorship; automatic takedowns or accusations without human review; searching other people's works or the open web; detecting AI generation; proving a copy when only a similar scene is available.

## Measured performance (all on our own data; limits below)
| Question | Result | Source |
|---|---|---|
| Development set, 1,254 positive checks | evidence 84.4%, any claim 95.6% | `docs/report/FINAL_REPORT.md` 4.1, `eval/results_gate/20261109_final_main` |
| Development negatives (70) | 0 false evidence, one-sided 95% upper bound 4.2% | same |
| Sealed blind run (1,400 checks, never used for development) | real platform copies evidence 94.4%; collages: original found 87.5%; single-photo edits any claim 905 of 960, evidence 76.5% | `docs/evaluation/BLIND_RESULTS.md` |
| 2,000 unrelated photographs | 0 false claims (upper bound 0.15%) | same |
| Same-scene photographs (160) | 6 false evidence (3.8%, upper 7.3%), all three pairs of near-identical frames 0 to 3 s apart | same |
| Median check time | 4.16 s on a laptop CPU | same |

The deployed configuration was chosen after seeing the blind results (a judgement, not a passed test; exact wording in `docs/evaluation/BLIND_RESULTS.md`, "Decision"). The pre-registered rule gave v1.3.0, and no version passed the same-scene expectation.

## Known limits
- Pixel agreement cannot tell a copy from a nearly identical frame taken moments apart; the interface says so and shows capture times (display only; metadata can be missing or rewritten).
- Heavy blur, print-and-scan, paint, large AI edits and heavy crops give leads or no claim; regenerated images cannot be linked by any pixel method.
- Evidence rests on measurements of our datasets: phone photographs from one public dataset, scripted and synthetic edits, real Facebook and WhatsApp round-trips; no claim beyond them.
- A check takes 3 to 8 s on CPU and about 1.5 GB of memory for the models; one backend worker.

## Ethics and misuse
Only evidence-grade claims are called evidence; every claim shows its images and the caveats. Images are stored privately (signed expiring links). A mistaken proof can harm an innocent person, which is why the interface repeats the limits next to every claim and why a human review is part of the intended use.

## Maintenance
Changing any threshold changes the configuration hash, which the test suite pins; a new configuration needs new untouched data (the blind set is spent for the questions asked of it).
