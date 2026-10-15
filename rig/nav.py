"""Scripted button presses in the rig, for getting through menus and making
save states. Each run starts the emulator, optionally loads a state, performs
the steps, and quits.

    python rig/nav.py [--load NAME] "w300 1:Start w60 shot=title save=title"

Steps (space separated):
    wN              wait N frames
    1:Start         player 1 taps Start (held 4 frames, released 6)
    2:Down+B*20     player 2 holds Down+B for 20 frames
    shot=NAME       screenshot to rig/shots/NAME.png
    save=NAME       save state to rig/states/NAME.State
    load=NAME       load that state
    dump=NAME       write main memory to rig/shots/NAME.bin
    fight?          wait until a fight has loaded (clock at 99, both at full health)
    info            print the game-state fields as the bots would see them
"""
import os
import sys

from rig import Rig, SHOTS, mask_of, path, state_path, to_dict


def main():
    args = sys.argv[1:]
    load = None
    if args and args[0] == '--load':
        load = args[1]
        args = args[2:]
    steps = ' '.join(args).split()
    with Rig() as r:
        raw = r.read()
        raw = r.step(0, 0, ['throttle 0', 'speed 6400'])
        if load:
            raw = r.step(0, 0, ['load ' + state_path(load)])
            raw = r.step()
        for s in steps:
            if s[0] == 'w' and s[1:].isdigit():
                for _ in range(int(s[1:])):
                    raw = r.step()
            elif s[:2] in ('1:', '2:'):
                names, _, n = s[2:].partition('*')
                m = mask_of(names)
                hold = int(n) if n else 4
                for _ in range(hold):
                    raw = r.step(m, 0) if s[0] == '1' else r.step(0, m)
                if not n:
                    for _ in range(6):
                        raw = r.step()
            elif s.startswith('shot='):
                raw = r.step(0, 0, ['shot ' + path(os.path.join(SHOTS, s[5:] + '.png'))])
            elif s.startswith('save='):
                raw = r.step(0, 0, ['save ' + state_path(s[5:])])
            elif s.startswith('load='):
                raw = r.step(0, 0, ['load ' + state_path(s[5:])])
                raw = r.step()
            elif s.startswith('dump='):
                raw = r.step(0, 0, ['dump ' + path(os.path.join(SHOTS, s[5:] + '.bin'))])
            elif s == 'fight?':
                # wait until a fight is loaded: clock at 99 (BCD 153), both at full health
                for _ in range(1500):
                    if raw[1] == 153 and raw[3] == 176 and raw[11] == 176:
                        break
                    raw = r.step()
                else:
                    sys.exit('no fight appeared within 1500 frames')
            elif s == 'info':
                d = to_dict(raw)
                print('frame=%s timer=%s started=%s over=%s' % (
                    d['frame'], d['timer'], d['round_started'], d['round_over']))
                for k in ('p1', 'p2'):
                    p = d[k]
                    print('  %s char=%s hp=%s x=%s y=%s jump=%s crouch=%s in_move=%s move=%s' % (
                        k, p['character'], p['health'], p['x'], p['y'], p['jumping'],
                        p['crouching'], p['in_move'], p['move']))
            else:
                sys.exit('unknown step: ' + s)
        print('done at frame %s' % raw[0])


if __name__ == '__main__':
    main()
