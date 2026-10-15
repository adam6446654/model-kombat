#!/usr/bin/env bash
set -euo pipefail
cd /workspace/model-kombat
[[ $(uname -s) == Linux && $(uname -m) == x86_64 ]]
source /etc/os-release
[[ $ID == debian && $VERSION_CODENAME == trixie ]]
deps=/workspace/.model-kombat-env
mkdir -p "$deps"/{bin,cache,root,apt/lists/partial,apt/archives/partial}
cat > "$deps/apt/sources.list" <<'EOF'
deb [signed-by=/usr/share/keyrings/debian-archive-keyring.gpg] https://deb.debian.org/debian trixie main
deb [signed-by=/usr/share/keyrings/debian-archive-keyring.gpg] https://deb.debian.org/debian trixie-updates main
deb [signed-by=/usr/share/keyrings/debian-archive-keyring.gpg] https://security.debian.org/debian-security trixie-security main
EOF
cat > "$deps/apt/apt.conf" <<'EOF'
Dir::Etc::sourcelist "/workspace/.model-kombat-env/apt/sources.list";
Dir::Etc::sourceparts "-";
Dir::State::lists "/workspace/.model-kombat-env/apt/lists";
Dir::Cache::archives "/workspace/.model-kombat-env/apt/archives";
EOF
# Signed Debian metadata and package checksums remain enabled. Download only;
# do not install into system directories or run Debian maintainer scripts.
apt_args=(-o Dir::Etc::parts=- -c "$deps/apt/apt.conf" -o Debug::NoLocking=true)
/usr/bin/apt-get "${apt_args[@]}" update
/usr/bin/apt-get "${apt_args[@]}" --download-only --no-install-recommends -y install \
  mono-complete xvfb xauth libopenal1 liblua5.4-0 libgdiplus \
  libgl1 libgl1-mesa-dri libglu1-mesa libsdl2-2.0-0 lsb-release
for package in "$deps"/apt/archives/*.deb; do
  dpkg-deb -x "$package" "$deps/root"
done
cat > "$deps/bin/mono" <<'EOF'
#!/bin/sh
export LD_LIBRARY_PATH="/workspace/.model-kombat-env/root/usr/lib:/workspace/.model-kombat-env/root/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export MONO_CFG_DIR=/workspace/.model-kombat-env/root/etc
export MONO_GAC_PREFIX=/workspace/.model-kombat-env/root/usr
exec /workspace/.model-kombat-env/root/usr/bin/mono "$@"
EOF
chmod +x "$deps/bin/mono"
cat > "$deps/emuhawk.sh" <<'EOF'
#!/bin/sh
cd /workspace/model-kombat/rig/BizHawk
export LD_LIBRARY_PATH="$PWD/dll:$PWD:/usr/lib/x86_64-linux-gnu"
export MONO_CRASH_NOFILE=1
export MONO_WINFORMS_XIM_STYLE=disabled
exec mono EmuHawk.exe "$@"
EOF
cat > "$deps/bin/run-headless" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
source /workspace/.model-kombat-env/activate.sh
if [[ -n ${DISPLAY:-} ]]; then
  exec "$@"
fi
exec xvfb-run -a "$@"
EOF
chmod +x "$deps/emuhawk.sh" "$deps/bin/run-headless"
cat > "$deps/activate.sh" <<'EOF'
export PATH="/workspace/.model-kombat-env/bin:/workspace/.model-kombat-env/root/usr/bin:$PATH"
export MK_EMUHAWK=/workspace/.model-kombat-env/emuhawk.sh
export XDG_CACHE_HOME=/workspace/.model-kombat-env/cache
export LIBGL_ALWAYS_SOFTWARE=1
export ALSOFT_DRIVERS=null
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
EOF
source "$deps/activate.sh"
python3 -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check -r requirements.txt
.venv/bin/python -m pip check
if [[ ! -f 'starter/single-player/Street Fighter II Turbo (U).smc' && -z ${MK_ROM:-} ]]; then
  if [[ -e starter ]]; then
    echo 'Existing starter lacks the ROM; preserve it and supply MK_ROM or repair that dependency separately.' >&2
    exit 1
  fi
  git clone --no-checkout https://github.com/gbardis/gamebot-competition.git starter
  git -C starter checkout --detach d73d0fc2c83937fbbc6fb1d7ee6eb6670e5ce16d
fi
mkdir -p .codex/logs
run-headless .venv/bin/python -u tools/setup_rig.py 2>&1 | tee .codex/logs/setup.log
run-headless .venv/bin/python -u tools/cloud_check.py --smoke --gates 2>&1 | tee .codex/logs/validation.log
git diff --exit-code
echo 'Environment validated; no training started.'
