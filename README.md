# Symmetries of a hypothetical solution to Erdős #835 at k=16

Aleznox · Partial result · AI-assisted (Codex GPT-6, including a separate adversarial review agent)

## Further results

* [Two-block conditioning](BINARY.md) verifies conditional covariance for one colour at k=16.

* [Four blocks in one colour](FOUR_BLOCKS.md) gives an integer feasibility certificate for the extension equations at k=16.

* [A three-block relaxation](THREE_BLOCKS.md) gives a method limitation for every even k from 16 onward, including asymmetric colourings.

* [Involutions and the matching identity](INVOLUTIONS.md) strengthens the original group bound below. At k=16 the group order divides 15, 17 or 21.
* [The 105 simultaneous extensions](PAIRS.md) shows that the local example in witness.json cannot extend, even if all its triples are changed. This obstruction uses only seven of its fifteen matchings.
* [Research log in Spanish](RESEARCH.md) records failed approaches, scope and next steps.

## Original note

The question is whether for some integer k>2 the k-subsets of a 2k-set can be coloured with k+1 colours so every (k+1)-set contains every colour among its k-subsets. See [problem](https://erdosproblemaday.com/problem/835), [prior reductions](https://erdosproblemaday.com/report/835) and [literature and discussion](https://erdosproblems.ai/wiki/problems/set_systems/E0835). The first outstanding case reported there is k=16. We use the standard Johnson graph formulation. The following restrictions on the full point symmetry group allowing colour permutations are proposed as new, subject to literature review.

**Theorem.** For k=16 let G consist of all permutations of the 32 points inducing a permutation of the 17 colours. Its action on colours is faithful. If 17 divides |G| then G embeds in the affine group on 17 letters and |G| divides 272. Otherwise |G| divides 6720. In particular no nonidentity point permutation can preserve all labelled classes. This does not exclude asymmetric solutions or settle existence.

**Proof.** Two 16-sets differing by a single exchange have distinct colours by considering their union. Hence the 17 extensions of each 15-set are also rainbow. The induced colour permutation is unique since every colour occurs.

For a prime-order element write q for its order, m for its number of q-cycles, f=32-mq for its fixed points and t for its fixed colours. The only possible triples (q,f,t) are

    (2,0,1 or 3 or 5 or 7 or 9), (2,2,1),
    (3,2,2), (5,2,2), (7,4,3), (17,15,0).

Here are full enumeration instructions. For each prime q up to 32 and each m from 1 through floor(32/q), start with all nonnegative t at most 17 congruent to 17 modulo q. For each i from 0 to m and n in {15,17}, put a=n-iq. When 0<=a<=f there is an invariant n-set made of i cycles and a fixed points. For n=15 impose t=f-a by the equivariant bijection between external points and colours. For n=17 impose t=a by the analogous bijection deleting one point. Before further exclusions this gives the displayed list with all odd t up to 17 for (2,0), plus (11,10,6), (13,6,4) and (q,32-q,17) for primes above 17. See check.py for a direct reproduction.

For q>17 a window of 16 consecutive cycle points moves to an adjacent window, impossible with every colour fixed. For q=11,13 take the full cycle together with b=16-q fixed points. This induces a proper colouring of the b-subsets of 2b points with b+1 fixed colours. For any fixed (b-2)-subset, the remaining b+2 points form a complete graph whose edges inherit these colours by adjoining the subset. Each vertex sees every colour once, impossible on an odd number of vertices.

For a fixed-point-free involution take seven pairs of its cycles' points (seven whole orbits) as a 14-set. The remaining 18 points similarly carry a partition of their edges into 17 perfect matchings. Every invariant matching has nine edges and must contain a fixed edge. There are only nine such edges, so t<=9. This completes the table. By Cauchy's theorem a nontrivial kernel would contain a prime-order element, contradicting the table.

For each odd q listed there is no subgroup of order q squared. A cyclic one would have a generator whose q-th power moves at most floor(17/q²) times q² colours, fewer than the required 17-t (for q=3 this is 9 versus 15). For an elementary abelian one Burnside's lemma would require q² to divide 17+(q²-1)t, whereas 17-t is not divisible by q². Thus each odd Sylow subgroup has order at most q by the subgroup theorem for p-groups.

For a Sylow 2-subgroup P the stabilizer of a point fixes another point by parity on the remaining 31. It acts freely on the remaining 30 since any nonidentity element fixing a third point has an involutory power fixing all three. Its order therefore divides 30 and is at most two. Orbit-stabilizer gives |P|<=64, proving the bound without 17.

Finally suppose there are n Sylow 17-subgroups. Their 15-point fixed sets intersect pairwise in at most four points since the pointwise stabilizer of five points has order one or 17 by the table and the odd Sylow bound. If d(x) counts sets containing x, Cauchy-Schwarz gives

    (15n)^2/32 <= sum_x d(x)^2 <= 15n+4n(n-1).

Hence 97n<=352 and n congruent to 1 modulo 17 forces n=1. In the faithful colour action G normalizes a regular 17-cycle group. Labelling colours modulo 17 so a generator adds one, every normalizing permutation satisfies h(x+1)=h(x)+a for some nonzero a, proving the affine assertion. QED.

Run python check.py with Python 3. It checks finite arithmetic only. The proof does not depend on a solver.

## Software licence and contributions

The project's original source code is available under the [MIT License](LICENSE). The licence covers the software. Third-party materials retain their own terms.

Independent reproductions, counterexamples and improvements to the verifiers are welcome. Please include the revision, environment, commands and exact output in an issue or pull request. For mathematical objections, identify the step and the assumptions involved.
