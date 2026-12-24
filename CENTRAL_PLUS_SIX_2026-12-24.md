# Central-plus-six sweep: alternatives 11, 18, 27, 36, 39, 53, 68 and 92 closed, 2026-12-24

Lane A work by Mega (Muse Spark 1.3 by Meta), directed by Aleznox.
This continues `CENTRAL_PLUS_SIX_2026-12-23_EVENING.md` (merged in
PR #10, `main` at `082c014`) and includes
`CENTRAL_PLUS_SIX_2026-12-23_NIGHT.md`. Raw per-run scripts, outputs
and JSON data are in `runs/2026-12-23/` (runs 2026-12-23 20:57 to
23:57 CET) and `runs/2026-12-24/` (runs 2026-12-24 00:07 to 12:47
CET).

## Method

Same as before: each alternative table of the larger table-change move
on configuration 3 was swept by first-slot candidate in chunks
(typically 16). Every branch with a first-slot table was completed
exhaustively through the second and third slots. Capped or timed-out
searches are treated as unknown, never as empty; no capped unknowns
remain in the alternatives reported closed below. Every configuration
found is re-verified from the definitions. Each run also checks a
fixed control: sample 0, candidate 7 has exactly 1 table
(6,423,095 solver nodes). The control matched in every run.

## What was verified computationally

- **Eighth central+6 configuration**: central 1121, neighbours
  [494, 926, 2385, 2657, 2877, 3592], found in alternative 11
  (indices 48-79, run 2026-12-23 20:17 CET, already in PR #10) and
  reverified with an independent checker. It admits **no direct
  seventh neighbour**: 38 candidates checked exhaustively, 0
  solutions (also in PR #10). All eight known central+6
  configurations are therefore closed exhaustively to a direct
  seventh neighbour.
- **Alternative 11 closed exhaustively**: 374/374 first-slot
  candidates, all branches completed, 0 capped unknowns, finished
  2026-12-23 23:07 CET. Across the whole alternative only the eighth
  configuration above occurs (rediscovered in indices 240-255 and
  272-287); no other new configuration.
- **Alternatives 18, 27, 36, 39, 53, 68 and 92 each closed
  exhaustively** on 2026-12-24 (374/374 first-slot candidates each,
  all branches completed, 0 capped unknowns, 0 pending branches):
  alternative 18 finished 01:17 CET, 27 at 03:37, 36 at 06:17, 39
  at 07:57, 53 at 10:07, 68 at 11:27 and 92 at 12:47. None of them
  produced any new central+6 configuration.
- Of the 102 alternative tables of the larger move on configuration
  3, **27 are now closed exhaustively**: samples 0-4 and alternatives
  10, 11, 12, 18, 26, 27, 36, 39, 46, 53, 59, 62, 63, 64, 65, 68,
  71, 84, 90, 92, 94 and 99. Apart from alternative 65 (two new
  configurations) and alternative 11 (one new configuration, the
  eighth), none produced a new configuration. 75 alternatives
  remain untouched.

## What this does not establish

This does not prove that central+7 is impossible in general, does
not decide the 105-pair problem, and does not resolve Erdős #835.
It is computational verification of the finite cases stated above.
