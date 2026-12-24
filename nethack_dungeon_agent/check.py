#!/usr/bin/env python3
"""Print the PR's tables from results/. usage: python3 nethack_dungeon_agent/check.py"""
import json
from pathlib import Path
from statistics import mean
R = Path(__file__).resolve().parent / "results"
def score(p):
    d = json.loads(p.read_text()); c = [x["score"] for x in d["details"] if x["name"].startswith("case_")]
    assert d["valid"] and len(c) == 20 and abs(mean(c) - d["score"]) < 1e-8
    return d["score"] / 10
print("| Submission | Old /100 (3 runs) | mean | New /100 (3 runs) | mean |\n|---|---|---|---|---|")
for a in ("bot", "nodown", "starter"):
    c = []
    for side in ("old", "new"):
        v = [score(R / f"{side}-{a}-{i}.json") for i in (1, 2, 3)]; c += [", ".join(f"{x:.3f}" for x in v), f"{mean(v):.3f}"]
    print(f"| {a} | " + " | ".join(c) + " |")
print("\nBot by system date (3 runs per cell)\n| Date | Seeds only | Seeds and pinned clock (the PR) |\n|---|---|---|")
for date in ("neutral", "new", "full", "fri13", "night", "midnight"):
    c = [", ".join(f"{score(R / 'dates' / f'bot-{side}-{date}-{i}.json'):.2f}" for i in (1, 2, 3)) for side in ("so", "pin")]
    print(f"| {date} | {c[0]} | {c[1]} |")

print('\nFull `sforge run` with Claude Code 2.1.301 and claude-opus-5-5 (25 min), then its best submission regraded')
import json as _j, os as _o
_d = _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), 'e2e')
_s = lambda n: f"{_j.load(open(f'{_d}/{n}.json'))['score_0_100']:.3f}"
print('in the run:', ', '.join(f'{r} {_s("run-" + r)}' for r in ('agent-1', 'auto-1', 'agent-2', 'auto-2')))
for _k in ('old', 'new'): print(_k, 'judge:', ', '.join(_s(f'{_k}-opus-{i}') for i in (1, 2, 3)))
