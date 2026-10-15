"""The match agent with logging switched on. DEV TOOL, never submitted.

    python controller_safe.py 1 --bot bot_dev

At the end of each round it appends every neutral decision (features, range
band, tactic, reward) to runs/decisions.jsonl (next to this file) and prints latency and fallback
counts. tools/train_prior.py turns those logs into mk/weights.py."""
import json
import os
import time

from mk import config as C

C.DEV_LOG = True

from bot import Bot  # noqa: E402

_BOT = Bot(seed=int(time.time()) % 100000)   # varied seeds give varied training data
_RUNS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'runs')


def fight(current_game_state, player):
    return _BOT.fight(current_game_state, player)


def on_round_over():
    log = _BOT.policy.log
    rows = [r for r in log if r[3] is not None]
    try:
        if not os.path.isdir(_RUNS):
            os.makedirs(_RUNS)
        with open(os.path.join(_RUNS, 'decisions.jsonl'), 'a') as fh:
            for f, band, tac, rew in rows:
                fh.write(json.dumps({'f': f, 'b': band, 't': tac, 'r': rew}) + '\n')
    except Exception as e:
        print('log write failed: %s' % e)
    del log[:]
    n = min(_BOT.calls, len(_BOT.lat))
    lat = sorted(_BOT.lat[:n])
    if lat:
        print('decisions=%d fallbacks=%d p50=%.3fms p99=%.3fms max=%.3fms logged=%d' % (
            _BOT.calls, _BOT.fallbacks, lat[n // 2] * 1000, lat[int(n * 0.99)] * 1000,
            lat[-1] * 1000, len(rows)))
