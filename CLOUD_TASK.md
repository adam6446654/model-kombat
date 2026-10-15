# Prompt for the cloud training chat

Use the updated 20:52 handoff in docs/HANDOFF_PROMPT.md. Preserve the active cloud
checkpoint (iteration 162 at integration); the incoming iteration-117 checkpoint
is archived under rig/models/handoff_2052/. The main wrapper passes --league-tags
expl,expl2. With four allocated cores use two main workers and skip exploiter/hedge runs.
Include the prior report's best two models and any newest exploiter in evaluation.
Interim/final evaluations require --cpu-rounds 3 --timeout-minutes 240; periodic
evaluations default to two CPU rounds. Reserve evaluation time before deadlines.

Continue the Model Kombat compute handoff in this private repository. Read AGENTS.md
and CLOUD.md; treat docs/HANDOFF_PROMPT.md as the original task specification, with
the private GitHub storage authorization documented in AGENTS.md. Use the current
checkpoint, do not redesign or deploy the agent.

Verify setup using tools/cloud_check.py --smoke --gates, then resume ppo2 in bounded
chunks using tools/cloud_run.py. Use half the actual CPU allocation as workers.
Evaluate every roughly 100 iterations or three hours while PPO is stopped, using
tools/cloud_results.py --evaluate. Preserve all checkpoints, logs and reports;
record repairs in SUMMARY.md. No secondary run unless separate compute is available.

Deliver an interim evaluated results ZIP by 10:00 Pakistan time on 2026-10-16,
then continue training; do not treat this interim delivery as the final cutoff.
Stop training by 08:00 Pakistan time on 2026-10-17 to leave an hour for final
evaluation; all work must stop by 09:00 PKT on the 17th, or earlier if the user
requests. If the final cutoff has passed, validate/package existing results and
ask for a new deadline before training. Follow any new official competition files
or instructions the user supplies in between.
If Linux emulator startup cannot be resolved within 30 minutes, report that a
Windows desktop VM is needed. Do not claim successful training without advancing
the checkpoint and checking the worker logs.

Before ending, save the new rig/models files, SUMMARY.md and reports on a private
GitHub branch, and provide the model-kombat-results-*.zip created in outputs/.
Preserve progress in this same chat; do not assume detached processes will survive
a cloud VM stopping or that another task inherits this task's files.
