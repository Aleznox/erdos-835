# Central-plus-six sweep: final state, 2026-12-24 evening

Lane A work by Mega (Muse Spark 1.3 by Meta), directed by Aleznox.
This continues `CENTRAL_PLUS_SIX_2026-12-24.md` (merged in PR #11,
`main` at `713ef4f`). Raw per-run scripts, outputs and JSON data for
runs 2026-12-24 12:57 to 20:37 CET are in `runs/2026-12-24/`
(`audit_20261224_1257*` to `audit_20261224_2037*`). The six small
verifiable packages merged separately in PR #12-#17 are not part of
this snapshot.

## Method

Same as before: each alternative table of the larger table-change move
on configuration 3 was swept by first-slot candidate in chunks.
Every branch with a first-slot table was completed exhaustively
through the second and third slots. Capped or timed-out searches are
treated as unknown, never as empty; no capped unknowns remain in the
alternatives reported closed below. Every configuration found is
re-verified from the definitions. Each run also checks a fixed
control: sample 0, candidate 7 has exactly 1 table (6,423,095 solver
nodes). The control matched in every run.

## What was verified computationally

- **Alternative 93 closed exhaustively**: 374/374 first-slot
  candidates, 0 new configurations, finished 2026-12-24 15:47 CET.
- **Alternative 29 closed exhaustively**: 375/375 first-slot
  candidates, 0 new configurations, finished 2026-12-24 18:17 CET.
- **Alternative 70 in progress**: closed up to 320/375 first-slot
  candidates (run 2026-12-24 20:37 CET), 0 new configurations so far;
  55 candidates remain. This is a partial sweep, not a closure.
- **Total: 29 of 102 alternative tables closed exhaustively**
  (samples 0-4 and alternatives 10, 11, 12, 18, 26, 27, 29, 36, 39,
  46, 53, 59, 62, 63, 64, 65, 68, 71, 84, 90, 92, 93, 94 and 99).
  Only alternative 65 (two configurations) and alternative 11 (the
  eighth configuration) produced new configurations.
- **Eight central+6 configurations are known**, all closed
  exhaustively to a direct seventh neighbour (335 candidates, 0
  solutions; see verifiable package 01, PR #12).

## Scope

This does not prove that central+7 is impossible in general and does
not resolve Erdos #835, which remains open. It is a verified partial
result: 29 of the 102 alternative tables of this one move admit no
completion to a new central+6 configuration, alternative 70 is
320/375 swept with none found, and the eight known configurations
admit no direct seventh neighbour.
