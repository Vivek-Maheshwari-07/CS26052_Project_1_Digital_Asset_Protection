# Disclosure of AI tools and open-source components

ActTrident AI Hackathon 2026 allows AI tools and open-source technologies if their use is disclosed and the team can explain
the implementation. This page lists both. DRAFT: the team fills in the sections marked TEAM before submission.

## 1. AI assistants used to build the project

| Tool | What it was used for | How its output was checked |
|---|---|---|
| Claude (Anthropic), through Claude Code | Writing and refactoring code (backend, gate pipeline, frontend), tests, evaluation scripts, documentation, decks and reports; running the evaluations and analysing the stored results | Every change ran against the automated test suite (210 backend tests at the time of writing), lint and a frontend build; every number in the documents is produced by a script from stored results and can be re-derived (`scripts/reproduce.sh`, `backend/eval/`) |
| TEAM: any other assistant used (e.g. ChatGPT, Gemini, Copilot) | TEAM | TEAM |

Design decisions (what the system may claim, the evidence grades, the sealed-test protocol, the deployment choice of gate
v2.0.0, the derivative-permission model) were made by the team; the reasoning and the alternatives considered are recorded in
`docs/archive/PLAN_LOG.md` and `docs/report/FINAL_REPORT.md`.

## 2. AI used to make test data

- **Google Gemini** made 75 AI-edited versions (light, medium, heavy) of our own originals, used as development test data.
- **MagicBrush** (CC BY 4.0) supplied 72 real AI edits, used as held-out test data.
These images are test inputs only; none is part of the product.

## 3. AI models inside the product

| Model | Role | Licence / source |
|---|---|---|
| OpenCLIP ViT-B/32 | Search: finds candidate originals (semantic similarity) | open weights |
| DINOv2-small (Meta) | Search: finds candidate originals (structural similarity), crop and tile vectors | Apache 2.0 |
| Qwen 2.5 1.5B via Ollama (local, optional) | Mark, the help assistant; it never grades or influences a verdict | Apache 2.0 |
| SSCD (Meta) | Baseline for comparison only, not in the product | see `docs/evaluation/THIRD_PARTY_DOWNLOADS.md` |

The grade itself (Evidence, Likely edited copy, Lead, Nothing) is decided by geometry (SIFT + MAGSAC) and pixel measurements
under fixed rules in a versioned file (`backend/app/gate/config_v2_1.yaml`), not by a neural network.

## 4. Main open-source libraries

FastAPI, Motor/MongoDB, PyTorch, OpenCV, Pillow, NumPy, c2pa-python, OpenTimestamps, fpdf2, qrcode; React, Vite, Three.js
(@react-three/fiber, drei), Lenis. Full lists: `backend/requirements.txt`, `frontend/package.json`.

## 5. Who understands which part (TEAM)

| Area | Team member who can explain it |
|---|---|
| Gate pipeline, thresholds, evaluation and benchmarks | TEAM |
| Backend API, registry, security, reviews and permissions | TEAM |
| Frontend, evidence viewer, demo | TEAM |
| Deployment | TEAM |
