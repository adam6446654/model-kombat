"""Verify handoff integrity, resume compatibility and real emulator readiness."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

from cloud_common import ROOT, MODELS, cpu_count, iteration, job_lock, now, run_logged


def verify():
    manifest = json.loads((ROOT / 'docs/handoff-manifest.json').read_text())
    protected = {p: h for p, h in manifest['files'].items()
                 if p == 'bot.py' or p.startswith(('mk/', 'rig/states/', 'rig/data/', 'teacher/'))
                 or p == 'rig/bridge.lua'}
    bad = []
    for name, expected in protected.items():
        path = ROOT / name
        if not path.is_file():
            bad.append(name)
            continue
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        normalized = manifest.get('normalized_text_files', {}).get(name)
        if digest != expected and (not normalized or hashlib.sha256(data.replace(b'\r\n', b'\n')).hexdigest() != normalized):
            bad.append(name)
    if bad:
        raise RuntimeError('Protected handoff files differ: ' + ', '.join(bad))
    import numpy as np
    with np.load(MODELS / 'ppo2_state.npz', allow_pickle=False) as z:
        required = {'pi_W0': (64, 50), 'pi_W1': (64, 64), 'pi_W2': (16, 64)}
        for key, shape in required.items():
            if z[key].shape != shape:
                raise RuntimeError('Incompatible checkpoint shape for ' + key)
        if not all(np.isfinite(z[k]).all() for k in z.files):
            raise RuntimeError('Checkpoint contains nonfinite values')
    print('Protected files verified:', len(protected), '| ppo2 iteration:', iteration(),
          '| available CPUs:', cpu_count(), flush=True)
    stats_path = MODELS / 'ppo2_opponents.json'
    if stats_path.exists():
        stats = json.loads(stats_path.read_text())
        if not isinstance(stats, dict) or any(not isinstance(k, str) or not isinstance(v, (int, float))
                                            or not np.isfinite(v) or not 0 <= v <= 1 for k, v in stats.items()):
            raise RuntimeError('Opponent table contains invalid win-rate estimates.')
        print('Prioritised opponent table verified:', len(stats), 'entries.', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--smoke', action='store_true')
    parser.add_argument('--gates', action='store_true')
    args = parser.parse_args()
    verify()
    if not (args.smoke or args.gates):
        return
    ready = ROOT / '.codex/ready.json'
    ready.unlink(missing_ok=True)
    with job_lock():
        if args.smoke:
            log = ROOT / '.codex/logs/smoke.log'
            offset = log.stat().st_size if log.exists() else 0
            run_logged([sys.executable, ROOT / 'rig/play.py', '--p1', 'agent', '--p2', 'idle', '--rounds', '1'], log, 600)
            with log.open('rb') as handle:
                handle.seek(offset)
                text = handle.read().decode('utf-8', errors='replace')
            if not re.search(r'round 1:', text) or 'agent vs idle:' not in text or 'fallbacks=0' not in text:
                raise RuntimeError('Real-game smoke evidence incomplete. See ' + str(log))
            print('Real-game round completed with zero fallbacks.', flush=True)
        if args.gates:
            log = ROOT / '.codex/logs/gates.log'
            offset = log.stat().st_size if log.exists() else 0
            run_logged([sys.executable, ROOT / 'tests/run_all.py'], log, 900)
            with log.open('rb') as handle:
                handle.seek(offset)
                text = handle.read().decode('utf-8', errors='replace')
            if 'ALL GATES PASSED' not in text:
                raise RuntimeError('Gate success marker missing. See ' + str(log))
            print('ALL GATES PASSED', flush=True)
        if args.smoke and args.gates:
            ready.write_text(json.dumps({'validated_at': now().isoformat(), 'python': sys.executable}) + '\n')
            print('Ready for training. No training was started.')


if __name__ == '__main__':
    main()
