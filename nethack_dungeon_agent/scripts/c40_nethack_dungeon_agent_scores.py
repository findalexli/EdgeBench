#!/usr/bin/env python3
"""Recompute historical same-host observations; current-main reuse requires identity evidence."""
import json
from pathlib import Path
from statistics import mean
root = Path(__file__).resolve().parents[3]
job = root / "evidence/runs/community11-nethack_dungeon_agent-dates/result"
assert json.loads((job / "worker.json").read_text())["status"] == "exit=0"
print("Historical observations; not a fresh current-main grading.")
print((job / "out/tags.txt").read_text())
for agent, n in [("bot", 12), ("nodown", 6), ("starter", 6)]:
    for side in ["old", "new"]:
        scores=[]; raw=[]
        for i in range(1,n+1):
            p=job / f"out/sf/runs/{agent}-{i}-{side}/nethack_dungeon_agent/submissions/manual-1/report.json"
            d=json.loads(p.read_text())
            assert d["valid"] and not d["timed_out"]
            cases=[c["score"] for c in d["details"] if c["name"].startswith("case_")]
            assert len(cases)==20
            assert abs(mean(cases)-d["score"])<1e-8
            assert abs(d["score"]/10-d["score_0_100"])<1e-8
            raw.append(d["score"]); scores.append(d["score_0_100"])
        print(f"{agent} {side}: n={n}; raw range={min(raw):.3f}..{max(raw):.3f}; normalized range={min(scores):.3f}..{max(scores):.3f}; mean={mean(scores):.3f}; spread={max(scores)-min(scores):.3f}")
for date in ["neutral", "full", "fri13", "night", "midnight", "new"]:
    for side in ["so", "pin"]:
        vals=[]
        for i in range(1,4):
            d=json.loads((job / f"out/dg/bot-{side}-{date}-{i}.json").read_text())
            assert d["valid"]
            vals.append(d["score"]/10)
        print(f"date={date} side={side} n=3 normalized={vals}")
