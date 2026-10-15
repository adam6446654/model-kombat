"""A crude stand-in fighting game that speaks the starter API's JSON shape.

It is NOT Street Fighter: numbers are invented. Its job is to exercise the
agent end to end (both sides, full rounds, thousands of frames) so crashes,
side-flip bugs, latency and determinism can be checked without the emulator.
Win rates here say nothing about the real game."""
import math

G = 192
KEYS = ('Up', 'Down', 'Right', 'Left', 'Select', 'Start', 'Y', 'B', 'X', 'A', 'L', 'R')
PUNCH = ('Y', 'X', 'L')
KICK = ('B', 'A', 'R')


class Fighter(object):

    def __init__(self, x):
        self.x = x
        self.y = G
        self.hp = 176
        self.state = 'idle'
        self.t = 0
        self.vx = 0
        self.crouch = False
        self.back = False
        self.air_atk = False
        self.hit_done = False
        self.hist = []
        self.prev = dict((k, False) for k in KEYS)
        self.btn = dict(self.prev)

    def invincible(self):
        return self.state == 'dp' and self.t < 15

    def in_move(self):
        return self.state in ('atk', 'sweep', 'fb', 'dp') or (self.state == 'jump' and self.air_atk)


class MockSim(object):

    def __init__(self, intro=100):
        self.intro = intro
        self.reset()

    def reset(self):
        self.f = [Fighter(150), Fighter(290)]
        self.proj = [None, None]
        self.frame = 0
        self.over = False
        self.winner = 0

    def started(self):
        return self.frame >= self.intro

    def state(self):
        secs = max(0, 99 - max(0, self.frame - self.intro) // 60)
        bcd = ((secs // 10) << 4) | (secs % 10)          # the real tool sends a BCD byte
        dead = self.f[0].hp <= 0 or self.f[1].hp <= 0
        d = {'timer': bcd, 'frame': self.frame,
             'result': 'P1' if self.f[1].hp <= 0 else 'P2' if self.f[0].hp <= 0 else 'NOT_OVER',
             'round_started': 0 < bcd <= 0x98,           # true only after the first clock tick
             'round_over': dead or bcd == 0}
        # Like the real tool: while a projectile is out, on most frames the P1 x
        # field shows the projectile and the P2 x field shows its target (+-3).
        xs = [int(self.f[0].x), int(self.f[1].x)]
        if self.frame % 3:
            for i in (0, 1):
                if self.proj[i] is not None:
                    px, v = int(self.proj[i][0]), int(self.f[1 - i].x)
                    xs = [px, v + (3 if v >= px else -3)]
                    break
        for i, k in ((0, 'p1'), (1, 'p2')):
            f = self.f[i]
            d[k] = {'character': 0, 'health': 255 if f.hp <= 0 else f.hp, 'x': xs[i], 'y': int(f.y),
                    'jumping': f.state == 'jump', 'crouching': f.crouch,
                    'buttons': dict(f.btn), 'in_move': f.in_move(),
                    'move': 1 if f.in_move() else 0}
        return d

    def step(self, b1, b2):
        if self.over:
            return
        self.frame += 1
        if not self.started():
            return
        a, b = self.f
        face = (1, -1) if a.x <= b.x else (-1, 1)
        for i, btn in ((0, b1), (1, b2)):
            self._act(i, btn, face[i])
        for i in (0, 1):
            self._projectile(i)
        for f in self.f:
            f.x = min(370, max(60, f.x))
        if a.hp <= 0 or b.hp <= 0 or self.frame - self.intro >= 99 * 60:
            self.over = True
            self.winner = 1 if a.hp > b.hp else 2 if b.hp > a.hp else 0

    # ------------------------------------------------------------------
    def _hit(self, att, vic, dmg, low=False, high=False, chip=0, stun=18):
        if vic.invincible() or vic.state == 'hit':
            return
        grounded = vic.y >= G - 2
        blocking = vic.state == 'idle' and vic.back and grounded
        if blocking and low and not vic.crouch:
            blocking = False
        if blocking and high and vic.crouch:
            blocking = False
        if blocking:
            vic.hp -= chip
            return
        vic.hp -= dmg
        vic.state = 'hit'
        vic.t = stun
        vic.y = G
        vic.air_atk = False

    def _act(self, i, btn, facing):
        f = self.f[i]
        o = self.f[1 - i]
        f.btn = dict((k, bool(btn.get(k, False))) for k in KEYS)
        fwd = f.btn['Right'] if facing == 1 else f.btn['Left']
        back = f.btn['Left'] if facing == 1 else f.btn['Right']
        down, up = f.btn['Down'], f.btn['Up']
        pe = [k for k in PUNCH if f.btn[k] and not f.prev[k]]
        ke = [k for k in KICK if f.btn[k] and not f.prev[k]]
        f.prev = dict(f.btn)
        f.hist.append((down, fwd, back))
        if len(f.hist) > 16:
            f.hist.pop(0)
        dist = abs(o.x - f.x)
        f.back = back
        st = f.state

        if st == 'hit':
            f.t -= 1
            if f.t <= 0:
                f.state = 'idle'
        elif st == 'idle':
            f.crouch = down
            if pe:
                m = self._motion(f.hist)
                if m == 'dp':
                    f.state, f.t, f.hit_done = 'dp', 0, False
                elif m == 'fb' and self.proj[i] is None:
                    f.state, f.t = 'fb', 0
                    f.vx = facing
                elif ((fwd or back) and pe[0] in ('X', 'L') and dist < 34
                      and o.y >= G - 2 and not o.invincible() and o.state != 'hit'):
                    o.hp -= 28
                    o.state, o.t = 'hit', 50
                    f.state, f.t, f.hit_done = 'atk', 6, True
                else:
                    f.state, f.t, f.hit_done = 'atk', 0, False
            elif ke:
                if down and ke[0] == 'R':
                    f.state, f.t, f.hit_done = 'sweep', 0, False
                else:
                    f.state, f.t, f.hit_done = 'atk', 0, False
            elif up:
                f.state, f.t, f.air_atk, f.hit_done = 'jump', 0, False, False
                f.vx = 3 * facing if fwd else -3 * facing if back else 0
            elif not down:
                if fwd and dist > 24:
                    f.x += 3 * facing
                elif back:
                    f.x -= 2 * facing
        elif st in ('atk', 'sweep'):
            f.t += 1
            sweep = st == 'sweep'
            if f.t == 5 and not f.hit_done and o.y >= G - 2 and dist < (72 if sweep else 60):
                self._hit(f, o, 22 if sweep else 12, low=sweep, stun=50 if sweep else 18)
            if f.t >= (30 if sweep else 16):
                f.state = 'idle'
        elif st == 'fb':
            f.t += 1
            if f.t == 11:
                self.proj[i] = [f.x + 30 * f.vx, 4 * f.vx]
            if f.t >= 51:
                f.state = 'idle'
        elif st == 'dp':
            f.t += 1
            f.y = G - 60 * math.sin(math.pi * min(f.t, 40) / 40.0)
            if 4 <= f.t <= 14 and not f.hit_done and dist < 58:
                f.hit_done = True
                self._hit(f, o, 32, chip=4, stun=50)
            if f.t >= 46:
                f.state, f.y = 'idle', G
        elif st == 'jump':
            f.t += 1
            f.x += f.vx
            f.y = G - 200.0 * (f.t / 42.0) * (1 - f.t / 42.0)
            if pe or ke:
                f.air_atk = True
            if f.t >= 24 and f.air_atk and not f.hit_done and dist < 45:
                f.hit_done = True
                self._hit(f, o, 16, high=True)
            if f.t >= 42:
                f.state, f.y, f.air_atk = 'idle', G, False

    def _motion(self, h):
        if len(h) < 3:
            return ''
        d, fw, _ = h[-1]
        stage, pre_f = 0, False
        for (dd, ff, _b) in h[-14:-1]:
            if stage == 0:
                if ff and not dd:
                    pre_f = True
                if dd and not ff:
                    stage = 1
            elif ff:
                stage = 2
        if d and fw and pre_f and stage >= 1:
            return 'dp'
        if fw and not d and stage == 2:
            return 'fb'
        return ''

    def _projectile(self, i):
        p = self.proj[i]
        if p is None:
            return
        o = self.f[1 - i]
        p[0] += p[1]
        if abs(p[0] - o.x) < 12 and o.y > G - 20:
            self._hit(self.f[i], o, 14, chip=3)
            self.proj[i] = None
        elif p[0] < 40 or p[0] > 400:
            self.proj[i] = None
