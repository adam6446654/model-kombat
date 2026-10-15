"""Scans the submission (bot.py + mk/) for anything the rules forbid in match
code: network, file I/O, process/memory access, dynamic code. Exit 0 = clean.

    python tools/check_compliance.py"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANNED = re.compile(r'\b(socket|urllib|requests|http|ctypes|mmap|subprocess|pickle|joblib|'
                    r'shutil|os\.|sys\.|open\(|eval\(|exec\(|__import__|input\()')
ID_HINTS = re.compile(r'(opponent_name|team_name|player_name|teacher|rules)', re.I)

files = [os.path.join(ROOT, 'bot.py')]
files += [os.path.join(ROOT, 'mk', f) for f in sorted(os.listdir(os.path.join(ROOT, 'mk')))
          if f.endswith('.py')]
hits = 0
for path in files:
    with open(path) as fh:
        for n, line in enumerate(fh, 1):
            code = line.split('#', 1)[0]
            if BANNED.search(code) or ID_HINTS.search(code):
                hits += 1
                print('%s:%d: %s' % (os.path.relpath(path, ROOT), n, line.rstrip()))
print('%d files scanned, %d hits' % (len(files), hits))
sys.exit(1 if hits else 0)
