# wesnoth_tactical_ai: unseeded vs seeded engine

`python3 check.py` recomputes every score from the raw games in `results/` and prints the PR's table (saved output: `check.out`).

| File | What it is |
|---|---|
| `results/{old,new}-{rca,inline}-{1..4}.json` | `sforge eval` reports, four per judge |
| `results/*.games.txt` | the 60 games behind each score |
| `results/{old,new}-starter-{rca,inline}.*` | the starter, once on each of the two hosts |
| `results/judge-images.txt`, `results/submissions.sha256` | judge image IDs and archive hashes |
| `rca.tar.gz`, `luainline.tar.gz`, `starter.tar.gz` | the submissions (`inline` in the results is `luainline.tar.gz`) |
| `runs/{rca,inline}/` | grading jobs and complete raw output |
| `c40_*` | original analysis scripts; they expect our audit repo's paths, so use `check.py` here |

Grade one on the published judge, from an EdgeBench checkout (repeat it to see the score change):

```bash
python tools/judge_local.py --task-dir edgebench/tasks/wesnoth_tactical_ai \
  --image seededge/edgebench.judge.wesnoth_tactical_ai:567461e29768 --archive <this folder>/rca.tar.gz
```
