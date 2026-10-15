#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ "$(uname -s)" != Linux || "$(uname -m)" != x86_64 ]]; then
  echo 'This bootstrap requires x86_64 Linux. See CLOUD.md for Windows.' >&2
  exit 1
fi
if [[ "$(id -u)" == 0 ]]; then
  APT=(apt-get)
else
  APT=(sudo -n apt-get)
fi
"${APT[@]}" update -qq
DEBIAN_FRONTEND=noninteractive "${APT[@]}" install -y --no-install-recommends \
  python3-venv git ca-certificates mono-complete xvfb xauth \
  libopenal1 liblua5.4-0 libgdiplus libgl1 libgl1-mesa-dri libglu1-mesa \
  libsdl2-2.0-0 lsb-release
python3 -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check -r requirements.txt
# The starter/ROM is a runtime dependency, never part of this Git repository.
if [[ ! -f 'starter/single-player/Street Fighter II Turbo (U).smc' && -z "${MK_ROM:-}" ]]; then
  if [[ -e starter && ! -d starter/.git ]]; then
    echo 'starter exists but is not a Git checkout; set MK_ROM or move it aside.' >&2
    exit 1
  fi
  if [[ ! -d starter/.git ]]; then
    git init -q starter
    git -C starter remote add origin https://github.com/gbardis/gamebot-competition.git
  fi
  git -C starter fetch --depth 1 origin d73d0fc2c83937fbbc6fb1d7ee6eb6670e5ce16d
  git -C starter checkout --detach FETCH_HEAD
fi
mkdir -p .codex/logs
export LIBGL_ALWAYS_SOFTWARE=1
export ALSOFT_DRIVERS=null
.venv/bin/python tools/setup_rig.py 2>&1 | tee .codex/logs/setup.log
.venv/bin/python tools/cloud_check.py --smoke --gates 2>&1 | tee .codex/logs/validation.log
echo 'Setup validated. No training has been started.'
