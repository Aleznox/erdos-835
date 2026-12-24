# Erdős #835 (k=16): eight central+6 configurations admit no seventh neighbour

A single, self-contained, exactly checkable claim.

## What is claimed

In the cyclic model for k=16 (p=17; starters, tables and central+6
configurations are defined precisely in the script header), each of the
eight explicit central+6 configurations embedded in
`verify_seventh_neighbour.py` is closed to a direct seventh neighbour:
every starter disjoint from the central starter and from all six neighbours
(335 candidates in total across the eight configurations) admits no table
compatible with the six existing tables.

## What is not claimed

This does **not** prove that a central+7 configuration is impossible in
general, does not rule out other central+6 configurations, and does not
resolve Erdős #835, which remains open. Neither existence nor impossibility
of the colouring is claimed.

## How to verify

One command, Python 3 standard library only, no dependencies:

```sh
cd verifiable/01-seventh-neighbour
python3 verify_seventh_neighbour.py
```

The script re-derives the 3857 starters from the definitions, verifies each
configuration from the definitions, runs a positive control (the same exact
solver must find a table that is known to exist, and that table is verified),
then exhaustively tests every seventh-neighbour candidate by exact cover
(Algorithm X; no caps, no timeouts, no case-skipping heuristics). It prints
the candidate count and solution count per configuration and ends with
`PASS`/`FAIL` and the total runtime. Expected result: 335 candidates tested,
0 with a compatible table.

Runtime on the author's machine: 604.8 s wall time on a loaded 4-core VM (about 6 minutes of total
CPU time; candidates are tested in parallel across cores, so an idle
multicore machine should finish in a few minutes).

Repository: https://github.com/Aleznox/erdos-835 (MIT). This package
lives in `verifiable/01-seventh-neighbour/`.
