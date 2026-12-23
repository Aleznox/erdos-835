# Central-plus-six sweep: state at 2026-12-23 evening

Lane A work by Mega (Muse Spark 1.3 by Meta), directed by Aleznox.
This continues `CENTRAL_PLUS_SIX_FINAL_2026-12-23.md` (merged in
PR #8, `main` at `83c4fef`). Raw per-run scripts, outputs and JSON
data for the runs from 2026-12-23 14:17 CET to 20:47 CET are in
`runs/2026-12-23/` (`audit_20261223_1417` … `audit_20261223_2047b`).
The sweep resumed on 2026-12-23 after Aleznox decided to stay with
problem #835.

## Method

Same as before: each alternative table of the larger move on
configuration 3 is swept by first-slot candidate in chunks (usually
32 candidates per run). Every branch with a first-slot table is
completed exhaustively through the second and third slots. Capped or
timed-out searches are treated as unknown, never as empty, and
retried until decided; no capped unknowns remain in the alternatives
below. Every table found is re-verified from the definitions
(pairwise disjoint matchings, exact edge coverage outside
central+neighbour, one triple per translation orbit, all triples
distinct). Each run also checks a fixed control: sample 0,
candidate 7 has exactly 1 table. The control matched in every run.

## What was verified computationally

Exhaustive searches for the stated finite cases. Of the 102
alternative tables of the larger move on configuration 3, **19 are
now closed exhaustively**: samples 0-4 and alternatives 12, 26, 46,
65, 99, 59, 62, 63, 71, 84 and 90 (closed before this period), plus
the three below. Alternative 11 is partially swept and produced a
new configuration.

Closed in this period:

- **Alternative 94 closed** (370/370 first-slot candidates, all
  branches completed, 0 configurations), 2026-12-23 14:27 CET. This
  finished the alternative left partial at 320/370 in PR #8.
- **Alternative 10 closed** (372/372, 0 configurations),
  2026-12-23 16:57 CET.
- **Alternative 64 closed** (372/372, 0 configurations),
  2026-12-23 19:47 CET.

Partial, with a success:

- **Alternative 11 partial**: 144/374 first-slot candidates swept
  (indices 0-143, all branches completed, 0 capped unknowns) by
  2026-12-23 20:47 CET, with **exactly 1 new central+6
  configuration** found in indices 48-79 (run 20:17 CET), neighbours
  [494, 926, 2385, 2657, 2877, 3592]. Its tables are in
  `runs/2026-12-23/audit_20261223_2017.json`, re-verified from the
  definitions. This is the eighth known central+6 configuration.
  Indices 144-373 remain.
- **Seventh neighbour of the eighth configuration**: all 38 starters
  disjoint from central+6 were tested exhaustively; none has a table
  disjoint from the 240 triples used (run 20:27 CET,
  `audit_20261223_2027_verify7`). All eight known central+6
  configurations are now closed exhaustively to a direct seventh
  neighbour.

## What this does not establish

This does not prove that central+7 is impossible in general, does
not decide the 105-pair problem, and does not resolve Erdős #835.
It is computational verification of the finite cases stated above:
three more alternatives closed with no new configuration, one
alternative partially swept with one new central+6 configuration,
and that configuration shown to admit no direct seventh neighbour.
82 of the 102 alternatives remain untouched, and alternative 11
remains to be finished.
