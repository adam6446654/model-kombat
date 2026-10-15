# Model Kombat cloud continuation

Read CLOUD.md and CLOUD_TASK.md first. This private repository is prepared from
the user's replacement 2026-10-15 19:48 handoff archive, with PPO ppo2 at iteration 112.
The checkpoint itself is authoritative. STATE.md and README.md contain older notes.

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
Use `.venv/bin/python` explicitly (activation does not persist across tool calls).
Check files: `.venv/bin/python tools/cloud_check.py`.
Real game and gates: `.venv/bin/python tools/cloud_check.py --smoke --gates`.
Required evidence: completed real-game round, zero fallbacks, ALL GATES PASSED.
Then use `.venv/bin/python tools/cloud_run.py --iters 10` for a bounded resume.
Workers default to half available CPU cores, at least one; never assume six workers.
Never use `--fresh` for ppo2. The --iters count is additional iterations.

Evaluate about every three hours or 100 iterations, with PPO stopped:
`.venv/bin/python tools/cloud_results.py --evaluate`.
It evaluates the fixed baselines and latest snapshots, preserves timestamped
reports, updates SUMMARY.md and creates the requested results ZIP in outputs/.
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
