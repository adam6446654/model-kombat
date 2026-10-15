"""Measures the real game so mk/config.py holds numbers from the official ROM
instead of guesses. DEV TOOL: writes a file, never part of the submission.

Run it as player 1 against an opponent that stands still (VS Battle with
nobody touching player 2):

    python controller_safe.py 1 --bot calibrate_bot --trace

It works through a list of moves, carries on across rounds until the list is
done, then prints a table and writes calibration.json next to itself. With
--trace the controller also records every frame, which is the better data."""
import json
import os

from command import Command

from mk import config as C
from mk.adapter import State, sanitize
from mk.scripts import SCRIPTS, press

WATCH = 100        # frames recorded after each script starts
GAP = 20           # idle frames between experiments
REPS = 3

EXPERIMENTS = dict(SCRIPTS)
EXPERIMENTS.update({
    'jump_up': (('U',),) * 3,
    'jump_fwd': (('U', 'F'),) * 3,
    'jump_back': (('U', 'B'),) * 3,
    'walk_fwd20': (('F',),) * 20,
    'walk_back20': (('B',),) * 20,
    'walk_back40': (('B',),) * 40,
    'st_lp': (('LP',),) * 2,
    'st_hp': (('HP',),) * 2,
    'st_hk': (('HK',),) * 2,
    'cr_mk': (('D', 'MK'),) * 2 + (('D',),),
    'hadouken_lp': (('D',),) * C.HOLD + (('D', 'F'),) * C.HOLD + (('F', 'LP'),) * C.HOLD + ((),),
    'tatsu': (('D',),) * C.HOLD + (('D', 'B'),) * C.HOLD + (('B', 'LK'),) * C.HOLD + ((),),
})
# near the opponent first, then step back so the same fireballs are timed from further away
ORDER = (['walk_fwd20', 'walk_back20', 'jump_up', 'jump_fwd', 'jump_back', 'st_lp', 'st_hp',
          'st_hk', 'cr_mk', 'sweep', 'throw', 'dp', 'tatsu', 'crmk_fb', 'hadouken',
          'hadouken_lp'] * REPS
         + ['walk_back40', 'hadouken', 'hadouken_lp', 'walk_back40', 'hadouken', 'hadouken_lp',
            'walk_back40', 'hadouken', 'hadouken_lp'])


def move_bytes(v):
    """The tool packs four RAM bytes into move_id; show them separately."""
    try:
        v = int(v)
        return [v & 255, (v >> 8) & 255, (v >> 16) & 255, (v >> 24) & 255]
    except Exception:
        return [v]


class Calibrator(object):

    def __init__(self):
        self.s = State()
        self.queue = list(ORDER)
        self.cur = None
        self.t = 0
        self.wait = 60
        self.results = []
        self.ticks = []            # frames per clock second, first few seconds of each round
        self._last_timer = None
        self._tick_frames = 0
        self.prestart = 0          # frames with the clock at 99 before round_started turned on
        self.written = False

    def fight(self, gs, player):
        cmd = Command()
        p = '2' if str(player) == '2' else '1'
        btn = cmd.player2_buttons if p == '2' else cmd.player_buttons
        s = self.s
        sanitize(gs, p, s)
        if s.over:
            self.cur = None
            self._last_timer = None
            return cmd
        if not s.started:
            if s.timer == 99 and s.me.hp > 0:
                self.prestart += 1
            return cmd
        if self._last_timer is not None and s.timer != self._last_timer and len(self.ticks) < 40:
            self.ticks.append(self._tick_frames)
            self._tick_frames = 0
        self._last_timer = s.timer
        self._tick_frames += 1

        me, op = s.me, s.op
        if self.cur is None:
            self.wait -= 1
            if not self.queue:
                if not self.written:
                    self.finish()
                return cmd
            if self.wait > 0 or me.inmove or me.y < C.GROUND_Y - C.AIR_EPS:
                return cmd
            name = self.queue.pop(0)
            self.cur = {'name': name, 'facing': 1 if me.x <= op.x else -1,
                        'dist': abs(op.x - me.x), 'x0': me.x, 'y0': me.y, 'op_hp0': op.hp,
                        'inmove_on': -1, 'inmove_off': -1, 'air_on': -1, 'air_off': -1,
                        'jumpflag_on': -1, 'crouchflag_on': -1,
                        'min_y': me.y, 'dx': 0, 'hit_at': -1, 'dmg': 0, 'moves': []}
            self.t = 0
        c = self.cur
        frames = EXPERIMENTS[c['name']]
        if self.t < len(frames):
            press(btn, frames[self.t], c['facing'])
        air = me.y < c['y0'] - C.AIR_EPS
        if me.inmove and c['inmove_on'] < 0:
            c['inmove_on'] = self.t
        if not me.inmove and c['inmove_on'] >= 0 and c['inmove_off'] < 0:
            c['inmove_off'] = self.t
        if air and c['air_on'] < 0:
            c['air_on'] = self.t
        if not air and c['air_on'] >= 0 and c['air_off'] < 0:
            c['air_off'] = self.t
        if me.jump and c['jumpflag_on'] < 0:
            c['jumpflag_on'] = self.t
        if me.crouch and c['crouchflag_on'] < 0:
            c['crouchflag_on'] = self.t
        c['min_y'] = min(c['min_y'], me.y)
        c['dx'] = (me.x - c['x0']) * c['facing']
        if op.hp < c['op_hp0'] and c['hit_at'] < 0:
            c['hit_at'] = self.t
            c['dmg'] = c['op_hp0'] - op.hp
        mb = move_bytes(me.move)
        if me.inmove and mb not in c['moves'] and len(c['moves']) < 8:
            c['moves'].append(mb)
        self.t += 1
        if self.t >= WATCH:
            self.results.append(c)
            self.cur = None
            self.wait = GAP
        return cmd

    def finish(self):
        self.written = True
        print('ground y=%s  frames before round_started (clock at 99)=%d  frames per clock second=%s'
              % (self.results[0]['y0'] if self.results else '?', self.prestart, self.ticks[:12]))
        print('%-12s %5s %6s %6s %6s %6s %5s %5s %5s %4s  %s' % (
            'script', 'dist', 'in_on', 'in_off', 'air_on', 'airoff', 'min_y', 'dx', 'hit@', 'dmg',
            'move bytes'))
        for c in self.results:
            print('%-12s %5d %6d %6d %6d %6d %5d %5d %5d %4d  %s' % (
                c['name'], c['dist'], c['inmove_on'], c['inmove_off'], c['air_on'],
                c['air_off'], c['min_y'], c['dx'], c['hit_at'], c['dmg'], c['moves']))
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'calibration.json')
        try:
            with open(path, 'w') as fh:
                json.dump({'prestart_frames': self.prestart, 'tick_frames': self.ticks,
                           'results': self.results}, fh, indent=1)
            print('wrote ' + path)
        except Exception as e:
            print('could not write %s: %s' % (path, e))


_CAL = Calibrator()


def fight(current_game_state, player):
    return _CAL.fight(current_game_state, player)


def on_round_over():
    if _CAL.results:
        _CAL.finish()
        _CAL.written = not _CAL.queue
