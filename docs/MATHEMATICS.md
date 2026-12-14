# Mathematical conventions and correctness arguments

## Sets and ordered counts

A vector in V = F₂ⁿ is represented by an integer in [0, 2ⁿ). Bit i is
coordinate i. Addition and subtraction are both XOR. At n = 0 the only
vector is 0. Repeated inputs describe the same set.

For A, B ⊆ V let r(t) count ordered pairs (a, b) in A × B with a + b = t.
Its support is A + B and its total mass is |A||B|. The mixed additive energy

```text
E(A, B) = Σ_t r(t)²
        = # {(a,b,a′,b′) ∈ A × B × A × B : a + b = a′ + b′}
        = # {(a,a′,b,b′) ∈ A² × B² : a + a′ = b + b′}.
```

The second line groups quadruples by their common sum. The third uses
characteristic two. For nonempty sets, dividing by (|A||B|)² gives the
collision probability for two independent uniform ordered pairs. For A = B
nonempty, |A + A|/|A| is the doubling constant. If either set is empty,
the histogram is empty and the energy is zero. Each ratio is null exactly
when its own denominator vanishes.

## Walsh convolution

With the dot product taken modulo two, define χₛ(x) = (−1)^(s·x) and
Hf(s) = Σₓ χₛ(x) f(x). For u ≠ 0, flipping one coordinate where u has a
one pairs opposite signs in Σₛ χₛ(u). For u = 0 the sum is N = 2ⁿ.
Expanding H²f(x) thus leaves just N f(x). Splitting each sum into two
values of one coordinate gives a sum and difference butterfly. Iterating
over the n bits computes H, including the identity when n = 0.

Since χₛ(a + b) = χₛ(a)χₛ(b), rearranging the pair sum gives
Hr = (H1_A)(H1_B) pointwise. Apply H again and divide by N to recover r.
All operations use Python integers. The inverse checks nonnegativity and
divisibility before division.

After input normalization, for k distinct sums, direct enumeration uses
expected O(|A||B| + k log(k + 1)) time including output sorting and O(k)
histogram space, assuming constant-time integer and average-case hash
operations. Dense convolution uses O((n + 1)N) time and O(N) space.
Input validation, deduplication and sorting are additional costs. Bit
complexity depends on integer widths. Automatic selection is a heuristic.

## Quotient covers and affine spans

A reduced row has its pivot at its highest set bit. Each pivot is zero in
all other rows. Elimination preserves the span since each step adds one row
to another or discards a zero row. Clearing all pivots in v by adding rows
produces a vector in v + H. Two such reduced vectors in one coset have a
difference in H with every pivot zero. Only zero has this property in H.
In fact, the reduced representative is the least integer in its coset,
since the highest bit of any nonzero element of H is a pivot and adding
that element sets this bit without changing higher bits.

Cosets partition V. A cover by H-cosets must include every coset meeting A,
and these cosets suffice. Thus the number of distinct representatives is
minimal for fixed H. For rank r their union has size 2ʳ times this count,
including size zero for empty A. The representatives need not belong to A.

For nonempty A, choose a₀ ∈ A. The translate a₀ + span{a + a₀ : a ∈ A}
contains A. Every affine space containing A must contain a₀ and all the
displayed differences in its direction space, hence contains this translate.
The implementation returns its reduced representative and direction basis.
It returns null for empty A by convention.

## Exhaustive fixed-rank optimization

Choose r pivot positions. Each row has zeros above its pivot and in every
other pivot column. Each lower nonpivot bit is free. This produces exactly
the reduced row forms and each subspace has a unique such form in the
chosen coordinate order. The number of candidates is

```text
G(n,r) = ∏_{i=0}^{r−1} ( (2ⁿ − 2ⁱ) / (2ʳ − 2ⁱ) ).
```

The numerator counts ordered independent r-tuples, since i independent
vectors span 2ⁱ points. The denominator counts ordered bases per subspace.
The empty product is one. The search evaluates G(n,r) covers, keeping the
minimum by coset count and then lexicographically by the tuple of rows in
descending pivot order. The restriction n ≤ 6 keeps this enumeration small.
A specified cover makes no optimality claim over other subspaces.

These elementary arguments justify the algorithms. They do not constitute a
machine-checked proof of the implementation. For background see Terence Tao
and Van Vu, *Additive Combinatorics*, Cambridge University Press, 2006.
