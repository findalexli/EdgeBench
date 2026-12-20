#!/usr/bin/env python3
"""Check the main-based candidate's provenance and patch applicability without Docker."""
from pathlib import Path
import ast,hashlib,subprocess,tomllib,tempfile,sys
root=Path(__file__).resolve().parents[3]
dest=root/'.internal/upstream-sweep/astra-main/wesnoth_tactical_ai'; repo=dest/'work/EdgeBench'
sha='7a20928e47fb41ec2cf8da7c8a3c8259322bc434'; task='edgebench/tasks/wesnoth_tactical_ai'
def git(*args): return subprocess.check_output(['git',*args],cwd=repo)
assert git('rev-parse','HEAD').decode().strip()==sha
print('upstream',sha)
sys.path.insert(0,str(repo))
from sforge.harness.task_spec import load_task
print('final_judge_image_key',load_task(repo/task).judge_image_key)
old=tomllib.loads(git('show',f'{sha}:{task}/task.toml').decode()); new=tomllib.loads((repo/task/'task.toml').read_text())
print('version',old['version'],'->',new['version'])
print('score',new['score']); assert old['score']==new['score']
assert git('diff',sha,'--',task+'/environment')==b''
print('work environment unchanged')
assert 'if rawget(_G, "io") then' in (repo/task/'judge/eval_wesnoth.py').read_text()
print('upstream Lua-loading correction retained')
for p in (repo/task/'judge').glob('*.py'): ast.parse(p.read_text())
subprocess.run(['git','diff','--check'],cwd=repo,check=True)
with tempfile.TemporaryDirectory(dir=dest/'work') as d:
 subprocess.run(['git','init','-q',d],check=True)
 subprocess.run(['git','archive',sha,task],cwd=repo,stdout=open(Path(d)/'base.tar','wb'),check=True)
 import tarfile
 with tarfile.open(Path(d)/'base.tar') as tar: tar.extractall(d,filter='data')
 subprocess.run(['git','apply','--check',str(dest/'patch.diff')],cwd=d,check=True)
    # Cloud jobs use the executable patch; release metadata and a version comment differ.
 subprocess.run(['git','apply',str(root/'evidence/runs/community40-wesnoth-rca/pr.patch')],cwd=d,check=True)
 for name in ('eval_wesnoth.py','grade.py','seeded_random_device.c'):
  assert (Path(d)/task/'judge'/name).read_bytes()==(repo/task/'judge'/name).read_bytes(), name
 def executable_dockerfile(p):
  return '\n'.join(l for l in p.read_text().splitlines() if not l.lstrip().startswith('#'))
 assert executable_dockerfile(Path(d)/task/'judge/Dockerfile')==executable_dockerfile(repo/task/'judge/Dockerfile')
print('cloud candidate matches final executable judge files and Dockerfile instructions')
print('patch applies cleanly; Python syntax and diff whitespace pass')
print('patch_sha256',hashlib.sha256((dest/'patch.diff').read_bytes()).hexdigest())
print('November task changed:',git('diff','--name-only','f92857a3db9d9d5dea274fc81d06e4abcf5bc860',sha,'--',task).decode().strip())
