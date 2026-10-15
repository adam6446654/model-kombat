"""Collects a save state for every CPU opponent in one-player mode.

Starts from rig/states/cpu_ryu_1 (one-player game, Ryu, difficulty already set
in the option screen) and plays on with the agent. To get through quickly it
sets the CPU's health to 1 each frame (a practice-only memory write), so any
touch wins the round. Each time a fight against a character not seen before
loads, it saves rig/states/cpu_c<ID>.State and a screenshot rig/shots/cpu_c<ID>.png.

    python rig/arcade.py [max frames] [start state] [state name prefix]
"""
import os
import sys

RIG = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(RIG)
for _p in (ROOT, os.path.join(ROOT, 'stubs'), os.path.join(ROOT, 'tools'), RIG):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from game_state import GameState  # noqa: E402
from rig import Rig, SHOTS, dict_to_mask, mask_of, path, state_path, to_dict  # noqa: E402
from bot import Bot  # noqa: E402

START = mask_of('Start')


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 60000
    base = sys.argv[2] if len(sys.argv) > 2 else 'cpu_ryu_1'
    prefix = sys.argv[3] if len(sys.argv) > 3 else 'cpu_c'
    seen = {}
    with Rig() as r:
        r.read()
        r.step(0, 0, ['throttle 0', 'speed 6400'])
        raw = r.step(0, 0, ['load ' + state_path(base)])
        raw = r.step()
        bot = Bot(seed=1)
        b1 = 0
        idle = 0
        shot_at = {}
        for n in range(limit):
            d = to_dict(raw, b1, 0)
            cmds = []
            fight = raw[1] == 153 and raw[3] == 176 and raw[11] == 176
            ch = raw[10]
            if fight and ch not in seen:
                seen[ch] = raw[0]
                shot_at[raw[0] + 230] = ch
                cmds.append('save ' + state_path(prefix + '%d' % ch))
                print('new opponent: character id %d at frame %d' % (ch, raw[0]))
                sys.stdout.flush()
                bot = Bot(seed=len(seen))
            if raw[0] in shot_at:
                cmds.append('shot ' + path(os.path.join(SHOTS, prefix + '%d.png' % shot_at[raw[0]])))
            in_fight = 0 < raw[1] <= 153 and raw[3] != 255 and raw[11] != 255
            if in_fight:
                idle = 0
                if d['round_started'] and 1 < raw[11] <= 176:
                    cmds.append('poke %d 1' % 0x730)
                m1 = dict_to_mask(bot.fight(GameState(d), '1').player_buttons.object_to_dict())
            else:
                idle += 1
                m1 = START if (idle % 40) < 4 and idle > 200 else 0   # nudge past result screens
            b1 = m1
            raw = r.step(m1, 0, cmds)
            if len(seen) >= 12:
                # let the last screenshot happen, then stop
                if not any(f > raw[0] for f in shot_at):
                    break
    print('characters seen: %s' % sorted(seen))


if __name__ == '__main__':
    main()
