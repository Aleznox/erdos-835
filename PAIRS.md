# The 105 simultaneous extensions in Erdős #835

## Scope

All indices below start at zero. We consider k=16 and an order-17 point symmetry that permutes the colours. The result here excludes the starter partition in witness.json, **even if every triple is allowed to change**. It does not exclude arbitrary starter partitions or arbitrary colourings.

## Reduction

Write F for the fifteen fixed points. Label the other points and the colours by residues modulo 17, with the symmetry adding one on both sets. This is possible by the prime-order analysis in README.md. Normalize the block F plus point 0 to have colour zero. Each 15-set has all colours on its extensions, since the union of any two extensions has size 17. On every translation orbit of 16-sets there is exactly one block of colour zero.

For i in F let M_i be the pairs of residues completing F minus i to colour zero. For each residue u, the extensions of (F minus i) plus u show that M_i is a matching of the 16 nonzero residues, with 0 excluded because it completes F. Every circular distance occurs once by translation. The 17-set F plus a pair of nonzero residues shows that the 15 matchings partition the edges on the nonzero residues.

For two omitted indices i,j let L_ij be the triples of residues completing the remaining 13 fixed points to colour zero. Every one of the 40 translation orbits of triples must occur once. Given a pair of residues, the corresponding 15-set can be extended either by restoring i or j or by adding a third residue. Therefore L_ij covers each edge of K17 outside M_i and M_j once and covers none of those two matchings. Conversely these tests express all lower extension conditions for this pair.

Two tables L_ij and L_ih for distinct j,h must share no triple. Otherwise their two blocks have intersection 15 and the same colour. By translation this also excludes all conflicts of nonzero colours. Tables for disjoint index pairs cannot create such a conflict as they already differ in two fixed points. There are exactly 8400 permitted incidences (i,t) between indices and triples, since for each i exactly 8 times 15 triples contain a matching edge. Choosing 105 times 40 triples uses 8400 incidences. Thus the disjointness condition saturates every permitted incidence. This argument concerns the first three layers only.

Equivalently, fix one translation orbit of triples. It has 17 triples, exactly three containing residue 0. For any one of its triples, the chosen pair tables containing it form a matching on the indices not excluded by its matching edges: 6 edges on 12 indices for a triple not containing 0, or 7 edges on 14 indices for a triple containing 0. Each omitted-index pair must occur once in the orbit, so these 17 small matchings partition all 105 edges of `K_15`. This orbit-level decomposition is enforced by the pair-orbit and local-incidence constraints in the SAT models.

## Computation

For each pair there are 456 candidate triples. Indeed each of the 16 forbidden edges excludes 15 triples, with 16 double counts at the vertices of the two matchings and no triangles in their union. An exact cover has 160 columns (120 edges and 40 orbits). Each row covers three edges and one orbit.

Running python audit.py individual.json verifies 105 individual tables directly and checks their 17 translates. These particular tables violate 2931 incidences counted with excess multiplicity. For example L_01 and L_02 both contain (1,10,11). Failure of this assembly alone would prove nothing about alternative choices.

To settle the simultaneous question it suffices to keep the six pairs (0,y), y=1 through 6. Exhaustively enumerate each table, then count disjoint choices. The first column gives y in the order used to add the tables.

| y | Exact covers for this pair | Compatible choices so far |
|---|---:|---:|
| 1 | 452 | 452 |
| 2 | 471 | 15367 |
| 6 | 484 | 33686 |
| 5 | 490 | 3901 |
| 3 | 499 | 18 |
| 4 | 521 | 0 |

Consequently even the seven labelled matchings M_0 through M_6 cannot coexist in a solution with the stated action. The particular L_01 of witness.json plays no role in this negative result.

## Why the enumeration is exhaustive

In enumerate.c each column stores a bit for each available row containing it, with bit 15 reserved for already covered columns. The program checks that degrees are at most 15. For each selected row its precomputed mask removes all rows intersecting it. Covered columns retain their high bit and are skipped. The ordinary build imposes no extra exclusions. The optional SIMD path chooses the same minimum using the degree in bits 8 to 12 and the column index in bits 0 to 7. At depth d precisely 4d columns are covered. Every completion must contain exactly one available row meeting the chosen uncovered column, so branching over its bits partitions all completions. Zero degree ends a branch. Depth 40 is a complete cover.

combine.py constructs for each pair of domains a mask of allowed later rows for each earlier row. Intersection with the current options retains exactly the tables disjoint from all earlier choices. The recursion visits all compatible choices once. A second review independently checked all 2917 output tables and reproduced the prefix counts by successively forming unions of disjoint triple sets. That review did not independently repeat the exhaustive C generation.

## Reproduction

Use Python 3.13 without -O and a C compiler with GCC or Clang builtins. The following commands run from the repository root. The scalar build works without AVX-512. On the research machine Zig 0.13 was used as the compiler via zig cc with -march=native for acceleration.

    python verify.py
    python audit.py individual.json
    cc -O3 enumerate.c -o fast.exe
    python free.py 1 2 3 4 5 6
    python combine.py free 1 2 3 4 5 6

The last two commands regenerate domains and count compatible choices. Use a clean checkout. The summary of local tables can be verified without a compiler. The local positive witnesses and the exhaustive negative computation have different purposes.

## Full 105-table SAT encoding

`all105_sat.py` also expresses the complete compatibility problem for this fixed starter. It creates a Boolean variable `x[i,j,t]` exactly when triple `t` is permitted for the omitted-index pair `{i,j}`. For each pair, exact-one constraints cover each of the 120 required edges and each of the 40 translation orbits. For each index `i` and triple `t` avoiding `M_i`, exactly one incident table `{i,j}` must use `t`. These incidence constraints express both disjointness and saturation: each index has 560 permitted triples and its 14 tables contain 14·40=560 triples in total. Triples using an edge of `M_i` are excluded.

With the checked `witness.json`, the encoder builds 47,880 primary variables and 25,200 exact-one groups (16,800 pair-cover groups and 8,400 incidence groups). It encodes the at-most-one sides with PySAT's sequential counter and invokes Glucose4 by default. Install `python-sat==1.9.dev27` and run `python all105_sat.py` from the repository root. Set `ERDOS835_SOLVER=cadical195` to use PySAT's Cadical195 instead. The program reports SAT/UNSAT only if the solver returns. This full SAT run is an additional encoding of the same necessary conditions; it is not the basis for the six-pair exclusion above, which is already established by exhaustive exact-cover enumeration. The current Windows runs with both solvers had not returned after several minutes; no SAT verdict is claimed here.

## Allowing every starter factorization

`all105_any_starter_sat.py` removes the fixed-`witness.json` restriction. It chooses each of the 15 matchings `M_i` from all 3,857 starters of `Z_17`, and requires the choices to partition the 120 edges of `K_16`. Boolean variables `z[i,e]` record whether the chosen `M_i` contains edge `e`; variables `x[i,j,t]` select triples for all 105 tables. For every omitted-index pair and every edge of `K_17`, an exact-one constraint says that the edge is either in one of `M_i,M_j` or is covered once by the pair's triple table. Each table also uses one triple from each translation orbit. Finally, a triple cannot occur in two tables with the same omitted index. Since each of the 14 tables at index `i` has 40 triples, that last condition selects 560 distinct triples; exactly 560 triples avoid the eight edges of `M_i`, so it enforces full incidence saturation.

The reference selector model has 188,895 primary variables, 972,480 sequential-counter auxiliaries and 28,815 cardinality groups. The smaller `all105_edge_sat.py` encodes each matching directly by edge variables: exactly one edge of each circular distance 1 through 8, with at most one chosen edge at each vertex. Eight disjoint edges cover the 16 vertices, so these conditions characterize precisely the 3,857 starters generated by `starters.py`. An independent recursion that chooses one edge per distance and rejects vertex collisions also counted 3,857 (116,325 recursion nodes). The SAT model requires the 15 matchings to partition `K_16` and lexicographically orders their edge vectors to remove label permutations. It also normalizes the least matching under all 16 nonzero residue multipliers. Multipliers preserve the starter class and permute the 40 triple orbits; direct checks confirmed both facts. The all-105 pair tables and local incidence conditions are otherwise the same. This direct model has 76,680 primary variables, 458,640 sequential-counter auxiliaries and 29,160 cardinality groups. A SAT model is independently checked against all 15 matching choices, all 105 edge and orbit covers, and all 8,400 saturated incidences; if one is found, the script writes the path named by `ERDOS835_OUTPUT` (default `lower105_any_starter.json`). An UNSAT answer would rule out every order-17 starter factorization at this three-layer level. CaDiCaL 1.95 and 3.0 are searching the direct encoding independently; neither has returned a verdict. No conclusion about all order-17 actions or asymmetric colourings is claimed.

## Per-orbit availability audit

`pair_orbit_precheck.py` checks all 7,436,296 unordered pairs of distinct starters and identifies 4,457,408 edge-disjoint pairs, the only kind that can occur in a matching factorization. For each of the 40 translation orbits it counts triples that avoid both matchings. Every distinct starter pair has at least 11 available representatives in every orbit (7,430,472 pairs have a minimum of 11; 5,824 have a minimum of 12). Every edge-disjoint pair has exactly 456 available representatives in total and at least 11 in each orbit. Its largest orbit-domain size is 12 for 806,184 pairs, 13 for 3,540,200 pairs and 14 for 111,024 pairs. Thus no pair is ruled out by an empty orbit domain alone. This is only a local necessary-condition audit: it does not select representatives, certify an edge-disjoint table, or imply that a factorization of all 15 matchings exists.

`starter_pair_orbits.py` reduces the edge-disjoint pair universe under multiplication by the nonzero residues modulo 17. This action preserves starters and sends triple translation orbits to triple translation orbits, so pair-table existence is invariant under it. The 4,457,408 unordered edge-disjoint pairs form 278,658 equivalence classes: 278,518 classes of size 16 and 140 of size 8. This gives a 16-fold reduction for a future exhaustive pair-table existence check.

## Representative sample of pair tables

`starter_pair_orbits.py pair_representatives.txt` additionally writes one representative `i j size` per class, sorted by `(size, i, j)`; the generated file is not committed. `pair_sample.py` independently verifies that the multiplier orbits of these representatives partition all 4,457,408 edge-disjoint pairs, by expanding every orbit and comparing the resulting sorted pair codes with a from-scratch enumeration of the disjoint pairs. It then samples representatives systematically within each class-size stratum (indices `floor((2k+1)N/(2n))` in the sorted stratum, no randomness) and tests pair-table existence with the exact-cover counter in `enumerate.c`, now accepting an optional count cap. Counting beyond the first table is disproportionately expensive in this search order (for the witness pair above, even a cap of 8 did not finish within 15 seconds, although the first table took 0.11 seconds), so the sample uses cap 1: existence, not abundance. Every first table returned is rechecked in Python directly from the definitions.

Reproduction (Python 3.12, NumPy, scalar C build; timings from one shared-CPU virtual machine, so node counts are the more portable measure):

    python starter_pair_orbits.py pair_representatives.txt
    cc -O3 enumerate.c -o pair_counter
    python pair_sample.py pair_representatives.txt --sample8 20 --sample16 180 --cap 1 --counter ./pair_counter --timeout 60

The counts reproduced were 3,857 starters (0.3 s), 4,457,408 edge-disjoint pairs and 278,658 classes (31.8 s), and the partition check took 5.0 s. All 200 sampled classes (20 of size 8, 180 of size 16) have a pair table; there were no timeouts at 60 seconds per class. Search nodes per class had median 1,824,955, mean 2,259,164 and maximum 11,399,418; wall time per class had median 2.12 s, mean 2.49 s and maximum 12.05 s.

This is evidence, not a proof, that pair-by-pair existence may hold for every class: a systematic sample is not a random one, and a hypothetical class without a table would require exhausting its search tree, which could cost far more than finding a first table. At the sampled mean, checking all 278,658 classes this way would take about 193 hours on one such core (bootstrap interval for the mean alone: roughly 170 to 218 hours), most likely to eliminate no pair at all. The pair-by-pair exhaustive check is therefore not the next step. The next step is simultaneous restrictions: a central matching together with all its neighbours in a hypothetical factorization, or a stronger encoding/solver for the all-105 SAT model above, where incompatibilities between tables can actually appear.


## Pairwise at-most-one encoding and a local CDCL benchmark

Every exact-one group in the models above has at most 17 variables, so
`sat_pairwise.py` encodes each group as one long clause plus all pairwise
binary clauses, with no auxiliary variables at all:

| model | variables | clauses | groups | max group | sequential-counter auxiliaries avoided |
|---|---:|---:|---:|---:|---:|
| one witness pair table | 456 | 9,683 | 160 | 13 | 1,664 |
| six witness pairs `(0,y)`, disjoint tables | 2,736 | 63,602 | 1,520 | 13 | — |
| fixed witness, all 105 tables, incidence | 47,880 | 1,525,688 | 25,200 | 14 | 262,080 |
| any starter, all 105 tables (`all105_edge_sat.py` model) | 76,680 | 3,889,320 | 29,160 | 17 | 458,640 |

The last auxiliary count matches the sequential-counter figure quoted
above, which cross-checks the group census. `sat_pairwise.py` writes
DIMACS plus a JSON variable map; `sat_verify.py` rechecks any satisfying
assignment directly from the definitions (matchings, tables, incidence
saturation), so a SAT answer never has to be trusted from the solver.

No SAT solver was available in the working VM, so `sat_cdcl.cpp` is a
compact MiniSat-style CDCL solver (watched literals, 1UIP learning,
VSIDS, phase saving, Luby restarts, learnt-clause deletion). It agreed
with brute force on 800 random small CNFs. On the calibration cases it
is much weaker than the exact-cover counter: one witness pair table
took 8.7 s with true initial phase (86,355 conflicts; false initial
phase timed out at 120 s), against 0.11 s for `enumerate.c`. A starter
triple that timed out under DLX and the known-UNSAT six-pair witness
case both timed out at 90 s. A MILP encoding (HiGHS) did not solve even
one pair table in 30 s. Conclusion: the pairwise encoding is ready and
compact, but deciding the six-pair, fixed-105 or any-starter instances
needs a production solver (CaDiCaL) on these DIMACS files; the local
solver's timeouts prove nothing, and an UNSAT from it would be
computational evidence without a DRAT certificate.

Reproduction:

    python sat_pairwise.py pair        # also: six, all105, any105,
                                       # triangle i j k
    g++ -O3 -std=c++17 -o sat_cdcl sat_cdcl.cpp
    ./sat_cdcl sat_pair.cnf --seconds 60 --phase 1 > pair.out
    python sat_verify.py pair pair.out

### Learned-clause minimization ablation (2026-12-21, later run)

Adding Sörensson–Biere learned-clause minimization to `sat_cdcl.cpp`
(validated against brute force on 800 random small CNFs, 2,400 runs
including restart/phase variants, 0 mismatches) changed the calibration
pair table from 86,355 conflicts / 8.6 s to 13,559 conflicts / 0.79 s
with true initial phase; the model was rechecked from the definitions.
A learned-clause cap (`--learnt-cap 30000`, restart and reduce on
reaching it) raised throughput on the known-UNSAT six-pair case from
1.11M to 1.41M conflicts in 120 s, still UNKNOWN. The triple
(69, 1933, 3054) also remained UNKNOWN at 60 s (655,360 conflicts).
Glucose-style LBD restarts, LBD-based clause deletion and forcing the
maximum-level watched literal (`--restart glucose`, `--reduce lbd`,
`--watch-max 1`) were each measured worse on these exact-cover
instances — e.g. the pair did not finish in 60 s under Glucose
restarts — so they are kept only as ablation options; the defaults are
Luby restarts, activity-based deletion, minimization on, cap 30,000.
None of the timeouts proves anything; a production solver (CaDiCaL on
the pairwise DIMACS) remains the next step for six/all105/any105.

### CaDiCaL benchmark (2026-12-21, later run)

CaDiCaL 3.1.1 was built from source in the working VM (no binary or
PySAT distribution was available) and run on the pairwise DIMACS.
Default configuration: the witness pair table is SAT in 26.3 s (model
rechecked from the definitions), but the known-UNSAT six-pair case and
both DLX-timeout triples `(69,1933,3054)` and `(103,945,2140)` are
UNKNOWN at 180 s. Bounded variable elimination hurts badly on this
exact-one structure: on the pair, `--sat` takes 17.6 s, `--unsat`
69.0 s, `--elim=false` 3.7 s and `--elim=false --sweep=false
--factor=false` 3.3 s (still slower than the local minimized CDCL at
0.79 s and DLX at 0.11 s). With that plain configuration, six, both
triples and fixed-witness all-105 are all UNKNOWN at 300 s (four
parallel jobs on four cores). Timeouts prove nothing; in particular
the six-pair UNSAT still rests on the earlier exhaustive enumeration,
not on SAT. Conclusion: a production solver does not rescue the plain
pairwise encoding. The next step is a structurally stronger encoding
or search (redundant implied constraints, column/row branching in the
exact-cover style, or decomposition), calibrated on the same cases,
before any any-starter run; running any-105 with this encoding and
solver setup is not justified by the calibration data.

### Vertex-degree constraints and group branching (2026-12-21, later runs)

Two of the three strengthenings suggested above were then calibrated
and both measured worse; this is benchmark evidence, not a proof
about factorizations.

*Redundant vertex-degree constraints.* In any table `L_ij` the number
of triples through a vertex is forced by counting incident covered
edges: 8 triples through vertex 0 and 7 through each nonzero vertex
(the two matchings cover 2 of the 16 edges at a nonzero vertex and
none at 0; `8 + 16·7 = 120 = 3·40`, so the at-most bounds plus the
total force equality). This was checked from the definitions on all
105 tables of `individual.json`, and the candidate counts are uniform
(104 candidate triples contain 0, 79 contain each nonzero vertex, for
every pair). Encoding the bounds with Sinz at-most-k counters
(validated exhaustively for `n ≤ 7`) inflates one pair from
456 variables / 9,683 clauses to 10,016 / 30,034, and the six-pair
case to 60,096 / 185,708. CaDiCaL in the plain configuration above
then needs 41.9 s and 309,007 conflicts for the pair (against 3.3 s
without the extra constraints) and returns no verdict on six within
the limit. The Sinz encoding of these constraints is discarded; the
degree identities themselves remain available for a cheaper encoding
or for decomposition arguments.

*Group (column) branching in the local CDCL.* `sat_cdcl.cpp` accepts
`--groups sat_pair.groups` (written by `sat_pairwise.py` next to the
DIMACS): each decision picks an exact-one group with the fewest
unassigned variables (at least two), branches true on its
highest-activity variable, in the exact-cover style. This had measured
worse before learned-clause minimization (20.7 s on the pair); with
minimization it is far worse still: the pair takes 572,873 conflicts /
62.3 s against 13,559 conflicts / 0.86 s for the default VSIDS
branching reproduced in the same run, and both models were rechecked
from the definitions. Forcing the DLX column choice inside CDCL
destroys what VSIDS with phase saving and minimization had learned on
this structure, so this branching rule is discarded too.

Reproduction:

    python sat_pairwise.py pair
    g++ -O3 -std=c++17 -o sat_cdcl sat_cdcl.cpp
    ./sat_cdcl sat_pair.cnf --seconds 60 --phase 1 > pair.out
    ./sat_cdcl sat_pair.cnf --seconds 85 --phase 1 \
        --groups sat_pair.groups > pair_groups.out
    python sat_verify.py pair pair.out
    python sat_verify.py pair pair_groups.out

What remains of the three suggested strengthenings is decomposition:
enumerate the tables of a few pairs sharing one index (about 500
tables per pair for the witness, as in the six-pair exclusion above)
and combine disjoint choices, generalized from the witness to a
central starter with several neighbours, before any any-starter SAT
run. No timeout above proves anything, and the six-pair UNSAT still
rests on the exhaustive enumeration.

## Central starter with six neighbours: a second excluded tuple

The decomposition suggested above was run on 2026-12-21. Calibration:
with `enumerate.c` compiled `-march=native` (the VM CPU has AVX-512
BITALG), enumerating *all* tables of the witness pair `(0,1)` takes
45.8 s and 770,821,333 nodes and returns the known 452 tables, each
rechecked from the definitions, including the witness table `L_01`.
Full enumeration of one pair is therefore affordable; the earlier
cap-8 measurement was the scalar build.

`central_neighbors.py greedy0` then took the central starter `0` (in
the order generated by `starters.py`, the same starter as the witness
centre) with its first six greedy pairwise edge-disjoint neighbours,
starter indices `218, 472, 773, 1082, 1332, 1624` — a different
7-tuple from the witness neighbours `229, 470, 761, 1208, 1414, 1755`,
and no residue multiplier maps one tuple to the other. All tables of
the six pairs `(central, neighbour)` were enumerated exhaustively and
each table rechecked from the definitions:

| neighbour starter | tables | nodes |
|---:|---:|---:|
| 218 | 492 | 786,765,185 |
| 472 | 468 | 733,980,320 |
| 773 | 447 | 720,335,735 |
| 1082 | 474 | 795,219,700 |
| 1332 | 488 | 789,005,338 |
| 1624 | 493 | 750,482,888 |

Counting choices of one table per neighbour, pairwise disjoint in
triples (the `combine.py` mask recursion, neighbours added in order
of increasing family size `773, 472, 1082, 1332, 218, 1624`), gives
compatible partial choices `447, 15341, 32764, 3454, 14, 0`. An
independent recount by successive disjoint unions from the saved
table families reproduced every prefix count, and every saved table
was re-verified from the definitions. So this second central-plus-six
tuple also cannot coexist in an order-17 starter factorization: the
exclusion is not special to the witness tuple. This is verified
computationally for this one tuple (exhaustiveness rests on the
`enumerate.c` argument above); it does not prove that every
central-plus-six tuple is incompatible, and nothing here rules out
order-17 actions in general. The near-identical prefix profile to the
witness (`452, 15367, 33686, 3901, 18, 0`) motivates sampling more
tuples — about 3.2 minutes of wall time per tuple with four parallel
enumerations on this VM — before attempting any counting proof that
six neighbours always fail.

Reproduction:

    cc -O3 -march=native enumerate.c -o enumerate_native
    python central_neighbors.py greedy0

A third tuple was sampled the same day with a fixed pseudo-random seed:
`central_neighbors.py seed835` shuffles the starter indices with
`random.Random(835)` and greedily takes pairwise edge-disjoint starters,
giving central starter `1121` with neighbours
`2283, 926, 3592, 2877, 1341, 3176` (no residue multiplier maps this
tuple to the greedy0 tuple). Exhaustive enumeration of the six pairs
gave table counts `491, 531, 433, 487, 447, 464` (742–798 million
nodes each), every table rechecked from the definitions. Compatible
partial choices, neighbours added in order of increasing family size
(`3592, 1341, 3176, 2877, 2283, 926`), are
`433, 14151, 29253, 3186, 9, 0`: this tuple is excluded too. An
independent recount with 680-bit masks over the saved families
reproduced 0 compatible choices for all six neighbours; each
five-neighbour subset admits 8–20 compatible choices, and the minimum
intersection between such a five-table union and any table of the
remaining neighbour ranges over 2–7 triples (a single choice attains
2; all others are at least 3), so the 5-to-6 collapse is again
symmetric. Three sampled central-plus-six tuples (witness, greedy0,
seed835) now all fail with near-identical prefix profiles. This is
verified computationally for these tuples; it still does not prove
that every central-plus-six tuple is incompatible.

Reproduction:

    cc -O3 -march=native enumerate.c -o enumerate_native
    python central_neighbors.py seed835
