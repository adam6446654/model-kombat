# Model Kombat cloud startup
Use the existing checkout at /workspace/model-kombat. Each cloud task is already isolated; do not create a Git worktree unless the user explicitly requests one. Read AGENTS.md, CLOUD.md and CLOUD_TASK.md first. Keep this private handoff private.

## Runtime and validation
The environment was prepared for Debian 13 (trixie), x86_64 Linux, Python 3.12, NumPy 2.1.3 and official checksum-verified BizHawk 2.11.1. OS packages were downloaded through signature-verifying APT and extracted under /workspace/.model-kombat-env because sudo is absent. The pinned starter checkout at /workspace/model-kombat/starter is a runtime dependency, not an additional project checkout. Keep its ROM and emulator files ignored.

Run commands from /workspace/model-kombat. Source /workspace/.model-kombat-env/activate.sh in each shell invocation; activation does not persist across tool calls. Use .venv/bin/python explicitly. The activation sets a writable cache directory, software rendering, null audio and one BLAS thread per process. MK_EMUHAWK uses /workspace/.model-kombat-env/emuhawk.sh, a direct local launcher for the original installed emulator. It avoids the official launcher's lingering FIFO helpers. Do not edit rig/rig.py or rig/bridge.lua.

Validate the actual restored machine before training:
```bash
cd /workspace/model-kombat
source /workspace/.model-kombat-env/activate.sh
run-headless .venv/bin/python tools/cloud_check.py --smoke --gates
```
Require a completed real-game round with zero fallbacks and ALL GATES PASSED. Check .codex/logs/smoke.log and .codex/logs/gates.log on failure. The saved .codex/ready.json is historical evidence, not proof after restoration. Allow at most approximately 30 minutes for Linux emulator startup troubleshooting, then report diagnostics and request a Windows desktop VM if still blocked.

run-headless starts a temporary Xvfb display for the whole command when DISPLAY is unset and removes it on normal command completion. Use it around all emulator workflows; do not invoke the original bootstrap directly on this image because it requires sudo. No persistent emulator or training process is needed at startup. Processes do not survive snapshots. If dependencies or helpers are missing, rerun the saved complete Install script; /workspace/.model-kombat-env/install.sh also retains the tested copy.

## Scope and continuation
During setup only install and validate. Start training only upon an explicit user request. Never launch a champion watcher or deploy weights. Preserve bot.py, mk/, feature/action definitions, rig/bridge.lua, states, data, all supplied checkpoints, models and logs. Never use --fresh for ppo2. The final 2026-10-15 20:52 handoff is authoritative. Incoming handoff iteration 117 is archived; compatible cloud training is farther ahead. Inspect the actual checkpoint and retain the most advanced verified progress.

When continuation is requested, inspect the current checkpoint and remote private preservation branch cloud/ppo2-20261015-2014. This user authorized private artifact uploads throughout the run. Read the latest branch before resuming an older snapshot: git fetch origin cloud/ppo2-20261015-2014. Preserve all local changes and never reset a more advanced checkpoint. If the checkout is clean and behind, switch/fast-forward to the preservation branch; otherwise reconcile without overwriting local work. Do not create a worktree.

The detached current-host service and tested helper sources are archived under rig/models/cloud_runtime/. Restore missing service.py and supervise.py to /workspace/.model-kombat-env from that archive after inspecting existing local copies. If helpers are missing in an old main-branch snapshot, fetch the preservation branch first. Dependencies and activation remain in the existing environment; use the saved complete Install script if they need rebuilding.

Before service startup, inspect .codex/job.lock, supervisor-status.json, service-heartbeat.json, all relevant process identities, and any stop-after-chunk flag. Use the authorized runtime context: restricted sandboxes cannot inspect every process working directory or run emulator sockets. The service fails closed on inadequate visibility. Never run validation/evaluation simultaneously with existing training. On a restored idle machine validate with the real-game smoke and gates above. Historical ready/status files are not current proof.

To run the already-authorized continuation as a background service:
```bash
cd /workspace/model-kombat
source /workspace/.model-kombat-env/activate.sh
.venv/bin/python /workspace/.model-kombat-env/service.py start --push
.venv/bin/python /workspace/.model-kombat-env/service.py status
```
A stop-after-chunk flag requires inspection before removing it; never clear an unexplained user stop. Verify the launch command has ended, the service PID/start identity is live, heartbeat advances, and actual training logs/checkpoint advance. Logs are .codex/logs/service.log and .codex/logs/supervisor.log. The service detaches from the execution session, ignores SIGHUP, holds an exclusive lock and records a heartbeat every 10 seconds. It recovers at most three times from unexpected signal termination, only after surviving jobs finish and validated stale-lock recovery. Application/training/push failures stop for diagnosis. Evaluation scheduling is retained locally in evaluation-schedule.json across restarts. Do not start a second service or job.

Safe stop: .venv/bin/python /workspace/.model-kombat-env/service.py stop. The current bounded training/evaluation operation finishes, then artifacts are packaged and privately preserved. Training uses 10 additional iterations per chunk, half the actual CPU allocation as workers (4 CPUs at validation), and --league-tags expl,expl2. Never use --fresh. Skip extra exploiter/hedge training below the documented core thresholds.

Follow AGENTS.md's delivery schedule: periodic evaluation after about 100 iterations or three hours with PPO stopped; interim evaluation/package by 2026-10-16 10:00 PKT, then continue; stop training by 2026-10-17 08:00 PKT and finish by 09:00 PKT. The service reserves evaluation time and never extends these deadlines. Do not restart after cutoff without a new user deadline.

A detached service is independent of the user's PC but cannot extend the Codex task/host lifetime or restart after that host is destroyed. Live processes do not survive snapshots/publication. Private checkpoint pushes preserve completed chunks; a new machine needs these startup steps and current validation. Do not publish/restart the environment while training is running; finish a safe stop first. Saved startup instructions do not themselves schedule a future host restart.


Keep tracked repository files, tests, dependency declarations and lockfiles unchanged during onboarding. The local environment repair record is /workspace/.model-kombat-env/SUMMARY.md. Inspect git status before and after setup. Never print credentials or publish ROMs, models, code or results.
