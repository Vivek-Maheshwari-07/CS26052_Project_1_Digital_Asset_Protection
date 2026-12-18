> **Live app:** https://cs-26052-project-1-digital-asset-pr.vercel.app (frontend on Vercel; signing in, registering and checking need the backend running, see [Getting started](#getting-started))
>
> **Demo video (under 5 min):** https://drive.google.com/drive/folders/1Ir43a32N3u5Dv5ZKGwEIn0MMbfImBUgR
>
> **ActTrident AI Hackathon 2026, Round 2:** architecture [docs/technical/ARCHITECTURE.md](docs/technical/ARCHITECTURE.md) · testing and benchmarks [docs/evaluation/TESTING_AND_BENCHMARKS.md](docs/evaluation/TESTING_AND_BENCHMARKS.md) · AI use disclosure [docs/report/AI_USE_DISCLOSURE.md](docs/report/AI_USE_DISCLOSURE.md) · video script [docs/presentation/VIDEO_SCRIPT.md](docs/presentation/VIDEO_SCRIPT.md)

<div align="center">

<img src="frontend/public/favicon.svg" alt="Provenance logo" width="72" height="72">

# Provenance: Digital Asset Protection

**Prove it's yours, even after it's edited.**

Register an original image, check a suspected copy against it, and get evidence that a person can inspect and verify. You don't get a black-box similarity score.

[![CI](https://github.com/Vivek-Maheshwari-07/CS26052_Project_1_Digital_Asset_Protection/actions/workflows/ci.yml/badge.svg)](https://github.com/Vivek-Maheshwari-07/CS26052_Project_1_Digital_Asset_Protection/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-7-47A248?logo=mongodb&logoColor=white)
![Tests](https://img.shields.io/badge/tests-228%20passing-brightgreen)

<img src="docs/screenshots/landing.png" alt="Provenance landing page" width="900">

</div>

**ActTrident AI Hackathon 2026, Round 2 "Engineer & Secure".**

| Round 2 deliverable | Where |
|---|---|
| System architecture | [docs/technical/ARCHITECTURE.md](docs/technical/ARCHITECTURE.md) |
| Installation | [Getting started](#getting-started) |
| Testing and benchmark evidence | [docs/evaluation/TESTING_AND_BENCHMARKS.md](docs/evaluation/TESTING_AND_BENCHMARKS.md) |
| AI tools used (disclosure) | [docs/report/AI_USE_DISCLOSURE.md](docs/report/AI_USE_DISCLOSURE.md) |
| Final report | [docs/report/FINAL_REPORT.md](docs/report/FINAL_REPORT.md) |

---

## Contents
- [The problem](#the-problem)
- [What Provenance does](#what-provenance-does)
- [Features](#features)
- [How a check works](#how-a-check-works)
- [Results](#results)
- [Screenshots](#screenshots)
- [Tech stack](#tech-stack)
- [Architecture](#architecture)
- [Getting started](#getting-started)
- [Configuration](#configuration)
- [Testing and quality](#testing-and-quality)
- [Deployment](#deployment)
- [Project structure](#project-structure)
- [API overview](#api-overview)
- [Known limits](#known-limits)
- [Documentation](#documentation)
- [Team](#team)

## The problem
Artists and photographers often find their work reposted after it has been cropped, mirrored, filtered or run through WhatsApp compression. Two kinds of tools are common, and both fall short:

- **File hashes** (SHA-256) change completely after any edit, so they miss every edited copy.
- **AI similarity scores** (CLIP and similar models) say two images "look alike". They can't tell a copy from a different photo of the same scene, and a number such as `0.93` proves nothing to a person.

## What Provenance does
1. **Register.** The original is fingerprinted and appended to a SHA-256 hash chain. The chain is timestamped in the Bitcoin blockchain through OpenTimestamps, and you get a 2-page PDF certificate with a QR code.
2. **Check.** A suspected copy is compared only with **your own** registered works. The verification gate finds candidates, aligns the copy onto the original (SIFT + MAGSAC), compares the pixels and grades the result.
3. **Evidence.** The result is **Evidence** only when the aligned pixels agree. Anything weaker is a **Lead** for a person to review. The evidence page shows the proof: aligned overlay, difference heat-map, changed regions and matched points. It can also be exported as a PDF report.
4. **Verify.** Every work has a public page (`/verify/<id>`), linked from the certificate's QR code. It re-checks the record and offers `record.json` and the `.ots` proof, so anyone can verify the registration without trusting this server.

## Features
| Area | What you get |
|---|---|
| **Fingerprinting** | File SHA-256, perceptual hash, CLIP and DINOv2 embeddings, SIFT keypoints |
| **Tamper-evident registry** | Append-only SHA-256 hash chain, re-verified on the dashboard and the public page |
| **Trusted timestamp** | OpenTimestamps anchoring in Bitcoin, independently verifiable with the `ots` client |
| **Verification gate** | Retrieve, then align (SIFT + MAGSAC homography), then compare pixels, then grade (Evidence / Likely edited copy / Lead / No match) |
| **Explainable evidence page** | Side by side, slider, overlay, heat-map, changed regions, matched points, capture times, printable PDF |
| **Certificates** | 2-page PDF with a QR code that links to the public verify page |
| **Owner review** | If an upload lines up with another creator's registered work, that owner's per-work setting decides: **Ask me** (default: the upload is held and the owner approves or rejects it), **Allow with credit** (registered and marked "derived from"), or **Don't allow** (refused). An exact copy is always refused, a different photo of a similar scene registers normally, and the uploader never learns who the owner is |
| **AI-content policy** | A file whose own signed metadata (C2PA / IPTC) says it is AI-generated is not registered as an original unless the creator confirms; it is then labelled AI-generated (`AI_DECLARED_POLICY`: `block`, `label` or `off`) |
| **Live progress** | Register and check run as background jobs with a streamed, step-by-step pipeline view |
| **Security** | bcrypt passwords, email OTP sign-up and reset, JWT sessions, rate limits, signed expiring image links, security headers |
| **Mark (assistant)** | In-app helper that answers from measured results and runs app commands. It can use a small local model (Ollama) when one is available |
| **Learn the system** | Guided tour with presenter mode, a 90-second tutorial film, a 3D "evidence board", and a "Try to fool it" lab |
| **Booth mode** | Guest sessions for exhibitions: visitors upload edited copies and see whether the gate catches them |

## How a check works
```mermaid
flowchart LR
    A[Suspected copy] --> B[Normalise<br/>orientation, colour, borders]
    B --> C[Retrieve candidates<br/>pHash + CLIP + DINOv2]
    C --> D[Align<br/>SIFT + MAGSAC]
    D --> E[Compare pixels<br/>residual + dense flow]
    E --> F{Grade}
    F -->|aligned pixels agree| G[Evidence]
    F -->|AI-style edit, structure agrees| H[Likely edited copy]
    F -->|similar, not proven| I[Lead for review]
    F -->|nothing found| J[No match]
```
The full step-by-step description is in [docs/technical/GATE_PIPELINE.md](docs/technical/GATE_PIPELINE.md).

## Results
The **sealed blind test** used 1,400 checks on photographs that were never used to build or tune the system. The protocol was written before the run, and the test was run once ([protocol](docs/evaluation/BLIND_PROTOCOL.md), [results](docs/evaluation/BLIND_RESULTS.md)).

| Measure | Result |
|---|---|
| Real Facebook and WhatsApp copies shown as evidence | **151 of 160** |
| Original found inside collages | **105 of 120** |
| Unrelated photographs wrongly claimed | **0 of 2,000** |
| Near-identical same-scene frames wrongly called evidence (a stated limit) | 6 of 160 |
| Median check time on a laptop CPU | **4.2 s** |

Every number is regenerated by script from stored, checksummed runs (`docs/evidence/`). The gate is compared with pHash, PDQ, CLIP, DINOv2 and SSCD in [docs/evaluation/BASELINES.md](docs/evaluation/BASELINES.md).

## Screenshots
| Dashboard | Check result |
|---|---|
| <img src="docs/screenshots/dashboard.png" alt="Dashboard"> | <img src="docs/screenshots/check-result.png" alt="Check result"> |
| **Evidence page: verdict first** | **Evidence page: the proof** |
| <img src="docs/screenshots/evidence-verdict.png" alt="Evidence verdict"> | <img src="docs/screenshots/evidence-proof.png" alt="Evidence proof"> |
| **Tutorial film** | **Sign in** |
| <img src="docs/screenshots/tutorial.png" alt="Tutorial"> | <img src="docs/screenshots/sign-in.png" alt="Sign in"> |

<p align="center">
  <img src="docs/screenshots/mobile-landing.png" alt="Mobile landing" width="220">
  &nbsp;&nbsp;
  <img src="docs/screenshots/mobile-evidence.png" alt="Mobile evidence page" width="220">
</p>

## Tech stack
| Layer | Technology |
|---|---|
| **Frontend** | React 19, Vite 8, React Router 7, Three.js with React Three Fiber (3D board), Lenis (smooth scroll), oxlint |
| **Backend** | Python 3.13, FastAPI, Uvicorn, Pydantic Settings, Motor (async MongoDB) |
| **Computer vision and ML** | OpenCV (SIFT, MAGSAC), PyTorch (CPU), OpenCLIP (CLIP), Hugging Face Transformers (DINOv2), ImageHash, scikit-image |
| **Provenance** | SHA-256 hash chain, OpenTimestamps (Bitcoin), C2PA metadata reading, fpdf2 certificates, QR codes |
| **Database** | MongoDB 7 |
| **Auth and security** | bcrypt, PyJWT, email OTP over SMTP, per-user and per-IP rate limits, HMAC-signed media links |
| **Testing** | pytest, pytest-asyncio, mongomock-motor (228 tests: 224 offline + 4 that load model weights) |
| **DevOps** | Docker, Docker Compose, nginx, Caddy (automatic HTTPS), GitHub Actions CI, Vercel |

## Architecture
```mermaid
flowchart TB
    subgraph Browser
        UI[React SPA<br/>Vite build]
    end
    subgraph Backend[FastAPI service]
        API[REST API<br/>auth · works · checks · jobs · public]
        GATE[Verification gate<br/>retrieve · align · compare · grade]
        FP[Fingerprinting<br/>SHA-256 · pHash · CLIP · DINOv2 · SIFT]
        REG[Hash-chained registry]
        CERT[Certificates + QR]
    end
    DB[(MongoDB)]
    FS[(Private uploads<br/>signed links)]
    OTS[OpenTimestamps<br/>Bitcoin]
    UI -- JSON + Bearer token --> API
    API --> GATE --> FP
    API --> REG --> DB
    API --> CERT
    API --> FS
    REG --> OTS
```

## Getting started

### Prerequisites
- **Python 3.13** and **Node.js 22**
- **MongoDB** on `mongodb://localhost:27017` (a local install, or `docker compose up -d mongo`)
- About **3 GB of free RAM**. The backend keeps CLIP and DINOv2 in memory. The first start downloads the weights once (about 450 MB for CLIP and DINOv2).

### 1. Clone
```bash
git clone https://github.com/Vivek-Maheshwari-07/CS26052_Project_1_Digital_Asset_Protection.git
cd CS26052_Project_1_Digital_Asset_Protection
```

### 2. Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # then set JWT_SECRET (and SMTP_* to e-mail sign-up codes)
GATE_CONFIG=config_v2_1.yaml uvicorn app.main:app --reload --port 8000
```
On Windows PowerShell, set the variable first: `$env:GATE_CONFIG="config_v2_1.yaml"`.
Run the server from the `backend/` folder so that `backend/.env` is loaded. The first start downloads the model weights (about 1.5 GB). The API answers at http://localhost:8000/health, and interactive API docs are at http://localhost:8000/docs.

### 3. Frontend
```bash
cd frontend
npm install
npm run dev                       # http://localhost:5173 (proxies /api to :8000)
```

### Or everything with Docker
```bash
cp backend/.env.example backend/.env   # set JWT_SECRET
docker compose up --build              # app on http://localhost:8080, API on :8000
```

## Configuration
Backend settings live in `backend/.env` (template: [`backend/.env.example`](backend/.env.example)). Never commit the real file.

| Variable | Purpose |
|---|---|
| `MONGO_URI`, `MONGO_DB` | Database connection |
| `JWT_SECRET` | Signs sessions and image links. Use a long random value |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `EMAIL_FROM` | Sends sign-up and reset codes. If `SMTP_HOST` is empty, the code is printed to the console |
| `DEV_SHOW_OTP` | Shows the sign-up code on the page when no mail server is set (local demos only) |
| `FRONTEND_ORIGIN` | Exact public address of the frontend (CORS) |
| `PUBLIC_BASE_URL` | Public address used in certificates and QR codes |
| `GATE_CONFIG` | Gate version: `config_v2_1.yaml` (deployed), `config_v2.yaml` (frozen, sealed test) |
| `AI_DECLARED_POLICY` | What registration does with self-declared AI images: `block` (default), `label` or `off` |
| `GATE_ENABLED` | Set `false` to turn the verification gate off |
| `BOOTH_MODE` | Turns on guest booth sessions for exhibitions |

Frontend build variables (`frontend/.env.example`): `VITE_API_URL` (backend address the browser should call), `VITE_ENABLE_MARK=0` (hides the assistant), `VITE_SHOW_SAMPLES=1` (shows the sample library).

## Testing and quality
```bash
cd backend && pytest -m "not models"   # 224 offline tests, about 2 minutes
cd backend && pytest -m models         # the 4 tests that load the real CLIP / DINOv2 weights
cd frontend && npm run lint && npm run build
```
CI ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) runs backend lint (ruff) and the offline tests, plus frontend lint and build, on every push and pull request.

The tests cover the hash chain, fingerprints, gate grading and the frozen-config guard, authentication and OTP, rate limits, private media links, booth sessions, owner reviews and the API end to end.

## Deployment
| Route | Cost | Guide |
|---|---|---|
| **Vercel** (frontend) + any Docker host with 3 GB or more (backend) + MongoDB Atlas | Frontend free | [frontend/README.md](frontend/README.md), [docs/deployment/DEPLOY_HF.md](docs/deployment/DEPLOY_HF.md) |
| One Linux server with automatic HTTPS (Docker Compose + Caddy) | Free on Oracle Cloud Always Free | [docs/deployment/DEPLOY_ORACLE.md](docs/deployment/DEPLOY_ORACLE.md) |
| Your own computer shared through a Cloudflare quick tunnel | Free, no account | [docs/deployment/DEPLOY_TUNNEL.md](docs/deployment/DEPLOY_TUNNEL.md) |
| Local stack | Free | [docs/deployment/DEPLOYMENT.md](docs/deployment/DEPLOYMENT.md) |

**Vercel setup:** import the repository, set **Root Directory** to `frontend`, and set `VITE_API_URL` to the public backend address. [`frontend/vercel.json`](frontend/vercel.json) already handles the build, the client-side routing and the security headers. Without a running backend, only the public pages work (landing, tutorial, board). Login, register and check need the API.

## Project structure
```
.
├── backend/                  FastAPI service (Python 3.13)
│   ├── app/
│   │   ├── api/              REST routes: auth, register, check, jobs, public, reviews, booth, mark
│   │   ├── gate/             Verification gate: retrieve → align → compare → grade, frozen YAML configs
│   │   ├── fingerprint/      pHash, CLIP / DINOv2 embeddings, combined scoring
│   │   ├── registry/         SHA-256 hash chain
│   │   ├── proof/            OpenTimestamps anchoring
│   │   ├── certificate/      PDF certificates with QR codes
│   │   └── main.py           App factory, routers, security headers
│   ├── tests/                228 tests (pytest): 224 offline + 4 with model weights
│   ├── eval/                 Dataset builders, gate and baseline evaluation, stored run summaries
│   ├── Dockerfile
│   └── requirements.txt      (requirements-eval.txt for evaluation only)
├── frontend/                 React 19 + Vite single-page app
│   ├── src/
│   │   ├── pages/            Landing, Dashboard, Register, Check, Evidence, Verify, Board, Booth, ...
│   │   ├── components/       Shared UI: pipeline view, tour, tutorial film, 3D board, Mark assistant
│   │   ├── api/client.js     API client
│   │   ├── data/             Measured results shown in the app
│   │   └── lib/              Formatting, hashing, job polling, motion helpers
│   ├── vercel.json           Vercel build, rewrites and headers
│   └── Dockerfile, nginx.conf
├── deploy/                   Caddyfile, server setup, Hugging Face and tunnel scripts
├── docs/                     Documentation (start at docs/README.md)
│   ├── report/               Final project report (.md, .docx, .pdf)
│   ├── technical/            Gate pipeline, model card, data card, dataset spec
│   ├── evaluation/           Blind test, baselines, external data, audits, flaw catalogue
│   ├── deployment/           Deployment guides
│   ├── presentation/         Decks, poster, demo script, Q&A
│   ├── screenshots/          Screenshots used in this README
│   ├── evidence/             Checksummed run outputs behind every reported number
│   ├── figures/              Figures for the report and decks
│   ├── tools/                Scripts that build the report, decks and number tables
│   └── archive/              Planning history and working notes (records only)
├── scripts/                  reproduce.sh (re-derive reported tables), board asset builder
├── docker-compose.yml        Local stack: MongoDB + backend + frontend
├── docker-compose.prod.yml   One-server stack with automatic HTTPS (Caddy)
├── docker-compose.tunnel.yml Local stack shared through a Cloudflare quick tunnel
└── .github/workflows/ci.yml  Continuous integration
```
Datasets, model weights, user uploads, `.env` files and raw run caches stay out of git. Scripts can regenerate them.

## API overview
All routes are under `/api`. Interactive documentation is served at `/docs` (Swagger UI).

| Group | Endpoints |
|---|---|
| Auth | `POST /auth/signup/start`, `POST /auth/signup/verify`, `POST /auth/otp/resend`, `POST /auth/login`, `POST /auth/password/forgot`, `POST /auth/password/reset`, `GET /auth/me`, `GET /auth/availability` |
| Works | `POST /works/register/start` (background job), `GET /works`, `PATCH /works/{id}/derivatives`, `GET /works/{id}/certificate` |
| Checks | `POST /works/check/start` (background job), `GET /checks`, `GET /checks/{id}`, `GET /jobs/{job_id}` |
| Public verify | `GET /public/works/{id}`, `GET /public/works/{id}/record.json`, `GET /public/works/{id}/proof.ots`, `GET /registry/status` |
| Reviews | `GET /reviews/incoming`, `GET /reviews/outgoing`, `POST /reviews/{id}/approve`, `POST /reviews/{id}/reject`, `GET /reviews/notices` |
| Booth and assistant | `GET /booth`, `POST /booth/session`, `GET /booth/score`, `POST /booth/attempts`, `POST /mark/chat` |

### Verify a registration yourself
```bash
sha256sum record-<id>.json            # equals the registry hash on the certificate
pip install opentimestamps-client
ots upgrade record-<id>.json.ots      # after Bitcoin has confirmed it (a few hours)
ots verify  record-<id>.json.ots
```

## Known limits
These are stated, not hidden:
- A certificate proves **when** a file was registered, not **who** created it.
- Pixel agreement can't always tell a copy from a nearly identical frame shot moments apart (6 of 160 in the blind test). The evidence page shows capture times for this reason.
- Checks compare against your own registered works only. This is not a web-wide search.
- Rate limits and running jobs live in one backend process, so run one worker.

Every flaw found and its status is in [docs/evaluation/FLAW_CATALOGUE.md](docs/evaluation/FLAW_CATALOGUE.md).

## Documentation
| Read | For |
|---|---|
| [docs/README.md](docs/README.md) | Full documentation index |
| [docs/report/FINAL_REPORT.md](docs/report/FINAL_REPORT.md) | Project report |
| [docs/technical/ARCHITECTURE.md](docs/technical/ARCHITECTURE.md) | System architecture: components, flows, data, security, deployment |
| [docs/technical/GATE_PIPELINE.md](docs/technical/GATE_PIPELINE.md) | How the verification gate works |
| [docs/evaluation/TESTING_AND_BENCHMARKS.md](docs/evaluation/TESTING_AND_BENCHMARKS.md) | All test and benchmark evidence in one place |
| [docs/evaluation/BLIND_RESULTS.md](docs/evaluation/BLIND_RESULTS.md) | Sealed blind test results |
| [docs/technical/MODEL_CARD.md](docs/technical/MODEL_CARD.md), [docs/technical/DATA_CARD.md](docs/technical/DATA_CARD.md) | Model and data cards |
| [docs/presentation/DEMO_SCRIPT.md](docs/presentation/DEMO_SCRIPT.md) | Live demo script |
| [docs/presentation/VIDEO_SCRIPT.md](docs/presentation/VIDEO_SCRIPT.md) | Round 2 demo video script |
| [docs/report/AI_USE_DISCLOSURE.md](docs/report/AI_USE_DISCLOSURE.md) | AI tools used during the project |

## Team
PROJECT-I (CEUP 301), Department of Computer Science and Engineering, CSPIT, CHARUSAT. Group **CS26052**.

| Name | ID |
|---|---|
| Aayush Malhotra | 24CS051 |
| Vivek Maheshwari | 24CS050 |
| Manav Lathiya | 24CS048 |

**Mentor:** Prof. Pinal M. Hansora

Third-party datasets and models used for evaluation are listed with their licences in [docs/evaluation/THIRD_PARTY_DOWNLOADS.md](docs/evaluation/THIRD_PARTY_DOWNLOADS.md).
