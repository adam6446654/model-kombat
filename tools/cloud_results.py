"""Evaluate candidates, preserve the report, and package private training results."""
import argparse
import platform
import re
import shutil
import sys
import zipfile
from pathlib import Path

from cloud_common import ROOT, MODELS, FINAL_CUTOFF, cpu_count, iteration, job_lock, now, run_logged


def candidates():
    files = [MODELS / name for name in ('ppo2_it020.py', 'ppo2_it060.py', 'w_dg2_64.py')]
    for tag in ('ppo2', 'ppo3'):
        snaps = sorted(MODELS.glob(tag + '_it*.py'), key=lambda p: int(re.search(r'_it(\d+)', p.name)[1]))
        files.extend(snaps[-3:])
    for tag in ('expl', 'expl2'):
        exploiters = sorted(MODELS.glob(tag + '_it*.py'), key=lambda p: int(re.search(r'_it(\d+)', p.name)[1]))
        files.extend(exploiters[-1:])
    reports = sorted(MODELS.glob('report_*.md'))
    if reports:
        rows = valid_table(reports[-1].read_text(errors='replace'))
        for row in rows[:2]:
            name = row.split('|')[2].strip()
            if re.fullmatch(r'[A-Za-z0-9_]+', name):
                files.append(MODELS / (name + '.py'))
    return list(dict.fromkeys(p.relative_to(ROOT / 'rig').as_posix() for p in files if p.is_file()))


def valid_table(text, expected_candidates=None, cpu_rounds=None, league_rounds=4):
    rows = [line for line in text.splitlines() if re.match(r'\|\s*\d+\s*\|', line)]
    if not rows or any('/0' in line for line in rows):
        raise RuntimeError('Evaluation incomplete: missing ranking or zero denominators. Inspect logs; do not rank failed runs.')
    if expected_candidates is not None:
        expected = {Path(name).stem for name in expected_candidates}
        found = set()
        for row in rows:
            cells = [cell.strip() for cell in row.strip().strip('|').split('|')]
            if len(cells) != 6:
                raise RuntimeError('Evaluation table has an invalid row.')
            found.add(cells[1])
            denominators = []
            for cell in cells[3:]:
                match = re.fullmatch(r'(\d+)/(\d+)', cell)
                if not match or int(match[1]) > int(match[2]):
                    raise RuntimeError('Evaluation table has invalid round counts.')
                denominators.append(int(match[2]))
            if denominators != [len(expected) * 2 * league_rounds, 12 * cpu_rounds, 12 * cpu_rounds]:
                raise RuntimeError('Evaluation incomplete: expected league and all 12 CPU characters at the requested round counts.')
        if found != expected or len(rows) != len(expected):
            raise RuntimeError('Evaluation did not complete for every selected candidate.')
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
    if sessions.exists():
        import json
        records = [json.loads(line) for line in sessions.read_text().splitlines() if line.strip()]
        if records:
            first_iteration = min(record['iteration_before'] for record in records)
            updates = re.findall(r'\bit\s+(\d+).*?\s(\d+)s(?:\s|$)',
                                 (MODELS / 'ppo_log.txt').read_text(errors='replace'))
            seconds = [int(duration) for number, duration in updates if int(number) >= first_iteration]
            if seconds:
                current += ['', 'Cloud PPO time: %.1f seconds/iteration across %d updates; latest ten: %.1f seconds/iteration.'
                            % (sum(seconds) / len(seconds), len(seconds), sum(seconds[-10:]) / len(seconds[-10:]))]
            hardest = [line for line in (MODELS / 'ppo_log.txt').read_text(errors='replace').splitlines()
                       if 'hardest opponents:' in line]
            if hardest:
                current += ['', 'Latest hardest-opponent observations:', ''] + hardest[-3:]
    if latest:
        current += ['', 'Latest report: ' + latest.relative_to(ROOT).as_posix(), '',
                    '| rank | model | score | league | hardest CPU | default CPU |',
                    '|---|---|---|---|---|---|'] + rows
        current += ['', 'Top three: ' + ', '.join(row.split('|')[2].strip() for row in rows[:3])]
        parsed = {row.split('|')[2].strip(): row.split('|') for row in rows}
        baseline = parsed.get('ppo2_it020')
        def rate(cell):
            wins, rounds = map(int, cell.strip().split('/'))
            return wins / rounds
        if baseline:
            for name, cells in parsed.items():
                if name.startswith('ppo2_it') and name != 'ppo2_it020' and rate(cells[4]) > rate(baseline[4]) and rate(cells[5]) < rate(baseline[5]):
                    current += ['', '%s shows a league/hardest-CPU tradeoff against ppo2_it020 in this report: league %s vs %s; hardest CPU %s vs %s.'
                                % (name, cells[4].strip(), baseline[4].strip(), cells[5].strip(), baseline[5].strip())]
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
    parser.add_argument('--cpu-rounds', type=int, default=2, help='Use 3 for interim and final reports')
    parser.add_argument('--timeout-minutes', type=int, default=180, help='Evaluation time budget, capped by the final cutoff')
    args = parser.parse_args()
    if not 1 <= args.par <= cpu_count():
        parser.error('--par must be positive and no larger than the CPU allocation.')
    if min(args.cpu_rounds, args.timeout_minutes) < 1:
        parser.error('Positive round counts and time budget required.')
    with job_lock():
        if args.evaluate:
            if not (ROOT / '.codex/ready.json').is_file():
                parser.error('Validate this machine with tools/cloud_check.py --smoke --gates first.')
            timeout = min(args.timeout_minutes * 60, (FINAL_CUTOFF - now()).total_seconds())
            report = MODELS / 'report.md'
            if report.exists():
                archive = MODELS / ('report_' + now().strftime('%Y%m%d_%H%M%S') + '_previous.md')
                shutil.move(report, archive)
            selected = candidates()
            run_logged([sys.executable, ROOT / 'rig/report.py', *selected, '--par', args.par,
                        '--cpu-rounds', args.cpu_rounds],
                       MODELS / ('evaluation_' + now().strftime('%Y%m%d_%H%M%S') + '.txt'), timeout)
            text = report.read_text(errors='replace')
            valid_table(text, selected, args.cpu_rounds)
            archive = MODELS / ('report_' + now().strftime('%Y%m%d_%H%M%S') + '.md')
            shutil.copy2(report, archive)
            print('Evaluation report:', archive)
        package()


if __name__ == '__main__':
    main()
