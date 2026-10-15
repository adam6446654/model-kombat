"""Environment helpers only; no policy or training algorithm changes."""
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / 'rig/models'
PKT = timezone(timedelta(hours=5))
FINAL_CUTOFF = datetime.fromisoformat('2026-10-17T09:00:00+05:00')
TRAIN_CUTOFF = FINAL_CUTOFF - timedelta(hours=1)


def now():
    return datetime.now(PKT)


def cpu_count():
    count = len(os.sched_getaffinity(0)) if hasattr(os, 'sched_getaffinity') else (os.cpu_count() or 1)
    quota = Path('/sys/fs/cgroup/cpu.max')
    if quota.exists():
        limit, period = quota.read_text().split()
        if limit != 'max':
            count = min(count, max(1, math.floor(int(limit) / int(period))))
    return count


def runtime_env():
    env = os.environ.copy()
    env.update({k: '1' for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS')})
    env.update(LIBGL_ALWAYS_SOFTWARE='1', ALSOFT_DRIVERS='null', PYTHONUNBUFFERED='1')
    return env


def iteration(tag='ppo2'):
    import numpy as np
    with np.load(MODELS / (tag + '_state.npz'), allow_pickle=False) as state:
        return int(state['iteration'])


@contextmanager
def job_lock():
    path = ROOT / '.codex/job.lock'
    path.parent.mkdir(exist_ok=True)
    try:
        handle = path.open('x')
    except FileExistsError:
        raise RuntimeError('Another cloud job holds .codex/job.lock. Inspect its PID before removing a stale lock.')
    with handle:
        json.dump({'pid': os.getpid(), 'started': now().isoformat()}, handle)
    try:
        yield
    finally:
        path.unlink(missing_ok=True)


def run_logged(cmd, log_path, timeout):
    """Run an owned process tree and clean it up on timeout/interruption."""
    if timeout <= 0:
        raise TimeoutError('The configured cutoff has passed.')
    log_path.parent.mkdir(parents=True, exist_ok=True)
    print('Running; log:', log_path, flush=True)
    kwargs = {'start_new_session': True} if os.name != 'nt' else {}
    if os.name == 'nt':
        startup = subprocess.STARTUPINFO()
        startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startup.wShowWindow = 0
        kwargs['startupinfo'] = startup
    with log_path.open('a', encoding='utf-8') as log:
        log.write('\n[%s] %s\n' % (now().isoformat(), ' '.join(map(str, cmd))))
        log.flush()
        proc = subprocess.Popen(list(map(str, cmd)), cwd=ROOT, env=runtime_env(),
                                stdout=log, stderr=subprocess.STDOUT, **kwargs)
        try:
            code = proc.wait(timeout=timeout)
            if code:
                raise RuntimeError('Command failed (%s). See %s' % (code, log_path))
        except BaseException:
            if os.name == 'nt':
                subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'],
                               capture_output=True, check=False)
            else:
                try:
                    os.killpg(proc.pid, signal.SIGTERM)
                    time.sleep(1)
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            proc.wait()
            raise
