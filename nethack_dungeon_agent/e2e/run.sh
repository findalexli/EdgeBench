#!/bin/bash
# Full `sforge run` on the live head of ByteDance-Seed/EdgeBench#75: a real model (Claude Code) works on the task in the PR's own
# work image, submits, and the PR's own judge grades it. Then its best and last submissions are regraded 3x on the old and new judge.
set -uo pipefail
T=nethack_dungeon_agent; HEAD=4e6e5e1611f8450503cc3bb7bfcb53db8e70ff17; BASE=c3ab5237042c7235c15387a8bbfc1959cce7967c; O=/job/out; mkdir -p $O/s; cd /job
START=$(date +%s); say(){ echo "$(( $(date +%s)-START ))s $*" | tee -a $O/summary.txt; }
{ nproc; free -m; date -u; docker version --format '{{.Server.Version}}'; } >$O/env.txt 2>&1
curl -LsSf https://astral.sh/uv/install.sh | sh >$O/uv.log 2>&1; export PATH=$HOME/.local/bin:$PATH
git clone -q --filter=blob:none --no-checkout https://github.com/ByteDance-Seed/EdgeBench.git new >$O/clone.log 2>&1
cd new; git fetch -q origin pull/75/head >>$O/clone.log 2>&1
[ "$(git rev-parse FETCH_HEAD)" = $HEAD ] || { say "PR head moved: $(git rev-parse FETCH_HEAD)"; exit 3; }
git sparse-checkout set --no-cone '/*.md' '/tools/' '/pyproject.toml' '/LICENSE' '/sforge/' '/edgebench/benchmark.toml' '/edgebench/bases/' "/edgebench/tasks/$T/"
cp -r . ../base; git checkout -q $HEAD || exit 3; ( cd ../base && git checkout -q $BASE ) || exit 3; cd ..
uv venv -q --python 3.12 v >>$O/uv.log 2>&1; uv pip install -q --python v/bin/python -e new >>$O/uv.log 2>&1 || { say install-failed; exit 4; }
key(){ ( cd $1 && /job/v/bin/python -c "from pathlib import Path; from sforge.harness.task_spec import load_task; print(load_task(Path('edgebench/tasks/$T')).$2)" ); }
OLD=$(key base judge_image_key); docker pull -q docker.io/seededge/$OLD >$O/pull.log 2>&1 && docker tag docker.io/seededge/$OLD $OLD || { say pull-failed; exit 5; }
( cd new && /job/v/bin/python -m sforge build --task $T ) >$O/build.log 2>&1 || { say build-failed; tail -30 $O/build.log; exit 5; }
WORK=$(key new work_image_key); say "built work=$WORK judge=$(key new judge_image_key) old=$OLD"
# The changed starter script, as a solver would run it: same seed twice, then another seed.
for s in 3 3 4; do docker run --rm --network none -v /job/t:/t:ro --entrypoint sh $WORK -c "cd /home/nethack_agent && python3 /t/final.py $s 2>&1 | tail -n 5"; echo "rc=$? seed=$s"; done >$O/starter.txt 2>&1
PROXY_LOG=$O/proxy.jsonl CLAUDE_TOKEN_FILE=/run/ebv/claude_token nohup python3 /job/claude_proxy.py >$O/proxy.stderr 2>&1 &
sleep 2; export SFORGE_AGENT_API_BASE_URL=http://127.0.0.1:9090 SFORGE_AGENT_API_KEY=dummy
( cd new && timeout 2400 /job/v/bin/python -m sforge --log-dir $O/sf run --backend docker --task $T --agent claude-code@2.1.301 --model claude-opus-5-5 --effort medium \
  --timeout 1500 --eval-interval 600 --submission-cooldown 120 --run-id e2e ) >$O/run.txt 2>&1
say "sforge run rc=$?"; tail -n 30 $O/run.txt
find $O -name .judge-admin-secret -delete
/job/v/bin/python - <<'P' >$O/picks.txt
import glob, json, os
r = []
for f in glob.glob('/job/out/sf/**/submissions/*/report.json', recursive=True):
    d = os.path.dirname(f); a = d + '/submission.tar.gz'
    if os.path.exists(a): r.append((os.path.getmtime(a), json.load(open(f)).get('score_0_100') or json.load(open(f)).get('score') or 0, a))
r.sort(); picks = {'last': r[-1][2], 'best': max(r, key=lambda x: x[1])[2]} if r else {}
for k, a in picks.items(): print(k, a)
P
cat $O/picks.txt
while read k a; do [ $k = best ] && [ "$a" = "$prev" ] && continue; prev=$a
  for i in 1 2 3; do for sd in new base; do
    [ $(( $(date +%s)-START )) -gt 3000 ] && { say "skip $k-$i-$sd"; continue; }
    ( cd $sd && PYTHONPATH=/job/$sd /job/v/bin/python -m sforge --silent --log-dir $O/re eval --task $T --archive $a --run-id $k-$i-$sd --json ) >$O/s/$k-$i-$sd.log 2>&1
    say "regrade $k $i $sd rc=$?"; done; done
done <$O/picks.txt
grep -rl "$(head -c 24 /run/ebv/claude_token)" $O >$O/leak.txt 2>/dev/null && say "TOKEN IN OUTPUT" || say "token not in output"
say done
