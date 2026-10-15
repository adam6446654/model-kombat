> **Cloud continuation:** start with [CLOUD.md](CLOUD.md) and [CLOUD_TASK.md](CLOUD_TASK.md). The archive below contains older design notes; the current submission is the trained neural policy described in STATE.md.

# Model Kombat agent

Street Fighter II agent for NaSCon'26 Model Kombat. Built against the NaSCon'18
"GameBot Competition" starter API (BizHawk + SNES Street Fighter II Turbo +
Python socket bridge), which is the predicted 2026 stack. **Nothing here has run
against the real emulator yet**; everything is verified only in a stand-in
simulator (`tests/mocksim.py`) whose numbers are invented.

## What is submitted

`bot.py` plus the `mk/` folder. Standard library only, no network, no file I/O.

| File | Job |
|---|---|
| `bot.py` | Entry point: `Bot()` initialises, `fight(game_state, player)` returns a `Command`. Catches every exception and crouch-blocks instead. |
| `mk/adapter.py` | The only code that reads the organisers' game-state objects. Bad or missing fields become safe defaults. |
| `mk/tracker.py` | Works out what the API does not give: velocities, facing, move timing, both players' fireballs (simulated from launch), opponent habit statistics. |
| `mk/scripts.py` | Frame-by-frame inputs for fireball, dragon punch, throw, sweep, low kick into fireball, jump-in. |
| `mk/policy.py` | Reflexes (anti-air, punish, block), clock rules, then neutral tactics chosen by a learned prior plus an in-match bandit. |
| `mk/model.py`, `mk/weights.py` | Tiny neural network for the tactic prior. Untrained until `tools/train_prior.py` is run on real match logs. |
| `mk/config.py` | Every tunable number. Lines marked CAL are guesses until calibrated. |

## Test rig: the real game, unattended

`rig/` holds the official BizHawk 2.11.1 build and a Lua bridge that reads the same memory
values as the 2018 tool, so bots see the same game state. Practice only; nothing in `rig/` is
submitted, and match code never reads memory.

```
python rig/play.py --p1 agent --p2 sparring:Jumper --rounds 5 --trace
python rig/matrix.py 3           # agent vs every sparring opponent, 3 rounds each
python rig/aa_lab.py             # anti-air timing table
python rig/input_lab.py          # input speed and fireball / dragon punch overlap
python rig/aa_report.py          # how each jump in the newest trace was handled
python rig/hurt_report.py        # what was happening each time the agent got hit
```

The emulator window opens on the desktop while a run is in progress. `STATE.md` lists what the
rig has established and what is still unmeasured.

## Check it without the emulator

```
python tests/run_all.py          # gates: inputs, garbage states, determinism, soak, latency
python tests/run_all.py 1200     # longer soak
python tests/test_tools.py       # calibration, logging -> training, controller
python tests/test_starter.py     # the installed agent under the starter's own controller
python tools/check_compliance.py # scans the submission for banned calls
```

## First run on the real emulator (2018 starter, to practise before the drop)

1. Download the starter: `git clone https://github.com/gbardis/gamebot-competition starter`
   (currently at `C:\Users\adams\starter`; `install.py` looks in `./starter`, then `../starter`).
2. `python tools/install.py` copies the agent, the dev tools and `run_*.bat` launchers into
   `starter/PythonAPI` (the starter's sample bot is kept as `bot_starter_sample.py`). Run it
   again after every change to the agent.
3. Start EmuHawk from the starter's `single-player` or `two-players` folder, load the ROM,
   VS Battle, pick Ryu. If EmuHawk reports missing DLLs, install the official BizHawk
   prerequisites package (TASEmulators/BizHawk-Prereqs on GitHub).
4. Double-click `starter/PythonAPI/run_p1.bat`, then click the Gyroscope Bot icon in the
   emulator's Tool Box. For a sparring match also run one of the `run_p2_*.bat` files.

## Checklist when the official files arrive

In this order; each answer changes something specific.

1. **Does the agent connect and move?** If the API differs, only `mk/adapter.py` should need changing.
2. **Does the emulator wait for the reply?** Add `time.sleep(0.03)` in `fight()` once. If the game
   slows down it is lock-step and late replies cannot lose frames. Remove the sleep.
3. **Are the opponent's buttons filled in?** Run two bots and print `tracker.btn_seen`. If false,
   fireball prediction falls back to "far-away move = projectile" (`FB_ASSUME_DIST`).
4. **Is `in_move` usable?** After a round check `policy.inmove_seen`. If false the `COOLDOWN`
   table in `mk/policy.py` is the only recovery timing and must be calibrated.
5. **Calibrate:** `python controller_safe.py 1 --bot calibrate_bot` against an idle player 2, once
   close and once far. Put the measured numbers into `mk/config.py` (ground y, jump length,
   startup and recovery frames, ranges, fireball speed = distance difference / hit-time difference).
6. **Specials 100/100** as player 1 and as player 2, on both sides of the screen.
7. **Settings:** turbo speed, handicap stars, timer, max health (176 expected), who picks characters.
8. **Train the prior (optional):** play logged matches with `--bot bot_dev` against
   `tools/sparring.py` opponents and the CPU, then
   `python tools/train_prior.py --in starter/PythonAPI/runs/decisions.jsonl`. It refuses to
   write weights that do not beat the hand-set prior on held-out data.
9. **Re-run all gates on the exact files being submitted**, then freeze.

## Questions for the organisers

- Is a hybrid agent (scripted reflexes + learned tactic selection) eligible?
- May we replace or harden the provided controller, or must we use it unchanged?
- Is loading a weights file at start-up allowed? (Not needed here: weights are Python literals.)
- Who selects characters, and is the same character on both sides allowed?
