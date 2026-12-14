# AdditiveCert

AdditiveCert computes exact sumsets, additive energy and coset covers in binary
vector spaces. It records the inputs and results in JSON so you can repeat a
calculation or check it with a different convolution algorithm.

## Quick start

From a checkout with Python 3.10 or newer, preferably in a virtual environment:

```sh
python -m pip install .
additivecert analyze examples/sample.json --method walsh -o certificate.json
additivecert verify certificate.json --method sparse
```

There are no third-party runtime dependencies. You can also run
`python -m additivecert` directly from the checkout.

The [sample](examples/sample.json) asks for an optimal rank-two cover:

```json
{"dimension": 4, "A": [0, 1, 2, 3, 8, 9], "rank": 2}
```

The [record](examples/sample_certificate.json) gives eight distinct sums,
36 ordered pairs, energy 168 and collision probability 7/54. The chosen
subspace has basis `[2, 1]`. Its two cosets with representatives 0 and 8
cover the six points. Each coset holds only four points, so one cannot suffice.

## Python API

```python
from additivecert import make_certificate, optimal_cover, statistics, verify_certificate

A = [0, 1, 2, 3, 8, 9]
s = statistics(4, A)
assert (s["sumset_size"], s["energy"]) == (8, 168)
assert optimal_cover(4, A, 2)["coset_count"] == 2
record = make_certificate(4, A, rank=2, method="walsh")
assert verify_certificate(record, method="sparse")
```

The package also exports `convolution`, `fwht`, `basis`, `affine_span`,
`quotient_cover` and `subspaces`. See the [mathematics](docs/MATHEMATICS.md)
for conventions, proofs of the identities used and complexity.

## Input and verification

Use a UTF-8 JSON object. Field names must be unique. Unknown fields, null
inputs, floating-point values and booleans are rejected.

| Field | Meaning |
| --- | --- |
| `dimension` | Required integer n from 0 through 256. |
| `A` | Required array of integer vectors from 0 through 2ⁿ − 1. |
| `B` | Optional array of vectors. Omit to use A. An empty array means the empty set. |
| `generators` | Optional array spanning a subspace H. Compute the H-cosets meeting A. |
| `rank` | Optional integer r with 0 ≤ r ≤ n ≤ 6. Minimize the coset count over all rank-r subspaces. |

Use at most one of `generators` and `rank`. Addition is bitwise XOR.
Points are sorted and deduplicated. The `additivecert/v1` record contains
both sets, statistics including sorted nonzero `[sum, count]` pairs, the
affine span of A and any requested cover. Ratios are reduced rational strings.
Undefined ratios and the affine span of the empty set are JSON null. Use a
reader that preserves arbitrary-size integers.

Verification recomputes a canonical record from its own inputs. For a specified
cover it uses the recorded basis. For an exhaustive cover it repeats the entire
search. A consistent change of inputs and outputs, or removal of an optional
cover, can yield another valid record. Compare the inputs and requested cover
with your original problem separately. Verification provides no authentication,
formal proof or guarantee about unrelated mathematical claims.

- CLI exit code 0 indicates success (`VALID` for verification), 1 means a
  decoded record is `INVALID`, and 2 indicates a usage, I/O, parsing or
  computation error. A limit error gives no verdict.
- In Python, `verify_certificate` returns a boolean for decoded records and
  raises `ComputationLimitError` (a `ValueError`) if the method exceeds its
  budget. An unknown method raises `ValueError`.

## Limits

- `sparse` permits at most 4,000,000 ordered pairs. `walsh` requires n ≤ 18.
  `auto` chooses a feasible method when available. Standalone `fwht` takes
  any nonempty power-of-two length array of integers.
- The CLI accepts at most 16,000,000 bytes per JSON file and uses compact
  output when necessary. Larger records require the Python API. Memory use
  can substantially exceed the file size, especially for sparse histograms.
  Use resource isolation before processing untrusted inputs.
- Fixed-rank optimization is exhaustive and restricted to n ≤ 6.
  The algorithms apply to binary vector spaces only.

## Development

Run `python -m unittest discover -s tests -v` from the checkout.
See [validation and audit](docs/VALIDATION.md), [contributing](CONTRIBUTING.md),
[changes](CHANGELOG.md) and the [roadmap](docs/ROADMAP.md).

## License

[MIT](LICENSE), © 2026 AdditiveCert contributors.
