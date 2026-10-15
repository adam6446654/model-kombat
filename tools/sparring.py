"""Simple scripted opponents with distinct habits, used to check that no single
generic style breaks the agent. Each exposes fight(game_state, player) like a
real entry, so they also run in the emulator's two-bot mode."""
import random

from command import Command


class _Base(object):

    def __init__(self, seed=0):
        self.rng = random.Random(seed)
        self.t = 0

    def fight(self, gs, player):
        cmd = Command()
        p2 = str(player) == '2'
        me, op = (gs.player2, gs.player1) if p2 else (gs.player1, gs.player2)
        btn = cmd.player2_buttons if p2 else cmd.player_buttons
        self.t += 1
        if gs.has_round_started and not gs.is_round_over:
            facing = 1 if me.x_coord <= op.x_coord else -1
            self.act(btn, me, op, facing, abs(me.x_coord - op.x_coord))
        return cmd

    @staticmethod
    def fwd(btn, facing):
        if facing == 1:
            btn.right = True
        else:
            btn.left = True

    @staticmethod
    def back(btn, facing):
        if facing == 1:
            btn.left = True
        else:
            btn.right = True


class Idle(_Base):
    """Stands still: a calibration dummy."""

    def act(self, btn, me, op, facing, dist):
        pass


class Jumper(_Base):
    """Jumps in constantly and kicks on the way down."""

    def act(self, btn, me, op, facing, dist):
        if me.is_jumping:
            btn.R = self.t % 2 == 0
        else:
            btn.up = True
            self.fwd(btn, facing)


class Zoner(_Base):
    """Throws fireballs non-stop; sweeps if you get close."""

    def act(self, btn, me, op, facing, dist):
        if dist < 60:
            btn.down = True
            btn.R = self.t % 12 == 0
            return
        k = self.t % 60
        if k < 2:
            btn.down = True
        elif k < 4:
            btn.down = True
            self.fwd(btn, facing)
        elif k < 6:
            self.fwd(btn, facing)
            btn.Y = True


class Turtle(_Base):
    """Crouch-blocks forever and pokes when you stand next to it."""

    def act(self, btn, me, op, facing, dist):
        btn.down = True
        self.back(btn, facing)
        if dist < 55 and self.t % 40 == 0:
            btn.R = True


class Rusher(_Base):
    """Walks at you and alternates sweep and throw."""

    def act(self, btn, me, op, facing, dist):
        if dist > 50:
            self.fwd(btn, facing)
        elif self.t % 30 == 0:
            if dist < 34 and self.rng.random() < 0.5:
                self.fwd(btn, facing)
                btn.L = True
            else:
                btn.down = True
                btn.R = True
        elif self.t % 30 > 20:
            self.fwd(btn, facing)


class Masher(_Base):
    """Random inputs held for random lengths."""

    def __init__(self, seed=0):
        _Base.__init__(self, seed)
        self.held = ()
        self.left_frames = 0

    def act(self, btn, me, op, facing, dist):
        if self.left_frames <= 0:
            names = ('up', 'down', 'left', 'right', 'Y', 'B', 'X', 'A', 'L', 'R')
            self.held = tuple(n for n in names if self.rng.random() < 0.25)
            self.left_frames = self.rng.randint(1, 12)
        self.left_frames -= 1
        for n in self.held:
            setattr(btn, n, True)


class Repeater(_Base):
    """Repeats one fixed sequence over and over, like an over-fitted learned bot."""

    def act(self, btn, me, op, facing, dist):
        k = self.t % 50
        if k < 12:
            self.fwd(btn, facing)
        elif k < 14:
            btn.down = True
            btn.A = True
        elif 20 <= k < 23:
            btn.up = True
            self.fwd(btn, facing)
        elif 38 <= k < 40:
            btn.R = True


ALL = (Jumper, Zoner, Turtle, Rusher, Masher, Repeater)
