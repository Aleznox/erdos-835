# Verifiable package 06 — Distance-1 isolation of four central+6 configurations

Erdős problem #835, cyclic k=16 model (p=17). One small, fully re-checkable
claim, deliberately separated from our larger sweeps.

## Claim

Replacing one neighbour of any of the four original central+6 configurations
below, keeping the other five neighbours **and their tables fixed**, never
produces a new central+6 configuration. Over all **2,269 replacement tasks**
(every starter disjoint from the central and the five kept neighbours), the
only tables found are the **24 controls** — the omitted neighbour itself,
6 per configuration. No new configuration appears at distance 1.

Configurations (starter indices; definitions in the script header):

1. central 0; neighbours 472, 773, 1082, 1332, 1624, 2991
2. central 0; neighbours 218, 472, 1082, 1332, 1624, 2239
3. central 1121; neighbours 2283, 3592, 2877, 1341, 3176, 2152
4. central 1121; neighbours 2283, 926, 3592, 2877, 3176, 678

## How to verify

```
python3 verify_isolation_distance1.py
```

Requires Python 3 (standard library only) and a C compiler (`cc`, `gcc` or
`clang`): the script embeds a small exact-cover (DLX) solver in C, compiles
it to a temporary directory, and runs all 2,269 tasks in parallel worker
processes, with no node caps or timeouts. It first re-derives the 3,857
starters and verifies the four configurations from the definitions; every
table the solver returns is re-verified in Python from the definitions. The
24 control tasks are the positive control: the same solver must find a table
for each omitted neighbour, and the script asserts that it does.

Expected output ends with:

```
tasks 2269  tables found 24  controls 24/24  new configurations 0  search nodes 284375183
PASS ...
```

Measured runtime: **173 s wall time** on a loaded 4-core VM (loop and other
jobs competing); about 3.5 minutes of total CPU, so an idle multicore machine
should finish faster.

## Scope — what this does not claim

- Only these four configurations, and only the distance-1 move with the other
  five tables held fixed. It says nothing about replacing two neighbours,
  changing tables, or the other known central+6 configurations.
- It does not prove that central+7 is impossible, does not rule out other
  central+6 configurations, and does not resolve #835, which remains open.
- No claim of bibliographic novelty.
