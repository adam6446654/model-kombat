"""The only module that touches the organisers' game-state objects.

Fields read (all documented in the starter API): player1/player2 ->
player_id, health, x_coord, y_coord, is_jumping, is_crouching, player_buttons,
is_player_in_move, move_id; and timer, has_round_started, is_round_over.
Anything missing, None, NaN or out of range is replaced by a safe default.
"""
from . import config as C

UP, DOWN, LEFT, RIGHT = 1, 2, 4, 8
PUNCH = 16 | 64 | 256        # Y X L
KICK = 32 | 128 | 512        # B A R
ATK = PUNCH | KICK
_BTN_BITS = (('up', UP), ('down', DOWN), ('left', LEFT), ('right', RIGHT),
             ('Y', 16), ('B', 32), ('X', 64), ('A', 128), ('L', 256), ('R', 512))


class Side(object):
    __slots__ = ('x', 'y', 'hp', 'jump', 'crouch', 'inmove', 'move', 'char', 'btn')

    def __init__(self):
        self.x = 200
        self.y = C.GROUND_Y
        self.hp = C.HEALTH_MAX
        self.jump = False
        self.crouch = False
        self.inmove = False
        self.move = 0
        self.char = 0
        self.btn = 0


class State(object):
    __slots__ = ('me', 'op', 'timer', 'timer_raw', 'bcd', 'started', 'over', 'me_p1')

    def __init__(self):
        self.me = Side()
        self.op = Side()
        self.timer = 99
        self.timer_raw = 99
        self.bcd = False
        self.started = False
        self.over = False
        self.me_p1 = True


def _int(v, default, lo, hi):
    try:
        if v is None or v != v:          # None or NaN
            return default
        v = int(v)
    except Exception:
        return default
    if v < lo:
        return lo
    if v > hi:
        return hi
    return v


def _flag(v):
    try:
        return v is True or v == 1 or v == 'True' or v == 'true'
    except Exception:
        return False


def _fill(side, p):
    side.x = _int(getattr(p, 'x_coord', None), side.x, C.X_LO, C.X_HI)
    side.y = _int(getattr(p, 'y_coord', None), side.y, C.Y_LO, C.Y_HI)
    hp = _int(getattr(p, 'health', None), side.hp, -1000, 100000)
    side.hp = 0 if (hp < 0 or hp > C.HEALTH_DEAD_MIN) else hp
    side.jump = _flag(getattr(p, 'is_jumping', False))
    side.crouch = _flag(getattr(p, 'is_crouching', False))
    side.inmove = _flag(getattr(p, 'is_player_in_move', getattr(p, 'in_move', False)))
    side.move = _int(getattr(p, 'move_id', None), 0, -2 ** 40, 2 ** 40)
    side.char = _int(getattr(p, 'player_id', None), 0, -1000, 1000)
    bits = 0
    b = getattr(p, 'player_buttons', None)
    if b is not None:
        for name, bit in _BTN_BITS:
            if _flag(getattr(b, name, False)):
                bits |= bit
    side.btn = bits


def sanitize(gs, player, s):
    """Fill the preallocated State `s` from the raw game state. Never raises
    for bad field values; a wholly unusable `gs` leaves `s` at its last values."""
    p1 = getattr(gs, 'player1', None)
    p2 = getattr(gs, 'player2', None)
    s.me_p1 = player != '2'
    if player == '2':
        p1, p2 = p2, p1
    if p1 is not None:
        _fill(s.me, p1)
    if p2 is not None:
        _fill(s.op, p2)
    # The 2018 tool sends the clock as a BCD byte: 0x99 (153) at round start,
    # 0x45 for 45 seconds. A value above 99 can only be BCD, and the first
    # frames of every round carry 153, so the flag is set before the clock matters.
    raw = _int(getattr(gs, 'timer', None), s.timer_raw, 0, 999)
    s.timer_raw = raw
    if raw > 99:
        s.bcd = True
    t = ((raw >> 4) * 10 + (raw & 15)) if s.bcd else raw
    s.timer = 99 if t > 99 else t
    s.started = _flag(getattr(gs, 'has_round_started', False))
    s.over = _flag(getattr(gs, 'is_round_over', False))
