# Digital Asset Provenance: final project report

PROJECT-I (CEUP 301), CSE, CSPIT, CHARUSAT. Group CS26052: Aayush Malhotra (24CS051), Vivek Maheshwari (24CS050), Manav Lathiya (24CS048). Mentor: Prof. Pinal M. Hansora. Report of 13 Nov 2026 for the final presentation of 5 Dec 2026.

## 1. What the project does, and what it does not claim

A creator who publishes an image has no cheap way to show they registered it first, or to find altered copies. A bare similarity score ("85% similar") is not something a person can put in a takedown request. The system does two jobs. **Register**: fingerprint an original, chain it into a tamper-evident registry (SHA-256 hash chain), timestamp it through OpenTimestamps (anchored in Bitcoin), and issue a certificate. **Check**: compare a suspected copy with the owner's own registered works and return a graded answer with images a person can verify: the aligned overlay, a difference heat-map, the changed regions and the matched points.

The claim is **calibrated, checkable evidence with every limit stated**. It is not "the most accurate method". A certificate proves when a work was registered, not who created it. A pixel-level match proves that the pixels agree after alignment, not who copied whom.

## 2. The system

| Stage | What it does | Failure it exists to prevent (found in testing) |
|---|---|---|
| G0 normalise | EXIF rotation, RGB, transparency on white, border trimming, size guard | Screenshots and alpha PNGs hashed differently from their sources |
| G1 find | CLIP and DINOv2 vectors, whole image plus 5 crops per work; 3 query orientations; v2.0.0 adds query tiles for collages | Rotated, mirrored, cropped or collaged copies missing from the candidate list |
| G2 align | SIFT + MAGSAC homography, coverage and reprojection guards, ECC fallback | Repeated patterns and look-alikes passing as matches; flat art with no keypoints |
| G3 compare | Warp, photometric normalisation, residual, optical flow, high-pass and edge correlation | Colour edits inflating residual; blank canvases matching trivially |
| G4 grade | Evidence (Tier 1) is active; Tier 2 and Tier 3 run in shadow and appear as leads | A lead must never read as proof |
| G5 prove | Aligned overlay, heat-map, changed-region mask, match lines; proof images for every claim (up to 3) | A bare number nobody can check |

Around the gate: a provenance reader for C2PA manifests and IPTC AI markers, the hash-chained registry with Bitcoin-anchored timestamps, a 2-page certificate with a QR code to a public verification page, and a live view that shows each stage working on the user's own photo while a check runs (about 4 s on a laptop CPU). The deployed gate configuration is **v2.0.0**, a single YAML file pinned by its SHA-256 hash in the test suite; changing any threshold changes the hash.

![The evidence page: the answer first (grade, statement, limit and the key measurements), then the two images. A real result of the gate's own code on a dataset pair: a 30% crop, 836 matched points, 0.04 px leftover shift.](../figures/screens/06_evidence_verdict.png)

The evidence page puts the answer first: the grade, a one-line statement, the limit, and the measurements a reviewer needs (matched points, leftover shift after alignment, pixel difference, capture-time gap when both files carry one, and whether the original was registered first). Every number is backed by an image further down the page, and the page prints to a clean A4 report. Two display-only additions made after the blind run cannot change any verdict: a standing caveat on every evidence claim ("pixel agreement cannot tell a copy from a nearly identical frame taken moments apart") and the capture times of both files. Metadata can be missing or rewritten, so it is shown, never graded.

![The proof behind the grade: aligned overlay, difference heat-map, changed regions and matched points, next to the measurements.](../figures/screens/07_evidence_proof.png)

## 3. How it was tested

| Data | Size | Role |
|---|---|---|
| Our own dataset (18 categories) | 100 originals, 1,200 scripted edits, 13 copies, 41 WhatsApp round-trips, 75 Gemini edits, 70 negatives; registry 713 works | Development, split 70/30 by original |
| VISION phone photographs (CC BY-SA 4.0) | 6 phones for development tests | Real Facebook and WhatsApp copies, same-scene photos, flaw survey |
| VISION, four further phones | 160 photographs, 1,400 checks | **Sealed blind set**, run once per version |
| INRIA Copydays | 157 originals, 229 strong attacks | Print-and-scan, paint, heavy blur |
| MagicBrush (CC BY 4.0) | 72 real AI edits | AI-edit test |
| COCO val2017 | 2,000 photographs | Held-out unrelated photos, never used for any threshold |

- **A flaw survey** before any further tuning: degradation ladder, stacked edits, overlays and collages, registry scale (890 to 2,890 works), same-scene photographs from several phones. Every failure is catalogued (section 6).
- **Baselines**: pHash, PDQ, CLIP ViT-B/32, DINOv2-small and SSCD (Meta's copy-detection model), thresholds set from negatives only.
- **Statistics**: one-sided Clopper-Pearson 95% upper bounds on every rate; leave-one-out suspects (a photograph is removed from the registry before it is used as a suspect, so it can never match itself; verified on all 800 baseline rows).
- **A pre-registered, sealed blind run** (`docs/evaluation/BLIND_PROTOCOL.md`, written and checksummed before any result): 160 photographs from four phones never used for development, 1,400 checks (160 real platform copies, 960 single-photo edits, 120 collages, 160 same-scene photographs), plus the 2,000 unrelated photographs. Each version was run once, nothing was tuned afterwards, and the results are reported as they came out.

## 4. Results

### 4.1 Development dataset (final configuration, 1,399 checks)

Evidence on the true work for 84.4% of the 1,254 positive checks (86.8% under v1.3.0), any claim 95.6% (unchanged); the held-out 30% of originals reaches 83.3% against 84.3% on the tuning side. **No false evidence on 70 negatives** (95% upper bound 4.2%; 9 of the 20 same-template siblings receive a lead, by design), none of 50 unrelated images claimed, median check 4.39 s (p95 8.65 s). The classic fused score at its strict threshold calls 70% of the hard same-template negatives a copy; the gate calls none of them evidence.

| Edit (100 each) | Evidence | Any claim | | Edit (100 each) | Evidence | Any claim |
|---|---|---|---|---|---|---|
| grayscale | 100% | 100% | | rotate 90 | 93% | 99% |
| mirror | 100% | 100% | | crop to 30% | 90% | 91% |
| JPEG q30 | 99% | 100% | | rotate 180 | 83% | 100% |
| resize 50% | 97% | 99% | | JPEG q10 | 81% | 100% |
| crop to 50% | 95% | 97% | | crop to 10% | 62% | 65% |
| screenshot frame | 94% | 96% | | Gaussian blur | 14% | 98% |

Real WhatsApp round-trips: 97.6% evidence, 100% any claim. AI edits (Gemini, 25 each): light edits 68% evidence and 32% lead; medium edits no evidence, 40% lead, 60% no claim; heavy regenerations never linked (the original is retrieved for only 44%). All 75 AI edits declared AI generation in their metadata.

### 4.2 The sealed blind run: seven expectations written beforehand

| # | Pre-registered expectation | v2.0.0 | v1.3.0 | Outcome |
|---|---|---|---|---|
| 1 | Same-scene photographs (160): false evidence at most 3%, upper bound at most 6% | 6 (3.8%, upper 7.3%) | 6 (3.8%, upper 7.3%) | **Failed (both)** |
| 2 | Real platform copies (160): evidence at least 90%, any claim 100% | 94.4%, 100% | 96.9%, 100% | Passed |
| 3 | Collages (120): original found in at least 70% | **87.5%** | 33.3% | Passed |
| 4 | Single-photo edits (960): any claim not lower; evidence within 5 points | any claim 905 = 905; evidence 76.5% vs 82.5% | | Any claim passed, evidence failed |
| 5 | Unrelated photographs (2,000): zero false claims | **0** (upper bound 0.15%) | earlier run: 0 | Passed |
| 6 | Median latency under 6 s | 4.16 s | 3.48 s | Passed |
| 7 | Wrong-work evidence (1,240 true-copy checks): not higher than v1.3.0 | **17** | 29 | Passed |

The six same-scene false evidences are **three pairs of near-identical frames taken 0.1, 3 and 0 seconds apart** (same scene, camera barely moved; 384 to 2,507 matching points, pixel correlation 0.89 to 0.95). At the pixel level they are indistinguishable from a copy, so this is a genuine limit of pixel evidence, not a bug in one threshold. All five baselines also pick the partner frame as the top match of these pairs (scores 0.81 to 1.00).

![The three near-identical-frame pairs behind the six same-scene false evidences.](../evidence/20261028_day9/blind_false_evidence_pairs.png)

### 4.3 Against the baselines on the same blind checks

Correct detection at 1% false positives (thresholds fixed on 771 negatives from the registry and the labelled same-scene photographs, never on the 2,000 held-out photographs; no tuning):

| Method | Top-1 correct | AUC | Found at 1% false positives | Platform copies | Collages |
|---|---|---|---|---|---|
| pHash | 61.5% | 0.779 | 53.4% | 100% | 0% |
| PDQ | 61.2% | 0.784 | 55.9% | 100% | 0% |
| CLIP ViT-B/32 | 85.7% | 0.783 | 28.5% | 82.5% | 0% |
| DINOv2-small | 87.8% | 0.844 | 54.7% | 100% | 0% |
| SSCD | 96.3% | 0.954 | 49.2% | 100% | 0% |

No baseline claimed any of the 2,000 unrelated photographs, and none finds a work inside a collage. The questions differ: a baseline answers "is this related to a registered work" in milliseconds; the gate answers "can the pixel-level derivation be shown", with images, in about 4 s. Baselines match or beat the gate's evidence rate on blur and shrinking (the gate withholds proof when pixel agreement is lost); the gate offers what they cannot: a verifiable explanation and collage detection. The baselines were not tuned; the gate's limits were tuned on the development split.

## 5. The deployment decision, stated exactly

> The pre-registered deploy rule gave v1.3.0 (expectation 1, an absolute bar, failed for both versions). After seeing the blind results we deployed v2.0.0 by a judgement, not by a passed test: it ties v1.3.0 on same-scene false evidence (6 of 160 for both), finds far more collages (33% to 87.5%), makes fewer wrong-work proofs (29 to 17 checks, none introduced, exact sign test p = 0.0005) and keeps every claim, at the cost of about 6 points of evidence (58 proofs downgraded to leads) and 0.7 s per check.

v2.0.0 bundles two changes that do different things. Classification is a pure function of stored measurements, so the effect of each can be recomputed exactly from the stored runs (exploratory, because the blind set is spent for these questions; the method reproduces all 1,400 stored v1.3.0 claims):

| Configuration | Single edits: evidence | Collages: evidence / any claim | Platform: evidence | Same-scene: false evidence | Wrong-work evidence checks |
|---|---|---|---|---|---|
| v1.3.0 (stored) | 792 (82.5%) | 28 / 36 | 155 | 6 | 29 |
| v2.0.0 (stored) | 734 (76.5%) | 61 / 94 | 151 | 6 | 17 |
| v2.0.0 tiles + v1.3.0 rule (recomputed) | 792 (82.5%) | 67 / 94 | 155 | 6 | 29 |

Query tiles give the whole collage gain at no evidence cost; the stricter Tier 1 rule gives the whole wrong-work gain and the whole evidence loss. The collage recipes are synthetic, and the blind phones did not contain the different-viewpoint regime where the stricter rule helps most (23 to 1 false-evidence checks of 210 on development data). No version passed expectation 1.

## 6. The flaw catalogue

| Flaw | What fails | Status |
|---|---|---|
| F1 | Same-scene shots from different viewpoints called evidence on the wrong work | Mostly fixed by the v2.0.0 rule on development data (23 to 1 of 210); near-identical frames remain a stated limit |
| F2 | Print-and-scan, paint, heavy blur (Copydays strong): evidence 25.8%, any claim 74.2% | Limit |
| F3 | Larger AI edits (over 15% of pixels changed) get a lead only | Limit by design |
| F4 | Low-quality Facebook copies graded Tier 2 (21%), still claimed | Limit |
| F5 | Blurred copies rarely graded as evidence | Limit (leads, never silence) |
| F6 | Seconds per check on CPU | Limit; live view makes the wait informative |
| F7 | Resolution loss: evidence 80 / 57 / 40% at 25 / 15 / 10% size | Limit (leads) |
| F8 | Extreme JPEG (q5): 7% evidence | Limit (leads) |
| F9 | Colour filter plus downsizing: 43% evidence, always found | Limit (leads) |
| F10 | Small crops and heavy stacks end with no claim (4%, one phone) | Limit |
| F11 | Work inside a collage or picture-in-picture not found | **Fixed** by query tiles (blind: 33% to 87.5% found) |
| F12 | Local blur or redaction over 9 to 14% of the area costs 17 to 27% of evidence | Limit (leads) |

## 7. Product and engineering

- **Private by design.** A check searches only the caller's own works. Uploaded works, suspects and evidence images are served only through HMAC-signed links that expire after six hours; stored links are signed again on every read; unsigned, tampered, expired and path-traversal requests are refused. Security headers on every response; rate limits on sign-up, login, registration and checks.
- **Reliable jobs.** Registration and checks run as background jobs with live progress; finished jobs are kept in the database for an hour, so a refresh or restart still finds the result.
- **Deployable.** Dockerfiles for the backend (CPU PyTorch, models baked in, one worker, non-root) and the frontend (static build behind nginx), and a compose file with MongoDB; secrets only in an environment file. The host needs about 3 GB of memory.
- **Tested.** 168 automated backend tests (API isolation between users, registry integrity, every gate stage, private links, the frozen configuration, the assistant), lint in continuous integration, and every evaluation run checksummed.
- **Mark, the in-app assistant.** Answers questions about the results and limits from the measured facts instantly, carries out app commands (open a page, start a guided tour), and sends open questions to a small local language model (Qwen 2.5, 1.5B, through Ollama) when one is available. The microphone is used only on request.

## 8. Ethics and misuse

An accusation tool can hurt innocent people. The design answers this directly: only evidence-grade claims are called evidence, everything else is a lead for human review, and a similarity score on its own is labelled a search signal; every claim carries its images and caveats; the search covers only the caller's own works; uploaded images are private; a certificate states what it proves and what it does not. Third-party datasets keep their own licences and are not redistributed.

## 9. Future work

Capture-time and sensor-noise checks for near-identical frames (needs fresh data); a fast first stage (SSCD) in front of the slow proof; a learned matcher for blur and flat art only if it beats the gate in an ablation; an approximate-nearest-neighbour index for 5,000+ works; evaluation on real generative editors and more platforms; a takedown-request workflow and a browser extension. Every new configuration needs new, untouched data: the blind set is spent for the questions asked of it.

## 10. Reproducing the numbers

Every number above is produced by a script from stored, checksummed result folders (`docs/evidence/20261028_day9/SHA256SUMS.txt`): `docs/tools/collect_numbers.py` and `collect_blind_numbers.py`, `blind_report.py`, `blind_components.py`, `blind_baselines_check.py`, and `backend/eval/` (gate and baseline evaluations). The configuration is pinned by hash (`config_v2.yaml`, `tests/gate/test_frozen_v2.py`); the backend tests run with `pytest tests -m "not models"`. Model and data cards: `docs/technical/MODEL_CARD.md`, `docs/technical/DATA_CARD.md`.
