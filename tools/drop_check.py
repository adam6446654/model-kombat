"""Run this first when the official 2026 files arrive.

    python tools/drop_check.py <folder the organisers gave you>

It reads (never runs) the official files and reports, against the 2018
starter the model was trained on:
  1. the Python API: controller.py / game_state.py / player.py / command.py /
     buttons.py - fields, ports, message handling
  2. the emulator's bot tool (if it is the same kind of EmuHawk build): the
     memory addresses and formulas behind every game-state field, from its IL
  3. whether a ROM with the same name / size is present
Then it installs the agent into the official PythonAPI folder (keeping their
sample bot.py as bot_starter_sample.py).

If everything matches, the trained model's inputs mean exactly what they meant
in training. Anything listed under DIFFERENT needs a decision before matches.
"""
import difflib
import glob
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF_API = os.path.join(os.path.dirname(ROOT), 'starter', 'PythonAPI')
REF_IL = os.path.join(ROOT, 'tools', 'ildump', 'gyroscope_2018_il.txt')
ILDUMP_DIR = os.path.join(ROOT, 'tools', 'ildump')
API_FILES = ('controller.py', 'game_state.py', 'player.py', 'command.py', 'buttons.py', 'bot.py')
ROM_SIZE_2018 = None


def find(folder, name):
    hits = glob.glob(os.path.join(folder, '**', name), recursive=True)
    return hits[0] if hits else None


def api_report(folder):
    print('== 1. Python API (2018 reference: %s)' % REF_API)
    api_dir = None
    for f in API_FILES:
        new = find(folder, f)
        ref = os.path.join(REF_API, f if f != 'bot.py' else 'bot_starter_sample.py')
        if not os.path.exists(ref):
            ref = os.path.join(REF_API, f)
        if new is None:
            print('   MISSING   %s' % f)
            continue
        api_dir = api_dir or os.path.dirname(new)
        a = open(ref, encoding='utf-8', errors='replace').read().splitlines()
        b = open(new, encoding='utf-8', errors='replace').read().splitlines()
        if a == b:
            print('   same      %s' % f)
        else:
            print('   DIFFERENT %s' % f)
            for line in list(difflib.unified_diff(a, b, 'starter-2018/' + f, 'official/' + f, lineterm='', n=1))[:40]:
                print('      ' + line)
    return api_dir


def il_report(folder):
    print('== 2. Emulator bot tool')
    exes = glob.glob(os.path.join(folder, '**', 'EmuHawk.exe'), recursive=True)
    if not exes:
        print('   no EmuHawk.exe found: the official emulator is a different program; check by hand')
        return
    dll = os.path.join(ILDUMP_DIR, 'bin', 'Release', 'net8.0', 'ildump.dll')
    if not os.path.exists(dll):
        subprocess.run(['dotnet', 'build', '-c', 'Release', '-nologo', '-v', 'q'], cwd=ILDUMP_DIR)
    for exe in exes:
        out = subprocess.run(['dotnet', dll, exe, 'gyroscope'], capture_output=True, text=True).stdout
        if 'GyroscopeBot' not in out:
            print('   %s: no Gyroscope bot tool inside; the API is something else - check by hand' % exe)
            continue
        ref = open(REF_IL).read()
        getters = ('get_p1_health', 'get_p2_health', 'get_p1_x', 'get_p2_x', 'get_p1_y', 'get_p2_y',
                   'is_p1_jumping', 'is_p2_jumping', 'is_p1_crouching', 'is_p2_crouching',
                   'is_p1_in_move', 'is_p2_in_move', 'get_p1_move', 'get_p2_move', 'get_timer',
                   'is_round_started', 'is_round_over', 'get_p1_character', 'get_p2_character',
                   'GetCurrentState', 'SendEmulatorGameStateToController', 'Update', 'StartBot')
        same = diff = 0
        for g in getters:
            if body(ref, g) == body(out, g):
                same += 1
            else:
                diff += 1
                print('   DIFFERENT %s' % g)
                for line in list(difflib.unified_diff(body(ref, g), body(out, g), lineterm='', n=0))[:20]:
                    print('      ' + line)
        print('   %s: %d of %d state getters identical to 2018' % (exe, same, same + diff))


def body(dump, name):
    m = re.search(r'---- METHOD GyroscopeBot::%s  rva=[0-9a-f]+\n(.*?)(?=\n  ---- METHOD|\n=+ TYPE|\Z)'
                  % re.escape(name), dump, re.S)
    if not m:
        return ['<missing>']
    return [re.sub(r'^\s*IL_[0-9a-f]+ ', '', l) for l in m.group(1).splitlines() if l.strip()]


def rom_report(folder):
    print('== 3. ROM')
    roms = [p for ext in ('*.smc', '*.sfc', '*.md', '*.gen', '*.bin', '*.zip')
            for p in glob.glob(os.path.join(folder, '**', ext), recursive=True)
            if 'readme' not in os.path.basename(p).lower()]
    ref = glob.glob(os.path.join(os.path.dirname(REF_API), '**', '*.smc'), recursive=True)
    ref_size = os.path.getsize(ref[0]) if ref else None
    for r in roms:
        size = os.path.getsize(r)
        print('   %s  %d bytes %s' % (os.path.basename(r), size,
                                    '(same size as 2018)' if size == ref_size else 'DIFFERENT size' if ref_size else ''))
    if not roms:
        print('   no ROM found')


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    folder = os.path.abspath(sys.argv[1])
    api_dir = api_report(folder)
    il_report(folder)
    rom_report(folder)
    if api_dir:
        print('== 4. Installing the agent into %s' % api_dir)
        subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'install.py'), api_dir])


if __name__ == '__main__':
    main()
