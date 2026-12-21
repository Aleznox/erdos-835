# A three-block relaxation for Erdős #835

Aleznox · Partial methodological result · AI-assisted by GPT-6, including a separate adversarial review agent.

## Statement and scope

Let k be even and at least 16, let q=k+1, and call the k-subsets of a 2k-set blocks. The problem asks for an actual assignment of q colours with every (k+1)-set rainbow on its blocks, for some k>2. This would give consistent joint probability tables on triples of blocks, for instance by independently and uniformly relabelling the points and the colours. We prove that the following relaxation is feasible for every such k.

1. There are nonnegative normalized joint tables for any three ordered blocks with consistent lower marginals, invariant under relabelling points, relabelling colours, permuting slots and complementing any block. Equal blocks agree and adjacent blocks (one exchange apart) differ with probability one.
2. After specifying colours at up to two blocks, summing the joint probabilities with a specified extra colour over all extensions of any (k−1)-set gives the original marginal. The analogous identity holds inside any (k+1)-set.
3. Condition on one block having one prescribed colour. The full matrix of second moments of the constant and all individual block-colour indicators is positive semidefinite.

This shows why these constraints alone cannot settle the outstanding cases. We impose neither a simultaneous joint law on four or more blocks nor integrality. The context includes [three- and four-point bounds for constant-weight codes](https://arxiv.org/abs/1703.05171). The claim here concerns precisely the listed tests for all colours.

## Kernels

Write d(B,C)=|B minus C| and L_i=binom(k,i). Put

    K(B,C) = (−1)^d(B,C) / L_{d(B,C)}.

A function is harmonic here if its sum over blocks extending any (k−1)-set is zero. For fixed B this kernel is harmonic in C. Indeed a radial function g on distance has the equations i g(i−1)+(k+1−i) g(i)=0 for i=1,...,k, so K is the unique such function equal to one at B.

With counting measure, write U for the harmonic space and P for its orthogonal projector. The projector is invariant under point permutations and has constant positive diagonal, since K gives a nonzero vector in U. Thus its columns are radial and K=P/P(B,B). The diagonal equals 1/q by the dimension count below, also directly from sum_C K(B,C)^2=k+1 and P²=P.

Define

    H(A,B,C) = sum_Z K(A,Z) K(B,Z) K(C,Z) / D,
    D = sum_{i=0}^k (−1)^i/L_i = 2(k+1)/(k+2).

For the last identity integrate the finite geometric sum of (−x)^i (1−x)^(k−i) on [0,1] and multiply by k+1. The kernel H is symmetric and harmonic in each argument, and H(B,B,B)=1. Radial uniqueness gives H(A,B,B)=K(A,B). Both kernels are unchanged by complementation in any argument. For a real colouring, each colour indicator minus 1/q belongs to U, so it too is complement-invariant because the columns of K span U.

## Decomposition at a fixed A

Here are details of the linear algebra to avoid relying on a choice of normalization for Johnson scheme matrices. On a k-element ground set let U_j be the kernel of the down map at level j, which sums over extensions to level j of each (j−1)-set. Take U_0 to consist of constants. Up is the transpose of down. On level r direct counting gives down-up minus up-down equal to (k−2r) times the identity, so up is injective below the middle by taking inner products. Hence for 0≤j≤k/2 the dimension of U_j is

    m_j = L_j − L_{j−1},  with L_{−1}=0.

For u in U_j write u_r(S) for the sum of u on j-subsets of S, |S|=r. Counting or using the commutator gives up u_r=(r+1−j)u_{r+1}, down u_r=(k−r−j+1)u_{r−1}, with zero below j. Thus the squared norm is binom(k−2j,r−j) times the original squared norm. These chains are orthogonal for distinct j by adjointness and span each level by dimension. They stop at k−j.

At the middle level every operator commuting with all point permutations has entries depending only on intersection size. Its space has dimension k/2+1, already exhausted by the projectors onto the lifted U_j. In particular any commuting map between different chains is zero and any commuting endomorphism within one is scalar, by transporting to the middle and extending by zero.

Split the ground set into A and its complement. At distance d from A, specify B by its d deletions and d additions. Decompose each factor into the chains just described. A pair of degrees j,l has coefficients c_d in U_j tensor U_l on the common range max(j,l) through k−max(j,l). A (k−1)-set with d deletions and d−1 additions yields in these coordinates

    (d−j)c_{d−1} + (k−d−l+1)c_d = 0

where both lifts in the target exist. This is up in the deletion factor and down in the addition factor. If j>l, the equation at d=j forces c_j=0. If l>j, the equation at d=k−l+1 forces c_{k−l}=0. The recurrence then forces the whole unequal-degree chain to vanish. For j=l the solution is

    c_d = (−1)^(d−j) c_j / binom(k−2j,d−j).

Consequently U splits into components indexed by j, of dimension m_j², with equal squared norm on each of their k−2j+1 layers. Every operator on U commuting with permutations on each side acts by a scalar on each component. This follows by applying the middle-level commuting-map argument in each factor separately.

Write K_j for q times the corresponding orthogonal projector. Taking traces on a layer and using transitivity gives

    K_j(B,B) = q m_j² / ((k−2j+1) L_d²)    if j≤d≤k−j,

and zero otherwise. In particular K_0(B,C)=K(A,B)K(A,C), since the radial space has dimension one. As H_A(B,C)=H(A,B,C) is symmetric with image in U and commutes with both permutation groups, it is a linear combination of the K_j. Its diagonal is K(A,B). Multiplying by L_d² and taking successive differences from d=0 through k/2 gives

    H_A = sum_j r_j K_j,       r_j = (−1)^j / m_j.

Indeed the differences on the right of the diagonal equations are (−1)^j(L_j+L_{j−1}), and L_j+L_{j−1}=q m_j/(k−2j+1).

## Probability tables and conditional positivity

For colours a,b,c write delta_ab for the equality indicator and delta_abc for the indicator of three equal colours. Set

    q³ Pr(a,b,c | A,B,C) =
        1 + sum over pairs (q delta_ab − 1) K(A,B)
          + (q² delta_abc − q(delta_ab+delta_ac+delta_bc) + 2) H(A,B,C).

Summation gives uniform single marginals and pair probabilities (1+(q delta_ab−1)K(A,B))/q². Harmonicity proves both extension equations, using complement for the upper one. Equal or complementary blocks have agreeing colours by substitution of H(A,A,C)=K(A,C).

For fixed colour a at A, take contrasts u on the q colours with zero sum, with scalar product the uniform average. The normalized axial contrast is (q delta_ab−1)/sqrt(k) as a function of b. Orthogonal contrasts vanish at a. Substitution shows that the conditional covariance on the axial direction is

    K + (k−1) H_A − k K_0,

and on every perpendicular unit contrast it is K−H_A, with zero cross terms in an orthonormal basis. Indeed the conditional mean of a contrast at B is u(a) K(A,B), and the correction to the unconditional second moment for contrasts u,v is (u(a)v(a)−<u,v>) H_A(B,C). Both covariance matrices vanish on component zero and are positive semidefinite since m_j≥k−1 for j≥1. Adding the means back gives the required moment matrix including the constant.

For clarity, the sequence m_j is log-concave up to the middle, since the consecutive ratio is (k−j+1)(k−2j−1)/((j+1)(k−2j+1)). For k≥16 the middle term is at least m_3=k(k−1)(k−5)/6. At k=16 this compares 1430 with 440, and on increasing k by two the middle term grows by 2(k+1)/(k/2+2), faster than m_3. Thus m_j≥m_3 for j≥3 and m_j≥m_2 for j≥2.

## Nonnegativity

Use folded distance min(d,k−d). If any distance is zero we already have just the two-block law. If AB has folded distance one, only j=0,1 contribute on its row in the decomposition at A. Hence

    H(A,B,C) = −(K(A,C)+K(B,C))/(k−1).

Direct substitution gives zero whenever a=b. The same holds for any other adjacent or complement-adjacent pair. If at least one pair has folded distance one and none zero, then |H|≤2/(k(k−1)), so for a different pair assigned equal colours at folded distance at least two the probability numerator is at least 1−k/L_3−4/k>0. For three distinct colours it is at least 1−3/k−4/(k(k−1))>0.

Suppose all folded distances are at least two. Put L=L_2, Z=L_3 and V=1+(k+1)(k+2)/2. Each K lies between −1/Z and 1/L. By Cauchy-Schwarz for each projector, the absolute contribution of j=0,1,2 together to H_A(B,C) is at most V/(L_d L_e), where d,e are the folded distances from A. The remainder is at most 1/m_3 by Cauchy-Schwarz and the unit diagonal of K, and vanishes if either distance is two.

For the all-equal probability, we need a lower bound. If d,e≥3, use |H|≤V/Z²+1/m_3. If one is two and the other at least three, use |H|≤V/(L Z). If both are two, complement B,C as necessary to put both on layer two. On this layer the normalized j=2 projector is the product of two normalized projections onto U_2 on pairs. Each factor takes values 1, −1/(k−2), 2/((k−2)(k−3)) on equal, once-intersecting and disjoint pairs, respectively, by summing to zero over pairs through each point. Thus the product is at least −1/(k−2). The j=0 term is positive, giving

    H ≥ −(k+1)(1+k/(2(k−2)))/L².

In all three cases k(k−1)H≥−2/3. Indeed the three possible upper bounds on the negative part after scaling are

    36 V/(k(k−1)(k−2)²) + 6/(k−5),
    2 V/Z,
    4(k+1)(1+k/(2(k−2)))/(k(k−1)).

They are decreasing for k≥16 (divide numerator and denominator by the highest numerator power of k) and each is less than 2/3 at 16. Thus the all-equal numerator is at least 1−3k/Z−2/3>0.

For the remaining patterns, bounding the j≥2 terms together gives |H|≤(k+2)/L²+1/m_2. Consequently (k−1)|H|<1/5 for k≥16 by substitution and monotonicity. A two-equal numerator is at least 1−k/Z−2/L−1/5, and an all-distinct numerator at least 1−3/L−2/(5(k−1)). Both are positive. This finishes the proof.

The result leaves open whether the tables extend to an actual colouring. In particular, it does not assert feasibility of all stronger semidefinite programs or rule out arguments using additional discrete information.

## Uniqueness for a putative colouring

In fact a real colouring forces the displayed tables even after averaging only over point permutations, keeping individual colour names fixed. Write v_a=q times the indicator for colour a minus one. Its point average is zero by double counting, and it is harmonic. The second moment of v_a(A) and v_b(B) must be (q delta_ab−1)K(A,B), by radial uniqueness and its value at coincidence. For fixed A the third moment

    E[v_a(A)v_b(B)v_c(C)]

is a matrix in B,C whose rows and columns are harmonic. It commutes with the two permutation groups fixing A, so it is scalar on each component and zero off U, even if b and c differ. On B=C its diagonal as a function of A is radial harmonic. Its value at A=B=C is q² delta_abc − q(delta_ab+delta_ac+delta_bc) + 2 by the uniform colour marginal. Thus its diagonal is that constant times K(A,B). The triangular diagonal calculation above determines the entire matrix uniquely. It is the same constant times H_A. Expanding the three indicators proves the assertion.

In particular, multiplying a table entry by the size of its ordered point orbit must give an integer for each specific choice of colours. This is a separate necessary test beyond the relaxation.

## Finite check

Run python three.py 16 with standard Python 3, without optimization. For an ordered triple encode each point by its three membership bits. If t_i counts points of bit pattern i, the orbit has size (2k)! divided by the product of the t_i factorials. The script constructs rational candidate entries using coefficients of a polynomial (the Cayley hyperdeterminant raised to k/2). The polynomial is just a way to generate numbers. The script verifies the entries directly, including normalization, lower marginals, permutation and complement invariance, extension equations, nonnegativity and the additional integrality test. It checks completeness by summing orbit sizes, both on triples and on pairs with a (k−1)-set. The diagonal uniqueness argument identifies the checked tables with the theoretical ones since the extension equations give harmonic centred moments. The PSD assertion uses the proof above.

At k=16 all 4401 ordered types and 4320 extension types pass. These finite checks give no integral obstruction at this level. They do not prove integrality for arbitrary k.
