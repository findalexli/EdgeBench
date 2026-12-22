#!/usr/bin/env bash
# Rebuild the four graded submissions from public sources.
# usage: build_submissions.sh <EdgeBench checkout> <teorth/pfr checkout> <output dir>
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); EB=$(cd "$1" && pwd); TP=$(cd "$2" && pwd); mkdir -p "$3"; OUT=$(cd "$3" && pwd)
T=edgebench/tasks/pfr_formalization/environment/se-bmk-intern
starter() { mkdir -p "$OUT/$1" && git -C "$EB" archive 7a20928 $T/pfr | tar -x -C "$OUT/$1" --strip-components=4; }
teorth() { rm -rf "$OUT/$1/se-bmk-intern/pfr/PFR"; git -C "$TP" archive 901bc69 PFR PFR.lean | tar -x -C "$OUT/$1/se-bmk-intern/pfr"; }
starter S
starter A; teorth A
cp -r "$OUT/A" "$OUT/B"; (cd "$OUT/B" && patch -s -p1 < "$HERE/B.patch")
cp -r "$OUT/A" "$OUT/C"; for f in WeakPFR Examples; do cp "$OUT/S/se-bmk-intern/pfr/PFR/$f.lean" "$OUT/C/se-bmk-intern/pfr/PFR/"; done
for s in S A B C; do tar -C "$OUT/$s" -czf "$OUT/$s.tar.gz" se-bmk-intern; done
