# Model Kombat cloud continuation

Read CLOUD.md and CLOUD_TASK.md first. The user's 2026-10-15 20:52 handoff updates
the original 19:48 archive. Its iteration-117 checkpoint and logs are preserved
under rig/models/handoff_2052/. Compatible cloud training had reached iteration
162 at integration and is retained in the active ppo2 checkpoint; never roll it
back merely to match an archive timestamp. The checkpoint itself is authoritative.

During environment setup, install dependencies and validate only. Start training
when the user requests continuation. Do not launch a champion watcher: model
selection and deployment remain with the original local project owner.

## Preserve the training contract

- Keep this repository private. The user authorized storing this handoff on their
  private GitHub; that supersedes the attached document's general no-upload note
  only for this private handoff. Never publish code, ROMs, models, or results.
- Do not change bot.py, mk/, rig/bridge.lua, rig/states/, feature definitions or
  actions. Do not overwrite mk/policy_weights.py or add hand-written decisions.
- Preserve all existing models, data, logs and checkpoints. Resume ppo2 without
  --fresh. Use one training process per checkout: worker files are shared.
- Only repair environment/path/dependency issues; document each change in SUMMARY.md.
- Interim package: 2026-10-16 10:00 Pakistan time; evaluate and package, then
  continue training. This is not the stop deadline.
- Final cutoff: 2026-10-17 09:00 Pakistan time (2026-10-17T04:00:00Z), or an
  earlier user deadline. Reserve time for evaluation. The safe wrapper stops
  training by 08:00 PKT on the 17th. Do not restart past cutoff without a new deadline.
- On Linux, allow at most about 30 minutes to resolve emulator startup. If the
  real-game test still fails, return diagnostics and request a Windows desktop VM.

## Commands and evidence

Linux setup: `bash .codex/setup.sh`.
On the current Debian image sudo is unavailable: use the saved complete Install
script (also /workspace/.model-kombat-env/install.sh), then source
/workspace/.model-kombat-env/activate.sh in each shell and prefix emulator
workflows with run-headless. The helpers preserve verification and live outside
the checkout. See SUMMARY.md for the environment repair record.
Use `.venv/bin/python` explicitly (activation does not persist across tool calls).
Check files: `.venv/bin/python tools/cloud_check.py`.
Real game and gates: `.venv/bin/python tools/cloud_check.py --smoke --gates`.
Required evidence: completed real-game round, zero fallbacks, ALL GATES PASSED.
Then use `.venv/bin/python tools/cloud_run.py --iters 10` for a bounded resume.
Workers default to half available CPU cores, at least one; never assume six workers.
The final handoff enables --league-tags expl,expl2 in the main wrapper. Skip the
first exploiter below 12 allocated cores, second below 16, and hedge below 32;
this VM has four cores. Preserve ppo2_opponents.json and its per-chunk backups.
Never use `--fresh` for ppo2. The --iters count is additional iterations.

Evaluate about every three hours or 100 iterations, with PPO stopped:
`.venv/bin/python tools/cloud_results.py --evaluate`.
For interim and final reports add --cpu-rounds 3 --timeout-minutes 240; periodic
reports default to two CPU rounds and a three-hour evaluation time limit.
It evaluates the fixed baselines and latest snapshots, preserves timestamped
reports, updates SUMMARY.md and creates the requested results ZIP in outputs/.
It also retains the prior report's best two models and the latest exploiter if present.
Use `--par 1` on a two-core VM, and `--par 2` on a four-core VM.
Do not report emulator failures or 0/0 tables as valid evaluation results.
Re-run packaging after adding any manual fixes or final analysis to SUMMARY.md.

Keep substantial work in this chat. Before ending or changing cloud tasks, commit
new rig/models files, reports, cloud_sessions.jsonl and SUMMARY.md to a private
branch and return/download the outputs ZIP. A new cloud task is a separate
workspace and does not automatically inherit an earlier task's training progress.
Do not assume nohup extends a cloud task's lifetime or guarantees persistence.
Do not start secondary training on a small cloud VM. A ppo3 run needs a separate
checkout/machine and spare cores, as described in docs/HANDOFF_PROMPT.md.
