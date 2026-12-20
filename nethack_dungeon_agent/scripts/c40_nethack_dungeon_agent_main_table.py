#!/usr/bin/env python3
"""Validate and summarize the current-main paired E2B run, including raw scores."""
import hashlib
import json
from pathlib import Path
from statistics import mean
root=Path(__file__).resolve().parents[3]
j=root/'evidence/runs/community40-nethack-main-pair'
w=json.loads((j/'result/worker.json').read_text())
print('worker status',w['status'])
assert w['status']=='exit=0'
o=j/'result/out'
print('old registry digest', (o/'old-digest.json').read_text().strip())
print((o/'tags.txt').read_text().strip())
print('candidate patch sha256',hashlib.sha256((j/'pr.patch').read_bytes()).hexdigest())
print('same submission hashes', (o/'subs.sha').read_text().strip())
bot_means={}
for a in ['bot','nodown','starter']:
 for side in ['old','new']:
  rows=[]
  for i in range(1,4):
   p=o/f'sf/runs/{a}-{i}-{side}/nethack_dungeon_agent/submissions/manual-1/report.json'
   d=json.loads(p.read_text())
   assert d['valid'] and not d['timed_out'] and d['metrics']['eval_exit_code']==0
   cases=[x['score'] for x in d['details'] if x['name'].startswith('case_')]
   assert len(cases)==20 and abs(mean(cases)-d['score'])<1e-8
   assert abs(d['score']/10-d['score_0_100'])<1e-8
   rows.append(d)
  raw=[d['score'] for d in rows]; v=[d['score_0_100'] for d in rows]
  if a=='bot': bot_means[side]=mean(v)
  print(f'{a} {side} n={len(v)} raw={raw}; normalized={v}; mean={mean(v):.3f}; spread={max(v)-min(v):.3f}')
print(f'Gameplay bot sampled mean change: {bot_means["new"]-bot_means["old"]:+.3f} points; 18 total reports.')
print('PASS: all paired reports valid; raw-to-normalized scores checked.')
