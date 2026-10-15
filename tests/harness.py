"""Runs entries against each other in the mock simulator."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, 'stubs'), os.path.join(ROOT, 'tools'),
          os.path.join(ROOT, 'tests')):
    if p not in sys.path:
        sys.path.insert(0, p)

from game_state import GameState  # noqa: E402
from mocksim import MockSim  # noqa: E402


def run_round(p1, p2, sim=None, trace=None, max_frames=8000):
    """Plays one round. Returns the winner (1, 2 or 0 for a draw)."""
    sim = sim or MockSim()
    sim.reset()
    for _ in range(max_frames):
        st = sim.state()
        c1 = p1.fight(GameState(st), '1')
        c2 = p2.fight(GameState(st), '2')
        b1 = c1.player_buttons.object_to_dict()
        b2 = c2.player2_buttons.object_to_dict()
        if trace is not None:
            trace.append(tuple(sorted(k for k, v in b1.items() if v)))
        if sim.over:
            break
        sim.step(b1, b2)
    return sim.winner


def percentile(values, q):
    v = sorted(values)
    if not v:
        return 0.0
    return v[min(len(v) - 1, int(q * len(v)))]
