#!/usr/bin/env bash
# Same-host old vs new: both judges on this worker, each submission graded on old then new.
set -u; cd /job; OUT=/job/out; mkdir -p $OUT
OLD=seededge/edgebench.judge.pfr_formalization:c578082a31d7
date -u +%FT%TZ > $OUT/started; nproc > $OUT/nproc; free -g > $OUT/free.txt; uname -a > $OUT/uname.txt; docker version --format '{{.Server.Version}}' > $OUT/docker.txt
python3 -m venv /tmp/v && /tmp/v/bin/pip -q install /job/up > $OUT/pip.log 2>&1 || { echo PIP_FAILED; exit 3; }
/tmp/v/bin/python --version > $OUT/python.txt 2>&1
docker pull -q $OLD > $OUT/pull.log 2>&1 || { echo PULL_FAILED; exit 2; }
for BL in $(find / -xdev -type d -path "*content.v1.content/blobs/sha256" 2>/dev/null); do find $BL -type f -size +50M -delete; done
docker inspect --format '{{index .RepoDigests 0}}' $OLD > $OUT/old_digest.txt
mkdir -p /tmp/nb && cp /job/new/WeakPFR.lean /tmp/nb/ && cat > /tmp/nb/Dockerfile <<DF
FROM $OLD
COPY WeakPFR.lean /home/workspace/judge/se-bmk-intern/pfr/PFR/WeakPFR.lean
RUN cd /home/workspace/judge/se-bmk-intern/pfr && lake build
DF
cp /tmp/nb/Dockerfile $OUT/new.Dockerfile
docker build -q -t pfr-judge-new /tmp/nb > $OUT/build.log 2>&1 || { echo BUILD_FAILED; tail -50 $OUT/build.log; exit 4; }
for I in $OLD pfr-judge-new; do docker run --rm --entrypoint sha256sum $I /home/workspace/judge/se-bmk-intern/pfr/PFR/WeakPFR.lean; done > $OUT/judge_weakpfr.sha
df -h / > $OUT/df.txt
for SUB in $(ls /job/subs | sed 's/.tar.gz//'); do
  sha256sum /job/subs/$SUB.tar.gz >> $OUT/subs.sha
  for ROLE in OLD NEW; do
    IMG=$OLD; [ $ROLE = NEW ] && IMG=pfr-judge-new
    T0=$(date +%s)
    /tmp/v/bin/python /job/up/tools/judge_local.py --task-dir /job/up/edgebench/tasks/pfr_formalization \
      --image $IMG --archive /job/subs/$SUB.tar.gz --out $OUT/result_${ROLE}_${SUB}.json > $OUT/stdout_${ROLE}_${SUB}.txt 2> $OUT/stderr_${ROLE}_${SUB}.txt
    echo "$ROLE $SUB exit $? wall_s $(( $(date +%s) - T0 ))" >> $OUT/progress.txt
  done
done
date -u +%FT%TZ > $OUT/finished
