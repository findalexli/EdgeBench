#!/usr/bin/env python3
"""nethack_dungeon_agent: what differs between the patch graded in the jobs and the final patch.diff. argv: tested patch, final patch."""
import re, sys
def files(p):
    out, cur = {}, None
    for line in open(p, encoding="utf8"):
        m = re.match(r"diff --git a/(\S+) ", line)
        if m:
            cur = m.group(1); out[cur] = []; continue
        if line.startswith(("+++", "---", "@@", "index ", "new file")):
            continue
        if line[:1] in "+-":
            out[cur].append(line.rstrip("\n"))
    return out
a, b = files(sys.argv[1]), files(sys.argv[2])
for f in sorted(set(a) | set(b)):
    x, y = a.get(f, []), b.get(f, [])
    print(("same     " if x == y else "CHANGED  ") + f)
    if x != y:
        for l in sorted(set(y) ^ set(x)):
            if not f.endswith("NOTES.md"):
                print("    ", l[:120])
        if f.endswith("NOTES.md"):
            print("     (documentation only)")
