"""Trains the policy network on recorded demonstrations and writes
mk/policy_weights.py.

    python tools/train_policy.py [glob of .npz files] [--hidden 64,64] [--epochs 40]

Behaviour cloning: cross-entropy between the network's action distribution
and the demonstrated action, with rarer actions weighted up (a missed
anti-air matters more than a missed frame of blocking). Validation is on whole
rounds the network never saw. Needs numpy (training only)."""
import glob
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from mk.actions import ACTIONS, NA  # noqa: E402
from mk.features import NF  # noqa: E402


def opt(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def load(pattern):
    Xs, ys, gs = [], [], []
    base = 0
    for path in sorted(glob.glob(pattern)):
        d = np.load(path)
        if d['X'].shape[1] != NF:
            print('skip %s (feature count %d != %d)' % (path, d['X'].shape[1], NF))
            continue
        Xs.append(d['X'])
        ys.append(d['y'].astype(np.int64))
        gs.append(d['g'].astype(np.int64) + base)
        base += int(d['g'].max()) + 1 if len(d['g']) else 0
    return np.concatenate(Xs), np.concatenate(ys), np.concatenate(gs)


def init(sizes, rng):
    layers = []
    for a, b in zip(sizes[:-1], sizes[1:]):
        layers.append([rng.randn(b, a) * np.sqrt(2.0 / a), np.zeros(b)])
    return layers


def forward(layers, X):
    hs = [X]
    h = X
    for i, (W, b) in enumerate(layers):
        h = h.dot(W.T) + b
        if i < len(layers) - 1:
            h = np.maximum(h, 0.0)
        hs.append(h)
    return hs


def loss_grad(layers, X, y, w):
    hs = forward(layers, X)
    z = hs[-1]
    z = z - z.max(1, keepdims=True)
    p = np.exp(z)
    p /= p.sum(1, keepdims=True)
    n = len(y)
    sw = w[y]
    loss = -(sw * np.log(p[np.arange(n), y] + 1e-12)).sum() / sw.sum()
    g = p.copy()
    g[np.arange(n), y] -= 1.0
    g *= (sw / sw.sum())[:, None]
    grads = []
    for i in range(len(layers) - 1, -1, -1):
        W, b = layers[i]
        grads.append((g.T.dot(hs[i]), g.sum(0)))
        if i:
            g = g.dot(W) * (hs[i] > 0)
    return loss, grads[::-1]


def evaluate(layers, X, y, w, adjust=None):
    z = forward(layers, X)[-1]
    pred = (z - adjust).argmax(1) if adjust is not None else z.argmax(1)
    zz = z - z.max(1, keepdims=True)
    p = np.exp(zz)
    p /= p.sum(1, keepdims=True)
    sw = w[y]
    loss = -(sw * np.log(p[np.arange(len(y)), y] + 1e-12)).sum() / sw.sum()
    return loss, pred


def main():
    pattern = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') \
        else os.path.join(ROOT, 'rig', 'data', '*.npz')
    hidden = [int(h) for h in opt('--hidden', '64,64').split(',')]
    epochs = int(opt('--epochs', '40'))
    lr = float(opt('--lr', '0.001'))
    out_path = opt('--out', os.path.join(ROOT, 'mk', 'policy_weights.py'))
    X, y, g = load(pattern)
    print('%d samples, %d rounds, %d features' % (len(y), len(np.unique(g)), X.shape[1]))
    counts = np.bincount(y, minlength=NA)
    for a, c in zip(ACTIONS, counts):
        print('   %-11s %7d' % (a, c))

    rng = np.random.RandomState(int(opt('--seed', '0')))
    groups = np.unique(g)
    rng.shuffle(groups)
    val_groups = set(groups[:max(1, len(groups) // 7)].tolist())
    is_val = np.array([gg in val_groups for gg in g])
    Xt, yt, Xv, yv = X[~is_val], y[~is_val], X[is_val], y[is_val]

    mean = Xt.mean(0)
    std = Xt.std(0)
    scale = 1.0 / np.maximum(std, 1e-3)
    Xt = (Xt - mean) * scale
    Xv = (Xv - mean) * scale

    freq = np.maximum(np.bincount(yt, minlength=NA), 1).astype(float)
    w = np.clip((len(yt) / (NA * freq)) ** 0.5, 0.2, 20.0)

    layers = init([X.shape[1]] + hidden + [NA], rng)
    m = [[np.zeros_like(W), np.zeros_like(b)] for W, b in layers]
    v = [[np.zeros_like(W), np.zeros_like(b)] for W, b in layers]
    step = 0
    best = (1e9, None, -1)
    for ep in range(epochs):
        idx = rng.permutation(len(yt))
        for s in range(0, len(idx), 512):
            bi = idx[s:s + 512]
            _, grads = loss_grad(layers, Xt[bi], yt[bi], w)
            step += 1
            for li, (gW, gb) in enumerate(grads):
                for k, gr in enumerate((gW, gb)):
                    gr = gr + (1e-4 * layers[li][k] if k == 0 else 0)
                    m[li][k] = 0.9 * m[li][k] + 0.1 * gr
                    v[li][k] = 0.999 * v[li][k] + 0.001 * gr * gr
                    mh = m[li][k] / (1 - 0.9 ** step)
                    vh = v[li][k] / (1 - 0.999 ** step)
                    layers[li][k] = layers[li][k] - lr * mh / (np.sqrt(vh) + 1e-8)
        vl, pred = evaluate(layers, Xv, yv, w)
        acc = (pred == yv).mean()
        if vl < best[0]:
            best = (vl, [[W.copy(), b.copy()] for W, b in layers], ep)
        if ep % 5 == 4 or ep == epochs - 1:
            print('epoch %2d  val loss %.4f  val accuracy %.3f' % (ep + 1, vl, acc))
    layers = best[1]
    # Training weighted rare actions up, which shifts their scores up by about
    # log(weight). Subtract that back so the network's top choice is the most
    # likely demonstrated action (logit adjustment).
    adjust = np.log(w) * float(opt('--adjust', '1.0'))
    layers[-1][1] = layers[-1][1] - adjust
    vl, pred = evaluate(layers, Xv, yv, w)
    print('best epoch %d: val loss %.4f, accuracy %.3f' % (best[2] + 1, vl, (pred == yv).mean()))
    print('   action       recall  precision   (validation, n)')
    for k, a in enumerate(ACTIONS):
        n = (yv == k).sum()
        if n == 0:
            continue
        rec = ((pred == k) & (yv == k)).sum() / float(n)
        prec = ((pred == k) & (yv == k)).sum() / float(max(1, (pred == k).sum()))
        print('   %-11s  %5.2f   %5.2f      %d' % (a, rec, prec, n))

    with open(out_path, 'w') as fh:
        fh.write('# Written by tools/train_policy.py from %d demonstration samples.\n' % len(y))
        fh.write('# Network: %s -> %s -> %d actions (ReLU hidden layers).\n'
                 % (X.shape[1], '-'.join(map(str, hidden)), NA))
        fh.write('MEAN = %r\n' % np.round(mean, 5).tolist())
        fh.write('SCALE = %r\n' % np.round(scale, 5).tolist())
        fh.write('LAYERS = [\n')
        for W, b in layers:
            fh.write('    (%r,\n     %r),\n' % (np.round(W, 5).tolist(), np.round(b, 5).tolist()))
        fh.write(']\n')
    print('wrote ' + out_path)


if __name__ == '__main__':
    main()
