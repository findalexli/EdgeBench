#!/usr/bin/env python3
"""treant_forest: old judge, this PR's judge (new) and the raised-cap alternative (alt) on one worker, judge_local.py, 4 CPUs 8g, solvers re-run for each grading. Raw and 0..100 from the job; judge file hashes compared."""
import glob, json, os, re, statistics as st
J = "evidence/runs/community11-treant_forest-final"
print("job status", json.load(open(J + "/result/worker.json"))["status"])
R = {}
for f in sorted(glob.glob(J + "/result/out/g/*.json")):
    m = re.match(r"(old|new|alt)-(\w+)-p(\d)", os.path.basename(f)); d = json.load(open(f))
    R.setdefault((m.group(2), m.group(1)), []).append((d["raw_score"], d["score_0_100"], d["summary"][:60], d["valid"], d["runtime_s"]))
print("| Submission | n | Old raw | Old 0..100 | New raw | New 0..100 | Alt raw | Alt 0..100 |"); print("|---|---|---|---|---|---|---|---|")
r = lambda v, f: (f"{min(v):{f}}-{max(v):{f}}" if max(v) != min(v) else f"{v[0]:{f}}")
for a in ("agent10", "agent1", "agent33", "agent40", "greedy", "invalid", "starter"):
    c = []
    for s in ("old", "new", "alt"):
        x = R[a, s]; assert all(y[3] for y in x), (a, s); c += [r([y[0] for y in x], ".0f"), r([y[1] for y in x], ".2f")]
    print(f"| {a} | {len(R[a,'old'])} | " + " | ".join(c) + " |")
print("nonOK summaries in alt:", {a: [y[2] for y in R[a, "alt"] if "Failed" in y[2]] for a in ("agent10", "agent1", "agent33", "agent40")})
print("max runtime s:", {s: max(y[4] for k, v in R.items() if k[1] == s for y in v) for s in ("old", "new", "alt")})
h = lambda n: open(f"{J}/result/out/judge-{n}.sha").read()
print("--- hash differences old vs new"); o, n, al = h("old").splitlines(), h("new").splitlines(), h("alt").splitlines()
print([b for a, b in zip(o, n) if a != b]); print("--- old vs alt"); print([b for a, b in zip(o, al) if a != b])
