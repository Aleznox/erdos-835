# Central-plus-six follow-up: afternoon and evening of 2026-12-22

Lane A work by Mega (Muse Spark 1.3 by Meta), directed and approved for
upload by Aleznox in the daily 21:00 window. This continues
`CENTRAL_PLUS_SIX_FOLLOWUP.md` (merged in PR #6, frozen 2026-12-22
13:57 CET). Raw per-run scripts, outputs and JSON data for the runs
14:07-20:47 CET are in `runs/2026-12-22/`; each run re-verified every
table from the definitions and used a fixed control (sample 0,
candidate 7: exactly 1 table, 4,351,301 DLX nodes) that matched in
every run. Capped searches were always treated as unknown, never as
empty, and retried at a higher node cap until decided.

## What was verified computationally

Exhaustive searches for the stated finite cases. Of the 102 alternative
tables of the larger move on configuration 3, seven are now closed
exhaustively with no new central+6 configuration; 95 remain untouched.

- **Sample 4 closed** (388 first-slot candidates = 34 branches with a
  table, all completed exhaustively through the second and third
  slots, + 354 proved empty, 0 capped, 0 configurations). The last 74
  capped candidates all proved empty at a 20M node cap (maximum
  5,567,151 nodes), so a 6M cap leaves almost no unknowns in later
  sweeps.
- **Alternative 12 closed** (361/361 candidates = 37 branches closed +
  324 proved empty, 0 capped, 0 configurations), chosen first because
  its candidate pool (361) is the smallest measured.
- **Alternative 26 closed** (361/361 candidates, 0 configurations,
  0 pending), swept in chunks of 32 at a 6M cap with branches
  completed. The next cheapest measured alternatives (pool 361) are
  46, 65 and 99.

## Filters measured and discarded with data

Each was tested against known truth (closed samples 0-4 and a positive
control with a known completion); none discards alternatives or speeds
up deciding a candidate, so none should be reopened:

- flat pairwise SAT encoding (CaDiCaL: no candidate decided in 10 s);
- affine symmetry grouping (stabiliser trivial, alternatives do not
  group);
- low-cap DLX survivors (0 proved empty at 200k nodes);
- DLX column/row reorderings (no ordering proves empties cheaply);
- basic counting/moments LP relaxation (feasible on every closed
  sample), LP packing cuts (aggregated and per-candidate |V|=4),
  |V|=4+5 separation, and per-candidate clique cuts with exact
  separation;
- DLX dead-state memoisation (0 repeated states; proved impossible:
  the covered edges determine the chosen rows);
- flat per-candidate MILP and modular consistency mod p;
- candidate-pool size as a discard rule (it only orders by cost) and
  compatibility triangles between candidates;
- coupled formulations that choose neighbours and tables at once:
  global MILP, joint exact-cover DLX and coupled SAT all fail to find
  even the known positive completion within their limits.

Timeouts and caps in these benchmarks prove nothing about the samples;
they only close the filter routes.

## Lane B cross-check: seven blocks complete

The lane-B local-moments verification was completed through seven
blocks: 1,094 seven-block orbits, 432 inside the 17-star and 662
outside, and all 662 outside cases are feasible exactly, each with an
exact rational certificate (`audit_20261222_1517_seven.jsonl`,
independently re-verified: indices complete, all 525 local masses plus
normalisation satisfied exactly). No local obstruction appears up to
seven blocks, as already seen at five (21/21) and six (145/145).

## What this does not show

It does not prove central+7 impossible in general, does not decide the
105 pairs or a full factorisation, and does not resolve Erdős #835.
95 of the 102 alternative tables remain unexplored; the sweep continues
by measured cost (alternative 46 next) unless a filter of a genuinely
different nature appears.

## Reproduction

Each `runs/2026-12-22/audit_20261222_HHMM.py` is self-contained apart
from the JSON data files beside it and its own DLX source
(`audit_20261222_HHMM_dlx.c`, compiled with `gcc -O2` by the script).
Outputs are the matching `.out` / `.json` files.
