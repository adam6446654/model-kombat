"""Model Kombat entry point. The agent is a neural-network policy
(mk/learned.py + mk/net.py, weights in mk/policy_weights.py).

Initialization: constructing Bot() (done once at import).
Inference:      fight(current_game_state, player) -> Command, called once per frame.

No network, no file I/O, no emulator memory access: the agent reads only the
documented game-state fields (see mk/adapter.py) and returns controller buttons.
Dependencies: Python standard library only.
"""
import gc
from time import perf_counter

from command import Command

from mk import config as C
from mk.adapter import State, sanitize
from mk.learned import LearnedPolicy
from mk.scripts import press as _press

LAT_N = 4096


class Bot(object):

    def __init__(self, seed=C.SEED, policy=None):
        self.s = State()
        # the learned policy; dev tools can pass another policy class here
        self.policy_cls = policy or LearnedPolicy
        self.policy = self.policy_cls(seed)
        self.fallbacks = 0
        self.calls = 0
        self.lat = [0.0] * LAT_N
        self.last_facing = 1
        if C.DISABLE_GC:
            gc.disable()
        self._warm_up()

    def _warm_up(self):
        # exercise the hot path on a throwaway policy so the first real frame is
        # not the slowest; the match policy itself is left untouched
        s = State()
        s.started = True
        pol = self.policy_cls(0)
        for i in range(400):
            s.op.x = 200 + (i * 7) % 150
            s.op.y = C.GROUND_Y - (i % 5) * 10
            s.op.inmove = i % 3 == 0
            s.op.btn = (i * 37) & 1023
            s.me.hp = C.HEALTH_MAX - (i % 40)
            pol.decide(s)

    def fight(self, current_game_state, player):
        t0 = perf_counter()
        cmd = Command()
        p = '2' if str(player) == '2' else '1'
        btn = cmd.player2_buttons if p == '2' else cmd.player_buttons
        try:
            sanitize(current_game_state, p, self.s)
            toks, facing = self.policy.decide(self.s)
            self.last_facing = facing
            _press(btn, toks, facing)
        except Exception:
            # never let anything escape: crouch-block is always a legal answer
            self.fallbacks += 1
            try:
                self.policy.sp.abort()
                btn.init_buttons()
                _press(btn, ('D', 'B'), self.last_facing)
            except Exception:
                pass
        self.lat[self.calls % LAT_N] = perf_counter() - t0
        self.calls += 1
        return cmd


_BOT = Bot()


def fight(current_game_state, player):
    """Starter-API style module-level entry point."""
    return _BOT.fight(current_game_state, player)
