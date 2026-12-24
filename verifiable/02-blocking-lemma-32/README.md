# Erdős #835 (k=16): exact blocking lemma — every table blocks exactly 32 of 456 candidates

A single, self-contained, exactly checkable claim, with a short counting
proof and a script that verifies every finite ingredient exhaustively.

## Definitions

Cyclic model, p=17. A *starter* is a perfect matching of the nonzero
residues mod 17 using each circular distance 1..8 exactly once (3857
starters, enumerated deterministically in the script). Fix a *central*
starter C; a *neighbour* is a starter edge-disjoint from C. The *family*
(candidate set) of a neighbour N is
F(C, N) = {triples on Z/17 with no edge in C or in N}.
A *table* for (C, N) is a set of 40 triples whose 120 edges are exactly
the edges in neither C nor N, one triple from each of the 40 translation
orbits of triples. Tables for distinct neighbours are *compatible* if
pairwise triple-disjoint; a candidate of a further family is *blocked*
by earlier tables if it already occurs in one of them.

## What is claimed

If C, N, N′ are pairwise edge-disjoint starters and T is a table for
(C, N), then |F(C, N′)| = 456 and |T ∩ F(C, N′)| = 32: exactly 32 of the
40 triples of T lie in the other family, blocking 32 of its 456
candidates. More generally, k pairwise compatible tables for pairwise
edge-disjoint neighbours of C block exactly 32k candidates of the family
of any further neighbour edge-disjoint from C and from all k neighbours,
leaving exactly 456 − 32k unblocked candidates.

The pairwise-disjointness hypothesis is essential: without it the count
need not be 32 (the script exhibits a case with 33).

## Short counting proof

*|F(C, N)| = 456.* Of the 680 triples, those meeting one of the 16 edges
of C ∪ N number 16·15 − 16 = 224: each such edge lies in 15 triples, the
16 triples containing two of these edges (one at each nonzero vertex,
where the C-edge and N-edge meet) are counted twice, and no triple
contains three (C ∪ N is a union of even cycles). Hence 680 − 224 = 456.

*Exactly 32.* The 8 edges of N′ lie outside C ∪ N, so each lies in
exactly one triple of T, since T partitions the 120 edges outside
C ∪ N. No triple contains two edges of N′ (they are vertex-disjoint; a
triple has 3 vertices), so exactly 8 triples of T contain an N′-edge and
lie outside F(C, N′). The other 40 − 8 = 32 triples of T avoid C and N′,
i.e. lie in F(C, N′). (The orbit condition on tables is not used.)

*32k.* Compatible tables are triple-disjoint, so their 32 blocked
candidates each are distinct.

## What is not claimed

This does not resolve Erdős #835, which remains open; it claims neither
existence nor impossibility of the colouring, nor that a central+7
configuration does or does not exist. It is a counting lemma about the
central+neighbours model. No claim of bibliographic novelty is made: the
lemma may well be known in the Steiner-system / starter literature, and
no literature search is asserted here.

## How to verify

One command, Python 3 standard library only, no dependencies:

```sh
python3 verify_blocking_32.py
```

The script re-derives the 3857 starters from the definitions, then:

1. checks that no triple contains two edges of any starter
   (3857 × 680 checks);
2. checks |F(C, N)| = 456 for all 4,457,408 unordered edge-disjoint
   starter pairs — every central, every family;
3. for the fixed central 1121 (2275 neighbours), checks the structural
   ingredients for all 2,995,278 ordered pairs of mutually disjoint
   neighbours (8 outside edges each, hence 40 − 8 = 32 blocked for any
   table, by the proof above);
4. checks the conclusion directly on explicit tables: one known
   central+6 configuration, verified from the definitions, all 63
   nonempty subsets of its 6 tables (k = 1..6) against every eligible
   target family — 30,117 direct checks, blocked count exactly 32k in
   every case (32, 64, 96, 128, 160, 192), with a positive control
   (own-family intersections 40; six tables block 192 of 456, leaving
   264) and a sensitivity control (dropping disjointness gives 33, not
   32).

It does not enumerate all tables of all families: steps 1–3 verify
exhaustively the finite facts the counting proof uses for an arbitrary
table, and step 4 verifies the conclusion itself on explicit tables
against every eligible target family. It prints the key numbers and ends
with `PASS`/`FAIL`.

Runtime on the author's machine: 11-21 seconds across two runs
(CPU-shared; pure Python, well under a minute).

Repository: https://github.com/Aleznox/erdos-835 (MIT), at
`verifiable/02-blocking-lemma-32/`. Run the command above from that
directory.
