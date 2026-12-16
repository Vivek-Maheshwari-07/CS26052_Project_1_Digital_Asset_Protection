# Share the app from this computer (free, no account, no card)

Runs the whole app on your computer and gives it a public HTTPS address through a Cloudflare **quick tunnel**.
Good for the viva, a demo, or showing a teammate. Not an always-on host: it works only while this computer is on and the stack runs.

```
Browser -> https://<random>.trycloudflare.com -> cloudflared -> nginx (website + routes /api) -> backend (FastAPI) -> MongoDB (container)
```

## Start
1. Start **Docker Desktop** and wait for "Engine running".
2. Make sure `backend\.env` exists (copy `backend\.env.example`; set `JWT_SECRET` if you like: the tunnel run uses its own random one).
3. From the repository root:
```powershell
powershell -ExecutionPolicy Bypass -File deploy\tunnel\start.ps1
```
The first run builds the images (10 to 20 minutes); later starts take about a minute. It prints `Public address: https://....trycloudflare.com`.

## Stop
```powershell
powershell -ExecutionPolicy Bypass -File deploy\tunnel\start.ps1 -Stop
```
Data (users, works, images) is kept in Docker volumes; `docker compose -f docker-compose.tunnel.yml down -v` would delete it.

## How it works and what to know
- `docker-compose.tunnel.yml` (project name `provenance-tunnel`) starts MongoDB, the backend, the website and `cloudflared`. It uses **its own empty database**, not your local MongoDB.
- The website is built with `VITE_API_URL=same-origin`, and `deploy/tunnel/nginx.conf` routes `/api`, `/uploads`, `/showcase` and `/health` to the backend, so the page and the API share one address and no CORS setup is needed.
- **The address changes on every start.** The script restarts the backend with the new address so certificates and verify links point to it. Links and certificates made in an earlier run keep the old address.
- A strong login-signing secret is generated once into `deploy/tunnel/.jwt_secret` (git-ignored); it is the only secret the script creates.
- Sign-up codes: from `backend\.env`. With `DEV_SHOW_OTP=true` the code shows on the page (anyone can sign up); with SMTP settings it is e-mailed.
- Booth mode (phone QR code) is off in this stack; run it on the laptop with `docker compose up` or the dev servers.
- Quick tunnels are for testing: Cloudflare gives no uptime promise. For an always-on host see [DEPLOY_ORACLE.md](DEPLOY_ORACLE.md).

## If something fails
| Symptom | Likely cause and fix |
|---|---|
| "Docker is not running" | Start Docker Desktop and wait for "Engine running" |
| "No tunnel address found" | `docker compose -f docker-compose.tunnel.yml logs tunnel`; usually no internet, or Cloudflare is slow: run the script again |
| Page loads but calls fail | Hard-reload; the address changed after a restart, so use the newly printed one |
| Build stops | Send the last 40 lines of the log |
