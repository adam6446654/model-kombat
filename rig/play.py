"""Plays rounds on the real game in the test rig and records them.

    python rig/play.py --p1 agent --p2 idle --rounds 3
    python rig/play.py --p1 calibrate --p2 idle --rounds 6 --trace
    python rig/play.py --p1 agent --p2 sparring:Jumper --rounds 20 --log

Players: agent (the learned policy), teacher (the scripted demonstrator), calibrate, idle, none (pad untouched, e.g. the
CPU in a 1-player state), or sparring:<Class>.
Each round starts from a save state (default vs_ryu_ryu). Bots see exactly
what the 2018 tool would send. --trace writes rig/traces/*.csv per frame;
--log appends the agent's tactic decisions to rig/runs/decisions.jsonl."""
import json
import os
import sys
import time

RIG = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(RIG)
for _p in (ROOT, os.path.join(ROOT, 'stubs'), os.path.join(ROOT, 'tools'), RIG):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from game_state import GameState  # noqa: E402

if '--weights' in sys.argv:
    # evaluation only: run the learned policy with another trained weights file
    import importlib.util
    _spec = importlib.util.spec_from_file_location(
        'mk.policy_weights', sys.argv[sys.argv.index('--weights') + 1])
    _mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    sys.modules['mk.policy_weights'] = _mod
from controller_safe import TRACE_HEAD, _trace_row  # noqa: E402
from rig import Rig, TRACES, dict_to_mask, state_path, to_dict  # noqa: E402


def make(spec, seed):
    if spec == 'none':
        return None
    if spec == 'agent':
        from bot import Bot
        return Bot(seed=seed)
    if spec.startswith('snap='):
        from collect import make_opp       # another trained policy, from a weights file
        return make_opp(spec, seed)
    if spec == 'teacher':
        from bot import Bot
        from teacher.rules import Policy as Teacher
        return Bot(seed=seed, policy=Teacher)
    if spec == 'calibrate':
        import calibrate_bot
        return calibrate_bot._CAL
    import sparring
    if spec == 'idle':
        return sparring.Idle()
    if spec.startswith('sparring:'):
        return getattr(sparring, spec.split(':', 1)[1])(seed=seed)
    sys.exit('unknown player: ' + spec)


def opt(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def main():
    p1_spec, p2_spec = opt('--p1', 'agent'), opt('--p2', 'idle')
    rounds = int(opt('--rounds', '1'))
    state = opt('--state', 'vs_ryu_ryu')
    max_frames = int(opt('--max-frames', '9000'))
    seed0 = int(opt('--seed', '0'))
    jitter = int(opt('--jitter', '0'))
    log = '--log' in sys.argv
    from mk import config as C
    if log:
        C.DEV_LOG = True
    for i, a in enumerate(sys.argv):
        if a == '--set':                      # e.g. --set AA_LEAD_MAX=16
            k, v = sys.argv[i + 1].split('=')
            setattr(C, k, type(getattr(C, k))(float(v)))

    tf = None
    if '--trace' in sys.argv:
        if not os.path.isdir(TRACES):
            os.makedirs(TRACES)
        tpath = os.path.join(TRACES, '%s_vs_%s_%s.csv' % (
            p1_spec.replace(':', '_'), p2_spec.replace(':', '_'), time.strftime('%Y%m%d_%H%M%S')))
        tf = open(tpath, 'w')
        tf.write('round,script,' + TRACE_HEAD)
        print('recording to ' + tpath)

    wins = {'P1': 0, 'P2': 0, 'draw': 0}
    lat = []
    fallbacks = 0
    t_start = time.perf_counter()
    frames = 0
    with Rig() as r:
        raw = r.read()
        truth = '--truth' in sys.argv
        # diagnostics only: the players' true x (0x507 / 0x707) to check the agent's filter
        raw = r.step(0, 0, ['throttle 0', 'speed 6400'] + (['watch 1287 1288 1799 1800'] if truth else []))
        tstat = {'n': 0, 'me_bad': 0, 'op_bad': 0, 'face_bad': 0}
        for n in range(rounds):
            p1, p2 = make(p1_spec, seed0 + n), make(p2_spec, seed0 + n)
            raw = r.step(0, 0, ['load ' + state_path(state)])
            raw = r.step()
            f_load = raw[0]
            jit_n = (n * 7919 + seed0 * 31) % (jitter + 1) if jitter else 0
            b1 = b2 = 0
            live = False
            d = to_dict(raw, 0, 0)
            for _ in range(max_frames):
                d = to_dict(raw, b1, b2)
                if d['round_started']:
                    live = True
                if d['round_over'] and live:
                    break
                gs = GameState(d)
                t0 = time.perf_counter()
                m1 = dict_to_mask(p1.fight(gs, '1').player_buttons.object_to_dict()) if p1 else 0
                if jitter and raw[0] - f_load < 170 + jit_n:
                    m1 = 0                    # evaluation only: vary the start so rounds differ
                t1 = time.perf_counter()
                m2 = dict_to_mask(p2.fight(gs, '2').player2_buttons.object_to_dict()) if p2 else 0
                if p1_spec in ('agent', 'teacher'):
                    lat.append(t1 - t0)
                if tf is not None:
                    sp = getattr(getattr(p1, 'policy', None), 'sp', None)
                    why = getattr(getattr(p1, 'policy', None), 'why', '')
                    tf.write('%d,%s,' % (n, sp.name if sp is not None and sp.active else why)
                             + _trace_row((t0 - t_start) * 1000.0, d, m1))
                if truth and p1_spec in ('agent', 'teacher') and d['round_started'] and len(raw) >= 24:
                    t1, t2 = raw[20] + 256 * raw[21], raw[22] + 256 * raw[23]
                    tr = p1.policy.tr
                    tstat['n'] += 1
                    tstat['me_bad'] += abs(tr.me_x - t1) > 10
                    tstat['op_bad'] += abs(tr.op_x - t2) > 10
                    tstat['face_bad'] += (t1 != t2 and tr.facing != (1 if t1 < t2 else -1))
                b1, b2 = m1, m2
                raw = r.step(m1, m2)
                frames += 1
            h1, h2 = d['p1']['health'], d['p2']['health']
            h1, h2 = (0 if h1 == 255 else h1), (0 if h2 == 255 else h2)
            res = 'P1' if h1 > h2 else 'P2' if h2 > h1 else 'draw'
            wins[res] += 1
            print('round %d: %-4s  hp %3d - %3d  clock %02x  frame %d' % (
                n + 1, res, h1, h2, d['timer'], d['frame']))
            for b in (p1, p2):
                fallbacks += getattr(b, 'fallbacks', 0)
                hook = getattr(b, 'on_round_over', None)
                if hook:
                    hook()
            if p1_spec == 'calibrate':
                import calibrate_bot
                calibrate_bot.on_round_over()
            if log and p1_spec == 'teacher':
                rdir = os.path.join(RIG, 'runs')
                if not os.path.isdir(rdir):
                    os.makedirs(rdir)
                with open(os.path.join(rdir, 'decisions.jsonl'), 'a') as fh:
                    for f, band, tac, rew in p1.policy.log:
                        if rew is not None:
                            fh.write(json.dumps({'f': f, 'b': band, 't': tac, 'r': rew}) + '\n')
            if tf is not None:
                tf.flush()
    secs = time.perf_counter() - t_start
    print('%s vs %s: P1 %d  P2 %d  draw %d   (%d frames in %.0fs = %.0f fps)' % (
        p1_spec, p2_spec, wins['P1'], wins['P2'], wins['draw'], frames, secs, frames / max(secs, 1e-9)))
    if lat:
        v = sorted(lat)
        print('agent decision time p50=%.3fms p99=%.3fms max=%.3fms  fallbacks=%d' % (
            v[len(v) // 2] * 1000, v[int(len(v) * 0.99)] * 1000, v[-1] * 1000, fallbacks))
    if '--truth' in sys.argv and tstat['n']:
        n = float(tstat['n'])
        print('position filter vs truth over %d frames: my x off by >10px %.1f%%, opponent x %.1f%%, facing wrong %.2f%%'
              % (tstat['n'], 100 * tstat['me_bad'] / n, 100 * tstat['op_bad'] / n, 100 * tstat['face_bad'] / n))
    if tf is not None:
        tf.close()


if __name__ == '__main__':
    main()
