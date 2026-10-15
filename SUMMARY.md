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

<!-- cloud-package-state -->
## Latest packaged state

Packaged: 2026-10-15T19:55:59.944541+05:00
Machine: Windows-11-10.0.26200-SP0
Available CPUs: 12
ppo2 iteration: 112

No cloud training sessions recorded.

No new evaluation report; no top-three ranking claimed.
