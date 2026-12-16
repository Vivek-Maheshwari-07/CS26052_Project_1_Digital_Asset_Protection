# Backend

This is the FastAPI service behind Provenance. It handles authentication, registration (fingerprints, hash chain, OpenTimestamps, certificates), the verification gate, background jobs, public verify pages, owner reviews, booth mode and the Mark assistant.

## Run
```bash
python -m venv venv && source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                # set JWT_SECRET; SMTP_* to e-mail sign-up codes
GATE_CONFIG=config_v2_1.yaml uvicorn app.main:app --reload --port 8000
```
Start it from this folder, because the settings are read from `./.env`. Health: `GET /health`. Swagger UI: `/docs`.
Run `python -m app.gate.backfill` once to prepare works that were registered before the gate existed.

### Gate versions
| `GATE_CONFIG` | Version | Use |
|---|---|---|
| `config_v2_1.yaml` | v2.1.0 | Deployed: v2.0.0 plus the "likely edited copy" grade ([AI_EDIT_GRADE.md](../docs/evaluation/AI_EDIT_GRADE.md)) |
| `config_v2.yaml` | v2.0.0 | Frozen; used for the sealed blind test (guarded by `tests/gate/test_frozen_v2.py`) |
| (unset) | v1.3.0 | Reference configuration in `app/gate/config.yaml` |

### E-mail (sign-up and password-reset codes)
If `SMTP_HOST` is empty, codes are printed in the console. With `DEV_SHOW_OTP=true` they are also shown on the page (local demos only).
To use Gmail, turn on 2-Step Verification and create an App Password at https://myaccount.google.com/apppasswords. Then set:
```
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=you@gmail.com
SMTP_PASSWORD=<16-character app password, no spaces>
EMAIL_FROM=you@gmail.com
```
`python -m app.mail_test you@example.com` sends a test message.

### Booth mode
Set `BOOTH_MODE=true` and `BOOTH_GALLERY_USERNAME=<account>`, then register that account's gallery. Visitors open `/booth`.
After the event, `python -m app.booth_reset` deletes the guest accounts and their uploads.

## Layout
| Path | Contents |
|---|---|
| `app/main.py` | App, routers, CORS, security headers, model warm-up |
| `app/api/` | Routes: `auth`, `register`, `check`, `jobs`, `public`, `reviews`, `booth`, `discover`, `mark` |
| `app/gate/` | Verification gate: `normalize` → `retrieve` → `features` (SIFT + MAGSAC) → `dense` (pixel evidence) → `classify` → `verdict`; YAML configs |
| `app/fingerprint/` | Perceptual hash, CLIP and DINOv2 embeddings, combined score |
| `app/registry/`, `app/proof/` | SHA-256 hash chain and OpenTimestamps anchoring |
| `app/certificate/` | PDF certificate with QR code |
| `app/storage.py` | Private uploads with HMAC-signed, expiring links |
| `app/ratelimit.py` | Per-user and per-IP rate limits |
| `tests/` | pytest suite (offline; tests that load model weights are marked `models`) |
| `eval/` | Dataset builders, `gate_eval`, `baselines_eval`, stored run summaries in `eval/results_gate/` |

## Tests
```bash
pytest -m "not models"    # 224 offline tests, about 2 minutes
pytest                    # including the tests that load model weights
ruff check app eval tests --select F,E9
```

## Evaluation
- Gate on a labelled dataset (layout in [DATASET_SPEC.md](../docs/technical/DATASET_SPEC.md)): `python -m eval.gate_eval --dataset DATASET --validate`
- Baselines (pHash, PDQ, CLIP, DINOv2, SSCD): `pip install -r requirements-eval.txt`, then `python -m eval.baselines_eval` ([BASELINES.md](../docs/evaluation/BASELINES.md))
- Re-derive the reported tables from the stored runs: `bash ../scripts/reproduce.sh`
