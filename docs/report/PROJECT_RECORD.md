# Project record: Digital Asset Provenance (consolidated, report-ready)

One place that summarises what was built, what was measured, what was decided and why, and what is done each day.
Keep it factual: every number points to a stored run. Daily detail lives in `docs/archive/PLAN_LOG.md`; this file is the
cumulative story. Update the "Running record" section at the end of each working day.

Team: Aayush Malhotra (24CS051), Vivek Maheshwari (24CS050), Manav Lathiya (24CS048). Mentor: Prof. Pinal M. Hansora.
Group CS26052, Project-I (CEUP 301), CSE, CSPIT, CHARUSAT. Final presentation: 5 Dec 2026.

## 1. What the project is

A web application where a creator registers an original image (fingerprints, SHA-256 hash chain, OpenTimestamps anchor,
PDF certificate) and later checks a suspected copy against their own works. A verification "gate" aligns the copy to the
original, compares pixels and returns a graded result (evidence or lead) with images a person can check. Stack: React 19 +
Vite, FastAPI, MongoDB; OpenCLIP, DINOv2, OpenCV (SIFT + MAGSAC); CPU-only development laptop.

## 2. How it evolved (stages)

| stage | what happened | evidence |
|---|---|---|
| Proposal and first draft | pHash + CLIP embedding fused by logistic regression, hash chain, OpenTimestamps, certificate | `docs/archive/PIPELINE_STATUS_REPORT.md`; eval run `backend/eval/results/20261004-061543` (40 photos x 21 edits): pHash AUC 0.903, CLIP 0.999, fusion 0.999 |
| What broke | on a real case a photo with an added person scored above a genuine AI edit; heavy edit scored 0.005; no localisation; synthetic benchmark was optimistic | status report section 6.3 and 8; five fixes tried and rejected (pad-to-square, multi-crop, extra hashes, face count, tile pHash) |
| Verification gate | G0 normalise, G1 retrieve (CLIP + DINOv2), G2 verify (SIFT + MAGSAC), G3 dense comparison, G4 grade, G5 evidence images | `docs/technical/GATE_PIPELINE.md`, `backend/app/gate/` |
| Dataset and harness | 100 originals, 1,200 scripted edits, 41 WhatsApp, 75 Gemini AI edits, 20 siblings, 50 unrelated, 613 distinct distractors; dev/test split by original; confidence bounds; label audit (2 mislabels, 1 duplicate fixed; 4 oversize originals quarantined) | `docs/technical/DATASET_SPEC.md`, `backend/eval/gate_eval.py`, `dataset/REVIEW.md` |
| Fixes driven by tests | crop containment test; flat-art ECC fallback; colour and tone normalisation; informative-pixel measurement; median-residual limit after one false evidence (two shots 7 s apart); second Tier 1 route; retrieval depth; latency work (candidates 8 to 5) | eval runs `20261011_full`, `20261011_optionA`, `20261011_final` |
| Product | own-works-only check, live pipeline view (job progress), 2-page certificate with six fingerprint layers, landing page, dashboard feed | `frontend/`, `backend/app/api/jobs.py`, tests |
| Extras by the team | 3D digital twin page and cinematic film, "Mark" voice/text copilot with local model | `frontend/src/components/DigitalTwin`, `.../Mark`, `backend/app/api/mark.py` |
| Review and presentation | honest review of claims and gaps; expert presentation on 23 Oct; poster and short deck made | `docs/report/Digital_Asset_Provenance_Report.docx`, `docs/presentation/Presentation_Cheatsheet_and_QA.docx`, poster and short deck in `docs/` |

## 3. Headline results (final run `backend/eval/results_gate/20261011_final`, config 1.3.0)

1,399 test images against a registry of 713 works.

| measure | value |
|---|---|
| Tier 1 (pixel evidence) on altered copies | 86.9% of 1,254 (scripted 86.5%, byte copies 92.3%, WhatsApp 97.6%); held-out split 85.6% (dev 86.9%) |
| any claim (evidence or lead) | 95.6% |
| false evidence on look-alikes and unrelated | 0 of 70 (95% upper bound 4.2%) |
| classic score at its strict cut-off | 72.6% detected, fires on 70% of hard negatives |
| latency | median 4.3 s, p95 8.7 s |
| weak spots | blur 25% Tier 1; 10% crops 62%; AI edits light 72% evidence, medium 0% (40% lead), heavy none |
| tests | 114 offline tests pass |

Runs: batch 1 (786 images, one false Tier 1 found and fixed), Option A (151 hard images: failing crops and screens
0 to 13 of 49 Tier 1, controls 21 of 21, median 4.00 to 3.59 s), final (all settings frozen).

## 4. Known flaws (as of 25 Oct 2026; each has a planned fix in `docs/archive/PLAN_DEC5.md`)

No comparison with strong open baselines (SSCD, PDQ) or public benchmarks; small negative set; thresholds tuned on the same
data; uploads served as public files; duplicate-registration race; a duplicate refusal reveals another creator's name;
some twin and Mark text overstates (tier names, "100% private", unsourced numbers); jobs and index in memory; no CI,
end-to-end tests or load test; not deployed.

## 5. Decisions log

| date | decision | reason |
|---|---|---|
| Oct 2026 | frame the project as a dispute-grade verification stage, not "most accurate in the industry" | competitors publish no accuracy; claim must be provable |
| Oct 2026 | checks search only the caller's own works | privacy and scope |
| 25 Oct | Postgres/Supabase migration deferred until after 5 Dec | about three weeks of work; would displace the evidence work |
| 25 Oct | disk budget: about 20 GB free; ask before any download over 500 MB; delete temporary data after use | laptop storage |

## 6. Artifact index

| item | path |
|---|---|
| plan to 5 Dec and daily log | `docs/archive/PLAN_DEC5.md`, `docs/archive/PLAN_LOG.md` |
| earlier plan (specs for baselines, SSCD, frontier) | `docs/archive/IMPLEMENTATION_PLAN_OCT21.md` |
| report (5 pages), cheat sheet and Q&A | `docs/report/Digital_Asset_Provenance_Report.docx`, `docs/presentation/Presentation_Cheatsheet_and_QA.docx` |
| poster (A3), short deck, full deck | `docs/presentation/Digital_Asset_Provenance_A3_Poster.pptx/.pdf`, `docs/presentation/Digital_Asset_Provenance_Short_Deck.pptx`, `docs/presentation/Digital_Asset_Provenance.pptx` |
| builders for deck, report, poster | `docs/tools/` |
| reproduce the tables | `scripts/reproduce.sh` |
| CI definition (not pushed) | `.github/workflows/ci.yml` |

## 7. Running record (one block per working day)

### Day 1 (25 Oct 2026): reset and instrumentation
- Added `scripts/reproduce.sh`: environment report, dataset validation, re-analysis of the stored final run into
  `backend/eval/reproduced/` (stored results are never modified), comparison with the stored `summary.json`, and number
  collection for the deck and front end. Ran it: **reproduction matches the stored run (0 differences, 1 min 35 s)**.
- Added `.github/workflows/ci.yml` (backend lint and offline tests; front-end lint and build). Local file only.
- Extended `.gitignore` with evaluation outputs, model weights and tool caches (the dataset, uploads and venv were already ignored).
- Wrote this record and the day-1 entry in `docs/archive/PLAN_LOG.md`; added the disk-space rule to `docs/archive/PLAN_DEC5.md`.
- Disk check: 19.9 GB free of 476 GB. Biggest project items: dataset 5.2 GB (of which 1.7 GB is the quarantined oversize
  folder), evaluation runs 1.7 GB (1.5 GB is regenerable `_work` caches), virtual environment 1.8 GB; outside the project:
  Hugging Face cache 1.9 GB, Ollama models 0.9 GB, temporary folder 0.6 GB. Nothing was deleted.
- Open: user to approve the Day 4 downloads (SSCD weights about 100 MB, `pdqhash`); negatives set size to be chosen
  against the disk budget.

### Day 2 (26 Oct 2026): claims audit and wording fixes
- Audited every user-facing statement (landing page, twin cards, 3D viewport, tech modals, Mark prompt and replies, dashboard,
  evidence page, film title). 23 items were corrected or removed; the full table is `docs/evaluation/CLAIMS_AUDIT.md`.
- Main corrections: removed "prove who came first", "legal evidence", "100% precision", "0.0% false positives (verified)",
  "immutable", "unforgeable" and every unsourced competitor statement; replaced hand-written numbers with our actual
  settings (`config.yaml`) or measured results; marked what remains illustrative; every comparison says whether we tested it.
- Mark now emits only whitelisted actions and targets (checked on the server and the client); it had been sending people to
  two pages that do not exist. Its greeting states that the language model is local but browser speech recognition may not be.
- Tests: 116 pass (114 + 2 new). No result or threshold changed.
- Still open from the audit: another creator's name in a duplicate refusal (Day 3); EXIF kept in stored originals (Day 31);
  possibly rename "Pixel evidence of copying" to "of derivation" (Day 34).

### Day 3 (26 Oct 2026): security batch 1
- Closed the double-registration race (one lock around the final duplicate check, file save, chain append and index update; a
  same-user identical upload in progress is refused at once). Verified with concurrent requests: exactly one succeeds.
- A refusal for a duplicate of another creator's work no longer reveals who or what (only a similarity value); the owner's own
  duplicates still show details so they can compare.
- Added per-address limits on login, sign-up, one-time-code and password endpoints and on the Mark chat, and per-user limits on
  registration and checks (429 with Retry-After). Limits are in memory and per process; documented in `app/ratelimit.py`.
- Tests: 126 pass (10 new). No evaluation result changed.
- Known remaining security items: private media with signed links, chain v4 and deletion (Days 30 and 31); token model, headers and
  quotas (Day 32); persistent jobs (Day 32).

### Day 4 (26 Oct 2026): head-to-head with open baselines
- Downloaded and verified Meta's SSCD weights and the PDQ hash binding (sources and SHA-256 in `docs/evaluation/THIRD_PARTY_DOWNLOADS.md`).
- Built a reproducible comparison (`eval/baselines_eval.py`) of pHash, PDQ, OpenCLIP, DINOv2 and SSCD with the gate on the same gallery, labels and
  negatives (1,399 queries, 680 negatives including 610 leave-one-out distractors). Findings in `docs/evaluation/BASELINES.md`.
- Main findings: SSCD is by far the strongest baseline (AUC 0.984); the gate is clearly ahead on crops, rotations, screenshots and same-scene
  siblings and behind on blur and light AI edits; the claim "gate beats the best baseline at equal false-positive rate" is **not yet established**
  because the gate has only been tested on 70 negatives (bound 4.2%, where SSCD reaches 88.7%). Day 7 measures the gate on all 680.
- The comparison also gave two concrete leads for pipeline v2: blur (baselines solve it, gate fails) and using SSCD's score as extra evidence.
- Tests: 134 pass (8 new). One honest correction during the day: an early figure drew the gate as a perfect point; it now shows its uncertainty.

### Day 6 (26 Oct 2026): extra negatives, held out
- Downloaded and verified the COCO val2017 images (sources and checksums in `docs/evaluation/THIRD_PARTY_DOWNLOADS.md`) and built a 2,000-image negatives set.
- Scored all five baselines on it. Used as a held-out test (thresholds fixed on the 680 earlier negatives): no method flags any of the 2,000 photos at its
  zero-false-positive threshold. The set shows the floor for unrelated photographs, not hard cases.
- A methodological slip was caught and fixed the same day (pooling easy negatives into the threshold inflated detection rates); the held-out design is the
  one reported. The Day 7 gate run on the same images will give the gate's false-evidence bound on 2,070 negatives.
- Process notes: the long run survived a laptop sleep (Day 4) and a requested pause and resume (Day 6) because of 100-image checkpoints.

### Day 7 (26-27 Oct 2026): the gate on 2,680 negatives, and the verdict on the SSCD comparison
- Ran the gate on 2,000 held-out photos (0 false evidence, 0 false leads) and on 612 registered distractors each checked without itself (0 false evidence once one
  pixel-identical duplicate pair was identified and set aside; one pair of same-scene photos gave a lead, as designed). On the 680 negatives that set the baselines'
  thresholds the gate has 0 false evidence, 95% upper bound 0.44% (previously 4.2% from 70).
- Result: at that bound the strongest baseline (SSCD) detects 65.4% against the gate's 86.8% evidence rate, so the Day 4 open question is settled in the gate's favour on
  this dataset, with the caveats written into `docs/evaluation/BASELINES.md` (tuning on the dev split, thresholds of the baselines taken from the same negatives, only 70
  independent labelled negatives, different question and a cost of seconds against milliseconds).
- Found by the process: a duplicate image stored twice in the registry (the app's own rule would refuse it). Recorded as a label fix, not a gate error.
- Remaining weaknesses made clearer by the comparison: blur (hashes and SSCD are far better), light AI edits, and the need for an independent hard-negative set.

- 28 Oct (Day 8): added VISION subset (480 JPEGs, 500 MB) and Copydays original+strong (386 files, 269 MB) under dataset_external/ as established replacements for hand-collected platform data. Details in PLAN_LOG.md and THIRD_PARTY_DOWNLOADS.md.

- 28 Oct (Day 8-9 results): gate on real Facebook/WhatsApp copies 100% evidence at normal quality (79% Facebook low); Copydays strong 26% evidence / 74% any claim; MagicBrush AI edits always retrieved, evidence for edits under 5% changed pixels, leads above. New weakness found: false evidence on same-scene shots (3 photos of one hall). See docs/evaluation/EXTERNAL_DATA_RESULTS.md.

- 28 Oct (Day 9 baselines): on real Facebook/WhatsApp copies and AI edits, SSCD/PDQ match or beat the gate's evidence rate; on Copydays strong SSCD 41% vs gate evidence 25.8% / any claim 74.2%. Day 7 claim narrowed to 'the gate wins where geometry matters'. Details: docs/evaluation/EXTERNAL_DATA_RESULTS.md, evidence in docs/evidence/20261028_day9/.

- 28 Oct (flaw test 1): leave-one-out of the 277 external originals: false evidence 3 of 277 (1.1%), all one scene (the three hall photos); 7 harmless leads. First flaw catalogue in docs/evaluation/FLAW_CATALOGUE.md (F1-F6). Survey continues in the agreed order after the user resumes.

- 29 Oct (flaw test 2): degradation ladder, 480 checks: original always retrieved; evidence 100% through resize 35%, JPEG q15, noise sigma 20; blur is the weakest (60/30/3% at 0.1/0.25/0.5% of the long side); resize to 10% 40%. F1 reproduced, no new wrong-work failure. See docs/evaluation/FLAW_CATALOGUE.md.

- 29 Oct (flaw test 3): stacked edits, 300 checks: evidence 78%, lead 18%, no claim 4% (all on one phone's photos), original retrieved 99%. Worst: heavy mix 33%, filtered thumbnail 43%. F1 reproduced, no new wrong-work failure. F9 and F10 added to docs/evaluation/FLAW_CATALOGUE.md.

- 31 Oct (flaw test 4): overlay/collage attacks, 330 checks: overlays on the photo 90-100% evidence; collages are the biggest flaw (photo as 50/25/12% of the canvas found in 70/40/20% of checks). F1 again, nothing new on wrong-work. F11 and F12 added to docs/evaluation/FLAW_CATALOGUE.md.

- 31 Oct (flaw test 5): registry 890 -> 2,890 works: no degradation for single-photo edits, no claim on any of 2,000 extra works over 330 checks; collage retrieval worsens with size (F11 is scale-sensitive). Limits: 3.3x only, easy extras. See docs/evaluation/FLAW_CATALOGUE.md.

- 1 Nov (baselines on survey sets): SSCD/PDQ ~100% on blur, shrink, JPEG, overlays where the gate withholds evidence but still reports a lead; gate far ahead on small crops, heavy stacks, collages; all fail on small insets. Supports a cascade design. See docs/evaluation/FLAW_CATALOGUE.md.

- 1 Nov (flaw test 6): same-scene photographs, three more phones: false evidence on 23 of 210 checks (11.0%, upper bound 15.2%); pairs viewed by eye, all genuinely different shots. F1 resized from 1.1% to about 11% on consecutive same-device shots; the top Phase 2 priority. Descriptive separation (motion residual 1.35 vs 0.04 px) suggests a stricter Tier 1 test, to be validated on fresh data. See docs/evaluation/FLAW_CATALOGUE.md.

- 2 Nov (Phase 2 step 1): F1 candidate rule v2-dev.1 (flow 0.35 px, route-B pixel correlation 0.9, edge correlation 0.95 for flat art): false-evidence checks 65 to 5 of 6,032 in cross-validation (same-scene 11.0% to 1.0%), 97.6% of true Tier 1 kept; implemented behind GATE_CONFIG with v1.3.0 untouched; not yet validated on the blind set. User rule: every claim must be backed by visible proof.
