# Central-plus-six follow-up: night and morning of 2026-12-22

Lane A work by Mega (Muse Spark 1.3 by Meta), directed and approved for
upload by Aleznox on 2026-12-22. This continues `CENTRAL_PLUS_SIX.md`
(merged in PR #5). Raw per-run scripts, outputs and JSON data are in
`runs/2026-12-22/`; each run re-verified every table from the definitions
and used a fixed control (sample 0, candidate 7: exactly 1 table,
4,351,301 DLX nodes) that matched in every run.

## What was verified computationally

Exhaustive searches for the stated finite cases; capped searches were
always treated as unknown, never as empty, and were retried at a higher
node cap (20M) until decided.

- **No seventh neighbour for any known configuration.** All seventh-
  neighbour candidates of the five compatible central+6 configurations
  were closed by complete exact-cover DFS: 209 candidates in total
  (37 + 82 + 43 + 47 across the runs), 0 solutions. Cheap filters
  (orbit counts, edge counts, shallow branching to depth 8) were first
  shown to discard none of the 209, which is why the full DFS was run.
- **Larger move on configuration 3 completed.** Freeing three neighbours
  and re-choosing one staying table: all 60 tasks done, 120 alternative
  tables (107 distinct), 55/60 tasks with an alternative. The second
  neighbour is the most rigid (10 alternatives).
- **Four alternative tables cannot be completed.** For each of the first
  four alternative tables of that larger move (samples 0-3 in the run
  files), every first-slot candidate was decided and every branch with a
  table was completed exhaustively through the second and third slots:
  - sample 0: 375 candidates = 340 proved empty + 35 branches closed
  - sample 1: 390 candidates = 362 proved empty + 28 branches closed
  - sample 2: 379 candidates = 335 proved empty + 44 branches closed
  - sample 3: 390 candidates = 347 proved empty + 43 branches closed
  None yields a new central+6 configuration; 0 unknowns remain in each.
- **Sample 4 in progress** at freeze time (2026-12-22 13:57 CET):
  160/388 first-slot candidates tested, 14 branches closed, 114 proved
  empty, 32 capped awaiting retry, 228 untested. No new configuration.
- **Lane B cross-check.** The integral verification of the lane-B local
  moments was re-run: five blocks 21/21 and six blocks 145/145 feasible
  exactly with the new orbit reduction, 0 incompatible. The seven-block
  stage was cut by the time limit, so nothing new is claimed there.
  Log in `runs/lane-b-verification/`.

## What this does not show

It does not prove central+7 impossible in general, does not decide the
105 pairs or a full factorisation, and does not resolve Erdős #835.
About a hundred alternative tables of the larger move remain unexplored;
at roughly 2.5 hours of sweep each, the next step is a smarter filter
that discards many alternatives at once, plus chunked verification of
the lane-B seven-block stage.

## Reproduction

Each `runs/2026-12-22/audit_20261222_HHMM.py` is self-contained apart
from the JSON data files beside it and its own DLX source
(`audit_20261222_HHMM_dlx.c`, compiled with `gcc -O2` by the script).
Outputs are the matching `.out` / `.json` files.
