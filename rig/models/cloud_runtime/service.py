"""Detached current-host service; this cannot extend the cloud host lifetime."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

LOCAL = Path('/workspace/.model-kombat-env')
ROOT = Path('/workspace/model-kombat')
sys.path.insert(0, str(ROOT / 'tools'))
from cloud_common import FINAL_CUTOFF, now

HEARTBEAT = LOCAL / 'service-heartbeat.json'
STOP = LOCAL / 'stop-after-chunk'
BOOT = Path('/proc/sys/kernel/random/boot_id').read_text().strip()


def read_json(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def identity(pid):
    try:
        data = Path(f'/proc/{pid}/stat').read_text().rsplit(')', 1)[1].split()
        return None if data[0] == 'Z' else data[19]
    except (OSError, IndexError):
        return None


def active_jobs():
    found = []
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit() or int(entry.name) == os.getpid():
            continue
        try:
            args = (entry / 'cmdline').read_bytes().split(b'\0')
            names = {Path(a.decode()).name for a in args if a}
            relevant = names & {'supervise.py', 'cloud_run.py', 'cloud_results.py',
                                'ppo.py', 'report.py', 'EmuHawk.exe'}
            if not relevant:
                continue
            try:
                cwd = (entry / 'cwd').readlink()
            except PermissionError as exc:
                raise RuntimeError('Cannot inspect existing jobs in this restricted process context; use the authorized runtime context') from exc
            if relevant and (cwd == ROOT or ROOT in cwd.parents) and identity(int(entry.name)):
                found.append(int(entry.name))
        except (OSError, UnicodeError):
            continue
    return found


def heartbeat(state, **extra):
    try:
        from cloud_common import iteration
        checkpoint = iteration()
    except Exception:
        checkpoint = None  # A trainer may be replacing the checkpoint right now.
    record = dict(pid=os.getpid(), process_start=identity(os.getpid()), boot_id=BOOT,
                  updated=now().isoformat(), state=state,
                  checkpoint_iteration=checkpoint,
                  supervisor=read_json(LOCAL / 'supervisor-status.json'), **extra)
    temp = HEARTBEAT.with_suffix('.tmp')
    temp.write_text(json.dumps(record, indent=2) + '\n')
    temp.replace(HEARTBEAT)


def status():
    record = read_json(HEARTBEAT)
    record['alive'] = bool(record and record.get('boot_id') == BOOT and
                           identity(record.get('pid')) == record.get('process_start'))
    record['active_job_pids'] = active_jobs()
    print(json.dumps(record, indent=2))
    return record['alive']


def detached(args, log):
    """Fork away from the launcher, its session, terminal and standard streams."""
    pid = os.fork()
    if pid:
        _, result = os.waitpid(pid, 0)
        if result:
            raise RuntimeError('Detach failed')
        return
    os.setsid()
    if os.fork():
        os._exit(0)
    signal.signal(signal.SIGHUP, signal.SIG_IGN)
    with open(os.devnull, 'rb') as src, open(log, 'ab', buffering=0) as dst:
        os.dup2(src.fileno(), 0)
        os.dup2(dst.fileno(), 1)
        os.dup2(dst.fileno(), 2)
    os.chdir(ROOT)
    os.execv(args[0], args)


def recover_lock():
    if active_jobs():
        raise RuntimeError('An existing job is still active; refusing duplicate work')
    lock = ROOT / '.codex/job.lock'
    if lock.exists():
        old = read_json(lock)
        if not old.get('pid') or identity(old['pid']):
            raise RuntimeError('Lock owner is live or unknown; manual inspection required')
        from cloud_check import verify
        verify()
        with (ROOT / 'rig/models/cloud_service_recoveries.jsonl').open('a') as handle:
            handle.write(json.dumps(dict(status='service_recovered_stale_lock',
                                        previous_lock=old, observed=now().isoformat())) + '\n')
        lock.unlink()


def run(push):
    with (LOCAL / 'service.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        signal.signal(signal.SIGHUP, signal.SIG_IGN)
        stopping = False
        def stop(signum, frame):
            nonlocal stopping
            stopping = True
            STOP.touch()
        signal.signal(signal.SIGTERM, stop)
        signal.signal(signal.SIGINT, stop)
        restarts = 0
        try:
            while now() < FINAL_CUTOFF and not STOP.exists() and not stopping:
                recover_lock()
                from cloud_check import verify
                verify()
                cmd = [str(LOCAL / 'bin/run-headless'), sys.executable, '-u',
                       str(LOCAL / 'supervise.py')]
                if push:
                    cmd.append('--push')
                with (ROOT / '.codex/logs/supervisor.log').open('ab', buffering=0) as log:
                    proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=log,
                                            stderr=subprocess.STDOUT, close_fds=True)
                    while proc.poll() is None:
                        heartbeat('running', launcher_pid=proc.pid, restarts=restarts)
                        time.sleep(10)
                state = read_json(LOCAL / 'supervisor-status.json').get('state', '')
                # Application failures require diagnosis; only external signal loss
                # can trigger recovery. Never overlap an orphaned training worker.
                if proc.returncode not in (-9, -15, 137, 143) or STOP.exists() or stopping or 'failed' in state:
                    heartbeat('stopped' if proc.returncode == 0 else 'needs inspection',
                              returncode=proc.returncode, restarts=restarts)
                    return
                restarts += 1
                if restarts > 3:
                    raise RuntimeError('Signal recovery limit reached; inspect host stability')
                deadline = time.monotonic() + 1200
                while active_jobs():
                    heartbeat('waiting for surviving job before recovery', restarts=restarts)
                    if time.monotonic() >= deadline or now() >= FINAL_CUTOFF or STOP.exists():
                        raise RuntimeError('Surviving job requires inspection; no duplicate started')
                    time.sleep(10)
                heartbeat('recovering after external signal', restarts=restarts)
            heartbeat('stopped at request or cutoff', restarts=restarts)
        except BaseException as exc:
            heartbeat('needs inspection', error=str(exc), restarts=restarts)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['start', 'run', 'status', 'stop'])
    parser.add_argument('--push', action='store_true')
    args = parser.parse_args()
    if args.action == 'status':
        status()
    elif args.action == 'stop':
        STOP.touch()
        print('Stop requested; current operation will finish and be preserved.')
    elif args.action == 'run':
        run(args.push)
    else:
        old = read_json(HEARTBEAT)
        if old.get('boot_id') == BOOT and identity(old.get('pid')) == old.get('process_start') and old:
            raise RuntimeError('Service already running')
        if STOP.exists():
            raise RuntimeError('Stop flag exists; inspect and explicitly remove it before restart')
        if active_jobs():
            raise RuntimeError('Existing job detected; finish it before starting the service')
        if now() >= FINAL_CUTOFF:
            raise RuntimeError('Cutoff passed; new user deadline required')
        cmd = [sys.executable, str(Path(__file__).resolve()), 'run']
        if args.push:
            cmd.append('--push')
        detached(cmd, ROOT / '.codex/logs/service.log')
        print('Detached launcher returned; verify service.py status and advancing training log.')


if __name__ == '__main__':
    main()
