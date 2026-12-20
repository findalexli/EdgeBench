#!/usr/bin/env python3
"""Summarize only completed main-based same-host old/new judge comparisons."""
import hashlib,json,re,statistics
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
verified=0
for arm in ('rca','inline'):
    job=ROOT/f'evidence/runs/community40-wesnoth-{arm}'
    worker=job/'result/worker.json'
    print('JOB',job.name)
    if not worker.exists():
        print('No terminal worker record; no score claim.'); continue
    w=json.loads(worker.read_text()); print('STATUS',w['status'],'killed',w['killed'])
    assert w['status']=='exit=0' and w['killed'] is True, w
    out=job/'result/out'
    for name in ('activation.out','published-digests.txt','tags.txt','subs.sha','summary.txt'):
        p=out/name
        if p.exists(): print(name+'\n'+p.read_text().strip())
    rows={}
    for p in sorted((out/'s').glob('*.log')):
        txt=p.read_text()
        try: d=json.loads(txt[txt.index('{'):])
        except (ValueError,json.JSONDecodeError): print('UNPARSED',p.name); continue
        if not d.get('valid') or d.get('timed_out'): print('INVALID',p.name,d); continue
        submission,rep,side=p.stem.rsplit('-',2)
        raw=list((out/'sf/runs'/p.stem).rglob('judge_output.txt'))
        cases=[]
        timeouts=[]
        for q in raw:
            timeouts.extend(re.findall(r'^TIMEOUT_COUNT (\d+)$',q.read_text(errors='replace'),re.M))
            cases.extend(line for line in q.read_text(errors='replace').splitlines() if line.startswith('CASE '))
        assert timeouts == ['0'], (p.name, timeouts)
        assert len(cases)==60, (p.name,len(cases))
        wins=0; efficiency=Fraction(0)
        baseline={'multiplayer_Weldyn_Channel':16,'multiplayer_The_Freelands':15,'multiplayer_Fallenstar_Lake':20}
        for line in cases:
            m=re.fullmatch(r'CASE (\d+) (OK|WA) score=([01])  # (\S+) seed=(\d+) repeat=(\d+) turns=(\d+)',line)
            assert m, line
            if m[2]=='OK':
                wins+=1; efficiency+=min(Fraction(1),Fraction(baseline[m[4]],int(m[7])))
        expected=round(Fraction(80*wins,60)+(20*efficiency/wins if wins else 0))
        assert expected==d['score']==d['score_0_100'], (p.name,expected,d['score'])
        verified+=1
        rows.setdefault((submission,side),[]).append((d['score_0_100'],d.get('metrics'),cases))
    for side in ('old','new'):
        assert len(rows[(arm,side)])==4
        assert len(rows[('starter',side)])==1
    for (sub,side),items in sorted(rows.items()):
        scores=[x[0] for x in items]
        print(sub,side,'n=',len(scores),'scores=',scores,'mean=',round(statistics.mean(scores),3),'range=',max(scores)-min(scores))
        print('raw_metrics',json.dumps([x[1] for x in items],sort_keys=True))
        print('distinct_case_tables',len({json.dumps(x[2]) for x in items}),'case_line_counts',[len(x[2]) for x in items])

print('Accepted grades:', verified, '; each has 60 cases, no game timeouts; exact-arithmetic raw score equals normalized score.')
