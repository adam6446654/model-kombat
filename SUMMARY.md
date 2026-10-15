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
