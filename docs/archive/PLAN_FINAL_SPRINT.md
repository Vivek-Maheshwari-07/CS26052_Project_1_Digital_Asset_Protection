# Final sprint plan (9 Nov to 5 Dec 2026)

Purpose: finish the project as a defensible, deployed, demo-ready system for the final presentation on **5 Dec 2026**, using that presentation as the stepping stone for the decision on the project's future. Everything after 5 Dec is paused until then.

Decisions already taken (9 Nov): wrap up within 7-10 days of development, then tests and recording, then deployment; every claim the system makes must be backed by visible proof (no non-pixel "strong match" grade: blurred or shrunk copies stay leads with a visible side-by-side); the blind set (VISION, four untouched phones, 320 photos) is sealed until the frozen run.

## What the presentation must show (the headline)
1. **A working deployed system** and a live demo with a recorded fallback: register a work, check a cropped copy, a screenshot, a WhatsApp copy, a same-scene photograph (a *lead*, not a proof) and a collage; open the evidence; download the certificate; verify it publicly.
2. **One honest table, v1.3.0 against frozen v2, on the sealed blind set:** false evidence, copies detected as evidence, any claim, median latency. Plus the baseline comparison (SSCD, PDQ) and the flaw catalogue as the "known limits" slide.
3. **The method:** measured false-claim bounds, a sealed blind run, every failure catalogued.

## Window 1: development, 10 to 16 Nov (7 days, about 1-2 h of your time per day)
| Day | Agent work | Your part |
|---|---|---|
| D1 Tue 10 Nov | Resume and finish the paused queue run (about 20 min); run the tile-variant study (retrieval only, idle machine, about 10 min); **choose the tile setting** by a rule fixed now: the cheapest variant that keeps at least 90% of the collage recovery, else an explicit "deep check" on demand; audit that **every claim (evidence and lead) carries a visible proof** (overlay, side-by-side, measured numbers) in the API, UI and certificate; fix gaps | read the tile result (10 min) |
| D2 Wed 11 Nov | Latency quick wins (verify candidates in order and stop at the first strong Tier 1; reuse query features), checked by a **diff of verdicts** on stored runs; assemble the v2 candidate; start the **full main-dataset run under v2 in the background overnight** (about 2 h) | none |
| D3 Thu 12 Nov | Read the main-dataset regression (per edit and per category, v1.3.0 against v2); fix regressions; **adoption rule:** v2 is frozen only if false evidence is not higher, any-claim is not lower, and latency is inside the budget (median under 6 s on the deployed path); otherwise v1.3.0 stays and we say so. **Freeze** (config hash in `PLAN_LOG.md`). Generate the seeded blind edits (not run, not looked at) | approve the freeze (10 min) |
| D4 Fri 13 Nov | Run the **sealed blind set once**, the 2,000-photograph unrelated gate run once and the held-out split once, all with the frozen config (background, about 3-4 h); no tuning afterwards. Meanwhile product: **private files** (no static uploads, owner-only authenticated media), **job state in the database** (restarts do not lose jobs) | none |
| D5 Sat 14 Nov | Product: evidence-first check page, **evidence report PDF** (side by side, overlay, metrics, plain-language caveats and the limits), landing page refreshed from the frozen numbers, remove or hide features that are not in the demo path | review the check page and the report (45 min) |
| D6 Sun 15 Nov | Numbers to the documents: `collect_numbers.py` to `results.json`; the 6-8 page report (problem, method, protocol, baselines, blind result, limits, ethics); model card and data card; update the deck, poster and Q&A sheet; the flaw catalogue becomes the "limits" section | read the report (1 h) |
| D7 Mon 16 Nov | Code freeze: full test suite, lint, security headers and rate limits check, Dockerfiles and compose written; buffer for slippage | decide cuts if behind |

## Window 2: tests and recording, 17 to 19 Nov (3 days, the insurance against later failures)
| Day | Work |
|---|---|
| T1 Tue 17 Nov | End-to-end browser tests (sign up, register, check a cropped copy, open evidence, download certificate, public verify); a light load test (10 to 20 users) and fix only the worst bottleneck; fix the top three bugs only |
| T2 Wed 18 Nov | **Seed the demo**: registered works and prepared suspects (cropped copy, screenshot, WhatsApp copy, same-scene lead, collage); record the demo (full cut, a 90-second cut, a silent backup cut), screenshots, sample certificates; back up the demo database |
| T3 Thu 19 Nov | Full rehearsal with the Q&A sheet (including the honest "what it cannot do" answers); build the **fallback pack**: recorded video, local build that runs on your laptop without internet, static results page, sample PDF certificates |

## Window 3: deployment and polish, 20 to 29 Nov (7-10 days)
| Days | Work |
|---|---|
| 20-21 Nov | Pick the host and MongoDB Atlas free tier **(your decision and your accounts: I cannot create accounts or enter credentials)**; deploy with Docker (models baked into the image or fetched on start, HTTPS, health checks) |
| 22-23 Nov | Smoke test the deployed system with the demo script; fix deployment-only problems (cold start, memory, model download time, CORS, storage) |
| 24-25 Nov | Security and reliability pass on the deployed system (rate limits, signed links, secrets not in the repo, backups); load test once on the deployment |
| 26-27 Nov | Final UI polish; final report, deck and poster proofread against `results.json`; second rehearsal |
| 28-29 Nov | Reserve for slippage; if ahead: threat model and `ARCHITECTURE.md` |

Buffer 30 Nov to 4 Dec: printing, last rehearsal, a day without changes before the presentation (**code freeze on 29 Nov**).

## The cut list (cut in this order if time runs short)
1. SSCD cascade and the learned matcher (LightGlue), ONNX, calibration: dropped now, listed as roadmap.
2. URL check, batch check, delete-my-data, chain v4: roadmap.
3. Evidence PDF extras beyond side-by-side, overlay, metrics and caveats.
4. The 2,000-photograph unrelated gate run (replace by 600 and say so).
Never cut: the sealed blind run, visible proof on every claim, the fallback pack, the limits slide.

## Risks and answers
- **Laptop heat or power** during long runs: every run is checkpointed and resumable; pause on request.
- **CPU latency on the host** (3 to 8 s per check): say so, show a progress state, never fake it; the recorded demo covers a slow moment.
- **Wi-Fi or host failure on the day:** the local build and the recorded video.
- **v2 does not beat v1:** freeze v1.3.0 and present the flaw catalogue and the candidate rule as results; this is still a strong outcome.
- **Disk (about 15 GB free):** delete each finished run's regenerable `_work` folder; keep results and checksums.

## What I need from you
D1: nothing but ten minutes to read the tile result. D3: approve the freeze. D5 and D6: review the check page and the report. By 20 Nov: choose the host and create the accounts. Everything else I run, record and log in `PLAN_LOG.md` and the evidence folder; no git commands until you say the local work is complete.

## Status, 12 Nov 2026 (late evening)
Done: pipeline frozen (v2.0.0), sealed blind run, decision B, baselines on the blind set, display-only caveat and capture times, landing page numbers and a "sealed test" section from stored results, private signed image links, security headers, finished-job persistence, Dockerfiles and compose (written, not built), `docs/deployment/DEPLOYMENT.md`, final report draft (`FINAL_REPORT.md` and PDF), model card, data card. Fast suite: 163 passed.
Open, in order: (1) deck, poster and Q&A sheet refreshed from `results.json` and the report (the existing pptx files predate the blind run); (2) evidence-first check page review and the evidence report PDF with caveats; (3) lint; (4) tests and demo recording (17 to 19 Nov); (5) Docker build and deployment (needs the user's OK for the roughly 1.5 GB build, and the host and Atlas decisions by about 20 Nov).
