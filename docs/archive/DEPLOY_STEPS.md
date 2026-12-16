# Deployment steps: what you do, what I do (14 Nov 2026)

> **Historical plan.** The deployment actually prepared is in [DEPLOY_HF.md](../deployment/DEPLOY_HF.md) (Hugging Face + Vercel + Atlas) and
> [DEPLOYMENT.md](../deployment/DEPLOYMENT.md) (local and single server). Kept because other documents cite it.

Decision recorded: **no database migration for 5 Dec.** MongoDB plus the in-memory NumPy indexes stay; Postgres + pgvector stays on the roadmap (design in `docs/archive/PLAN_DEC5.md` section 7, deferred on 25 Oct). Reasons in the 14 Nov entry of `docs/archive/PLAN_LOG.md`.

Target: **one Linux server (4 GB RAM) running `docker compose`** (backend, frontend, MongoDB, a TLS proxy), updated by **GitHub Actions** on every push to `main`. Secrets live only in GitHub and on the server; you never paste them into chat.

---
## Part A. Before the first push (about 15 minutes, all on your laptop)

Run these in Git Bash at the repository root. I have not run any git command; these are for you.

**A1. Check that nothing sensitive or huge is already tracked** (the new `.gitignore` only affects files git does not track yet):
```bash
git ls-files | grep -E "(^|/)\.env$|\.pem$|\.key$|backend/results/|dataset|uploads/|\.pt$|\.npz$|\.zip$"
git log --all --oneline -- backend/.env
git ls-files | xargs -d '\n' ls -l 2>/dev/null | sort -k5 -n -r | head -15
git count-objects -vH
```
- The first two commands should print **nothing**. If the first prints files, untrack them (`git rm -r --cached <path>`, then commit; the files stay on disk). **If the second prints any commit, stop and tell me before pushing**: a secret was committed once, so we rotate the Gmail app password and the JWT secret.
- The third shows the 15 largest tracked files (anything over 50 MB would be a problem; 100 MB is GitHub's hard limit).

**A2. Look at what you are about to add:** `git status --short | head -60`. Expected to be ignored (not listed): `dataset*/`, `backend/models/`, `backend/results/`, `backend/eval/results_*`, `backend/.env`, `docs/figures/screens/*.pdf`, `docs/presentation/deck/slides/`, `.claude/`, the team-commit proof files. A simulation of the new rules says a push contains about **395 files, 62.6 MB** (largest: the final deck PDF 13 MB, the report .docx 8 MB, screenshots).

**A3. Commit in five logical chunks** (clear history for the mentor and for me when something needs bisecting):
```bash
git add .gitignore
git commit -m "chore: ignore datasets, model weights, raw results, secrets and personal data"
git add backend/app/gate backend/tests/gate backend/eval
git commit -m "feat(gate): frozen v2.0.0 (stricter tier 1, query tiles, per-claim proof images) and evaluation tooling"
git add backend/app backend/tests backend/requirements.txt backend/Dockerfile backend/.dockerignore
git commit -m "feat(backend): private signed image links, job persistence, security headers, capture times, Mark facts layer"
git add frontend
git commit -m "feat(frontend): Frost Archive redesign, evidence-first check and evidence pages, tutorial, Mark rebuild"
git add docs README.md docker-compose.yml .github
git commit -m "docs: blind protocol and results, final report, deck, Q&A, model and data cards, deployment files"
git status --short | head        # should be empty (or only files you chose to leave out)
```

**A4. Create the GitHub repository** (empty: no README, no .gitignore, no licence), **private** until after the presentation, then:
```bash
git remote -v                                    # if origin already exists, skip the next line
git remote add origin https://github.com/<you>/<repo>.git
git push -u origin aayush
```
On GitHub open a pull request `aayush` into `main` and merge it (the deployment runs from `main`). Repository Settings, Actions, General: allow Actions.

---
## Part B. What I need from you (in this order; the whole of it is about an hour)

**B1. Confirm the database decision:** "keep MongoDB" (my recommendation), or "use Atlas" (managed, free tier, 512 MB, needs an account and a connection string as a secret). On the server I will run MongoDB in a container with a volume and a nightly backup unless you say Atlas.

**B2. Create the server.** Ubuntu 24.04 LTS, **x86_64**, **4 GB RAM** (3 GB is the floor: the models alone need about 1.5 GB), 2 vCPU, 40 GB disk (each registered work also stores about 2 MB of image features). Open only ports 22, 80 and 443. Good options: Hetzner CX22 (4 GB), a DigitalOcean 4 GB droplet or an Azure B2s (both can come from student credit if you have the GitHub Student Developer Pack). Avoid free tiers with 1 GB or less; avoid ARM servers (the Docker images are built for x86_64). Write down the **public IP**.

**B3. Generate the deploy key on your laptop** (git-ignored by the new rules: `deploy_key*`):
```bash
ssh-keygen -t ed25519 -f deploy_key -C "github-actions-deploy" -N ""
```
Keep `deploy_key` (private) and `deploy_key.pub` (public). Never commit or paste the private key anywhere except the GitHub secret in B5.

**B4. Pick the web address.** HTTPS needs a hostname that points to the server's IP. Any one of: a domain you own, a free domain from the Student Pack, or a free DuckDNS name (`something.duckdns.org`). Create an **A record** (or the DuckDNS entry) pointing to the IP from B2. Tell me the hostname. (The frontend and the API will share one hostname, so there is no CORS or mixed-content trouble.)

**B5. Add GitHub Actions secrets** (Repository Settings, Secrets and variables, Actions, New repository secret). Only the **names** matter to me; do not send me the values:

| Secret | Value |
|---|---|
| `DEPLOY_HOST` | the server IP |
| `DEPLOY_USER` | `deploy` (I create this user in the one-time server script) |
| `DEPLOY_SSH_KEY` | the full contents of `deploy_key` (private) |
| `DEPLOY_DOMAIN` | the hostname from B4 |
| `JWT_SECRET` | a new random string: `python -c "import secrets; print(secrets.token_urlsafe(48))"` (it also signs image links) |
| `SMTP_HOST`, `SMTP_PORT` | `smtp.gmail.com`, `587` (or your provider) |
| `SMTP_USER`, `SMTP_PASSWORD`, `EMAIL_FROM` | for sign-up codes. Create a **new Gmail app password just for the deployment** so it can be revoked on its own |
| `MONGO_URI` | only if you chose Atlas in B1 |

**B6. Small decisions:** (a) repository visibility (private recommended; it affects only Actions minutes, which are ample either way); (b) Mark on the server: facts and commands only, **no local language model** (recommended: the server has no spare memory for Ollama; the answers about results are unaffected); (c) the demo account: which email will you use on the live site? (I will not create it; you sign up once and register the six demo originals from `dataset_external/demo_pack/1_register/`).

**B7. Greenlight message.** Send me: the repository `owner/name`, the hostname, the server IP, "keep MongoDB" or "use Atlas", "secrets added", visibility, and any provider you used. That is everything I need.

---
## Part C. What I do after the greenlight

1. **Server bootstrap script** (`deploy/server-setup.sh`): you run it once as root over SSH. It installs Docker, creates the `deploy` user with your public key, a 2 GB swap file (the safety net for the memory spikes), the firewall (22, 80, 443), automatic security updates, and a nightly MongoDB backup with 7-day rotation.
2. **Production compose** (`docker-compose.prod.yml`) and a **Caddy** proxy (`deploy/Caddyfile`): automatic HTTPS, the frontend at `/`, the API under `/api`, signed images under `/uploads`, `/health` for monitoring; MongoDB and the backend port are not published.
3. **GitHub Actions** (`.github/workflows/`): `ci.yml` (tests, lint, build, already written) on every push; `deploy.yml` on `main`: build both images, push them to GitHub's container registry, SSH to the server, pull and restart, wait for `/health`, and fail loudly (with the previous version still running) if it does not come up.
4. **First deploy and the smoke test**, then **your end-to-end run** on the live site (this is item 3 of the remaining list, and the server has the memory the laptop lacks): sign up, register the six demo originals, run the seven checks of `docs/presentation/DEMO_SCRIPT.md`, download the report PDF and the certificate, open the public verify page.
5. **Light load test** on the server, **backup restore test**, and a one-page **runbook** (restart, logs, rollback to the previous image, rotate secrets).

## Schedule (buffer included)
| Day | Work |
|---|---|
| 14 Nov (today) | Part A and B on your side |
| 15 to 16 Nov | Bootstrap, first deploy, fix deployment-only problems (cold start, memory, CORS, storage) |
| 17 Nov | Your end-to-end run on the live site; load test; restore test |
| 18 to 20 Nov | Demo recording (full cut and 90 s cut), fallback pack |
| 21 to 28 Nov | Final polish, rehearsal with the Q&A sheet, second smoke test |
| 29 Nov | Code freeze; 30 Nov to 4 Dec only printing, rehearsal and a day without changes |
