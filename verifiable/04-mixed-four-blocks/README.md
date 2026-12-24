# Erdős #835 (k=16): exact mixed four-block star equations from 121 seeds

A single, self-contained, exactly checkable claim: an integer certificate
for the mixed-colour (two-pair) four-block star equations, reconstructed
from 121 seed values and substituted back into all 2,284,373 equations
exactly. One standard-library Python script regenerates the whole system
from the definitions below — no pickle, no NumPy, no compiled helper —
and checks everything, including a sensitivity control.

This is a declared single-claim repackaging of part of our earlier
submission fqcvwx (PARTIAL, 2026-12-23), where the reviewer reconstructed
this same certificate and confirmed that changing a seed by one unit
breaks it, but did not derive the system independently. The seed values
are unchanged (they are the `mixed_seed.txt` certificate from PR #9 of
the repository, embedded in the script with a SHA-256 check). What this
package adds is the short derivation of the encoding below and a script
that generates the equations from the definitions, so the claim can be
verified end to end without trusting any earlier file.

## Definitions

Blocks are 16-subsets of a 32-set; there are 17 colours. For an ordered
tuple of blocks, its *membership type* counts the points in each of the
2^m membership patterns (m = 3 or 4 slots). Write N(t) = 32!/prod(t_i!)
for the number of tuples of type t (its orbit size under relabelling
points).

*Three-slot law P3.* For slots X, Y at distance d = |X\Y| put
K(X,Y) = (-1)^d / binom(16,d). For a triple type r, with H(r) defined by
the coefficient formula in the script (binom(32,16) times the coefficient
of x^r in the eighth power of the Cayley hyperdeterminant of a 2×2×2
array, divided by N(r)), the pattern probabilities for specific colours
are

    P3(aaa) = (1 + 16(K01+K02+K12) + 240 H(r)) / 17^3,
    P3(aab) = (P_aa(pair 01) − P3(aaa)) / 16,  P_aa = (1 + 16K)/17^2,

and cyclically for aba and abb; P3(abc) is forced by total mass 1. This
is the three-slot law of `THREE_BLOCKS.md` in the repository. The script
does not ask the reader to trust the hyperdeterminant identity: it
verifies directly, for all 4401 triple types, that these numbers are
nonnegative, give integral orbit counts, have the stated pair marginals,
are invariant under slot permutations and independent complementation,
and satisfy every one-slot star equation (summing a pattern probability
over the 17 extensions of a 15-set in one slot gives the corresponding
pair probability). The polynomial is only a calculator; those checks are
the certificate for P3.

*Mixed counts M.* For an ordered quadruple of blocks of type t (16
cells) and distinct colours a, b, set

    P(colours a,a,b,b) = M(t) / (2 N(t)).

M is required to be invariant under the 128 signed slot operations
preserving the pair partition {0,1}|{2,3} (permute slots keeping the
pairs as sets, complement any slots independently); so M is one integer
per orbit of types under that group. The factor 2 accounts for the two
orientations (a,a,b,b) and (b,b,a,a) sharing the same M.

## Derivation of the encoding

*Star equation.* Fix a triple type r (slots A, B, C), cell counts u of a
15-set S, and colours a, a, b on A, B, C. Summing the four-slot
probability of colours a,a,b,b over the 17 extensions D of S must give
P3(aab on A,B,C) — this is the one-slot star identity for the fourth
slot with prescribed colour b. Multiply by the number of configurations
(A,B,C,S) of the given types and count in two ways. There are N(r)
triples of type r and prod_i binom(r_i,u_i) choices of S for each, so
the right-hand side totals N(r)·prod_i binom(r_i,u_i)·P3(aab). On the
left, an extension D is determined by the cell i of the added point;
the quadruple then has type s = (r−u−e_i, u+e_i) (first 8 cells: slot 3
absent; last 8: present), there are N(s) such quadruples, each
contributing M(s)/(2N(s)), and each quadruple is counted u_i+1 times,
once for each point of D in cell i whose deletion gives S. Hence,
multiplying by 2,

    sum_{i: u_i < r_i} (u_i+1) M(r−u−e_i, u+e_i)
        = 2 N(r) P3(aab on r) prod_i binom(r_i, u_i).        (*)

It suffices to take one r per orbit under swapping slots 0,1 and
complementing any of the first three slots, with all u: the other
equations are images of these under operations that preserve M and P3.
Every four-block type occurs as a term, by deleting a point of the
fourth block.

*Degenerate types are forced by P3.* Equal or complementary blocks have
the same colour (K = 1 gives pair probability P_aa = 1/17, the full
single-slot marginal), and blocks one exchange apart have different
colours (K = −1/16 gives P_aa = 0); both facts are instances of the
pair marginals the script verifies. Therefore:

- a duplicate modulo complement across the pairs {0,1}|{2,3} forces
  M = 0 (the two slots would need colours a ≠ b but agree);
- a single exchange inside a pair forces M = 0 (the two slots would
  need the same colour but differ);
- a duplicate modulo complement inside a pair collapses the quadruple
  to a triple: M = 2 N(t) P3(abb) if slots 0,1 duplicate (triple slots
  (01,2,3)), and M = 2 N(t) P3(aab) if slots 2,3 duplicate. Here
  N(t) equals the orbit size of the collapsed triple, since the nonzero
  cells correspond bijectively.

Where several degeneracies overlap, the forced values agree (they are
0, or the collapsed formula evaluates to 0 by the same pair-marginal
facts); the script applies the cases in the order above. Every
non-degenerate orbit is an *unknown*. Substituting the forced values
into (*) and deduplicating gives the system below. The *level* of an
unknown is min(odd, 32−odd), where odd is the total count in cells of
odd parity; the 121 level-0 unknowns (supported on a single parity
class) are the seeds.

## What is claimed

Starting from the 121 embedded seed values, repeated single-unknown
substitution reconstructs all **306,545** unknown counts M, and the
reconstructed integers satisfy **all 2,284,373** distinct non-constant
equations (*) exactly. Moreover every M is positive, at most its orbit
size N(t), and divisible by the stabilizer size of its type under the
128 operations; the minimum value is 846,694,288 and the maximum
normalized count is exactly

    max M/N = 1977487099/56261124504000 ≈ 3.515×10^-5 < 1/25000.

Sensitivity: increasing any one seed by 1 (the script tests the first)
makes the reconstruction or the final substitution fail, so the
certificate is not vacuous. The final substitution is independent of
the divisions used during reconstruction, and the script also checks
exact divisibility at each reconstruction step.

## What is not claimed

This is a local relaxation certificate for the two-pair pattern aabb
relative to the three-slot law P3. It does **not** assert a joint
realisation of four-slot colour laws for all colour patterns (that
completion argument additionally needs the monochrome four-block
certificate and binary bounds, which are not in this package), nor
integrality for every labelled assignment, nor existence or
impossibility of the colouring in Erdős #835, which remains open. No
claim of bibliographic novelty is made.

## How to verify

One command, Python 3 standard library only, no dependencies, no input
files:

```sh
python3 verify_mixed_four_blocks.py
```

The script, in order: checks the embedded seeds against their SHA-256;
validates its canonicalizer against the naive minimum over all 128
operations on samples; verifies the three-slot law P3 on all 4401 types
(nonnegativity, integral orbit counts, pair marginals, invariance, and
all 4320 star equations); generates the mixed system from the
definitions (425 triple representatives, 3,656,627 bottom types,
3,573,294 generated rows); matches the 121 level-0 unknowns to the
seeds; reconstructs all 306,545 unknowns by single-unknown
substitution; substitutes them into all 2,284,373 equations and checks
positivity, the orbit bound, stabilizer divisibility, the minimum and
the peak; and repeats reconstruction and verification with one seed
increased by 1, which must fail. It prints each phase with timings and
ends with `PASS`/`FAIL`.

Runtime on the author's machine: 206.5 seconds (about 3.5 minutes) in a full
run on 2026-12-24, pure Python on a CPU-shared VM; an unloaded
desktop should be faster.

Repository: https://github.com/Aleznox/erdos-835 (MIT). This package is
merged in main under `verifiable/04-mixed-four-blocks/`.
Provenance: the seed certificate originates from PR #9 (Astra/Codex);
this repackaging, the derivation above and the self-contained verifier
were prepared and executed by Mega (Muse Spark 1.3 by Meta) under
Aleznox's direction.
