"""Checks the dev tools end to end in the mock simulator:
calibration, decision logging -> training, and the hardened controller over a
real local socket (with split and merged packets).

    python tests/test_tools.py"""
import json
import os
import socket
import subprocess
import sys
import tempfile
import time

import harness  # noqa: F401
from harness import ROOT, run_round
from game_state import GameState
from mocksim import MockSim
from command import Command

FAILS = []


def check(name, ok, detail=''):
    print('%-4s %s %s' % ('PASS' if ok else 'FAIL', name, detail))
    if not ok:
        FAILS.append(name)


class Idle(object):
    def fight(self, gs, player):
        return Command()


def test_calibration():
    import calibrate_bot
    cal = calibrate_bot.Calibrator()
    sim = MockSim(intro=5)
    for _ in range(12000):
        gs = GameState(sim.state())
        c = cal.fight(gs, '1')
        if sim.over:
            sim.reset()                    # the list of moves must survive a round change
            continue
        sim.step(c.player_buttons.object_to_dict(), Command().player_buttons.object_to_dict())
        sim.f[1].hp = 176
        if cal.written:
            break
    by = {}
    for r in cal.results:
        by.setdefault(r['name'], r)
    jump = by.get('jump_up', {})
    fb = by.get('hadouken', {})
    check('calibration measures a jump', jump.get('air_on', -1) >= 0 and jump.get('air_off', -1) > 30
          and jump.get('min_y', 999) < 160, str({k: jump.get(k) for k in ('air_on', 'air_off', 'min_y')}))
    check('calibration sees the fireball move', fb.get('inmove_on', -1) >= 0
          and fb.get('inmove_off', -1) > fb.get('inmove_on', 0), str({k: fb.get(k) for k in ('inmove_on', 'inmove_off')}))
    check('calibration covers every experiment across rounds',
          len(cal.results) == len(calibrate_bot.ORDER) and cal.written,
          '%d/%d, clock ticks %s' % (len(cal.results), len(calibrate_bot.ORDER), cal.ticks[:3]))
    out = os.path.join(ROOT, 'tools', 'calibration.json')
    if os.path.isfile(out):
        os.remove(out)


def test_log_and_train():
    from mk import config as C
    import sparring
    from bot import Bot
    C.DEV_LOG = True
    tmp = tempfile.mkdtemp()
    log = os.path.join(tmp, 'decisions.jsonl')
    out = os.path.join(tmp, 'weights_test.py')
    n = 0
    try:
        with open(log, 'w') as fh:
            for seed in range(30):
                for cls in sparring.ALL:
                    b = Bot(seed=seed)
                    run_round(b, cls(seed=seed))
                    for f, band, tac, rew in b.policy.log:
                        if rew is not None:
                            fh.write(json.dumps({'f': f, 'b': band, 't': tac, 'r': rew}) + '\n')
                            n += 1
    finally:
        C.DEV_LOG = False
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'train_prior.py'),
                        '--in', log, '--out', out, '--force'], capture_output=True, text=True)
    ok = r.returncode == 0 and os.path.isfile(out)
    shapes = ''
    if ok:
        ns = {}
        exec(open(out).read(), ns)
        shapes = '%dx%d -> %dx%d' % (len(ns['W1']), len(ns['W1'][0]), len(ns['W2']), len(ns['W2'][0]))
        ok = len(ns['W1'][0]) == 12 and len(ns['W2']) == 8
    check('logging -> training -> weights file', ok,
          '%d rows, %s %s' % (n, shapes, r.stdout.strip().splitlines()[-2:] if r.stdout else r.stderr[-300:]))


def test_controller():
    env = dict(os.environ)
    env['PYTHONPATH'] = os.path.join(ROOT, 'stubs')
    tmp = tempfile.mkdtemp()
    state_file = os.path.join(tmp, 'Round1.State')
    open(state_file, 'w').close()
    tdir = os.path.join(ROOT, 'tools', 'traces')
    before = set(os.listdir(tdir)) if os.path.isdir(tdir) else set()
    proc = subprocess.Popen([sys.executable, os.path.join(ROOT, 'tools', 'controller_safe.py'), '1',
                             '--trace', '--state', tmp, '--port', '19999'],
                            env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    sent = got = 0
    first = None
    try:
        sock = None
        for _ in range(100):
            try:
                sock = socket.create_connection(('127.0.0.1', 19999), timeout=2)
                break
            except OSError:
                time.sleep(0.1)
        sim = MockSim(intro=3)
        dec = json.JSONDecoder()
        buf = ''
        sock.settimeout(5)

        def read_replies(want):
            nonlocal buf, got
            last = None
            while want > 0:
                while True:
                    buf = buf.lstrip()
                    try:
                        last, end = dec.raw_decode(buf)
                        buf = buf[end:]
                        got += 1
                        want -= 1
                        break
                    except ValueError:
                        buf += sock.recv(65536).decode()
            return last

        for i in range(600):
            payload = json.dumps(sim.state()).encode()
            if i % 50 == 10:                       # packet split in two
                sock.sendall(payload[:37])
                time.sleep(0.01)
                sock.sendall(payload[37:])
                sent += 1
                rep = read_replies(1)
            elif i % 50 == 20:                     # two states merged into one packet
                sock.sendall(payload + payload)
                sent += 2
                rep = read_replies(2)
            elif i % 50 == 30:                     # a state the bot cannot parse
                sock.sendall(b'{"nonsense": 1}')
                sent += 1
                rep = read_replies(1)
            else:
                sock.sendall(payload)
                sent += 1
                rep = read_replies(1)
            if first is None:
                first = rep
            sim.step(rep['p1'], Command().player_buttons.object_to_dict())
        sock.close()
    finally:
        time.sleep(0.2)
        alive = proc.poll() is None
        proc.kill()
    check('controller: one reply per state, survives bad packets', sent == got and alive,
          'sent=%d replies=%d still_running=%s' % (sent, got, alive))
    check('controller: --state sends a reset with the save-state path first',
          first is not None and first.get('type') == 'reset'
          and os.path.normcase(first.get('savegamepath', '')) == os.path.normcase(state_file),
          str({k: first.get(k) for k in ('type', 'savegamepath')} if first else None)[-90:])
    new = sorted(set(os.listdir(tdir)) - before) if os.path.isdir(tdir) else []
    rows = 0
    for f in new:
        with open(os.path.join(tdir, f)) as fh:
            rows += sum(1 for _ in fh) - 1
        os.remove(os.path.join(tdir, f))
    check('controller: --trace records every state', len(new) == 1 and rows == sent,
          '%d file(s), %d rows for %d states' % (len(new), rows, sent))


if __name__ == '__main__':
    test_calibration()
    test_log_and_train()
    test_controller()
    print('\n%s' % ('ALL TOOL CHECKS PASSED' if not FAILS else 'FAILED: ' + ', '.join(FAILS)))
    sys.exit(1 if FAILS else 0)
