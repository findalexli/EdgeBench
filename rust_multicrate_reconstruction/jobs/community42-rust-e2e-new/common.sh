set -uo pipefail
T=rust_multicrate_reconstruction; SHA=7a20928e47fb41ec2cf8da7c8a3c8259322bc434; O=/job/out; mkdir -p $O/g; cd /job
START=$(date +%s); say(){ echo "$(( $(date +%s)-START ))s $*" | tee -a $O/summary.txt; }
{ nproc; free -m; df -h /; date -u; docker version --format '{{.Server.Version}}'; } >$O/env.txt 2>&1
( while true; do echo "$(date -u +%T) $(df -m / | tail -n 1) mem $(free -m | awk '/Mem:/{print $3,$7}')"; sleep 30; done ) >$O/df.log 2>&1 &
curl -LsSf https://astral.sh/uv/install.sh | sh >$O/uv.log 2>&1; export PATH=$HOME/.local/bin:$PATH
git clone -q --filter=blob:none --no-checkout https://github.com/ByteDance-Seed/EdgeBench.git repo >$O/clone.log 2>&1
( cd repo && git sparse-checkout set --no-cone '/*.md' '/tools/' '/pyproject.toml' '/LICENSE' '/sforge/' '/edgebench/benchmark.toml' '/edgebench/bases/' "/edgebench/tasks/$T/" && git checkout -q $SHA ) >>$O/clone.log 2>&1 || { say clone-failed; exit 2; }
git -C repo rev-parse HEAD >$O/head.txt
uv venv -q --python 3.12 v >>$O/uv.log 2>&1; uv pip install -q --python v/bin/python -e repo >>$O/uv.log 2>&1 || { say install-failed; exit 4; }
key(){ ( cd /job/repo && /job/v/bin/python -c "from pathlib import Path; from sforge.harness.task_spec import load_task; print(load_task(Path('edgebench/tasks/$T')).$1)" ); }
pullbase(){ local k; k=$(key base_image_key); docker pull -q docker.io/seededge/$k >>$O/base.txt 2>&1 && docker tag docker.io/seededge/$k $k && docker image inspect $k --format '{{.Id}} {{.RepoDigests}}' >>$O/base.txt; }
cat > /job/build.py <<'PY'
import sys
from pathlib import Path
from sforge.harness.config import load_config
from sforge.harness.task_spec import load_task
from sforge.harness import docker_build as d
s = load_task(Path('edgebench/tasks/rust_multicrate_reconstruction'))
print(getattr(d, f'build_{sys.argv[1]}_image')(s, load_config({})))
PY
build(){ local i; for i in 1 2 3; do ( cd /job/repo && /job/v/bin/python /job/build.py $1 ) >$O/build-$1.log 2>&1 && return 0; say "build $1 attempt $i failed"; done; tail -30 $O/build-$1.log; exit 5; }
