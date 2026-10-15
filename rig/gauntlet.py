"""The agent (Ryu) against every CPU character in one-player mode, using the
save states made by rig/arcade.py (difficulty as set when they were made:
currently the maximum, 8 stars).

    python rig/gauntlet.py [rounds per opponent] [ids e.g. 6,7 | all] [prefix=cpu4_c] [extra play.py args]
"""
import os
import subprocess
import sys

RIG = os.path.dirname(os.path.abspath(__file__))
NAMES = {0: 'Ryu', 1: 'E.Honda', 2: 'Blanka', 3: 'Guile', 4: 'Ken', 5: 'Chun-Li', 6: 'Zangief',
         7: 'Dhalsim', 8: 'M.Bison', 9: 'Sagat', 10: 'Balrog', 11: 'Vega'}
rounds = sys.argv[1] if len(sys.argv) > 1 else '2'
ids = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 and sys.argv[2] != 'all' else sorted(NAMES)
extra = [a for a in sys.argv[3:] if not a.startswith('prefix=')]
prefix = next((a[7:] for a in sys.argv[3:] if a.startswith('prefix=')), 'cpu_c')
tw = tn = 0
for i in ids:
    out = subprocess.run([sys.executable, os.path.join(RIG, 'play.py'), '--p1', 'agent', '--p2', 'none',
                          '--state', prefix + '%d' % i, '--rounds', rounds, '--trace'] + extra,
                         capture_output=True, text=True).stdout
    res = [l for l in out.splitlines() if l.startswith('round')]
    w = sum(1 for l in res if l.split(':')[1].split()[0] == 'P1')
    hp = [l.split('hp')[1].split('clock')[0].strip() for l in res]
    tw += w
    tn += len(res)
    print('vs CPU %-8s %d/%d   hp %s' % (NAMES[i], w, len(res), '   '.join(hp)))
    sys.stdout.flush()
print('total %d/%d' % (tw, tn))
