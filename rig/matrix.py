"""Runs the agent against every sparring opponent on the real game.

    python rig/matrix.py [rounds per opponent] [p1|p2|both] [extra play.py args]
"""
import os
import subprocess
import sys

RIG = os.path.dirname(os.path.abspath(__file__))
rounds = sys.argv[1] if len(sys.argv) > 1 else '3'
sides = sys.argv[2] if len(sys.argv) > 2 else 'p1'
extra = sys.argv[3:]
OPPS = ('Idle', 'Jumper', 'Zoner', 'Turtle', 'Rusher', 'Masher', 'Repeater')
total = {'win': 0, 'n': 0}
for side in (('p1', 'p2') if sides == 'both' else (sides,)):
    for opp in OPPS:
        a, b = ('agent', 'sparring:' + opp) if side == 'p1' else ('sparring:' + opp, 'agent')
        out = subprocess.run([sys.executable, os.path.join(RIG, 'play.py'), '--p1', a, '--p2', b,
                              '--rounds', rounds, '--trace'] + extra,
                             capture_output=True, text=True).stdout
        me = 'P1' if side == 'p1' else 'P2'
        res = [l for l in out.splitlines() if l.startswith('round')]
        w = sum(1 for l in res if l.split(':')[1].split()[0] == me)
        hp = [l.split('hp')[1].split('clock')[0].strip() for l in res]
        total['win'] += w
        total['n'] += len(res)
        print('agent as %s vs %-9s %d/%d   hp %s' % (me, opp, w, len(res), '  '.join(hp)))
        sys.stdout.flush()
print('total %d/%d' % (total['win'], total['n']))
