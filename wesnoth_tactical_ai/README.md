# wesnoth_tactical_ai: unseeded vs seeded engine

`python3 check.py` recomputes every score from the raw games in `results/` and prints the PR's table (saved output: `check.out`).

| File | What it is |
|---|---|
| `results/{old,new}-{rca,inline}-{1..4}.json` | `sforge eval` reports, four per judge |
| `results/*.games.txt` | the 60 games behind each score |
| `results/{old,new}-starter-{rca,inline}.*` | the starter, once on each of the two hosts |
| `results/judge-images.txt`, `results/submissions.sha256` | judge image IDs and archive hashes (the new judge is built from the PR's code) |
| `rca.tar.gz`, `luainline.tar.gz`, `starter.tar.gz` | the submissions (`inline` in the results is `luainline.tar.gz`) |
| `runs/{rca,inline}/` | grading jobs and complete raw output |
| `c40_*` | source check, and the check that a missing library invalidates the grade; they expect our audit repo's paths |

These are reruns on the PR's current code. [The earlier runs](https://github.com/findalexli/EdgeBench/tree/5ab9a0c63a528429a925a4bb6197d8a8c3f19012/wesnoth_tactical_ai), quoted in the issue, had the same judge code under an older version label: RCA scored 39, 43, 42, 34 and the Lua AI 46, 35, 45, 51 on the old judge, and the new judge produced exactly the same games as here.

Grade one on the published judge, from an EdgeBench checkout (repeat it to see the score change):

```bash
python tools/judge_local.py --task-dir edgebench/tasks/wesnoth_tactical_ai \
  --image seededge/edgebench.judge.wesnoth_tactical_ai:567461e29768 --archive <this folder>/rca.tar.gz
```
