# Current state (updated 2026-10-14 evening)

**Objective:** win NaSCon'26 Model Kombat. Resource session Oct 16 2-3 PM, bracket Oct 17
3:30 PM. Official emulator/ROM/API expected ~24 h before. **Rule-based agents are banned
(user, 2026-10-14): the submission must be a trained model.** Assume rivals are also
Opus-built trained models: the benchmark is strong agents, not the CPU.

## Design (submission = bot.py + mk/)

- `mk/net.py` + `mk/policy_weights.py`: MLP policy (50 features -> 64 -> 64 -> actions),
  pure Python, ~1.6 ms per decision. **All decisions come from it.**
- `mk/learned.py`: loop (update tracker, build features, ask network, play the action).
- `mk/features.py` (50 features), `mk/tracker.py` (state estimation), `mk/adapter.py`,
  `mk/actions.py` (16 actions: 12 demonstrated + jump_up, jump_back, hadouken_lp, tatsu for RL),
  `mk/scripts.py` (input sequences for macro actions).
- The scripted demonstrator moved to `teacher/` (dev only; compliance scan fails if the
  submission mentions it).

## Training pipeline (dev only)

- `rig/collect.py`: demonstrations on the real game (teacher plays), or DAgger
  (`:dagger` jobs: the learned policy plays, a synced shadow teacher labels).
  Data in `rig/data/*.npz` (d1 = BC, dg1/dg2/dg3 = DAgger rounds).
- `tools/train_policy.py`: behaviour cloning (class-weighted CE + logit adjustment).
- `tools/ppo.py` + `rig/rollout.py`: league PPO on the real game. League = teacher, own
  snapshots (`rig/models/<tag>_itNNN.py`), deployed policy, max CPU, sparring bots, both sides.
  Log `rig/models/ppo_log.txt`; resumable (`<tag>_state.npz`). **Launched detached
  (Win32_Process.Create) so it survives app restarts: see "Running unattended" below.**
- `rig/play.py --weights <file>` evaluates any weights file; `--jitter N` varies starts.

## Results (real game, rig)

| Model | vs teacher (P1 / P2) | default CPU | max CPU |
|---|---|---|---|
| teacher (scripted) | - | 21/24 | 14/24 |
| BC a05 | 0/6, 0/6 | 11/12 | - |
| DAgger-2 64x64 (w_dg2_64) | 4/6, 6/6 | 10/12 | 7/12 |
| DAgger-3 64x64 | 3/6, 5/6 | 9/12 | 1/12 (worse: self-play labels) |
| **PPO ppo2_it020 (deployed 2026-10-14 20:10)** | league: beats teacher 6/8, dg2 6/8 | 9/12 | 8/12 |

League (`rig/league.py`, 4 rounds per side per pair): ppo2_it020 72%, ppo2_it010 56%,
dg2_64 50%, teacher 28%. Model selection is by head-to-head, never by validation accuracy.

**Running unattended (detached processes, survive app restarts):**
- PPO `tools/ppo.py --tag ppo2 --temp 0.4 --eps 0.02` from w_dg2_64, 6 workers, ~70 s/iteration,
  snapshot every 10 iterations (`rig/models/ppo2_itNNN.py`), log `rig/models/ppo_log.txt`.
- Champion watcher `rig/champion.py`: every 30 iterations the newest snapshot plays the champion
  (8 rounds per side) + default-CPU gauntlet; promotes it into `mk/policy_weights.py` only if it
  wins head-to-head, holds CPU score (>= champion - 1) and the gates pass.
  Log `rig/models/champion_log.txt`.
- To stop both: kill the python processes whose command line contains ppo.py / champion.py /
  rollout.py, then EmuHawk.

## Rig facts (see git history of this file for the full list)

True positions for diagnostics: P1 x u16 @0x507, P2 x u16 @0x707 (rig only; `play.py --truth`).
Position-filter error vs truth after the 2026-10-14 rewrite: facing wrong 0-5% (Bison worst).

## Paused 2026-10-14 21:20 (user shut down the PC)

- Deployed: `ppo2_it060` (champion log: it030 beat it020 12-4; it060 beat it030 9-7 with default
  CPU 10/12; it090 lost to it060 7-9). Installed in the starter clone.
- PPO resume point: iteration 104 (`rig/models/ppo2_state.npz`). Resume (detached, PowerShell):
  `Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine='cmd /c "cd /d C:\Users\adams\model-kombat && python tools\ppo.py --tag ppo2 --temp 0.4 --eps 0.02 --workers 6 --iters 2000 > rig\models\ppo2_stdout.txt 2>&1"'}`
  (no `--fresh`, so it resumes). Champion watcher: same way with
  `cd /d C:\Users\adams\model-kombat\rig && python champion.py --tag ppo2 --champion models/ppo2_it060.py --every 30`.

## 2026-10-15

- Resumed PPO at iteration 104 with `--lr 2e-4`; first relaunch died within minutes (console
  windows closed / ^C). Relaunched with HIDDEN windows: Win32_Process.Create with
  `ProcessStartupInformation = New-CimInstance -ClassName Win32_ProcessStartup -ClientOnly
  -Property @{ShowWindow=[uint16]0}`. Do this for every long job.
- PPO opponent mix now: teacher 22%, own snapshots 23%, deployed 5%, CPU (max + default, all 12
  characters) 40%, sparring 10% - because hardest-CPU wins fell from 8/12 (it020) to 5/12 (it060).
- League4 (4 rounds/side): it090 69%, it100 69%, it060 59%, dg2_64 41%, teacher 12%.
- Ensembles: `mk/net.py` averages member scores when the weights file has `ENSEMBLE`;
  `tools/make_ensemble.py out.py a.py b.py ...` (3 members ~3 ms per decision under load).
- `tools/drop_check.py <official folder>`: compares their Python API and the bot tool's IL with
  2018 (all 23 getters identical on the 2018 starter itself), checks the ROM, installs the agent.
  The IL dumper source is in `tools/ildump/`.
- Paused 2026-10-15 ~13:00 (user away). Deployed: ppo2_it060. Unfinished: league5 (ensemble vs
  it100/it090/it060). Finding: later PPO snapshots win the Ryu mirror but lose most rounds to the
  hardest CPU (it100 and the 60/90/100 ensemble lost nearly every character); it020 had the best
  balance (league 72%, hardest CPU 8/12, default 9/12). Final pick must weigh mirror league AND
  CPU gauntlets. Resume PPO with the hidden-window command (no --fresh); it resumes from its state.
- 2026-10-15 19:42: handoff package for running training elsewhere:
  `handoff/model-kombat-handoff-20261015_1942.zip` (no emulator, no ROM) + `HANDOFF.md`
  (prompt copy in `handoff/HANDOFF_PROMPT.md`). New helpers: `tools/setup_rig.py` (downloads and
  verifies BizHawk, smoke test), `rig/report.py` (league + both CPU gauntlets, ranked score),
  `tools/make_handoff.py`; `rig/rig.py` honours MK_ROM / MK_EMUHAWK and the Linux build (untested).
  Interim results due 2026-10-16 10:00 PKT (training keeps running), final cut-off 2026-10-17 09:00 PKT, each as `model-kombat-results-*.zip`: merge its
  rig/models into ours, read report_*.md, then run rig/report.py locally on the top candidates
  before deploying. (handoff/ also holds MUSE_PROMPT.md and model-kombat-cloud.zip from
  2026-10-14 that I did not create; left untouched.)
- 2026-10-15 20:40: exploiter league added to `tools/ppo.py` (`--target-tag ppo2` trains an
  exploiter against the newest ppo2 snapshots; `--league-tags expl` makes the main run train
  against exploiter snapshots; rollout files and log lines are per tag; snapshots sorted
  numerically). Tested: ppo2 + expl ran side by side for 3 iterations (ppo2 now at 115).
  Per-instance emulator configs from `rig/bizhawk_config.ini` (Direct3D; set DispMethod 1 on
  GPU-less machines, then the rig draws every 4th frame). Final handoff zip rebuilt.

## Next

1. Morning: read champion_log.txt; run a wider league (champion vs several snapshots, teacher,
   dg2_64) and both CPU gauntlets before trusting the auto-promoted model.
2. Watch for over-specialisation to the Ryu mirror (CPU scores are the check).
3. Before the drop: `python tools/install.py`, all gates, compliance scan.
4. Note: under heavy machine load one mock-soak decision took 54 ms (p99 3.3 ms); on an idle
   machine the network decides in ~1-2 ms.
