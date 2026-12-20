#!/usr/bin/env python3
"""Run inside the E2B job: verify missing repeatability libraries invalidate grades."""
import json,subprocess
from pathlib import Path
image=Path('/job/out/tags.txt').read_text().splitlines()[0].split()[3]
for missing in ('/judge/libseeded_random_device.so','/judge/lua/liblua5.4-c++.so.0'):
    code=f'''import os,subprocess,json
os.unlink({missing!r})
r=subprocess.run(['python3','/judge/grade.py'],capture_output=True,text=True)
d=json.load(open('/opt/sforge/result.json'))
assert d['valid'] is False and d['score'] is None, d
assert 'judge libraries for repeatable games did not load' in r.stdout
print(json.dumps({{'missing':{missing!r},'valid':d['valid'],'score':d['score']}}))
'''
    r=subprocess.run(['docker','run','--rm','--network','none','--memory','256m','--entrypoint','python3',image,'-c',code],capture_output=True,text=True,check=True)
    print(r.stdout.strip())
