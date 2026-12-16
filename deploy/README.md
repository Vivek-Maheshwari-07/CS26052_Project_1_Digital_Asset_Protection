# deploy/

Everything needed to put the app on a host. Guides: [docs/deployment/DEPLOY_ORACLE.md](../docs/deployment/DEPLOY_ORACLE.md) (free, one server), [docs/deployment/DEPLOY_HF.md](../docs/deployment/DEPLOY_HF.md) (needs Hugging Face PRO) and
[docs/deployment/DEPLOYMENT.md](../docs/deployment/DEPLOYMENT.md) (local and single server).

| Path | Purpose |
|---|---|
| `hf/deploy_space.ps1` | Builds the clean Hugging Face Space folder from `backend/` (default: Docker Space; `-Gradio` for a Gradio-SDK Space; both need Hugging Face PRO); with `-Push` sends it to the Space. Run it from `main`. |
| `hf/space_app.py` | Entry file for `-Gradio` only: serves the FastAPI app on port 7860 |
| `hf/secrets.example.txt` | The secrets to paste into the Space (placeholders only; never put real values here) |
| `tunnel/start.ps1`, `tunnel/nginx.conf` | Start the whole app on this computer and print a public Cloudflare tunnel address (with `docker-compose.tunnel.yml`); guide: [docs/deployment/DEPLOY_TUNNEL.md](../docs/deployment/DEPLOY_TUNNEL.md) |
| `Caddyfile`, `server-setup.sh` | HTTPS reverse proxy and first-time setup for one Linux server (also Oracle Cloud), used by `docker-compose.prod.yml`; guide: [docs/deployment/DEPLOY_ORACLE.md](../docs/deployment/DEPLOY_ORACLE.md) |

The frontend deploys to Vercel from `frontend/` (see `frontend/vercel.json` and `frontend/.env.example`).
