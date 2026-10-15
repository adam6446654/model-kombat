"""Run the existing cloud training/evaluation tools; never change PPO or the agent."""
import argparse
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

ROOT = Path('/workspace/model-kombat')
LOCAL = Path('/workspace/.model-kombat-env')
sys.path.insert(0, str(ROOT / 'tools'))
from cloud_common import FINAL_CUTOFF, TRAIN_CUTOFF, PKT, cpu_count, iteration, now
from cloud_check import verify

BRANCH = 'cloud/ppo2-20261015-2014'
INTERIM = datetime(2026, 10, 16, 10, tzinfo=PKT)
PYTHON = ROOT / '.venv/bin/python'
STATUS = LOCAL / 'supervisor-status.json'
SCHEDULE = LOCAL / 'evaluation-schedule.json'
STOP = LOCAL / 'stop-after-chunk'
MARKER = '\n<!-- cloud-supervisor -->\n'
PACKAGE_MARKER = '\n<!-- cloud-package-state -->\n'
stop_requested = False
PUSH_ENABLED = False


def action(at, current, last_eval_iteration, last_eval_time, interim_done,
           budget, chunk_budget):
    final_start = min(TRAIN_CUTOFF, FINAL_CUTOFF - budget)
    if at >= FINAL_CUTOFF:
        return 'cutoff'
    if at + chunk_budget >= final_start:
        return 'final evaluation'
    if not interim_done and at + chunk_budget >= INTERIM - budget:
        return 'interim evaluation'
    if current - last_eval_iteration >= 100 or at - last_eval_time + chunk_budget >= timedelta(hours=3):
        return 'periodic evaluation'
    return 'training'


def log(message):
    print(now().isoformat(), message, flush=True)


def command(args, capture=False):
    log('Running: ' + ' '.join(map(str, args)))
    return subprocess.run(list(map(str, args)), cwd=ROOT, check=True,
                          text=True, capture_output=capture)


def branch_check():
    branch = command(['git', 'branch', '--show-current'], capture=True).stdout.strip()
    if branch != BRANCH:
        raise RuntimeError('Checkout branch changed; refusing to stage or push unrelated work.')


def update_status(state, **extra):
    record = {'pid': os.getpid(), 'updated': now().isoformat(),
              'state': state, 'branch': BRANCH, **extra}
    temp = STATUS.with_suffix('.tmp')
    temp.write_text(json.dumps(record, indent=2) + '\n')
    temp.replace(STATUS)


def summary(state, current, started):
    path = ROOT / 'SUMMARY.md'
    original = path.read_text()
    head, separator, packaged = original.partition(PACKAGE_MARKER)
    head = head.split(MARKER)[0]
    section = f'''## Cloud continuation supervisor

Started: {started.isoformat()}
Updated: {now().isoformat()}
State: {state}
Machine: Debian 13 x86_64 / Python 3.12 / {cpu_count()} allocated CPUs
Workers: {max(1, cpu_count() // 2)}
Checkpoint: ppo2 iteration {current} (original handoff iteration 112)
Private preservation branch: {BRANCH}
Remote uploads enabled: {PUSH_ENABLED}

The first run resumed without --fresh. Subsequent runs use the existing
tools/cloud_run.py in 10-iteration chunks, committing each completed chunk
locally. Remote pushes occur only when separately authorized and enabled.
Evaluate while PPO is stopped after 100 iterations or about three hours;
Use three CPU rounds for interim/final reports and two for periodic reports.
Reserve up to 4 hours 15 minutes initially for evaluation and packaging before
the interim and final deadlines, adjusting from observed evaluation duration.
Training never continues beyond 2026-10-17 08:00 PKT. Final cutoff is 09:00 PKT.
No secondary run, champion watcher or policy deployment. The final 20:52 supplied
trainer/settings/report updates are integrated; active cloud progress is retained.

Per-chunk times, backups and outcomes: rig/models/cloud_sessions.jsonl.
Evaluation outputs and timestamped reports are retained under rig/models/.
This is a process in the current cloud task; it cannot guarantee the host or task
remains active. A future task must restore the saved private branch checkpoint.
'''
    path.write_text(head.rstrip() + '\n' + MARKER + section +
                    (PACKAGE_MARKER + packaged if separator else ''))


def preserve(state, started, package=False):
    verify()
    current = iteration()
    update_status('saving', iteration=current, detail=state)
    branch_check()
    summary(state, current, started)
    if package:
        command([PYTHON, 'tools/cloud_results.py'])
    command(['git', 'add', '--', 'SUMMARY.md', 'rig/models'])
    changed = subprocess.run(['git', 'diff', '--cached', '--quiet'], cwd=ROOT)
    if changed.returncode == 1:
        command(['git', 'commit', '-m', f'Preserve cloud ppo2 iteration {current}: {state}'])
    elif changed.returncode != 0:
        raise RuntimeError('Cannot inspect staged checkpoint changes.')
    if PUSH_ENABLED:
        command(['git', 'push', 'origin', f'HEAD:refs/heads/{BRANCH}'])
    sha = command(['git', 'rev-parse', 'HEAD'], capture=True).stdout.strip()
    update_status(state, iteration=current, saved_commit=sha, remote_uploaded=PUSH_ENABLED)
    return current


def request_stop(signum, frame):
    global stop_requested
    stop_requested = True
    log('Stop requested; complete the current bounded operation and preserve its result.')


def main():
    global PUSH_ENABLED
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--push', action='store_true', help='Enable remote artifact uploads only with explicit user permission')
    args = parser.parse_args()
    PUSH_ENABLED = args.push
    if args.check:
        budget, chunk = timedelta(hours=2, minutes=15), timedelta(minutes=15)
        samples = [
            (datetime(2026, 10, 15, 21, tzinfo=PKT), 122, False, 'training'),
            (datetime(2026, 10, 15, 21, tzinfo=PKT), 212, False, 'periodic evaluation'),
            (datetime(2026, 10, 16, 7, 30, tzinfo=PKT), 122, False, 'interim evaluation'),
            (datetime(2026, 10, 17, 6, 30, tzinfo=PKT), 122, True, 'final evaluation'),
            (datetime(2026, 10, 17, 9, tzinfo=PKT), 122, True, 'cutoff'),
        ]
        for at, current, interim_done, expected in samples:
            got = action(at, current, 112, at, interim_done, budget, chunk)
            if got != expected:
                raise RuntimeError(f'Schedule check failed: {at}: {got} != {expected}')
        at = datetime(2026, 10, 15, 23, tzinfo=PKT)
        if action(at, 122, 112, at - timedelta(hours=3), False, budget, chunk) != 'periodic evaluation':
            raise RuntimeError('Elapsed-time evaluation trigger failed.')
        heavier = timedelta(hours=4, minutes=15)
        for at, interim_done, expected in [
            (datetime(2026, 10, 16, 5, 30, tzinfo=PKT), False, 'interim evaluation'),
            (datetime(2026, 10, 17, 4, 30, tzinfo=PKT), True, 'final evaluation'),
        ]:
            if action(at, 172, 112, at, interim_done, heavier, chunk) != expected:
                raise RuntimeError('Three-round evaluation reserve check failed.')
        print('Schedule checks passed: training, periodic/interim/final evaluation, cutoff.')
        return
    if STATUS.exists():
        old = json.loads(STATUS.read_text())
        try:
            os.kill(old['pid'], 0)
        except ProcessLookupError:
            pass
        else:
            raise RuntimeError('A supervisor PID is still active; inspect before restarting.')
    if (ROOT / '.codex/job.lock').exists():
        raise RuntimeError('A cloud job is already running. Do not start a second job.')
    branch_check()
    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGINT, request_stop)
    started = now()
    saved = json.loads(SCHEDULE.read_text()) if SCHEDULE.exists() else {}
    last_eval_time = datetime.fromisoformat(saved['last_eval_time']) if saved else started
    last_eval_iteration = saved.get('last_eval_iteration', 112)
    interim_done = saved.get('interim_done', False)
    evaluation_budget = timedelta(seconds=saved.get('evaluation_budget_seconds', 15300))
    chunk_budget = timedelta(minutes=15)
    workers = max(1, cpu_count() // 2)
    try:
        while True:
            if stop_requested or STOP.exists():
                preserve('stopped by request', started, package=True)
                log('Stopped after preserving checkpoint and results package.')
                return
            current = iteration()
            choice = action(now(), current, last_eval_iteration, last_eval_time,
                            interim_done, evaluation_budget, chunk_budget)
            # A periodic report must not consume a reserved delivery window.
            if choice == 'periodic evaluation':
                final_start = min(TRAIN_CUTOFF, FINAL_CUTOFF - evaluation_budget)
                periodic_estimate = evaluation_budget / 1.5
                if now() + periodic_estimate >= final_start:
                    choice = 'final evaluation'
                elif not interim_done and now() + periodic_estimate >= INTERIM - evaluation_budget:
                    choice = 'interim evaluation'
            if choice == 'cutoff':
                preserve('final cutoff passed; no training or evaluation started', started, package=True)
                return
            if choice.endswith('evaluation'):
                update_status(choice, iteration=current)
                t0 = time.monotonic()
                cpu_rounds = 3 if choice in ('interim evaluation', 'final evaluation') else 2
                timeout_minutes = 240 if cpu_rounds == 3 else 180
                command([PYTHON, 'tools/cloud_results.py', '--evaluate', '--par', workers,
                         '--cpu-rounds', cpu_rounds, '--timeout-minutes', timeout_minutes])
                duration = time.monotonic() - t0
                last_eval_iteration = iteration()
                last_eval_time = now()
                if choice == 'interim evaluation':
                    interim_done = True
                heavier_rounds = 1.5 if cpu_rounds == 2 else 1.0
                evaluation_budget = timedelta(seconds=max(7200, min(15300, duration * heavier_rounds * 1.5 + 900)))
                schedule = dict(last_eval_time=last_eval_time.isoformat(),
                                last_eval_iteration=last_eval_iteration,
                                interim_done=interim_done,
                                evaluation_budget_seconds=evaluation_budget.total_seconds())
                temp = SCHEDULE.with_suffix('.tmp')
                temp.write_text(json.dumps(schedule, indent=2) + '\n')
                temp.replace(SCHEDULE)
                # The summary changes after evaluation; refresh the ZIP too.
                preserve(choice + ' completed', started, package=True)
                if choice == 'final evaluation':
                    update_status('finished after final evaluation', iteration=iteration())
                    return
                continue
            update_status('training', iteration=current, workers=workers, additional_iterations=10)
            t0 = time.monotonic()
            # A bounded chunk remains shorter than the scheduling reserve.
            command([PYTHON, 'tools/cloud_run.py', '--iters', 10, '--workers', workers, '--minutes', 15])
            duration = time.monotonic() - t0
            if iteration() <= current:
                raise RuntimeError('No checkpoint advancement; refusing another training chunk.')
            preserve('training chunk completed', started)
            chunk_budget = timedelta(seconds=max(900, min(1200, duration * 1.5 + 60)))
    except BaseException as exc:
        log('Supervisor stopped on failure: ' + str(exc))
        # Save failure evidence without retrying the failed compute operation.
        # A rejected push is not retried unchanged.
        push_failed = isinstance(exc, subprocess.CalledProcessError) and exc.cmd[:2] == ['git', 'push']
        try:
            branch_check()
            summary('FAILED: ' + str(exc), iteration(), started)
            command(['git', 'add', '--', 'SUMMARY.md', 'rig/models'])
            changed = subprocess.run(['git', 'diff', '--cached', '--quiet'], cwd=ROOT)
            if changed.returncode == 1:
                command(['git', 'commit', '-m', 'Preserve cloud training failure diagnostics'])
            if PUSH_ENABLED and not push_failed:
                command(['git', 'push', 'origin', f'HEAD:refs/heads/{BRANCH}'])
        except BaseException as saving_error:
            log('Failure preservation requires attention: ' + str(saving_error))
        update_status('failed; inspect diagnostics before restart', error=str(exc))
        raise


if __name__ == '__main__':
    main()
