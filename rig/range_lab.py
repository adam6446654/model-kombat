"""Range lab on the real game: from how far does each ground move reach a
standing opponent, and where are the stage walls?

    python rig/range_lab.py
"""
import os
import sys

RIG = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(RIG)
for _p in (ROOT, os.path.join(ROOT, 'stubs'), os.path.join(ROOT, 'tools'), RIG):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from rig import Rig, mask_of, state_path  # noqa: E402

R_, L_, U_, D_ = mask_of('Right'), mask_of('Left'), mask_of('Up'), mask_of('Down')
LP, MP, HP = mask_of('Y'), mask_of('X'), mask_of('L')
LK, MK, HK = mask_of('B'), mask_of('A'), mask_of('R')
CONTROL = 182

MOVES = (
    ('throw F+HP', [R_ | HP] * 3),
    ('throw F+MP', [R_ | MP] * 3),
    ('stand HP', [HP] * 2),
    ('crouch LK', [D_ | LK] * 2),
    ('crouch MK', [D_ | MK] * 2),
    ('sweep', [D_ | HK] * 2),
    ('dragon punch', [R_, D_, D_ | R_ | MP]),
)


def trial(r, walk, seq):
    raw = r.step(0, 0, ['load ' + state_path('vs_ryu_ryu')])
    raw = r.step()
    f0 = raw[0]
    d = -1
    dmg = 0
    lifted = False
    act = CONTROL + walk + 8
    for _ in range(act + len(seq) + 55):
        t = raw[0] - f0
        m = 0
        if CONTROL <= t < CONTROL + walk:
            m = R_
        if t == act - 1:
            d = abs(raw[12] - raw[4])
        k = t - act
        if 0 <= k < len(seq):
            m = seq[k]
        raw = r.step(m, 0)
        if t >= act and raw[11] != 255:
            dmg = max(dmg, 176 - raw[11])
            if raw[13] < 170:
                lifted = True
    return d, dmg, lifted


def walls(r):
    """Walk both players apart, then drag the pair to each side."""
    out = {}
    for side, m1, m2 in (('left', L_, L_), ('right', R_, R_)):
        raw = r.step(0, 0, ['load ' + state_path('vs_ryu_ryu')])
        raw = r.step()
        f0 = raw[0]
        xs = []
        for _ in range(CONTROL + 520):
            t = raw[0] - f0
            raw = r.step(m1 if t >= CONTROL else 0, m2 if t >= CONTROL else 0)
            xs.append((raw[4], raw[12]))
        out[side] = xs[-1]
    return out


def main():
    walks = list(range(10, 44, 2))
    with Rig() as r:
        r.read()
        r.step(0, 0, ['throttle 0', 'speed 6400'])
        w = walls(r)
        print('both walk left  until stuck: P1 x=%d  P2 x=%d' % w['left'])
        print('both walk right until stuck: P1 x=%d  P2 x=%d' % w['right'])
        dists = None
        for name, seq in MOVES:
            row, ds = [], []
            for n in walks:
                d, dmg, lifted = trial(r, n, seq)
                ds.append(d)
                row.append('%3d%s' % (dmg, '^' if lifted else ' '))
            if dists is None:
                dists = ds
                print('damage by starting distance (^ = opponent left the ground: thrown or launched)')
                print('  %-13s' % 'distance' + ''.join('%4d ' % d for d in ds))
            print('  %-13s' % name + ''.join('%s ' % c for c in row))
            sys.stdout.flush()


if __name__ == '__main__':
    main()
