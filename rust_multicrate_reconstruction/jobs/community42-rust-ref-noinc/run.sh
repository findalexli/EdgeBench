#!/bin/bash
# rust_multicrate_reconstruction on main: published 1.0.0 judge, then that image with only the PR's changed files (see the identity job); same archive, one host, official task.toml limits. Both judges also get CARGO_INCREMENTAL=0, only to fit this worker's disk.
source /job/common.sh
OLD=docker.io/seededge/edgebench.judge.rust_multicrate_reconstruction@sha256:d33d722558a34c6eeda9f8e5e64fa81a315d15a6155d4a29ad9e1184e400ce15
sed -e 's/"result_found": bool(result), "log_tail": log\[-3000:\]}/"result_found": bool(result), "log_tail": log[-3000:], "result": result, "log": log[-400000:]}/' -e 's/if k != "log_tail"}/if k not in ("log_tail", "log", "result")}/' repo/tools/judge_local.py > jl.py
grep -q '"log": log' jl.py || { say jl-patch-failed; exit 9; }
docker pull -q $OLD >$O/pull.txt 2>&1 || { say pull-failed; exit 3; }
docker image inspect $OLD --format 'old {{.Id}} {{.RepoDigests}}' >$O/tags.txt; say pulled
NAME=$(cat /job/subs/name)
if [ "$NAME" = reference ]; then
  # Upstream CAS v1.0.0 bodies with the hidden tests removed; built on the worker only, not copied to out/.
  mkdir -p ref/up ref/w; tar -xzf subs/reference-overlay.tgz -C ref/up; cid=$(docker create $OLD true)
  docker cp $cid:/judge/bundle/cas_rust_benchmark/workspace/agent-start ref/w/start >/dev/null; docker cp $cid:/judge/bundle/cas_rust_benchmark/judge/hidden-tests/hidden-sources ref/w/hs >/dev/null; docker rm -f $cid >/dev/null
  ( cd subs && /job/v/bin/python build_sub.py reference /job/ref/w/start /job/ref/up /job/ref/w/hs /job/ref/sub/agent-start ) >$O/build_sub.log 2>&1 || { say build-sub-failed; tail -5 $O/build_sub.log; exit 8; }
  rm -rf ref/w ref/up; ( cd ref/sub && find agent-start -type f | LC_ALL=C sort | xargs sha256sum | sha256sum ) >$O/reference.sha
  tar --sort=name --mtime=@0 -czf ref/reference.tar.gz -C ref/sub agent-start; rm -rf ref/sub; ARG="--archive /job/ref/reference.tar.gz"
elif [ "$NAME" = starter ]; then ARG=--empty; else ARG="--archive /job/subs/$NAME.tar.gz"; fi
sha256sum subs/*.gz ref/*.gz >$O/subs.sha 2>/dev/null
grade(){ ( cd repo && /job/v/bin/python /job/jl.py --task-dir edgebench/tasks/$T --image $2 $ARG --out $O/g/$1-$NAME.json ) >$O/g/$1-$NAME.stdout 2>&1; local rc=$?; say "$1-$NAME rc=$rc $(tail -n 1 $O/g/$1-$NAME.stdout | cut -c1-260)"; }
printf 'FROM %s\nENV CARGO_INCREMENTAL=0\n' $OLD | docker build -q -t rust-old-noinc - >>$O/tags.txt 2>&1 || { say derive-old-failed; exit 7; }
grade old rust-old-noinc
docker build -q -t rust-new-derived /job/ctx >>$O/tags.txt 2>&1 || { say derive-failed; exit 7; }
printf 'FROM rust-new-derived\nENV CARGO_INCREMENTAL=0\n' | docker build -q -t rust-new-noinc - >>$O/tags.txt 2>&1 || { say derive-new-failed; exit 7; }; NEW=rust-new-noinc; docker image inspect $NEW --format 'new-derived {{.Id}}' >>$O/tags.txt
docker run --rm --network none --entrypoint sh $NEW -c 'find /judge -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum' >$O/judge-inventory.txt
rm -rf ~/.cache/uv; say "derived disk_used_mb=$(df -m / | awk 'END{print $3}')"
grade new $NEW
dmesg 2>/dev/null | grep -i 'out of memory\|oom-kill' | tail >$O/dmesg-oom.txt; say done
