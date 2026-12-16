# deploy/

Everything needed to put the app on a host. Guide: [docs/DEPLOY_HF.md](../docs/DEPLOY_HF.md) (free, hosted) and
[docs/DEPLOYMENT.md](../docs/DEPLOYMENT.md) (local and single server).

| Path | Purpose |
|---|---|
| `hf/deploy_space.ps1` | Builds the clean Hugging Face Space folder (`app/`, `Dockerfile`, `requirements.txt`, `README.md`) from `backend/`; with `-Push` sends it to the Space. Run it from `main`. |
| `hf/secrets.example.txt` | The secrets to paste into the Space (placeholders only; never put real values here) |
| `Caddyfile`, `server-setup.sh` | HTTPS reverse proxy and first-time setup for one Linux server, used by `docker-compose.prod.yml` |

The frontend deploys to Vercel from `frontend/` (see `frontend/vercel.json` and `frontend/.env.example`).
