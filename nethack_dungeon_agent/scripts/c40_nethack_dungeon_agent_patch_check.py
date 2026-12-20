#!/usr/bin/env python3
"""Check final patch applicability, scope, syntax and runtime equality to tested patch."""
import ast, hashlib, io, re, subprocess, sys, tarfile, tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[3]
d=root/'.internal/upstream-sweep/astra-main/nethack_dungeon_agent'
r=d/'work/EdgeBench'
base='7a20928e47fb41ec2cf8da7c8a3c8259322bc434'
task='edgebench/tasks/nethack_dungeon_agent'
patch=d/'patch.diff'
tested=root/'evidence/runs/community40-nethack-main-pair/pr.patch'
data=subprocess.check_output(['git','-C',str(r),'archive',base,task])
with tempfile.TemporaryDirectory(prefix='c40-nethack-check-') as tmp:
 dirs=[]
 for name,p in [('tested',tested),('final',patch),('historical',root/'evidence/runs/community11-nethack_dungeon_agent-dates/pr.patch')]:
  target=Path(tmp)/name; target.mkdir(); dirs.append(target)
  with tarfile.open(fileobj=io.BytesIO(data)) as t: t.extractall(target,filter='data')
  subprocess.run(['git','apply','--check',str(p)],cwd=target,check=True)
  subprocess.run(['git','apply',str(p)],cwd=target,check=True)
 for a in sorted((dirs[0]/task).rglob('*')):
  if not a.is_file(): continue
  rel=a.relative_to(dirs[0]); b=dirs[1]/rel
  if a.name=='NOTES.md': continue
  assert a.read_bytes()==b.read_bytes(),rel
  if a.suffix=='.py': ast.parse(b.read_text())
 for name in ['judge/eval_nethack.py','environment/workspace/agent.py']:
  assert (dirs[1]/task/name).read_bytes()==(dirs[2]/task/name).read_bytes(),name
 def c_tokens(p):
  return re.sub(r'\s+', '', re.sub(r'/\*.*?\*/', '', p.read_text(), flags=re.S))
 assert c_tokens(dirs[1]/task/'judge/pin_clock.c')==c_tokens(dirs[2]/task/'judge/pin_clock.c')
 print('PASS: historical and current candidate evaluator/starter match; clock C differs only in comments/whitespace.')
 print('PASS: final patch applies to pinned main; only NOTES differs from the E2B-tested candidate.')
 print('PASS: candidate Python syntax; runtime sources and Dockerfile match tested patch exactly.')
print('patch sha256',hashlib.sha256(patch.read_bytes()).hexdigest())

sys.path.insert(0,str(r))
from sforge.harness.task_spec import load_task
spec=load_task(r/task)
print('final judge_image_key',spec.judge_image_key)
assert spec.judge_image_key=='edgebench.judge.nethack_dungeon_agent:33f455dde565'
print('version',spec.version)
