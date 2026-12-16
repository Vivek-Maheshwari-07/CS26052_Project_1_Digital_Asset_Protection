# Digital Asset Provenance

Register your original images, check suspected copies against them, and see evidence a person can verify, with every limit stated.

- **Course**: PROJECT-I (CEUP 301), CSE, CSPIT, CHARUSAT, group CS26052.
- **Team**: Aayush Malhotra (24CS051), Vivek Maheshwari (24CS050), Manav Lathiya (24CS048).
- **Mentor**: Prof. Pinal M. Hansora.
- **Event**: submitted to the ActTrident AI Hackathon 2026, Round 2 "Engineer & Secure".

| Round 2 deliverable | Where |
|---|---|
| System architecture | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| Installation | [Run it](#run-it) below |
| Testing and benchmark evidence | [docs/TESTING_AND_BENCHMARKS.md](docs/TESTING_AND_BENCHMARKS.md) |
| AI tools used (disclosure) | [docs/AI_USE_DISCLOSURE.md](docs/AI_USE_DISCLOSURE.md) |
| Final report | [docs/FINAL_REPORT.md](docs/FINAL_REPORT.md) |

## What it does

- **Register**: the original is fingerprinted and you get a 2-page certificate with a QR code.
  - The fingerprints are the file SHA-256, a perceptual hash, CLIP and DINOv2 embeddings, and SIFT features.
  - The record is appended to a SHA-256 hash chain and timestamped in Bitcoin through OpenTimestamps.
  - A certificate proves when a file was registered, not who created it.
- **Edited copies of someone else's work**: if an upload lines up with another creator's registered work, the original owner's
  per-work setting decides what happens. The owner can change the setting at any time.
  - **Ask me** (the default): the upload is held, and the owner approves or rejects it from the dashboard; the owner is also emailed.
  - **Allow with credit**: the upload is registered, marked "derived from" the original, and the owner is notified.
  - **Don't allow**: the upload is refused.
  - **Exact copies and lookalikes**: an exact copy is always refused. A different photo of a similar scene registers normally.
  - **Privacy**: the uploader never learns who the owner is.
- **AI-declared uploads**: a file whose own signed metadata (C2PA or IPTC) says it is AI-generated is not registered as an
  original unless the creator confirms. It is then labelled AI-generated.
- **Check**: a suspected copy is compared with **your own registered works only**. The verification gate finds candidates, aligns
  the copy onto the original (SIFT + MAGSAC), compares the pixels and grades the result:
  - **Evidence**: only when the aligned pixels agree.
  - **Likely an edited copy (AI or retouch)**: a strong lead for AI edits, retouches and heavy recompression.
  - **Lead**: for a person to review.
  - **Similarity scores**: shown as a search signal on their own, never as a copy.
- **Evidence page**: shows, in order:
  1. the answer: grade, statement, limit and measurements;
  2. the two images;
  3. the proof: aligned overlay, difference heat-map, changed regions and matched points;
  4. capture times.

  A printable PDF report is also offered.
- **Verify**: every work has a public page (`/verify/<id>`, linked from the certificate QR code). It re-checks the record and
  offers `record.json` and the `.ots` proof.
- **Mark**: an in-app assistant that answers from the measured results.
  - It carries out app commands.
  - Open questions go to a small local model (Ollama) when one is available.
  - It never grades a check.

**Measured results** (sealed blind test of 1,400 checks, run once):
- 151 of 160 real Facebook and WhatsApp copies shown as evidence.
- The original found inside 105 of 120 collages.
- 0 of 2,000 unrelated photos claimed.
- 6 of 160 near-identical same-scene frames wrongly called evidence (a stated limit).
- Median check time 4.2 s on a laptop CPU.

The full evidence is in [docs/TESTING_AND_BENCHMARKS.md](docs/TESTING_AND_BENCHMARKS.md).

## Run it

### Requirements
- **Python 3.13**, **Node.js 22**, and **MongoDB 7** (a local install, or `docker compose up -d mongo`).
- **Memory**: about 3 GB free; the image models take about 1.5 GB.
- **First start**: the backend downloads the CLIP and DINOv2 weights, about 450 MB in total, once.
- **Alternative**: Docker Desktop alone, for the one-command option.

### Option A: Docker (one command)
```bash
cp backend/.env.example backend/.env      # then set JWT_SECRET to a long random string
docker compose up --build
```
- Frontend: http://localhost:8080
- API: http://localhost:8000 (interactive docs at `/docs`)

Server deployment with HTTPS: see [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) and [docs/DEPLOY_STEPS.md](docs/DEPLOY_STEPS.md).

### Option B: Development setup

**1. Backend**
```bash
cd backend
python -m venv venv
venv\Scripts\activate            # Windows;  macOS / Linux: source venv/bin/activate
pip install -r requirements.txt  # includes pillow-heif for iPhone HEIC uploads
cp .env.example .env             # Windows PowerShell: copy .env.example .env ; then set JWT_SECRET
uvicorn app.main:app --reload    # http://localhost:8000
```
- `GATE_CONFIG` selects the gate version:
  - `config_v2_1.yaml` is gate v2.1.0, which Docker uses. It is the frozen v2.0.0 plus the "likely edited copy" grade; see
    [docs/AI_EDIT_GRADE.md](docs/AI_EDIT_GRADE.md).
  - `config_v2.yaml` is the frozen v2.0.0 used for the sealed test.
  - Without either, the reference v1.3.0 (`app/gate/config.yaml`) is used.
  - To match Docker, start the backend with `GATE_CONFIG=config_v2_1.yaml uvicorn app.main:app --reload` (PowerShell:
    `$env:GATE_CONFIG="config_v2_1.yaml"` first).
- Works registered before the gate existed need one preparation run: `python -m app.gate.backfill`.

**2. Frontend**
```bash
cd frontend
npm install
npm run dev                      # http://localhost:5173
```
Set `VITE_API_URL` in `frontend/.env` if the backend is not on `http://localhost:8000`.

Optional build flags:
- `VITE_ENABLE_MARK=0` hides the assistant.
- `VITE_SHOW_SAMPLES=1` shows the sample library.

**3. Email (sign-up codes, review requests)**
- **Without email**: if `SMTP_HOST` is empty, codes are printed in the backend console, and the sign-up code is shown on the
  page (local demos only).
- **With Gmail**:
  1. Turn on 2-Step Verification.
  2. Create an App Password at https://myaccount.google.com/apppasswords.
  3. Set these in `backend/.env`:
```
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=you@gmail.com
SMTP_PASSWORD=<16-character app password, no spaces>
EMAIL_FROM=you@gmail.com
```

**4. Other settings** (`backend/.env`)
- `AI_DECLARED_POLICY`: `block` (the default), `label` or `off`.
- `BOOTH_MODE`: walk-up exhibition mode.
- `GATE_ENABLED=false`: turns the verification gate off.

## Tests
```bash
cd backend
pytest -q                        # 224 offline tests (the default; about 3 minutes on a laptop CPU)
pytest -q -m models              # the 4 tests that load the real CLIP / DINOv2 weights
cd ../frontend
npm run lint
npm run build
```
CI runs lint, the offline backend tests and the frontend build on every push (`.github/workflows/ci.yml`).

## Evaluation
- **Gate evaluation** on a labelled dataset (layout in [docs/DATASET_SPEC.md](docs/DATASET_SPEC.md)):
  `python -m eval.gate_eval --dataset DATASET --validate`.
- **Baselines** (pHash, PDQ, CLIP, DINOv2, SSCD): `python -m eval.baselines_eval`. See [docs/BASELINES.md](docs/BASELINES.md).
- **AI-edit analysis**: `backend/eval/ai_grade/`.
- **Registration audit**: `python -m eval.gate_audit`. See [docs/GATE_AUDIT.md](docs/GATE_AUDIT.md).
- **Flaws and protocol**: flaws found and their status are in [docs/FLAW_CATALOGUE.md](docs/FLAW_CATALOGUE.md); the
  pre-registered protocol is in [docs/BLIND_PROTOCOL.md](docs/BLIND_PROTOCOL.md).
- **Reproducibility**: every reported number is regenerated by script from stored, checksummed runs
  (`docs/evidence/20261028_day9/SHA256SUMS.txt`).
- **Model and data cards**: [docs/MODEL_CARD.md](docs/MODEL_CARD.md), [docs/DATA_CARD.md](docs/DATA_CARD.md).

## Verifying a registration independently
From a work's public page, download `record.json` and `record-<id>.json.ots`, then:
```bash
sha256sum record-<id>.json            # equals the registry hash on the certificate
pip install opentimestamps-client
ots upgrade record-<id>.json.ots      # after a few hours, once Bitcoin has confirmed it
ots verify record-<id>.json.ots
```

## Project layout
```
backend/app/api/        HTTP routes: auth, register, check, jobs, reviews, public, booth, mark
backend/app/gate/       verification gate G0-G5 and its versioned configurations
backend/app/registry/   hash chain and OpenTimestamps
backend/eval/           evaluation, baselines, audits
backend/tests/          228 automated tests
frontend/src/           React app (pages, components, lib)
docs/                   architecture, results, reports, decks
```

## Presentation material
- **Deck**: `docs/Digital_Asset_Provenance_Final_Deck.pdf` / `.pptx`.
- **Report**: `docs/Digital_Asset_Provenance_Final_Report.docx` / `.pdf`.
- **Hackathon decks**: `docs/hackathon/`.
- **Demo script**: [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md).
