"""Every time the agent (P1) lost health in a trace: what was happening."""
import csv, glob, os, sys
pat = sys.argv[1] if len(sys.argv) > 1 else 'traces/agent_vs_*.csv'
path = max(glob.glob(pat), key=os.path.getmtime)
rnd = sys.argv[2] if len(sys.argv) > 2 else '0'
R = [r for r in csv.DictReader(open(path)) if r['round'] == rnd]
BT = (('U',1),('D',2),('L',4),('R',8),('Y',16),('B',32),('X',64),('A',128),('Lb',256),('Rb',512))
def btn(m):
    m = int(m); return '+'.join(n for n, b in BT if m & b) or '-'
print(os.path.basename(path), 'round', rnd)
f0 = int(R[0]['frame'])
for i in range(1, len(R)):
    a, b = int(R[i-1]['p1_hp']), int(R[i]['p1_hp'])
    if b < a or (b == 255 and a != 255):
        print('--- lost %s at +%d' % (a - b if b != 255 else a, int(R[i]['frame']) - f0))
        for r in R[max(0, i-34):i+1:3]:
            print('   +%d me x=%s y=%s %s%s sent=%-16s | opp x=%s y=%s %s%s%s btn=%s' % (
                int(r['frame']) - f0, r['p1_x'], r['p1_y'], 'M' if r['p1_inmove']=='1' else '.', 'J' if r['p1_jump']=='1' else '.',
                (r.get('script') or '') + ' ' + btn(r['sent_btn']), r['p2_x'], r['p2_y'], 'J' if r['p2_jump']=='1' else '.', 'M' if r['p2_inmove']=='1' else '.',
                'C' if r['p2_crouch']=='1' else '.', btn(r['p2_btn'])))
