#!/usr/bin/env python3
"""Exact verification of the 662 seven-block local certificates (Erdos #835, k=16).

Single claim
------------
In the seven-block family studied in the repository (blocks are 16-subsets
of a 32-set; A and B are adjacent blocks, C is a neighbour of A of one of
the three types below, and the remaining four blocks are distinct
neighbours ("leaves") of B), stabilizer reduction gives 1094 orbits.
432 of them fit in a 17-block star.  For each of the other 662 orbits,
the accompanying data file contains an exact rational probability law
over the 877 set partitions of the seven labels (the equality pattern of
seven colours) whose marginal on every 4-label face equals the prescribed
four-block local law exactly: 35 faces x 15 partition masses = 525 exact
equations per case, 662/662 cases.

This is a local-feasibility statement only.  It does not give a joint law
on more blocks, does not prove simultaneous realizability, and does not
resolve Erdos #835, which remains open.

Definitions (all re-derived here, standard library only)
--------------------------------------------------------
* Blocks are 16-subsets of a 32-set, written as 32-bit masks.  Two blocks
  are adjacent if they differ by one exchange.  Base A = {0,...,15},
  B = A with 0 exchanged for 16.  The three types for C are
  A with (0->17), (1->16) or (1->17) exchanged.  Leaves are neighbours
  of B other than A and C.  Orbit representatives under the stabilizer
  of (A, B, C) are enumerated exactly as in the repository enumerator
  ``moment_five_block_consistency.seven_block_configurations``; orbit
  sizes are summed and checked against the raw counts C(254,4),
  C(254,4), C(255,4).  A configuration is "in the 17-star" if some block
  (the centre: A itself or a neighbour of A) is at exchange-distance
  <= 1 from all seven blocks; the 257 candidate centres are checked.
* For a 4-label face, t is the membership type: t[mask] = number of the
  32 points lying in exactly the blocks indicated by mask.  The
  prescribed masses over the 15 partitions of the four labels are built
  in ``local_law`` from the all-equal masses f2 (pairs), f3 (triples)
  and f4 (quadruple), conditional on a fixed colour, following
  ``moment_five_block_consistency.local_law`` in the repository:
    - f2 for a pair at exchange distance d is
      (1 + 16*(-1)^d / C(16,d)) / 17;
    - f3 = 17 * N3(t3) / orbit(t3), where N3 is the exact three-block
      monochromatic count of THREE_BLOCKS.md, computed here from its
      closed formula (Cayley hyperdeterminant polynomial, as in the
      repository's three.py/quad.py);
    - f4 = 17 * N4(t) / orbit(t), where N4 is the four-block count of
      the repository's FOUR_BLOCKS.md certificate.  Only the canonical
      face types that actually occur in these 662 cases are needed;
      their f4 values are tabulated in F4_TABLE below (extracted from
      that certificate; f4 = 0 whenever two blocks of the face are
      adjacent).  This table is the one input not re-derived in this
      script; everything else is.
  The remaining partition masses are then forced by the f2/f3/f4
  marginals together with the repository's explicit choice of the
  three matching masses (the greedy z-allocation in ``local_law``,
  copied from the repository construction); the script checks that the
  resulting 15 masses are nonnegative, sum to 1, and reproduce all
  f2/f3/f4 marginals.
* A certificate is a sparse list [column, "p/q"] over the 877 partitions
  of seven labels (column order: ``set_partitions(range(7))`` below,
  the repository's order).  Verification is exact substitution with
  fractions.Fraction: nonnegative entries, total mass 1, and for every
  face the aggregated masses equal the prescribed 15 masses exactly.

Data file: certificates_seven_blocks.jsonl, byte-identical copy of the
repository run file audit_20261222_1517_seven.jsonl (PR #7),
SHA-256 fb8407e9148b31a34fecbcf4e804b4a3704631ce643a758fe59ae4188748ec1f.
The script checks this hash before verifying.

Sensitivity control: after the 662 cases pass, two entries of one
certificate are shifted by +-1/1000000 (normalization preserved) and
the same checker must reject it on a face equation.

Run:  python3 verify_seven_blocks.py
"""
import hashlib
import itertools
import json
import os
import sys
import time
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, permutations
from math import comb, factorial, prod

K = 16
Q = K + 1
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "certificates_seven_blocks.jsonl")
DATA_SHA256 = "fb8407e9148b31a34fecbcf4e804b4a3704631ce643a758fe59ae4188748ec1f"

# f4 = 17*N4(t)/orbit(t) for the canonical (permutation/complement)
# membership types t occurring as 4-faces of the 662 cases.
# Source: four-block certificate of FOUR_BLOCKS.md in the repository
# (values extracted 2026-12-24 by evaluating four_count on each type).
F4_TABLE = {
    (0,0,0,1,0,1,1,13,13,1,1,0,1,0,0,0): "0",  # occurs 1632 times
    (0,0,0,1,0,1,1,13,14,0,0,1,1,0,0,0): "0",  # occurs 5228 times
    (0,0,0,1,0,1,1,13,15,0,0,0,0,0,0,1): "0",  # occurs 416 times
    (0,0,0,1,0,1,2,12,12,2,1,0,1,0,0,0): "0",  # occurs 229 times
    (0,0,0,1,0,1,2,12,13,1,0,1,1,0,0,0): "0",  # occurs 1532 times
    (0,0,0,1,0,1,2,12,13,2,0,0,0,0,1,0): "0",  # occurs 360 times
    (0,0,0,1,0,1,2,12,14,0,0,1,0,1,0,0): "0",  # occurs 578 times
    (0,0,0,1,0,1,2,12,14,1,0,0,0,0,0,1): "0",  # occurs 606 times
    (0,0,0,1,0,1,3,11,13,2,0,0,0,0,0,1): "0",  # occurs 34 times
    (0,0,0,1,0,1,13,1,1,13,1,0,1,0,0,0): "0",  # occurs 192 times
    (0,0,0,1,0,1,13,1,2,12,0,1,1,0,0,0): "0",  # occurs 72 times
    (0,0,0,1,0,1,13,1,2,13,0,0,0,0,1,0): "0",  # occurs 762 times
    (0,0,0,1,0,1,14,0,0,14,1,0,1,0,0,0): "0",  # occurs 199 times
    (0,0,0,1,0,1,14,0,1,13,0,1,1,0,0,0): "0",  # occurs 1774 times
    (0,0,0,1,0,1,14,0,1,14,0,0,0,0,1,0): "0",  # occurs 1685 times
    (0,0,0,1,0,1,14,0,2,13,0,0,0,0,0,1): "0",  # occurs 248 times
    (0,0,0,1,0,2,2,11,13,1,1,0,0,0,0,1): "0",  # occurs 88 times
    (0,0,0,1,0,2,2,11,14,0,0,1,0,0,0,1): "0",  # occurs 60 times
    (0,0,0,1,0,2,13,0,1,13,1,0,0,0,1,0): "0",  # occurs 302 times
    (0,0,0,1,0,2,13,0,2,12,0,1,0,0,1,0): "0",  # occurs 72 times
    (0,0,0,1,1,0,1,13,13,1,0,1,1,0,0,0): "0",  # occurs 1616 times
    (0,0,0,1,1,0,1,13,13,1,1,0,0,1,0,0): "0",  # occurs 1463 times
    (0,0,0,1,1,0,2,12,12,2,1,0,0,1,0,0): "0",  # occurs 28 times
    (0,0,0,1,1,1,1,12,12,1,1,1,1,0,0,0): "0",  # occurs 283 times
    (0,0,0,1,1,1,1,12,12,1,2,0,0,1,0,0): "0",  # occurs 104 times
    (0,0,0,1,1,1,1,12,13,0,0,2,1,0,0,0): "0",  # occurs 390 times
    (0,0,0,1,1,1,1,12,13,0,1,1,0,1,0,0): "0",  # occurs 708 times
    (0,0,0,1,1,1,1,12,13,1,1,0,0,0,0,1): "0",  # occurs 924 times
    (0,0,0,1,1,1,1,12,14,0,0,1,0,0,0,1): "0",  # occurs 418 times
    (0,0,0,1,1,1,2,11,12,2,1,0,0,0,0,1): "0",  # occurs 60 times
    (0,0,0,1,1,1,2,11,13,1,0,1,0,0,0,1): "0",  # occurs 80 times
    (0,0,0,1,1,1,13,0,1,13,1,0,0,0,0,1): "0",  # occurs 216 times
    (0,0,0,1,1,1,13,0,2,12,0,1,0,0,0,1): "0",  # occurs 38 times
    (0,0,0,1,2,0,0,13,13,1,1,0,0,0,0,1): "0",  # occurs 212 times
    (0,0,0,1,2,0,1,12,12,2,1,0,0,0,0,1): "0",  # occurs 80 times
    (0,0,0,2,1,1,1,11,12,1,1,0,1,0,0,1): "11/35490",  # occurs 92 times
    (0,0,0,2,1,1,1,11,13,0,1,0,0,1,0,1): "1/2730",  # occurs 50 times
    (0,0,1,1,1,1,0,12,12,1,1,0,1,0,0,1): "2/5915",  # occurs 104 times
    (0,0,1,1,1,1,0,12,13,1,0,0,0,0,1,1): "1/2730",  # occurs 76 times
    (0,1,1,0,1,0,11,2,2,11,0,1,0,1,1,0): "11/42588",  # occurs 20 times
    (0,1,1,0,1,0,12,1,1,12,0,1,0,1,1,0): "1/2730",  # occurs 139 times
}


# ---------------------------------------------------------------- partitions
def set_partitions(items):
    """Yield each set partition once as a tuple of integer bitmasks."""
    if not items:
        yield ()
        return
    first = items[0]
    for tail in set_partitions(items[1:]):
        yield (1 << first,) + tail
        for i, block in enumerate(tail):
            yield tail[:i] + (block | (1 << first),) + tail[i + 1:]


def restrict_partition(partition, face):
    out = []
    for block in partition:
        restricted = sum(1 << new for new, old in enumerate(face)
                         if block & (1 << old))
        if restricted:
            out.append(restricted)
    return tuple(sorted(out))


def membership_type(blocks):
    t = [0] * 16
    for point in range(32):
        pattern = sum(((block >> point) & 1) << slot
                      for slot, block in enumerate(blocks))
        t[pattern] += 1
    return tuple(t)


def orbit(t):
    return factorial(2 * K) // prod(factorial(x) for x in t)


def project(t, slots):
    out = [0] * (1 << len(slots))
    for mask, count in enumerate(t):
        small = sum(((mask >> old) & 1) << new
                    for new, old in enumerate(slots))
        out[small] += count
    return tuple(out)


# ------------------------------------------------- three-block count (exact)
def _det_terms():
    pairs = [(i, 7 - i) for i in range(4)]

    def mon(*t):
        return tuple(t.count(i) for i in range(8))

    a = {mon(*(p + p)): 1 for p in pairs}
    a.update({mon(*(p + q)): -2 for p, q in combinations(pairs, 2)})
    a[mon(0, 3, 5, 6)] = a[mon(1, 2, 4, 7)] = 4
    return a


def _hyperdeterminant_poly():
    poly = {(0,) * 8: 1}
    terms = _det_terms()
    for _ in range(K // 2):
        new = defaultdict(int)
        for t, x in poly.items():
            for u, y in terms.items():
                new[tuple(a + b for a, b in zip(t, u))] += x * y
        poly = new
    return poly


POLY = _hyperdeterminant_poly()
_triple_cache = {}


def triple_count(t):
    """Exact monochromatic three-block count N3(t) (THREE_BLOCKS.md)."""
    if t in _triple_cache:
        return _triple_cache[t]
    n = orbit(t)
    kernels = []
    for i, j in [(1, 2), (1, 4), (2, 4)]:
        d = sum(t[r] for r in range(8) if r & i and not r & j)
        kernels.append(F((-1) ** d, comb(K, d)))
    h = F(POLY.get(t, 0) * comb(2 * K, K), n)
    val = n * (1 + K * sum(kernels) + K * (K - 1) * h) / Q ** 3
    if val.denominator != 1:
        raise ValueError(f"triple count not integral for {t}")
    _triple_cache[t] = int(val)
    return int(val)


# ------------------------------------------------------------ four-face law
_CANON_MAPS = []
for _perm in permutations(range(4)):
    for _flip in range(16):
        _mp = []
        for _mask in range(16):
            _nm = 0
            for _new in range(4):
                if (_mask >> _perm[_new]) & 1:
                    _nm |= 1 << _new
            _mp.append(_nm ^ _flip)
        _CANON_MAPS.append(_mp)


def canonical_type(t):
    best = None
    for mp in _CANON_MAPS:
        u = [0] * 16
        for mask, c in enumerate(t):
            u[mp[mask]] = c
        u = tuple(u)
        if best is None or u < best:
            best = u
    return best


_law_cache = {}


def local_law(t):
    """Prescribed 15 partition masses for a 4-face of membership type t.

    Construction copied from the repository's
    moment_five_block_consistency.local_law (see module docstring).
    """
    if t in _law_cache:
        return _law_cache[t]
    labels = (0, 1, 2, 3)
    f2 = {}
    for pair in combinations(labels, 2):
        d = sum(n for mask, n in enumerate(t)
                if (mask >> pair[0]) & 1 and not ((mask >> pair[1]) & 1))
        f2[pair] = F(1 + K * F((-1) ** d, comb(K, d)), Q)
    f3 = {triple: Q * F(triple_count(project(t, triple)),
                        orbit(project(t, triple)))
          for triple in combinations(labels, 3)}
    ct = canonical_type(t)
    if ct not in F4_TABLE:
        raise KeyError(f"face type not in F4_TABLE: {ct}")
    f4 = F(F4_TABLE[ct])

    matchings = []
    for a, b in combinations(labels, 2):
        rest = tuple(x for x in labels if x not in (a, b))
        pairs = frozenset((frozenset((a, b)), frozenset(rest)))
        if pairs not in matchings:
            matchings.append(pairs)
    upper = []
    for matching in matchings:
        bounds = []
        for pair_set in matching:
            pair = tuple(sorted(pair_set))
            i, j = pair
            terms = [f3[tuple(sorted((i, j, x)))]
                     for x in labels if x not in pair_set]
            bounds.append(f2[pair] - sum(terms) + 2 * f4)
        upper.append(min(bounds))
    target = max(3 * f4,
                 sum(f2.values()) - 2 * sum(f3.values()) + 6 * f4 - 1)
    z_values = [f4] * 3
    remaining = target - sum(z_values)
    for i, bound in enumerate(upper):
        increase = min(remaining, bound - f4)
        z_values[i] += increase
        remaining -= increase
    if remaining != 0:
        raise ValueError(f"matching allocation failed for {t}")
    z = dict(zip(matchings, z_values))

    masses = {}
    masses[(15,)] = f4
    for singleton in labels:
        triple = tuple(x for x in labels if x != singleton)
        masses[tuple(sorted((sum(1 << x for x in triple),
                             1 << singleton)))] = f3[triple] - f4
    for matching in matchings:
        blocks = tuple(sorted(sum(1 << x for x in block)
                               for block in matching))
        masses[blocks] = z[matching] - f4
    for pair in combinations(labels, 2):
        pair_mask = sum(1 << x for x in pair)
        matching = next(m for m in matchings if frozenset(pair) in m)
        other = tuple(x for x in labels if x not in pair)
        masses[tuple(sorted((pair_mask, 1 << other[0],
                             1 << other[1])))] = (
            f2[pair] - f3[tuple(sorted((*pair, other[0])))]
            - f3[tuple(sorted((*pair, other[1])))] + 2 * f4 - z[matching])
    masses[(1, 2, 4, 8)] = 1 - sum(masses.values())
    if len(masses) != 15 or min(masses.values()) < 0 \
            or sum(masses.values()) != 1:
        raise ValueError(f"local law not a probability law for {t}")
    for subset, expected in [*f2.items(), *f3.items(),
                             ((0, 1, 2, 3), f4)]:
        mask = sum(1 << x for x in subset)
        actual = sum(mass for partition, mass in masses.items()
                     if any(block & mask == mask for block in partition))
        if actual != expected:
            raise ValueError(f"local law marginal mismatch for {t} {subset}")
    _law_cache[t] = masses
    return masses


# ------------------------------------------------------- orbit enumeration
def seven_block_configurations(base):
    """Orbit representatives; repository enumerator, stdlib transcription."""
    centre = base ^ (1 << 0) ^ (1 << 16)
    family_specs = ((0, 17, 28, 254, 194), (1, 16, 28, 254, 194),
                    (1, 17, 35, 255, 706))
    family_counts = []
    for family, (removed, added, reduced_edges, full_edges,
                 expected_orbits) in enumerate(family_specs, 1):
        third = base ^ (1 << removed) ^ (1 << added)
        fixed_left = {16} | ({removed} if removed in range(1, 16) else set())
        fixed_right = {0} | ({added} if added in range(17, 32) else set())
        free_left = [x for x in range(1, 16) if x not in fixed_left][:4]
        free_right = [x for x in range(17, 32) if x not in fixed_right][:4]
        left = sorted(fixed_left | set(free_left))
        right = sorted(fixed_right | set(free_right))
        edges = [(a, b) for a in left for b in right
                 if centre ^ (1 << a) ^ (1 << b) not in (base, third)]

        def orbit_key(four_edges, fixed_left=fixed_left,
                      fixed_right=fixed_right):
            encodings = []
            for order in permutations(four_edges):
                left_labels, right_labels, encoded = {}, {}, []
                for a, b in order:
                    lvalue = (('fixed', a) if a in fixed_left else
                              ('free', left_labels.setdefault(
                                  a, len(left_labels))))
                    rvalue = (('fixed', b) if b in fixed_right else
                              ('free', right_labels.setdefault(
                                  b, len(right_labels))))
                    encoded.append((lvalue, rvalue))
                encodings.append(tuple(encoded))
            return min(encodings)

        representatives = {}
        for four_edges in combinations(edges, 4):
            representatives.setdefault(orbit_key(four_edges), four_edges)

        def full_orbit_size(four_edges, fixed_left=fixed_left,
                            fixed_right=fixed_right,
                            removed=removed, added=added):
            used_left = sorted({a for a, _ in four_edges
                                if a not in fixed_left})
            used_right = sorted({b for _, b in four_edges
                                 if b not in fixed_right})
            base_set = set(four_edges)
            automorphisms = 0
            for lp in permutations(used_left):
                left_map = dict(zip(used_left, lp))
                for rp in permutations(used_right):
                    right_map = dict(zip(used_right, rp))
                    moved = {(left_map.get(a, a), right_map.get(b, b))
                             for a, b in four_edges}
                    automorphisms += moved == base_set
            left_capacity = 15 - int(removed in range(1, 16))
            right_capacity = 15 - int(added in range(17, 32))
            left_injections = factorial(left_capacity) // factorial(
                left_capacity - len(used_left))
            right_injections = factorial(right_capacity) // factorial(
                right_capacity - len(used_right))
            return left_injections * right_injections // automorphisms

        if len(edges) != reduced_edges \
                or len(representatives) != expected_orbits:
            raise ValueError("orbit enumeration count mismatch")
        if sum(full_orbit_size(rep)
               for rep in representatives.values()) != comb(full_edges, 4):
            raise ValueError("orbit sizes do not sum to the raw count")
        family_counts.append((len(edges), len(representatives)))
        for four_edges in representatives.values():
            leaves = [centre ^ (1 << a) ^ (1 << b) for a, b in four_edges]
            yield family, four_edges, [base, centre, third, *leaves]
    if family_counts != [(28, 194), (28, 194), (35, 706)]:
        raise ValueError("family counts mismatch")


# ------------------------------------------------------------------ checker
COLUMNS = list(set_partitions(range(7)))
FACES = list(combinations(range(7), 4))
# RESTRICTION[face_index][column] = restricted partition of the face
RESTRICTION = [[restrict_partition(partition, face) for partition in COLUMNS]
               for face in FACES]


def check_certificate(blocks, certificate):
    """Exact substitution.  Returns (ok, reason)."""
    entries = {}
    for j, value in certificate:
        if not (0 <= j < len(COLUMNS)) or j in entries:
            return False, f"bad or duplicate column {j}"
        entries[j] = F(value)
    if any(x < 0 for x in entries.values()):
        return False, "negative entry"
    if sum(entries.values()) != 1:
        return False, "entries do not sum to 1"
    for fi, face in enumerate(FACES):
        law = local_law(membership_type([blocks[i] for i in face]))
        actual = defaultdict(F)
        for j, x in entries.items():
            if x:
                actual[RESTRICTION[fi][j]] += x
        for partition, target in law.items():
            if actual.get(partition, F(0)) != target:
                return False, (f"face {face} partition {partition}: "
                               f"{actual.get(partition, F(0))} != {target}")
        if set(actual) - set(law):
            return False, f"face {face}: unexpected partition"
    return True, ""


def main():
    start = time.time()
    if len(COLUMNS) != 877 or len(FACES) != 35:
        print("FAIL: column/face count")
        return 1

    digest = hashlib.sha256()
    with open(DATA, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            digest.update(chunk)
    print(f"data_sha256={digest.hexdigest()}")
    if digest.hexdigest() != DATA_SHA256:
        print("FAIL: data file hash mismatch")
        return 1

    base = sum(1 << point for point in range(16))
    centres = [base] + [base ^ (1 << a) ^ (1 << b)
                        for a in range(16) for b in range(16, 32)]
    cases, orbit_count, star_count = [], 0, 0
    for family, four_edges, blocks in seven_block_configurations(base):
        orbit_count += 1
        contained = any(
            all((c ^ block).bit_count() // 2 <= 1 for block in blocks)
            for c in centres)
        if contained:
            star_count += 1
        else:
            cases.append((family, [list(e) for e in four_edges], blocks))
    print(f"orbits={orbit_count} contained_in_17_star={star_count} "
          f"outside_star={len(cases)}")
    if (orbit_count, star_count, len(cases)) != (1094, 432, 662):
        print("FAIL: orbit counts")
        return 1

    records = {}
    with open(DATA) as fh:
        for line in fh:
            if line.strip():
                record = json.loads(line)
                if record["index"] in records:
                    print("FAIL: duplicate index")
                    return 1
                records[record["index"]] = record
    if sorted(records) != list(range(662)):
        print("FAIL: indices are not exactly 0..661")
        return 1

    supports, max_denominator, passed = [], 0, 0
    for index, (family, four_edges, blocks) in enumerate(cases):
        record = records[index]
        if record["family"] != family or record["four_edges"] != four_edges:
            print(f"FAIL: case {index} does not match re-enumeration")
            return 1
        if record["status"] != "FEASIBLE_EXACT":
            print(f"FAIL: case {index} status {record['status']}")
            return 1
        ok, reason = check_certificate(blocks, record["certificate"])
        if not ok:
            print(f"FAIL: case {index}: {reason}")
            return 1
        support = sum(1 for _, v in record["certificate"] if F(v) > 0)
        if support != record["support"]:
            print(f"FAIL: case {index} support mismatch")
            return 1
        supports.append(support)
        max_denominator = max(
            max_denominator,
            max(F(v).denominator for _, v in record["certificate"]))
        passed += 1

    print(f"certificates_verified_exactly={passed}/662")
    print(f"equations_checked={passed * 35 * 15} "
          f"(662 cases x 35 faces x 15 masses) plus normalization")
    print(f"support_range=[{min(supports)}, {max(supports)}] "
          f"max_denominator={max_denominator}")
    print(f"distinct_face_types={len(_law_cache)} "
          f"f4_table_entries={len(F4_TABLE)}")

    # Sensitivity control: a perturbed certificate must be rejected.
    # Two entries are shifted by +-1/1000000 so normalization still
    # holds and rejection must come from a face equation.
    record = records[0]
    perturbed = [list(entry) for entry in record["certificate"]]
    perturbed[0][1] = str(F(perturbed[0][1]) + F(1, 1000000))
    perturbed[1][1] = str(F(perturbed[1][1]) - F(1, 1000000))
    ok, reason = check_certificate(cases[0][2], perturbed)
    print(f"sensitivity_control={'PASS' if not ok else 'FAIL'} "
          f"(perturbed certificate rejected: {reason})")
    if ok:
        print("FAIL: perturbed certificate was accepted")
        return 1

    print(f"runtime_seconds={time.time() - start:.1f}")
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
