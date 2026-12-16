# Deploy on Hugging Face + Vercel + MongoDB Atlas (all free)

```
Browser -> Vercel (frontend) --API calls--> Hugging Face Space (backend, Gradio-SDK Space running FastAPI) -> MongoDB Atlas M0 (database)
```

Why this split: the backend loads CLIP and DINOv2 (about 1.5 GB of memory), which free tiers of Render, Railway and Fly
cannot hold. A free Hugging Face CPU Space has far more memory. The login token lives in the browser (`localStorage`) and is sent
as an `Authorization` header, so the frontend and the backend can sit on different domains without cookie problems.

**Status (16 Dec 2026):** the backend image was built locally from `main` and smoke-tested (the container starts and `/health` answers
`{"status":"ok"}`); two build errors found that way are fixed (`pdqhash` moved to `backend/requirements-eval.txt`, `torch` and
`torchvision` installed together from the CPU index). It has not run on Hugging Face yet, so the first Space build can still show an
error: paste the Logs tab output to fix it. Deploy only the final code: use the main branch after the team's work is merged.
A local check takes 10 to 20 minutes the first time: `docker build -t provenance-backend ./backend`.

**Needs Hugging Face PRO (about $9 a month).** Checked 16 Dec 2026: on the free tier Docker Spaces are marked "Paid" and Gradio Spaces can only use ZeroGPU
(CPU Basic is locked), so a free account cannot host this backend. Free alternative: [DEPLOY_ORACLE.md](DEPLOY_ORACLE.md).
With PRO the default is a Docker Space; `deploy_space.ps1 -Gradio` builds a Gradio-SDK Space instead. In that variant Hugging Face starts
`deploy/hf/space_app.py` (set as `app_file` in the Space README), which serves the same FastAPI app on port 7860 with the same settings the
Dockerfile sets (`GATE_CONFIG=config_v2_1.yaml`, uploads in `/tmp/uploads`). No Gradio code runs. The Space has no Dockerfile, so the
models download on the first start (a few minutes) instead of being baked into an image, and the CPU-only PyTorch comes from the PyTorch index
(`--extra-index-url` in the generated `requirements.txt`). Tested locally (start, `/health`, `/`); dependency resolution checked with Gradio 6.33.1;
not yet run on Hugging Face.

## What is already prepared in the repository
| File | What it does |
|---|---|
| `deploy/hf/deploy_space.ps1` | Builds the clean Space folder (`app/`, `Dockerfile`, `requirements.txt`, `README.md`; with `-Gradio` a `space_app.py` instead of the `Dockerfile`), and with `-Push` sends it to the Space |
| `deploy/hf/secrets.example.txt` | The list of secrets to paste into the Space (placeholders only) |
| `frontend/vercel.json` | Makes every page (`/booth`, `/board`, ...) load on refresh instead of showing a 404 |
| `deploy/hf/space_app.py` | Only for `-Gradio`: starts the backend inside a Gradio-SDK Space (port 7860, one worker, proxy headers) |
| `backend/Dockerfile` | Used for the Docker Space, local Docker and the compose stacks |

## One-time setup (about 1 hour, do it once, before the final code arrives)
1. **MongoDB Atlas.** Create a free **M0** cluster. *Database Access*: add a user (note the password). *Network Access*: add
   `0.0.0.0/0` (the Space has no fixed address). *Connect > Drivers*: copy the `mongodb+srv://...` string and put the password in it.
2. **Hugging Face.** Create an account, then a **Write** access token (Settings > Access Tokens). Create a **New Space**: SDK
   **Docker** (Blank), hardware **CPU basic**, visibility **Public** (the browser must reach the API). Both need PRO. Its address is `https://<username>-<space-name>.hf.space` (lower case).
3. **Vercel.** Sign in with GitHub, **Add New > Project**, import this repository. Set **Root Directory** to `frontend`, framework Vite,
   and the environment variable `VITE_API_URL` = the Space address from step 2 (no trailing slash). In *Settings > Git* set the
   production branch to `main`. Deploy. The production address is `https://<project>.vercel.app`; keep it fixed.
4. **Space secrets.** Open `deploy/hf/secrets.example.txt` and add every secret in the Space (*Settings > Variables and secrets*),
   with `FRONTEND_ORIGIN` = the Vercel production address and `PUBLIC_BASE_URL` = the Space address. Do this **before** the first push.
5. **Git login.** `git` must be able to push to Hugging Face: use your username and the Write token as the password when asked.

After this, everything except "run one command" is done.

## When the final code arrives (every time)
```powershell
git checkout main
git pull
cd D:\CS26052_Project_1_Digital_Asset_Protection
powershell -ExecutionPolicy Bypass -File deploy\hf\deploy_space.ps1 -SpaceUrl https://huggingface.co/spaces/<USER>/<SPACE> -Push
```
- Vercel redeploys the frontend by itself when `main` changes (nothing to do).
- The Space rebuilds after the push: 15 to 30 minutes the first time, faster after (the layers are cached unless `requirements.txt` changes).
- Quick local check before pushing, if you want (needs about 1.5 GB download the first time): `docker build -t provenance-backend ./backend`

## After every build or restart
The Space disk is not persistent: **uploaded images are lost on every rebuild, restart or 48-hour sleep.** Works stay in Atlas, but
their image files are gone, so thumbnails and evidence pictures break until you register the demo works again.
1. Open the live site, sign up (or log in), and register the demo originals through the normal Register page (a few seconds each).
2. Run [docs/presentation/DEMO_SCRIPT.md](../presentation/DEMO_SCRIPT.md) once as a smoke test.

Optional, to re-register a whole folder from your laptop (uses the same `JWT_SECRET` and `MONGO_URI` as the Space; run in `backend/` with the venv active):
```powershell
$env:MONGO_URI="<atlas string>"; $env:JWT_SECRET="<same as the Space>"; $env:BOOTH_GALLERY_USERNAME="booth"; $env:BOOTH_API="https://<username>-<space-name>.hf.space"
python -m app.booth_setup path\to\folder
```

## Smoke test after a deploy
1. `https://<username>-<space-name>.hf.space/health` answers `{"status":"ok"}`.
2. The Vercel site loads, sign up works (code arrives by e-mail, or shows on the page with `DEV_SHOW_OTP=true`).
3. Register a photo, check a cropped copy, open the evidence page, download the certificate, open the public verify page.

## Known limits (state them, do not hide them)
- **48-hour sleep.** A free Space sleeps after 48 hours without visitors; the first visit wakes it and the models reload (1 to 2 minutes). Open the site the day before the viva and again on the morning.
- **Shared CPU.** A check that takes about 4 s on a laptop can take noticeably longer on the free Space. The progress view covers it.
- **Booth mode is not for the Space.** The QR code points to a local-network address. Run booth mode on the laptop.
- **Time stamps.** The OpenTimestamps calendars are reached over the internet; if the Space cannot reach them, the certificate has no proof file (the app keeps working).
- **Rate limits** are per process and in memory; they reset on restart.

## If something fails
| Symptom | Likely cause and fix |
|---|---|
| Build stops with a pip error | Copy the red lines from the Logs tab; usually a package version for Python 3.13 |
| Space shows "Runtime error" | Logs tab; most often a wrong `MONGO_URI` or Atlas Network Access not set to `0.0.0.0/0` |
| Site loads but every request fails with a CORS error | `FRONTEND_ORIGIN` is not exactly the Vercel production address (trailing slash, `http`, or a preview URL) |
| Site calls `localhost:8000` | `VITE_API_URL` was not set on Vercel before the build; set it and redeploy |
| Pages show 404 on refresh | `frontend/vercel.json` is missing from the deployed commit |
| Images broken after a restart | Expected: register the demo works again (see above) |

## Fallback for the viva
Keep the laptop version ready as the safety net: `docker compose up --build` (site on http://localhost:8080, booth mode works, no sleep, no disk loss).
Sharing the laptop version through a public tunnel needs one extra change (the frontend must reach the API on the same address, because the API address is baked into
the frontend at build time); this is not set up yet. Use the Space as the shareable link and the laptop as the safety net.
