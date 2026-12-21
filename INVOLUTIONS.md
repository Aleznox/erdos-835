# Involutions in the Erdős 835 colouring problem

Aleznox · Partial result · AI-assisted by GPT-6 with adversarial review by a second GPT-6 agent

Assume a solution for k > 2. A point symmetry is a permutation of the 2k points inducing a permutation of the colours. Every involutory point symmetry acts freely on points and trivially on colours. When k is a multiple of four there are no involutory point symmetries at all.

In particular for k=16 the order of the point symmetry group divides 15, 17 or 21. This strengthens the bounds in [the first note](README.md). The arguments here require no computer search. Novelty is subject to external review.

## A matching identity

Two blocks (k-sets) differing in one point have different colours by considering their union. In particular every (k−1)-set has one extension of each colour. Fix a colour and let f be its indicator on blocks minus 1/(k+1). The sum of f over blocks containing any given set of size less than k is zero, by summing the (k−1)-set equations over supersets and dividing by the common multiplicity. For a block B, inclusion-exclusion over subsets of B in the condition of avoiding B gives

    f(Bᶜ) = (−1)^k f(B).

For odd k this is impossible at a block of the chosen colour. Thus k is even and complements have identical colours.

Now fix **any** perfect matching of the 2k points. Let I count blocks of the chosen colour which are unions of pairs, and T count blocks of that colour meeting every pair exactly once. Write C = binom(k,k/2) and ε = (−1)^(k/2). Then

    T = ε I + (2^k − ε C)/(k+1).

Indeed let y_s be the mean of f on blocks meeting exactly s pairs in one point. For odd s between 1 and k−1, average the zero extension sum over (k−1)-sets meeting exactly s pairs in one point. There are s ways of completing a split pair and k+1−s ways of starting an empty one. Within either type the resulting blocks are uniformly distributed by relabelling pairs and exchanging endpoints. Thus

    s y_(s−1) + (k+1−s) y_(s+1) = 0.

Multiplying the recurrence factors gives y_k = ε C y_0 / 2^k. Substitution of y_0 = I/C − 1/(k+1) and y_k = T/2^k − 1/(k+1) proves the identity. For k=16 it reads T = I + 3098 for every colour and every matching.

## Eliminating involutions

Let an involution have f fixed points and m transpositions, so f+2m=2k and m≥1. For an invariant (k−1)-set containing a fixed points, the number of fixed colours must be f−a by the bijection of extensions with colours.

If f≥4, take a=min(f−1,k−1) and also a−2. Both are positive odd integers. For each value b the required number (k−1−b)/2 of transpositions is between 0 and m (if f≤k this follows from k−f+2≤2k−f, otherwise at most one is needed). This gives two different fixed-colour counts.

If f=2, choosing one fixed point and (k−2)/2 transpositions gives exactly one fixed colour. Complete the matching by pairing the two fixed points. Every union of pairs has this colour, but no transversal can have it. Indeed the image of a transversal differs from its complement by exchanging the fixed points. If the colour were fixed these adjacent blocks would have the same colour. The identity with I=C and T=0 would imply 2^k+ε k C=0, impossible since k C / 2^k equals 1 at k=2 and grows by a factor (k+1)/k at each increment of two.

If f=0, use the matching of transpositions. Unions of pairs are invariant and transversals map to their complements. A moved colour would have I=T=0, contrary to 2^k>C. Hence all colours are fixed.

Finally if 4 divides k, choose a union of (k−2)/2 transpositions. Each colour pairs the remaining k+2 points into a perfect matching by the extension property. Its (k+2)/2 edges are odd in number, so each invariant matching contains a fixed edge. Only (k+2)/2 such edges exist, fewer than the k+1 mutually disjoint matchings require. This proves the claimed exclusion.

## Group orders at k=16

By Cauchy's theorem the group has odd order. If 17 divides the order, the bound 272 in the first note leaves exactly 17. Otherwise the order divides 3·5·7. If divisible by 35, the number of Sylow 7-subgroups is 1 or 15. In the latter case 90 elements have order seven, leaving at most 15 others, so the number of Sylow 5-subgroups is 1 (the only alternative is 21). A normal subgroup of either prime order must commute with the other subgroup since 5 does not divide 6 and 7 does not divide 4. But a commuting order-five element must preserve the four fixed points of the order-seven element, hence fix them individually, contradicting its two fixed points in the prime-order table. This proves the bound.

The calculation in matching.py checks the recurrence factors and numerical examples. The group argument is independent of the conditional computation in [PAIRS.md](PAIRS.md).
