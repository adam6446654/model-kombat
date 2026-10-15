"""Resume a bounded PPO chunk; reserve an hour for final evaluation."""
import argparse
import json
import shutil
import sys

from cloud_check import verify
from cloud_common import ROOT, MODELS, TRAIN_CUTOFF, cpu_count, iteration, job_lock, now, run_logged


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--iters', type=int, default=10, help='Additional iterations, never --fresh')
    parser.add_argument('--workers', type=int, default=max(1, cpu_count() // 2))
    parser.add_argument('--minutes', type=int, default=120, help='Maximum duration of this chunk')
    parser.add_argument('--league-tags', default='expl,expl2', help='Additional snapshot leagues from the current handoff')
    args = parser.parse_args()
    if min(args.iters, args.workers, args.minutes) < 1 or args.workers > cpu_count():
        parser.error('Positive limits required; workers must not exceed available CPUs.')
    if not (ROOT / '.codex/ready.json').is_file():
        parser.error('Run tools/cloud_check.py --smoke --gates on this machine first.')
    timeout = min(args.minutes * 60, (TRAIN_CUTOFF - now()).total_seconds())
    if timeout <= 0:
        parser.error('Final training cutoff passed (2026-10-17 08:00 PKT). Evaluate/package results.')
    verify()
    with job_lock():
        started = now()
        before = iteration()
        backup = MODELS / 'cloud_backups' / ('ppo2_it%06d_%s.npz' % (before, started.strftime('%Y%m%d_%H%M%S')))
        backup.parent.mkdir(exist_ok=True)
        shutil.copy2(MODELS / 'ppo2_state.npz', backup)
        result = {'started': started.isoformat(), 'iteration_before': before, 'workers': args.workers,
                  'backup': backup.relative_to(ROOT).as_posix(), 'league_tags': args.league_tags}
        stats = MODELS / 'ppo2_opponents.json'
        if stats.exists():
            stats_backup = backup.with_name(backup.stem + '_opponents.json')
            shutil.copy2(stats, stats_backup)
            result['opponent_stats_backup'] = stats_backup.relative_to(ROOT).as_posix()
        try:
            run_logged([sys.executable, ROOT / 'tools/ppo.py', '--tag', 'ppo2', '--temp', '0.4',
                        '--eps', '0.02', '--lr', '2e-4', '--workers', args.workers, '--iters', args.iters,
                        '--league-tags', args.league_tags],
                       MODELS / 'ppo2_stdout.txt', timeout)
            after = iteration()
            if after <= before:
                raise RuntimeError('No iteration advancement: inspect ppo_log.txt for failed workers.')
            result.update(status='completed', iteration_after=after)
            print('ppo2 advanced from %d to %d; deployed weights unchanged.' % (before, after))
        except BaseException as exc:
            result.update(status='interrupted_or_failed', error=str(exc))
            try:
                result['iteration_after'] = iteration()
            except Exception:
                result['checkpoint_warning'] = 'Inspect/restore backup before resuming.'
            raise
        finally:
            result['ended'] = now().isoformat()
            with (MODELS / 'cloud_sessions.jsonl').open('a') as handle:
                handle.write(json.dumps(result) + '\n')


if __name__ == '__main__':
    main()
