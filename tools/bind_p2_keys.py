"""Gives player 2 keyboard keys in the starter emulator's config (the starter
ships with none, so VS Battle cannot be started by hand). The emulator must be
CLOSED: it rewrites config.ini when it exits.

    python tools/bind_p2_keys.py [path-to-starter]

Player 2 keys: Y/H/G/J = up/down/left/right, L = Start, K = Select,
V/B/M = light/medium/heavy punch, C/N/O = light/medium/heavy kick.
(Player 1 already has: arrows, Enter = Start, A/S/W = punches, Z/X/E = kicks.)"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEYS = {'Up': 'Y', 'Down': 'H', 'Left': 'G', 'Right': 'J', 'Start': 'L', 'Select': 'K',
        'Y': 'V', 'X': 'B', 'L': 'M', 'B': 'C', 'A': 'N', 'R': 'O'}


def main():
    starter = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(ROOT), 'starter')
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq EmuHawk.exe'],
                             capture_output=True, text=True).stdout
        if 'EmuHawk.exe' in out:
            sys.exit('EmuHawk is running. Close it first, then run this again.')
    except OSError:
        pass
    for build in ('single-player', 'two-players'):
        path = os.path.join(starter, build, 'config.ini')
        if not os.path.isfile(path):
            print('skipped (not found): ' + path)
            continue
        with open(path, encoding='utf-8') as fh:
            text = fh.read()
        # only the block that already binds player 1's SNES pad to the keyboard
        m = re.search(r'"SNES Controller": \{[^{}]*?"P1 Y": "A,[^{}]*?\}', text)
        if not m:
            print('skipped (SNES pad block not recognised): ' + path)
            continue
        block = m.group(0)
        new = block
        for btn, key in KEYS.items():
            new = re.sub(r'("P2 %s": )"[^"]*"' % btn, r'\1"%s"' % key, new)
        if new == block:
            print('already bound: ' + path)
            continue
        with open(path, 'w', encoding='utf-8', newline='') as fh:
            fh.write(text.replace(block, new))
        print('bound player 2 keys in ' + path)


if __name__ == '__main__':
    main()
