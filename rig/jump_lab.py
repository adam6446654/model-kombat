"""Jump-in lab on the real game: from which distance, and with the kick pressed
when, does a jump-in heavy kick followed by a crouching medium kick into a
fireball do the most damage? Tested on a standing opponent and on one that is
crouch-blocking (a crouch-blocker cannot block a jump attack).

    python rig/jump_lab.py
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
HP, MK, HK = mask_of('L'), mask_of('A'), mask_of('R')
CONTROL = 182


def trial(r, walk, kick_at, follow_at, crouch_block):
    """walk: frames P1 walks back (+) or forward (-) first. kick_at: script
    frame of the air kick. follow_at: script frame the ground follow-up starts."""
    raw = r.step(0, 0, ['load ' + state_path('vs_ryu_ryu')])
    raw = r.step()
    f0 = raw[0]
    act = CONTROL + abs(walk) + 8
    seq = {}
    for k in range(3):
        seq[k] = U_ | R_
    for k in range(kick_at, kick_at + 2):
        seq[k] = HK
    for k, m in enumerate([D_ | MK, D_ | MK, D_, D_ | R_, R_ | HP]):
        seq[follow_at + k] = m
    d = -1
    hits = []
    last = 176
    for _ in range(act + follow_at + 70):
        t = raw[0] - f0
        m1 = 0
        if CONTROL <= t < CONTROL + abs(walk):
            m1 = L_ if walk > 0 else R_
        if t == act - 1:
            d = abs(raw[12] - raw[4])
        m1 = seq.get(t - act, m1)
        m2 = (D_ | R_) if (crouch_block and t >= CONTROL) else 0
        raw = r.step(m1, m2)
        if raw[11] != 255 and raw[11] < last:
            hits.append(last - raw[11])
            last = raw[11]
    return d, hits


def main():
    with Rig() as r:
        r.read()
        r.step(0, 0, ['throttle 0', 'speed 6400'])
        for block in (False, True):
            print('opponent %s: damage per hit, by start distance (rows) and kick frame (columns)'
                  % ('CROUCH-BLOCKING' if block else 'standing still'))
            kicks = (24, 27, 30, 33)
            print('   dist  ' + ''.join('kick@%-12d' % k for k in kicks))
            for walk in (-6, -2, 2, 6, 12):
                row = []
                d = -1
                for k in kicks:
                    d, hits = trial(r, walk, k, 40, block)
                    row.append('%-17s' % ('+'.join(str(h) for h in hits) or '-'))
                print('   %4d  ' % d + ''.join(row))
                sys.stdout.flush()


if __name__ == '__main__':
    main()
