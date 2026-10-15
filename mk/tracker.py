"""Derives what the API does not state outright: true body positions,
velocities, facing, move timing, both players' projectiles and opponent habit
statistics. All statistics are about behaviour in the current match, never
identity.

Position fields. Measured on the 2018 tool: the two x fields are engine
scratch values. Most frames they hold player 1's and player 2's body x. On
frames where the game is testing an attack against a player, the PLAYER 1
field holds the attacking object's x (a projectile or a limb, of either
player) and the PLAYER 2 field holds the victim's x (shifted about 3 px).
So a raw x cannot be trusted on its own. This module keeps a filtered body x
for each player and turns the attack samples into projectile tracks. If the
fields turn out to be clean, the same code simply never sees an attack frame
and falls back to inferring projectiles from the opponent's inputs."""
from . import config as C
from .adapter import UP, DOWN, LEFT, RIGHT, PUNCH, ATK

HIST = 64
VHIST = 8
_D, _F, _B = 1, 2, 4


class Proj(object):
    """One player's projectile: observed when the API shows it, else inferred."""
    __slots__ = ('active', 'x', 'vx', 'delay', 'life', 'seen', 'obs_x', 'obs_t',
                 'first_x', 'first_t')

    def __init__(self):
        self.active = False
        self.x = 0.0
        self.vx = 0.0
        self.delay = 0
        self.life = 0
        self.seen = False        # at least one direct observation of this projectile
        self.obs_x = 0
        self.obs_t = -99
        self.first_x = 0
        self.first_t = -99

    def spawn(self, x, facing):
        """Inferred launch (no direct observation yet)."""
        self.active = True
        self.seen = False
        self.delay = C.FB_STARTUP
        self.x = float(x + facing * C.FB_SPAWN_OFF)
        self.vx = facing * C.FB_SPEED
        self.life = C.FB_LIFE
        self.obs_t = -99

    def observe(self, x, frame, direction):
        """A direct sample of this projectile's position."""
        if not (self.seen and self.active and frame - self.obs_t <= C.FB_LOST):
            self.vx = direction * C.FB_SPEED          # a new projectile
            self.first_x = x
            self.first_t = frame
        elif frame - self.first_t >= 4:
            v = (x - self.first_x) / float(frame - self.first_t)
            if 1.0 <= v * direction <= 9.0:
                self.vx = v
        self.active = True
        self.seen = True
        self.delay = 0
        self.x = float(x)
        self.obs_x = x
        self.obs_t = frame
        self.life = C.FB_LIFE

    def step(self, frame, target_x, target_hit):
        if not self.active:
            return
        if self.delay > 0:
            self.delay -= 1
        elif frame != self.obs_t:
            self.x += self.vx
        self.life -= 1
        passed = (self.x - target_x) * (1 if self.vx > 0 else -1) > 24
        lost = self.seen and frame - self.obs_t > C.FB_LOST
        if self.life <= 0 or passed or lost or (target_hit and self.delay == 0):
            self.active = False
            self.seen = False


class Tracker(object):

    def __init__(self):
        self.op_proj = Proj()
        self.my_proj = Proj()
        self.hist = [0] * HIST
        self.xh_me = [0] * VHIST
        self.xh_op = [0] * VHIST
        self.jump_rate = 0.0
        self.fb_rate = 0.0
        self.back_rate = 0.0
        self.crouch_rate = 0.0
        self.btn_seen = False
        self.noisy = False           # attack frames have been seen in the x fields
        self.jump_heat = 0.0         # recent jump activity (decays over a few seconds)
        self.grabbed = 0             # times I have been thrown high this match
        self.op_jump_len = float(C.JUMP_AIR)
        self.op_jump_reach = float(C.JUMP_REACH)
        self.reset()

    def reset(self):
        """Per-round reset. Habit statistics deliberately survive rounds."""
        self.init = False
        self.frame = 0
        self.facing = 1
        self.me_x = 200
        self.op_x = 300
        self.dist = 100
        self.closing = 0
        self.me_vx = self.op_vx = 0.0
        self.me_vy = self.op_vy = 0
        self.me_air = self.op_air = False
        self.op_air_age = 0
        self.op_special_air = False
        self.op_move_age = 0
        self.op_idle_age = 99
        self.op_atk_age = 99
        self.op_limb_age = 99        # frames since an opponent limb was seen hitting at me
        self.me_dmg = self.op_dmg = 0
        self.passive = 0
        self.op_proj.active = False
        self.my_proj.active = False
        self.my_pending = 0          # my fireball is in start-up, not visible yet
        self.p_op_inmove = False
        self.op_move_ground = True
        self.op_air_gap0 = 100
        self.op_air_x0 = 0
        self.op_apex_seen = False
        self.op_jump_cur = float(C.JUMP_AIR)
        self.op_up_age = 99
        self.op_hurt_age = 999
        self.held_until = 0
        self.last_hurt = -999
        self.was_high = False
        self.op_ground_age = 99
        self.p_op_jumpflag = False
        self.op_prejump = False
        self.p_op_btn = 0
        self.jump_ev = self.fb_ev = 0
        self.c1 = self.c2 = 0
        self.run1 = self.run2 = 0
        self.cand_off = [0, 0]
        self.cand_t = [-99, -99]
        self.limb_x = [0, 0]
        self.limb_t = [-99, -99]
        for i in range(HIST):
            self.hist[i] = 0

    # ------------------------------------------------------------ positions
    def _positions(self, s):
        """Update the filtered body positions from the two raw x fields.

        Attack-test frames can only happen while someone has an attack out
        (a move running or a projectile on screen). With no attack anywhere the
        raw fields are the bodies and are taken as they are, which also repairs
        any drift. During attacks a frame is read as an attack sample when its
        victim field sits on one player and that player's opponent is the one
        attacking; frames that fit neither reading are skipped."""
        me, op = s.me, s.op
        if s.me_p1:
            p1x, p2x, in1, in2 = me.x, op.x, me.inmove, op.inmove
            b1, b2 = self.me_x, self.op_x
            att1, att2 = in1 or self.my_fb_out(), in2 or self.op_proj.active
        else:
            p1x, p2x, in1, in2 = op.x, me.x, op.inmove, me.inmove
            b1, b2 = self.op_x, self.me_x
            att1, att2 = in1 or self.op_proj.active, in2 or self.my_fb_out()
        ok1 = C.X_OK_LO <= p1x <= C.X_OK_HI
        ok2 = C.X_OK_LO <= p2x <= C.X_OK_HI
        v, tol = C.MAX_V, C.VICTIM_TOL
        d1 = p1x - b1 if p1x >= b1 else b1 - p1x
        d2 = p2x - b2 if p2x >= b2 else b2 - p2x
        near1 = -tol <= p2x - b1 <= tol           # victim field on player 1
        near2 = d2 <= tol                         # victim field on player 2
        owner = 0
        if near1 and not near2 and d1 > v:
            # The P2 field jumped onto player 1 and the P1 field went elsewhere:
            # only an attack of player 2's does that (its in_move flag can be
            # off already while its projectile is still flying).
            owner = 2
        elif att1 and near2 and not near1 and d1 > v:
            owner = 1                             # player 1's attack object is at p1x
        if owner:
            self.noisy = True
            self.run1 = 0
            moved = self._sample(owner == 1, p1x, b1, b2, s.me_p1)
            if owner == 1:
                b1 += moved
            else:
                b2 += moved
        elif not att1 and not att2:
            self.run1 = 0
            if ok1:
                b1 = p1x
            if ok2:
                b2 = p2x
        elif d1 <= v and d2 <= v and ok1 and ok2:
            self.run1 = 0
            b1, b2 = p1x, p2x
        elif ok1 and ok2:
            # Neither reading fits (my estimate is stale): believe raw values
            # that stay put for a few frames.
            same = -v <= p1x - self.c1 <= v and -v <= p2x - self.c2 <= v
            self.run1 = self.run1 + 1 if same else 1
            self.c1, self.c2 = p1x, p2x
            if self.run1 >= C.ADOPT_FRAMES:
                b1, b2 = p1x, p2x
                self.run1 = 0
        if s.me_p1:
            self.me_x, self.op_x = b1, b2
        else:
            self.me_x, self.op_x = b2, b1

    def _sample(self, p1_owns, x, b1, b2, me_p1):
        """An attack object seen at x: a projectile if far from its owner or
        moving away, otherwise a limb."""
        mine = p1_owns == me_p1
        body = b1 if p1_owns else b2
        victim = b2 if p1_owns else b1
        direction = 1 if victim >= body else -1
        off = (x - body) * direction              # how far in front of its owner
        proj = self.my_proj if mine else self.op_proj
        k = 0 if mine else 1
        # A projectile appears 36-50 px in front of its owner, the same zone
        # as a long limb. It is a projectile if it is far, or keeps moving away.
        moving = (0 < self.frame - self.cand_t[k] <= 6 and off >= self.cand_off[k] + 4)
        self.cand_off[k] = off
        self.cand_t[k] = self.frame
        moved = 0
        if off > C.LIMB_MAX or moving or (proj.active and proj.seen and off > 20):
            if not mine and not (proj.active and proj.seen):
                self.fb_ev += 1
            proj.observe(x, self.frame, direction)
            if mine:
                self.my_pending = 0
        else:
            if not mine:
                self.op_limb_age = 0
            # A limb stays put relative to its owner; when the attack itself
            # travels (a flying body attack, a rising uppercut) the owner moves
            # with it, so carry the body along by the attack's displacement.
            if 0 < self.frame - self.limb_t[k] <= 3:
                dx = x - self.limb_x[k]
                if -C.MAX_V <= dx <= C.MAX_V:
                    moved = dx
            self.limb_x[k] = x
            self.limb_t[k] = self.frame
        return moved

    def op_fb_tti(self):
        """Frames until the opponent's projectile reaches me, or -1."""
        p = self.op_proj
        if not p.active or p.vx == 0:
            return -1
        gap = (self.me_x - p.x) * (1 if p.vx > 0 else -1)
        if gap < -24:
            return -1
        speed = p.vx if p.vx > 0 else -p.vx
        return p.delay + int(max(0.0, gap) / speed)

    def landing_gap(self):
        """Where the airborne opponent will come down, measured along the line
        from me to where they took off: positive = still in front of me,
        negative = they will have crossed over. Uses their average speed since
        take-off, which is steadier than frame-to-frame differences."""
        g0 = self.op_air_gap0
        sign = 1 if g0 >= 0 else -1
        gap = (self.op_x - self.me_x) * sign
        age = self.op_air_age
        if age < 1:
            return float(gap)
        closing = (g0 * sign - gap) / float(age)
        left = self.op_jump_cur - age
        return gap - closing * (left if left > 0 else 0)

    def op_air_left(self):
        """Frames until the airborne opponent lands (this jump's estimate)."""
        return self.op_jump_cur - self.op_air_age

    def my_fb_out(self):
        return self.my_proj.active or self.my_pending > 0

    def spawn_own(self):
        """Called on the frame my fireball's button goes down."""
        self.my_pending = C.FB_STARTUP + 6
        if not self.noisy:
            self.my_proj.spawn(self.me_x, self.facing)

    # ----------------------------------------------------------------- main
    def update(self, s):
        me, op = s.me, s.op
        if not self.init:
            if not (C.X_OK_LO <= me.x <= C.X_OK_HI and C.X_OK_LO <= op.x <= C.X_OK_HI):
                return                       # the round is still loading
            self.me_x, self.op_x = me.x, op.x
            self.pmy, self.poy = me.y, op.y
            self.pmh, self.poh = me.hp, op.hp
            self.dist = abs(op.x - me.x)
            for i in range(VHIST):
                self.xh_me[i] = me.x
                self.xh_op[i] = op.x
            self.init = True
        self.frame += 1
        self.op_limb_age += 1
        if self.my_pending > 0:
            self.my_pending -= 1

        self._positions(s)
        mx, ox = self.me_x, self.op_x
        i = self.frame % VHIST
        j = (self.frame - 4) % VHIST
        self.xh_me[i] = mx
        self.xh_op[i] = ox
        self.me_vx = (mx - self.xh_me[j]) / 4.0
        self.op_vx = (ox - self.xh_op[j]) / 4.0
        self.me_vy = me.y - self.pmy
        self.op_vy = op.y - self.poy

        if mx < ox:
            self.facing = 1
        elif mx > ox:
            self.facing = -1
        dist = ox - mx if ox >= mx else mx - ox
        self.closing = self.dist - dist              # >0 when the gap is shrinking
        self.dist = dist
        of = -self.facing

        self.me_dmg = self.pmh - me.hp if self.pmh > me.hp else 0
        self.op_dmg = self.poh - op.hp if self.poh > op.hp else 0
        self.passive = 0 if (self.me_dmg or self.op_dmg) else self.passive + 1

        # Held (a bite or choke): small damage again and again while I am lifted
        # a little off the ground. Thrown high (a piledriver): far above any jump.
        if self.me_dmg:
            if (self.me_dmg <= 8 and self.frame - self.last_hurt <= 40
                    and C.GROUND_Y - 40 < me.y < C.GROUND_Y - 6):
                self.held_until = self.frame + 30
            self.last_hurt = self.frame
        high = me.y < C.GROUND_Y - 85
        if high and not self.was_high:
            self.grabbed += 1
        self.was_high = high

        self.me_air = me.y < C.GROUND_Y - C.AIR_EPS
        op_air = op.y < C.GROUND_Y - C.AIR_EPS
        # A real jump: the jump flag comes on while no move is running, then the
        # player leaves the ground. A dragon punch raises the flag mid-move, and
        # a knockdown bounce leaves the ground without it.
        if op_air and not self.op_air:
            self.op_air_age = 0
            # A dragon punch or hurricane kick starts as a move on the ground.
            # A knockdown leaves the ground without the jump flag. Anything else
            # that takes off is a jump (a kick left over from the previous jump
            # does not count: that move started in the air).
            self.op_special_air = (op.inmove and self.op_move_ground) or not op.jump
            self.op_air_gap0 = ox - mx
            self.op_air_x0 = ox
            self.op_apex_seen = False
            self.op_jump_cur = self.op_jump_len
            if not self.op_special_air:
                self.jump_ev += 1
                self.jump_heat += 1.0
        elif op_air:
            self.op_air_age += 1
            if not self.op_apex_seen and self.op_vy > 0 and self.op_air_age >= 6:
                # past the top of the arc: a jump falls as long as it rose
                self.op_apex_seen = True
                self.op_jump_cur = 2.0 * self.op_air_age + 1
        elif self.op_air and not self.op_special_air and 20 <= self.op_air_age <= 70:
            # a clean jump just landed: remember how long and far this opponent jumps
            self.op_jump_len = 0.5 * self.op_jump_len + 0.5 * (self.op_air_age + 1)
            reach = abs(ox - self.op_air_x0)
            if reach > 30:
                self.op_jump_reach = 0.5 * self.op_jump_reach + 0.5 * reach
        self.op_air = op_air

        rising = op.inmove and not self.p_op_inmove
        if rising:
            self.op_move_ground = not self.op_air
        if op.inmove:
            self.op_move_age = 0 if rising else self.op_move_age + 1
            self.op_idle_age = 0
        else:
            self.op_idle_age += 1

        # opponent input history, relative to the way they face
        b = op.btn
        if b:
            self.btn_seen = True
        fwd, back = (RIGHT, LEFT) if of == 1 else (LEFT, RIGHT)
        code = (_D if b & DOWN else 0) | (_F if b & fwd else 0) | (_B if b & back else 0)
        self.hist[self.frame % HIST] = code
        self.op_atk_age = 0 if b & ATK else self.op_atk_age + 1
        self.op_up_age = 0 if (b & UP and not op_air) else self.op_up_age + 1
        self.op_hurt_age = 0 if self.op_dmg else self.op_hurt_age + 1
        # the jump flag comes on one frame before take-off (also while a
        # knocked-down player gets up, hence the hurt-age condition)
        self.op_ground_age = 0 if op_air else self.op_ground_age + 1
        self.op_prejump = (op.jump and not self.p_op_jumpflag and not op_air and not op.inmove
                           and self.op_hurt_age > 100 and self.op_ground_age >= 8)
        self.p_op_jumpflag = op.jump
        self.jump_heat *= 0.997
        punch_edge = (b & PUNCH) & ~self.p_op_btn

        # Inferred launch: the only source when positions are clean, an early
        # warning (before the projectile is visible) when they are not.
        if not op_air and not self.op_proj.active:
            launched = False
            if punch_edge and (self._qcf() or self._charge(code)):
                launched = True
            elif (not self.btn_seen and not self.noisy and rising
                  and self.dist > C.FB_ASSUME_DIST):
                launched = True
            if launched:
                self.op_proj.spawn(ox, of)
                self.fb_ev += 1
        p = self.op_proj
        if p.active and not p.seen:
            # an inferred projectile that never shows up where positions are
            # observable was not a projectile; one I hit out of start-up is gone
            if (self.noisy and p.delay == 0 and p.life < C.FB_LIFE - C.FB_STARTUP - 12) \
                    or (self.op_dmg and p.delay > 0):
                p.active = False

        self.op_proj.step(self.frame, mx, self.me_dmg > 0)
        self.my_proj.step(self.frame, ox, self.op_dmg > 0)

        if self.dist < 90:
            self.back_rate += 0.02 * ((1.0 if code & _B else 0.0) - self.back_rate)
        if not op_air:
            self.crouch_rate += 0.01 * ((1.0 if op.crouch else 0.0) - self.crouch_rate)
        if self.frame % 60 == 0:
            self.jump_rate = 0.7 * self.jump_rate + 0.3 * self.jump_ev
            self.fb_rate = 0.7 * self.fb_rate + 0.3 * self.fb_ev
            self.jump_ev = self.fb_ev = 0

        self.pmy, self.poy = me.y, op.y
        self.pmh, self.poh = me.hp, op.hp
        self.p_op_inmove = op.inmove
        self.p_op_btn = b

    def _qcf(self):
        """Down, then forward, ending on forward without down (a fireball
        motion). Forward-then-down-forward is a dragon punch and is excluded."""
        h, f = self.hist, self.frame
        if h[f % HIST] & _D:
            return False
        stage = 0
        last_f = -99
        for k in range(14, -1, -1):
            c = h[(f - k) % HIST]
            if stage == 0:
                if c & _D and not c & _F:
                    stage = 1
            elif c & _F:
                stage = 2
                last_f = k
        return stage == 2 and last_f <= 4

    def _charge(self, code):
        """Back held for most of the last second, then forward (Sonic Boom)."""
        if not code & _F:
            return False
        h, f, n = self.hist, self.frame, 0
        for k in range(1, 61):
            if h[(f - k) % HIST] & _B:
                n += 1
        return n >= 40
