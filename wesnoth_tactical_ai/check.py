#!/usr/bin/env python3
"""Recompute every score from the raw games in results/ and print the PR's table. usage: python3 wesnoth_tactical_ai/check.py"""
import json, re
from fractions import Fraction as F
from pathlib import Path
R = Path(__file__).resolve().parent / "results"
PAR = {"multiplayer_Weldyn_Channel": 16, "multiplayer_The_Freelands": 15, "multiplayer_Fallenstar_Lake": 20}
def grade(name):
    d = json.loads((R / f"{name}.json").read_text()); t = (R / f"{name}.games.txt").read_text()
    games = re.findall(r"^CASE \d+ (OK|WA) score=[01]  # (\S+) seed=\d+ repeat=\d+ turns=(\d+)$", t, re.M)
    assert d["valid"] and len(games) == 60 and re.findall(r"^TIMEOUT_COUNT (\d+)$", t, re.M) == ["0"]
    won = [min(F(1), F(PAR[m], int(n))) for r, m, n in games if r == "OK"]
    s = round(F(80 * len(won), 60) + (20 * sum(won) / len(won) if won else 0))
    assert s == d["score_0_100"], name
    return s, tuple(l for l in t.splitlines() if l.startswith("CASE "))
print("| Submission | Old | New | Distinct game tables, old / new |\n|---|---|---|---|")
for a, runs in (("rca", "1234"), ("inline", "1234"), ("starter", ("rca", "inline"))):
    g = {s: [grade(f"{s}-{a}-{i}") for i in runs] for s in ("old", "new")}
    print(f"| {a} | " + " | ".join(", ".join(str(x[0]) for x in g[s]) for s in ("old", "new")) + " | " + " / ".join(str(len({x[1] for x in g[s]})) for s in ("old", "new")) + " |")
