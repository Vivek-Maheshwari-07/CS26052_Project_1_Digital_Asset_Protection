# Plan to 5 Dec 2026: from working prototype to a credible, benchmarked, deployable system

Day 1 = 25 Oct, Day 42 = 5 Dec (final presentation). That leaves 41 working days at 1 to 2 hours each, about 60 hours of
human time. Long computations run in the background (overnight), so they do not count against that.

This file is self-contained: another agent (for example in Antigravity) can continue from it with no chat history.
Read sections 0 to 2 first, then take the first unchecked item in section 4.

---------------------------------------------------------------------------------------------------

## 0. Where we stand (25 Oct 2026)

**Product.** Digital Asset Provenance: register an original image (fingerprints, SHA-256 hash chain, OpenTimestamps
anchor, PDF certificate); check a suspected copy against the caller's own works and get a graded verdict with evidence
images. React 19 + Vite, FastAPI + MongoDB, CPU-only laptop (about 7 GB RAM, Windows 11, Python 3.13 venv at `backend/venv`).

**Pipeline (`backend/app/gate/`, config `config.yaml` v1.3.0).** G0 normalise, G1 retrieve (CLIP + DINOv2, whole image +
5 crop vectors, 3 query orientations, owner filter), G2 verify (SIFT + MAGSAC, mirrored, coverage and reprojection guards,
ECC fallback for flat art), G3 dense (warp, ECC, colour + tone normalisation, residual, flow, fine-detail correlation on
informative pixels), G4 classify (Tier 1 two routes; Tier 2/3 shadow; lead), G5 evidence images, origin module (reads
C2PA/IPTC). Docs: `docs/technical/GATE_PIPELINE.md`, `docs/technical/DATASET_SPEC.md`, `docs/archive/PIPELINE_STATUS_REPORT.md`,
`docs/archive/IMPLEMENTATION_PLAN_OCT21.md` (specs for baselines, SSCD, frontier: **still valid and not yet executed**).

**Measured (final run `backend/eval/results_gate/20261011_final`, 1,399 test images, 713 registered works):**

| measure | value |
|---|---|
| Tier 1 (pixel evidence) on altered copies | 86.9% of 1,254; scripted 86.5%, byte copies 92.3%, WhatsApp 97.6%; held-out split 85.6% |
| any claim (evidence or lead) | 95.6% |
| false evidence on look-alikes / unrelated | 0 of 70 (95% upper bound 4.2%) |
| latency | median 4.3 s, p95 8.7 s |
| weak spots | blur 25% Tier 1, crop_10 62%, AI edits: light 72% evidence, medium 0% (40% lead), heavy none |

**What the 23 Oct presentation exposed.** No comparison with strong open baselines (SSCD, PDQ) or public benchmarks, so
"how good is it really" had no external answer; thresholds tuned on the same data; a small negative set; privacy and
security gaps; UI text that overstates (twin cards, Mark). This plan closes those, then improves the pipeline where the
failure analysis says it matters most.

## 1. Rules for any agent working here

1. **No git commands of any kind** (no status/add/commit/push) until the user says local work is complete and approves.
2. **Never print or copy secrets.** `backend/.env` holds SMTP credentials.
3. **Never overwrite the user's dataset images.** New data goes to new folders; `dataset/_removed_oversize/` is quarantine.
4. **Do not `pip install opencv-python`** (breaks the headless build). Repair: `pip install --force-reinstall --no-deps opencv-python-headless==4.14.0.94`.
5. **Every download needs the user's explicit yes** (file, source, size). Listed in section 3.
6. **One heavy job at a time** (RAM, CPU). Long runs go in the background with absolute paths and a log file.
7. **Windows + Git Bash quirks:** heredocs with apostrophes break (write scripts with a file tool); Windows Python needs
   Windows paths; background jobs need absolute paths.
8. **Freeze before measuring.** After a result is used for a decision, the config hash is recorded; the blind and test
   sets are run once per frozen config and never used for tuning.
9. **Report faithfully,** including negative results. A worse number changes the claim, not the data.
10. **Disk budget (user's laptop has about 20 GB free).** Ask before any download over 500 MB, and before any
    install or build that writes several GB (for example a local Docker image with torch: build it on the host or CI
    instead). Prefer subsets, resized copies and streaming; delete temporary archives right after extracting; record
    sizes in `docs/report/PROJECT_RECORD.md`. Never delete user data: propose deletions and let the user do them
    (safe candidates are listed in the Day 1 record).
11. Keep code style consistent. Tests: `cd backend && pytest` (about 2.5 min, 114 pass, 4 deselected `-m models`),
    `ruff check app eval tests --select F,E9`, `cd frontend && npx vite build --outDir "$TEMP/fe_check" --emptyOutDir`.

## 2. North star and scorecard

**North star (one sentence for 5 Dec).** *A dispute-grade verification stage for image provenance: it aligns a suspected
copy to a registered original, compares pixels, and returns calibrated, checkable evidence; benchmarked against open
industry baselines on public and blind data, with every limit stated.* Not "most accurate in the industry".

**Scorecard. Targets are hypotheses to test, never promises; whatever the measurement says is what we report.**

| area | today | target on 5 Dec |
|---|---|---|
| external comparison | none | head-to-head with pHash, PDQ, CLIP, DINOv2, SSCD on our set **and** on Copydays (and the Pinterest labelled pairs if obtainable) |
| false-evidence bound | 0 of 70 (bound 4.2%) | 0 of at least 2,000 negatives (bound under 0.15%) |
| blind result | none | one frozen-config run on 30 fresh originals x 6 edits |
| Tier 1 on scripted edits | 86.5% | 90% or better, with zero false evidence |
| blur / 10% crops | 25% / 62% | 60% / 80% or better, or an honest explanation of why not |
| AI edits | light 72%, medium 0% evidence | measured on at least 150 edits from at least 3 editors; localisation shown |
| latency (CPU laptop) | 4.3 s median | 2.5 s median or better |
| calibration | thresholds only | probability of derivation with reliability diagram |
| privacy / security | public files, owner leak, race | private files with signed links, no leaks, no race, rate limits, deletion and export |
| engineering | manual runs | CI green, end-to-end browser tests, load test, one-command reproduction, deployed URL |
| documentation | scattered | model card, data card, threat model, API docs, 6 to 8 page report, 15-slide deck, demo video |

## 3. Downloads and human-only tasks (ask first)

| need | what | approx size | needed by |
|---|---|---|---|
| SSCD weights | Meta `sscd_disc_mixup.torchscript.pt` from `github.com/facebookresearch/sscd-copy-detection` (check the README link and checksum) | about 100 MB | Day 4 |
| `pdqhash` | pip package for Meta's PDQ hash (verify the name) | small | Day 4 |
| negatives | COCO val2017 images (5,000) as extra negatives and distractors, or another open image set | about 0.8 GB | Day 6 |
| Copydays | INRIA Copydays (original + strong set) from `lear.inrialpes.fr/~jegou/data.php#copydays` | check size first | Day 12 |
| Pinterest pairs | the 53,000 human-labelled near-duplicate pairs released with arXiv 2209.08433 (find the link in the paper) | check size first | Day 13, optional |
| matcher weights | LightGlue + DISK (pip `lightglue`) | tens of MB | Day 20 |
| **human data collection** | platform round-trips (Instagram, X, Telegram, Facebook: upload and re-download 30 originals), 30 screen re-photos, 60 AI edits from at least 3 editors (e.g. Photoshop generative fill, Firefly, an online inpainting tool), **30 fresh blind originals** never used before | about 5 hours total | Days 8 to 10 |

**Disk plan (20 GB free).** Expected peak and final footprint: SSCD weights about 0.1 GB; negatives about 1.1 GB peak,
0.3 GB final (download the COCO val2017 archive, keep 2,000 images resized to 1024 px JPEG, delete the archive);
Copydays and the Pinterest pairs only after checking size (skip if over 1 GB); ONNX exports about 0.5 GB; matcher
weights under 0.1 GB; new evaluation runs about 0.55 GB each (mostly regenerable `_work` caches, delete after use);
blind and platform sets under 0.3 GB. Docker images (3 to 5 GB) are built on the host or CI, not locally. Total planned
new use is under 4 GB at the peak. Everything above 500 MB needs a fresh yes first.

## 4. Day-by-day calendar

Format: **day (date): your task (time) / agent task.** Each day ends with the line in `docs/archive/PLAN_LOG.md` updated
(what ran, config hash, result, next). Checkbox each item when done. Days marked buffer absorb slippage; if you are
behind, use them rather than skipping a must-have (marked MUST).

### Phase 0. Reset (Days 1 to 3, 25 to 27 Oct)
- [x] **D1 (25 Oct)**: write the list of questions the experts could not answer and what you were hoping to learn (30 min); confirm the north star; approve downloads for D4 and D6. / Agent: `scripts/reproduce.sh` (one command re-derives every table), `.gitignore` additions (dataset, results, venv, uploads, models, node_modules), CI workflow file (pytest, ruff, vite build; not pushed). **Done 25 Oct: `scripts/reproduce.sh` (verified: reproduces the stored final run with 0 differences), `.github/workflows/ci.yml`, `.gitignore` additions, `docs/report/PROJECT_RECORD.md`.**
- [x] **D2 (26 Oct)** MUST: review the claims-audit table (45 min). / Agent: `docs/evaluation/CLAIMS_AUDIT.md`; fix Mark prompt and replies (real routes only, real tier names, local-LLM privacy wording), twin text and landing claims; remove unsourced competitor numbers and "legal evidence"/"100% precision" style text. **Done 26 Oct: see `docs/evaluation/CLAIMS_AUDIT.md` (23 items fixed), Mark route allowlist (server and client), twin knowledge base rewritten, landing and UI wording; 116 tests pass.**
- [x] **D3 (27 Oct)** MUST: review the diff (45 min). / Agent: security batch 1: per-user lock + per-user SHA-256 uniqueness on registration; duplicate 409 reveals nothing about another creator; rate limits on all `/start` and auth endpoints; tests including the concurrent double registration. **Done 26 Oct (a day early): see `docs/archive/PLAN_LOG.md` Day 3; 126 tests pass.**

### Phase 1. Evidence (Days 4 to 15, 28 Oct to 8 Nov): specs in `IMPLEMENTATION_PLAN_OCT21.md` WS-A, WS-C, WS-G1
- [x] **D4 (28 Oct)** MUST: say yes to SSCD and pdqhash (5 min). / Agent: refactor `registry_entries`, write `eval/baselines_eval.py`, run pHash, PDQ, CLIP, DINOv2 baselines. **Done 26 Oct (two days early), SSCD included: see `docs/evaluation/BASELINES.md`; downloads recorded in `docs/evaluation/THIRD_PARTY_DOWNLOADS.md`.**
- [~] **D5 (29 Oct)** MUST: read the table, write 3 interpretation bullets (30 min). / Agent: add SSCD (plain and 3-orientation), all metrics (AUC, TPR at 1% and 0.1% FPR, top-1, recall at 3, micro average precision), `docs/evaluation/BASELINES.md`. **Agent part done early on 26 Oct (SSCD, all metrics, document); still needed from you: read the table and write 3 interpretation bullets.**
- [x] **D6 (30 Oct)** MUST: approve the negatives download after the size check (5 min; about 0.8 GB archive, see disk plan). / Agent: build `dataset_negatives/` (at least 2,000 images, resized to 1024 px, dedup by hash, never overlapping originals); run baselines on them overnight. **Done 26 Oct (4 days early): 2,000 COCO photos, held-out false-positive test in `docs/evaluation/BASELINES.md`; no baseline flags any of them.**
- [x] **D7 (31 Oct)** MUST: inspect any false evidence the gate produces (30 min). / Agent: `--negatives-from-distractors` and `--negatives-dir` in `gate_eval.py` (exclude_ids in retrieval); run the gate on up to 2,000 negatives in the background (about 15 suspects/min, so split over two nights; resume supported).
- [x] **D8 (28 Oct, done early; established data instead of hand collection: VISION + Copydays, see PLAN_LOG)**: collect platform round-trips and screen re-photos (2 h; see section 3). / Agent: manifest rows and folders `dataset/platform_v2/`.
- [x] **D9 (28 Oct; MagicBrush instead of hand-made edits; gate and baselines done, see EXTERNAL_DATA_RESULTS.md)**: collect 60 AI edits (1.5 h). / Agent: run platform_v2 through baselines and gate; per-platform table.
- [ ] **D10 (3 Nov)** MUST: collect 30 fresh blind originals (1.5 h). / Agent: generate 6 edits per blind original with `make_classical_set.py` into `dataset_blind/`; **do not run it yet**; record its hash and the manifest.
- [ ] **D11 (4 Nov)**: nothing but a 20 min review. / Agent: AI set run; add "edited area %" and a changed-region summary to evidence; AI table.
- [ ] **D12 (5 Nov)**: approve Copydays download after the size check (10 min). / Agent: Copydays harness (registry = originals + distractors, queries = strong set, mAP) for SSCD, DINOv2, our retrieval and the gate.
- [ ] **D13 (6 Nov)** optional: Pinterest pair set if obtainable. / Agent: pair-classification harness (gate verdict versus label; precision and recall).
- [ ] **D14 (7 Nov)** MUST: / Agent: `eval/frontier.py` per `IMPLEMENTATION_PLAN_OCT21.md` WS-C: accuracy at matched false-positive rate versus median latency, one point per stage configuration.
- [ ] **D15 (8 Nov) buffer + review** MUST: read `docs/EVIDENCE_V1.md`, choose pipeline v2 priorities from the failure tables (1 h); send a one-page brief with specific questions to 2 or 3 experts (30 min). / Agent: write `docs/EVIDENCE_V1.md` (tables, figures, honest reading, ranked failure causes).

### Phase 2. Pipeline v2 (Days 16 to 29, 9 to 22 Nov): decide by data, adopt only what measurably helps
- [ ] **D16 (9 Nov)**: review (30 min). / Agent: SSCD retrieval behind `retrieval.backend: clip_dino | sscd | hybrid` (spec: `IMPLEMENTATION_PLAN_OCT21.md` WS-B), offline tests with a stub model.
- [ ] **D17 (10 Nov)**: read the decision (20 min). / Agent: priority-subset evaluation (all non-Tier-1 plus controls); apply the decision rule (retrieval does not drop; Tier 1 on the subset +3 points or crops/screens clearly better; controls stay Tier 1; false evidence stays 0; median latency +0.7 s or less).
- [ ] **D18 (11 Nov)**: review profile (20 min). / Agent: latency work 1: profile stages; verify candidates in order of retrieval strength and **stop at the first Tier 1 with strong margin**; reuse query features; cap SIFT features on the query; measure.
- [ ] **D19 (12 Nov)**: review (20 min). / Agent: latency work 2: export CLIP, DINOv2 and SSCD to ONNX Runtime or OpenVINO on CPU; parity test (cosine at least 0.999 against PyTorch); benchmark; keep only if faster with the same results.
- [ ] **D20 (13 Nov)**: approve matcher weights (5 min). / Agent: **learned fallback matcher** (LightGlue + DISK) run only when SIFT fails and the retrieval lead is strong; behind a flag.
- [ ] **D21 (14 Nov)** buffer: / Agent: evaluate the matcher on blur, small-crop and screen subsets; keep only if it adds Tier 1 without any false evidence; record the latency cost.
- [ ] **D22 (15 Nov)** MUST: / Agent: **blur handling**: estimate the query's blur and compare against a matching-blur version of the original (sharpness-matched residual), plus a blurred-pyramid SIFT attempt; evaluate on the 100 blur images and the siblings.
- [ ] **D23 (16 Nov)**: / Agent: **small crops and overlays**: a denser multi-scale crop grid in retrieval (for example 3 x 3 + centre at two scales) and a containment search; evaluate crop_10 and screenshot_frame; check the index size and latency cost.
- [ ] **D24 (17 Nov)**: / Agent: use `noise_ncc` for near-identical captures (same scene, tripod); enlarge the sibling set (use existing burst pairs and new ones from the platform data); grouped cross-validation; add a rule only if it separates the data without hurting copies.
- [ ] **D25 (18 Nov)**: review reliability plot (30 min). / Agent: **calibration**: a grouped-CV logistic or isotonic model from gate metrics to P(derived); reliability diagram; show "probability" and keep the tier thresholds as the decision; document what the probability means and where it does not apply.
- [ ] **D26 (19 Nov)**: / Agent: full dev-split run of the v2 candidate in the background overnight (about 90 min on 1,200 + extras).
- [ ] **D27 (20 Nov)** MUST: review regressions (45 min). / Agent: compare v1 and v2 per edit and per category; fix regressions; tune thresholds only with grouped CV on dev.
- [ ] **D28 (21 Nov)** MUST: / Agent: **freeze v2** (config hash recorded in `docs/archive/PLAN_LOG.md`); run the held-out test split once; run the 2,000-negative gate run once with the frozen config.
- [ ] **D29 (22 Nov)** MUST buffer: / Agent: run the **blind set once** with the frozen config; record results exactly; no tuning afterwards. If v2 did not beat v1 on the dev split, freeze v1 instead and say so.

### Phase 3. Product, platform, deployment (Days 30 to 37, 23 to 30 Nov)
- [ ] **D30 (23 Nov)** MUST: / Agent: **private files**: remove the static `/uploads` mount; serve media through authenticated endpoints with short-lived signed links; owners only; the public verification page exposes only what a certificate already shows; tests.
- [ ] **D31 (24 Nov)** MUST: review the design (30 min). / Agent: **chain v4**: store `embedding_digest` (SHA-256 of the vector) in the canonical record instead of the 512 floats, bump `PIPELINE_VERSION`, migrate the dev data, keep verification tests; add delete-my-data (image, vectors and features removed, chain keeps the hash entry) and export-my-data.
- [ ] **D32 (25 Nov)**: / Agent: **auth hardening**: short-lived access tokens with refresh in an httpOnly cookie or documented trade-off, CSP and security headers, tightened CORS, uploads validated by content, per-user storage quota; **job state in the database** so restarts do not lose jobs.
- [ ] **D33 (26 Nov)**: / Agent: **features**: check by URL (SSRF-safe: block private and local addresses, size and time limits), batch check (up to 20 images, table of results), **evidence report PDF** (side by side, overlay, heat-map, metrics, plain-language caveats).
- [ ] **D34 (27 Nov)**: review the UI (45 min). / Agent: **subtractions and simplification** (see section 6); evidence-first check page; landing page refreshed from the frozen results.
- [ ] **D35 (28 Nov)** MUST: pick a host (Render, Fly.io, Railway or a VPS) and MongoDB Atlas free tier (30 min). / Agent: Dockerfiles, `docker-compose.yml`, environment documentation, health checks, models baked into the image or fetched on start, HTTPS, deploy and smoke-test.
- [ ] **D36 (29 Nov)**: / Agent: end-to-end browser tests (Playwright): sign up with a seeded verification path, register, check a cropped copy, open evidence, download certificate; load test (Locust or k6: 10 to 20 users) and fix the worst bottleneck; error tracking and structured logs.
- [ ] **D37 (30 Nov) buffer**: use for slippage. If ahead: threat model and `docs/ARCHITECTURE.md`. **The Postgres/Supabase migration is not part of this plan**; the design stays in section 7 as roadmap.

### Phase 4. Package (Days 38 to 42, 1 to 5 Dec)
- [ ] **D38 (1 Dec)** MUST: / Agent: final numbers via `docs/tools/collect_numbers.py`; `frontend/src/data/results.json`; model card, data card, threat model, API reference.
- [ ] **D39 (2 Dec)** MUST: review the report (1 h). / Agent: 6 to 8 page report (IEEE style, reuse `docs/tools/build_report.js`): problem, related work, method, protocol, results (baselines, public benchmark, blind, frontier, calibration), limits, ethics and privacy, future work.
- [ ] **D40 (3 Dec)** MUST: / Agent: 15-slide deck, updated poster numbers (only if the poster needs them), 5-minute demo script, recorded backup demo (screen recording, outside the repo).
- [ ] **D41 (4 Dec)**: rehearse twice with a timer (1.5 h); update `docs/QA_PREP.md`. / Agent: fix wording only; no code changes after noon.
- [ ] **D42 (5 Dec)**: present.

**Hours check.** Human time per day above is 0.3 to 2 hours; the heaviest days are data collection (D8 to D10, about 5 hours) and the report review. Total about 55 to 60 hours.

## 5. Workstream specs not already in `IMPLEMENTATION_PLAN_OCT21.md`

**Negatives (D6, D7).** Source: an open image set (COCO val2017 is the default). Preprocess: dedupe by SHA-256 and by pHash distance, remove anything that is near our originals (pHash and CLIP check), record counts. Use two ways: baselines score all of them as queries against the registry; the gate runs on up to 2,000. The claim to report is "0 of N negatives called evidence, 95% upper bound x%" using Clopper-Pearson (`gate_eval.cp_upper`).

**Platform and AI sets (D8 to D11).** Same manifest format as `dataset/manifest.csv`, with `relation = platform` or `ai_edit`, `platform`/`tool` filled in, `split = test`. Keep one row per file; document the editor, strength and prompt in `notes`. Never mix these into the dev split used for tuning.

**Blind set (D10, D29).** 30 originals never seen by any pipeline version; edits made by the existing script with fixed seeds; manifest and file hashes stored in `docs/archive/PLAN_LOG.md` on D10; run once on D29. Any later run is labelled "post-hoc".

**Short-circuit and ordering (D18).** In `pipeline.py`, order candidates by `dino_sim` then `clip_sim`; process in that order with the existing concurrency; when a candidate is Tier 1 with residual margin, skip the rest unless another candidate has a higher retrieval score by a set margin. Must not change the verdict for any evaluation image beyond the intended ones; check with a diff of two runs.

**Blur-aware comparison (D22).** After alignment, estimate a Gaussian sigma that minimises the residual between a blurred target and the query (search sigma in [0, 4]); report the residual and fine-detail correlation at that sigma. Add a Tier 1 condition only where the estimated sigma is clearly above zero and the other limits hold; keep the guard that siblings do not pass (evaluate on the sibling and hard-negative sets before adopting).

**Calibration (D25).** Features: residual median and p90, changed fraction, flow, fine-detail correlation, inlier count, coverage, tight fraction, `noise_ncc`. Labels: derived or not (by the manifest). Grouped CV by original. Report ECE and a reliability diagram. Store the model coefficients in config; expose `p_derived` in the verdict and say in the UI that it is estimated from our test data.

**Signed media (D30).** Add `GET /api/media/{kind}/{id}` with an owner check, and `signed_url(path, ttl)` using an HMAC of path and expiry with `JWT_SECRET`-derived key (separate key preferred). The front end requests URLs per page; certificates and the public page use explicit public derivatives (re-encoded, no EXIF).

**Chain v4 (D31).** Canonical record keeps: id, owner_name, title, phash, embedding_digest, created_at, prev_hash, user_id, pipeline_version, low_detail. Old records are dev data; migrate by recomputing the chain in a script and re-anchoring. Deletion removes files and vectors but keeps the entry hash; the public page then shows "removed by owner". Document that the chain proves existence of a hash, not possession of the image.

**URL check (D33).** `POST /api/works/check/url`: resolve the host, reject loopback, private, link-local and metadata addresses (also after redirects), HTTPS and HTTP only, 20 MB and 10 s limits, content-type and magic-byte checks, then the normal check job.

**Evidence report PDF (D33).** From the stored check: header (what was compared, grade in plain words), side-by-side, overlay, heat-map, metrics table with plain-language meaning, config hash, pipeline version, and a fixed caveat paragraph ("evidence of derivation, not proof of authorship or of infringement").

## 6. What to add, what to remove

**Add (in order of value):** baselines and benchmarks; larger negatives; blind set; calibration; speed; blur and crop fixes; private media; chain v4 with deletion; URL check; batch check; evidence report PDF; CI, end-to-end tests, load test; deployment; model/data cards and threat model.

**Remove or demote:**
- Mark's wake-word and voice: off by default behind a flag (privacy wording, maintenance); keep the text copilot only if it is stable.
- The 3D twin scenario cards (hand-written metrics): replace with the film plus an accurate "how it works" page generated from the real config.
- The Discover feed of placeholder works: remove, or label as a sample gallery and keep out of the main navigation.
- Tier 2 and Tier 3 labels in the UI while they are in shadow mode (show only evidence, lead, nothing).
- The classic fused score as a headline in results (keep it as a secondary signal only).
- Any "legal", "100%", "unforgeable", "most accurate" wording anywhere.

## 7. Deferred (after 5 Dec)

1. **Postgres + Supabase migration** (about 3 weeks): Postgres for users, works, checks, chain entries, jobs; pgvector (exact owner-scoped scan for checks; HNSW only for the global duplicate check; halfvec); Supabase Auth with a custom SMTP sender; private storage with signed URLs; chain append under a row lock with a unique `prev_hash`; batch Merkle roots anchored hourly; jobs table + queue + realtime progress. Port is accepted only if `gate_eval` parity holds (retrieval within 0.3 points, no new false evidence, database time under 50 ms).
2. Discovery of copies on the web (integrate an existing reverse-image index first).
3. Active image indexing at registration (perturb to improve later retrieval).
4. Identity verification and a dispute flow for first-registration conflicts; legal review of what the timestamp proves.
5. Writing C2PA manifests on export; watermarking.
6. A trained localiser for AI edits as a separate evidence source.

## 8. Risks and fallbacks

| risk | likelihood | fallback |
|---|---|---|
| SSCD beats our retrieval | medium | adopt SSCD or hybrid retrieval and keep our verifier: the cascade is the contribution |
| Gate gets slower or less safe after v2 changes | medium | keep v1 as the frozen result; report v2 as an experiment |
| New false evidence appears on the larger negatives | low to medium | inspect, report, show the bound; do not tune on the negatives you report |
| A download is unavailable | low | skip Copydays or the Pinterest pairs; keep the negatives and the blind set |
| CPU contention slows runs | high | one heavy job at a time; subsets with `--only-files`; overnight runs |
| Time overrun | high | cut order: Pinterest pairs, learned matcher, URL/batch check, load test, ONNX; never cut baselines, negatives, blind set, freeze, report |
| Usage limit on the assistant | medium | this file plus `docs/archive/PLAN_LOG.md` make any agent able to continue |
| Deployment trouble | medium | demo from the laptop (pre-registered works, warm backend) with the recorded video as backup |

## 9. Daily routine (about 20 minutes of your 1 to 2 hours)

1. Read the last entry in `docs/archive/PLAN_LOG.md` and check the overnight run's log.
2. Do the day's human task from section 4.
3. Tell the agent the day number; it executes the agent task, runs tests, updates the checkbox and the log.
4. Before bed, start the background run listed for the next day, if any.

## 10. Starter prompt for the next agent

> You are continuing the Digital Asset Provenance project in `C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset`.
> Read `docs/archive/PLAN_DEC5.md` fully, then `docs/archive/IMPLEMENTATION_PLAN_OCT21.md`, `docs/technical/GATE_PIPELINE.md` and
> `backend/eval/gate_eval.py`. Follow section 1 (no git, no secrets, no dataset overwrites, ask before downloads, one
> heavy job at a time, freeze before measuring). The user will tell you the day number; do that day's agent task, run
> the tests, tick the checkbox in section 4 and append to `docs/archive/PLAN_LOG.md`. Report results faithfully, including
> negative ones.


