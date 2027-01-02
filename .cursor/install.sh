#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Prepare an Ubuntu x86-64 cloud agent for Open PTY. Safe to run again.
#
# Secrets never belong in this folder. Add MAPILLARY_ACCESS_TOKEN as a
# Runtime Secret in the Cloud Agents dashboard. The scripts read it from
# the environment.
set -euo pipefail
cd "$(dirname "$0")/.."

NODE=24.20.0
UV=0.13.13
export DEBIAN_FRONTEND=noninteractive
export PATH="/opt/open-pty/bin:$HOME/.local/bin:$PATH"

[ "$(uname -m)" = x86_64 ] || { echo 'Blender for Python needs x86-64 Linux.' >&2; exit 1; }

# System packages: FFmpeg for the videos, libraries that Blender loads.
packages=(ca-certificates curl ffmpeg git python3 xz-utils libegl1 libgl1 libgomp1 libice6
  libsm6 libx11-6 libxfixes3 libxi6 libxkbcommon0 libxrender1 libxxf86vm1)
if ! dpkg -s "${packages[@]}" >/dev/null 2>&1; then
  sudo apt-get update -qq
  sudo apt-get install -y -qq "${packages[@]}"
fi

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

# The browser checks open the installed Chrome.
if [ ! -x /opt/google/chrome/chrome ]; then
  curl -fsSL --retry 3 -o "$work/chrome.deb" https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
  chmod 755 "$work" && chmod 644 "$work/chrome.deb"
  sudo apt-get update -qq
  sudo apt-get install -y -qq "$work/chrome.deb"
fi

if [ "$(/opt/open-pty/bin/node --version 2>/dev/null || true)" != "v$NODE" ]; then
  file="node-v$NODE-linux-x64.tar.xz"
  curl -fsSL --retry 3 -o "$work/$file" "https://nodejs.org/dist/v$NODE/$file"
  curl -fsSL --retry 3 -o "$work/sums" "https://nodejs.org/dist/v$NODE/SHASUMS256.txt"
  (cd "$work" && grep " $file\$" sums | sha256sum -c -)
  sudo mkdir -p /opt/open-pty
  sudo tar -xJf "$work/$file" -C /opt/open-pty --strip-components=1
fi

if [ "$(uv --version 2>/dev/null | cut -d' ' -f2)" != "$UV" ]; then
  curl -fsSL --retry 3 "https://astral.sh/uv/$UV/install.sh" | env UV_NO_MODIFY_PATH=1 sh
fi

# Put these versions first in the agent's own shells.
line='export PATH="/opt/open-pty/bin:$HOME/.local/bin:$PATH"'
for profile in "$HOME/.bashrc" "$HOME/.profile"; do
  touch "$profile"
  # Ubuntu's .bashrc returns early in scripts, so the line goes first.
  grep -qxF "$line" "$profile" || { { echo "$line"; cat "$profile"; } > "$work/profile"; cat "$work/profile" > "$profile"; }
done

npm ci --no-audit --no-fund

# The pinned map extract goes first: its cache limit also counts the tools.
python3 scripts/download.py

environment() { # folder, Python version, packages
  local folder=$1 version=$2; shift 2
  [ -x "$folder/bin/python" ] || uv venv -q --python "$version" "$folder"
  uv pip install -q --python "$folder/bin/python" "$@"
}
environment .cache/venv 3.12 -r requirements.txt
environment .cache/mly-tools 3.12 mapbox-vector-tile==2.3.0
environment .venv-blender 3.13 bpy==5.3.1 shapely==2.1.2

.venv-blender/bin/python -c 'import bpy; print("Blender", bpy.app.version_string)'
echo "Node $(node --version), $(/opt/google/chrome/chrome --version)"
echo 'Open PTY is ready.'
