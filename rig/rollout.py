"""Reinforcement-learning rollout worker: the learned policy plays rounds on
the real game, SAMPLING its actions from the network's distribution, and every
decision is saved with its reward for tools/ppo.py.

    python rig/rollout.py <params.npz> <out.npz> <seed> <job> [<job> ...]

A job is  state:opponent:side:rounds  (opponents: none = CPU state,
sparring.<Name>, student = the current deployed policy, teacher).
Reward: (damage dealt - damage taken) / 30 per frame, +-1 at the end of a round.
"""
import os
import sys

RIG = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(RIG)
for _p in (ROOT, os.path.join(ROOT, 'stubs'), os.path.join(ROOT, 'tools'), RIG):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

from game_state import GameState  # noqa: E402
from rig import Rig, dict_to_mask, state_path, to_dict  # noqa: E402
from bot import Bot  # noqa: E402
from mk.learned import LearnedPolicy  # noqa: E402
from collect import make_opp  # noqa: E402


def mlp(params, prefix, x):
    i = 0
    h = x
    while prefix + 'W%d' % i in params:
        h = params[prefix + 'W%d' % i].dot(h) + params[prefix + 'b%d' % i]
        if prefix + 'W%d' % (i + 1) in params:
            h = np.maximum(h, 0.0)
        i += 1
    return h


class Sampler(LearnedPolicy):
    """The learned policy, but sampling actions and recording them."""
    params = None
    rng = None
    buf = None

    def choose(self, feats):
        p = self.params
        x = (np.asarray(feats, np.float64) - p['mean']) * p['scale']
        z = mlp(p, 'pi_', x) / float(p.get('temp', 1.0))
        z = z - z.max()
        pr = np.exp(z)
        pr /= pr.sum()
        eps = float(p.get('eps', 0.0))
        pr = (1.0 - eps) * pr + eps / len(pr)   # a little uniform exploration
        a = int(self.rng.choice(len(pr), p=pr))
        v = float(mlp(p, 'v_', x)[0])
        self.buf['X'].append(np.asarray(feats, np.float32))
        self.buf['A'].append(a)
        self.buf['LOGP'].append(float(np.log(pr[a] + 1e-12)))
        self.buf['V'].append(v)
        self.buf['R'].append(0.0)
        self.buf['D'].append(0.0)
        return a


def main():
    params = dict(np.load(sys.argv[1]))
    out = sys.argv[2]
    seed = int(sys.argv[3])
    jobs = sys.argv[4:]
    buf = dict(X=[], A=[], LOGP=[], V=[], R=[], D=[])
    Sampler.params = params
    Sampler.rng = np.random.RandomState(seed)
    Sampler.buf = buf
    wins = rounds = 0
    job_wins = []
    with Rig() as r:
        r.read()
        r.step(0, 0, ['throttle 0', 'speed 6400'])
        for k, job in enumerate(jobs):
            state, opp_spec, side, n_rounds = job.split(':')[:4]
            me_p = '1' if side == '1' else '2'
            job_wins.append(0)
            for n in range(int(n_rounds)):
                n0 = len(buf['A'])
                me = Bot(seed=seed + k * 100 + n, policy=Sampler)
                for key in buf:
                    del buf[key][n0:]           # drop the Bot's warm-up decisions
                o = make_opp(opp_spec, seed + k * 100 + n)
                raw = r.step(0, 0, ['load ' + state_path(state)])
                raw = r.step()
                b1 = b2 = 0
                live = False
                d = None
                start = len(buf['R'])
                for _ in range(9000):
                    d = to_dict(raw, b1, b2)
                    if d['round_started']:
                        live = True
                    if d['round_over'] and live:
                        break
                    gs = GameState(d)
                    cmd = me.fight(gs, me_p)
                    tr = me.policy.tr
                    if len(buf['R']) > start and me.policy.live:
                        buf['R'][-1] += (tr.op_dmg - tr.me_dmg) / 30.0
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
                if len(buf['R']) > start:
                    # final blow is not seen as damage (health jumps to 255): settle it here
                    buf['R'][-1] += (1.0 if mine_hp > their_hp else -1.0 if mine_hp < their_hp else 0.0)
                    buf['D'][-1] = 1.0
                wins += mine_hp > their_hp
                job_wins[-1] += int(mine_hp > their_hp)
                rounds += 1
    np.savez_compressed(out, X=np.array(buf['X'], np.float32), A=np.array(buf['A'], np.int16),
                        LOGP=np.array(buf['LOGP'], np.float32), V=np.array(buf['V'], np.float32),
                        R=np.array(buf['R'], np.float32), D=np.array(buf['D'], np.float32),
                        wins=wins, rounds=rounds, job_wins=np.array(job_wins, np.int32))
    print('rollout %s: %d steps, won %d/%d' % (os.path.basename(out), len(buf['A']), wins, rounds))


if __name__ == '__main__':
    main()
