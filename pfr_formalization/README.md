# pfr_formalization 1.0.0 vs 1.1.0

`python3 check.py` prints the PR's score table from `results/` (saved output: `check.out`).

| File | What it is |
|---|---|
| `results/{old,new}-{S,A,C,B}.json` | `tools/judge_local.py` result for each grade; `log_tail` lists the targets still bad |
| `results/submissions.sha256` | hashes of the graded archives |
| `build_submissions.sh`, `B.patch` | rebuild the four submissions from EdgeBench `7a20928` and teorth/pfr `901bc69` |
| `run.sh`, `new-judge.Dockerfile` | the grading job and how the new judge was built |

S is the unsolved starter. A is the starter with teorth/pfr's complete proofs. C is A with the starter's `WeakPFR.lean` and `Examples.lean`. B is A with the PR's binder change.

Rebuild, then grade one on the published judge, from an EdgeBench checkout:

```bash
git clone -q https://github.com/teorth/pfr teorth
bash <this folder>/build_submissions.sh . teorth subs
python tools/judge_local.py --task-dir edgebench/tasks/pfr_formalization \
  --image seededge/edgebench.judge.pfr_formalization:c578082a31d7 --archive subs/A.tar.gz
```

The solved archives are not uploaded, because they contain a complete answer. The script reproduces the same files as the graded archives; the `.tar.gz` hashes differ because of timestamps.
