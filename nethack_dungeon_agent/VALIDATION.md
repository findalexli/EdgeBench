The patch targets upstream main `7a20928e47fb41ec2cf8da7c8a3c8259322bc434`.

Post ISSUE.md first with validation.tar.gz and bot.tar.gz attached. Then link the resulting issue in PR.md before posting the PR. Nothing has been posted, pushed or committed.

The validation archive preserves the repository-relative evidence paths. After extraction, run:

```sh
python3 evidence/scripts/community_prs/c40_nethack_dungeon_agent_main_table.py
python3 evidence/scripts/community_prs/c40_nethack_dungeon_agent_scores.py
```

The first reads the fresh same-host current-main old/new comparison. The second reads the historical comparison and date tests. Each verifies raw scores before reporting normalized scores. Their `.out` files record the outputs used in the drafts.

With Python 3.12 and a fresh upstream clone, run the identity script with the clone path as its argument. It checks the task tree at both historical references against pinned main and computes the old judge image key. The patch-check output verifies clean applicability and source equality to both tested candidates; its local paths refer to this worker's workspace layout.

The current job's `run.sh`, `arms.sh`, patch, submissions, build output, registry digest, image IDs and complete reports are included. To repeat the native experiment, use the repository's E2B runner with the job inputs in a new result directory. Builds and paired gradings must stay on the same host.

The numerical claims concern these audit policies and the starter. They do not establish preserved expected scores for all agents or leaderboard-wide impact. A fixed seed set needs a regrade. No score scale change is proposed.
