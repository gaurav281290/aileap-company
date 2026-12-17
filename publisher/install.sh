#!/usr/bin/env bash
# Install the AiLeap publisher on the VPS. Run as root. Idempotent.
# Touches only: user aileap, /opt/aileap-publisher, /etc/aileap, aileap-* systemd units,
# apt packages xvfb x11vnc python3-venv libatomic1, and a swap file if the machine has none.
set -euo pipefail
REPO_SSH="git@github.com:gaurav281290/aileap-company.git"
HOME_DIR=/opt/aileap-publisher

id aileap >/dev/null 2>&1 || useradd --system --create-home --home-dir "$HOME_DIR" --shell /bin/bash aileap
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq xvfb x11vnc python3-venv libatomic1 >/dev/null

if [ -z "$(swapon --show --noheadings)" ]; then
  fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap -q /swapfile && swapon /swapfile
  grep -q '^/swapfile ' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

chmod 700 "$HOME_DIR"
install -d -m 700 -o aileap -g aileap "$HOME_DIR"/{.ssh,profiles,work,vnc}
install -d -m 700 /etc/aileap
[ -f /etc/aileap/aileap.env ] || install -m 600 /dev/null /etc/aileap/aileap.env

sudo -u aileap bash -c "
  [ -f ~/.ssh/id_ed25519 ] || ssh-keygen -q -t ed25519 -N '' -C aileap-publisher -f ~/.ssh/id_ed25519
  ssh-keyscan -t ed25519 github.com 2>/dev/null >> ~/.ssh/known_hosts
  sort -u -o ~/.ssh/known_hosts ~/.ssh/known_hosts
  grep -q github.com ~/.ssh/known_hosts || { echo 'could not record github.com host key'; exit 1; }
"
echo "DEPLOY_KEY: $(cat "$HOME_DIR/.ssh/id_ed25519.pub")"

if [ "${1:-}" = "--with-repo" ]; then
  sudo -u aileap bash -ec "
    cd $HOME_DIR
    [ -d repo/.git ] || git clone -q $REPO_SSH repo
    cd repo && git config user.name aileap-publisher && git config user.email aileap-publisher@users.noreply.github.com
    git pull -q --rebase
    [ -d ../venv ] || python3 -m venv ../venv
    ../venv/bin/pip install -q --upgrade pip playwright
  "
  # Unit files are NOT taken from the checkout (the aileap user can write it); the owner's Mac
  # copies them as root with publisher/push_units.sh.
  systemctl daemon-reload
  systemctl enable --now aileap-xvfb.service
  echo "installed; timer NOT enabled (enable at switch-over: systemctl enable --now aileap-publisher.timer)"
fi
