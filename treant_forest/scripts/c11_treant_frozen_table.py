#!/usr/bin/env python3
"""treant_forest: frozen output sets replayed under the original and raised-cap testers (community11-treant_forest-frozen), and the exact old -> new scale map.
Normalization uses upstream's score_rescale with the anchors in task.toml (old) and the patch (new)."""
import json, statistics as st, sys
sys.path.insert(0, sys.argv[1])
from sforge.harness.score_rescale import parse_rescale_spec, rescale_score
OLD = parse_rescale_spec(dict(kind="piecewise_max", baseline=5369.0, rank30=88189.0, rank1=330195.0, super_anchor=451198.0))
NEW = parse_rescale_spec(dict(kind="linear", lower=5369.0, upper=92304.0))
rows = json.load(open("evidence/runs/community11-treant_forest-frozen/result/out/frozen/frozen.json"))
w = json.load(open("evidence/runs/community11-treant_forest-frozen/result/worker.json"))["status"]
print("job status", w)
t = lambda r, k: sum(x[1] for x in r[k])
for sub in dict.fromkeys(r["sub"] for r in rows):
    rs = [r for r in rows if r["sub"] == sub]
    print(f"\n{sub}: n={len(rs)} frozen output sets, distinct sets {len({r['sha'] for r in rs})}, unique sum of caps {sum(rs[0]['caps'])}")
    for r in rs:
        c, a, l = t(r, "capped"), t(r, "raised"), t(r, "raised_long")
        at = sum(x[1] == y for x, y in zip(r["capped"], r["caps"]))
        over = sum(x[1] > y for x, y in zip(r["raised_long"], r["caps"]))
        tle = sum(x[0] == "TLE" for x in r["raised"]); tl = sum(x[0] != "OK" for x in r["raised_long"]); cb = sum(x[0] != "OK" for x in r["capped"])
        print(f"  set{r['set']} {r['sha'][:8]} solve_nonOK {sum(s != 'OK' for s in r['solve_status'])} capped raw {c} old {rescale_score(OLD,c):.4f} new {rescale_score(NEW,c):.4f} (nonOK {cb}, at cap {at}/50) | raised raw {a} old-anchors {rescale_score(OLD,a):.4f} (60 s TLE {tle}) | raised 900 s raw {l} old-anchors {rescale_score(OLD,l):.4f} (nonOK {tl}, above cap {over}/50), gain vs capped {rescale_score(OLD,l)-rescale_score(OLD,c):+.4f}")
    g = [rescale_score(OLD, t(r, "raised")) - rescale_score(OLD, t(r, "capped")) for r in rs]
    print(f"  paired gain with 60 s replay limit, old anchors: mean {st.mean(g):.4f} min {min(g):.4f} max {max(g):.4f}")
    g = [rescale_score(OLD, t(r, "raised_long")) - rescale_score(OLD, t(r, "capped")) for r in rs]
    print(f"  paired gain with 900 s replay limit, old anchors: mean {st.mean(g):.4f} min {min(g):.4f} max {max(g):.4f}")
a1 = [r for r in rows if r["sub"] == "agent1"]; a10 = [r for r in rows if r["sub"] == "agent10"]
if a1 and a10:
    for k in ("capped", "raised", "raised_long"):
        x = [t(r, k) for r in a1]; y = [t(r, k) for r in a10]
        print(f"\norder {k}: agent1 raw {x} agent10 raw {y}; agent1 above agent10 in {sum(p > q for p in x for q in y)} of {len(x)*len(y)} pairs of sets")
print("\nexact map old -> new (raw unchanged): raw <= 88189: new = old x 414100/86935 =", 414100 / 86935, "; raw > 88189: new = 100*(88189-5369)/86935 + (old-20) x 242006*100/(60*86935) =", 100 * 82820 / 86935, "+ (old-20) x", 242006 * 100 / (60 * 86935))
for raw in (0, 3418, 5369, 17960, 88189, 90046, 91007, 92030, 92304):
    print(f"  raw {raw}: old {rescale_score(OLD,raw):.4f} new {rescale_score(NEW,raw):.4f}")
