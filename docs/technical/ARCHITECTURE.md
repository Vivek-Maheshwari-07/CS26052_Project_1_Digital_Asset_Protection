# System architecture

Digital Asset Provenance lets a creator register an original image, check a suspected copy against their own registered works,
and get evidence a person can verify. This page describes the parts, how a request moves through them, where data lives and how
the system is secured. Detailed references: the gate pipeline [GATE_PIPELINE.md](GATE_PIPELINE.md), the "likely edited copy"
grade [AI_EDIT_GRADE.md](../evaluation/AI_EDIT_GRADE.md), deployment [DEPLOYMENT.md](../deployment/DEPLOYMENT.md),
results [TESTING_AND_BENCHMARKS.md](../evaluation/TESTING_AND_BENCHMARKS.md).

## 1. Components

```mermaid
flowchart LR
    U[Browser<br/>React + Vite SPA] -->|HTTPS JSON + multipart| API
    subgraph Backend [Backend container: FastAPI, Python 3.13]
        API[API routers<br/>auth, register, check, jobs,<br/>reviews, public, booth, mark]
        GATE[Verification gate<br/>G0 to G5]
        FP[Fingerprints<br/>SHA-256, pHash, CLIP, DINOv2, SIFT]
        REG[Registry<br/>SHA-256 hash chain]
        CERT[Certificate PDF + QR]
        MAIL[Mailer SMTP<br/>OTP, review requests, notices]
        API --> GATE --> FP
        API --> REG
        API --> CERT
        API --> MAIL
    end
    API --> DB[(MongoDB 7)]
    API --> FS[(Upload volume<br/>originals, held uploads,<br/>evidence images)]
    REG -->|digest| OTS[OpenTimestamps<br/>calendars to Bitcoin]
    API -. optional .-> LLM[Ollama, local<br/>Qwen 2.5 1.5B for Mark]
```

| Part | Technology | Location |
|---|---|---|
| Frontend | React 19, Vite, React Router; Three.js (@react-three/fiber, drei) for the Board and landing scenes | `frontend/src/` (pages in `pages/`, shared parts in `components/`, API helpers in `lib/`) |
| API | FastAPI, Uvicorn, Motor (async MongoDB) | `backend/app/main.py`, `backend/app/api/*.py` |
| Verification gate | OpenCV (SIFT, MAGSAC, ECC, optical flow), PyTorch (OpenCLIP ViT-B/32, DINOv2-small), NumPy | `backend/app/gate/` |
| Fingerprints and ingestion | Pillow (+ pillow-heif for iPhone HEIC), imagehash, the same normaliser for every image | `backend/app/ingestion.py`, `backend/app/fingerprint/` |
| Registry | Append-only SHA-256 hash chain in MongoDB, OpenTimestamps proofs | `backend/app/registry/` |
| Certificate | fpdf2 + qrcode, 2 pages (record and fingerprint stack) | `backend/app/certificate/` |
| Database | MongoDB 7 (not published to the host in Docker) | `docker-compose.yml` |
| Assistant (optional) | Mark: answers from measured results; open questions to a local Ollama model; never grades | `backend/app/api/mark.py`, `frontend/src/components/` |

## 2. Main flows

### Register a work

```mermaid
sequenceDiagram
    participant C as Creator
    participant A as API (jobs / register)
    participant G as Gate
    participant O as Other creator (owner)
    participant R as Registry
    C->>A: upload image + title + permission (ask / allow / deny)
    A->>A: decode, size and bomb guard, HEIC to JPEG
    A->>A: AI-declared metadata (C2PA or IPTC)? If so 409 unless the creator confirms
    A->>A: exact or fingerprint duplicate? If so 409
    A->>G: run gate against the whole registry
    alt pixel evidence (Tier 1) on another creator's work
        A-->>C: 409 refused (nothing about the other work revealed)
    else edited copy (Tier 2, likely edited copy, or too blank to compare)
        A->>A: apply the owner's permission for that work
        alt allow
            A->>R: register, record "derived from" + notify owner
        else deny
            A-->>C: 409 refused
        else ask (default)
            A->>O: hold upload, review request (dashboard + email)
            O->>A: approve (registered for the uploader) or reject (file deleted)
        end
    else lookalike (a different photo of a similar scene) or nothing
        A->>R: register
    end
    R->>R: append entry (hash of previous entry + record), OpenTimestamps
    A-->>C: certificate PDF with QR to /verify/<id>
```

The long path runs as a background job (`POST /api/works/register/start`, progress through `GET /api/jobs/{id}`), so the page can
show each gate stage live. `POST /api/works/register` is the same logic in one request.

### Check a suspected copy

1. `POST /api/works/check/start` uploads the suspect. The gate searches **only the caller's own works**.
2. **G0 normalise**: decode, EXIF orientation, RGB, trim flat borders.
3. **G1 retrieve**: CLIP and DINOv2 vectors (whole image, crops, query tiles for collages, three orientations) give the top
   candidates.
4. **G2 align**: SIFT + MAGSAC homography. The alignment is credible only with at least 30 inliers spread over at least 6 cells,
   at least half of them within 2 px, covering at least 15% of the image (or containment for crops).
5. **G3 dense**: warp, photometric normalisation, and pixel measurements on informative pixels only (residual, changed fraction,
   optical-flow shift, edge and high-pass correlation).
6. **G4 grade**: fixed rules from a versioned, hashed file (`config_v2_1.yaml`). The grades are:
   - **Evidence**: aligned pixels agree.
   - **Likely edited copy (AI or retouch)**: a strong lead, never evidence.
   - **Lead**: for a person to review.
   - **Nothing**.
7. **G5 evidence images**: overlay, difference heat-map, changed regions, matched points.
8. The Evidence page shows the answer first, then the proof, and offers a printable PDF report.

### Verify a registration (no account)

`/verify/<id>` (QR code on the certificate) re-checks the record's hash against the chain. It offers `record.json` and the `.ots`
proof, so anyone can check the Bitcoin timestamp with the standard `ots` client, without trusting our server.

## 3. Data

| Collection / store | Holds |
|---|---|
| `users` | account, bcrypt password hash, verification state |
| `works` | registered works: fingerprints, embeddings, chain entry, certificate data; `derivatives` permission, `derived_from` credit, `ai_generated_declared` (kept outside the hashed record, so no chain hash changes) |
| `gate_features` | cached SIFT features and DINOv2 crop vectors per work |
| `checks`, `jobs` | check results with the full verdict and config hash; job progress events |
| `reviews`, `notices` | held uploads awaiting the owner's decision; "registered with credit" notices |
| `otp_requests`, `booth_attempts` | sign-up and reset codes (attempt-limited); exhibition booth sessions |
| upload volume | originals, `held/` uploads (deleted on reject or after approval), `evidence/<check_id>/` images |

Every verdict stores the gate version, the SHA-256 of its configuration and the full settings snapshot, so any stored result
can be explained later with the exact thresholds that produced it.

## 4. Security

| Concern | Measure |
|---|---|
| Accounts | Email one-time code at sign-up and reset (attempt- and send-limited); bcrypt password hashes; JWT (HS256) sessions; repeated login failures limited |
| Abuse | Sliding-window rate limits (`app/ratelimit.py`): per IP on sign-up, codes, login and password reset; per user on checks (20/min) and registrations (10/min) |
| Private images | Not served as public files: the API gives signed links (HMAC-SHA256 over path and expiry, 6 hours) |
| Privacy between creators | A check searches only the caller's works. A refused or held registration never reveals the other creator; only the owner sees the held upload |
| Untrusted files | 20 MB upload cap, decompression-bomb guard, anything that does not decode as an image is rejected, HEIC stored as JPEG, EXIF orientation applied before analysis |
| Integrity | Hash-chained registry plus Bitcoin timestamps; config hash in every verdict; the "AI-declared" label and permissions sit beside, not inside, the hashed record |
| Secrets | Only in `backend/.env` (never in the image or repository); a default `JWT_SECRET` logs a warning at start-up; MongoDB not exposed outside the Docker network |
| Honest claims | Evidence only from pixel agreement; similarity scores shown as search signals, never as a copy; every lead is marked for human review |

## 5. Deployment

```mermaid
flowchart LR
    I((Internet)) -->|443| CADDY[Caddy<br/>TLS, reverse proxy]
    CADDY --> FE[frontend container<br/>nginx serving the built SPA]
    CADDY --> BE[backend container<br/>FastAPI + models, about 1.5 GB RAM]
    BE --> MG[(mongo container<br/>volume mongo_data)]
    BE --> UP[(volume uploads)]
```

- `docker compose up --build` starts MongoDB, the backend (gate v2.1.0 via `GATE_CONFIG=config_v2_1.yaml`) and the frontend.
  The host needs about 3 GB of memory.
- On a server, Caddy terminates TLS in front of both containers (`docs/deployment/DEPLOYMENT.md`).
- Live frontend: Vercel (`frontend/vercel.json`), https://cs-26052-project-1-digital-asset-pr.vercel.app. The backend is
  not hosted there; the routes are in `docs/deployment/` (one server with Caddy, Hugging Face, or a Cloudflare tunnel from a
  laptop, `DEPLOY_TUNNEL.md`).
- CI (`.github/workflows/ci.yml`) runs on every push and pull request: backend lint (ruff), the offline test suite, and the
  frontend install, lint and build.
