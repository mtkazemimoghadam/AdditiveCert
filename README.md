# AdditiveCert

Exact, reproducible computational experiments in finite additive combinatorics over binary vector spaces. An early-stage Python research utility, not a proof assistant or a solver for the general Marton conjecture.

## What it does

- Compute XOR sumsets, ordered representation counts, additive energy, and collision probabilities using integer arithmetic.
- Cross-check direct enumeration against the fast Walsh–Hadamard transform (FWHT).
- Compute canonical XOR bases, affine spans, and exact quotient/coset covers for a supplied subspace.
- Exhaustively optimize the number of covering cosets over all subspaces of a fixed dimension for ambient dimension at most six.
- Export deterministic JSON certificates and recompute them using either convolution method. These are computational records, not independently checkable formal proofs in Lean.

Use cases include small counterexample searches, reproducible toy examples for additive combinatorics, and comparison of combinatorial and Fourier computations. No novel theorem or superiority over SageMath is claimed. No private research manuscript or unpublished proof is included.

## Quick start

Python 3.10+; no third-party runtime dependencies. From a checkout:

```sh
python -m pip install .
python -m additivecert analyze examples/sample.json -o certificate.json
python -m additivecert verify certificate.json --method sparse
python -m unittest discover -s tests -v
```

Or run the module directly from the repository without installation.

```python
from additivecert import statistics, optimal_cover, make_certificate, verify_certificate
A = [0, 1, 2, 3, 8, 9]
s = statistics(4, A)
print(s['sumset_size'], s['energy'])
print(optimal_cover(4, A, 2))
cert = make_certificate(4, A, rank=2, method='walsh')
assert verify_certificate(cert, method='sparse')
```

Input JSON accepts `dimension`, `A`, optional `B`, and either `generators` (specified subspace) or `rank` (small exhaustive search). An omitted `B` means `B=A`. Vectors are integers representing binary coordinates; addition is XOR. Duplicate input points are removed. Empty sets are supported; undefined ratios are JSON null. Ratios are reduced rational strings, not floating-point values.

## Scope and limitations

- Ambient dimension 0–256 for sparse operations; dense FWHT dimension at most 18; direct enumeration capped at 4,000,000 ordered pairs. The automatic method can switch to dense calculation when appropriate.
- Optimal cover enumerates every rank-r subspace only for ambient dimension at most six. It is deliberately exponential; no general efficient optimizer is claimed.
- The verifier recomputes results with the same package; use the alternate convolution method for independent algorithmic cross-checking. Cover optimality is re-enumerated, not certified by a short proof. It does not verify arbitrary theorems, integer lattices, or general abelian groups.
- Tests exercise finite examples; they do not prove implementation correctness or guarantee every platform. GitHub Actions is configured but remote results are not asserted.
- This is an initial release candidate; adoption, external reviews, and production readiness are not yet established.

See [mathematical conventions](docs/MATHEMATICS.md) and [roadmap](docs/ROADMAP.md). Contributions and reproducible bug reports are welcome.

## License

MIT, subject to the maintainer's approval of the proposed license before public release.
