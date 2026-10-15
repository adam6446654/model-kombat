"""Unattended champion selection while PPO trains. Whenever a new PPO snapshot
appears (every --every iterations), it plays the current champion head to head
on the real game (both sides) and the default-difficulty CPU gauntlet. If it
wins the head-to-head and does not lose ground against the CPU, it becomes the
champion: copied to mk/policy_weights.py after the gates pass. Log:
rig/models/champion_log.txt.

    python rig/champion.py --tag ppo2 --champion models/ppo2_it020.py [--every 30] [--rounds 8]
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import time

RIG = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(RIG)
MODELS = os.path.join(RIG, 'models')


def opt(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def log(msg):
    line = time.strftime('%m-%d %H:%M ') + msg
    print(line)
    sys.stdout.flush()
    with open(os.path.join(MODELS, 'champion_log.txt'), 'a') as fh:
        fh.write(line + '\n')


def play(p1, p2, rounds, seed):
    out = subprocess.run([sys.executable, os.path.join(RIG, 'play.py'), '--p1', p1, '--p2', p2,
                          '--rounds', str(rounds), '--jitter', '25', '--seed', str(seed)],
                         cwd=RIG, capture_output=True, text=True).stdout
    res = [l.split(':')[1].split()[0] for l in out.splitlines() if l.startswith('round')]
    return res.count('P1'), res.count('P2')


def head_to_head(a, b, rounds):
    """Wins of a and b over `rounds` per side, run in parallel."""
    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(2) as ex:
        f1 = ex.submit(play, 'snap=' + a, 'snap=' + b, rounds, 11)
        f2 = ex.submit(play, 'snap=' + b, 'snap=' + a, rounds, 23)
        a1, b1 = f1.result()
        b2, a2 = f2.result()
    return a1 + a2, b1 + b2


def cpu_score(model):
    out = subprocess.run([sys.executable, os.path.join(RIG, 'gauntlet.py'), '1', 'all', 'prefix=cpu4_c',
                          '--weights', os.path.join(RIG, model), '--jitter', '25'],
                         cwd=RIG, capture_output=True, text=True).stdout
    m = re.search(r'total (\d+)/(\d+)', out)
    return int(m.group(1)) if m else -1


def gates_pass():
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tests', 'run_all.py')], cwd=ROOT,
                       capture_output=True, text=True)
    return r.returncode == 0


def main():
    tag = opt('--tag', 'ppo2')
    champ = opt('--champion', 'models/ppo2_it020.py')
    every = int(opt('--every', '30'))
    rounds = int(opt('--rounds', '8'))
    champ_cpu = cpu_score(champ)
    log('watching %s snapshots every %d iterations; champion %s (default CPU %d/12)'
        % (tag, every, champ, champ_cpu))
    done = set()
    while True:
        snaps = sorted(glob.glob(os.path.join(MODELS, '%s_it*.py' % tag)))
        cands = []
        for s in snaps:
            n = int(re.search(r'_it(\d+)', s).group(1))
            rel = os.path.relpath(s, RIG).replace('\\', '/')
            if n % every == 0 and rel not in done and rel != champ:
                cands.append(rel)
        if not cands:
            time.sleep(60)
            continue
        cand = cands[-1]
        for c in cands:
            done.add(c)
        w, l = head_to_head(cand, champ, rounds)
        cpu = cpu_score(cand)
        verdict = w > l and cpu >= champ_cpu - 1
        log('%s vs champion %s: %d-%d, default CPU %d/12 (champion %d) -> %s'
            % (cand, champ, w, l, cpu, champ_cpu, 'PROMOTE' if verdict else 'keep'))
        if verdict:
            backup = os.path.join(ROOT, 'mk', 'policy_weights.py')
            prev = open(backup).read()
            shutil.copy(os.path.join(RIG, cand), backup)
            if gates_pass():
                champ, champ_cpu = cand, cpu
                log('deployed %s to mk/policy_weights.py' % cand)
            else:
                with open(backup, 'w') as fh:
                    fh.write(prev)
                log('gates FAILED for %s: kept the previous deployment' % cand)


if __name__ == '__main__':
    main()
