These are the exact input archives and inspection copies of the evidence scripts.
Run the scripts from their original locations under `evidence/scripts/community_prs/`
in EdgeBench Verified; they locate the saved jobs relative to that repository.
Use Python 3.11 or later for the source check. The activation script runs inside E2B.

Jobs: `evidence/runs/community40-wesnoth-rca` and `community40-wesnoth-inline`.
Each job contains `run.sh`, the executable patch, `arms.sh`, and the input archives.
The old/new grades alternate on one worker per AI. Both jobs include the starter control.
The `.out` files supplied here are copied from the final evidence-script outputs.

For an issue, attach the input archives and the table output. Build and evaluate the
candidate only after applying `../patch.diff` to the pinned upstream commit.
