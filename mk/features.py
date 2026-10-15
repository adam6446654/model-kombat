"""Turns the current game state (as filtered by the tracker) into the fixed
length vector of numbers the policy network reads. No decisions here."""
from . import config as C

NF = 50
G = C.GROUND_Y
WALL_L, WALL_R = 55, 457


def _c(v, lo=-1.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def build(s, tr, post, last, out):
    """Fill `out` (a list of NF floats). `post` = frames since my last macro
    finished, `last` = that macro's name."""
    me, op = s.me, s.op
    d = tr.dist
    f = tr.facing
    out[0] = _c(d / 200.0, 0.0, 2.0)
    out[1] = 1.0 if d <= 40 else 0.0
    out[2] = 1.0 if d <= 64 else 0.0
    out[3] = 1.0 if d <= 90 else 0.0
    out[4] = 1.0 if d <= 135 else 0.0
    out[5] = me.hp / 176.0
    out[6] = op.hp / 176.0
    out[7] = (me.hp - op.hp) / 176.0
    out[8] = s.timer / 99.0
    out[9] = 0.0 if s.started else 1.0
    out[10] = 1.0 if tr.me_air else 0.0
    out[11] = _c((G - me.y) / 100.0, -0.5, 1.5)
    out[12] = 1.0 if me.inmove else 0.0
    out[13] = 1.0 if me.crouch else 0.0
    air = tr.op_air
    out[14] = 1.0 if air else 0.0
    out[15] = _c((G - op.y) / 100.0, -0.5, 1.5)
    out[16] = _c(tr.op_vy / 8.0)
    out[17] = 1.0 if op.inmove else 0.0
    out[18] = 1.0 if op.crouch else 0.0
    out[19] = 1.0 if op.jump else 0.0
    out[20] = _c(tr.op_air_age / 40.0, 0.0, 1.5) if air else 0.0
    out[21] = 1.0 if (air and tr.op_special_air) else 0.0
    out[22] = _c(tr.landing_gap() / 100.0, -1.5, 1.5) if (air and not tr.op_special_air) else 0.0
    out[23] = _c(tr.op_air_left() / 40.0, -0.5, 1.5) if air else 0.0
    out[24] = _c(-tr.op_vx * f / 3.0, -2.0, 2.0)
    out[25] = _c(tr.me_vx * f / 3.0, -2.0, 2.0)
    out[26] = _c(tr.op_move_age / 60.0, 0.0, 1.0) if op.inmove else 0.0
    out[27] = _c(tr.op_idle_age / 60.0, 0.0, 1.0)
    out[28] = _c(tr.op_atk_age / 60.0, 0.0, 1.0)
    out[29] = _c(tr.op_limb_age / 30.0, 0.0, 1.0)
    tti = tr.op_fb_tti()
    out[30] = 1.0 if tr.op_proj.active else 0.0
    out[31] = _c(tti / 60.0, 0.0, 1.0) if tti >= 0 else 1.0
    out[32] = 1.0 if tr.my_fb_out() else 0.0
    out[33] = _c(((tr.me_x - WALL_L) if f == 1 else (WALL_R - tr.me_x)) / 100.0, 0.0, 2.0)
    out[34] = _c(((WALL_R - tr.op_x) if f == 1 else (tr.op_x - WALL_L)) / 100.0, 0.0, 2.0)
    out[35] = 1.0 if tr.op_up_age <= 2 else 0.0
    out[36] = 1.0 if tr.op_prejump else 0.0
    out[37] = _c(tr.jump_heat / 2.0, 0.0, 1.0)
    out[38] = tr.back_rate
    out[39] = tr.crouch_rate
    out[40] = 1.0 if tr.grabbed > 0 else 0.0
    out[41] = 1.0 if tr.frame < tr.held_until else 0.0
    out[42] = _c(post / 60.0, 0.0, 1.0)
    out[43] = 1.0 if (last == 'jump_in' and post < 40) else 0.0
    out[44] = _c((tr.frame - tr.last_hurt) / 20.0, 0.0, 1.0)
    mv = op.move if op.inmove else 0
    out[45] = ((mv >> 8) & 255) / 4.0 if op.inmove else 0.0
    out[46] = ((mv >> 16) & 255) / 2.0 if op.inmove else 0.0
    out[47] = ((mv >> 24) & 255) / 2.0 if op.inmove else 0.0
    out[48] = _c(tr.op_jump_reach / 150.0, 0.0, 1.5)
    out[49] = _c(tr.passive / 600.0, 0.0, 1.0)
    return out
