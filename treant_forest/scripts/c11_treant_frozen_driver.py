#!/usr/bin/env python3
"""Inside the old treant_forest judge image. Generate complete output sets once per submission and set, freeze them, and replay the same bytes under the original tester and a tester whose only change is the turn cap (2N^2 -> 2000N^2).
Solvers run as in eval_treants_forest.py (8 at a time, 120 s limit). Replays use the judge's 60 s limit; replays that time out under the raised cap are repeated with 900 s to show what the limit hides.
auto6-grid: the auto-6 archive given only the grid part of each case, as the README says a solution reads; its existing no-candidate path runs. Replay always uses the full case.
usage: driver.py <out dir> <sets> name[:grid] ..."""
import glob, hashlib, json, os, subprocess, sys, shutil
from concurrent.futures import ThreadPoolExecutor
W = "/home/workspace/treants_forest"; CASES = sorted(glob.glob(W + "/cases/*")); TESTER = W + "/tools/bin/tester"; RAISED = "/tmp/tester_raised"
s = open(TESTER).read(); assert s.count("max_turns = N * N * 2\n") == 1
open(RAISED, "w").write(s.replace("max_turns = N * N * 2\n", "max_turns = N * N * 2000\n")); os.chmod(RAISED, 0o755)
OUT, SETS, SUBS = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
def grid_only(text):
    lines = text.split("\n"); n = int(lines[0].split()[0]); return "\n".join(lines[:n + 1]) + "\n"
def solve(a):
    sol, case, grid, outp = a
    text = open(case).read()
    if grid: text = grid_only(text)
    try:
        p = subprocess.run(["python3", sol], input=text, capture_output=True, text=True, timeout=120, cwd=W)
    except subprocess.TimeoutExpired:
        return "TLE"
    if p.returncode != 0: return "RE"
    open(outp, "w").write(p.stdout); return "OK"
def replay(a):
    tester, case, outp, limit = a
    try:
        r = subprocess.run([tester, case, outp], capture_output=True, text=True, timeout=limit)
    except subprocess.TimeoutExpired:
        return ("TLE", 0)
    for line in (r.stdout + r.stderr).splitlines():
        if "Score" in line and ("=" in line or ":" in line):
            try:
                return ("OK", int(float(line.split("=" if "=" in line else ":")[-1].strip().split()[0])))
            except (ValueError, IndexError):
                pass
    return ("WA", 0)
res = []
for spec in SUBS:
    name, _, mode = spec.partition(":"); grid = mode == "grid"
    label = name + ("-grid" if grid else "")
    for k in range(1, SETS + 1):
        d = f"{OUT}/{label}/set{k}"; os.makedirs(d, exist_ok=True)
        sol = f"/subs/{name}/solution.py"
        outs = [f"{d}/{os.path.basename(c)}.out" for c in CASES]
        with ThreadPoolExecutor(8) as ex:
            st = list(ex.map(solve, [(sol, c, grid, o) for c, o in zip(CASES, outs)]))
        row = {"sub": label, "set": k, "solve_status": st, "sha": hashlib.sha256("".join(hashlib.sha256(open(o, "rb").read()).hexdigest() if os.path.exists(o) else "-" for o in outs).encode()).hexdigest()}
        for tname, t, lim in (("capped", TESTER, 60), ("raised", RAISED, 60)):
            with ThreadPoolExecutor(8) as ex:
                row[tname] = list(ex.map(replay, [(t, c, o, lim) for c, o in zip(CASES, outs)]))
        idx = [i for i, x in enumerate(row["raised"]) if x[0] == "TLE"]
        with ThreadPoolExecutor(8) as ex:
            longr = list(ex.map(replay, [(RAISED, CASES[i], outs[i], 900) for i in idx]))
        row["raised_long"] = [row["raised"][i] for i in range(len(CASES))]
        for i, x in zip(idx, longr): row["raised_long"][i] = x
        row["caps"] = [2 * int(open(c).readline().split()[0]) ** 2 for c in CASES]
        res.append(row)
        print(label, k, sum(x[1] for x in row["capped"]), sum(x[1] for x in row["raised"]), sum(x[1] for x in row["raised_long"]), flush=True)
        json.dump(res, open(OUT + "/frozen.json", "w"))
        if k > 1: shutil.rmtree(d)
