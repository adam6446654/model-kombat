import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
sys.path.insert(0, '/workspace/.model-kombat-env')
import service

mode=sys.argv[1]
if mode=='launch-probe':
    target=Path('/workspace/.model-kombat-env/detachment-probe.json')
    target.unlink(missing_ok=True)
    code='''import json,os,time
from pathlib import Path
p=Path('/workspace/.model-kombat-env/detachment-probe.json')
for tick in range(30):
 p.write_text(json.dumps(dict(pid=os.getpid(),ppid=os.getppid(),sid=os.getsid(0),tick=tick)))
 time.sleep(1)
'''
    service.detached([sys.executable,'-c',code],'/workspace/.model-kombat-env/detachment-probe.log')
    print('Probe launcher exited. Verify ticking child in a separate command.')
else:
    import cloud_check
    with tempfile.TemporaryDirectory(prefix='service-recovery-',dir='/workspace') as base:
        root=Path(base); local=root/'runtime';local.mkdir();(local/'bin').mkdir()
        (root/'.codex/logs').mkdir(parents=True)
        (root/'rig/models').mkdir(parents=True)
        (local/'bin/run-headless').write_text('#!/bin/sh\nexec "$@"\n')
        (local/'bin/run-headless').chmod(0o755)
        (local/'supervise.py').write_text('''import json,os,signal
from pathlib import Path
p=Path(__file__).parent
counter=p/'count'
n=int(counter.read_text())+1 if counter.exists() else 1
counter.write_text(str(n))
(p/'supervisor-status.json').write_text(json.dumps(dict(state='training' if n==1 else 'finished after final evaluation')))
if n==1: os.kill(os.getpid(),signal.SIGKILL)
''')
        service.LOCAL=local;service.ROOT=root;service.HEARTBEAT=local/'heartbeat.json';service.STOP=local/'stop'
        cloud_check.verify=lambda:None
        service.run(False)
        assert (local/'count').read_text()=='2'
        record=json.loads(service.HEARTBEAT.read_text())
        assert record['state']=='stopped' and record['restarts']==1 and record['returncode']==0,record
        print('External SIGKILL recovery passed in an isolated dummy workload; normal completion was not restarted.')
        (root/'.codex/job.lock').write_text(json.dumps(dict(pid=os.getpid())))
        try: service.recover_lock()
        except RuntimeError: print('Live lock-owner protection passed.')
        else: raise AssertionError('Live lock wrongly removed')
