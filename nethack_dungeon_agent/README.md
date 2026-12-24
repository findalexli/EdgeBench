# nethack_dungeon_agent: unseeded games vs 20 seeded games with a pinned clock

`python3 check.py` prints the PR's tables from `results/` (saved output: `check.out`).

| File | What it is |
|---|---|
| `results/{old,new}-{bot,nodown,starter}-{1,2,3}.json` | `sforge eval` reports, three per judge |
| `results/dates/bot-{so,pin}-<date>-{1,2,3}.json` | the bot under six system dates: `so` = seeds only, `pin` = seeds and pinned clock |
| `results/judge-images.txt`, `results/submissions.sha256` | judge image IDs and archive hashes |
| `bot.tar.gz`, `nodown.tar.gz`, `starter.tar.gz` | the submissions (`nodown` is the bot without descending) |
| `e2e/` | full `sforge run` on the PR head with Opus 5.5: job, in-run reports, best submission (`opus.tar.gz`) and its regrades on both judges |
| `runs/{pair,dates}/` | grading jobs and complete raw output |

[The earlier runs](https://github.com/findalexli/EdgeBench/tree/5ab9a0c63a528429a925a4bb6197d8a8c3f19012/nethack_dungeon_agent), quoted in the issue, are from the PR's first version, which played ten games twice each. The ten games are the first ten of the 20 here.

Grade the bot on the published judge, from an EdgeBench checkout (repeat it to see the score change):

```bash
python tools/judge_local.py --task-dir edgebench/tasks/nethack_dungeon_agent \
  --image seededge/edgebench.judge.nethack_dungeon_agent:20502fd3ff48 --archive <this folder>/bot.tar.gz
```
