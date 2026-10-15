"""The policy network: a small multilayer perceptron evaluated in pure Python
(no dependencies). Weights are trained offline (tools/train_policy.py) and
stored as Python literals in mk/policy_weights.py, so loading them needs no
file I/O. Input normalisation (mean/scale) is part of the stored model."""
from . import policy_weights as W


class _Members(object):
    """One member of an ensemble, shaped like a weights module."""

    def __init__(self, d):
        self.MEAN, self.SCALE, self.LAYERS = d['MEAN'], d['SCALE'], d['LAYERS']


class Net(object):

    def __init__(self, weights=None):
        w = weights or W
        # An ensemble file lists several trained networks; their scores are averaged.
        self.members = [Net(_Members(m)) for m in getattr(w, 'ENSEMBLE', [])]
        if self.members:
            self.ready = True
            self.avg = [0.0] * len(self.members[0].layers[-1][1])
            return
        self.layers = w.LAYERS          # list of (weights[out][in], bias[out])
        self.mean = w.MEAN
        self.scale = w.SCALE
        sizes = [len(b) for _, b in self.layers]
        self.bufs = [[0.0] * n for n in sizes]
        self.x = [0.0] * len(self.mean)
        self.ready = bool(self.layers)

    def scores(self, feats):
        """Returns the output layer (one score per action); shared buffer."""
        if self.members:
            avg = self.avg
            for k in range(len(avg)):
                avg[k] = 0.0
            for m in self.members:
                sc = m.scores(feats)
                for k in range(len(avg)):
                    avg[k] += sc[k]
            return avg
        x = self.x
        mean, scale = self.mean, self.scale
        for i in range(len(x)):
            x[i] = (feats[i] - mean[i]) * scale[i]
        h = x
        last = len(self.layers) - 1
        for li, (w, b) in enumerate(self.layers):
            out = self.bufs[li]
            n_in = len(h)
            for j in range(len(b)):
                row = w[j]
                a = b[j]
                for i in range(n_in):
                    a += row[i] * h[i]
                if li != last and a < 0.0:
                    a = 0.0                 # ReLU on hidden layers
                out[j] = a
            h = out
        return h

    def best(self, feats, mask=None):
        """Index of the highest-scoring action (optionally among allowed ones)."""
        sc = self.scores(feats)
        best, bv = 0, -1e30
        for k in range(len(sc)):
            if mask is not None and not mask[k]:
                continue
            if sc[k] > bv:
                best, bv = k, sc[k]
        return best
