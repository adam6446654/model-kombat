# Start in Codex cloud

Updated to the user's 20:52 handoff (143 supplied files). Its checkpoint is
iteration 117, preserved separately under rig/models/handoff_2052/; compatible
cloud progress reached iteration 162 before integration and remains active.
The current handoff is docs/HANDOFF_PROMPT.md. Main training now uses the expl
league when snapshots exist. On this four-core machine use two main workers;
exploiter requires 12+ cores and hedge requires 32+. The cloud report wrapper adds
the prior best two candidates and newest exploiter, and accepts --cpu-rounds 3
--timeout-minutes 240 for interim/final reports. Earlier setup notes follow.

This private repository retains all original models, logs, 32 save states and
15 demonstration datasets, updated with the final 143-file training handoff.
No ROM or emulator binary is committed. Final archive hashes and intentional
cloud-file overrides are in docs/handoff-manifest.json; current compute
instructions are in docs/HANDOFF_PROMPT.md. The current project is a trained
50-feature, 16-action neural policy; README.md includes older historical designs.

## Create the cloud environment

1. In Codex choose **Work in > Cloud > Select environment > Create environment**.
2. Select **adam6446654/model-kombat**, branch **main**. If it is absent, grant the
   Codex GitHub connection access to this private repository, then refresh.
3. In the setup conversation say: **Run `bash .codex/setup.sh` from the repository
   root. Validate the real emulator and all gates. Do not start training during
   setup. Record this command as the Install script.**
4. Allow the dependency download hosts if prompted: github.com,
   release-assets.githubusercontent.com, codeload.github.com, pypi.org,
   files.pythonhosted.org and your Ubuntu/Debian package mirrors. No API keys or
   GitHub personal access tokens are needed by the training program.
5. Review the setup test output, then **Publish** the prepared environment.
6. Start a task with that environment and paste the text in CLOUD_TASK.md (or say
   **Continue the training task described in CLOUD_TASK.md**).

For legacy Codex environments, set the Setup script to `bash .codex/setup.sh`.
The file is a bootstrap command; storing it in GitHub does not automatically
configure or publish your account's Codex environment.

The bootstrap installs Mono, Lua, OpenAL, Mesa and Xvfb, creates .venv, fetches the
starter at a pinned commit, verifies/downloads BizHawk 2.11.1, tests a real round,
and runs the existing safety/latency gates. It never starts a long training job.
Linux needs to pass this test on the actual cloud VM; the original handoff was
tested on Windows. Emulators use an off-screen Xvfb display when DISPLAY is unset.

Linux preparation was verified on Ubuntu 24.04 / Python 3.12 on 2026-10-15:
[successful readiness run](https://github.com/adam6446654/model-kombat/actions/runs/38756061616).
The real-game round and all existing gates passed. Run the same bootstrap in the
actual Codex cloud environment before publishing it; the GitHub check does not
create a cloud environment or start training.

## Operate and preserve progress

Use `.venv/bin/python tools/cloud_run.py --iters 10` first, confirm iteration
advancement and healthy worker logs, then run larger bounded chunks. A two-vCPU
VM should use one worker; four vCPUs should use two. NumPy BLAS is limited to one
thread per process to prevent oversubscription. Do not run concurrent PPO or
evaluation processes in the same checkout. Each chunk backs up the resume file
before starting. `--iters` adds iterations to the loaded checkpoint.

Use `.venv/bin/python tools/cloud_results.py --evaluate --par 1` for evaluation
on a small VM. It automatically chooses ppo2_it020, ppo2_it060, w_dg2_64 and the
three newest snapshots (plus recent ppo3 snapshots, if present). It rejects
incomplete score tables, archives report.md and produces SUMMARY.md plus a ZIP
containing all of rig/models. After any manual additions to SUMMARY.md, package
again with `.venv/bin/python tools/cloud_results.py`.

Deliver the interim evaluated ZIP by **2026-10-16 10:00 PKT**, then keep training.
The final cutoff is **2026-10-17 09:00 PKT**. The wrapper refuses training past
08:00 PKT on the 17th, reserving the last hour for final evaluation. An interrupted chunk
normally resumes from the last fully saved iteration. If its NPZ is damaged,
restore a cloud_backups/ checkpoint after inspecting the logs; never use --fresh.
On a small VM, measure evaluation duration and start the final evaluation earlier
if one hour is insufficient. The interim package also needs an evaluation window
before 10:00 PKT on the 16th; resume training after packaging it.

Cloud setup snapshots are templates for new tasks. Save changed model checkpoints,
logs and reports on a private Git branch before ending the task; download the ZIP
as well. The next task must use that branch to continue. Do not rely on nohup or
the published environment to carry later training changes into a new task.

## Windows fallback

Use a Windows desktop session with Python 3.10+ and:

```
python -m pip install -r requirements.txt
git clone https://github.com/gbardis/gamebot-competition starter
python tools/setup_rig.py
python tools/cloud_check.py --smoke --gates
python tools/cloud_run.py --iters 10
python tools/cloud_results.py --evaluate
```

Keep emulator windows open during work. The wrapper needs an active compute
session; detaching from an application is not a guarantee the host stays running.

Official environment setup and publishing reference:
https://learn.chatgpt.com/docs/environments/cloud-environments
