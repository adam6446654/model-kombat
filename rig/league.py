"""Round-robin league on the real game, to pick the strongest model by
head-to-head results (Ryu mirror, both sides).

    python rig/league.py <rounds per side> <player> <player> ...  [--par 4]

A player is a weights file under rig/ (e.g. models/w_dg2_64.py), or 'teacher'.
"""
import itertools
import os
import subprocess
import sys
import time

RIG = os.path.dirname(os.path.abspath(__file__))


def spec(p):
    return p if p == 'teacher' else 'snap=' + p


def main():
    args = sys.argv[1:]
    par = 4
    if '--par' in args:
        par = int(args[args.index('--par') + 1])
        i = args.index('--par')
        args = args[:i] + args[i + 2:]
    rounds = args[0]
    players = args[1:]
    games = []
    for a, b in itertools.combinations(range(len(players)), 2):
        games.append((a, b))
        games.append((b, a))
    wins = [[0] * len(players) for _ in players]
    played = [[0] * len(players) for _ in players]
    running = []
    queue = list(games)
    t0 = time.time()
    while queue or running:
        while queue and len(running) < par:
            a, b = queue.pop(0)
            pr = subprocess.Popen([sys.executable, os.path.join(RIG, 'play.py'), '--p1', spec(players[a]),
                                   '--p2', spec(players[b]), '--rounds', rounds, '--jitter', '25',
                                   '--seed', str(7 * a + 13 * b)],
                                  cwd=RIG, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            running.append((pr, a, b))
        time.sleep(2)
        for item in list(running):
            pr, a, b = item
            if pr.poll() is None:
                continue
            running.remove(item)
            out = pr.stdout.read()
            for line in out.splitlines():
                if line.startswith('round'):
                    who = line.split(':')[1].split()[0]
                    played[a][b] += 1
                    played[b][a] += 1
                    if who == 'P1':
                        wins[a][b] += 1
                    elif who == 'P2':
                        wins[b][a] += 1
    names = [os.path.basename(p).replace('.py', '') for p in players]
    w = max(len(n) for n in names)
    print('league after %.0fs (row beat column / rounds played between them)' % (time.time() - t0))
    print(' ' * (w + 2) + ''.join('%-9s' % n[:8] for n in names) + '  total')
    for i, n in enumerate(names):
        tot = sum(wins[i])
        totp = sum(played[i])
        print('%-*s  ' % (w, n) + ''.join(
            ('%2d/%-2d    ' % (wins[i][j], played[i][j])) if i != j else '  -      ' for j in range(len(players)))
            + '  %d/%d (%.0f%%)' % (tot, totp, 100.0 * tot / max(1, totp)))


if __name__ == '__main__':
    main()
