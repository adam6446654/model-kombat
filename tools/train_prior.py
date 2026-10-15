"""Trains the tactic prior from logged matches and writes mk/weights.py.

    python tools/train_prior.py --in starter/PythonAPI/runs/decisions.jsonl
    python tools/train_prior.py --out tmp.py    # write somewhere else

The network (12 -> 16 -> 8, tanh) predicts, for the tactic that was actually
taken, how much better or worse it did than the hand-set prior expected. Only
the taken tactic contributes to the loss. Needs numpy (training only; the match
agent itself is pure standard library)."""
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from mk import model  # noqa: E402

MIN_ROWS = 2000
HIDDEN = 16


def load(path):
    X, T, R = [], [], []
    with open(path) as fh:
        for line in fh:
            try:
                d = json.loads(line)
                if len(d['f']) == model.NF and 0 <= d['t'] < model.NT:
                    X.append(d['f'])
                    T.append(d['t'])
                    R.append(d['r'])
            except Exception:
                continue
    return np.array(X, float), np.array(T, int), np.array(R, float)


def train(X, T, R, epochs=400, lr=0.01, decay=1e-3, seed=0):
    rng = np.random.RandomState(seed)
    y = R - np.array(model.HAND_PRIOR)[T]            # residual on the hand prior
    n = len(X)
    idx = rng.permutation(n)
    cut = int(n * 0.85)
    tr, va = idx[:cut], idx[cut:]
    W1 = rng.randn(HIDDEN, model.NF) * 0.3
    b1 = np.zeros(HIDDEN)
    W2 = rng.randn(model.NT, HIDDEN) * 0.1
    b2 = np.zeros(model.NT)
    params = [W1, b1, W2, b2]
    m = [np.zeros_like(p) for p in params]
    v = [np.zeros_like(p) for p in params]

    def forward(Xb):
        H = np.tanh(Xb.dot(W1.T) + b1)
        return H, H.dot(W2.T) + b2

    def loss(ix):
        _, out = forward(X[ix])
        return float(np.mean((out[np.arange(len(ix)), T[ix]] - y[ix]) ** 2))

    best = (loss(va), [p.copy() for p in params])
    step = 0
    for ep in range(epochs):
        rng.shuffle(tr)
        for s in range(0, len(tr), 256):
            ix = tr[s:s + 256]
            H, out = forward(X[ix])
            g_out = np.zeros_like(out)
            rows = np.arange(len(ix))
            g_out[rows, T[ix]] = 2 * (out[rows, T[ix]] - y[ix]) / len(ix)
            gW2 = g_out.T.dot(H) + decay * W2
            gb2 = g_out.sum(0)
            gH = g_out.dot(W2) * (1 - H ** 2)
            gW1 = gH.T.dot(X[ix]) + decay * W1
            gb1 = gH.sum(0)
            step += 1
            for p, g, mm, vv in zip(params, (gW1, gb1, gW2, gb2), m, v):
                mm[:] = 0.9 * mm + 0.1 * g
                vv[:] = 0.999 * vv + 0.001 * g * g
                p -= lr * (mm / (1 - 0.9 ** step)) / (np.sqrt(vv / (1 - 0.999 ** step)) + 1e-8)
        lv = loss(va)
        if lv < best[0]:
            best = (lv, [p.copy() for p in params])
    return best[1], float(np.mean(y[va] ** 2)), best[0]


def write(path, params):
    W1, b1, W2, b2 = params
    with open(path, 'w') as fh:
        fh.write('# Written by tools/train_prior.py. Empty = use the hand-set priors in model.py.\n')
        for name, arr in (('W1', W1), ('B1', b1), ('W2', W2), ('B2', b2)):
            fh.write('%s = %r\n' % (name, np.round(arr, 5).tolist()))


if __name__ == '__main__':
    src = os.path.join(ROOT, 'runs', 'decisions.jsonl')
    out = os.path.join(ROOT, 'mk', 'weights.py')
    args = sys.argv[1:]
    if '--out' in args:
        out = args[args.index('--out') + 1]
    if '--in' in args:
        src = args[args.index('--in') + 1]
    X, T, R = load(src)
    print('%d logged decisions' % len(X))
    if len(X) < MIN_ROWS and '--force' not in args:
        sys.exit('fewer than %d rows: keep the hand-set prior (use --force to override)' % MIN_ROWS)
    params, base, val = train(X, T, R)
    print('validation error: hand prior alone %.4f -> with network %.4f' % (base, val))
    if val >= base and '--force' not in args:
        sys.exit('the network does not beat the hand prior on held-out data: nothing written')
    write(out, params)
    print('wrote ' + out)
