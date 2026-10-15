"""Records demonstrations on the real game: the scripted teacher plays, and on
every decision frame the learned policy's input features and the teacher's
action are saved. Output: rig/data/<tag>.npz with X (features), y (action
index), g (job/round id).

    python rig/collect.py <tag> <job> [<job> ...]

A job is  state:opponent:side:rounds[:dagger]  e.g.  cpu4_c6:none:1:4  or
vs_ryu_ryu:sparring.Jumper:2:3  or  vs_ryu_ryu:teacher:1:3 (mirror).
With :dagger the LEARNED policy plays, and a shadow copy of the teacher, kept
in sync with the learner's situation, labels every frame where the learner
decides (DAgger: demonstrations on the states the learner actually reaches).
"""
import os
import sys
import time

RIG = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(RIG)
for _p in (ROOT, os.path.join(ROOT, 'stubs'), os.path.join(ROOT, 'tools'), RIG):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

from game_state import GameState  # noqa: E402
from rig import Rig, dict_to_mask, state_path, to_dict  # noqa: E402
from bot import Bot  # noqa: E402
from mk import features  # noqa: E402
from mk.actions import INDEX  # noqa: E402
from teacher.rules import Policy as Teacher  # noqa: E402
from teacher.rules import HELD  # noqa: E402
import sparring  # noqa: E402


_SNAPS = {}


def make_opp(spec, seed):
    if spec == 'none':
        return None
    if spec == 'teacher':
        return Bot(seed=seed + 1000, policy=Teacher)
    if spec.startswith('sparring.'):
        return getattr(sparring, spec.split('.', 1)[1])(seed=seed)
    if spec == 'student':
        return Bot(seed=seed + 2000)
    if spec.startswith('snap='):
        # an earlier version of the learned policy, from a weights file
        import importlib.util
        from mk.learned import LearnedPolicy
        path = spec[5:]
        if not os.path.isabs(path):
            path = os.path.join(RIG, path)   # relative to rig/ (job strings use ':' as separator)
        mod = _SNAPS.get(path)
        if mod is None:
            sp = importlib.util.spec_from_file_location('snap%d' % len(_SNAPS), path)
            mod = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(mod)
            _SNAPS[path] = mod
        return Bot(seed=seed + 3000, policy=lambda sd, m=mod: LearnedPolicy(sd, weights=m))
    raise SystemExit('unknown opponent ' + spec)


def run_job(r, job, gid0, X, Y, G, seed0):
    parts = job.split(':')
    state, opp_spec, side, rounds = parts[:4]
    dagger = len(parts) > 4 and parts[4] == 'dagger'
    side, rounds = int(side), int(rounds)
    me_p = '1' if side == 1 else '2'
    wins = 0
    for n in range(rounds):
        t = Bot(seed=seed0 + n, policy=Teacher)
        learner = Bot(seed=seed0 + n) if dagger else None
        o = make_opp(opp_spec, seed0 + n)
        raw = r.step(0, 0, ['load ' + state_path(state)])
        raw = r.step()
        b1 = b2 = 0
        live = False
        feats = [0.0] * features.NF
        gid = gid0 + n
        d = None
        for _ in range(9000):
            d = to_dict(raw, b1, b2)
            if d['round_started']:
                live = True
            if d['round_over'] and live:
                break
            gs = GameState(d)
            pol = t.policy
            if learner is None:
                post0, last0 = pol.post, pol.last
                cmd = t.fight(gs, me_p)
                if pol.label is not None:
                    features.build(t.s, pol.tr, min(post0 + 1, 999), last0, feats)
                    X.append(list(feats))
                    Y.append(INDEX[pol.label])
                    G.append(gid)
            else:
                lp = learner.policy
                post0, last0 = lp.post, lp.last
                cmd = learner.fight(gs, me_p)
                # the shadow teacher sees the same frame from the learner's situation
                pol.sp.abort()
                pol.post, pol.last = post0, last0
                t.fight(gs, me_p)
                if lp.decided and pol.label is not None:
                    X.append(list(lp.feats))
                    Y.append(INDEX[pol.label])
                    G.append(gid)
            mine = dict_to_mask((cmd.player_buttons if me_p == '1' else cmd.player2_buttons).object_to_dict())
            other = 0
            if o is not None:
                oc = o.fight(gs, '2' if me_p == '1' else '1')
                other = dict_to_mask((oc.player2_buttons if me_p == '1' else oc.player_buttons).object_to_dict())
            m1, m2 = (mine, other) if me_p == '1' else (other, mine)
            b1, b2 = m1, m2
            raw = r.step(m1, m2)
        h1, h2 = d['p1']['health'], d['p2']['health']
        h1, h2 = (0 if h1 == 255 else h1), (0 if h2 == 255 else h2)
        mine_hp, their_hp = (h1, h2) if me_p == '1' else (h2, h1)
        wins += mine_hp > their_hp
    return wins


def main():
    tag = sys.argv[1]
    jobs = sys.argv[2:]
    X, Y, G = [], [], []
    t0 = time.time()
    with Rig() as r:
        r.read()
        r.step(0, 0, ['throttle 0', 'speed 6400'])
        gid = 0
        for k, job in enumerate(jobs):
            w = run_job(r, job, gid, X, Y, G, seed0=hash(tag) % 10000 + 100 * k)
            gid += int(job.split(':')[3])
            print('%-36s won %s/%s   samples so far %d   %.0fs' % (
                job, w, job.split(':')[3], len(Y), time.time() - t0))
            sys.stdout.flush()
    out = os.path.join(RIG, 'data')
    if not os.path.isdir(out):
        os.makedirs(out)
    np.savez_compressed(os.path.join(out, tag + '.npz'), X=np.array(X, np.float32),
                        y=np.array(Y, np.int16), g=np.array(G, np.int32))
    print('saved %d samples to data/%s.npz' % (len(Y), tag))


if __name__ == '__main__':
    main()
