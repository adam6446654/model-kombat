"""Anti-air lab on the real game. Player 2 jumps in with a heavy kick from a
set distance; player 1 starts a dragon punch a set number of frames after the
jump leaves the ground. Prints who got hurt for every (distance, delay).

    python rig/aa_lab.py            # full table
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
MP, HK = mask_of('X'), mask_of('R')
CONTROL = 180          # frames after the state loads before pads respond
JUMP_AT = 300          # frame (after load) at which player 2 jumps


def trial(r, walk, delay, kick_at=20, block=False):
    """walk: frames player 1 walks back (+) or forward (-) first.
    delay: air frames of the jump when player 1 starts the dragon punch."""
    raw = r.step(0, 0, ['load ' + state_path('vs_ryu_ryu')])
    raw = r.step()
    f0 = raw[0]
    air = -1
    dp_t = -1
    d_jump = d_press = y_press = -1
    h1 = h2 = 176
    for _ in range(JUMP_AT + 110):
        t = raw[0] - f0
        x1, x2, y2 = raw[4], raw[12], raw[13]
        m1 = m2 = 0
        if CONTROL <= t < CONTROL + abs(walk):
            m1 = L_ if walk > 0 else R_
        if t == JUMP_AT - 1:
            d_jump = abs(x2 - x1)
        if JUMP_AT <= t < JUMP_AT + 3:
            m2 = U_ | L_
        if y2 < 188 and air < 0 and t > JUMP_AT:
            air = 0
        elif air >= 0:
            air += 1
        if air >= kick_at and air < kick_at + 3:
            m2 = HK
        if air >= 0 and not block:
            k = air - delay                      # F F D D DF+P DF+P
            if k == 0:
                d_press, y_press = abs(x2 - x1), y2
            if 0 <= k < 2:
                m1 = R_
            elif 2 <= k < 4:
                m1 = D_
            elif 4 <= k < 6:
                m1 = D_ | R_ | MP
        elif air >= 0 and block:
            m1 = L_
        raw = r.step(m1, m2)
        if raw[3] != 255:
            h1 = min(h1, raw[3])
        if raw[11] != 255:
            h2 = min(h2, raw[11])
    return d_jump, d_press, y_press, 176 - h1, 176 - h2


def main():
    walks = [(-20, 'near'), (0, 'start'), (14, 'mid'), (30, 'far')]
    delays = [6, 9, 12, 15, 18, 21, 24, 27]
    with Rig() as r:
        r.read()
        r.step(0, 0, ['throttle 0', 'speed 6400'])
        print('jump-in with no answer at all, and blocked:')
        for w, name in walks:
            dj, _, _, me, op = trial(r, w, 99)
            _, _, _, meb, _ = trial(r, w, 0, block=True)
            print('  %-5s jump from %3d px: unanswered I lose %2d, holding back I lose %2d' % (name, dj, me, meb))
        print('dragon punch started N air-frames into their jump  (I lose / they lose):')
        print('  from      ' + ''.join('%9d' % d for d in delays))
        for w, name in walks:
            row = []
            for d in delays:
                dj, dp, yp, me, op = trial(r, w, d)
                row.append('%4d/%-4d' % (me, op))
            print('  %-5s %3d ' % (name, dj) + ''.join(row))
            sys.stdout.flush()


if __name__ == '__main__':
    main()
