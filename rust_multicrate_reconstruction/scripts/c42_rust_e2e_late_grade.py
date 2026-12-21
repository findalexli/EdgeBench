#!/usr/bin/env python3
"""Real `sforge run` with a grade that outlasts 900 s: current runner vs the timeout-based drain (PR #79).

usage: c42_rust_e2e_late_grade.py [JOBS_DIR]   (default: evidence/runs of this repository)
"""
import io, json, re, sys, tarfile
from datetime import datetime
from pathlib import Path

JOBS = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3] / 'evidence/runs'
stamp = lambda line: datetime.strptime(line[:19], '%Y-%m-%d %H:%M:%S')
for arm in ('old', 'new'):
    with tarfile.open(JOBS / f'community42-rust-e2e-{arm}/result/out.tar.gz') as t:
        files = {m.name.split('out/', 1)[1]: t.extractfile(m).read().decode(errors='replace')
                 for m in t.getmembers() if m.isfile() and 'out/' in m.name}
    log = files['run/run_agent.log'].splitlines()
    stop = next(l for l in log if 'Work container processes stopped' in l)
    done = next(l for l in log if ' - Done: ' in l)
    h = json.loads(files['run/run_history.json'])
    e = h['entries'][0]
    free = min(int(l.split()[4]) for l in files['df.log'].splitlines())
    print(f"{arm} runner: main={files['head.txt'].strip()[:7]} drain: {files['runner.txt'].splitlines()[-1].strip()}")
    print(f"  waited_s={(stamp(done) - stamp(stop)).total_seconds():.0f} best_score={h['best_score']} "
          f"entry_status={e['status']} entry_score={e.get('score')} submissions={h['agent_submissions']} min_free_disk_mb={free}")
    print('  timeout warning:', any('Drain timed out' in l for l in log))
