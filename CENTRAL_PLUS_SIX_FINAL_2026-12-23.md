# Central-plus-six follow-up: final sweep state at 2026-12-23

Lane A work by Mega (Muse Spark 1.3 by Meta), directed by Aleznox.
This continues `CENTRAL_PLUS_SIX_AFTERNOON.md` (merged in PR #7,
`main` at `9dc5199`, frozen 2026-12-22 20:47 CET). Raw per-run
scripts, outputs and JSON data for the runs from 2026-12-22 20:57 CET
to 2026-12-23 13:57 CET are in `runs/2026-12-22/` and
`runs/2026-12-23/`. The sweep was stopped on 2026-12-23 by Aleznox's
decision to move to another problem; this file records the exact
state at that point so the work can be resumed or audited later.

## Method

Each alternative table of the larger move on configuration 3 was
swept by first-slot candidate in chunks (usually 32 candidates per
run). Every branch with a first-slot table was completed exhaustively
through the second and third slots. Capped or timed-out searches were
always treated as unknown, never as empty, and retried until decided;
no capped unknowns remain in the closed alternatives below. Every
table found was re-verified from the definitions (pairwise disjoint
matchings, exact edge coverage outside central+neighbour, one triple
per translation orbit, all triples distinct). Each run also checked
a fixed control: sample 0, candidate 7 has exactly 1 table. The
control matched in every run.

## What was verified computationally

Exhaustive searches for the stated finite cases. Of the 102
alternative tables of the larger move on configuration 3, **16 are
now closed exhaustively**: samples 0-4 and alternatives 12 and 26
(closed before PR #7), plus the nine alternatives below. 86 remain
untouched, and alternative 94 is partially swept.

Closed in this period, with no new central+6 configuration unless
stated:

- **Alternative 46 closed** (361/361 first-slot candidates, all
  branches completed, 0 configurations), 2026-12-22 22:17 CET.
- **Alternative 65 closed** (361/361, exactly 2 configurations, see
  below), 2026-12-23 00:17 CET.
- **Alternative 99 closed** (361/361, 0 configurations),
  2026-12-23 02:07 CET. This exhausted the smallest measured
  candidate pools (361).
- **Alternative 59 closed** (370/370, 0 configurations),
  2026-12-23 03:47 CET.
- **Alternative 62 closed** (370/370, 0 configurations),
  2026-12-23 05:27 CET.
- **Alternative 63 closed** (370/370, 0 configurations),
  2026-12-23 06:37 CET.
- **Alternative 71 closed** (370/370, 0 configurations),
  2026-12-23 08:27 CET.
- **Alternative 84 closed** (370/370, 0 configurations),
  2026-12-23 10:17 CET.
- **Alternative 90 closed** (370/370, 0 configurations),
  2026-12-23 12:17 CET.
- **Alternative 94 partial**: 320/370 first-slot candidates swept
  (indices 0-319, all branches completed, 0 configurations, 0 capped
  unknowns) when the sweep was stopped on 2026-12-23. Indices
  320-369 remain.

## Two new central+6 configurations from alternative 65

Alternative 65 is the first alternative of the larger move that
completes. It yields exactly two new central+6 configurations, both
with central starter 1121:

1. neighbours `[2877, 3176, 678, 15, 1831, 2145]`;
2. neighbours `[2877, 3176, 678, 15, 1831, 2501]`.

Both were re-verified independently from the definitions
(`runs/2026-12-22/audit_20261222_2227_verify7.py`). Together with the
five previously known configurations, **seven central+6
configurations are now known**.

Neither new configuration admits a direct seventh neighbour: all
disjoint seventh-neighbour candidates were tested exhaustively
(52 candidates for the first, 36 for the second; 0 with a table,
0 capped). All seven known configurations are therefore closed
exhaustively to a direct seventh neighbour.

## What this does not show

It does not prove central+7 impossible in general, does not decide
the 105 pairs or a full factorisation, and does not resolve
Erdős #835, which remains open. 86 of the 102 alternative tables
remain unexplored and alternative 94 is unfinished (320/370); the
sweep can be resumed by measured candidate-pool cost, or with a
filter of a genuinely different nature from those already measured
and discarded (see `CENTRAL_PLUS_SIX_AFTERNOON.md`).

## Reproduction

Each `runs/2026-12-22/audit_20261222_HHMM.py` and
`runs/2026-12-23/audit_20261223_HHMM.py` is a self-contained driver
apart from the exact-cover solver binary it invokes beside itself;
outputs are the matching `.out` / `.json` files.

- Runs up to 2026-12-22 22:17 CET invoke `audit_20261222_1837_dlx`,
  whose source `audit_20261222_1837_dlx.c` is already in the
  repository under `runs/2026-12-22/` (PR #7); compile it with
  `gcc -O2 -o audit_20261222_1837_dlx audit_20261222_1837_dlx.c` and
  place the binary beside the script.
- Runs from 2026-12-22 22:27 CET on invoke
  `audit_20261222_2227_solver`, whose source
  `runs/2026-12-22/audit_20261222_2227_solver.c` is included here;
  compile it with
  `gcc -O2 -o audit_20261222_2227_solver audit_20261222_2227_solver.c`
  and place the binary beside the script being run (for the
  2026-12-23 scripts, copy the binary into `runs/2026-12-23/`).
  The compiled binary itself is not included in this snapshot.

Every run first checks the fixed control (sample 0, candidate 7:
exactly 1 table) before sweeping its chunk, so a broken solver or
definition mismatch fails loudly instead of silently producing
empty results.
