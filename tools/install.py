"""Copies the agent and dev tools into the starter's PythonAPI folder.

    python tools/install.py                      # uses ./starter or ../starter
    python tools/install.py D:/path/to/PythonAPI

Only copies files from this project. The starter's own sample bot.py is kept
as bot_starter_sample.py. Safe to run again after every change to the agent."""
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEEDED = ('command.py', 'buttons.py', 'game_state.py', 'player.py')
TOOLS = ('controller_safe.py', 'calibrate_bot.py', 'bot_dev.py', 'sparring.py')
RUN = 'python controller_safe.py '
LAUNCHERS = {
    # player 1: the match agent, every frame recorded to traces/
    'run_p1.bat': '1 --trace',
    # same, but reloads the newest save state at connect and after every round
    'run_p1_loop.bat': '1 --trace --state auto',
    'run_p1_calibrate.bat': '1 --bot calibrate_bot --trace',
    'run_p1_logging_loop.bat': '1 --bot bot_dev --trace --state auto',
    # player 2 (two-players build only): the agent, or a sparring opponent
    'run_p2.bat': '2 --trace',
    'run_p2_idle.bat': '2 --bot sparring:Idle',
    'run_p2_jumper.bat': '2 --bot sparring:Jumper',
    'run_p2_zoner.bat': '2 --bot sparring:Zoner',
    'run_p2_turtle.bat': '2 --bot sparring:Turtle',
    'run_p2_rusher.bat': '2 --bot sparring:Rusher',
    'run_p2_masher.bat': '2 --bot sparring:Masher',
    'run_p2_repeater.bat': '2 --bot sparring:Repeater',
}
OLD_LAUNCHERS = ('run_p1_logging.bat',)


def main():
    if len(sys.argv) > 1:
        dest = sys.argv[1]
    else:                                 # ./starter or a sibling ../starter
        dest = os.path.join(ROOT, 'starter', 'PythonAPI')
        if not os.path.isdir(dest):
            dest = os.path.join(os.path.dirname(ROOT), 'starter', 'PythonAPI')
    dest = os.path.abspath(dest)
    if not os.path.isdir(dest):
        sys.exit('not found: %s. Download the starter first (see README.md).' % dest)
    missing = [f for f in NEEDED if not os.path.isfile(os.path.join(dest, f))]
    if missing:
        sys.exit('%s does not look like the starter PythonAPI folder (missing %s)'
                 % (dest, ', '.join(missing)))

    sample = os.path.join(dest, 'bot.py')
    keep = os.path.join(dest, 'bot_starter_sample.py')
    if os.path.isfile(sample) and not os.path.isfile(keep):
        with open(sample) as fh:
            if 'mk.policy' not in fh.read():
                shutil.copy2(sample, keep)
                print('kept the starter sample as bot_starter_sample.py')

    shutil.copy2(os.path.join(ROOT, 'bot.py'), sample)
    mk = os.path.join(dest, 'mk')
    if os.path.isdir(mk):
        shutil.rmtree(mk)
    shutil.copytree(os.path.join(ROOT, 'mk'), mk, ignore=shutil.ignore_patterns('__pycache__'))
    for f in TOOLS:
        shutil.copy2(os.path.join(ROOT, 'tools', f), os.path.join(dest, f))
    for name in OLD_LAUNCHERS:
        if os.path.isfile(os.path.join(dest, name)):
            os.remove(os.path.join(dest, name))
    for name, args in LAUNCHERS.items():
        with open(os.path.join(dest, name), 'w', newline='') as fh:
            fh.write(RUN + args + chr(13) + chr(10) + 'pause' + chr(13) + chr(10))
    print('installed into ' + dest)
    print('next: get the game to the fight, then double-click run_p1.bat '
          'and click the Gyroscope Bot icon in the Tool Box')


if __name__ == '__main__':
    main()
