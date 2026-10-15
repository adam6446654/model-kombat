"""Hardened controller for practice, calibration and (only if the organisers
allow replacing theirs) matches. Same protocol as the 2018 starter controller:
this process listens on 127.0.0.1:9999 (player 1) or :10000 (player 2), the
emulator's Gyroscope Bot tool connects, sends one JSON game state per frame and
waits for one JSON command back.

Differences from the starter controller:
  - reads until a whole JSON object has arrived (the starter does one recv(4096))
  - an exception in the bot or a bad packet sends a neutral command; it never exits
  - keeps serving round after round instead of quitting when a round ends
  - prints per-round speed: emulator frames per second, time spent in the bot,
    time spent waiting for the emulator
  - --trace   writes every frame (raw state + buttons sent) to traces/*.csv
  - --state X at connect and after every round, tells the emulator to load save
              state X (a .State file, a folder holding some, or "auto" for the
              newest one under ../single-player or ../two-players). Player 1 only:
              the emulator ignores a reset from player 2.

    python controller_safe.py 1                         # match agent as player 1
    python controller_safe.py 1 --trace --state auto    # endless rounds, recorded
    python controller_safe.py 2 --bot sparring:Jumper   # a sparring opponent
    python controller_safe.py 1 --bot calibrate_bot --trace
"""
import glob
import importlib
import json
import os
import socket
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.dirname(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from command import Command  # noqa: E402
from game_state import GameState  # noqa: E402

PORTS = {'1': 9999, '2': 10000}
BTN_BITS = (('Up', 1), ('Down', 2), ('Left', 4), ('Right', 8), ('Y', 16), ('B', 32),
            ('X', 64), ('A', 128), ('L', 256), ('R', 512), ('Start', 1024), ('Select', 2048))
TRACE_HEAD = ('ms,frame,timer,started,over,result,'
              'p1_char,p1_hp,p1_x,p1_y,p1_jump,p1_crouch,p1_inmove,p1_move,p1_btn,'
              'p2_char,p2_hp,p2_x,p2_y,p2_jump,p2_crouch,p2_inmove,p2_move,p2_btn,'
              'sent_btn,height_delta,width_delta\n')


def _bits(d):
    v = 0
    try:
        for k, b in BTN_BITS:
            if d.get(k) is True:
                v |= b
    except Exception:
        pass
    return v


def _trace_row(t_ms, obj, sent):
    out = [str(int(t_ms)), str(obj.get('frame', '')), str(obj.get('timer', '')),
           str(int(bool(obj.get('round_started')))), str(int(bool(obj.get('round_over')))),
           str(obj.get('result', ''))]
    for k in ('p1', 'p2'):
        p = obj.get(k) or {}
        out += [str(p.get('character', '')), str(p.get('health', '')), str(p.get('x', '')),
                str(p.get('y', '')), str(int(bool(p.get('jumping')))),
                str(int(bool(p.get('crouching')))), str(int(bool(p.get('in_move')))),
                str(p.get('move', '')), str(_bits(p.get('buttons') or {}))]
    out += [str(sent), str(obj.get('height_delta', '')), str(obj.get('width_delta', ''))]
    return ','.join(out) + '\n'


def _find_state(spec):
    """Resolve --state to a .State file path, or '' if there is none."""
    if not spec:
        return ''
    if spec == 'auto':
        root = os.path.dirname(HERE)
        cands = []
        for build in ('single-player', 'two-players'):
            cands += glob.glob(os.path.join(root, build, '**', '*.State'), recursive=True)
    elif os.path.isdir(spec):
        cands = glob.glob(os.path.join(spec, '**', '*.State'), recursive=True)
    else:
        return os.path.abspath(spec) if os.path.isfile(spec) else ''
    return os.path.abspath(max(cands, key=os.path.getmtime)) if cands else ''


def serve(player, bot, bot_name, trace, state_spec, port=0):
    port = port or PORTS[player]
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        srv.bind(('127.0.0.1', port))
    except OSError as e:
        sys.exit('port %d is busy (%s): is another controller for player %s still running?'
                 % (port, e, player))
    srv.listen(5)
    dec = json.JSONDecoder()
    mine = 'p1' if player == '1' else 'p2'
    while True:
        print('waiting for the emulator on port %d ...' % port)
        conn, _ = srv.accept()
        conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        print('Connected to game!')
        tf = None
        if trace:
            tdir = os.path.join(HERE, 'traces')
            if not os.path.isdir(tdir):
                os.makedirs(tdir)
            tpath = os.path.join(tdir, '%s_p%s_%s.csv' % (
                bot_name.replace(':', '_'), player, time.strftime('%Y%m%d_%H%M%S')))
            tf = open(tpath, 'w')
            tf.write(TRACE_HEAD)
            print('recording to ' + tpath)
        want_reset = bool(state_spec) and player == '1'
        buf = ''
        st = _Stats()
        was_over = False
        t_conn = time.perf_counter()
        try:
            while True:
                data = conn.recv(65536)
                if not data:
                    break
                t_in = time.perf_counter()
                buf += data.decode('utf-8', 'replace')
                while buf:
                    buf = buf.lstrip()
                    try:
                        obj, end = dec.raw_decode(buf)
                    except ValueError:
                        if len(buf) > 1 << 20:
                            buf = ''          # unparseable flood: drop it
                        break
                    buf = buf[end:]
                    over = False
                    try:
                        gs = GameState(obj)
                        over = bool(gs.is_round_over)
                        cmd = bot.fight(gs, player)
                    except Exception as e:
                        print('bot error (neutral command sent): %r' % (e,))
                        cmd = Command()
                    if want_reset:
                        path = _find_state(state_spec)
                        if path:
                            cmd = Command()
                            cmd.type = 'reset'
                            cmd.save_game_path = path
                            print('loading state ' + os.path.basename(path))
                        else:
                            print('no save state found for --state %s; continuing without' % state_spec)
                            state_spec = ''
                        want_reset = False
                    out = cmd.object_to_dict()
                    payload = json.dumps(out).encode()
                    t_out = time.perf_counter()
                    conn.sendall(payload)
                    st.add(t_in, t_out, obj if isinstance(obj, dict) else {})
                    if tf is not None and isinstance(obj, dict):
                        tf.write(_trace_row((t_in - t_conn) * 1000.0, obj, _bits(out.get(mine, {}))))
                    if over and not was_over:
                        st.report()
                        st = _Stats()
                        _round_over(bot)
                        if tf is not None:
                            tf.flush()
                        want_reset = bool(state_spec) and player == '1'
                    was_over = over
        except (socket.error, OSError) as e:
            print('connection closed: %r' % (e,))
        finally:
            if st.n:
                st.report()
            if tf is not None:
                tf.close()
            try:
                conn.close()
            except Exception:
                pass


class _Stats(object):

    def __init__(self):
        self.n = 0
        self.bot = []
        self.wait = []
        self.t_first = self.t_last_out = 0.0
        self.f_first = self.f_last = None
        self.skips = 0

    def add(self, t_in, t_out, obj):
        if self.n == 0:
            self.t_first = t_in
        else:
            self.wait.append(t_in - self.t_last_out)
        self.bot.append(t_out - t_in)
        self.t_last_out = t_out
        f = obj.get('frame')
        if isinstance(f, int):
            if self.f_first is None:
                self.f_first = f
            elif f - self.f_last != 1:
                self.skips += 1
            self.f_last = f
        self.n += 1

    def report(self):
        if self.n < 2:
            return
        secs = max(1e-9, self.t_last_out - self.t_first)
        b, w = sorted(self.bot), sorted(self.wait)
        frames = (self.f_last - self.f_first) if self.f_first is not None else self.n
        print('round: %d states in %.1fs = %.1f per second (emulator frames %d, frame gaps %d)' % (
            self.n, secs, self.n / secs, frames, self.skips))
        print('  bot time      p50=%.3fms p99=%.3fms max=%.3fms' % (
            b[len(b) // 2] * 1000, b[int(len(b) * 0.99)] * 1000, b[-1] * 1000))
        print('  emulator time p50=%.3fms p99=%.3fms max=%.3fms' % (
            w[len(w) // 2] * 1000, w[int(len(w) * 0.99)] * 1000, w[-1] * 1000))


def _round_over(bot):
    hook = getattr(bot, 'on_round_over', None)
    if hook:
        try:
            hook()
        except Exception as e:
            print('on_round_over failed: %r' % (e,))


def _arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else ''


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] not in PORTS:
        sys.exit('usage: python controller_safe.py 1|2 [--bot module[:Class]] [--trace] '
                 '[--state X] [--port N]')
    name = _arg('--bot') or 'bot'
    if ':' in name:                       # module:Class, e.g. sparring:Jumper
        mod, cls = name.split(':', 1)
        the_bot = getattr(importlib.import_module(mod), cls)()
    else:
        the_bot = importlib.import_module(name)
    serve(sys.argv[1], the_bot, name, '--trace' in sys.argv, _arg('--state'),
          int(_arg('--port') or 0))      # --port is for tests; the emulator uses 9999 / 10000
