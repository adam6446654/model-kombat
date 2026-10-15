"""Final evaluation of candidate models on the real game, for choosing what to
deploy. Writes rig/models/report.md and prints it.

    python rig/report.py models/ppo2_it020.py models/ppo2_it150.py ... [--par 4] [--rounds 4] [--cpu-rounds 2]

For every candidate (plus the scripted teacher as a fixed yardstick):
  - head-to-head league against every other candidate, both sides
  - hardest-CPU gauntlet (12 characters x --cpu-rounds rounds)
  - default-CPU gauntlet (12 characters x --cpu-rounds rounds)
Score = 50% league + 25% hardest CPU + 25% default CPU (the tournament field is
other trained bots, often but not only Ryu/Ken, so both matter).
"""
import os
import re
import subprocess
import sys
import time

RIG = os.path.dirname(os.path.abspath(__file__))


def opt(name, default):
    if name in sys.argv:
        i = sys.argv.index(name)
        v = sys.argv[i + 1]
        del sys.argv[i:i + 2]
        return v
    return default


def run_parallel(cmds, par):
    out = [None] * len(cmds)
    running = []
    queue = list(enumerate(cmds))
    while queue or running:
        while queue and len(running) < par:
            i, c = queue.pop(0)
            running.append((i, subprocess.Popen(c, cwd=RIG, stdout=subprocess.PIPE,
                                                stderr=subprocess.STDOUT, text=True)))
        time.sleep(2)
        for item in list(running):
            i, pr = item
            if pr.poll() is not None:
                out[i] = pr.stdout.read()
                running.remove(item)
    return out


def main():
    par = int(opt('--par', '4'))
    rounds = opt('--rounds', '4')
    cpu_rounds = opt('--cpu-rounds', '2')
    cands = sys.argv[1:]
    players = cands + ['teacher']
    py = sys.executable
    t0 = time.time()
    # gauntlets
    gcmds = []
    for c in cands:
        w = os.path.join(RIG, c)
        gcmds.append([py, os.path.join(RIG, 'gauntlet.py'), cpu_rounds, 'all', '--weights', w, '--jitter', '25'])
        gcmds.append([py, os.path.join(RIG, 'gauntlet.py'), cpu_rounds, 'all', 'prefix=cpu4_c', '--weights', w,
                      '--jitter', '25'])
    gouts = run_parallel(gcmds, par)
    gscore = {}
    for k, c in enumerate(cands):
        res = []
        for o in gouts[2 * k:2 * k + 2]:
            m = re.search(r'total (\d+)/(\d+)', o or '')
            res.append((int(m.group(1)), int(m.group(2))) if m else (0, 0))
        gscore[c] = res
    # league
    lout = subprocess.run([py, os.path.join(RIG, 'league.py'), rounds] + players + ['--par', str(par)],
                          cwd=RIG, capture_output=True, text=True).stdout
    lscore = {}
    for line in lout.splitlines():
        m = re.search(r'(\d+)/(\d+) \((\d+)%\)\s*$', line)
        if m:
            name = line.split()[0]
            lscore[name] = (int(m.group(1)), int(m.group(2)))
    rows = []
    for c in cands:
        n = os.path.basename(c).replace('.py', '')
        lw, ln = lscore.get(n, (0, 0))
        (hw, hn), (dw, dn) = gscore[c]
        lp = lw / float(max(1, ln))
        hp = hw / float(max(1, hn))
        dp = dw / float(max(1, dn))
        rows.append((0.5 * lp + 0.25 * hp + 0.25 * dp, n, lw, ln, hw, hn, dw, dn))
    rows.sort(reverse=True)
    lines = ['# Candidate report (%s, %.0f min)' % (time.strftime('%Y-%m-%d %H:%M'), (time.time() - t0) / 60), '',
             '| rank | model | score | league | hardest CPU | default CPU |', '|---|---|---|---|---|---|']
    for i, (sc, n, lw, ln, hw, hn, dw, dn) in enumerate(rows):
        lines.append('| %d | %s | %.3f | %d/%d | %d/%d | %d/%d |' % (i + 1, n, sc, lw, ln, hw, hn, dw, dn))
    lines += ['', 'League table (row beat column):', '', '```', lout.strip(), '```', '']
    for k, c in enumerate(cands):
        lines += ['Gauntlets for %s:' % c, '```', (gouts[2 * k] or '').strip(), '---', (gouts[2 * k + 1] or '').strip(), '```', '']
    text = '\n'.join(lines)
    with open(os.path.join(RIG, 'models', 'report.md'), 'w') as fh:
        fh.write(text)
    print(text)


if __name__ == '__main__':
    main()
