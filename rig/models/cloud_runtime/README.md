# Current-host training service

Environment helpers archived with private training artifacts; these do not change
PPO, policy, features, actions, bridge, states or data. Tested on Debian 13 and
Python 3.12, with runtime dependencies under /workspace/.model-kombat-env.
The final 20:52 handoff is authoritative. Never use --fresh or roll back progress.

After restoring the private branch, inspect and restore these helpers to
/workspace/.model-kombat-env if absent. Keep the existing checkout. Recreate
missing dependencies with install.sh, then validate the actual machine with:

```bash
cd /workspace/model-kombat
source /workspace/.model-kombat-env/activate.sh
run-headless .venv/bin/python tools/cloud_check.py --smoke --gates
```

Inspect any existing job before starting. The service needs the authorized
runtime context with process visibility, local emulator sockets and private Git
push access; a restricted network/process sandbox cannot run the emulator.
After an authorized continuation request and before the existing deadline:

```bash
.venv/bin/python /workspace/.model-kombat-env/service.py start --push
.venv/bin/python /workspace/.model-kombat-env/service.py status
```

--push is authorized by this chat's user for artifacts in the private repository.
A leftover stop-after-chunk file means stop was requested: inspect before removing
it. The service never clears that flag automatically. To stop safely:

```bash
.venv/bin/python /workspace/.model-kombat-env/service.py stop
```

The double-forked service leaves the execution session, ignores SIGHUP, redirects
all standard streams, and holds an exclusive flock. Its heartbeat updates every
10 seconds with boot ID, PID/start identity, current checkpoint (null if busy),
and supervisor status. The status command checks the live identity and boot ID;
a saved JSON file alone never proves a job is running. Check advancing logs too.
Log files: .codex/logs/service.log and .codex/logs/supervisor.log.

Unexpected signal termination permits at most three guarded recovery attempts.
Recovery waits for surviving project jobs, validates the checkpoint/protected
files, and only removes a stale lock with a dead known owner. Training failures,
push failures, unknown lock owners, existing jobs, explicit stop and cutoff all
prevent blind restarting. Evaluation scheduling is retained in local
/workspace/.model-kombat-env/evaluation-schedule.json across service restarts.
Completed chunks are committed and pushed, normally about every 5-6 minutes.

This service cannot prevent Codex host/task shutdown and cannot restart itself
after that host disappears. Processes do not survive snapshots. Restart on a
restored machine requires the startup instructions; reliable unattended uptime
across cloud-task termination requires an independently managed always-on VM.
A powered-off user PC does not itself stop this cloud process.

Validation: actual detached probe continued after its launcher exited (PPID 1),
survived SIGHUP, and kept advancing. An isolated dummy supervisor killed with
SIGKILL restarted once; normal completion stopped. Live lock-owner and duplicate
job checks blocked unsafe recovery. Production training progress must be
verified separately after each service start.
