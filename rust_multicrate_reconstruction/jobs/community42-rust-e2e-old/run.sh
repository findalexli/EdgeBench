#!/bin/bash
# Real `sforge run` (docker backend, embedded judge, work and judge images built from the Rust PR). Only the agent is a script:
# it unpacks a saved solver submission, calls sforge-submit, and exits while the grade is still running.
source /job/common.sh
( cd repo && git apply /job/pr.patch ) || { say patch-failed; exit 3; }
if [ -f drain.patch ]; then ( cd repo && git apply /job/drain.patch ) || { say drain-patch-failed; exit 3; }; fi
( cd repo && git diff --stat -- sforge; grep -n 'drain_timeout =\|drain_deadline =' sforge/harness/run_agent.py ) >$O/runner.txt
pullbase; build judge; build work; rm -rf ~/.cache/uv; docker images >$O/images.txt; say "built disk_used_mb=$(df -m / | awk 'END{print $3}')"
cat > /job/stub.py <<'PY'
import sys
from pathlib import Path, PurePosixPath
from sforge.harness.agent import factory
from sforge.harness.agent.base import Agent
class Stub(Agent):
    name = "stub"; npm_package = ""; default_version = "0"; api_key_env = "STUB_KEY"
    run_cmd = ("tar -xzf /opt/sub.tar.gz -C /home/workspace/cas_rust_benchmark && "
               "(nohup sforge-submit >/tmp/submit.log 2>&1 &) ; sleep 45; echo agent-exits; cat /tmp/submit.log")
    def install(self, backend, handle, logger):
        backend.copy_to_container(handle, Path("/job/subs/agent5.tar.gz"), PurePosixPath("/opt/sub.tar.gz"))
factory._REGISTRY["stub"] = Stub
from sforge.cli import main
sys.exit(main())
PY
( cd repo && /job/v/bin/python /job/stub.py run --task $T --agent stub --run-id e2e --timeout 600 --disable-auto-eval --enable-internet ) >$O/run.txt 2>&1
say "run rc=$?"; tail -n 25 $O/run.txt
H=$(find /job/repo $HOME -name run_history.json 2>/dev/null | head -n 1); say "history $H"; mkdir -p $O/run
[ -n "$H" ] && cp "$(dirname $H)"/{run_history.json,run_agent.log,agent_output.txt} $O/run/ 2>/dev/null
say done
