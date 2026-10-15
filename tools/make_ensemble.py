"""Writes an ensemble weights file from several trained weights files.

    python tools/make_ensemble.py <out.py> <weights.py> <weights.py> [...]
"""
import sys

members = []
for path in sys.argv[2:]:
    ns = {}
    exec(open(path).read(), ns)
    members.append({'MEAN': ns['MEAN'], 'SCALE': ns['SCALE'], 'LAYERS': ns['LAYERS']})
with open(sys.argv[1], 'w') as fh:
    fh.write('# Ensemble written by tools/make_ensemble.py from: %s\n' % ', '.join(sys.argv[2:]))
    fh.write('MEAN = []\nSCALE = []\nLAYERS = []\n')
    fh.write('ENSEMBLE = %r\n' % members)
print('wrote %s (%d members)' % (sys.argv[1], len(members)))
