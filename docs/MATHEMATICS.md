# Mathematical conventions and correctness arguments

Let V = F₂ⁿ, with bit masks as coordinates. For finite sets A,B define r(t) = # {(a,b) ∈ A×B : a+b=t}. The sumset is the support of r, and E(A,B)=Σ_t r(t)² counts ordered quadruples a+b=a′+b′. For nonempty A,B, E/(|A||B|)² is the probability that two independent uniform ordered pairs have equal sums. For A=B, |A+A|/|A| is the doubling constant. Empty denominator ratios are undefined.

## Fourier convolution

The unnormalized Walsh transform is Hf(s)=Σ_x (-1)^(s·x) f(x). Character orthogonality gives H²=2ⁿI. Substituting x=a+b into the transform gives Hr=(H1_A)(H1_B) pointwise. Thus applying H once more and dividing by 2ⁿ yields the exact integer histogram. The implementation checks divisibility and nonnegativity. Direct enumeration provides a second algorithm with the same mathematical output.

Sparse time is O(|A||B|) plus sorting the output; dense time is O(n 2ⁿ), space O(2ⁿ). Python integers avoid fixed-width overflow. The auto selector is a heuristic, not a performance theorem.

## Quotient cover

XOR elimination gives a basis with unique pivot bits, each zero in all other rows. Removing pivot bits from v yields its unique representative modulo the subspace H: two vectors have equal reduced representatives exactly when their difference belongs to H. The distinct representatives from A therefore index precisely the cosets of H intersecting A. Every cover by H-cosets must include these cosets. Their union has size (# representatives)·2^rank(H). For nonempty A, its affine span is a₀ + span{a+a₀ : a ∈ A}; translating by a₀ does not change the direction space.

## Small exact search

Enumerate pivot positions for a rank-r reduced basis. Each row has its pivot as highest nonzero bit, and nonpivot bits below that pivot can be chosen freely. All other pivot positions are zero. This enumerates each subspace once by uniqueness of reduced row echelon form. Evaluate every candidate and minimize coset count; ties use lexicographic order on the descending pivot basis. The count is the Gaussian binomial coefficient ∏_{i=0}^{r-1}(2ⁿ-2ⁱ)/(2ʳ-2ⁱ). Tests compare enumeration with this count and independently enumerate spans in small dimensions.

These are standard elementary finite-group identities, not a new result on PFR or a formalized proof. For background see Tao and Vu, *Additive Combinatorics*, Cambridge University Press, 2006.
