"""Runs the installed agent inside the real starter PythonAPI folder, under the
starter's ORIGINAL controller.py and under controller_safe.py, as player 1 and
player 2. The emulator is replaced by a socket client fed from the mock sim.

    python tests/test_starter.py [path-to-PythonAPI]"""
import json
import os
import socket
import subprocess
import sys
import time

import harness  # noqa: F401
from harness import ROOT
from mocksim import MockSim

API = os.path.abspath(sys.argv[1] if len(sys.argv) > 1
                      else os.path.join(os.path.dirname(ROOT), 'starter', 'PythonAPI'))
KEYS = {'p1', 'p2', 'type', 'player_count', 'savegamepath'}
EMPTY = dict((k, False) for k in ('Up', 'Down', 'Right', 'Left', 'Select', 'Start',
                                  'Y', 'B', 'X', 'A', 'L', 'R'))
FAILS = []


def port_free(port):
    s = socket.socket()
    try:
        s.bind(('127.0.0.1', port))
        return True
    except OSError:
        return False
    finally:
        s.close()


def run(controller, player):
    name = os.path.basename(controller)
    port = 9999 if player == '1' else 10000
    args = [sys.executable, controller, player]
    if name == 'controller_safe.py':
        port += 10000                        # own port: never touches a live session
        args += ['--port', str(port)]
    elif not port_free(port):
        print('SKIP %-18s P%s  port %d is in use by a live controller' % (name, player, port))
        return
    proc = subprocess.Popen(args, cwd=API,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    sent = got = pressed = 0
    bad_shape = 0
    sock = None
    try:
        for _ in range(100):
            try:
                sock = socket.create_connection(('127.0.0.1', port), timeout=2)
                break
            except OSError:
                time.sleep(0.1)
        sock.settimeout(5)
        sim = MockSim(intro=20)
        dec = json.JSONDecoder()
        buf = ''
        for _ in range(7000):
            st = sim.state()
            sock.sendall(json.dumps(st).encode())
            sent += 1
            while True:
                try:
                    rep, end = dec.raw_decode(buf.lstrip())
                    buf = buf.lstrip()[end:]
                    break
                except ValueError:
                    buf += sock.recv(65536).decode()
            got += 1
            if set(rep) != KEYS or rep['type'] != 'buttons':
                bad_shape += 1
            mine = rep['p1'] if player == '1' else rep['p2']
            other = rep['p2'] if player == '1' else rep['p1']
            pressed += 1 if any(mine.values()) else 0
            if any(other.values()):
                bad_shape += 1               # must never press the other pad
            if st['round_over']:
                break
            if player == '1':
                sim.step(mine, EMPTY)
            else:
                sim.step(EMPTY, mine)
        winner = sim.winner
    finally:
        if sock:
            sock.close()
        try:
            code = proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            code = 'still running'
            proc.kill()
    out = proc.stdout.read()[-300:].strip().replace('\n', ' | ')
    ok = sent == got and bad_shape == 0 and pressed > 100 and winner == int(player)
    if name == 'controller.py':
        ok = ok and code == 0                # the starter controller exits cleanly at round end
    print('%-4s %-18s P%s  states=%d replies=%d frames_with_input=%d winner=P%s exit=%s' % (
        'PASS' if ok else 'FAIL', name, player, sent, got, pressed, winner, code))
    if not ok:
        FAILS.append((name, player))
        print('     output: ' + out)


if __name__ == '__main__':
    print('starter API folder: ' + API)
    for ctl in ('controller.py', 'controller_safe.py'):
        for p in ('1', '2'):
            run(os.path.join(API, ctl), p)
    print('\n%s' % ('ALL STARTER CHECKS PASSED' if not FAILS else 'FAILED: %s' % FAILS))
    sys.exit(1 if FAILS else 0)
