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

## Replacement 20:52 handoff integration

The user supplied model-kombat-handoff-20261015_2052.zip and its matching
HANDOFF_PROMPT.md. Archive SHA-256:
`29d10280e417868ad1907c7a2ec7f7ba9c0625ce9d279254f39896369c8f6478`.
All 143 archive files passed the ZIP integrity check. The standalone prompt
matches HANDOFF.md in the archive after line-ending normalization. The previous
prompt and manifest are retained under docs/handoff-history/.

Training paused cleanly at iteration 162 and was pushed before integration.
The incoming checkpoint is iteration 117 with the same keys and shapes, finite
parameters, and unchanged agent, features, actions, bridge, states and data.
The active cloud checkpoint and append-only cloud logs were retained; the incoming
checkpoint and its two logs are preserved under rig/models/handoff_2052/.

Imported the supplied tools/ppo.py (tag-specific worker files, numeric snapshot
ordering and exploiter leagues), rig/rig.py (independent per-process settings),
rig/report.py (--cpu-rounds), emulator configuration and project notes exactly.
Retained the existing tools/setup_rig.py Linux archive-flattening and failing-smoke
repairs: the incoming version predates those validated fixes. The current archive
manifest records this override and the retained cloud model/log files.

Updated only the cloud orchestration wrappers to pass --league-tags expl,expl2, include
the prior report's best two models and newest exploiter, accept --cpu-rounds and a
configurable evaluation timeout, reject incomplete nonzero round tables, and
record average iteration time and observed league/hardest-CPU tradeoffs.
Periodic evaluation uses two CPU rounds per character; interim/final use three.
The supervisor reserves a larger initial delivery window, then adjusts from
measured evaluation duration. Existing final/interim deadlines remain in force.

Four allocated CPUs support two main workers. Exploiter (12+ cores) and hedge
(32+ cores) runs are skipped. No agent, feature, action, bridge, state, demonstration
or deployed-weight edits were made. No champion watcher or deployment was started.

The supplied emulator configuration completed a real-game round with zero
fallbacks (183 emulated fps); all existing safety/latency gates passed again.
The 20:37 report check was intentionally cancelled when the final handoff arrived;
its incomplete output is not an evaluation result. Final-version validation completed: real-game round with zero fallbacks and
16 safety gates passed; p99 latency 0.535 ms over 75,770 gate decisions.

The 20:52 archive is the sole active specification. Its prioritised-opponent
trainer and initial ppo2_opponents.json were imported exactly; the initial table
is also archived under handoff_2052/. The first exploiter requires 12+ cores,
the second 16+, and hedge 32+; all are skipped on this four-core VM.

Final 20:52 trainer verification: ppo2 advanced 162 -> 172 in ten updates,
84,623 decision samples and 40 real-game rounds, with no worker failures.
Mean iteration time was 33.3 seconds. Snapshot ppo2_it170.py and a new
hardest-opponents line were written; opponent statistics changed and stayed
finite/bounded. Checkpoint and initial-opponent-table backups were verified.
No candidate ranking is claimed: the superseded report test was cancelled by
the final-file replacement; the full final-version report remains scheduled.

## Execution interruption observed at 2026-10-15T21:18:33.168210+05:00

The training supervisor and wrapper disappeared after the last update at
2026-10-15 21:12:33 PKT. Reconnecting to the prior execution session reported
exec-server transport disconnected. The exact stop cause/time is unknown; no
Python application error was logged. The local checkpoint at iteration 185
and its opponent statistics passed integrity/finite-value checks. Iteration
182 had already been pushed. Removed only the verified dead job lock and
recorded the interrupted session before attempting recovery. A stale status
file alone is not live-process evidence.

Recovery validation passed on the current execution environment: real-game
round with zero fallbacks and ALL GATES PASSED. A bounded resume advanced
185 -> 186 at 2026-10-15 21:21:03 PKT, producing 9,073 decision samples across
four real-game rounds in 34 seconds with no worker failures. Checkpoint 185
was rescued to the private branch before resuming; checkpoint 186 is packaged
and saved before restarting the supervisor. This verifies current execution,
not guaranteed unattended process survival.

## Background persistence improvement — 2026-10-15 21:33 PKT

The previous foreground supervisor stopped cleanly at checkpoint 206 and pushed
its result (5998296dd299e646472065f80fbae72728b91928) before the launcher change.
Added a detached current-host service with a 10-second heartbeat, boot/PID-start
identity, exclusive lock, duplicate-job checks and bounded recovery after an
external signal. Actual training errors require diagnosis rather than blind
retries. Checkpoint preservation remains once per completed ten-iteration chunk.
The evaluation schedule now persists across process restarts. Protected model
logic and final supplied trainer are unchanged. Helpers and recovery instructions
are archived under rig/models/cloud_runtime/ in the private artifacts.

Verified a detached probe kept ticking after its launcher returned and after a
SIGHUP signal. An isolated dummy workload recovered from SIGKILL exactly once
and stopped normally. Live lock-owner and duplicate-job protection were tested.
Process inspection needs the authorized runtime context; the restricted sandbox
cannot inspect all existing process working directories, so startup fails closed
when visibility is insufficient.

This improves independence from the user's PC and execution connection. It does
not extend the Codex host lifetime. Host/task shutdown still stops all local
processes; restoring the latest pushed checkpoint is necessary on a new host.
No guaranteed always-on external machine is available in this environment.

Production verification: detached service PID 4762 was adopted by PID 1, its
stdin is /dev/null and stdout/stderr are the service log. The launcher completed
with exit 0; subsequent real-game training advanced 206 -> 208 and beyond.
Service heartbeat and process identities were checked in a separate command.
The existing environment start_skill draft now contains restoration, safe-start,
visibility and readiness checks; saving is confirmed but publication is pending.
Do not publish while training runs: live processes do not survive publication.

Final service checks also confirmed application errors stop without retry, and
a dead known lock owner can be recovered only after checkpoint validation.
Recovery events use a separate cloud_service_recoveries.jsonl audit file so they
do not change the existing training-session schema or break result packaging.
The final helper revision is applied at a clean chunk boundary before continuing.

The detached production service completed the full 206 -> 216 chunk, saved it
privately, and stopped cleanly for the final helper revision. Restarting the
same checkpoint for scheduled evaluation and continued training; no reset.

<!-- cloud-supervisor -->
## Cloud continuation supervisor

Started: 2026-10-15T21:40:04.940829+05:00
Updated: 2026-10-16T08:33:03.731569+05:00
State: periodic evaluation completed
Machine: Debian 13 x86_64 / Python 3.12 / 4 allocated CPUs
Workers: 2
Checkpoint: ppo2 iteration 616 (original handoff iteration 112)
Private preservation branch: cloud/ppo2-20261015-2014
Remote uploads enabled: True

The first run resumed without --fresh. Subsequent runs use the existing
tools/cloud_run.py in 10-iteration chunks, committing each completed chunk
locally. Remote pushes occur only when separately authorized and enabled.
Evaluate while PPO is stopped after 100 iterations or about three hours;
Use three CPU rounds for interim/final reports and two for periodic reports.
Reserve up to 4 hours 15 minutes initially for evaluation and packaging before
the interim and final deadlines, adjusting from observed evaluation duration.
Training never continues beyond 2026-10-17 08:00 PKT. Final cutoff is 09:00 PKT.
No secondary run, champion watcher or policy deployment. The final 20:52 supplied
trainer/settings/report updates are integrated; active cloud progress is retained.

Per-chunk times, backups and outcomes: rig/models/cloud_sessions.jsonl.
Evaluation outputs and timestamped reports are retained under rig/models/.
This is a process in the current cloud task; it cannot guarantee the host or task
remains active. A future task must restore the saved private branch checkpoint.

<!-- cloud-package-state -->
## Latest packaged state

Packaged: 2026-10-16T08:33:03.759541+05:00
Machine: Linux-6.18.44-x86_64-with-glibc2.41
Available CPUs: 4
ppo2 iteration: 616

Session start/stop times and interruptions: rig/models/cloud_sessions.jsonl

Cloud PPO time: 32.4 seconds/iteration across 504 updates; latest ten: 30.3 seconds/iteration.

Latest hardest-opponent observations:

01:48:59 ppo2 hardest opponents: cpu_c8:none 0%, cpu_c6:none 0%, cpu_c1:none 9%, cpu_c11:none 10%, snap=models/ppo2_it290.py 15%
01:54:09 ppo2 hardest opponents: cpu_c8:none 0%, cpu_c11:none 6%, cpu_c1:none 7%, snap=models/ppo2_it290.py 15%, cpu_c6:none 16%
01:59:29 ppo2 hardest opponents: cpu_c8:none 0%, cpu4_c9:none 13%, cpu_c9:none 14%, snap=models/ppo2_it290.py 15%, cpu_c4:none 17%

Latest report: rig/models/report_20261016_083303.md

| rank | model | score | league | hardest CPU | default CPU |
|---|---|---|---|---|---|
| 1 | ppo2_it610 | 0.669 | 39/64 | 11/24 | 24/24 |
| 2 | ppo2_it290 | 0.661 | 42/64 | 11/24 | 21/24 |
| 3 | ppo2_it590 | 0.643 | 41/64 | 10/24 | 21/24 |
| 4 | ppo2_it390 | 0.628 | 39/64 | 9/24 | 22/24 |
| 5 | ppo2_it600 | 0.617 | 39/64 | 9/24 | 21/24 |
| 6 | ppo2_it060 | 0.573 | 32/64 | 10/24 | 21/24 |
| 7 | ppo2_it020 | 0.529 | 21/64 | 17/24 | 18/24 |
| 8 | w_dg2_64 | 0.448 | 16/64 | 10/24 | 21/24 |

Top three: ppo2_it610, ppo2_it290, ppo2_it590

ppo2_it610 shows a league/hardest-CPU tradeoff against ppo2_it020 in this report: league 39/64 vs 21/64; hardest CPU 11/24 vs 17/24.

ppo2_it290 shows a league/hardest-CPU tradeoff against ppo2_it020 in this report: league 42/64 vs 21/64; hardest CPU 11/24 vs 17/24.

ppo2_it590 shows a league/hardest-CPU tradeoff against ppo2_it020 in this report: league 41/64 vs 21/64; hardest CPU 10/24 vs 17/24.

ppo2_it390 shows a league/hardest-CPU tradeoff against ppo2_it020 in this report: league 39/64 vs 21/64; hardest CPU 9/24 vs 17/24.

ppo2_it600 shows a league/hardest-CPU tradeoff against ppo2_it020 in this report: league 39/64 vs 21/64; hardest CPU 9/24 vs 17/24.

ppo2_it060 shows a league/hardest-CPU tradeoff against ppo2_it020 in this report: league 32/64 vs 21/64; hardest CPU 10/24 vs 17/24.
