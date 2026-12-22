# treant_forest: turn cap `2*N*N` vs `2000*N*N`

`python3 check.py` prints the PR's and issue's tables from `results/` (saved output: `check.out`).

| File | What it is |
|---|---|
| `results/{old,new}-<submission>-{1,2}.json` | full judge results, two per judge |
| `results/frozen.json` | the same output bytes replayed under both caps |
| `results/judge-images.txt`, `results/submissions.sha256` | judge image IDs and archive hashes |
| `runs/final/subs/`, `runs/frozen/subs/` | the submissions (the starter is the task's own) |
| `runs/*/run.sh`, `runs/*/out.tar.gz` | grading jobs and complete raw output |
| `scripts/` | original analysis scripts; they expect our audit repo's paths, so use `check.py` here |

**Labels in the raw output:** the job graded three judges. The PR's judge is `alt` there and `new` in `results/`. The raw `new` is the scale-only alternative described in the PR (cap kept).

`agent33` and `agent40` are two more versions from the same optimization run.

Grade one on the published judge, from an EdgeBench checkout:

```bash
python tools/judge_local.py --task-dir edgebench/tasks/treant_forest \
  --image seededge/edgebench.judge.treant_forest:c7b783f6e838 --archive <this folder>/runs/final/subs/agent1.tar.gz
```
