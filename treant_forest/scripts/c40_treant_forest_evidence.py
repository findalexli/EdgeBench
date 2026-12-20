#!/usr/bin/env python3
"""Recompute paired evidence from saved November raw results; no native work."""
from pathlib import Path
from fractions import Fraction as F
import json
import hashlib
R=Path(__file__).resolve().parents[3]
def score(raw):
    if raw<=5369: return F(0)
    if raw<=88189: return F(20*(raw-5369),88189-5369)
    if raw<=330195: return 20+F(60*(raw-88189),330195-88189)
    return min(F(100),80+F(20*(raw-330195),451198-330195))
def span(xs):
    return f'{min(xs):.2f}' if min(xs)==max(xs) else f'{min(xs):.2f}–{max(xs):.2f}'
for job in ['community11-treant_forest-frozen','community11-treant_forest-final']:
    p=R/'evidence/runs'/job/'result'
    assert json.loads((p/'worker.json').read_text())['status']=='exit=0'
    assert (p/'out/exit_code').read_text().strip()=='0'
    print(job,'exit=0; collected results verified')
p=R/'evidence/runs/community11-treant_forest-frozen/result/out/frozen/frozen.json'
print('frozen.json sha256',hashlib.sha256(p.read_bytes()).hexdigest())
rows=json.loads(p.read_text())
print('| Frozen submission | n (distinct) | Old raw | Raised raw | Old score | Raised score | Paired gain |')
print('|---|---|---|---|---|---|---|')
for sub in dict.fromkeys(r['sub'] for r in rows):
    rs=[r for r in rows if r['sub']==sub]
    for r in rs:
        assert all(s=='OK' for s in r['solve_status'])
        assert all(s=='OK' for s,v in r['capped']+r['raised'])
        assert r['raised']==r['raised_long']
    old=[sum(v for s,v in r['capped']) for r in rs]
    new=[sum(v for s,v in r['raised']) for r in rs]
    print(f'| {sub} | {len(rs)} ({len({r["sha"] for r in rs})}) | {min(old)}–{max(old)} | {min(new)}–{max(new)} | {span(list(map(float,map(score,old))))} | {span(list(map(float,map(score,new))))} | {span([float(score(b)-score(a)) for a,b in zip(old,new)])} |')
print('cap',sum(rows[0]['caps']),'cases',len(rows[0]['caps']),'score',float(score(sum(rows[0]['caps']))))
for key in ['capped','raised']:
    a=[sum(v for s,v in r[key]) for r in rows if r['sub']=='agent1']
    b=[sum(v for s,v in r[key]) for r in rows if r['sub']=='agent10']
    print(key,'agent1 > agent10',sum(x>y for x in a for y in b),'/',len(a)*len(b))
print('\nFull judge: regenerated outputs, same submission archives and host; n per judge')
p=R/'evidence/runs/community11-treant_forest-final/result/out'
print('| Submission | n | Old raw | Raised raw | Old score | Raised score |')
print('|---|---|---|---|---|---|')
for sub in ['agent1','agent10','greedy','invalid','starter']:
    data={k:[json.loads(f.read_text()) for f in sorted((p/'g').glob(f'{k}-{sub}-p*.json'))] for k in ['old','alt']}
    assert len(data['old'])==len(data['alt'])==2
    for ds in data.values():
        for d in ds:
            assert d['valid']
            assert abs(float(score(d['raw_score']))-d['score_0_100'])<1e-8
    print('|',sub,'| 2 |',' | '.join(span([d[field] for d in data[k]]) for field in ['raw_score','score_0_100'] for k in ['old','alt']),'|')
print('raised maximum full judge runtime',max(json.loads(f.read_text())['runtime_s'] for f in (p/'g').glob('alt-*.json')))
print('scale-only alternative: lower 5369 upper 92304; raw unchanged')
for raw in [3418,17960,88189,90046,91007,92304]:
    print(raw,float(score(raw)),float(max(F(0),min(F(100),F(100*(raw-5369),92304-5369)))))
print('exact alternative map: old <= 20: old * 414100/86935; old > 20: 8282000/86935 + (old-20)*2420060/521610')
