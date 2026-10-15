"""Frame-by-frame input scripts. Tokens are relative to facing: F/B/U/D plus
LP MP HP LK MK HK. The player resolves F/B to left/right when emitting."""
from . import config as C


def _rep(tok, n):
    return [tok] * n


def build():
    h = C.HOLD
    fb, dp = C.FB_BTN, C.DP_BTN
    s = {
        'hadouken': _rep(('D',), h) + _rep(('D', 'F'), h) + _rep(('F', fb), h) + [()],
        'dp': _rep(('F',), h) + _rep(('D',), h) + _rep(('D', 'F', dp), h) + [()],
        'throw': _rep(('F', 'HP'), 3) + [()],
        'sweep': _rep(('D', 'HK'), 2) + [('D',)],
        'crmk_fb': (_rep(('D', 'MK'), 2) + [('D',)] + _rep(('D', 'F'), h)
                    + _rep(('F', fb), h) + [()]),
        'jump_in': _rep(('U', 'F'), 3) + _rep((), C.JUMP_ATK_DELAY) + _rep(('HK',), 2),
        # measured: started one frame after landing, this links from the jump kick
        'land_combo': ([()] + _rep(('D', 'MK'), 2) + [('D',)] + _rep(('D', 'F'), h)
                       + _rep(('F', fb), h) + [()]),
        # options for reinforcement learning to explore (not demonstrated)
        'jump_up': _rep(('U',), 3),
        'jump_back': _rep(('U', 'B'), 3),
        'hadouken_lp': _rep(('D',), h) + _rep(('D', 'F'), h) + _rep(('F', 'LP'), h) + [()],
        'tatsu': _rep(('D',), h) + _rep(('D', 'B'), h) + _rep(('B', 'LK'), h) + [()],
        'walk_fwd': _rep(('F',), C.TACTIC_HOLD),
        'walk_back': _rep(('B',), C.TACTIC_HOLD),
        'guard': _rep(('D', 'B'), C.TACTIC_HOLD),
        'block_hi': [('B',)],
        'block_lo': [('D', 'B')],
        'stand': [()],
    }
    return dict((k, tuple(v)) for k, v in s.items())


SCRIPTS = build()
HELD = frozenset(('walk_fwd', 'walk_back', 'guard', 'block_hi', 'block_lo', 'stand'))
MOTION = frozenset(('hadouken', 'dp', 'crmk_fb', 'land_combo', 'throw', 'hadouken_lp', 'tatsu'))


def _fb_index(frames):
    for i, f in enumerate(frames):
        if 'F' in f and C.FB_BTN in f and 'D' not in f:
            return i
    return -1


FB_AT = dict((k, _fb_index(SCRIPTS[k])) for k in ('hadouken', 'crmk_fb', 'land_combo'))
FB_AT['hadouken_lp'] = list(SCRIPTS['hadouken_lp']).index(('F', 'LP'))


def press(btn, toks, facing):
    for t in toks:
        if t == 'F':
            if facing == 1:
                btn.right = True
            else:
                btn.left = True
        elif t == 'B':
            if facing == 1:
                btn.left = True
            else:
                btn.right = True
        elif t == 'D':
            btn.down = True
        elif t == 'U':
            btn.up = True
        else:
            setattr(btn, C.BTN[t], True)


class ScriptPlayer(object):

    def __init__(self):
        self.active = False
        self.name = ''
        self.frames = ()
        self.idx = 0
        self.facing = 1

    def start(self, name, facing):
        self.name = name
        self.frames = SCRIPTS[name]
        self.idx = 0
        self.facing = facing
        self.active = True

    def abort(self):
        self.active = False

    def committed(self):
        """True once a motion script has pressed its attack button."""
        for i in range(self.idx):
            for t in self.frames[i]:
                if t in C.BTN:
                    return True
        return False

    def next(self):
        f = self.frames[self.idx]
        self.idx += 1
        if self.idx >= len(self.frames):
            self.active = False
        return f
