# Local validation (2026-12-14)

Environment: Python 3.13.5, Linux. All eight unittest methods passed. Coverage includes 65,536 ordered pairs of subsets of F₂³ compared across direct counting and FWHT; 256 subsets independently checked by ordered quadruple enumeration; subspace counts for every rank in dimensions 0–6; exhaustive cover minima against independent span enumeration in dimensions 1–3; 270 seeded affine/quotient cases; transform involution; tampered records and malformed input.

The wheel built successfully using local setuptools (`pip wheel . --no-build-isolation --no-deps`). It was installed in a fresh virtual environment, and the installed CLI generated a sample certificate using Walsh convolution, which verified with direct enumeration. The example certificate is in `examples/sample_certificate.json`.

Remote CI, Python versions 3.10–3.12, external users, independent code review and formal proofs have not yet been verified. The finite test corpus is not a real-world usage metric.
