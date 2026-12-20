#!/usr/bin/env python3
"""Check whether November evidence can be reused for current main; no native execution."""
import io
import tarfile
import tempfile
import subprocess
import sys
from pathlib import Path
repo=Path(sys.argv[1]).resolve()
task='edgebench/tasks/nethack_dungeon_agent'
main='7a20928e47fb41ec2cf8da7c8a3c8259322bc434'
def git(*args):
    return subprocess.check_output(['git','-C',str(repo),*args], text=True).strip()
assert git('rev-parse','HEAD')==main
print('main',main)
for ref in ['f92857a','1187e2ca503d5ba3b4d23a50e7851f730a8126de',main]:
    print(ref,'task tree',git('rev-parse',f'{ref}:{task}'))
    print(ref,'base tree',git('rev-parse',f'{ref}:edgebench/bases/python310'))
assert git('rev-parse',f'f92857a:{task}')==git('rev-parse',f'{main}:{task}')
assert git('rev-parse',f'1187e2ca503d5ba3b4d23a50e7851f730a8126de:{task}')==git('rev-parse',f'{main}:{task}')
sys.path.insert(0,str(repo))
from sforge.harness.task_spec import load_task
with tempfile.TemporaryDirectory(prefix="c40-nethack-") as tmp:
    data=subprocess.check_output(['git','-C',str(repo),'archive',main,task,'edgebench/bases','edgebench/benchmark.toml'])
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        archive.extractall(tmp,filter='data')
    spec=load_task(Path(tmp)/task)
    print('judge_image_key',spec.judge_image_key)
    assert spec.judge_image_key.endswith(':20502fd3ff48')
print('PASS: unchanged task tree and judge image key; historical current-judge comparison eligible for reuse.')
