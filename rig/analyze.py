"""Summarises a rig trace: clock, round-start timing, each move the P1 pad
produced (in_move window, move bytes, damage), walking and jump numbers."""
import csv, sys, glob, os
path = sys.argv[1] if len(sys.argv) > 1 else max(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'traces', '*.csv')), key=os.path.getmtime)
rows = list(csv.DictReader(open(path)))
print(os.path.basename(path), len(rows), 'rows')
BT = (('U',1),('D',2),('L',4),('R',8),('Y',16),('B',32),('X',64),('A',128),('Lb',256),('Rb',512))
def btn(m):
    m = int(m); return '+'.join(n for n, b in BT if m & b) or '-'
def mb(v):
    v = int(v); return '%d.%d.%d.%d' % (v & 255, (v >> 8) & 255, (v >> 16) & 255, (v >> 24) & 255)
rnd = rows[0]['round']
R = [r for r in rows if r['round'] == (sys.argv[2] if len(sys.argv) > 2 else rnd)]
f0 = int(R[0]['frame'])
# clock
ticks, last, lf = [], R[0]['timer'], f0
first_started = next((int(r['frame']) for r in R if r['started'] == '1'), None)
for r in R:
    if r['timer'] != last:
        ticks.append(int(r['frame']) - lf); last, lf = r['timer'], int(r['frame'])
print('frames from state load to round_started flag:', first_started - f0, ' clock tick lengths:', ticks[:14])
# first frame P1 x changes (control gained)
x0 = R[0]['p1_x']
mv = next((int(r['frame']) - f0 for r in R if r['p1_x'] != R[40]['p1_x'] and int(r['frame']) - f0 > 40), None)
print('first P1 movement at +%s frames; start x p1=%s p2=%s y=%s' % (mv, R[60]['p1_x'], R[60]['p2_x'], R[60]['p1_y']))
# event timeline
prev = None
out = 0
limit = int(sys.argv[3]) if len(sys.argv) > 3 else 140
for i, r in enumerate(R):
    key = (r['sent_btn'], r['p1_inmove'], r['p1_move'], r['p1_jump'], r['p1_crouch'], r['p2_hp'], r['p1_hp'], r['p2_inmove'], r['p2_move'], r['p2_jump'], r['p2_crouch'])
    if key != prev:
        print('+%4d t=%2x  P1 x=%3s y=%3s %s%s%s mv=%-9s sent=%-8s | P2 x=%3s y=%3s hp=%3s %s%s%s mv=%s' % (
            int(r['frame']) - f0, int(r['timer']), r['p1_x'], r['p1_y'],
            'J' if r['p1_jump'] == '1' else '.', 'C' if r['p1_crouch'] == '1' else '.', 'M' if r['p1_inmove'] == '1' else '.',
            mb(r['p1_move']), btn(r['sent_btn']), r['p2_x'], r['p2_y'], r['p2_hp'],
            'J' if r['p2_jump'] == '1' else '.', 'C' if r['p2_crouch'] == '1' else '.', 'M' if r['p2_inmove'] == '1' else '.', mb(r['p2_move'])))
        out += 1
        if out >= limit: break
    prev = key
