# Erdős #835 (k=16): the "big move" alternatives of cfg3, enumerated completely

A single, self-contained, exactly checkable claim.

## What is claimed

In the cyclic model for k=16 (p=17; starters, tables and central+6
configurations are defined precisely in the script header), take the
explicit central+6 configuration cfg3 embedded in
`verify_bigmove_cfg3.py` (central starter 1121, neighbours
2283, 926, 3592, 2877, 3176, 678). Consider the 60 tasks obtained by
choosing one neighbour whose table is re-chosen (6 choices), releasing
three of the other five neighbours (10 choices), and keeping the
remaining two neighbours' tables fixed. Enumerating **all** tables for
the re-chosen neighbour compatible with the two fixed tables gives,
besides the original table (present in every task):

- exactly **120 alternative tables** counted with multiplicity over the
  60 tasks, **107 distinct**;
- **55 of the 60 tasks** have at least one alternative;
- alternatives per re-chosen neighbour position 0–5:
  **[21, 26, 10, 23, 16, 24]** (distinct per position
  [21, 26, 10, 19, 16, 15]), so neighbour position 2 (starter 3592)
  is the most rigid, with 10 alternatives (against 21 and 26 for
  positions 0 and 1, for example).

## What is not claimed

This does **not** resolve Erdős #835, does not prove that a central+7
configuration is impossible, and says nothing about completing any of
these alternative tables to a new central+6 configuration. It is an
exact enumeration about this one configuration and this one move.

## How to verify

One command, from this directory:

```sh
python3 verify_bigmove_cfg3.py
```

Requirements, stated plainly: Python 3 (standard library only) **and a
C compiler**. The 60 tasks total 1,658,625,991 exact-cover search
nodes, which is roughly an hour in pure Python with 4 workers but
minutes in C, so the search itself runs in the small C solver shipped
in this package, `dlx_fresh.c` (dancing-links Algorithm X, ~100 lines;
the same solver that produced the original enumeration of this move in
the project repository, with only input bounds checks added). The
Python script compiles it with `cc -O2 -std=c99 -Wall -Wextra` into a
temporary directory (set the `CC` environment variable to use a
different compiler), feeds each task's exact-cover instance
(120 edge columns + 40 orbit columns, one row per admissible triple)
to it, and distributes the 60 tasks over up to 4 parallel processes
(`--jobs N` to change; `--jobs 1` is serial).

Nothing is taken on trust from the C code except completeness of the
enumeration, which is the auditable Algorithm X in `dlx_fresh.c`
(branch on an uncovered column with the fewest candidate rows, try
every candidate row; no other pruning, and the script checks that the
solver's solution cap was not reached). The Python side re-derives the
3857 starters from the definitions, verifies cfg3 from the
definitions, verifies one explicitly embedded known alternative table
(positive control: the enumeration must rediscover it, and the
original table must reappear in every task), re-verifies **every**
table the solver returns directly from the definitions, and checks
that the total search-node count matches the original enumeration
exactly (1,658,625,991). It prints the result per task and ends with
`PASS`/`FAIL` and the total runtime.

Runtime: measured twice end to end on the author's shared VM at
19.9 and 20.2 minutes wall time with the default 4 workers — that VM
gives the job only about 1.5 CPUs of quota and other work was
competing for them. A single task takes about 24 seconds on an
unloaded core, so on an idle 4-core machine the full run should take
roughly 6–7 minutes (estimate from the per-task rate; the full idle
run has not been measured). Serially (`--jobs 1`) it is about
25 minutes of CPU time.

Repository: https://github.com/Aleznox/erdos-835 (MIT). This package is
merged in main under `verifiable/05-bigmove-cfg3/`.
