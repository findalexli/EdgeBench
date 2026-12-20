#!/usr/bin/env python3
"""Write upstream drafts from the completed, independently checked c40 comparisons."""
import json,subprocess,statistics,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
D=ROOT/'.internal/upstream-sweep/astra-main/wesnoth_tactical_ai'
R=D/'work/EdgeBench'; T=R/'edgebench/tasks/wesnoth_tactical_ai'
sha='7a20928e47fb41ec2cf8da7c8a3c8259322bc434'
rows={}
for arm in ('rca','inline'):
 out=ROOT/f'evidence/runs/community40-wesnoth-{arm}/result/out'
 w=json.loads((out.parent/'worker.json').read_text()); assert w['status']=='exit=0' and w['killed'] is True
 for side in ('old','new'):
  values=[]
  for i in range(1,5):
   text=(out/f's/{arm}-{i}-{side}.log').read_text(); r=json.loads(text[text.index('{'):]);values.append(r['score_0_100'])
  rows[arm,side]=values
check=ROOT/'evidence/scripts/community_prs/c40_wesnoth_tactical_ai_table.out'
assert 'Accepted grades: 20 ' in check.read_text()
def numbers(values): return ', '.join(f'{v:g}' for v in values)
def mean(arm,side): return statistics.mean(rows[arm,side])
def spread(arm): return max(rows[arm,'old'])-min(rows[arm,'old'])
table='| Submission | Old scores | New scores | n per judge |\n|---|---|---|---|\n'
for arm,label in [('rca','Stock RCA AI'),('inline','Lua recruitment AI (`pairs()` tie-break)')]:
 table+=f'| {label} | {numbers(rows[arm,"old"])} | {numbers(rows[arm,"new"])} | 4 |\n'
table+='| Starter | 0, 0 | 0, 0 | 2 (one pair per host) |\n'
effect=f'Observed old-score spreads were {spread("rca"):g} points (RCA) and {spread("inline"):g} points (Lua); both became zero. Mean shifts were {mean("rca","new")-mean("rca","old"):+g} and {mean("inline","new")-mean("inline","old"):+g} points, respectively.'
print(table);print(effect)
old_image=json.loads((ROOT/'evidence/runs/community40-wesnoth-rca/result/out/published-digests.txt').read_text())[0]
assert old_image==json.loads((ROOT/'evidence/runs/community40-wesnoth-inline/result/out/published-digests.txt').read_text())[0]
old_image='docker.io/'+old_image
issue=f'''TITLE: wesnoth_tactical_ai: fixed seeds still produce different grades [verified by Tianxin Wei]

The same legitimate AI file receives different normalized scores on the current published judge, despite fixed advertised seeds. Wesnoth's `--rng-seed` reaches `srand()`, while the engine draws seeds from `boost::random_device`; Lua adds process-dependent seeds. Tianxin Wei verified the original RNG finding on 5 November 2026.

Fresh tests against main `{sha}`, including its merged Lua-loading fix:

{table}
Old and new alternate on the same E2B host for each AI. Each scoring AI had four distinct old game tables and one identical new table. All grades were valid with no game timeouts. {effect}

Reproduction inputs are `rca.tar.gz` and `luainline.tar.gz`; full measurements are in `c40_wesnoth_tactical_ai_table.out` (included in the accompanying reproduction bundle). Repeat this command on the current checkout with a different output filename for each run:

```sh
python tools/judge_local.py --task-dir edgebench/tasks/wesnoth_tactical_ai \\
  --image {old_image} \\
  --archive rca.tar.gz --out old-result.json
```

Repeat with `luainline.tar.gz`. The proposed patch fixes each game's engine and Lua seeds. An old random score has no exact mapping to a fixed-draw score; regrade before comparing versions. Clock/address-dependent AI choices and timeouts remain possible sources of variation.
'''
(D/'ISSUE.md').write_text(issue)
pr=f'''TITLE: wesnoth_tactical_ai: fix per-game engine and Lua seeds [verified by Tianxin Wei]

## What and why

This fixes the RNG finding described in the companion task issue. Version 1.2.0 fixes the engine seed stream per map, seed and repeat, and rebuilds the pinned Lua source with repeatable process seeds. The judge rejects missing RNG libraries. This retains the merged Lua-loading fix; the work image and score formula are unchanged. Tianxin Wei verified the original finding; the comparison below is a fresh main-based rerun.

## Checklist for task changes

- [x] Bump `task.toml` version; describe the change and score effect under `Changes` in `NOTES.md`.
- [x] Replace the fixed known cause with the remaining clock/address/timeout limits.
- [x] Compare the same archives on the same host; record image digests and raw game output.
- [x] Explain score compatibility. No new blobs.

## Old vs new judge

{table}
Scores are normalized points. Old/new alternate on one E2B worker per AI; starter pairs run on both. All 20 grades are valid, each has 60 games and no game timeouts. Each scoring AI has four distinct old game tables and one identical new table. Exact-arithmetic recomputation from the raw games matches every grade.

{effect} These controls do not establish leaderboard-wide impact or preservation of historical scores.

Evidence: `c40_wesnoth_tactical_ai_table.py/.out` and `c40_wesnoth_tactical_ai_source.py/.out` in the reproduction bundle. The tested code matches the final patch; only release metadata, documentation and a Dockerfile version comment differ. The rebuilt Lua library is tied to the pinned engine/library ABI. Clocks, address-key iteration and timeouts can still vary.

## Decision for maintainers

Recommend regrading all entries. Old random draws have no exact conversion to the new fixed draws; do not combine versions in a ranking. Fixed games also permit tuning to this test set. If this fix lands, supersede the notes-only PR #71.
'''
(D/'PR.md').write_text(pr)
p=T/'NOTES.md'; text=p.read_text().replace('apart from the 1.1.0 change below','apart from the changes below')
start=text.index('Regrade all entries before comparing them with this version.')
end=text.index('\n### 1.1.0',start)
text=text[:start]+f'''Regrade all entries before comparing them with this version.

Same-host old/new comparisons on main (four grades per side per scoring AI):

{table}
{effect}
All grades were valid, with no game timeouts; each scoring AI's new case table repeated exactly.
These controls do not establish preservation of historical scores or leaderboard-wide impact.

'''+text[end:];p.write_text(text)
(D/'patch.diff').write_bytes(subprocess.check_output(['git','diff',sha,'--','edgebench/tasks/wesnoth_tactical_ai'],cwd=R))
report=f'''verdict: ready

Rebased onto {sha}; task version 1.1.0 -> 1.2.0.
Ready for upstream review with an explicit regrade decision; post ISSUE.md before PR.md.

{table}
{effect}
This removes measured grading noise; a large systematic score correction is not established.
New per-game tables match exactly across repetitions for both scoring AIs.

Rerun: both main-based jobs completed exit=0, outputs collected, workers killed.
20 full grades; raw output checked and exact-arithmetic totals match normalized scores.
Both missing-library failure checks passed; starter scores preserved.
Reused: prior executable fix and control inputs only. No November score evidence reused.
Reason: main changes the task and judge image key; the prior judge is not byte-identical.

Checks: patch applies cleanly to pinned main; Python syntax and diff checks pass.
Cloud-tested executable files/instructions match the delivered patch; metadata/comment differ.
Evidence: evidence/scripts/community_prs/c40_wesnoth_tactical_ai_*.py and *.out.
Jobs: evidence/runs/community40-wesnoth-{{rca,inline}}/result/.

Risks: small control sample; no historical leaderboard submission; pinned custom Lua ABI;
clock/address-dependent AI choices, timeouts, and tuning to fixed games remain possible.
Decision: approve regrading all entries; old scores have no exact mapping.
If accepted, supersede notes-only PR #71. Nothing posted, pushed, or committed.
'''
assert len(report.splitlines())<40
(D/'REPORT.md').write_text(report)
print('Delivered ISSUE.md, PR.md, REPORT.md and patch.diff; report lines',len(report.splitlines()))
