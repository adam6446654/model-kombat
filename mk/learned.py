"""The learned policy: every frame it reads the game-state features and the
neural network picks the action. Nothing here chooses what to do; this file
only keeps the state reader up to date and plays out the chosen action."""
from . import actions as A
from . import features
from .net import Net
from .scripts import ScriptPlayer, MOTION, FB_AT
from .tracker import Tracker

NONE = ()


class LearnedPolicy(object):

    def __init__(self, seed=0, weights=None):
        self.tr = Tracker()
        self.sp = ScriptPlayer()
        self.net = Net(weights)
        self.feats = [0.0] * features.NF
        self.why = ''
        self.action = ''
        self.decided = False
        self.reset_round()

    def reset_round(self):
        self.tr.reset()
        self.sp.abort()
        self.live = False
        self.post = 999
        self.last = ''

    def decide(self, s):
        tr = self.tr
        self.decided = False
        # outside a fight (menus, round over) send nothing
        if s.over or (not s.started and (s.timer != 99 or s.me.hp <= 0 or s.op.hp <= 0)):
            if self.live:
                self.reset_round()
            return NONE, tr.facing
        self.live = True
        tr.update(s)
        f = tr.facing
        sp = self.sp
        if sp.active:
            if tr.me_dmg > 0:
                sp.abort()                  # hit out of my move
            elif sp.name in MOTION and sp.facing != f and not sp.committed():
                sp.abort()                  # sides switched before the button went in
            else:
                return self._play()
        self.post += 1
        features.build(s, tr, self.post, self.last, self.feats)
        self.decided = True
        if not self.net.ready:
            self.action = 'block_lo'
            return A.ONE_FRAME['block_lo'], f
        name = A.ACTIONS[self.choose(self.feats)]
        self.action = name
        if name == 'mash':
            return A.MASH[tr.frame & 1], f
        if name in A.ONE_FRAME:
            return A.ONE_FRAME[name], f
        sp.start(name, f)
        return self._play()

    def choose(self, feats):
        """The network's pick (highest score). Training tools override this
        to sample from the network's distribution instead."""
        return self.net.best(feats)

    def _play(self):
        sp = self.sp
        name = sp.name
        idx = sp.idx
        toks = sp.next()
        if idx == FB_AT.get(name, -1) and not self.tr.my_fb_out():
            self.tr.spawn_own()
        if not sp.active:
            self.post = 0
            self.last = name
        return toks, sp.facing
