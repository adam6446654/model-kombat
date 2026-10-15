"""Input lab on the real game: how fast can special-move motions be entered,
and how long after walking forward does a fireball motion still come out as a
dragon punch?

    python rig/input_lab.py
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
HP, MP = mask_of('L'), mask_of('X')
START = 190


def run(r, seq):
    """seq: list of pad masks for player 1, one per frame, starting at START.
    Returns (fireball_hit, rose, frames from first input to in_move)."""
    raw = r.step(0, 0, ['load ' + state_path('vs_ryu_ryu')])
    raw = r.step()
    f0 = raw[0]
    hit = rose = False
    inmove_at = -1
    for _ in range(START + len(seq) + 75):
        t = raw[0] - f0 - START
        m = seq[t] if 0 <= t < len(seq) else 0
        raw = r.step(m, 0)
        if t >= 0:
            if raw[8] != 0 and inmove_at < 0:
                inmove_at = t + 1
            if raw[5] < 170:
                rose = True
            if raw[11] < 176:
                hit = True
    return hit, rose, inmove_at


def rep(mask, n):
    return [mask] * n


def main():
    with Rig() as r:
        r.read()
        r.step(0, 0, ['throttle 0', 'speed 6400'])
        print('motion speed (frames each direction is held):')
        for h in (1, 2, 3):
            fb = rep(D_, h) + rep(D_ | R_, h) + rep(R_ | HP, h)
            dp = rep(R_, h) + rep(D_, h) + rep(D_ | R_ | MP, h)
            a = [run(r, fb) for _ in range(6)]
            b = [run(r, dp) for _ in range(6)]
            print('  hold %d: fireball %d/6 (in_move after %s frames)   dragon punch %d/6 (in_move after %s)' % (
                h, sum(1 for x in a if x[0] and not x[1]), sorted(set(x[2] for x in a)),
                sum(1 for x in b if x[1]), sorted(set(x[2] for x in b))))
            sys.stdout.flush()
        print('walk forward 6 frames, wait k frames, then a fireball motion (hold 2):')
        out = []
        for k in range(0, 16, 1):
            seq = rep(R_, 6) + rep(0, k) + rep(D_, 2) + rep(D_ | R_, 2) + rep(R_ | HP, 2)
            hit, rose, _ = run(r, seq)
            out.append('%d:%s' % (k, 'DP' if rose else 'fireball' if hit else 'nothing'))
        print('  ' + '  '.join(out))
        print('same, but crouch-blocking (down-back) during the wait:')
        out = []
        for k in range(0, 16, 2):
            seq = rep(R_, 6) + rep(D_ | L_, k) + rep(D_, 2) + rep(D_ | R_, 2) + rep(R_ | HP, 2)
            hit, rose, _ = run(r, seq)
            out.append('%d:%s' % (k, 'DP' if rose else 'fireball' if hit else 'nothing'))
        print('  ' + '  '.join(out))


if __name__ == '__main__':
    main()
