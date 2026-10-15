# Handoff prompt (paste everything below into the other AI, with the zip attached)

---

You are continuing a machine-learning training job for a university AI competition (NaSCon'26
"Model Kombat", FAST-NUCES Islamabad): autonomous Street Fighter II agents fight each other in a
bracket. **Rule-based agents are banned; the agent must be a trained model.** Another assistant
(Claude) built everything in the attached zip and will do the final model selection and deployment.
**Your job is only the compute-heavy part: keep reinforcement-learning training running, evaluate the
snapshots, and hand back the results.** Do not redesign anything.

## What is in the zip

- `bot.py` + `mk/`: the submitted agent. A neural-network policy (`mk/net.py`, weights in
  `mk/policy_weights.py`) reads 50 game-state features (`mk/features.py`) and picks one of 16
  actions (`mk/actions.py`). Pure Python, ~1-3 ms per decision.
- `rig/`: a test rig that plays the real SNES game in the official BizHawk 2.11.1 emulator through a
  Lua bridge (`rig/bridge.lua`, `rig/rig.py`). `rig/states/` holds save states for every fight start
  (`vs_ryu_ryu` = Ryu mirror; `cpu_c0..11` = all 12 CPU characters at maximum difficulty;
  `cpu4_c0..11` = default difficulty).
- `tools/ppo.py` + `rig/rollout.py`: league PPO. Each iteration, several emulators play rounds
  against a league (scripted teacher, earlier snapshots, the deployed model, CPU characters at both
  difficulties, sparring bots) on both sides; then a PPO update. It writes snapshots every 10
  iterations to `rig/models/ppo2_itNNN.py`, logs to `rig/models/ppo_log.txt`, and is resumable
  from `rig/models/ppo2_state.npz` (currently at iteration 117).
- Exploiter training (`--target-tag`): a second network trained only to beat the newest snapshots
  of the main run, while the main run trains against the exploiter's snapshots
  (`--league-tags`). This hardens the main agent against learned opponents it has never seen -
  the tournament field is other students' trained models.
- Prioritised opponents: the trainer keeps a win-rate table per opponent
  (`rig/models/<tag>_opponents.json`) and, within each kind of opponent, picks the ones it loses
  to most. Every 10 iterations it logs its five hardest opponents.
- `rig/report.py`: the evaluation that ranks candidates (league + hardest CPU + default CPU).
- `teacher/`: a scripted demonstrator used only to generate training data and as a fixed
  opponent. It is NOT part of the submission.
- `STATE.md`: full project notes. `README.md`: how the pieces fit.

## Machine requirements

- **Windows 10/11 x64 is strongly preferred** (everything was tested there). The emulator opens
  visible windows; that is normal. A desktop session is needed (a cloud Windows VM over RDP works).
- Python 3.10+ (tested 3.12) with `numpy`. Git. About 2 GB free disk. 8+ CPU cores (each worker
  runs one emulator; use workers = cores / 2).
- Linux may work but is UNTESTED: `tools/setup_rig.py` downloads the Linux build, which needs
  `mono-complete`, and `xvfb` if there is no display (`rig/rig.py` uses `xvfb-run` automatically
  when `DISPLAY` is unset). If the emulator will not start on Linux within ~30 minutes of trying,
  stop and tell the user a Windows machine is needed.

## Setup (do these in order)

1. Unzip to a folder, e.g. `C:\work\model-kombat`.
2. Next to it (same parent folder), clone the competition's public 2018 starter, which contains the
   ROM the rig needs: `git clone https://github.com/gbardis/gamebot-competition starter`
   (so the ROM is at `C:\work\starter\single-player\Street Fighter II Turbo (U).smc`).
   Alternatively set the environment variable `MK_ROM` to that file.
3. `pip install numpy`. On a fresh Windows machine also install the emulator's prerequisites
   (official installer: https://github.com/TASEmulators/BizHawk-Prereqs/releases , latest
   `bizhawk_prereqs_*.exe`; it adds the Visual C++ runtimes).
4. `python tools/setup_rig.py` (downloads BizHawk 2.11.1 from its official GitHub release, checks
   SHA-256, unpacks to `rig/BizHawk`, then plays one smoke-test round; expect a line like
   `round 1: P1 hp ...` and `agent vs idle: P1 1 ...`).
5. `python tests/run_all.py` must end with `ALL GATES PASSED`.
6. If the smoke test hangs, shows an error box, or the emulator window stays black (common on cloud
   VMs without a GPU): close it, open `rig/bizhawk_config.ini`, change `"DispMethod": 2` to
   `"DispMethod": 1` (software drawing; the rig then draws every 4th frame automatically), and run
   step 4 again. Expect roughly 100-170 emulated frames per second per emulator either way.
7. Check what the iteration time is after the first few PPO iterations (Task A); report it.

## How many processes to run

Count your CPU cores. Each worker runs one emulator. Use about half the cores in total:

| cores | Task A main | Task B exploiter | Task B2 second exploiter | Task B3 hedge |
|---|---|---|---|---|
| 8 | 4 | - | - | - |
| 12 | 4 | 2 | - | - |
| 16 | 4 | 2 | 2 | - |
| 24 | 6 | 3 | 3 | - |
| 32+ | 7 | 3 | 3 | 3 |

## Task A: main training run (always)

Resume the existing run (no `--fresh`, so it continues from iteration 115):

    python tools/ppo.py --tag ppo2 --temp 0.4 --eps 0.02 --lr 2e-4 --workers 6 --iters 5000 --league-tags expl,expl2

Set `--workers` from the table above. (`--league-tags expl` makes it train against the
exploiters' snapshots once they exist; it is harmless before that.)

- Run every long job so it survives your session closing: on Windows start it hidden and detached,
  e.g. in PowerShell:

      $s = New-CimInstance -ClassName Win32_ProcessStartup -ClientOnly -Property @{ShowWindow=[uint16]0}
      Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine='cmd /c "cd /d C:\work\model-kombat && python tools\ppo.py --tag ppo2 --temp 0.4 --eps 0.02 --lr 2e-4 --workers 6 --iters 5000 --league-tags expl,expl2 >> rig\models\ppo2_stdout.txt 2>&1"'; ProcessStartupInformation=$s}

  On Linux: `nohup python tools/ppo.py ... >> rig/models/ppo2_stdout.txt 2>&1 &`
- **Never close the emulator windows** while it runs. An occasional `worker failed` line in
  `rig/models/ppo_log.txt` is fine; if every iteration fails, investigate.
- Healthy log lines look like (each line starts with the run's tag):
  `ppo2 it 120  steps 26000  won 7/12  return/round +1.2  kl 0.0010  80s  cpu 3/5 snap 1/3 teacher 2/4`
- If the process dies, start it again with the same command; it resumes from the last iteration.
- If training goes bad (the log shows `nan`, or `return/round` stays below -2 for 20+ iterations
  in a row while win counts collapse), stop it and start a fresh run from the last good snapshot:
  `python tools/ppo.py --init rig/models/ppo2_itNNN.py --tag ppo4 --seed 4 --temp 0.4 --eps 0.02 --lr 1e-4 --workers 6 --iters 5000 --league-tags expl,expl2 --fresh`
  and say so in `SUMMARY.md`.

## Task B: exploiter run (if you have 12+ cores; start it right after Task A)

    python tools/ppo.py --init rig/models/w_dg2_64.py --tag expl --target-tag ppo2 --seed 5 --temp 0.4 --eps 0.02 --lr 2e-4 --bc 0.1 --workers 3 --iters 5000 --fresh

Start it the same hidden/detached way, writing to `rig\models\expl_stdout.txt`. It plays the two
newest `ppo2` snapshots ~75% of the time and saves `rig/models/expl_itNNN.py` every 10
iterations, which Task A then trains against. Both runs append to `rig/models/ppo_log.txt`
(lines start with `ppo2` or `expl`). It is normal for the exploiter's win rate to start low.

## Task B2 (16+ cores): second exploiter, from a different starting model

The first exploiter starts from a relative of the main agent and may share its blind spots. This
one starts from the plain imitation model and explores more, so it finds different weaknesses:

    python tools/ppo.py --init rig/models/w_a05.py --tag expl2 --target-tag ppo2 --seed 7 --temp 0.6 --eps 0.05 --lr 2e-4 --bc 0.05 --workers 2 --iters 5000 --fresh

Write its output to `rig\models\expl2_stdout.txt`.

## Task B3 (32+ cores): hedge run

Later `ppo2` snapshots have shown a tendency to win Ryu mirrors but lose more to other characters.
A second main run from the best-balanced snapshot, with a stronger pull toward the
demonstrations, hedges against that:

    python tools/ppo.py --init rig/models/ppo2_it020.py --tag ppo3 --seed 3 --temp 0.4 --eps 0.02 --lr 2e-4 --bc 0.4 --workers 3 --iters 5000 --league-tags expl,expl2 --fresh

## Task C: evaluate every ~3 hours (or every ~100 iterations)

Do not run evaluation on the same cores as a full PPO run if it makes PPO crawl; pause PPO if
needed (it resumes). Then:

    python rig/report.py models/ppo2_it020.py models/ppo2_it060.py models/w_dg2_64.py models/ppo2_itAAA.py models/ppo2_itBBB.py models/ppo2_itCCC.py --par 4

where AAA, BBB, CCC are the three newest snapshots; also add the two best-ranked models from your
previous report, the newest `expl_it*.py` and `expl2_it*.py` (so the main candidates are tested against the
exploiters), and the newest `ppo3_it*.py` if Task B3 runs. Pause the training runs while the report
runs if the machine has fewer than 16 cores (they resume from their saved state). With 6 candidates it takes about
1 hour (about 1.5-2 hours with `--cpu-rounds 3`). For the interim and final packages add `--cpu-rounds 3` (less noise, about 1.5x longer). Note in `SUMMARY.md` if newer snapshots rise in the league but fall against the hardest CPU (that is over-specialising to the Ryu mirror). After each run, rename `rig/models/report.md` to
`rig/models/report_<YYYYMMDD_HHMM>.md` so earlier reports are kept.

## Rules (important)

- **Do not modify** `bot.py`, anything in `mk/`, `rig/bridge.lua`, the save states, or the action /
  feature definitions. The weights you produce must stay compatible with the agent code.
- Do not add any hand-written decision logic anywhere. Do not overwrite `mk/policy_weights.py`
  (Claude chooses what is deployed).
- Do not delete existing models, data or logs.
- Only fix what is needed to make things run on your machine (paths, missing packages); write every
  change you made into `SUMMARY.md`.
- Do not publish the code, the ROM or the results anywhere.

## Schedule and what to return

Keep training running the whole time; do not stop it for the interim package.

1. **Interim results: 2026-10-16 10:00 Pakistan time (UTC+5).** Run Task C, then give the user
   `model-kombat-results-<YYYYMMDD_HHMM>.zip` (contents below). Training keeps going.
2. **Final cut-off: 2026-10-17 09:00 Pakistan time**, or earlier if the user says so (for example if
   the organisers set an earlier submission deadline). Run Task C one last time, stop training,
   and give the user the final results zip.
3. If the user sends new instructions in between (the official competition files arrive around
   2026-10-16 15:30 and may require changes), follow those.

Each results zip contains:

- `rig/models/` in full: every `ppo*_itNNN.py`, `expl_itNNN.py` and `expl2_itNNN.py` snapshot,
  every `*_state.npz`, every `*_opponents.json`, `ppo_log.txt`, every `*_stdout.txt`, every
  `report_*.md`
- `SUMMARY.md` written by you: machine used (cores, OS), start/stop times, iterations reached per
  run, average seconds per iteration, any failures and fixes, the latest report table, the three
  snapshots that ranked highest, how the main candidates did against the newest exploiters, and
  the latest "hardest opponents" lines from the log.

Leave out `rig/BizHawk`, `rig/dl`, `rig/traces` and the ROM.
