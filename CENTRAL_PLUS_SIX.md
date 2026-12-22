# Central + six neighbours: compatible configurations exist (lane A, 2026-12-21)

Status labels used below: **proved** (counting argument), **verified
computationally** (exhaustive search for the stated finite cases, tables
re-verified from the definitions), **numerical evidence** (heuristics and
benchmarks). Nothing here decides the 105 pairs, a full central+16
factorisation, or Erdős problem #835.

Context: the previous lane A upload (PR #4, merged as `190bbcb`) recorded
three fixed central+6 tuples with no compatible choice of six tables and two
discarded SAT strengthenings. This note records the work done later the same
day (21:07–23:17 CET). A central+6 configuration is a central starter, six
pairwise disjoint neighbour starters, and one 40-triple table per
(central, neighbour) pair, the six tables pairwise disjoint (240 distinct
triples, one per translation orbit in each table, exact cover of the 120
edges outside each pair of matchings).

## Why fixed tuples fail (numerical evidence + one proved lemma)

- `central_counting_heuristic.py` / `.json`: exact compatible-choice counts
  for the greedy0 and seed835 families versus independence heuristics. The
  expected number of compatible six-choices per fixed tuple is of order
  0.006–0.61 depending on the model, so a fixed tuple failing is expected by
  counting alone; it is not evidence of a structural prohibition.
- `central_correlation.py` / `.json`: **proved lemma** — every table of a
  (central, neighbour *i*) pair has exactly 32 of its 40 triples inside the
  456 candidates of any other (central, neighbour *j*) pair (the 8 edges of
  matching *j* are each covered by a distinct triple of the table). Hence *k*
  compatible tables block exactly 32*k* candidates of the next family.
  Measured extension counts are 1.54× / 2.56× / 4.68× / 9.48× (greedy0) the
  random-subset prediction for *k* = 1..4: the real tables avoid each other
  better than random; the die-off is candidate depletion, partly compensated
  by structure. Extrapolated expectation is ~0.01 compatible six-choices per
  random tuple, so the tuple must be chosen guided, not fixed first.

## Guided replacement finds central+6 (verified computationally)

- `central_replace_sixth.py` / `.json`, `central_verify_six.py`,
  `central_six_configs.json`: for every compatible five-choice of greedy0
  and seed835, every disjoint sixth neighbour alternative was tested
  (16,822 DLX cap-1 tasks, exhaustive in the negatives). Exactly 4
  extensions exist, giving 4 compatible central+6 configurations
  (central 0 with neighbours 472/773/1082/1332/1624/2991 and
  218/472/1082/1332/1624/2239; central 1121 with
  2283/3592/2877/1341/3176/2152 and 2283/926/3592/2877/3176/678), each
  re-verified from the definitions. None extends directly to a seventh
  neighbour (all 37–43 disjoint candidates tested per configuration).
  This refutes universal central+6 incompatibility; it does not give
  central+7 or a factorisation.

## Isolation under neighbour replacement (verified computationally)

- `central_replace_bfs.py` / `.json` with `central_dlx.c`: replacing one
  neighbour with the other five tables fixed — 2,269 exhaustive tasks; the
  only successes are the 24 original controls. The sixth neighbour is unique
  given any five of the tables.
- `central_replace_two.py` / `.json`: replacing two neighbours with four
  tables fixed — all 60 omitted pairs, 12,014 candidates, all their tables
  enumerated. 44 alternative neighbours have a table, but no two pair up;
  the only 60 pairings reproduce the 4 original configurations.
- `central_seed836.py`, `central_seed837.py` (+ summaries): two further
  seeded tuples (centrals 2515 and 161) gave no guided central+6 at all
  (9,302 and 8,986 sixth-replacement tasks, 0 extensions). Compatible
  central+6 configurations are rare between seeds too.

## Table-change moves (verified computationally)

Recipe (`central_table_change_sample.py`, `central_table_change_extend.py`,
`central_table_change_cfg.py`, DLX in `dlx_fresh.c`): fix 3 tables, free 2
neighbours, and re-choose the table of a fourth neighbour that stays
(60 combinations, all compatible tables enumerated, original table as
control), then try to refill the freed neighbours exhaustively.

- Configurations 0, 1, 2: 6, 10 and 7 alternative tables respectively;
  6, 15 and 3 fifth neighbours in total; none reaches a sixth. No new
  configuration (`central_table_change*_sample/extend.json`).
- Configuration 3: 8 alternative tables; one of them (re-choosing neighbour
  678 while omitting 2283/926) refills to a **new** central+6 configuration
  (central 1121, neighbours 678/775/1498/2877/3176/3592;
  `central_cfg3_new_verify.py`, `central_six_configs_cfg3_new.json`),
  re-verified from the definitions. It has no seventh neighbour (0/47).
- Iterating the same recipe on the new configuration
  (`central_cfg4_new_verify.py`, `central_six_configs_cfg4_new.json`) only
  returns to configuration 3: the move is reversible and the known
  move-graph component has exactly these two configurations. No seventh
  neighbour (0/43).

So there are now 5 known compatible central+6 configurations, none with a
seventh neighbour, and the moves tried so far do not leave the known set
except for the single cfg3↔cfg4 edge. This does **not** prove central+7
impossible.

## Larger move: cost probe only (numerical evidence)

`central_bigmove_sample.py` / `central_bigmove_cfg3_sonda.json`: freeing 3
neighbours of configuration 3 and re-choosing one staying table, one task
per neighbour (6 tasks) completed uncapped in 77.1 s wall, controls present,
11 alternative tables, median 27.4M DLX nodes. The full 60-task enumeration
was still running when this snapshot was frozen and is **not** included as
a result.

## Reproducing

Scripts run from the repository root and read/write the JSON files beside
them. Native helpers are not committed; build them first:

- `enumerate_native` and `enumerate_native2`: `enumerate.c` compiled with
  `-O3 -march=native` (used by the seed/replacement scripts);
- `dlx_fresh`: from `dlx_fresh.c`; `central_dlx`: from `central_dlx.c`.

`central_greedy0_tables*.json` and `central_seed835_tables*.json` are the
enumerated families consumed by the counting/correlation analyses.
