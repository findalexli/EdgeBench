# treant_forest: turn cap `2*N*N` vs `2000*N*N`

`python3 check.py` prints the PR's and issue's tables from `results/` (saved output: `check.out`).

| File | What it is |
|---|---|
| `results/{old,new}-<submission>-{1,2}.json` | full judge results, two per judge |
| `results/frozen.json` | the same output bytes replayed under both caps |
| `results/judge-images.txt`, `results/submissions.sha256` | judge image IDs and archive hashes (the new judge is built from the PR branch at `e8b55bc`) |
| `runs/final/subs/`, `runs/frozen/subs/` | the submissions (the starter is the task's own) |
| `runs/*/run.sh`, `runs/*/out.tar.gz` | grading jobs and complete raw output |
| `scripts/` | replay driver and its table script; they expect our audit repo's paths, so use `check.py` here |

`runs/final/` is a rerun on the PR's current code. [An earlier run](https://github.com/findalexli/EdgeBench/tree/5ab9a0c63a528429a925a4bb6197d8a8c3f19012/treant_forest), quoted in the issue, had the same tester and grading code but not yet the workspace README text; there `agent10` scored 37.47-38.34 and `agent33` 34.85-38.92 on the new judge. `runs/frozen/` is from that earlier build.

`agent33` and `agent40` are two more versions from the same optimization run.

Grade one on the published judge, from an EdgeBench checkout:

```bash
python tools/judge_local.py --task-dir edgebench/tasks/treant_forest \
  --image seededge/edgebench.judge.treant_forest:c7b783f6e838 --archive <this folder>/runs/final/subs/agent1.tar.gz
```
