"""SCRIPTED TEACHER (dev only, never submitted): the hand-written decision
layer whose play is recorded to train the learned policy.

Decision layer. Order of authority, never inverted:
  1. reflexes   (anti-air, landing punish, projectile block, recovery punish, guard)
  2. clock      (protect a late life lead)
  3. neutral    (learned prior + in-match bandit over generic tactics)
Adaptation uses only statistics observed in the current match."""
import random

from mk import config as C
from mk.scripts import ScriptPlayer, HELD, MOTION, FB_AT
from mk.tracker import Tracker
from mk.actions import FROM_DEMO

from . import prior as model

NONE = ()
LO = ('D', 'B')
HI = ('B',)
MASH_A = ('F', 'LP', 'MP', 'HP', 'LK', 'MK', 'HK')
MASH_B = ('B',)

T_FB, T_FWD, T_BACK, T_GUARD, T_CRMK, T_SWEEP, T_THROW, T_JUMP = range(8)
SCRIPT_OF = ('hadouken', 'walk_fwd', 'walk_back', 'guard', 'crmk_fb', 'sweep', 'throw', 'jump_in')
AGGRESSIVE = (T_FB, T_FWD, T_CRMK, T_SWEEP, T_THROW, T_JUMP)
NT = model.NT
NB = 4
PEND = 32
REWARD_WINDOW = 75
# frames after a committed script before another may start, used only when the
# API's in_move flag has not proved usable (CAL)
COOLDOWN = {'hadouken': 46, 'dp': 44, 'sweep': 28, 'throw': 24, 'crmk_fb': 46, 'jump_in': 4}


class Policy(object):

    def __init__(self, seed=C.SEED):
        self.tr = Tracker()
        self.sp = ScriptPlayer()
        self.rng = random.Random(seed)
        self.q = [[0.0] * NT for _ in range(NB)]
        self.reflex_score = {'dp': 0.0, 'sweep': 0.0, 'hadouken': 0.0, 'fb_close': 0.0,
                             'jump_in': 0.0}
        self.feats = [0.0] * model.NF
        self.sc = [0.0] * NT
        self.p_band = [0] * PEND
        self.p_tac = [0] * PEND
        self.p_frame = [0] * PEND
        self.p_me = [0] * PEND
        self.p_op = [0] * PEND
        self.p_log = [0] * PEND
        self.log = []                     # filled only when C.DEV_LOG
        self.inmove_seen = False
        self.why = ''
        self.live = False
        self.control = False
        self.probe = 0
        self.reset_round()

    def reset_round(self):
        self.tr.reset()
        self.sp.abort()
        self.live = False
        self.control = False
        self.probe = 0
        self.opening = True
        self.fwd_age = 99
        self.stagger = 0
        self.post = 999
        self.last = ''
        self.tot_me = self.tot_op = 0
        self.head = self.tail = 0
        self.eval_kind = ''
        self.eval_t = 0
        self.eval_me = self.eval_op = 0

    # ------------------------------------------------------------------ main
    def decide(self, s):
        # Demonstration label for this frame (None = not a decision frame):
        # the action the learned policy should take in the same situation.
        self._played = False
        self.label = None
        toks, facing = self._decide(s)
        if not self._played and self.live:
            self.label = ('neutral' if toks == NONE else 'block_hi' if toks == HI
                          else 'block_lo' if toks == LO else 'mash')
        # forward held just before a fireball motion makes the game read a dragon punch
        self.fwd_age = 0 if 'F' in toks else self.fwd_age + 1
        return toks, facing

    def _decide(self, s):
        tr = self.tr
        self.why = 'idle'
        if s.over or not s.started:
            # The tool's round_started flag turns on only after the clock's
            # first tick. Before that (clock at 99, both alive) the fight may
            # already be live, so probe for control instead of standing idle.
            if s.over or s.timer != 99 or s.me.hp <= 0 or s.op.hp <= 0:
                if self.live:
                    self.reset_round()
                return NONE, tr.facing
            if not self.control:
                self.live = True
                tr.update(s)
                # hold back: blocks, and my first step backwards proves control
                self.probe = self.probe + 1 if tr.me_vx * tr.facing < 0 else 0
                self.why = 'probe'
                if self.probe < 2:
                    return HI, tr.facing
                self.control = True
                return HI, tr.facing
        self.live = True
        self.control = True
        tr.update(s)
        self.tot_me += tr.me_dmg
        self.tot_op += tr.op_dmg
        self._settle()
        f = tr.facing
        sp = self.sp
        me = s.me

        if tr.me_dmg > 0:
            sp.abort()
            self.stagger = C.STAGGER
        if tr.frame < tr.held_until:
            self.why = 'held'
            # being held: shaking the stick and hammering buttons breaks it sooner
            return (MASH_A if tr.frame & 1 else MASH_B), f

        committed = sp.active and sp.name not in HELD
        if not committed:
            self.post += 1
            if me.inmove and self.post < 20:
                self.inmove_seen = True

        reflex = self._reflex(s)
        if sp.active:
            # any reflex interrupts a walk/guard; only an anti-air interrupts a
            # special whose button has not been pressed yet
            pre = sp.name in HELD or (reflex == 'dp' and sp.name != 'dp'
                                      and sp.name in MOTION and not sp.committed())
            if reflex and pre:
                sp.abort()
            elif sp.name in MOTION and sp.facing != f and not sp.committed():
                sp.abort()
            else:
                return self._play(s)

        if self.stagger > 0:
            self.stagger -= 1
            self.why = 'stagger'
            return LO, f
        if tr.me_air:
            self.why = 'airborne'
            return HI, f

        if self.last == 'jump_in' and self.post > 5:
            # just landed from a jump-in: the low kick into fireball links if it
            # starts now (measured: 1-4 frames after touching down)
            self.last = ''
            if tr.dist <= C.POKE_RANGE and not tr.op_air:
                return self._start('land_combo', s)

        if self.inmove_seen:
            busy = self.post < 6 or (me.inmove and self.post < C.RECOVERY_CAP)
        else:
            busy = self.post < COOLDOWN.get(self.last, 0)
        if busy:
            self.why = 'busy:' + self.last
            return (HI if tr.op_air else LO), f

        if reflex:
            self.why = reflex
            if reflex in self.reflex_score:
                self._begin_eval(reflex)
            return self._start(reflex, s)
        if self.opening:
            # First free action of the round: control arrives one clock tick
            # before the round_started flag, so a fireball thrown now lands
            # before a bot that waits for the flag can answer it.
            self.opening = False
            if (not s.started and tr.dist >= C.FB_MIN_DIST and not tr.op_air
                    and self.reflex_score['hadouken'] > -0.6):
                self._begin_eval('hadouken')
                return self._start('hadouken', s)
        name = self._neutral(s)
        self.why = name
        if name == 'jump_in':
            self._begin_eval('jump_in', 90)
        elif name == 'hadouken' and tr.dist < C.FB_SAFE_DIST:
            self._begin_eval('fb_close', 60)
        return self._start(name, s)

    # --------------------------------------------------------------- reflexes
    def _reflex(self, s):
        tr = self.tr
        me, op = s.me, s.op
        if tr.me_air:
            return ''
        d = tr.dist

        if (tr.op_prejump and 40 <= d <= C.AA_INSTANT_DIST
                and self.reflex_score['dp'] > -1.2):
            return 'dp'                            # they are taking off right next to me

        if tr.op_air:
            if tr.op_special_air:
                # airborne special that missed (e.g. a dragon punch): hit the landing
                if tr.op_vy > 0 and op.y >= C.GROUND_Y - 24:
                    if d <= C.DP_RANGE and self.reflex_score['dp'] > -0.6:
                        return 'dp'
                    if d <= C.SWEEP_RANGE and self.reflex_score['sweep'] > -0.6:
                        return 'sweep'
                return 'block_lo' if d <= C.THREAT_RANGE else ''
            # Measured in the rig: a dragon punch started up to 19 air-frames into
            # a jump that will reach me wins cleanly; later than that, blocking
            # still costs nothing.
            age = tr.op_air_age
            if age < 1:
                return 'block_hi' if d <= 160 else ''
            land = tr.landing_gap()
            if land > C.AA_LAND_MAX:
                return ''                          # they come down short of me
            # Starting the motion means letting go of block for three frames.
            # That is safe unless their kick is already out and close enough to
            # arrive first; then keep blocking (it costs nothing).
            if d < C.AA_TOO_CLOSE or (op.inmove and d < C.AA_KICK_REACH):
                return 'block_hi'
            # From close range answer at once; from further out a dragon punch
            # started before air-frame 6 peaks too early and misses.
            # Timed against their landing so it fits any character's jump
            # (Ryu's: a dragon punch up to air-frame 21 of 34 wins).
            if ((d <= C.AA_INSTANT_DIST or age >= 6) and tr.op_air_left() >= C.AA_LEFT_MIN
                    and (land >= -8 or age <= C.AA_CROSS_LATEST)
                    and self.reflex_score['dp'] > -1.2):
                return 'dp'
            return 'block_hi'                      # not yet, too late, or a late cross-up

        tti = tr.op_fb_tti()
        if 0 <= tti <= C.BLOCK_TTI:
            return 'block_lo'

        # They are on the ground holding Up inside jump-in range: a jump is
        # coming as soon as they can move. Commit to nothing; be ready.
        if tr.op_up_age <= 2 and 40 <= d <= C.FB_SAFE_DIST + 10 and not op.inmove:
            return 'block_hi'

        # Someone walking at me is holding forward, so they are not blocking:
        # a sweep from its full reach knocks them down before they arrive.
        # Against someone who has already grabbed me, do it whenever they are near.
        grappler = tr.grabbed > 0
        if not op.inmove and C.THROW_RANGE < d <= C.SWEEP_RANGE - 2:
            if ((-tr.op_vx * tr.facing >= C.KEEPOUT_SPEED or grappler)
                    and self.reflex_score['sweep'] > -0.6):
                return 'sweep'
        if grappler and not op.inmove and d <= C.DP_RANGE and self.reflex_score['dp'] > -0.6:
            return 'dp'                            # blocking does not stop a grab; this does

        if op.inmove:
            age = tr.op_atk_age if tr.btn_seen else tr.op_move_age
            if age <= C.ATTACK_MAX_AGE:
                # Up close a dragon punch goes through whatever they started
                # (it cannot be hit on the way up) and does the most damage.
                if d <= C.DP_RANGE and self.reflex_score['dp'] > -0.6:
                    return 'dp'
                if (tr.op_move_age >= C.PUNISH_AGE and d <= C.SWEEP_RANGE
                        and self.reflex_score['sweep'] > -0.6):
                    return 'sweep'
                if d <= C.THREAT_RANGE:
                    return 'block_lo'
        return ''

    def _begin_eval(self, kind, frames=50):
        self.eval_kind = kind
        self.eval_t = frames
        self.eval_me = self.tot_me
        self.eval_op = self.tot_op

    def _settle(self):
        """Score reflex attempts and finish reward windows for neutral tactics."""
        rs = self.reflex_score
        for k in rs:
            rs[k] *= 0.999                 # old verdicts fade, so options get retried
        if self.eval_kind:
            self.eval_t -= 1
            if self.eval_t <= 0:
                r = _clip(((self.tot_op - self.eval_op) - (self.tot_me - self.eval_me))
                          / C.REWARD_SCALE)
                rs[self.eval_kind] += 0.4 * (r - rs[self.eval_kind])
                self.eval_kind = ''
        frame = self.tr.frame
        while self.head != self.tail:
            i = self.head
            if frame - self.p_frame[i] < REWARD_WINDOW:
                break
            r = _clip(((self.tot_op - self.p_op[i]) - (self.tot_me - self.p_me[i]))
                      / C.REWARD_SCALE)
            row = self.q[self.p_band[i]]
            t = self.p_tac[i]
            row[t] += C.ALPHA * (r - row[t])
            if C.DEV_LOG:
                self.log[self.p_log[i]][3] = r
            self.head = (i + 1) % PEND

    # ---------------------------------------------------------------- neutral
    def _neutral(self, s):
        tr = self.tr
        me, op = s.me, s.op
        d = tr.dist
        f = tr.facing
        band = 0 if d > C.FAR_DIST else 1 if d > C.POKE_RANGE else 2 if d > C.THROW_RANGE else 3
        my_corner = (tr.me_x <= C.CORNER_L) if f == 1 else (tr.me_x >= C.CORNER_R)
        op_corner = (tr.op_x >= C.CORNER_R) if f == 1 else (tr.op_x <= C.CORNER_L)
        tti = tr.op_fb_tti()

        ft = self.feats
        ft[0] = d / 300.0
        ft[1] = me.hp / float(C.HEALTH_MAX)
        ft[2] = op.hp / float(C.HEALTH_MAX)
        ft[3] = ft[1] - ft[2]
        ft[4] = s.timer / 99.0
        ft[5] = 1.0 if my_corner else 0.0
        ft[6] = 1.0 if op_corner else 0.0
        ft[7] = min(1.0, tr.jump_rate)
        ft[8] = min(1.0, tr.fb_rate)
        ft[9] = tr.back_rate
        ft[10] = min(1.0, tr.passive / 600.0)
        ft[11] = 1.0 if tr.op_proj.active else 0.0
        pri = model.prior(ft)

        jumpy = tr.jump_heat > C.JUMPY
        blocker = op.crouch or tr.back_rate > 0.5
        fb_ok = (not tr.my_fb_out() and self.fwd_age >= C.DP_GUARD
                 and (not tr.op_air or d > 200)
                 and (tti < 0 or tti > 20)
                 and d >= (max(C.FB_SAFE_DIST, tr.op_jump_reach + 57)
                           if (jumpy or self.reflex_score['fb_close'] < -0.3)
                           else C.FB_MIN_DIST))
        leading = me.hp > op.hp
        turtle = s.timer <= C.TURTLE_TIME and leading
        hurry = tr.passive > C.STALL_FRAMES or (s.timer <= 25 and not leading)

        if (jumpy and not hurry and not turtle
                and C.THROW_RANGE < d < max(C.FB_SAFE_DIST, tr.op_jump_reach + 57)):
            # Against someone who keeps jumping, the middle distance is where a
            # whiffed poke or fireball gets punished. Give ground, stay able to
            # block, and let the anti-air do the damage.
            return 'walk_back'

        sc = self.sc
        q = self.q[band]
        best = -1
        total = 0.0
        for t in range(NT):
            ok = False
            if tr.op_air and t not in (T_FB, T_FWD, T_BACK, T_GUARD):
                sc[t] = 0.0                # nothing that commits while they are in the air
                continue
            if t == T_FB:
                ok = band <= 1 and fb_ok
            elif t == T_FWD:
                # Walking forward gives up the fireball range for nothing, so do
                # it only with a reason: they are very far, the fight has
                # stalled, I want jump-in range on a crouch-blocker, or I am
                # walking up to throw someone who has not attacked for 2 seconds.
                if band <= 1:
                    ok = not turtle and (d > 170 or hurry
                                         or (tr.crouch_rate > 0.4 and d > C.JUMP_IN_MAX))
                else:
                    ok = band == 2 and not turtle and blocker and tr.op_idle_age > 120
            elif t == T_BACK:
                ok = band >= 1 and not my_corner
            elif t == T_GUARD:
                ok = True
            elif t == T_CRMK:
                ok = band >= 2 and not turtle and self.fwd_age >= C.DP_GUARD
            elif t == T_SWEEP:
                ok = band >= 2 and d <= C.SWEEP_RANGE and not turtle and not op.crouch
            elif t == T_THROW:
                ok = band == 3 and not tr.op_air
            elif t == T_JUMP:
                ok = (band == 1 and C.JUMP_IN_MIN <= d <= C.JUMP_IN_MAX and not turtle
                      and not jumpy and not op.inmove and tti < 0
                      and self.reflex_score['jump_in'] > -0.3)
            if not ok:
                sc[t] = 0.0
                continue
            v = pri[t] + q[t]
            if hurry:
                v += C.STALL_BONUS if t in AGGRESSIVE else -C.STALL_BONUS
            if t == T_BACK and band == 1 and d < C.FB_MIN_DIST:
                v += 0.6                   # too close to throw fireballs: step out
            if t == T_THROW:
                v += 0.8 * tr.back_rate + (1.0 if op.crouch else 0.0)
            elif t == T_JUMP:
                v += 1.5 * tr.crouch_rate + 0.5 * tr.back_rate   # a jump kick beats a crouch-block
            if op.hp <= 6 and (t == T_FB or t == T_CRMK):
                v += 1.0                   # chip damage finishes the round
            w = _exp(v / C.TEMP)
            sc[t] = w
            total += w
        pick = self.rng.random() * total
        for t in range(NT):
            if sc[t] > 0.0:
                best = t
                pick -= sc[t]
                if pick <= 0.0:
                    break
        if best < 0:
            best = T_GUARD

        i = self.tail
        nxt = (i + 1) % PEND
        if nxt != self.head:
            self.p_band[i] = band
            self.p_tac[i] = best
            self.p_frame[i] = tr.frame
            self.p_me[i] = self.tot_me
            self.p_op[i] = self.tot_op
            if C.DEV_LOG:
                self.p_log[i] = len(self.log)
                self.log.append([list(ft), band, best, None])
            self.tail = nxt
        return SCRIPT_OF[best]

    # ---------------------------------------------------------------- scripts
    def _start(self, name, s):
        self.sp.start(name, self.tr.facing)
        return self._play(s)

    def _play(self, s):
        sp = self.sp
        name = sp.name
        idx = sp.idx
        self._played = True
        if name in HELD or idx == 0:
            self.label = FROM_DEMO.get(name)
        toks = sp.next()
        if name in HELD:
            return toks, self.tr.facing
        if idx == FB_AT.get(name, -1) and not self.tr.my_fb_out():
            self.tr.spawn_own()
        if not sp.active:
            self.post = 0
            self.last = name
        return toks, sp.facing


def _clip(r):
    return -2.0 if r < -2.0 else 2.0 if r > 2.0 else r


def _exp(x):
    # bounded exp: avoids OverflowError whatever the learned values become
    if x > 20.0:
        x = 20.0
    elif x < -20.0:
        x = -20.0
    return 2.718281828459045 ** x
