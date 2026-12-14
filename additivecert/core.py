"""Exact arithmetic on subsets of F_2^n. Vectors are nonnegative bit masks."""

from collections import Counter
from fractions import Fraction
from itertools import combinations

MAX_DENSE_DIM = 18
MAX_SPARSE_PAIRS = 4_000_000
MAX_DIM = 256


class ComputationLimitError(ValueError):
    """The requested convolution exceeds a configured resource limit."""


def dimension(n):
    if type(n) is not int or not 0 <= n <= MAX_DIM:
        raise ValueError(f"dimension must be an integer in [0, {MAX_DIM}]")
    return n


def points(n, values):
    dimension(n)
    if isinstance(values, str):
        raise TypeError("expected an iterable of integer vectors")
    result = set()
    for v in values:
        if type(v) is not int or not 0 <= v < (1 << n):
            raise ValueError("vector outside F_2^n")
        result.add(v)
    return tuple(sorted(result))


def basis(n, values):
    """Canonical reduced XOR basis, descending pivot position."""
    rows = {}
    for v in points(n, values):
        for p in sorted(rows, reverse=True):
            if v >> p & 1:
                v ^= rows[p]
        if v:
            p = v.bit_length() - 1
            for q, row in rows.items():
                if row >> p & 1:
                    rows[q] = row ^ v
            rows[p] = v
    return tuple(rows[p] for p in sorted(rows, reverse=True))


def reduce_mod(v, rows):
    for r in rows:
        if v >> (r.bit_length() - 1) & 1:
            v ^= r
    return v


def affine_span(n, values):
    """Return the smallest affine space containing the set, or None for ∅."""
    a = points(n, values)
    if not a:
        return None
    b = basis(n, (x ^ a[0] for x in a))
    return {
        "representative": reduce_mod(a[0], b),
        "basis": list(b),
        "dimension": len(b),
    }


def quotient_cover(n, values, generators):
    """Exact distinct cosets of a specified subspace meeting A."""
    a = points(n, values)
    b = basis(n, generators)
    reps = sorted({reduce_mod(x, b) for x in a})
    return {
        "basis": list(b),
        "rank": len(b),
        "representatives": reps,
        "coset_count": len(reps),
        "cover_size": len(reps) * (1 << len(b)),
    }


def fwht(values):
    """Unnormalized integer Walsh-Hadamard transform; H^2 = length * I."""
    a = list(values)
    if not a or len(a) & (len(a) - 1) or any(type(x) is not int for x in a):
        raise ValueError("expected a nonempty power-of-two integer array")
    h = 1
    while h < len(a):
        for i in range(0, len(a), h * 2):
            for j in range(i, i + h):
                x, y = a[j], a[j + h]
                a[j], a[j + h] = x + y, x - y
        h *= 2
    return a


def convolution(n, A, B, method="auto"):
    """Return nonzero ordered XOR pair counts in increasing sum order."""
    a, b = points(n, A), points(n, B)
    return _convolution(n, a, b, method)


def _convolution(n, a, b, method):
    if method not in ("auto", "sparse", "walsh"):
        raise ValueError("unknown method")
    if method == "walsh" and n > MAX_DENSE_DIM:
        raise ComputationLimitError("dense dimension budget exceeded")
    if not a or not b:
        return {}
    pairs = len(a) * len(b)
    if method == "auto":
        dense = n <= MAX_DENSE_DIM and (
            pairs > MAX_SPARSE_PAIRS or pairs > 3 * max(n, 1) * (1 << n)
        )
        method = "walsh" if dense else "sparse"
    if method == "sparse":
        if pairs > MAX_SPARSE_PAIRS:
            raise ComputationLimitError("sparse pair budget exceeded")
        return dict(sorted(Counter(x ^ y for x in a for y in b).items()))
    N = 1 << n
    aa, bb = [0] * N, [0] * N
    for x in a:
        aa[x] = 1
    for x in b:
        bb[x] = 1
    fa, fb = fwht(aa), fwht(bb)
    raw = fwht([x * y for x, y in zip(fa, fb)])
    if any(x < 0 or x % N for x in raw):
        raise ArithmeticError("invalid inverse transform")
    return {i: x // N for i, x in enumerate(raw) if x}


def ratio(num, den):
    return str(Fraction(num, den)) if den else None


def statistics(n, A, B=None, method="auto"):
    """Compute exact set statistics, with reduced strings for defined ratios."""
    a = points(n, A)
    b = a if B is None else points(n, B)
    hist = _convolution(n, a, b, method)
    energy = sum(v * v for v in hist.values())
    return {
        "a_size": len(a),
        "b_size": len(b),
        "sumset_size": len(hist),
        "pair_count": len(a) * len(b),
        "energy": energy,
        "collision_probability": ratio(energy, (len(a) * len(b)) ** 2),
        "sumset_over_a": ratio(len(hist), len(a)),
        "sumset_over_b": ratio(len(hist), len(b)),
        "histogram": [[k, v] for k, v in hist.items()],
    }


def subspaces(n, rank):
    """Exhaustively enumerate canonical subspaces; intentionally small n only."""
    dimension(n)
    if n > 6 or type(rank) is not int or not 0 <= rank <= n:
        raise ValueError("exhaustive search requires 0 <= rank <= dimension <= 6")
    # Every reduced row-echelon basis has unique pivot columns.
    for pivots in combinations(range(n), rank):
        pivotset = set(pivots)
        free = [
            (i, j) for i, p in enumerate(pivots) for j in range(p) if j not in pivotset
        ]
        for mask in range(1 << len(free)):
            rows = [1 << p for p in pivots]
            for k, (i, j) in enumerate(free):
                if mask >> k & 1:
                    rows[i] |= 1 << j
            yield tuple(reversed(rows))


def optimal_cover(n, A, rank):
    """Minimize number of cosets over all rank-r subspaces of F_2^n, n<=6."""
    a = points(n, A)
    best = None
    count = 0
    for b in subspaces(n, rank):
        count += 1
        c = quotient_cover(n, a, b)
        key = (c["coset_count"], tuple(c["basis"]))
        if best is None or key < best[0]:
            best = (key, c)
    return {**best[1], "subspaces_examined": count, "optimality": "exhaustive"}
