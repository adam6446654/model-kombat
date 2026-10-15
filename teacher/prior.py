"""Tactic prior: a tiny MLP in pure Python (no dependencies, no file I/O).
Weights come from mk/weights.py, written by tools/train_prior.py. The network
learns a correction on top of the hand-set priors below; with no trained
weights the hand-set priors are used as they are."""
import math

from . import prior_weights as W

TACTICS = ('fireball', 'walk_fwd', 'walk_back', 'guard', 'crmk_fb', 'sweep', 'throw', 'jump_in')
NT = len(TACTICS)
NF = 12
HAND_PRIOR = (0.8, 0.2, 0.0, 0.1, 0.6, 0.5, 0.6, -0.4)

_out = [0.0] * NT
_hid = [0.0] * (len(W.B1) if W.B1 else 0)


def trained():
    return bool(W.W1)


def prior(feats):
    """Returns a list of NT scores (shared buffer; read it before the next call)."""
    if not W.W1:
        for i in range(NT):
            _out[i] = HAND_PRIOR[i]
        return _out
    for j in range(len(_hid)):
        row = W.W1[j]
        a = W.B1[j]
        for i in range(NF):
            a += row[i] * feats[i]
        _hid[j] = math.tanh(a)
    for k in range(NT):
        row = W.W2[k]
        a = W.B2[k]
        for j in range(len(_hid)):
            a += row[j] * _hid[j]
        _out[k] = HAND_PRIOR[k] + a
    return _out
