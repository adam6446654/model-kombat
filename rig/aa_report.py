"""For each opponent jump in a trace (agent = P1): what the agent did and who got hurt."""
import csv, glob, os, sys
pat = sys.argv[1] if len(sys.argv) > 1 else 'traces/agent_vs_sparring_Jumper_*.csv'
path = max(glob.glob(pat), key=os.path.getmtime)
R = list(csv.DictReader(open(path)))
print(os.path.basename(path))
n = dp_hit = dp_whiff = hurt = clean = 0
i = 1
while i < len(R) - 60:
    r, p = R[i], R[i - 1]
    if r['p2_jump'] == '1' and p['p2_jump'] == '0' and r['p2_inmove'] == '0' and r['round'] == p['round']:
        # jump start; watch 60 frames
        w = R[i:i + 60]
        mh0, oh0 = int(r['p1_hp']), int(r['p2_hp'])
        mh1, oh1 = int(w[-1]['p1_hp']), int(w[-1]['p2_hp'])
        mh1 = mh0 if mh1 == 255 else mh1; oh1 = oh0 if oh1 == 255 else oh1
        # did I rise (dragon punch) within the window?
        rise = next((k for k, q in enumerate(w) if int(q['p1_y']) < 180 and q['p1_inmove'] == '1'), None)
        press = next((k for k, q in enumerate(w) if int(q['sent_btn']) & 64 and int(q['sent_btn']) & 2), None)
        d0 = abs(int(p['p1_x']) - int(p['p2_x']))
        n += 1
        tag = 'DP-HIT ' if (rise is not None and oh1 < oh0 and mh1 == mh0) else 'DP-TRADE' if (rise is not None and oh1 < oh0) else 'DP-MISS' if rise is not None else 'no-dp  '
        if tag.startswith('DP-HIT'): dp_hit += 1
        if tag == 'DP-MISS': dp_whiff += 1
        if mh1 < mh0: hurt += 1
        if n <= 30:
            print('jump at d=%3d  %s press@%s rise@%s  me %d->%d  opp %d->%d' % (d0, tag, press, rise, mh0, mh1, oh0, oh1))
        i += 40
    else:
        i += 1
print('jumps %d  clean DP hits %d  DP misses %d  I got hurt %d' % (n, dp_hit, dp_whiff, hurt))
