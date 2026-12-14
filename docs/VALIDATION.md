# AdditiveCert 0.1.0 audit and validation

## Scope and findings

The audit compared the formulas in [MATHEMATICS.md](MATHEMATICS.md) with
the implementation and tested finite cases against alternative constructions.
No discrepancy was found in the ordered counts, Walsh normalization, mixed
energy, elimination or fixed-rank search in this review. The complexity
discussion now separates normalization, output sorting and integer costs.

The original eight tests passed, but several errors were reproducible outside
that suite. These changes preserve the sample v1 record.

| Finding in the imported project | Correction |
| --- | --- |
| Unknown fields such as `rnak` silently lost the requested search. Duplicate JSON keys took the last value. Empty strings and objects could stand in for arrays. | Validate field names and JSON types, reject duplicate keys at all levels and distinguish omitted fields from explicit nulls. |
| A valid sparse record in dimension 19 produced `INVALID` when Walsh verification exceeded its limit. | Report unavailable computations separately. Explicit Walsh requests enforce the dimension limit even for empty sets. |
| Comparing serialized JSON accepted Python tuples as lists. | Compare decoded types and values recursively against the expected structure. |
| The CLI could generate a record larger than its own input limit. A file size check before reading did not bound the actual read. | Bound the read, try compact output when necessary and reject oversized records before writing. |
| Tests run in the checkout could import the source tree even if the wheel was incomplete. | Build the wheel from the source distribution and run CI outside the checkout using the installed package and entry point. |

## Reproducible checks

Run `python -m unittest discover -s tests -v` from the project root.
The suite includes the following comparisons.

- Compare both convolution methods against direct pair counting on all
  65,536 ordered pairs of subsets of F₂³. Enumerate ordered quadruples for
  each of the 256 individual subsets. Check mixed energy by independently
  counting equal differences for all pairs of subsets of F₂².
- Evaluate character sums directly on signed integer inputs and check
  transform involution. Exercise the exact sparse budget and the automatic
  fallback to Walsh at dimension 18.
- Check distinct spans against Gaussian binomial counts for all ranks
  through dimension six. Independently generate subspaces by XOR closure
  tests on subsets through dimension three. Compare minimum coset members,
  union sizes, optimal ties and smallest containing affine spaces for every
  input set in those dimensions.
- Check empty and singleton cases, 256-bit vectors, deterministic records,
  a false optimality claim, malformed requests, changed values and types,
  CLI exit codes, file limits and the checked-in example.

## Local observations, 2026-12-14

All 21 unittest methods passed on Linux in separate installed-wheel
environments using CPython 3.10.22, 3.11.18, 3.12.14, 3.13.5, 3.14.10 and
3.15.2. Each installation passed `pip check`. The CLI generated the sample
with Walsh convolution, matched the checked-in JSON byte for byte and
verified it with sparse convolution. See [CONTRIBUTING.md](../CONTRIBUTING.md)
for the installation check.

Two additional CLI checks on CPython 3.12.14 used larger inputs outside the
regular test suite.

1. For A = B = F₂¹⁸, compact output verified successfully. All N = 2¹⁸ sums
   had multiplicity N, energy was N³ and the collision probability was 1/N.
2. In dimension 22, take A = {0, ..., 1999} and B = {2048x : x ∈ A}.
   The low and high bits are disjoint, giving 4,000,000 distinct sums.
   The CLI returned error code 2 for excessive output size and created no file.

These are finite local observations. The verifier shares code with the
generator. Cross-checking convolution methods does not independently check
the whole package. For hosted results, inspect the Actions run for the
specific commit under review.
