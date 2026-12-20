#!/usr/bin/env python3
"""Check the November evidence reuse gate and the final patch against pinned main.
Run with Python >=3.11 from the verified repo root; optional clone path argument.
"""
from pathlib import Path
import hashlib, json, shutil, subprocess, sys, urllib.request
R=Path(__file__).resolve().parents[3]
C=Path(sys.argv[1]) if len(sys.argv)>1 else R/'.internal/upstream-sweep/astra-main/treant_forest/work/target'
MAIN='7a20928e47fb41ec2cf8da7c8a3c8259322bc434'
OLD='f92857a3db9d9d5dea274fc81d06e4abcf5bc860'
RUN='1187e2ca503d5ba3b4d23a50e7851f730a8126de'
T='edgebench/tasks/treant_forest'
def git(*args): return subprocess.check_output(['git','-C',str(C),*args])
assert git('rev-parse','HEAD').decode().strip()==MAIN
for ref in [RUN,OLD,MAIN]:
    print(ref,'task tree',git('rev-parse',ref+':'+T).decode().strip())
assert len({git('rev-parse',ref+':'+T) for ref in [RUN,OLD,MAIN]})==1
for path in ['edgebench/bases/python310','sforge/harness/score_rescale.py']:
    assert not git('diff',RUN,MAIN,'--',path)
    print(path,'unchanged since evidence source')
D=C.parent/'original'; D.mkdir(exist_ok=True)
shutil.copytree(C/T,D/T,dirs_exist_ok=True)
shutil.copytree(C/'edgebench/bases/python310',D/'edgebench/bases/python310',dirs_exist_ok=True)
for name in git('diff','--name-only',MAIN,'--',T).decode().splitlines():
    (D/name).write_bytes(git('show',MAIN+':'+name))
sys.path.insert(0,str(C))
from sforge.harness.task_spec import load_task, Benchmark
s=load_task(D/T,Benchmark(D/"edgebench","edgebench")); print('main judge_image_key',s.judge_image_key)
tags=(R/'evidence/runs/community11-treant_forest-final/result/out/tags.txt').read_text()
assert s.judge_image_key in tags
print('saved locally built image identities (config IDs, not registry manifest digests):\n'+tags.strip())
for variant,root in [('old',D),('alt',C)]:
    hashes={line.split()[-1]:line.split()[0] for line in (R/f'evidence/runs/community11-treant_forest-final/result/out/judge-{variant}.sha').read_text().splitlines()}
    for path,label in [('judge/eval_treants_forest.py','/judge/eval_treants_forest.py'),('judge/run.sh','/judge/run.sh'),('environment/workspace/tools/bin/tester','tools/bin/tester')]:
        actual=hashlib.sha256((root/T/path).read_bytes()).hexdigest()
        assert actual==hashes[label],(variant,path)
        print(variant,path,actual,'matches executed image')
patch=R/'.internal/upstream-sweep/astra-main/treant_forest/patch.diff'
subprocess.run(['git','init','-q'],cwd=D,check=True)
subprocess.run(['git','apply','--check','--verbose',str(patch)],cwd=D,check=True)
subprocess.run(['git','apply','--check',str(patch.with_name('patch-alt-rescale.diff'))],cwd=D,check=True)
subprocess.run(['git','-C',str(C),'diff','--check'],check=True)
print('both patches apply cleanly to reconstructed main; whitespace check passed')
print('patch version 2.0.0; cap 2*N*N -> 2000*N*N; replay timeout 60 -> 600 seconds')
# Public registry GET only. Keep the short-lived registry token in memory.
repo='seededge/edgebench.judge.treant_forest'; tag=s.judge_image_key.rsplit(':',1)[1]
token=json.load(urllib.request.urlopen('https://auth.docker.io/token?service=registry.docker.io&scope=repository:'+repo+':pull'))['token']
req=urllib.request.Request('https://registry-1.docker.io/v2/'+repo+'/manifests/'+tag,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.docker.distribution.manifest.v2+json, application/vnd.oci.image.manifest.v1+json'})
with urllib.request.urlopen(req) as res:
    manifest=json.load(res)
    print('public registry manifest','docker.io/'+repo+'@'+res.headers['Docker-Content-Digest'])
    print('registry config digest',manifest.get('config',{}).get('digest'))
