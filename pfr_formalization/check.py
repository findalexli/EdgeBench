#!/usr/bin/env python3
"""Print the PR's old-vs-new table from results/. usage: python3 pfr_formalization/check.py"""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parent / "results"
print("| Submission | Old | New | Old remaining_bad / type_changed | New remaining_bad / type_changed |\n|---|---|---|---|---|")
for s in "SACB":
    raw, cnt = [], []
    for side in ("old", "new"):
        d = json.loads((R / f"{side}-{s}.json").read_text()); assert d["valid"] and not d["timed_out"]
        g = lambda k: int((re.search(k + r"=(\d+)", d["summary"]) or [0, 0])[1])
        assert abs(g("repaired") / 423 - d["raw_score"]) < 1e-12
        raw.append(f"{d['raw_score']:.6f} ({g('repaired')}/423)"); cnt.append(f"{g('remaining_bad')} / {g('type_changed')}")
    print(f"| {s} | {raw[0]} | {raw[1]} | {cnt[0]} | {cnt[1]} |")
