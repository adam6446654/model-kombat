"""League reinforcement learning (PPO) for the policy network, on the real
game through the rig.

    python tools/ppo.py --init rig/models/w_a05.py --iters 300 [--workers 6]

Each iteration: the current network plays rounds on several emulators at once
(rig/rollout.py, actions sampled from its distribution) against a league of
opponents - the scripted teacher, earlier snapshots of itself, the deployed
behaviour-cloned policy, the maximum-difficulty CPU and the sparring bots -
on both sides of the screen. Then a PPO update: clipped policy-gradient on
advantages from a value network (GAE), an entropy bonus, and a small
behaviour-cloning term on the demonstration data that keeps it from
forgetting what it already does well. Snapshots are written to rig/models/ and
join the league; the log goes to rig/models/ppo_log.txt.
"""
import glob
import json
import os
import random
import re
import subprocess
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RIG = os.path.join(ROOT, 'rig')
MODELS = os.path.join(RIG, 'models')
sys.path.insert(0, ROOT)
from mk.actions import NA  # noqa: E402
from mk.features import NF  # noqa: E402

CPU = ['cpu_c%d' % i for i in range(12)]
CPU4 = ['cpu4_c%d' % i for i in range(12)]
SPAR = ['Jumper', 'Zoner', 'Turtle', 'Rusher', 'Masher', 'Repeater']


def opt(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def log(msg):
    line = time.strftime('%H:%M:%S ') + msg
    print(line)
    sys.stdout.flush()
    with open(os.path.join(MODELS, 'ppo_log.txt'), 'a') as fh:
        fh.write(line + '\n')


# ------------------------------------------------------------------ network
def load_module(path):
    ns = {}
    exec(open(path).read(), ns)
    return ns


def init_params(init_path, rng):
    m = load_module(init_path)
    p = {'mean': np.array(m['MEAN']), 'scale': np.array(m['SCALE'])}
    L = len(m['LAYERS'])
    for i, (W, b) in enumerate(m['LAYERS']):
        W = np.array(W, np.float64)
        b = np.array(b, np.float64)
        if i == L - 1 and len(b) < NA:
            # actions added after the demonstrations: start them unlikely
            extra = NA - len(b)
            W = np.vstack([W, np.zeros((extra, W.shape[1]))])
            b = np.concatenate([b, np.full(extra, b.mean() - 2.0)])
        p['pi_W%d' % i] = W
        p['pi_b%d' % i] = b
    sizes = [NF, 64, 64, 1]
    for i, (a, b) in enumerate(zip(sizes[:-1], sizes[1:])):
        p['v_W%d' % i] = rng.randn(b, a) * np.sqrt(2.0 / a) * (0.1 if i == 2 else 1.0)
        p['v_b%d' % i] = np.zeros(b)
    return p


def n_layers(p, pre):
    n = 0
    while pre + 'W%d' % n in p:
        n += 1
    return n


def fwd(p, pre, X):
    hs = [X]
    h = X
    L = n_layers(p, pre)
    for i in range(L):
        h = h.dot(p[pre + 'W%d' % i].T) + p[pre + 'b%d' % i]
        if i < L - 1:
            h = np.maximum(h, 0.0)
        hs.append(h)
    return hs


def bwd(p, pre, hs, g):
    grads = {}
    L = n_layers(p, pre)
    for i in range(L - 1, -1, -1):
        grads[pre + 'W%d' % i] = g.T.dot(hs[i])
        grads[pre + 'b%d' % i] = g.sum(0)
        if i:
            g = g.dot(p[pre + 'W%d' % i]) * (hs[i] > 0)
    return grads


def softmax(z):
    z = z - z.max(1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(1, keepdims=True)


def export(p, path, note):
    L = n_layers(p, 'pi_')
    with open(path, 'w') as fh:
        fh.write('# Written by tools/ppo.py (%s).\n' % note)
        fh.write('MEAN = %r\n' % np.round(p['mean'], 5).tolist())
        fh.write('SCALE = %r\n' % np.round(p['scale'], 5).tolist())
        fh.write('LAYERS = [\n')
        for i in range(L):
            fh.write('    (%r,\n     %r),\n' % (np.round(p['pi_W%d' % i], 5).tolist(),
                                              np.round(p['pi_b%d' % i], 5).tolist()))
        fh.write(']\n')


# ------------------------------------------------------------------ league
def snapshots(tag):
    """This tag's snapshot files, oldest first (numeric order), relative to rig/."""
    found = []
    for f in glob.glob(os.path.join(MODELS, tag + '_it*.py')):
        m = re.search(r'_it(\d+)\.py$', f)
        if m:
            found.append((int(m.group(1)), os.path.relpath(f, RIG).replace(os.sep, '/')))
    return [f for _, f in sorted(found)]


def pick_jobs_exploit(rng, targets, n_workers, rounds):
    """Exploiter: mostly the newest main-agent snapshots, a little general play."""
    out = []
    for w in range(n_workers):
        jobs = []
        for k in range(2):
            u = rng.random()
            side = rng.choice('12')
            if u < 0.75 and targets:
                job = 'vs_ryu_ryu:snap=%s:%s:%d' % (rng.choice(targets), side, rounds)
            elif u < 0.88:
                job = 'vs_ryu_ryu:teacher:%s:%d' % (side, rounds)
            else:
                job = '%s:none:1:%d' % (rng.choice(CPU + CPU4), rounds)
            jobs.append(job)
        out.append(jobs)
    return out


# Prioritised opponent sampling: within each kind of opponent, the ones this
# agent wins least against get picked most (prioritised fictitious self-play).
STATS = {}


def opp_key(job):
    """The opponent part of a job string (state + opponent, without side/rounds)."""
    return ':'.join(job.split(':')[:2])


def hard_pick(rng, jobs_for):
    """jobs_for: list of (key, job). Weighted by (1 - win rate + 0.1)^2."""
    ws = [(1.0 - STATS.get(k, 0.5) + 0.1) ** 2 for k, _ in jobs_for]
    x = rng.random() * sum(ws)
    for (k, j), w in zip(jobs_for, ws):
        x -= w
        if x <= 0:
            return j
    return jobs_for[-1][1]


def record(job, wins, rounds):
    k = opp_key(job)
    for _ in range(rounds):
        STATS[k] = 0.8 * STATS.get(k, 0.5) + 0.2 * (wins / float(rounds))


def pick_jobs(rng, snaps, n_workers, rounds, rivals=()):
    """One job list per worker: a mix of strong opponents on both sides.
    `rivals` are snapshots of exploiter runs trained to beat this agent."""
    out = []
    for w in range(n_workers):
        jobs = []
        for k in range(2):
            u = rng.random()
            side = rng.choice('12')
            # every character matters: rivals need not pick Ryu
            tail = ':%s:%d' % (side, rounds)
            if rivals and rng.random() < 0.20:
                jobs.append(hard_pick(rng, [('vs_ryu_ryu:snap=' + r, 'vs_ryu_ryu:snap=' + r + tail)
                                            for r in rivals]))
                continue
            if u < 0.22:
                job = 'vs_ryu_ryu:teacher' + tail
            elif u < 0.45 and snaps:
                job = hard_pick(rng, [('vs_ryu_ryu:snap=' + r, 'vs_ryu_ryu:snap=' + r + tail)
                                      for r in snaps[-6:]])
            elif u < 0.50:
                job = 'vs_ryu_ryu:student' + tail
            elif u < 0.90:
                job = hard_pick(rng, [(c + ':none', '%s:none:1:%d' % (c, rounds)) for c in CPU + CPU4])
            else:
                job = hard_pick(rng, [('vs_ryu_ryu:sparring.' + n, 'vs_ryu_ryu:sparring.' + n + tail)
                                      for n in SPAR])
            jobs.append(job)
        out.append(jobs)
    return out


def run_workers(params_path, job_lists, it, tag='ppo'):
    procs = []
    outs = []
    for w, jobs in enumerate(job_lists):
        out = os.path.join(MODELS, 'roll_%s_%d.npz' % (tag, w))
        if os.path.exists(out):
            os.remove(out)
        seed = it * 1000 + w
        procs.append(subprocess.Popen([sys.executable, os.path.join(RIG, 'rollout.py'), params_path,
                                       out, str(seed)] + jobs, cwd=RIG,
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
        outs.append((out, jobs))
    results = []
    for pr, (out, jobs) in zip(procs, outs):
        try:
            txt = pr.communicate(timeout=1500)[0]
        except subprocess.TimeoutExpired:
            pr.kill()
            txt = 'timeout'
        if os.path.exists(out):
            results.append((dict(np.load(out)), jobs))
        else:
            log('worker failed: %s :: %s' % (jobs, txt[-300:]))
    return results


# ------------------------------------------------------------------ update
def gae(R, V, D, gamma, lam):
    adv = np.zeros_like(R)
    last = 0.0
    for t in range(len(R) - 1, -1, -1):
        nv = 0.0 if D[t] or t == len(R) - 1 else V[t + 1]
        nonterm = 0.0 if D[t] else 1.0
        delta = R[t] + gamma * nv * nonterm - V[t]
        last = delta + gamma * lam * nonterm * last
        adv[t] = last
    return adv, adv + V


def adam(p, g, st, lr, keys):
    st['t'] += 1
    t = st['t']
    for k in keys:
        if k not in g:
            continue
        m = st.setdefault('m' + k, np.zeros_like(p[k]))
        v = st.setdefault('v' + k, np.zeros_like(p[k]))
        m[:] = 0.9 * m + 0.1 * g[k]
        v[:] = 0.999 * v + 0.001 * g[k] ** 2
        p[k] -= lr * (m / (1 - 0.9 ** t)) / (np.sqrt(v / (1 - 0.999 ** t)) + 1e-8)


def update(p, batch, demo, st, lr_pi, lr_v, train_pi, rng):
    X = (batch['X'] - p['mean']) * p['scale']
    A, OLD, ADV, RET = batch['A'], batch['LOGP'], batch['ADV'], batch['RET']
    ADV = (ADV - ADV.mean()) / (ADV.std() + 1e-8)
    n = len(A)
    pi_keys = [k for k in p if k.startswith('pi_')]
    v_keys = [k for k in p if k.startswith('v_')]
    kls = []
    for ep in range(4):
        idx = rng.permutation(n)
        for s in range(0, n, 4096):
            b = idx[s:s + 4096]
            xb = X[b]
            # value
            hv = fwd(p, 'v_', xb)
            err = hv[-1][:, 0] - RET[b]
            gv = bwd(p, 'v_', hv, (err / len(b))[:, None])
            adam(p, gv, st, lr_v, v_keys)
            if not train_pi:
                continue
            # policy (clipped surrogate + entropy)
            hp = fwd(p, 'pi_', xb)
            pr = softmax(hp[-1] / TEMP)
            ab = A[b]
            rows = np.arange(len(b))
            q = (1.0 - EPS) * pr[rows, ab] + EPS / NA        # behaviour policy = mixture
            logp = np.log(q + 1e-12)
            ratio = np.exp(logp - OLD[b])
            adv = ADV[b]
            clipped = ((ratio > 1.2) & (adv > 0)) | ((ratio < 0.8) & (adv < 0))
            # d(-A*ratio)/dz_j = A*ratio*(1-eps)*p_a/q_a * (p_j - [j==a])
            coef = np.where(clipped, 0.0, adv * ratio * (1.0 - EPS) * pr[rows, ab] / q) / (len(b) * TEMP)
            g = pr * coef[:, None]
            g[rows, ab] -= coef
            ent_w = 0.003
            lp = np.log(pr + 1e-12)
            ent = -(pr * lp).sum(1)
            g += ent_w * pr * (lp + ent[:, None]) / (len(b) * TEMP)
            grads = bwd(p, 'pi_', hp, g)
            # behaviour-cloning anchor on demonstrations
            if demo is not None:
                j = rng.randint(0, len(demo[1]), 1024)
                xd = (demo[0][j] - p['mean']) * p['scale']
                hd = fwd(p, 'pi_', xd)
                pd = softmax(hd[-1])
                gd = pd.copy()
                gd[np.arange(1024), demo[1][j]] -= 1.0
                gbc = bwd(p, 'pi_', hd, gd * (BC_WEIGHT / 1024.0))
                for k in grads:
                    grads[k] = grads[k] + gbc[k]
            adam(p, grads, st, lr_pi, pi_keys)
            kls.append(float((OLD[b] - logp).mean()))
        if kls and np.mean(kls[-3:]) > 0.03:
            break
    return np.mean(kls) if kls else 0.0


BC_WEIGHT = 0.2
EPS = 0.03
TEMP = 1.0
LR = 1e-4


def main():
    global BC_WEIGHT, EPS, TEMP, LR
    init = opt('--init', os.path.join(MODELS, 'w_a05.py'))
    iters = int(opt('--iters', '300'))
    workers = int(opt('--workers', '6'))
    rounds = int(opt('--rounds', '1'))
    BC_WEIGHT = float(opt('--bc', '0.2'))
    EPS = float(opt('--eps', '0.03'))
    TEMP = float(opt('--temp', '1.0'))
    LR = float(opt('--lr', '1e-4'))
    tag = opt('--tag', 'ppo')
    rng = random.Random(int(opt('--seed', '1')))
    nrng = np.random.RandomState(int(opt('--seed', '1')))
    resume = os.path.join(MODELS, tag + '_state.npz')
    if os.path.exists(resume) and '--fresh' not in sys.argv:
        p = {k: v for k, v in np.load(resume).items()}
        it0 = int(p.pop('iteration'))
        log('resumed %s at iteration %d' % (tag, it0))
    else:
        p = init_params(init, nrng)
        it0 = 0
        log('start %s from %s' % (tag, init))
    files = sorted(glob.glob(os.path.join(RIG, 'data', '*.npz')))
    demo = None
    if files and BC_WEIGHT > 0:
        Xs, ys = [], []
        for f in files:
            d = np.load(f)
            if d['X'].shape[1] == NF:
                Xs.append(d['X'])
                ys.append(d['y'].astype(np.int64))
        demo = (np.concatenate(Xs).astype(np.float64), np.concatenate(ys))
    st = {'t': 0}
    target_tag = opt('--target-tag', '')          # exploiter mode: train to beat this run
    league_tags = [t for t in opt('--league-tags', '').split(',') if t]
    params_path = os.path.join(MODELS, tag + '_params.npz')
    stats_path = os.path.join(MODELS, tag + '_opponents.json')
    if os.path.exists(stats_path) and '--fresh' not in sys.argv:
        STATS.update(json.load(open(stats_path)))
    for it in range(it0, it0 + iters):
        np.savez(params_path, eps=np.array(EPS), temp=np.array(TEMP), **p)
        t0 = time.time()
        if target_tag:
            jobs = pick_jobs_exploit(rng, snapshots(target_tag)[-2:], workers, rounds)
        else:
            rivals = [f for t in league_tags for f in snapshots(t)[-3:]]
            jobs = pick_jobs(rng, snapshots(tag), workers, rounds, rivals)
        res = run_workers(params_path, jobs, it, tag)
        if not res:
            log('iteration %d: no rollouts' % it)
            continue
        Xs, As, Ls, Advs, Rets = [], [], [], [], []
        wins = rounds_n = 0
        ep_ret = []
        by_opp = {}
        for r, jl in res:
            if len(r['A']) == 0:
                continue
            adv, ret = gae(r['R'].astype(np.float64), r['V'].astype(np.float64),
                           r['D'], 0.99, 0.95)
            Xs.append(r['X'])
            As.append(r['A'].astype(np.int64))
            Ls.append(r['LOGP'].astype(np.float64))
            Advs.append(adv)
            Rets.append(ret)
            wins += int(r['wins'])
            rounds_n += int(r['rounds'])
            ep_ret.append(float(r['R'].sum()) / max(1, int(r['rounds'])))
            for j, w in zip(jl, r['job_wins']):
                record(j, int(w), int(j.split(':')[3]))
                opp = j.split(':')[1]
                key = 'cpu' if opp == 'none' else opp.split('=')[0].split('.')[0]
                e = by_opp.setdefault(key, [0, 0])
                e[0] += int(w)
                e[1] += int(j.split(':')[3])
        batch = {'X': np.concatenate(Xs).astype(np.float64), 'A': np.concatenate(As),
                 'LOGP': np.concatenate(Ls), 'ADV': np.concatenate(Advs), 'RET': np.concatenate(Rets)}
        train_pi = it >= 2                      # first iterations: fit the value network only
        kl = update(p, batch, demo, st, LR, 1e-3, train_pi, nrng)
        log(tag + ' it %3d  steps %6d  won %2d/%2d  return/round %+.2f  kl %.4f  %.0fs  %s' % (
            it, len(batch['A']), wins, rounds_n, np.mean(ep_ret), kl, time.time() - t0,
            ' '.join('%s %d/%d' % (k, v[0], v[1]) for k, v in sorted(by_opp.items()))))
        if it % 10 == 9:
            snap = os.path.join(MODELS, '%s_it%03d.py' % (tag, it + 1))
            export(p, snap, 'iteration %d' % (it + 1))
            log('snapshot ' + os.path.basename(snap))
        q = dict(p)
        q['iteration'] = np.array(it + 1)
        np.savez(resume, **q)
        with open(stats_path, 'w') as fh:
            json.dump(STATS, fh, indent=0, sort_keys=True)
        if it % 10 == 9 and STATS:
            hardest = sorted(STATS.items(), key=lambda kv: kv[1])[:5]
            log(tag + ' hardest opponents: ' + ', '.join('%s %.0f%%' % (k.split(':', 1)[-1] if 'snap' in k
                                                                        else k, 100 * v) for k, v in hardest))


if __name__ == '__main__':
    main()
