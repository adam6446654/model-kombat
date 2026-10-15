"""Full check of the agent without the emulator.

    python tests/run_all.py            quick pass (about a minute)
    python tests/run_all.py 2000       soak with 2000 rounds

Exit code 0 only if every gate passes."""
import sys

import harness  # noqa: F401  (sets sys.path)
from harness import run_round, percentile
from game_state import GameState
from mocksim import MockSim
from command import Command

import bot as botmod
from bot import Bot
from mk import config as C
from mk.scripts import ScriptPlayer, SCRIPTS
import sparring

FAILS = []


def check(name, ok, detail=''):
    print('%-4s %s %s' % ('PASS' if ok else 'FAIL', name, detail))
    if not ok:
        FAILS.append(name)


class ScriptDriver(object):
    """Plays one named script on a loop, to test input execution alone."""

    def __init__(self, name, gap=70):
        self.name, self.gap, self.sp, self.wait = name, gap, ScriptPlayer(), 5

    def fight(self, gs, player):
        cmd = Command()
        p2 = player == '2'
        me, op = (gs.player2, gs.player1) if p2 else (gs.player1, gs.player2)
        btn = cmd.player2_buttons if p2 else cmd.player_buttons
        if not gs.has_round_started:
            return cmd
        if not self.sp.active:
            self.wait -= 1
            if self.wait > 0:
                return cmd
            self.wait = self.gap
            self.sp.start(self.name, 1 if me.x_coord <= op.x_coord else -1)
        botmod._press(btn, self.sp.next(), self.sp.facing)
        return cmd


class Idle(object):
    def fight(self, gs, player):
        return Command()


def test_press_mapping():
    for facing, fwd in ((1, 'Right'), (-1, 'Left')):
        seq = []
        for toks in SCRIPTS['hadouken']:
            c = Command()
            botmod._press(c.player_buttons, toks, facing)
            seq.append(tuple(sorted(k for k, v in c.player_buttons.object_to_dict().items() if v)))
        h = C.HOLD
        want = ([('Down',)] * h + [tuple(sorted(('Down', fwd)))] * h
                + [tuple(sorted((fwd, C.BTN[C.FB_BTN])))] * h + [()])
        check('hadouken inputs facing %+d' % facing, seq == want)


def test_specials_recognised():
    """Each special must come out every time, as P1 and as P2, facing either way."""
    for name, state in (('hadouken', 'fb'), ('dp', 'dp')):
        for side in (0, 1):
            for swapped in (False, True):
                sim = MockSim(intro=2)
                sim.reset()
                if swapped:
                    sim.f[0].x, sim.f[1].x = sim.f[1].x, sim.f[0].x
                drv, idle = ScriptDriver(name), Idle()
                starts = got = 0
                prev = 'idle'
                for _ in range(100 * 90):
                    sim.frame = 200          # keep the mock clock mid-round
                    st = GameState(sim.state())
                    was_active = drv.sp.active
                    c = drv.fight(st, '1' if side == 0 else '2')
                    if drv.sp.active and not was_active:
                        starts += 1
                    b = (c.player_buttons if side == 0 else c.player2_buttons).object_to_dict()
                    e = Command().player_buttons.object_to_dict()
                    sim.step(b if side == 0 else e, e if side == 0 else b)
                    cur = sim.f[side].state
                    if cur == state and prev != state:
                        got += 1
                    prev = cur
                    sim.f[1 - side].hp = 176
                    if starts >= 100 and not drv.sp.active and cur == 'idle':
                        break
                check('%s P%d %s' % (name, side + 1, 'right-side' if swapped != (side == 1) else 'left-side'),
                      starts >= 100 and got == starts, '%d/%d' % (got, starts))


class Garbage(object):
    pass


def _garbage(rng):
    vals = (None, float('nan'), float('inf'), -1, 10 ** 12, 'x', '', [], {}, True, 3.7, object())
    kind = rng.randint(0, 5)
    if kind == 0:
        return None
    if kind == 1:
        return Garbage()
    g = Garbage()
    for side in ('player1', 'player2'):
        if rng.random() < 0.15:
            setattr(g, side, rng.choice(vals))
            continue
        p = Garbage()
        for a in ('player_id', 'health', 'x_coord', 'y_coord', 'is_jumping', 'is_crouching',
                  'is_player_in_move', 'move_id'):
            if rng.random() < 0.8:
                setattr(p, a, rng.choice(vals) if rng.random() < 0.6 else rng.randint(-300, 600))
        if rng.random() < 0.7:
            b = Garbage()
            for a in ('up', 'down', 'left', 'right', 'Y', 'B', 'X', 'A', 'L', 'R'):
                if rng.random() < 0.8:
                    setattr(b, a, rng.choice(vals))
            p.player_buttons = b if rng.random() < 0.9 else rng.choice(vals)
        setattr(g, side, p)
    for a in ('timer', 'has_round_started', 'is_round_over', 'fight_result'):
        if rng.random() < 0.8:
            setattr(g, a, rng.choice(vals) if rng.random() < 0.5 else rng.choice((True, False, 50)))
    return g


def test_chaos(n=20000):
    import random
    rng = random.Random(7)
    b = Bot()
    escaped = bad = 0
    for i in range(n):
        try:
            c = b.fight(_garbage(rng), rng.choice(('1', '2', 1, 2, None, 'x')))
            if not isinstance(c, Command):
                bad += 1
            c.object_to_dict()
        except Exception:
            escaped += 1
    check('chaos: nothing escapes fight()', escaped == 0 and bad == 0,
          '%d garbage states, %d internal fallbacks' % (n, b.fallbacks))


def test_state_flapping():
    """Round flags, health and positions jumping around mid-match."""
    import random
    rng = random.Random(3)
    b = Bot()
    sim = MockSim(intro=5)
    opp = sparring.Masher(1)
    for i in range(6000):
        st = sim.state()
        if rng.random() < 0.05:
            st['round_started'] = rng.random() < 0.5
        if rng.random() < 0.02:
            st['round_over'] = True
        if rng.random() < 0.05:
            st['p1']['health'] = rng.choice((255, 0, 176, 65535, -1))
        if rng.random() < 0.05:
            st['p2']['x'] = rng.randint(-50, 700)
        gs = GameState(st)
        c1 = b.fight(gs, '1')
        c2 = opp.fight(gs, '2')
        sim.step(c1.player_buttons.object_to_dict(), c2.player2_buttons.object_to_dict())
        if sim.over:
            sim.reset()
    check('state flapping: zero fallbacks', b.fallbacks == 0, 'fallbacks=%d' % b.fallbacks)


def test_soak(rounds):
    lat = []
    fallbacks = 0
    print('     soak: %d rounds per opponent per side (mock sim; win rates are not predictive)' % rounds)
    for cls in sparring.ALL:
        wins = games = 0
        for side in (1, 2):
            for r in range(rounds):
                me, opp = Bot(seed=r), cls(seed=r)
                w = run_round(me, opp) if side == 1 else run_round(opp, me)
                games += 1
                wins += 1 if w == side else 0
                fallbacks += me.fallbacks
                lat.extend(me.lat[:min(me.calls, len(me.lat))])
        print('     vs %-9s %3d/%3d rounds' % (cls.__name__, wins, games))
    p50, p99, mx = (percentile(lat, q) * 1000 for q in (0.5, 0.99, 1.0))
    check('soak: zero fallbacks on valid states', fallbacks == 0, 'fallbacks=%d' % fallbacks)
    check('latency p99 < 30 ms', p99 < 30.0,
          'p50=%.3f ms p99=%.3f ms max=%.3f ms over %d decisions' % (p50, p99, mx, len(lat)))


def test_determinism():
    traces = []
    for _ in range(2):
        t = []
        run_round(Bot(seed=5), sparring.Masher(seed=5), trace=t)
        traces.append(t)
    check('determinism: same seed, same inputs', traces[0] == traces[1] and len(traces[0]) > 500,
          '%d frames' % len(traces[0]))


def test_mutation():
    """Break the agent on purpose; the fallback counter must notice."""
    b = Bot()

    def boom(s):
        raise RuntimeError('mutation')
    b.policy.decide = boom
    run_round(b, sparring.Turtle(), max_frames=300)
    check('mutation: a broken agent is detected', b.fallbacks > 0, 'fallbacks=%d' % b.fallbacks)


if __name__ == '__main__':
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    test_press_mapping()
    test_specials_recognised()
    test_chaos()
    test_state_flapping()
    test_determinism()
    test_mutation()
    test_soak(max(1, rounds // (2 * len(sparring.ALL))) if rounds > 12 else rounds)
    print('\n%s' % ('ALL GATES PASSED' if not FAILS else 'FAILED: ' + ', '.join(FAILS)))
    sys.exit(1 if FAILS else 0)
