# Two prescribed blocks and a single colour in Erdős 835

This note strengthens FOUR_BLOCKS.md at k=16. For a fixed colour let X_C be its binary membership indicator on a block C. We exhibit consistent local binary laws through order four, obeying the extension identities, such that after fixing any two indicators to any possible values, the full second moment matrix of 1 and all 601,080,390 indicators is positive semidefinite. This is a relaxation only. There is no claim of a global probability space or a solution.

## Local laws

For a subset of up to four slots prescribe the moment of their product by the count in FOUR_BLOCKS.md divided by its point orbit size. Use 1 for the empty product. The equations there give the star identity in each slot by dividing by the size of the orbit of the triple and the 15-set. Thus summing over extensions in one slot gives the moment with that slot removed. Use inclusion-exclusion for zeros. Repeated and complementary slots represent the same variable.

Here are explicit nonnegativity checks after merging those slots. For distinct classes the pair probability is zero at folded distance one and otherwise between 1/300 and 1/255 by the pair formula (the minimum occurs at distance 3). Triple probabilities vanish on a forbidden pair and otherwise lie in [8/43095,1/3315] by enumeration. Fourth probabilities vanish on a forbidden pair and otherwise lie in [0,1/36465]. Hence with three ones and one zero the difference is nonnegative. With two ones subtract at most two triple probabilities from the pair probability, with one subtract at most three pair probabilities from 1/17, and with none use the union bound on the four indicators (directly, the pair sum dominates the triple sum since each triple moment is bounded by each of its three pair moments). The same estimates work with fewer slots. The common moment prescription gives consistent marginals.

## Reduction of the covariance

Fix blocks A,B and an event E prescribing their two bits with positive probability. Equal or complementary blocks reduce to one condition, also obtained by mixing two-condition laws using any other block. By complements and permutations the four point cells have sizes n=(16-d,d,d,16-d), d=1,...,8. The conditional covariance K of the X_C commutes with the product of the four symmetric groups on these cells. Its rows and columns lie in the harmonic space U, since summing either slot over extensions gives zero after subtracting the mean product. The second moment including 1 is PSD exactly when K is.

Identify subset vectors with binary tensors, membership corresponding to the second basis vector. The harmonic space on the middle layer consists of SL(2) invariants. Indeed it is the weight-zero kernel of the raising operator that deletes one element, hence the trivial summand by elementary SL(2) theory. By Schur-Weyl duality a cell of size n_i decomposes into symmetric group types (n_i-j_i,j_i), each tensored with Sym^(h_i) of the standard two-space, h_i=n_i-2j_i and 0<=2j_i<=n_i. For a fixed tuple J the multiplicity in U is the invariant dimension of the product of the four symmetric powers. Sort their degrees a<=b<=c<=e and put r=(a+b+c-e)/2. Clebsch-Gordan applied to (a,b) and (c,e) counts the common degrees from max(b-a,e-c) to a+b in steps of two. This yields zero for r<0, otherwise 1+min(a,r).

In each cell take j_i disjoint ordered pairs and use the alternating tensor on each, symmetrizing the remaining h_i positions. This gives one copy of the indicated SL(2) module and selects a single symmetric group direction common to all its weights (the embedding intertwines SL(2), so apply Schur's lemma). By symmetry K acts identically on every such direction. For a given weight x_i the test vector has coefficient the product of pair membership differences on subsets with x_i members of this cell, and zero otherwise.

It suffices to use residual weights x-J=(0,i,r-i,e) in sorted order for i=0,...,m=min(a,r). Indeed the invariant polynomial model has independent coefficient functionals there. Write [ab] for the determinant of two vector variables indexed by their sorted positions, even for equal degrees. For v=0,...,m use the product of brackets ab,ac,ae,bc,be,ce with respective exponents

    v, m-v, a-m, r-m, b-v-r+m, c-r+v.

All are nonnegative since r<=b. Their degrees are a,b,c,e. Set the four variables to (1,0),(1,t),(1,1),(0,1). The products become t^v (1-t)^(r-m), giving a triangular coefficient matrix with unit diagonal through degree m. These coefficients pair with the indicated test vectors up to nonzero normalization (expand the symmetric tensors in the binary basis). Thus their projections span the invariant multiplicity space. Testing the resulting small Gram matrices is sufficient. The code additionally checks the sum of multiplicities times symmetric group dimensions against binom(32,16)-binom(32,15).

## Exact computation

Run the commands in FOUR_BLOCKS.md and then python conditioned.py with assertions enabled. The script works with orbit counts. For J=0, p,w and the raw second moments are all scaled by the number of ordered A,B at this distance. The four events in order are 11,10,01,00, obtained by forgetting one or both slots and subtracting. The matrix p times raw second moments minus w w^T is a positive multiple of the covariance when p>0. For zero probability the script checks vanishing in this component.

For nonzero J the test vectors have zero conditional means by antisymmetry. In a cell let (a,b,c,d) now be the pattern counts of C,D in order 00,10,01,11. Average the product of their two test coefficients over permutations of the cell. Nonzero terms require each chosen pair to be either 00 with 11 or 10 with 01. The latter contributes a minus sign. Thus apart from a positive common factor 2^j/(n)_2j the average is

    sum_l (-1)^l binom(j,l) (a)_(j-l) (d)_(j-l) (b)_l (c)_l

with falling factorials. Multiply across cells and sum over joint types. Rational elimination checks PSD, rejecting any negative pivot or zero pivot with a nonzero remaining row. For distances 1 through 8 the numbers of matrices including zero cases are 88,336,456,956,1024,1640,1440,1940. All pass. The conclusion concerns conditioning on two individual indicators, not positivity of the whole matrix indexed by products of two indicators.

