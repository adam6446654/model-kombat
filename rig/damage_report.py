"""Where does the agent (P1) lose health, and where does it deal it?
Classifies every health change in the matching traces by what the agent was
doing (its last script) and whether the opponent was in the air.

    python rig/damage_report.py ["traces/agent_vs_none_2026*.csv"] [newest N files]
"""
import collections
import csv
import glob
import os
import sys

RIG = os.path.dirname(os.path.abspath(__file__))
pat = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RIG, 'traces', 'agent_vs_none_*.csv')
n_files = int(sys.argv[2]) if len(sys.argv) > 2 else 12
files = sorted(glob.glob(pat), key=os.path.getmtime)[-n_files:]
COMMIT = ('hadouken', 'sweep', 'crmk_fb', 'dp', 'jump_in', 'land_combo', 'throw')

taken = collections.Counter()
taken_n = collections.Counter()
dealt = collections.Counter()
rounds = 0
for path in files:
    rows = list(csv.DictReader(open(path)))
    for rnd in sorted(set(r['round'] for r in rows)):
        R = [r for r in rows if r['round'] == rnd]
        rounds += 1
        last_commit = ''
        last_commit_i = -999
        for i in range(1, len(R)):
            s = R[i].get('script', '')
            if s in COMMIT and s != R[i - 1].get('script', ''):
                last_commit, last_commit_i = s, i
            a, b = int(R[i - 1]['p1_hp']), int(R[i]['p1_hp'])
            if b != 255 and a != 255 and b < a:
                r0 = R[max(0, i - 6)]
                mine_busy = r0['p1_inmove'] == '1'
                if int(r0['p1_y']) < 150 and not mine_busy:
                    what = 'in the air (thrown/juggled)'
                elif mine_busy and i - last_commit_i < 80:
                    what = 'during my ' + last_commit
                elif r0.get('script') in ('guard', 'block_lo', 'block_hi', 'walk_back'):
                    what = 'while blocking/backing (%s)' % r0.get('script')
                elif r0.get('script') == 'walk_fwd':
                    what = 'walking forward'
                elif not r0.get('script'):
                    what = 'no script (stagger/busy/held)'
                else:
                    what = 'during ' + r0.get('script')
                opp = 'opp airborne' if int(r0['p2_y']) < 180 else 'opp grounded'
                key = '%-40s %s' % (what, opp)
                taken[key] += a - b
                taken_n[key] += 1
            a, b = int(R[i - 1]['p2_hp']), int(R[i]['p2_hp'])
            if b != 255 and a != 255 and b < a:
                dealt[last_commit if i - last_commit_i < 90 else 'other'] += a - b
print('%d files, %d rounds' % (len(files), rounds))
print('DAMAGE TAKEN (total, hits):')
for k, v in taken.most_common():
    print('  %4d  %3d  %s' % (v, taken_n[k], k))
print('DAMAGE DEALT by the last committed move:')
for k, v in dealt.most_common():
    print('  %4d  %s' % (v, k))
