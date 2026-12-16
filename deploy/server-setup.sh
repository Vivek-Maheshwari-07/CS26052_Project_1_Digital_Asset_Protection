#!/usr/bin/env bash
# One-time setup of a fresh Ubuntu 24.04 server (run as root): Docker, a 2 GB swap file (safety net for memory spikes
# while the models load), and a firewall that allows only SSH, HTTP and HTTPS.
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then
  echo "Run this as root (ssh in as root, or use sudo)." >&2
  exit 1
fi

apt-get update
apt-get install -y ca-certificates curl git ufw

if ! command -v docker >/dev/null 2>&1; then
  curl -fsSL https://get.docker.com | sh
fi

if ! swapon --show | grep -q /swapfile; then
  fallocate -l 2G /swapfile
  chmod 600 /swapfile
  mkswap /swapfile
  swapon /swapfile
  echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable

echo
echo "Done. Docker: $(docker --version)"
echo "Swap:"; swapon --show
echo "Next: create backend/.env and .env (DOMAIN=...), then run:"
echo "  docker compose -f docker-compose.prod.yml up -d --build"
