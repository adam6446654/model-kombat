# Training handoff summary

## Preparation (2026-10-15)

Prepared for the user's private GitHub from the replacement
model-kombat-handoff-20261015_1948.zip. This supersedes the 19:42 archive.
The original source archive fingerprint and file hashes are recorded in
docs/handoff-manifest.json. PPO ppo2 starts at iteration 112.

Added Codex environment setup instructions, pinned NumPy requirements, Linux
dependency bootstrap, a real-game readiness check, bounded resume and result
packaging helpers, a private-repository Linux readiness workflow, and ignore rules
for emulator downloads, ROMs and transient worker data. All supplied model files,
save states, demonstration data and logs were retained. No policy changes or model
deployment were performed.

The setup helper now fails if the emulator smoke test fails instead of reporting
successful setup after an unsuccessful child process. Cloud runtime helpers cap
NumPy threads, back up the resume NPZ and serialize training/evaluation per checkout.

Schedule from the NEW handoff: interim evaluation and ZIP due 2026-10-16 10:00 PKT,
then continue training. Final cutoff 2026-10-17 09:00 PKT (or earlier user request).
The bounded resume helper reserves the final hour for evaluation.

## Failures and environment repairs

Record any further changes, training failures and fixes here. Machine/session
times and iteration changes are appended to rig/models/cloud_sessions.jsonl by
the training wrapper. No new training sessions have been started during setup.

Initial Ubuntu readiness check found that the official Linux archive wraps its
files in BizHawk-2.11.1-linux-x64/. The setup helper now strips that directory
during extraction so the existing rig path rig/BizHawk/EmuHawkMono.sh resolves.
The Windows ZIP layout and all gameplay/agent code are unchanged. Local original
gates passed (zero valid-state fallbacks, p99 0.847 ms); compliance scan: zero hits.

Linux readiness subsequently PASSED on Ubuntu 24.04 / Python 3.12, GitHub Actions
run https://github.com/adam6446654/model-kombat/actions/runs/38756061616.
The real emulator round completed with zero fallbacks and the original suite
reported ALL GATES PASSED. The checkpoint remains at iteration 112; readiness
testing did not perform a training update. Bounded process cleanup, job locking,
candidate selection, incomplete-report rejection and result-ZIP contents were
also checked locally. All 141 replacement archive files are tracked; the original
agent, weights, checkpoints, data, states and logs are preserved byte for byte.

## Codex cloud continuation (2026-10-15)

Machine: Debian 13 x86_64, Python 3.12.14, NumPy 2.1.3, four allocated CPUs,
two PPO workers. The authoritative ppo2 checkpoint started at iteration 112.
The user explicitly requested training after environment setup was complete.

Environment repair: the repository bootstrap requires sudo, which this image
does not provide. Signed Debian packages were downloaded with APT and extracted
under /workspace/.model-kombat-env/root; system directories were not changed.
Package checksums, repository signatures and TLS verification remained enabled.
The official BizHawk 2.11.1 archive passed its pinned SHA-256 check. The starter
dependency uses commit d73d0fc2c83937fbbc6fb1d7ee6eb6670e5ce16d.

Runtime helpers outside the repository set Mono paths, a writable cache,
software rendering, null audio and one BLAS thread per process. A supported
MK_EMUHAWK override invokes the installed official emulator directly; wrapping
each complete workflow with run-headless avoids lingering launcher FIFO helpers
and per-worker Xvfb wrappers. No training, agent or bridge code was changed.

Continuation validation completed on this actual machine: 63 protected handoff
files verified, a completed real-game round with zero fallbacks, and ALL GATES
PASSED (72 soak rounds; 75,770 decisions; latency p99 0.791 ms). The current
sandbox initially denied local sockets; the approved network-enabled execution
resolved this without changing application files. Git read/write access works
through the existing platform authentication. No new credentials were required.

The user-uploaded HANDOFF_PROMPT.md matches the repository copy after normalizing
line endings. The existing checkpoint was resumed without --fresh. Original
models, data, states, logs and deployed mk/policy_weights.py are preserved.
No champion watcher, secondary training run or deployment was started.

Private training branch: cloud/ppo2-20261015-2014. Session start/stop times,
checkpoint backups and outcomes are recorded in rig/models/cloud_sessions.jsonl.
Training and evaluation use one job at a time in this checkout. The interim
package deadline remains 2026-10-16 10:00 PKT; the final cutoff remains
2026-10-17 09:00 PKT, with training stopping by 08:00 PKT at the latest.

Initial bounded run completed from 2026-10-15 20:12:41 to 20:18:23 PKT:
ppo2 advanced from iteration 112 to 122, with ten successful PPO updates,
80,124 decision samples and 40 real-game rounds. No worker failures or empty
rollouts appeared in this run. Snapshot ppo2_it120.py was written; the checkpoint
contains finite values and updated policy arrays. These are training metrics,
not a new candidate evaluation or ranking. No top-three claim is made yet.

The user explicitly approved saving newly trained checkpoints, model snapshots,
logs, backups and evaluation reports to this private repository throughout the
run. The initial iteration-122 preservation commit (3f4c3c3) was pushed to the
private cloud/ppo2-20261015-2014 branch. Subsequent remote saves are restricted to
that branch; no public publication or model deployment is authorized.

<!-- cloud-supervisor -->
## Cloud continuation supervisor

Started: 2026-10-15T20:12:41.032389+05:00
Updated: 2026-10-15T20:27:35.889643+05:00
State: continuing training; remote saves authorized
Machine: Debian 13 x86_64 / Python 3.12 / 4 allocated CPUs
Workers: 2
Checkpoint: ppo2 iteration 132 (original handoff iteration 112)
Private preservation branch: cloud/ppo2-20261015-2014
Remote uploads enabled: True

The first run resumed without --fresh. Subsequent runs use the existing
tools/cloud_run.py in 10-iteration chunks, committing each completed chunk
locally. Remote pushes occur only when separately authorized and enabled.
Evaluate while PPO is stopped after 100 iterations or about three hours;
reserve up to 2 hours 15 minutes initially for evaluation and packaging before
the interim and final deadlines, adjusting from observed evaluation duration.
Training never continues beyond 2026-10-17 08:00 PKT. Final cutoff is 09:00 PKT.
No secondary run, champion watcher, policy deployment or training-code changes.

Per-chunk times, backups and outcomes: rig/models/cloud_sessions.jsonl.
Evaluation outputs and timestamped reports are retained under rig/models/.
This is a process in the current cloud task; it cannot guarantee the host or task
remains active. A future task must restore the saved private branch checkpoint.

<!-- cloud-package-state -->
## Latest packaged state

Packaged: 2026-10-15T20:27:35.928692+05:00
Machine: Linux-6.18.44-x86_64-with-glibc2.41
Available CPUs: 4
ppo2 iteration: 132

Session start/stop times and interruptions: rig/models/cloud_sessions.jsonl

No new evaluation report; no top-three ranking claimed.
