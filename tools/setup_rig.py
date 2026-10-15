"""Sets up the test rig on a new machine: downloads the official BizHawk 2.11.1
release, checks its SHA-256, unpacks it into rig/BizHawk, and checks the ROM.

    python tools/setup_rig.py

The ROM comes from the competition's 2018 starter repository; clone it NEXT TO
this project folder:
    git clone https://github.com/gbardis/gamebot-competition starter
or point MK_ROM at "Street Fighter II Turbo (U).smc".
"""
import hashlib
import copy
import os
import subprocess
import sys
import tarfile
import urllib.request
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RIG = os.path.join(ROOT, 'rig')
BASE = 'https://github.com/TASEmulators/BizHawk/releases/download/2.11.1/'
FILES = {
    'nt': ('BizHawk-2.11.1-win-x64.zip', 'dd7cbd5e205b09c5bce6afabc4f8aa525acc0bbeb9753b198a8db3fe6a5e5717'),
    'posix': ('BizHawk-2.11.1-linux-x64.tar.gz', '38c9c12287e337a0a6923fd527767c853457d61d71e7d8ad1a772d64ce8bc93f'),
}


def main():
    name, sha = FILES['nt' if os.name == 'nt' else 'posix']
    dl = os.path.join(RIG, 'dl')
    os.makedirs(dl, exist_ok=True)
    path = os.path.join(dl, name)
    if not os.path.exists(path):
        print('downloading ' + name)
        urllib.request.urlretrieve(BASE + name, path)
    h = hashlib.sha256(open(path, 'rb').read()).hexdigest()
    if h != sha:
        sys.exit('SHA-256 mismatch for %s: %s' % (name, h))
    print('checksum OK')
    dest = os.path.join(RIG, 'BizHawk')
    os.makedirs(dest, exist_ok=True)
    if name.endswith('.zip'):
        zipfile.ZipFile(path).extractall(dest)
    else:
        # The official Linux tarball has one versioned directory; the Windows
        # ZIP is flat. Strip that wrapper so rig.EMU resolves on either platform.
        with tarfile.open(path) as archive:
            members = archive.getmembers()
            launcher = next(m.name for m in members if m.name.endswith('/EmuHawkMono.sh'))
            prefix = launcher.rsplit('/', 1)[0] + '/'
            flattened = []
            for member in members:
                if member.name.rstrip('/') == prefix.rstrip('/'):
                    continue
                if not member.name.startswith(prefix):
                    sys.exit('Unexpected layout in the verified Linux archive: ' + member.name)
                member = copy.copy(member)
                member.name = member.name[len(prefix):]
                flattened.append(member)
            kwargs = {'filter': 'data'} if hasattr(tarfile, 'data_filter') else {}
            archive.extractall(dest, members=flattened, **kwargs)
        for root, _, files in os.walk(dest):
            for f in files:
                if f.endswith('.sh'):
                    os.chmod(os.path.join(root, f), 0o755)
        print('Linux: needs mono (mono-complete), and xvfb if there is no display')
    print('unpacked into ' + dest)
    sys.path.insert(0, RIG)
    import rig
    rom = next((p for p in rig.ROM_CANDIDATES if os.path.isfile(p)), None)
    print('ROM: ' + (rom or 'NOT FOUND - clone the starter next to this folder or set MK_ROM'))
    print('emulator: ' + rig.EMU + (' (found)' if os.path.exists(rig.EMU) else ' (NOT FOUND)'))
    if not rom or not os.path.exists(rig.EMU):
        sys.exit('Setup incomplete: ROM or emulator missing.')
    if rom and os.path.exists(rig.EMU):
        print('smoke test: one round, learned policy vs a standing opponent ...')
        r = subprocess.run([sys.executable, os.path.join(RIG, 'play.py'), '--p1', 'agent', '--p2', 'idle',
                            '--rounds', '1'], cwd=RIG, capture_output=True, text=True, timeout=600)
        print(r.stdout[-600:] or r.stderr[-1500:])
        if r.returncode or 'round 1:' not in r.stdout or 'agent vs idle:' not in r.stdout:
            print(r.stderr[-3000:])
            sys.exit('Emulator smoke test failed. Resolve startup before training.')


if __name__ == '__main__':
    main()
