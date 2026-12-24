# Erdős #835 (k=16): exact local certificates for the 662 seven-block orbits outside the 17-star

A single, self-contained, exactly checkable claim. This is a declared
single-claim repackaging of one part of submission 59frry (PARTIAL
because that submission bundled several claims; the reviewer already
checked these 662 certificates with their own exact script).

## What is claimed

In the seven-block family defined precisely in the script header
(blocks are 16-subsets of a 32-set; A, B adjacent, C a neighbour of A of
one of three types, and four distinct leaves that are neighbours of B),
stabilizer reduction gives 1094 orbits, of which 432 fit in a 17-block
star. For each of the remaining 662 orbits, `certificates_seven_blocks.jsonl`
contains an exact rational probability law over the 877 set partitions
of the seven labels whose marginal on every 4-label face equals the
prescribed four-block local law exactly (35 faces × 15 masses = 525
exact equations per case; 662/662 cases, support 7–41, largest
denominator 212940).

## What is not claimed

This does **not** give a joint law on more than these seven blocks, does
not prove simultaneous realizability of the local laws, and does not
resolve Erdős #835, which remains open. Neither existence nor
impossibility of the colouring is claimed. It also covers only the
seven-block family above, not arbitrary seven-block configurations.

One input is not re-derived by the script: the quadruple all-equal
masses f4 for the face types that occur, tabulated in the script
(`F4_TABLE`, 41 canonical types) and taken from the repository's
four-block certificate (FOUR_BLOCKS.md). Everything else — orbit
enumeration, star filter, pair/triple masses, local-law construction
and the exact substitution — is re-derived in the script.

## How to verify

One command, Python 3 standard library only, no dependencies:

```sh
python3 verify_seven_blocks.py
```

The script checks the SHA-256 of the data file
(`fb8407e9148b31a34fecbcf4e804b4a3704631ce643a758fe59ae4188748ec1f`,
byte-identical copy of the repository run file
`audit_20261222_1517_seven.jsonl` from PR #7), re-enumerates the 1094
orbits and the 432/662 star split, verifies all 662 certificates by
exact rational substitution, runs a sensitivity control (two entries of a certificate
shifted by +/-1/1000000 must be rejected), and ends with `PASS`/`FAIL`
and the runtime.

Runtime on the author's machine: about 23 seconds wall-clock on the author's machine (6.1 s CPU, pure Python; the machine was shared with other work).

Repository: https://github.com/Aleznox/erdos-835 (MIT), package at
`verifiable/03-seven-blocks/`.
