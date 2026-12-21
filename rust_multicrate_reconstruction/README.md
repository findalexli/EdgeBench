# rust_multicrate_reconstruction 1.0.0 vs 1.1.0

- `agent5.tar.gz`: the real solver submission.
- `scripts/c42_rust_multicrate_table.py jobs`: recomputes the score table from the raw results (`.out` is its output).
- `scripts/c42_rust_e2e_late_grade.py jobs`: the real `sforge run` with the current and the patched end-of-run wait.
- `jobs/`: run scripts and raw results. Used for scores: `starter-derived`, `pair-agent5`, `ref-noinc`. `pair-starter`, `pair-reference` and `ref-derived` ran out of disk and are kept only to show that.

The complete solution (upstream CAS v1.0.0 with the hidden tests removed) is not published here, because it would give the answers away.
