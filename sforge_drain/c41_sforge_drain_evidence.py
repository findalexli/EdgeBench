#!/usr/bin/env python3
# Copyright (c) 2026 ByteDance Ltd. and/or its affiliates
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Reproduce the timeout census and paired stub runner tests at pinned upstream."""
from __future__ import annotations

import argparse
import hashlib
import platform
from pathlib import Path
import subprocess
import sys
import tomllib

BASE = "7a20928e47fb41ec2cf8da7c8a3c8259322bc434"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--python", default=sys.executable)
    args = parser.parse_args()
    work = args.work.resolve()
    def git(*words: str) -> bytes:
        return subprocess.check_output(["git", *words], cwd=work)
    assert git("rev-parse", "HEAD").decode().strip() == BASE
    print(f"upstream={BASE}\npython={platform.python_version()} os={platform.platform()}", flush=True)
    print("backend=stub; Docker not used; clock virtual; no grader or agent API calls", flush=True)
    paths = git("ls-tree", "-r", "--name-only", BASE, "edgebench/tasks").decode().splitlines()
    count = 0
    affected = []
    for path in paths:
        if not path.endswith("/task.toml"):
            continue
        data = tomllib.loads(git("show", f"{BASE}:{path}").decode())
        count += 1
        timeout = data.get("judge", {}).get("timeout_sec", 600)
        if timeout > 900:
            affected.append((data.get("id", Path(path).parent.name), timeout, bool(data.get("game"))))
    print(f"task_count={count} timeout_gt_900={len(affected)}", flush=True)
    print("task_id timeout_sec game_mode", flush=True)
    for task, timeout, game in affected:
        print(task, timeout, game, flush=True)
    print(f"non_game_timeout_gt_900={sum(not row[2] for row in affected)}", flush=True)
    for file, start, end in [
        ("task_spec.py", 182, 190), ("judge_server.py", 471, 530),
        ("run_evaluation.py", 130, 133), ("run_evaluation.py", 241, 251),
        ("run_agent.py", 350, 379), ("run_agent.py", 775, 797),
        ("run_agent.py", 858, 887),
    ]:
        print(f"\nSOURCE {BASE} sforge/harness/{file}:{start}-{end}", flush=True)
        lines = git("show", f"{BASE}:sforge/harness/{file}").decode().splitlines()
        for line, content in enumerate(lines[start-1:end], start):
            print(f"{line}: {content}", flush=True)
    runner = work / "sforge/harness/run_agent.py"
    patched = runner.read_bytes()
    print("patched_runner_sha256=" + hashlib.sha256(patched).hexdigest(), flush=True)
    test = work / "tests/test_run_agent_drain.py"
    print("test_sha256=" + hashlib.sha256(test.read_bytes()).hexdigest(), flush=True)
    # Only this owned clone is edited; always restore the candidate after the old run.
    try:
        for version, source in [("old", git("show", f"{BASE}:sforge/harness/run_agent.py")), ("new", patched)]:
            runner.write_bytes(source)
            command = [args.python, "-m", "pytest", "tests/", "-v", "-s"]
            print(f"\nRUN {version}: {' '.join(command)}", flush=True)
            result = subprocess.run(command, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            output = result.stdout
            target = Path(__file__).with_name(f"c41_sforge_drain_{version}.out")
            target.write_text(output + f"\nexit={result.returncode}\n")
            print(output, end="", flush=True)
            print(f"exit={result.returncode}", flush=True)
    finally:
        runner.write_bytes(patched)


if __name__ == "__main__":
    main()
