# Deployment (written 12 Nov 2026; not yet deployed)

What is deployed: the backend with the **frozen v2.0.0 gate** (`GATE_CONFIG=config_v2.yaml`, set in the Dockerfile and in compose), MongoDB,
and the static frontend. Local build first, hosted second; nothing here has been built or run in Docker yet (the build downloads about
1.5 GB of layers, so it needs your go-ahead).

## What the host needs
- **Memory:** at least 3 GB for the whole stack. The backend alone holds CLIP and DINOv2 (about 1.5 GB) and decodes images; on a
  smaller machine the operating system kills the process while a check runs. Free-tier hosts with 512 MB to 1 GB will not work.
- **CPU:** a check takes about 4 s (median, laptop CPU); 3 to 8 s is normal, so show the progress view and never fake it.
- **One backend worker.** Running jobs and rate limits live in the process; finished jobs are also stored in the database for an hour.
- **Disk:** images are written to the `uploads` volume (`/data/uploads`). They are private: the API gives out signed links that expire
  after 6 hours; there is no public directory listing and no unsigned URL.

## Secrets (never in the repository or an image)
`backend/.env` (copy from `.env.example`): `JWT_SECRET` (long random string; it also signs the image links, so the default
"change-me" value must not be used), `MONGO_URI` is set by compose, `SMTP_*` for sign-up codes, `FRONTEND_ORIGIN` (exact public URL of the
frontend, used for CORS), `PUBLIC_BASE_URL` (public URL of the backend, used in certificates and QR codes).

## Local, one command
```bash
docker compose up --build
```
Frontend on http://localhost:8080, API on http://localhost:8000 (`/health` answers when it is up). To serve other machines, set
`PUBLIC_BASE_URL` and `FRONTEND_ORIGIN` to the public addresses before building (the frontend bakes the API address in at build time).

## Hosted (needs you)
1. Pick a host that runs Docker with at least 3 GB RAM (a small VM is simplest) and a domain or its public IP.
2. Create a MongoDB Atlas free cluster **or** keep the `mongo` container with its volume; if Atlas, put its connection string in
   `backend/.env` as `MONGO_URI` and remove the `mongo` service's `MONGO_URI` override in compose. I cannot create accounts or enter
   credentials; send me the host choice and I will adapt the files.
3. Put TLS in front (the host's proxy or a reverse proxy such as Caddy); the app sets security headers but does not terminate TLS.
4. Smoke test with the demo script (register, check a cropped copy, open evidence, download the certificate, public verify).

## What is checked in code (tests)
Private images and signed links (`tests/test_private_media.py`), security headers, finished-job persistence
(`tests/test_features_ui.py`), rate limits (`tests/test_security_batch1.py`), frozen config guard (`tests/gate/test_frozen_v2.py`).

## Known limits to state, not hide
- Mark (the assistant) works without its language model: measured facts and app commands answer instantly; open questions go to a local Ollama model (qwen2.5:1.5b) when one is reachable and fall back after 4.5 s, then skip the model for a minute. On a small host, leave Ollama out. The microphone is used only on request.
- Rate limits are per process and in memory; they reset on restart.
- Pixel agreement cannot tell a copy from a nearly identical frame taken moments apart; the evidence page says so and shows capture times.
