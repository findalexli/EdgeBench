#!/usr/bin/env python3
"""rust_multicrate_reconstruction 1.0.0 vs 1.1.0 on main 7a20928: scores, per-crate counts, disk and image checks.

A grade counts only if the worker never ran out of disk (Cargo then reports a false compile failure).
usage: c42_rust_multicrate_table.py [JOBS_DIR]   (default: evidence/runs of this repository)
"""
import json, sys, tarfile
from pathlib import Path

JOBS = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3] / 'evidence/runs'
USED = {'starter': 'starter-derived', 'agent5': 'pair-agent5', 'reference': 'ref-noinc'}
DISCARDED = {'pair-starter': 'starter', 'pair-reference': 'reference', 'ref-derived': 'reference'}

def load(job):
    with tarfile.open(JOBS / f'community42-rust-{job}/result/out.tar.gz') as t:
        return {m.name.split('out/', 1)[1]: t.extractfile(m).read().decode(errors='replace')
                for m in t.getmembers() if m.isfile() and 'out/' in m.name}

def grade(files, arm, sub):
    d = json.loads(files[f'g/{arm}-{sub}.json'])
    crates = {c['crate']: (c['passed'], c['total'], c['status']) for c in d['result']['metrics']['crates']}
    return d, crates

minfree = lambda f: min(int(l.split()[4]) for l in f['df.log'].splitlines())
kept = {}
for sub, job in USED.items():
    f = load(job); assert f['head.txt'].strip().startswith('7a20928'); assert minfree(f) > 500, (job, minfree(f))
    (o, oc), (n, nc) = grade(f, 'old', sub), grade(f, 'new', sub); kept[sub] = (oc, nc)
    assert o['valid'] and n['valid'] and not o['timed_out'] and not n['timed_out']
    print(f"{sub}: old {o['raw_score']} -> new {n['raw_score']} (+{n['raw_score'] - o['raw_score']:.4f}); "
          f"seconds {o['runtime_s']} / {n['runtime_s']}; min_free_disk_mb={minfree(f)}; job={job}")
    for c in oc:
        if oc[c] != nc[c]: print(f'   {c}: {oc[c][0]}/{oc[c][1]} {oc[c][2]} -> {nc[c][0]}/{nc[c][1]} {nc[c][2]}')
    lost = [c for c in oc if nc[c][0] < oc[c][0]]; print('   crates that lost passes:', lost or 'none')
for job, sub in DISCARDED.items():
    f = load(job); n, nc = grade(f, 'new', sub)
    diff = [c for c in nc if nc[c] != kept[sub][1][c]]
    print(f"discarded {job}: new {n['raw_score']}, min_free_disk_mb={minfree(f)}; crates that differ from the kept run: {diff}")
i = load('identity'); print('source-built judge vs published judge + changed files:', i['diff.txt'].strip(), '|', i['counts.txt'].split('\n')[0].strip())
a = i['judge-inventory.txt'].split()[0]
print('same /judge inventory in the derived-image runs:', all(load(j)['judge-inventory.txt'].split()[0] == a for j in ('starter-derived', 'ref-noinc')))
