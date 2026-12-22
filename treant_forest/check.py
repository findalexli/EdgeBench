#!/usr/bin/env python3
"""Print the PR's and issue's tables from results/. usage: python3 treant_forest/check.py"""
import json
from pathlib import Path
R = Path(__file__).resolve().parent / "results"
def score(x):  # task.toml anchors, unchanged by the PR
    if x <= 5369: return 0.0
    if x <= 88189: return 20 * (x - 5369) / (88189 - 5369)
    if x <= 330195: return 20 + 60 * (x - 88189) / (330195 - 88189)
    return min(100.0, 80 + 20 * (x - 330195) / (451198 - 330195))
def span(v, f): return format(min(v), f) if min(v) == max(v) else f"{min(v):{f}}-{max(v):{f}}"
print("Full judge, outputs regenerated for each grading, n=2 per judge\n| Submission | Old raw | New raw | Old /100 | New /100 |\n|---|---|---|---|---|")
for a in ("agent1", "agent10", "agent33", "agent40", "greedy", "invalid", "starter"):
    raw = {}
    for side in ("old", "new"):
        ds = [json.loads((R / f"{side}-{a}-{i}.json").read_text()) for i in (1, 2)]
        assert all(d["valid"] and not d["timed_out"] and abs(score(d["raw_score"]) - d["score_0_100"]) < 1e-8 for d in ds)
        raw[side] = [d["raw_score"] for d in ds]
    print(f"| {a} | {span(raw['old'], '.0f')} | {span(raw['new'], '.0f')} | {span([score(x) for x in raw['old']], '.2f')} | {span([score(x) for x in raw['new']], '.2f')} |")
print("\nSame output bytes replayed under both turn caps\n| Submission | Output sets (distinct) | Old raw | New raw | Old /100 | New /100 | Gain |\n|---|---|---|---|---|---|---|")
rows = json.loads((R / "frozen.json").read_text())
for a in ("auto6-grid", "agent1", "agent10"):
    rs = [r for r in rows if r["sub"] == a]
    assert all(s == "OK" for r in rs for s, _ in r["capped"] + r["raised"])
    o, n = ([sum(v for _, v in r[k]) for r in rs] for k in ("capped", "raised"))
    print(f"| {a} | {len(rs)} ({len({r['sha'] for r in rs})}) | {span(o, '.0f')} | {span(n, '.0f')} | {span([score(x) for x in o], '.2f')} | {span([score(x) for x in n], '.2f')} | {span([score(y) - score(x) for x, y in zip(o, n)], '.2f')} |")
