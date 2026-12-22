# nethack_dungeon_agent: unseeded games vs seeded games with a pinned clock

`python3 check.py` prints the PR's and issue's tables from `results/` (saved output: `check.out`).

| File | What it is |
|---|---|
| `results/{old,new}-{bot,nodown,starter}-{1,2,3}.json` | `sforge eval` reports, three per judge |
| `results/earlier/{old,new}-<submission>-<n>.json` | the earlier job quoted in the issue: 12 bot, 6 `nodown` and 6 starter runs per judge |
| `results/dates/bot-{so,pin}-<date>-{1,2,3}.json` | the bot under six system dates: `so` = seeds only, `pin` = seeds and pinned clock |
| `results/judge-images.txt`, `results/submissions.sha256` | judge image IDs and archive hashes |
| `bot.tar.gz`, `nodown.tar.gz`, `starter.tar.gz` | the submissions (`nodown` is the bot without descending) |
| `runs/main-pair/` | grading job and complete raw output |
| `scripts/` | original analysis scripts; they expect our audit repo's paths, so use `check.py` here |

`earlier/` and `dates/` are from an earlier job with the same old judge. `scripts/c40_nethack_dungeon_agent_identity.out` and `..._patch_check.out` record why they still apply.

Grade the bot on the published judge, from an EdgeBench checkout (repeat it to see the score change):

```bash
python tools/judge_local.py --task-dir edgebench/tasks/nethack_dungeon_agent \
  --image seededge/edgebench.judge.nethack_dungeon_agent:20502fd3ff48 --archive <this folder>/bot.tar.gz
```
