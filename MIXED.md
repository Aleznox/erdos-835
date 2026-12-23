# Four slots, all 17 colours and simultaneous star equations

Aleznox · AI-assisted computational note on Erdős 835, k=16

The local colour laws can be chosen **simultaneously** on all ordered tuples of at most four blocks. They have the prescribed three-slot marginals, are invariant under relabelling points and colours, slot permutations and independent complements, and satisfy every one-slot star equation. In detail, for any three prescribed block colours and any 15-set, summing the probability of those assignments together with a prescribed fourth colour over the 17 extensions gives the original three-slot probability. Repetitions are permitted. These are local probability laws only. We do not assert joint realization or integrality for every labelled assignment.

## Certificate

Write N(t)=32!/prod(t_i!) for the orbit size of a membership type. Use the three-slot laws of THREE_BLOCKS.md. For four equal specified colours use the counts in FOUR_BLOCKS.md divided by N. For a fixed ordered pair of distinct colours a,b, set P(aabb)=M(t)/(2N(t)). The factor two represents both orientations. The integer certificate M is invariant under the 128 signed slot operations preserving the partition 12|34, including interchange of the pairs. Independent complementation is valid for this relaxation. A duplicate modulo complement across pairs forces zero. Within a pair a duplicate reduces to twice the corresponding triple probability times N, and a single exchange up to complement forces zero. The triple probability for aab equals (P(aa)-P(aaa))/16.

For each type r of the first three slots and cell counts u of a 15-set, the check is

    sum_{i:u_i<r_i} (u_i+1) M(r-u-e_i,u+e_i)
      = 2 N(r) P(aab on r) product_i binom(r_i,u_i).

Dividing by twice the orbit size of the triple with the 15-set replaces u_i+1 by r_i-u_i on probabilities. This gives exactly the desired star identity. The group is transitive on slots. With slot four fixed, the remaining operations permute the first pair and complement any of the first three slots. The program takes one r per such orbit and all u. Every four-type occurs by deleting a point from the last block.

The generator uses the shared 384-operation C routine with the 128 operations repeated three times and divides multiplicities by three. Canonicalization uses the same order as FOUR_BLOCKS.md. The 121 seed counts have membership patterns supported on a single parity. Single-unknown substitution reconstructs the rest. The check then substitutes every integer into all rows, independently of the division used during reconstruction. For the 306545 unknown representatives we additionally check stabilizer divisibility and M/N < 1/25000. The latter bound also holds when a within-pair adjacency forces zero. It is not required for duplicate classes.

## Completing the law

Regard the 15 set partitions of the four slots as events requiring equality within each part, with no restriction between parts. Give these events masses 1 for the discrete partition, the known pair or triple equality probabilities for a single nonsingleton part of size two or three, 17 P(aaaa) for the full part, and 17 P(aaaa)+136 M/N for each pairing in its corresponding order. Invert by subtracting masses of strictly coarser exact partitions first. This gives total mass one and the required marginals by construction. Assign distinct colour names uniformly to the parts of each exact partition. Repeated slots modulo complements can just be identified, since the prescribed equality moments then agree with the lower law.

For four distinct complementary classes, exact full and two-pair masses are nonnegative by the certificates. Each exact triple has nonnegative mass by BINARY.md. For exactly one pair, divide its mass by 17. With that pair in slots 1,2 the result is

    P(aa) - P(aaa on 123) - P(aaa on 124) + P(aaaa) - 8 M/N.

If the pair is adjacent up to complement, every term is zero. Otherwise the expression is at least 1/300 - 2/3315 - 8/25000 > 0 by BINARY.md and the mixed certificate. Finally the all-distinct mass is at least 1 minus the sum of the six pair equality probabilities, hence at least 1-6*17/255. Indeed all other exact masses are already nonnegative and each contributes to at least one pair event.

To verify every labelled star equation, compare the sum of the 17 laws with the measure obtained by adjoining an independent uniform fourth colour to the first three and multiplying by 17. Both are colour invariant, so it suffices to compare equality events by the same inversion. When slot four is a singleton this is marginal consistency. When it belongs to a pair or triple with all other parts singletons, use the lower-order star equations. A full part uses the monochrome certificate. Two pairs use the sum of the monochrome and mixed equations with the coefficients above. This exhausts the partitions. Complementation gives the analogous top equations.

## Reproduction

Use the environment and commands of FOUR_BLOCKS.md and BINARY.md with assertions enabled. Then run

    python mixed.py 16
    python verify_mixed.py

Use only locally generated pickle files. Expected mixed system size is 306545 unknowns and 2284373 distinct nonconstant equations. This extends per-type feasibility by enforcing common star equations. Conditional covariance for multiple colours remains a separate question.

