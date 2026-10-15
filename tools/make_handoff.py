"""Builds the handoff zip for running training on another machine.

    python tools/make_handoff.py

Leaves out the emulator (downloaded by tools/setup_rig.py), the ROM, traces,
screenshots, caches and temporary training files."""
import os
import time
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {os.path.normpath(os.path.join(ROOT, d)) for d in (
    'rig/BizHawk', 'rig/dl', 'rig/traces', 'rig/shots', 'rig/runs', 'handoff', '.git',
    'tools/ildump/bin', 'tools/ildump/obj', 'tools/traces')}
SKIP_EXT = ('.smc', '.sfc', '.pyc')


def skip_file(rel):
    name = os.path.basename(rel)
    if name.endswith(SKIP_EXT):
        return True
    if rel.replace('\\', '/').startswith('rig/models/') and (
            name.startswith('roll_') or name.endswith('_params.npz') or name.startswith('smoke')):
        return True
    return name == 'calibration.json'


def main():
    out_dir = os.path.join(ROOT, 'handoff')
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, 'model-kombat-handoff-%s.zip' % time.strftime('%Y%m%d_%H%M'))
    n = size = 0
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for dirpath, dirnames, filenames in os.walk(ROOT):
            dirnames[:] = [d for d in dirnames if os.path.normpath(os.path.join(dirpath, d)) not in SKIP_DIRS
                           and d != '__pycache__']
            for f in filenames:
                full = os.path.join(dirpath, f)
                rel = os.path.relpath(full, ROOT)
                if skip_file(rel):
                    continue
                z.write(full, os.path.join('model-kombat', rel))
                n += 1
                size += os.path.getsize(full)
    print('wrote %s: %d files, %.1f MB before compression, %.1f MB zip'
          % (out, n, size / 1e6, os.path.getsize(out) / 1e6))


if __name__ == '__main__':
    main()
