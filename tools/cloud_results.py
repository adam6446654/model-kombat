"""Evaluate candidates, preserve the report, and package private training results."""
import argparse
import platform
import re
import shutil
import sys
import zipfile

from cloud_common import ROOT, MODELS, FINAL_CUTOFF, cpu_count, iteration, job_lock, now, run_logged


def candidates():
    files = [MODELS / name for name in ('ppo2_it020.py', 'ppo2_it060.py', 'w_dg2_64.py')]
    for tag in ('ppo2', 'ppo3'):
        snaps = sorted(MODELS.glob(tag + '_it*.py'), key=lambda p: int(re.search(r'_it(\d+)', p.name)[1]))
        files.extend(snaps[-3:])
    return list(dict.fromkeys(p.relative_to(ROOT / 'rig').as_posix() for p in files if p.is_file()))


def valid_table(text):
    rows = [line for line in text.splitlines() if re.match(r'\|\s*\d+\s*\|', line)]
    if not rows or any('/0' in line for line in rows):
        raise RuntimeError('Evaluation incomplete: missing ranking or zero denominators. Inspect logs; do not rank failed runs.')
    return rows


def package():
    summary = ROOT / 'SUMMARY.md'
    if not summary.exists():
        summary.write_text('# Training handoff summary\n\nNo new emulator training or evaluation has been completed yet.\n')
    reports = sorted(MODELS.glob('report_*.md'))
    latest = reports[-1] if reports else None
    rows = valid_table(latest.read_text(errors='replace')) if latest else []
    sessions = MODELS / 'cloud_sessions.jsonl'
    current = ['## Latest packaged state', '', 'Packaged: ' + now().isoformat(),
               'Machine: ' + platform.platform(), 'Available CPUs: ' + str(cpu_count())]
    for tag in ('ppo2', 'ppo3'):
        if (MODELS / (tag + '_state.npz')).exists():
            current.append('%s iteration: %d' % (tag, iteration(tag)))
    current += ['', 'Session start/stop times and interruptions: rig/models/cloud_sessions.jsonl'
                if sessions.exists() else 'No cloud training sessions recorded.']
    if latest:
        current += ['', 'Latest report: ' + latest.relative_to(ROOT).as_posix(), '',
                    '| rank | model | score | league | hardest CPU | default CPU |',
                    '|---|---|---|---|---|---|'] + rows
        current += ['', 'Top three: ' + ', '.join(row.split('|')[2].strip() for row in rows[:3])]
    else:
        current += ['', 'No new evaluation report; no top-three ranking claimed.']
    marker = '\n<!-- cloud-package-state -->\n'
    base = summary.read_text().split(marker)[0]
    summary.write_text(base.rstrip() + '\n' + marker + '\n'.join(current) + '\n')
    out = ROOT / 'outputs'
    out.mkdir(exist_ok=True)
    stamp = now().strftime('%Y%m%d_%H%M%S')
    target = out / ('model-kombat-results-' + stamp + '.zip')
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
        for path in sorted(MODELS.rglob('*')):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix not in ('.pyc', '.smc', '.sfc'):
                z.write(path, path.relative_to(ROOT).as_posix())
        z.write(summary, 'SUMMARY.md')
    print('Results ZIP:', target)
    print('Save changed rig/models files and SUMMARY.md on a private branch before ending the cloud task.')
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluate', action='store_true')
    parser.add_argument('--par', type=int, default=max(1, cpu_count() // 2))
    args = parser.parse_args()
    if not 1 <= args.par <= cpu_count():
        parser.error('--par must be positive and no larger than the CPU allocation.')
    with job_lock():
        if args.evaluate:
            if not (ROOT / '.codex/ready.json').is_file():
                parser.error('Validate this machine with tools/cloud_check.py --smoke --gates first.')
            timeout = min(7200, (FINAL_CUTOFF - now()).total_seconds())
            report = MODELS / 'report.md'
            if report.exists():
                archive = MODELS / ('report_' + now().strftime('%Y%m%d_%H%M%S') + '_previous.md')
                shutil.move(report, archive)
            run_logged([sys.executable, ROOT / 'rig/report.py', *candidates(), '--par', args.par],
                       MODELS / ('evaluation_' + now().strftime('%Y%m%d_%H%M%S') + '.txt'), timeout)
            text = report.read_text(errors='replace')
            valid_table(text)
            archive = MODELS / ('report_' + now().strftime('%Y%m%d_%H%M%S') + '.md')
            shutil.copy2(report, archive)
            print('Evaluation report:', archive)
        package()


if __name__ == '__main__':
    main()
