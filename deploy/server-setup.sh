#!/usr/bin/env bash
# One-time setup of a fresh Ubuntu 24.04 server (run as root): Docker, a 2 GB swap file (safety net for memory spikes
# while the models load), and a firewall that allows only SSH, HTTP and HTTPS. Works on DigitalOcean-style and Oracle Cloud images.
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

if grep -qi oracle /sys/devices/virtual/dmi/id/chassis_asset_tag 2>/dev/null; then
  # Oracle Cloud Ubuntu images ship iptables rules that reject everything except SSH, and ufw fights with them.
  # Open 80 and 443 in iptables directly (the cloud-side Security List must allow them too: see docs/deployment/DEPLOY_ORACLE.md).
  apt-get install -y iptables-persistent
  for port in 80 443; do
    iptables -C INPUT -p tcp --dport "$port" -j ACCEPT 2>/dev/null || iptables -I INPUT 1 -p tcp --dport "$port" -j ACCEPT
  done
  netfilter-persistent save
else
  ufw allow OpenSSH
  ufw allow 80/tcp
  ufw allow 443/tcp
  ufw --force enable
fi

echo
echo "Done. Docker: $(docker --version)"
echo "Swap:"; swapon --show
echo "Next: create backend/.env and .env (DOMAIN=...), then run:"
echo "  docker compose -f docker-compose.prod.yml up -d --build"
