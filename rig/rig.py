"""Test rig: drives the official BizHawk emulator through rig/bridge.lua and
presents the game to bots exactly as the 2018 Gyroscope Bot tool does (same
RAM values, same derived flags, same dict shape). PRACTICE TOOL ONLY.

    from rig import Rig
    with Rig() as r:
        raw = r.read()
        raw = r.step(p1_mask, p2_mask, ['shot C:/x.png'])
"""
import os
import shutil
import socket
import subprocess
import sys
import time

RIG = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(RIG)
EMU_DIR = os.path.join(RIG, 'BizHawk')
EMU = os.environ.get('MK_EMUHAWK') or (
    os.path.join(EMU_DIR, 'EmuHawk.exe') if os.name == 'nt' else os.path.join(EMU_DIR, 'EmuHawkMono.sh'))
BRIDGE = os.path.join(RIG, 'bridge.lua')
CONFIG_TEMPLATE = os.path.join(RIG, 'bizhawk_config.ini')   # tested settings (software drawing)
STATES = os.path.join(RIG, 'states')
SHOTS = os.path.join(RIG, 'shots')
TRACES = os.path.join(RIG, 'traces')
ROM_CANDIDATES = tuple(p for p in (os.environ.get('MK_ROM'),) if p) + (
    os.path.join(os.path.dirname(ROOT), 'starter', 'single-player', 'Street Fighter II Turbo (U).smc'),
    os.path.join(ROOT, 'starter', 'single-player', 'Street Fighter II Turbo (U).smc'),
)

BITS = (('Up', 1), ('Down', 2), ('Left', 4), ('Right', 8), ('Y', 16), ('B', 32), ('X', 64),
        ('A', 128), ('L', 256), ('R', 512), ('Start', 1024), ('Select', 2048))
BIT = dict(BITS)


def mask_of(names):
    """'Down+Y' or ['Down', 'Y'] -> pad mask."""
    if isinstance(names, str):
        names = [n for n in names.split('+') if n]
    return sum(BIT[n] for n in names)


def mask_to_dict(mask):
    return dict((k, bool(mask & b)) for k, b in BITS)


def dict_to_mask(d):
    return sum(b for k, b in BITS if d.get(k) is True)


def path(p):
    """Lua-friendly absolute path."""
    return os.path.abspath(p).replace('\\', '/')


def state_path(name):
    return path(os.path.join(STATES, name + '.State'))


def to_dict(raw, b1=0, b2=0):
    """Raw bridge values -> the dict the 2018 tool would have sent as JSON.
    Derived flags follow that tool's code exactly."""
    def player(o, b):
        ch, hp, x, y, j, c, im, mv = raw[o:o + 8]
        return {'character': ch, 'health': hp, 'x': x, 'y': y, 'jumping': j == 1,
                'crouching': c == 1, 'buttons': mask_to_dict(b), 'in_move': im != 0,
                'move': mv if im != 0 else 0}
    p1, p2 = player(2, b1), player(10, b2)
    timer = raw[1]
    h1, h2 = p1['health'], p2['health']
    return {'p1': p1, 'p2': p2, 'timer': timer, 'frame': raw[0],
            'result': 'P2' if h1 == 255 else 'P1' if h2 == 255 else 'NOT_OVER',
            'round_started': 0 < timer <= 152,
            'round_over': h1 == 255 or h2 == 255 or timer <= 0,
            'height_delta': raw[18], 'width_delta': raw[19]}


class Rig(object):

    def __init__(self, rom=None, timeout=40.0):
        self.rom = rom or next((p for p in ROM_CANDIDATES if os.path.isfile(p)), None)
        if not self.rom:
            sys.exit('ROM not found; looked in: %s' % (ROM_CANDIDATES,))
        self.timeout = timeout
        self.proc = None
        self.sock = None
        self.buf = b''
        # software drawing (machines without Direct3D) is slow: draw every 4th frame only
        try:
            soft = '"DispMethod": 1' in open(CONFIG_TEMPLATE).read()
        except OSError:
            soft = False
        self.first_cmds = ['skip 4'] if soft else []

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *a):
        self.close()

    def start(self):
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.bind(('127.0.0.1', 0))
        srv.listen(1)
        port = srv.getsockname()[1]
        # Each emulator gets its own settings file: several instances sharing one
        # config.ini corrupt it when they save on exit.
        self.cfg = None
        if os.path.exists(CONFIG_TEMPLATE):
            cfg_dir = os.path.join(EMU_DIR, 'cfg')
            os.makedirs(cfg_dir, exist_ok=True)
            self.cfg = os.path.join(cfg_dir, 'config_%d_%d.ini' % (os.getpid(), port))
            shutil.copy(CONFIG_TEMPLATE, self.cfg)
        cmd = [EMU, '--lua=' + BRIDGE, '--socket_ip=127.0.0.1', '--socket_port=%d' % port]
        if self.cfg:
            cmd.append('--config=' + self.cfg)
        cmd.append(self.rom)
        if EMU.endswith('.sh'):
            # Linux build (untested here): needs mono; without a display, run under Xvfb
            cmd = ['bash'] + cmd
            if not os.environ.get('DISPLAY'):
                cmd = ['xvfb-run', '-a'] + cmd
        self.proc = subprocess.Popen(cmd, cwd=EMU_DIR)
        srv.settimeout(120)
        try:
            self.sock, _ = srv.accept()
        except socket.timeout:
            self.proc.kill()
            raise RuntimeError('the emulator never connected (did the Lua bridge start?)')
        finally:
            srv.close()
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock.settimeout(self.timeout)

    def _recv(self):
        while b' ' not in self.buf:
            d = self.sock.recv(65536)
            if not d:
                raise RuntimeError('emulator closed the connection')
            self.buf += d
        head, rest = self.buf.split(b' ', 1)
        n = int(head)
        while len(rest) < n:
            d = self.sock.recv(65536)
            if not d:
                raise RuntimeError('emulator closed the connection')
            rest += d
        self.buf = rest[n:]
        return rest[:n].decode()

    def _send(self, s):
        b = s.encode()
        self.sock.sendall(str(len(b)).encode() + b' ' + b)

    def read(self):
        return [int(v) for v in self._recv().split(',')]

    def reply(self, m1=0, m2=0, cmds=()):
        if self.first_cmds:
            cmds = list(cmds) + self.first_cmds
            self.first_cmds = []
        self._send('%d %d' % (m1, m2) + ''.join('|' + c for c in cmds))

    def step(self, m1=0, m2=0, cmds=()):
        self.reply(m1, m2, cmds)
        return self.read()

    def close(self):
        try:
            if self.sock:
                try:
                    self.reply(0, 0, ['quit'])
                except Exception:
                    pass
                self.sock.close()
        finally:
            if self.proc:
                try:
                    self.proc.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    self.proc.kill()
            if getattr(self, 'cfg', None):
                try:
                    os.remove(self.cfg)
                except OSError:
                    pass
