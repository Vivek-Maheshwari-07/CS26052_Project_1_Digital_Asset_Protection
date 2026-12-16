# Deploy on one free server (Oracle Cloud Always Free)

Hugging Face's free tier does not allow Docker Spaces or a CPU Space for this backend (checked 16 Dec 2026: Docker is marked Paid; Gradio
Spaces on the free tier run on ZeroGPU only). This guide hosts the **whole app on one always-free server** instead:

```
Browser -> https://<name>.duckdns.org -> Caddy (HTTPS) -> frontend (nginx) and backend (FastAPI) -> MongoDB (container, on the same server)
```

It uses `docker-compose.prod.yml`, `deploy/Caddyfile` and `deploy/server-setup.sh`. Vercel is not needed (the website is served by the same
server), and neither is MongoDB Atlas (a MongoDB container with a disk volume is simpler and the data survives restarts, unlike a Space).

## What you create (accounts and clicks that only you can do)
1. **Oracle Cloud account** (cloud.oracle.com, Always Free). Sign-up asks for a card for identity check only; the Always Free resources are not charged.
   Pick the **home region** with care: it cannot be changed, and free ARM machines are sometimes "out of capacity" in busy regions (try another region or retry later).
2. **A VM.** Compute > Instances > Create instance:
   - Image: **Ubuntu 24.04** (the aarch64 / ARM image).
   - Shape: **Ampere** `VM.Standard.A1.Flex`, **2 OCPU and 12 GB memory** (the free allowance is up to 4 OCPU and 24 GB in total). The backend needs about 3 GB; do not use the tiny 1 GB x86 "Micro" shape.
   - Networking: give it a **public IPv4 address**. Add your **SSH public key** (or let Oracle generate one and download the private key; keep it safe).
   - Boot volume: 50 GB is enough.
3. **Open ports 80 and 443 in the cloud firewall.** Networking > Virtual cloud networks > your VCN > Security Lists > Default > Add Ingress Rules: source `0.0.0.0/0`, TCP, destination ports `80` and `443`.
4. **A free name for the server.** At duckdns.org sign in, create a subdomain (for example `provenance-demo`) and set its IP to the VM's public IP.
   Result: `provenance-demo.duckdns.org`. Caddy cannot get an HTTPS certificate for a bare IP address.

## On the server (over SSH)
```bash
ssh ubuntu@<public-ip>
sudo -i
git clone https://github.com/Vivek-Maheshwari-07/CS26052_Project_1_Digital_Asset_Protection.git app
cd app
bash deploy/server-setup.sh          # Docker, 2 GB swap, firewall (also opens 80/443 in Oracle's iptables)
```
Then create the two settings files (type the secrets here, never in chat or git):
```bash
cp backend/.env.example backend/.env
nano backend/.env     # set JWT_SECRET (a long random string); either SMTP_* for real sign-up codes, or DEV_SHOW_OTP=true for a demo
echo "DOMAIN=provenance-demo.duckdns.org" > .env       # your DuckDNS name, no https://
docker compose -f docker-compose.prod.yml up -d --build
```
- The first build downloads about 1.5 GB and takes 10 to 25 minutes on the ARM server. Watch it with `docker compose -f docker-compose.prod.yml logs -f backend`.
- Caddy gets the HTTPS certificate by itself once the name points at the server and ports 80 and 443 are open.
- Generate a secret: `openssl rand -hex 32`.

## Check it
1. `https://<name>.duckdns.org/health` answers `{"status":"ok"}`.
2. Open `https://<name>.duckdns.org`, sign up, register a photo, check a cropped copy, open the evidence page, download the certificate.

## Update after new commits
```bash
cd ~/app && git pull && docker compose -f docker-compose.prod.yml up -d --build
```
Uploaded images and the database live in Docker volumes and survive restarts and rebuilds (`docker compose ... down` keeps them; `down -v` deletes them).

## Limits and cautions
- **Booth mode** (QR code to the laptop's address) is for the laptop, not this server.
- **Idle reclaim:** Oracle may reclaim an Always Free VM that stays almost idle for 7 days (CPU, network and memory all very low). Keep using it, and open the site before the viva.
- **ARM build:** the Python packages have ARM builds (checked), but the image has not been built on an ARM machine yet; if the build stops, send the last 40 lines of the log.
- **Backups:** `docker compose -f docker-compose.prod.yml exec mongo mongodump --archive > backup.archive` from time to time.
- Keep the SSH key private. Do not put `backend/.env` or `.env` in git (they are ignored).

## If something fails
| Symptom | Likely cause and fix |
|---|---|
| "Out of capacity" when creating the VM | Retry later, or create it in another availability domain / region |
| Site does not open, `curl` from your laptop times out | Port 80/443 missing in the Security List (step 3), or the server's iptables (rerun `bash deploy/server-setup.sh`) |
| Caddy log says it cannot get a certificate | The DuckDNS name does not point at the VM's public IP yet, or ports 80/443 are closed |
| Build is killed | Out of memory: use at least 2 OCPU and 12 GB, or check `swapon --show` |
| Site loads but calls fail | `DOMAIN` in the root `.env` differs from the address in the browser |
