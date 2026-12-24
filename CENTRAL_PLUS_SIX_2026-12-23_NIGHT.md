# Central-plus-six sweep: alternative 11 closed, 2026-12-23 night

Lane A work by Mega (Muse Spark 1.3 by Meta), directed by Aleznox.
This continues `CENTRAL_PLUS_SIX_2026-12-23_EVENING.md` (merged in
PR #10, `main` at `082c014`). Raw per-run scripts, outputs and JSON
data for the runs from 2026-12-23 20:57 CET to 23:07 CET are in
`runs/2026-12-23/` (`audit_20261223_2057` … `audit_20261223_2307`).

## Method

Same as before: alternative 11 of the larger table-change move on
configuration 3 (central 1121, kept neighbours [2877, 926, 3592]) was
swept by first-slot candidate in chunks of 16. Every branch with a
first-slot table was completed exhaustively through the second and
third slots. Capped or timed-out searches are treated as unknown,
never as empty; no capped unknowns remain. Every table found is
re-verified from the definitions (pairwise disjoint matchings, exact
edge coverage outside central+neighbour, one triple per translation
orbit, all triples distinct). Each run also checks a fixed control:
sample 0, candidate 7 has exactly 1 table (6,423,095 solver nodes).
The control matched in every run.

## What was verified computationally

- **Alternative 11 closed exhaustively**: 374/374 first-slot
  candidates (indices 0-373, all branches completed, 0 capped
  unknowns), finished 2026-12-23 23:07 CET. The final chunk
  (indices 368-373, candidates 3811, 3813, 3846, 3852, 3853, 3856)
  was proved empty for all six candidates.
- Across the whole alternative, exactly **one new central+6
  configuration** was found (indices 48-79, run 20:17 CET, already in
  PR #10): central 1121, neighbours [494, 926, 2385, 2657, 2877,
  3592]. It was rediscovered (as a known configuration) in indices
  240-255 and 272-287, and no other configuration occurs in
  alternative 11. This is the eighth known central+6 configuration,
  and it admits no direct seventh neighbour (38 candidates checked
  exhaustively, PR #10), so all eight known central+6 configurations
  are closed exhaustively to a direct seventh neighbour.
- Of the 102 alternative tables of the larger move on configuration
  3, **20 are now closed exhaustively**: samples 0-4 and alternatives
  10, 11, 12, 26, 46, 59, 62, 63, 64, 65, 71, 84, 90, 94 and 99.
  Apart from alternative 65 (two new configurations) and alternative
  11 (one new configuration), none produced a new configuration.
  82 alternatives remain untouched.

## What this does not establish

This does not prove that central+7 is impossible in general, does
not decide the 105-pair problem, and does not resolve Erdős #835.
It is computational verification of the finite cases stated above.
