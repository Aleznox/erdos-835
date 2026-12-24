#!/usr/bin/env python3
"""Exact mixed four-block certificate for Erdos problem 835 (k=16).

Single self-contained script, Python 3 standard library only.  It does not
read any pickle or data file: the 121 seed counts are embedded below (with a
SHA-256 check) and everything else is regenerated from the definitions.

What is checked, in order
-------------------------
1. A three-slot colour law P3 for ordered triples of 16-subsets ("blocks")
   of a 32-set, with 17 colours, defined by the kernel formula in the
   README.  The script verifies directly, for every one of the 4401
   membership types, that the pattern probabilities are nonnegative, give
   integral orbit counts, have the stated pair marginals, are invariant
   under slot permutations and independent complementation, and satisfy
   every one-slot star (extension) equation.  The hyperdeterminant
   polynomial below is only a device to compute the numbers; the checks
   just listed are what certify them, so no identity about the polynomial
   has to be trusted.
2. The mixed four-block system.  For an ordered quadruple of blocks with
   membership type t (16 cells), M(t) is defined by
       P(colours a,a,b,b) = M(t) / (2 N(t)),   a != b,
   where N(t) = 32! / prod(t_i!) is the orbit size.  M is required to be
   invariant under the 128 signed slot operations preserving the pair
   partition {0,1}|{2,3}.  Degenerate types are forced by P3: a duplicate
   modulo complement across the two pairs, or a single exchange inside a
   pair, forces M = 0; a duplicate inside a pair reduces M to
   2 N(t) P3(pattern of the collapsed triple).  Every other orbit is an
   unknown.  For each orbit representative r of the first three slots
   (under swapping slots 0,1 and complementing any of the three) and each
   cell-count vector u of a 15-set, the star equation for the fourth slot
   with prescribed colour b, multiplied through by orbit sizes, is
       sum_{i: u_i < r_i} (u_i+1) M(r-u-e_i, u+e_i)
           = 2 N(r) P3(aab on r) prod_i binom(r_i, u_i).
   The script generates all these equations from the definitions,
   substitutes the degenerate values, and deduplicates.
3. Reconstruction: the 121 unknowns supported on a single parity class
   ("level 0") are seeded with the embedded values; every other unknown
   is then forced by repeated single-unknown substitution (exact division
   is checked at each step).  Finally every equation is substituted back
   exactly, and positivity, the orbit-size bound, stabilizer divisibility
   and the maximum of M/N are checked.
4. Sensitivity control: the whole reconstruction and verification is
   repeated with one seed increased by 1; it must fail.

Scope: this is a local relaxation certificate.  It does not assert a
joint realisation of the four-slot laws, integrality for every labelled
assignment, or a solution of Erdos #835.  See README.md.
"""

import hashlib
import random
import sys
import time
from collections import defaultdict, deque
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations
from math import comb, factorial, prod
from operator import itemgetter

K = 16          # block size; ground set has 2K = 32 points
Q = 17          # number of colours

EXPECTED_UNKNOWNS = 306545
EXPECTED_EQUATIONS = 2284373
EXPECTED_SEEDS = 121
EXPECTED_MIN = 846694288
EXPECTED_PEAK = Fraction(1977487099, 56261124504000)

FACT = [factorial(i) for i in range(33)]
COMB = [[comb(n, k) if k <= n else 0 for k in range(17)] for n in range(17)]
POW17 = [17 ** i for i in range(8)]


def orbit_size(t):
    """N(t) = 32! / prod(t_i!) for a membership type t."""
    return FACT[32] // prod(FACT[v] for v in t)


# --------------------------------------------------------------------------
# Embedded seed certificate: 121 lines "canonical-type-hex value", exactly
# the content of mixed_seed.txt in the repository (PR #9).  The hash check
# pins the embedded copy to that file.
# --------------------------------------------------------------------------

SEED_TEXT = """0000000e00010100000101000e000000 846694288
0000000d00010200000201000d000000 40931822864
0000000c00010300000301000c000000 773127366816
0000000b00010400000401000b000000 6980262245936
0000000a00010500000501000a000000 34707751891776
00000009000106000006010009000000 101864102994176
00000008000107000007010008000000 178216198411304
00000007000108000008010007000000 178275845504792
00000006000109000009010006000000 101923302059752
0000000500010a00000a010005000000 34655890204008
0000000400010b00000b010004000000 6997010122400
0000000300010c00000c010003000000 767841336560
0000000200010d00000d010002000000 42120650288
0000000c00020200000202000c000000 1714495487840
0000000b00020300000302000b000000 27404284669728
0000000a00020400000402000a000000 207292443428528
00000009000205000005020009000000 821217554702056
00000008000206000006020008000000 1814062425063696
00000007000207000007020007000000 2366974109015176
00000006000208000008020006000000 1816216336747112
00000005000209000009020005000000 820259752196864
0000000400020a00000a020004000000 207182972645992
0000000300020b00000b020003000000 27304392251472
0000000200020c00000c020002000000 1749755518080
0000000a00030300000303000a000000 370195737351248
00000009000304000004030009000000 2325846009478720
00000008000305000005030008000000 7412528216109200
00000007000306000006030007000000 13566149174235344
00000006000307000007030006000000 13261475087618104
00000005000308000008030005000000 7538207162850216
00000004000309000009030004000000 2314649545936480
0000000300030a00000a030003000000 366751270447552
0000000200030b00000b030002000000 28502556680832
00000008000404000004040008000000 11539114617014784
00000007000405000005040007000000 30299531907619192
00000006000406000006040006000000 40042541096230776
00000005000407000007040005000000 30134457755392072
00000004000408000008040004000000 11716747712316896
00000003000409000009040003000000 2244617491304984
0000000200040a00000a040002000000 232546725488904
00000006000505000005050006000000 57957748014391168
00000005000506000006050005000000 59079267069241864
00000004000507000007050004000000 30122849454169008
00000003000508000008050003000000 6982725111420608
00000002000509000009050002000000 1048370812976632
00000004000606000006060004000000 41002663053054544
00000003000607000007060003000000 12528820139382824
00000002000608000008060002000000 2552073219555824
00000002000707000007070002000000 2953369415506880
000101000100000d0d00000100010100 165549116864
000102000100000c0c00000100020100 6816895965600
000103000100000b0b00000100030100 109781650860704
000104000100000a0a00000100040100 825374253575248
00010500010000090900000100050100 3278574584465840
00010600010000080800000100060100 7349298635526048
00010700010000070700000100070100 9697992595717376
00010b000200000202000002000b0100 247602124608816
00010a000200000303000002000a0100 3354053838093728
00010900020000040400000200090100 20741560913916880
00010800020000050500000200080100 67552610113554928
00010700020000060600000200070100 120309410089470608
00010600020000070700000200060100 119513349787742704
00010500020000080800000200050100 67841984813148672
00010400020000090900000200040100 20790019369773272
000103000200000a0a00000200030100 3315633838920568
000102000200000b0b00000200020100 247199737394176
000101000200000c0c00000200010100 7021545212320
00010900030000030300000300090100 36600665837605168
00010800030000040400000300080100 187287337527619176
00010700030000050500000300070100 478004393340221248
00010600030000060600000300060100 648410762697689232
00010500030000070700000300050100 480987353696068352
00010400030000080800000300040100 184829801779508400
00010300030000090900000300030100 37268577246641168
000102000300000a0a00000300020100 3338084080833672
000101000300000b0b00000300010100 115817873166336
00010700040000040400000400070100 747666516952240752
00010600040000050500000400060100 1463693202448137176
00010500040000060600000400050100 1473515725355445816
00010400040000070700000400040100 739613022286125784
00010300040000080800000400030100 191927261181674576
00010200040000090900000400020100 19636504502637600
000101000400000a0a00000400010100 996374189946576
00010500050000050500000500050100 2116360380670158064
00010400050000060600000500040100 1453441436151310848
00010300050000070700000500030100 488914389372981376
00010200050000080800000500020100 61772325847032072
00010100050000090900000500010100 4594684076455280
00010300060000060600000600030100 662030309573198800
00010200060000070700000600020100 114357904219610016
00010100060000080800000600010100 10086052745354768
00010100070000070700000700010100 11119525537099136
000202000200000a0a00000200020200 7386328833761168
00020300020000090900000200030200 83216031856636536
00020400020000080800000200040200 420977291178722256
00020500020000070700000200050200 1071796728566679936
00020600020000060600000200060200 1469531236783085024
00020800030000030300000300080200 749373770068756704
00020700030000040400000300070200 2984465013313353376
00020600030000050500000300060200 5882312914512940464
00020500030000060600000300050200 5841006386769891856
00020400030000070700000300040200 3007707596209174248
00020300030000080800000300030200 742501460103447680
00020200030000090900000300020200 83577678873976624
00020600040000040400000400060200 9175473499416559264
00020500040000050500000400050200 13148459050199491392
00020400040000060600000400040200 9195202620805178280
00020300040000070700000400030200 2965620291584622424
00020200040000080800000400020200 429357098899157568
00020400050000050500000500040200 13244082716637402048
00020300050000060600000500030200 5823639573064980912
00020200050000070700000500020200 1095236009051054304
00020200060000060600000600020200 1482916046380274336
00030300030000070700000300030300 5335818747860926720
00030400030000060600000300040300 16232091329773218008
00030500030000050500000300050300 23500859404788965152
00030500040000040400000400050300 36733750318977089120
00030400040000050500000400040300 36540713107397959512
00030300040000060600000400030300 16350881252269420496
00030300050000050500000500030300 23518887137868921120
00040400040000040400000400040400 57347979804311101952
"""
# SHA-256 of the embedded text above (LF line endings; the
# repository file mixed_seed.txt has the same 121 lines with CRLF).
SEED_SHA256 = "9dd3ae0dd73c27ea2c8b46707442c8f506e586cea587f12e7c0a5f3eb3a685e5"


def load_seeds():
    digest = hashlib.sha256(SEED_TEXT.encode()).hexdigest()
    assert digest == SEED_SHA256, "embedded seed text hash mismatch"
    seeds = {}
    for line in SEED_TEXT.splitlines():
        hex_type, value = line.split()
        seeds[bytes.fromhex(hex_type)] = int(value)
    assert len(seeds) == EXPECTED_SEEDS
    return seeds


# --------------------------------------------------------------------------
# The 128 signed slot operations preserving {0,1}|{2,3}.
# An operation permutes the four slots (keeping the two pairs as sets,
# possibly swapping the pairs) and optionally complements each slot.
# It acts on a 16-cell type s by t[pos] = s[mp[pos]] for a fixed index
# tuple mp; OPS lists those tuples.
# --------------------------------------------------------------------------

def build_ops():
    ops = []
    for p in permutations(range(4)):
        if set(p[:2]) not in ({0, 1}, {2, 3}):
            continue
        for f in range(16):
            mp = [0] * 16
            for old in range(16):
                new = sum((((old >> p[i]) & 1) ^ ((f >> i) & 1)) << i
                          for i in range(4))
                mp[new] = old
            ops.append(tuple(mp))
    assert len(ops) == 128
    return ops


OPS = build_ops()
# Operations grouped by which cell of s lands in position 0.
BY_FIRST = [[] for _ in range(16)]
for _mp in OPS:
    BY_FIRST[_mp[0]].append(_mp)
BY_FIRST = [tuple(group) for group in BY_FIRST]
GETTER = {mp: itemgetter(*mp) for mp in OPS}


def canonical(s):
    """Lexicographically smallest transform of s under OPS, and the
    stabilizer size (number of operations attaining it).

    Pruning: position 0 of any transform is some cell of s, so only
    operations putting a minimal cell first can attain the minimum;
    then filter position by position, keeping exactly the operations
    attaining the smallest possible prefix.  The survivors at the end
    are precisely the operations giving the canonical form, so their
    count is the stabilizer size.  check_canonicalizer() below validates
    this against the naive minimum over all 128 transforms.
    """
    m = min(s)
    if s.count(m) == 1:
        cand = list(BY_FIRST[s.index(m)])
    else:
        cand = []
        for i in range(16):
            if s[i] == m:
                cand.extend(BY_FIRST[i])
    pos = 1
    while len(cand) > 1 and pos < 16:
        best = 99
        new = []
        for mp in cand:
            v = s[mp[pos]]
            if v < best:
                best = v
                new = [mp]
            elif v == best:
                new.append(mp)
        cand = new
        pos += 1
    return bytes(GETTER[cand[0]](s)), len(cand)


def check_canonicalizer(seeds):
    """Validate the pruning canonicalizer against the naive definition
    on the seed types and on deterministic pseudo-random block types."""
    samples = list(seeds)
    rng = random.Random(835)
    for _ in range(200):
        blocks = [set(rng.sample(range(32), 16)) for _ in range(4)]
        cells = [0] * 16
        for x in range(32):
            cells[sum(((x in b) << i) for i, b in enumerate(blocks))] += 1
        samples.append(bytes(cells))
    for s in samples:
        transforms = [bytes(GETTER[mp](s)) for mp in OPS]
        naive = min(transforms)
        assert canonical(s) == (naive, transforms.count(naive)), s


# --------------------------------------------------------------------------
# Three-slot law P3.
#
# A triple type r has 8 cells (membership bits of the three slots), each
# slot marginal 16.  For slots X,Y at distance d = |X\Y| put
#     K(X,Y) = (-1)^d / binom(16,d).
# With H(r) defined by the coefficient formula below, the pattern
# probabilities for specific colours are
#     P(aaa) = (1 + 16 (K01+K02+K12) + 240 H) / 17^3,
#     P(aab) = (P_aa(pair 01) - P(aaa)) / 16,   P_aa = (1 + 16 K)/17^2,
# and cyclically for aba, abb; P(abc) is then forced by total mass 1.
# H(r) is computed as  binom(32,16) * [x^r] (hyperdeterminant)^8 / N(r),
# where the hyperdeterminant is the Cayley hyperdeterminant of a 2x2x2
# array.  As noted above, the script verifies the resulting tables
# directly; the polynomial is only a calculator.
# --------------------------------------------------------------------------

def triple_types():
    """All 8-cell types with each slot marginal 16."""
    types = []
    for a in range(17):
        for b in range(17 - a):
            for c in range(17 - a - b):
                for d in range(17 - a - max(b, c)):
                    e = 16 - a - b - c
                    f = 16 - a - b - d
                    g = 16 - a - c - d
                    h = 32 - a - b - c - d - e - f - g
                    if min(e, f, g, h) >= 0:
                        types.append((a, b, c, e, d, f, g, h))
    for t in types:
        assert sum(t) == 32
        for bit in (1, 2, 4):
            assert sum(v for i, v in enumerate(t) if i & bit) == 16
    return types


def hyperdeterminant_power():
    """Coefficients of (Cayley hyperdeterminant of 2x2x2 array)^8."""
    pairs = [(i, 7 - i) for i in range(4)]

    def mon(*idx):
        return tuple(idx.count(i) for i in range(8))

    det = {mon(*(p + p)): 1 for p in pairs}
    for p, q in combinations(pairs, 2):
        det[mon(*(p + q))] = -2
    det[mon(0, 3, 5, 6)] = 4
    det[mon(1, 2, 4, 7)] = 4
    poly = {(0,) * 8: 1}
    for _ in range(8):
        new = defaultdict(int)
        for t, x in poly.items():
            for u, y in det.items():
                new[tuple(a + b for a, b in zip(t, u))] += x * y
        poly = new
    return poly


POLY = hyperdeterminant_power()
PAIRS3 = [(0, 1), (0, 2), (1, 2)]


def distance3(t, p, q):
    """|slot p minus slot q| for a triple type t."""
    i, j = 1 << p, 1 << q
    return sum(t[r] for r in range(8) if r & i and not r & j)


@lru_cache(maxsize=None)
def prob_patterns(t):
    """(P(aaa), P(aab), P(aba), P(abb), P(abc)) for specific colours."""
    n = orbit_size(t)
    ks = []
    for p, q in PAIRS3:
        d = distance3(t, p, q)
        ks.append(Fraction((-1) ** d, comb(16, d)))
    h = Fraction(POLY.get(t, 0) * comb(32, 16), n)
    p_aaa = (1 + 16 * sum(ks) + 240 * h) / 4913
    p_two = [((1 + 16 * k) / 289 - p_aaa) / 16 for k in ks]
    p_abc = (1 - 17 * p_aaa - 17 * 16 * sum(p_two)) / (17 * 16 * 15)
    return (p_aaa, p_two[0], p_two[1], p_two[2], p_abc)


def check_three_slot_law(types):
    """Verify P3 directly on every triple type (see module docstring)."""
    assert len(types) == 4401
    # Completeness: orbit sizes exhaust all ordered triples of blocks.
    assert sum(orbit_size(t) for t in types) == comb(32, 16) ** 3
    for t in types:
        probs = prob_patterns(t)
        n = orbit_size(t)
        assert min(probs) >= 0, t
        # Integral orbit counts for every specific colour pattern.
        assert all((n * p).denominator == 1 for p in probs), t
        # Total mass: 17 choices for aaa, 17*16 for each two-equal
        # pattern, 17*16*15 for abc.
        assert (17 * probs[0] + 17 * 16 * sum(probs[1:4])
                + 17 * 16 * 15 * probs[4]) == 1, t
        # Pair marginals: P(aa on the pair) = P(aaa) + 16 P(aab-pattern).
        for idx, (p, q) in enumerate(PAIRS3):
            d = distance3(t, p, q)
            k = Fraction((-1) ** d, comb(16, d))
            assert probs[0] + 16 * probs[1 + idx] == (1 + 16 * k) / 289, t
        # Invariance of H under complementing any slot and permuting
        # slots (K is visibly invariant / permuted accordingly).
        coeff = POLY.get(t, 0)
        for flip in (1, 2, 4):
            assert POLY.get(tuple(t[r ^ flip] for r in range(8)), 0) == coeff
        for p in permutations(range(3)):
            mp = [0] * 8
            for old in range(8):
                new = sum(((old >> p[i]) & 1) << i for i in range(3))
                mp[new] = old
            assert POLY.get(tuple(t[mp[i]] for i in range(8)), 0) == coeff
    # Star equations: v is the type of (A, B, S) with S a 15-set
    # (slot marginals 16, 16, 15).  Summing the pattern probabilities
    # over the 17 extensions C of S, weighted by the number of points
    # giving each extension type, must give the pair law of (A, B):
    # patterns whose third colour is prescribed sum to P(aa) if the
    # first two colours agree and to P(ab) if they differ.
    stars = set()
    for t in types:
        for b in range(4):
            if t[b + 4]:
                v = list(t)
                v[b + 4] -= 1
                v[b] += 1
                stars.add(tuple(v))
    assert len(stars) == 4320
    assert sum(orbit_size(v) for v in stars) == comb(32, 16) ** 2 * comb(32, 15)
    for v in stars:
        total = [Fraction(0)] * 5
        for b in range(4):
            if not v[b]:
                continue
            u = list(v)
            u[b] -= 1
            u[b + 4] += 1
            probs = prob_patterns(tuple(u))
            for i in range(5):
                total[i] += v[b] * probs[i]
        d = v[1] + v[5]  # |A minus B|
        h = Fraction((-1) ** d, comb(16, d))
        assert total == [(1 + 16 * h) / 289] * 2 + [(1 - h) / 289] * 3, v


@lru_cache(maxsize=None)
def two_equal_count(t, pair_index):
    """2 * N(t) * P3(two-equal pattern), as an exact nonnegative integer.

    pair_index 0, 1, 2 selects the equal pair (0,1), (0,2), (1,2), i.e.
    patterns aab, aba, abb.  This is the right-hand-side factor of the
    mixed star equations and the forced value at within-pair duplicates.
    """
    value = 2 * orbit_size(t) * prob_patterns(t)[1 + pair_index]
    assert value.denominator == 1 and value >= 0, (t, pair_index)
    return int(value)


# --------------------------------------------------------------------------
# Generating the mixed system.
# --------------------------------------------------------------------------

def triple_representatives(types):
    """One r per orbit under swapping slots 0,1 and complementing any of
    the three slots (the operations fixing the fourth slot's role)."""
    ops = []
    for p in [(0, 1, 2), (1, 0, 2)]:
        for f in range(8):
            mp = [0] * 8
            for old in range(8):
                new = sum((((old >> p[i]) & 1) ^ ((f >> i) & 1)) << i
                          for i in range(3))
                mp[new] = old
            ops.append(tuple(mp))
    assert len(ops) == 16
    return sorted({min(tuple(t[mp[i]] for i in range(8)) for mp in ops)
                   for t in types})


def choices(t, s):
    """All cell-count vectors d <= t with sum s.

    Returns a list of (d, key, prod_i binom(t_i, d_i)) where
    key = sum d_i 17^i identifies d uniquely (d_i <= 16 < 17).
    """
    res = []
    cur = [0] * 8
    suffix = [0] * 9
    for i in range(7, -1, -1):
        suffix[i] = suffix[i + 1] + t[i]

    def rec(i, rem, key, prod_c):
        if i == 7:
            if rem <= t[7]:
                cur[7] = rem
                res.append((tuple(cur), key + rem * POW17[7],
                            prod_c * COMB[t[7]][rem]))
            return
        lo = max(0, rem - suffix[i + 1])
        hi = min(t[i], rem)
        comb_row = COMB[t[i]]
        pow_i = POW17[i]
        for v in range(lo, hi + 1):
            cur[i] = v
            rec(i + 1, rem - v, key + v * pow_i, prod_c * comb_row[v])

    rec(0, s, 0, 1)
    return res


def collapse_pair(can, pair):
    """Collapse a duplicated slot pair of a 16-cell type to a
    triple type.  pair (0,1): triple slots are (01, 2, 3); pair (2,3):
    triple slots are (0, 1, 23)."""
    t = [0] * 8
    if pair == (0, 1):
        for i, v in enumerate(can):
            t[(i & 1) | ((i >> 1) & 6)] += v
    else:
        for i, v in enumerate(can):
            t[(i & 3) | ((i >> 1) & 4)] += v
    return tuple(t)


def generate_system(reps):
    """Generate unknowns and deduplicated equations from the definitions.

    Unknowns are numbered from 1.  A term code <= 0 encodes a forced
    constant: code = -M.  Equations are (row, rhs) with row a flat tuple
    (unknown, coeff, unknown, coeff, ...) sorted by unknown.
    Returns (unknowns, rows, rhs_list, stats) where unknowns[j-1] is
    (canonical_type, stabilizer, level) for unknown j.
    """
    unknown_index = {}
    unknowns = []
    equations = set()
    generated_rows = 0
    empty_rows = 0
    bottoms = 0

    for r in reps:
        d01 = distance3(r, 0, 1)
        d02 = distance3(r, 0, 2)
        d12 = distance3(r, 1, 2)
        # First pass: classify every 16-subvector d (the fourth block).
        # The four-block type is s = (r-d, d): first 8 cells have slot 3
        # absent, last 8 present.  Distances to slot 3 come from the
        # intersections I_j = |slot j cap slot 3| = sum of d_i over cells
        # i with bit j set; distance = 16 - I_j.
        lookup = {}
        for d, key, _prod_c in choices(r, 16):
            bottoms += 1
            dist03 = 16 - (d[1] + d[3] + d[5] + d[7])
            dist13 = 16 - (d[2] + d[3] + d[6] + d[7])
            dist23 = 16 - (d[4] + d[5] + d[6] + d[7])
            if d02 in (0, 16) or d12 in (0, 16) \
                    or dist03 in (0, 16) or dist13 in (0, 16):
                # Duplicate modulo complement across the pairs: M = 0.
                code = 0
            elif d01 in (1, 15):
                # Single exchange inside pair (0,1): M = 0.
                code = 0
            elif d01 in (0, 16):
                # Duplicate inside pair (0,1): collapse to triple
                # (01,2,3) with pattern abb (equal pair = slots 2,3 of
                # the quadruple, i.e. pair index 2 of the triple).
                # Collapse the raw type, not its canonical form: the
                # canonical form may swap the two pairs, moving the
                # duplicated pair to slots (2,3).  The value is the
                # same either way by the invariance of P3 checked above.
                s = bytes([r[i] - d[i] for i in range(8)]) + bytes(d)
                code = -two_equal_count(collapse_pair(s, (0, 1)), 2)
            elif dist23 in (1, 15):
                code = 0
            elif dist23 in (0, 16):
                # Duplicate inside pair (2,3): pattern aab, pair index 0.
                s = bytes([r[i] - d[i] for i in range(8)]) + bytes(d)
                code = -two_equal_count(collapse_pair(s, (2, 3)), 0)
            else:
                s = bytes([r[i] - d[i] for i in range(8)]) + bytes(d)
                can, stab = canonical(s)
                code = unknown_index.get(can)
                if code is None:
                    code = len(unknowns) + 1
                    unknown_index[can] = code
                    odd = sum(can[i] for i in (1, 2, 4, 7, 8, 11, 13, 14))
                    unknowns.append((can, stab, min(odd, 32 - odd)))
            lookup[key] = code
        # Second pass: one star equation per 15-subvector u.
        base = two_equal_count(r, 0)  # 2 N(r) P3(aab on r)
        for u, ukey, prod_c in choices(r, 15):
            generated_rows += 1
            rhs = base * prod_c
            terms = []
            for j in range(8):
                if u[j] >= r[j]:
                    continue
                code = lookup[ukey + POW17[j]]
                coeff = u[j] + 1
                if code <= 0:
                    rhs += code * coeff
                else:
                    terms.append((code, coeff))
            if not terms:
                # A constant equation: it must already hold exactly.
                assert rhs == 0, (r, u, rhs)
                empty_rows += 1
                continue
            terms.sort()
            flat = []
            prev_code, prev_coeff = terms[0]
            for code, coeff in terms[1:]:
                if code == prev_code:
                    prev_coeff += coeff
                else:
                    flat.append(prev_code)
                    flat.append(prev_coeff)
                    prev_code, prev_coeff = code, coeff
            flat.append(prev_code)
            flat.append(prev_coeff)
            equations.add((tuple(flat), rhs))

    rows = []
    rhs_list = []
    for row, rhs in equations:
        rows.append(row)
        rhs_list.append(rhs)
    stats = {
        "representatives": len(reps),
        "bottom_types": bottoms,
        "generated_rows": generated_rows,
        "empty_rows": empty_rows,
    }
    return unknowns, rows, rhs_list, stats


# --------------------------------------------------------------------------
# Reconstruction and verification.
# --------------------------------------------------------------------------

def build_adjacency(n_unknowns, rows):
    adj_eq = [[] for _ in range(n_unknowns + 1)]
    adj_coeff = [[] for _ in range(n_unknowns + 1)]
    for eq_idx, row in enumerate(rows):
        for k in range(0, len(row), 2):
            j = row[k]
            adj_eq[j].append(eq_idx)
            adj_coeff[j].append(row[k + 1])
    return adj_eq, adj_coeff


def reconstruct(n_unknowns, rows, rhs_list, adj_eq, adj_coeff, seed_values):
    """Single-unknown substitution from the seeds.

    Returns (values, None) on success (values indexed from 1), or
    (None, reason) if a division is inexact or propagation gets stuck.
    """
    values = [0] * (n_unknowns + 1)
    known = bytearray(n_unknowns + 1)
    missing = [len(row) // 2 for row in rows]
    residual = list(rhs_list)
    queue = deque()

    def assign(j, value):
        values[j] = value
        known[j] = 1
        for eq_idx, coeff in zip(adj_eq[j], adj_coeff[j]):
            missing[eq_idx] -= 1
            residual[eq_idx] -= coeff * value
            if missing[eq_idx] == 1:
                queue.append(eq_idx)

    for j, value in seed_values.items():
        assign(j, value)
    while queue:
        eq_idx = queue.popleft()
        if missing[eq_idx] != 1:
            continue
        row = rows[eq_idx]
        for k in range(0, len(row), 2):
            if not known[row[k]]:
                j, coeff = row[k], row[k + 1]
                break
        rest = residual[eq_idx]
        if rest % coeff != 0:
            return None, ("inexact division solving unknown %d "
                          "(residual %d, coefficient %d)" % (j, rest, coeff))
        assign(j, rest // coeff)
    unassigned = n_unknowns - sum(known)
    if unassigned:
        return None, "propagation stuck with %d unknowns unassigned" % unassigned
    return values, None


def verify_values(unknowns, rows, rhs_list, values):
    """Substitute values into every equation and check the side
    conditions.  Returns (True, stats) or (False, reason)."""
    for eq_idx, row in enumerate(rows):
        total = 0
        for k in range(0, len(row), 2):
            total += row[k + 1] * values[row[k]]
        if total != rhs_list[eq_idx]:
            return False, "equation %d fails: %d != %d" % (
                eq_idx, total, rhs_list[eq_idx])
    best_m, best_n = 0, 1
    for j, (can, stab, _level) in enumerate(unknowns, start=1):
        value = values[j]
        n = orbit_size(can)
        if not 0 < value <= n:
            return False, "unknown %d out of range: %d not in (0, %d]" % (
                j, value, n)
        if value % stab != 0:
            return False, "unknown %d not divisible by stabilizer %d" % (j, stab)
        if value * best_n > best_m * n:
            best_m, best_n = value, n
    peak = Fraction(best_m, best_n)
    stats = {"min": min(values[1:]), "peak": peak}
    if stats["min"] != EXPECTED_MIN:
        return False, "minimum %d != expected %d" % (stats["min"], EXPECTED_MIN)
    if peak != EXPECTED_PEAK:
        return False, "peak %s != expected %s" % (peak, EXPECTED_PEAK)
    return True, stats


def main():
    start = time.perf_counter()

    def stamp(label):
        print("[%7.1fs] %s" % (time.perf_counter() - start, label), flush=True)

    seeds = load_seeds()
    check_canonicalizer(seeds)
    stamp("embedded seeds loaded (121, sha256 ok); canonicalizer validated")

    types = triple_types()
    check_three_slot_law(types)
    stamp("three-slot law P3 verified on all 4401 types "
          "(nonnegativity, integrality, marginals, invariance, star equations)")

    reps = triple_representatives(types)
    unknowns, rows, rhs_list, stats = generate_system(reps)
    stamp("system generated: %d representatives, %d bottom types, "
          "%d rows generated (%d constant), %d unknowns, %d distinct equations"
          % (stats["representatives"], stats["bottom_types"],
             stats["generated_rows"], stats["empty_rows"],
             len(unknowns), len(rows)))
    if len(unknowns) != EXPECTED_UNKNOWNS or len(rows) != EXPECTED_EQUATIONS:
        print("FAIL: expected %d unknowns and %d equations"
              % (EXPECTED_UNKNOWNS, EXPECTED_EQUATIONS))
        return 1

    # Seeds must be exactly the level-0 unknowns.
    seed_values = {}
    for j, (can, _stab, level) in enumerate(unknowns, start=1):
        if level == 0:
            if can not in seeds:
                print("FAIL: level-0 unknown without a seed: %s" % can.hex())
                return 1
            seed_values[j] = seeds[can]
    if len(seed_values) != EXPECTED_SEEDS:
        print("FAIL: %d level-0 unknowns, expected %d seeds"
              % (len(seed_values), EXPECTED_SEEDS))
        return 1
    stamp("121 level-0 unknowns matched to the embedded seeds")

    adj_eq, adj_coeff = build_adjacency(len(unknowns), rows)
    stamp("adjacency built (%d terms)" % sum(len(a) for a in adj_eq))

    values, reason = reconstruct(len(unknowns), rows, rhs_list,
                                 adj_eq, adj_coeff, seed_values)
    if values is None:
        print("FAIL: reconstruction failed: %s" % reason)
        return 1
    stamp("all %d unknowns reconstructed from the 121 seeds" % len(unknowns))

    ok, result = verify_values(unknowns, rows, rhs_list, values)
    if not ok:
        print("FAIL: %s" % result)
        return 1
    stamp("all %d equations satisfied exactly; positivity, orbit bound "
          "and stabilizer divisibility hold" % len(rows))
    print("unknowns %d  equations %d  min %d  peak M/N %s (~%.4g < 1/25000)"
          % (len(unknowns), len(rows), result["min"], result["peak"],
             float(result["peak"])))

    # Sensitivity control: one seed increased by 1 must break the
    # reconstruction or the verification.
    perturbed = dict(seed_values)
    first = min(perturbed)
    perturbed[first] += 1
    bad_values, reason = reconstruct(len(unknowns), rows, rhs_list,
                                     adj_eq, adj_coeff, perturbed)
    if bad_values is None:
        stamp("sensitivity: seed +1 breaks reconstruction (%s)" % reason)
    else:
        ok, result = verify_values(unknowns, rows, rhs_list, bad_values)
        if ok:
            print("FAIL: sensitivity control did not detect a perturbed seed")
            return 1
        stamp("sensitivity: seed +1 breaks verification (%s)" % result)

    print("PASS (%.1fs total)" % (time.perf_counter() - start))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError as exc:
        print("FAIL: assertion failed: %s" % (exc,))
        sys.exit(1)
