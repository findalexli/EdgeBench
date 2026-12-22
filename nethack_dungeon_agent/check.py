#!/usr/bin/env python3
"""Print the PR's and issue's tables from results/. usage: python3 nethack_dungeon_agent/check.py"""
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
print("\nEarlier job with the same old judge (the issue's numbers)\n| Submission | Runs per judge | Old range (mean) | New range (mean) |\n|---|---|---|---|")
for a, n in (("bot", 12), ("nodown", 6), ("starter", 6)):
    c = []
    for side in ("old", "new"):
        v = [score(R / "earlier" / f"{side}-{a}-{i}.json") for i in range(1, n + 1)]; c.append(f"{min(v):.3f}-{max(v):.3f} ({mean(v):.3f})")
    print(f"| {a} | {n} | {c[0]} | {c[1]} |")
print("\nBot by system date (3 runs per cell)\n| Date | Seeds only | Seeds and pinned clock (the PR) |\n|---|---|---|")
for date in ("neutral", "new", "full", "fri13", "night", "midnight"):
    c = [", ".join(f"{score(R / 'dates' / f'bot-{side}-{date}-{i}.json'):.2f}" for i in (1, 2, 3)) for side in ("so", "pin")]
    print(f"| {date} | {c[0]} | {c[1]} |")
