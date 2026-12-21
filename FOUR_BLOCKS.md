# A four-block limitation for Erdos problem 835

At k=16 the single-colour, point-averaged four-block extension equations below admit integral counts, even with orbit divisibility. This is a feasibility certificate for a relaxation. No design, full colouring, or novelty claim follows. There is no assumption of a group acting on the points of a putative design.

Fix one colour. Its blocks would contain each 15-set exactly once. Complementation preserves the colour by the pair formula in THREE_BLOCKS.md. For an ordered quadruple of blocks let t have 16 cells counting points of each membership pattern, with bit 0 for the first block. Write N(t) for the number of such monochromatic quadruples in this fixed colour. Permuting and independently complementing slots preserves counts. If two slots agree up to complementation, delete one and use the exact three-slot count from three.py (the probability of three specified identical colours times the multinomial orbit size). Deletion gives a bijection because the omitted block is prescribed. If two slots differ by a single exchange up to complementation the count is zero. In all other cases the stabilizer of the pattern counts in the 384 slot operations acts freely on quadruples of this type, since no two slots agree even up to complement and no block equals its complement. Thus its order divides N(t).

For each three-slot type r and each subvector u of size 15 bounded by r we require

    sum_{i with u_i < r_i} (u_i+1) N(r-u-e_i, u+e_i)
      = N3(r) product_i binom(r_i,u_i).

Indeed, choose a monochromatic triple and such a 15-set, extend uniquely in this colour and record the cell of the added point. Reversing this deletes any one of the indicated u_i+1 points. All slot choices are covered by symmetry. It suffices to take one r per orbit under the first three slot operations, since u ranges over every possible subvector. Every balanced four-slot type occurs by deleting a point of its last block.

## Reproduction on x86-64 with SSE4.1

Use Python 3.11 or later with NumPy and assertions enabled. Compile the small C canonicalizer as a shared library, for instance with gcc -shared -fPIC -O3 -msse4.1 reduce4.c -o reduce4.dll on Linux or zig cc -shared -O3 -msse4.1 reduce4.c -o reduce4.dll on Windows. The filename is literal on both platforms. Then run

    python three.py 16
    python quadgen.py 16
    python verify4.py

Use only the locally generated pickle. The C routine chooses the minimum unsigned little-endian 128-bit cell string and counts the operations attaining it, hence the stabilizer order. Each cell fits in a byte. quadgen.py substitutes prescribed counts, checks constant equations and deduplicates. seed16.txt assigns the 48 representatives supported on just one parity of patterns. Repeatedly solve any equation having one unassigned entry. Even if division were inexact, the final check substitutes all reconstructed integers in every equation. It also checks positivity, orbit size bounds and divisibility. Expected output is 107193 778071 85526451216 (free-to-specify-before-equations type count, distinct nonconstant equations after substitution, smallest reconstructed count).

The seed was found by rational elimination followed by linear congruences and rounding in a reduced lattice basis. Only the exact certificate above is needed. Mixed colours, positive semidefinite constraints at this order and consistency on larger families remain open here.
