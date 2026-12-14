"""Independent finite models and boundary checks for the mathematical routines."""

import itertools
import unittest
from fractions import Fraction

from additivecert import (
    ComputationLimitError,
    affine_span,
    basis,
    convolution,
    fwht,
    optimal_cover,
    quotient_cover,
    statistics,
)


def subsets(size):
    for mask in range(1 << size):
        yield {x for x in range(size) if mask >> x & 1}


def canonical_rows(h):
    # The least vector of each nonempty highest-bit class is the reduced row.
    lengths = sorted({x.bit_length() for x in h if x}, reverse=True)
    return [min(x for x in h if x.bit_length() == length) for length in lengths]


class MathematicalChecks(unittest.TestCase):
    def test_cosets_and_minimal_affine_spans(self):
        # Recognize subspaces by closure alone, independently of row reduction.
        for n in range(4):
            size = 1 << n
            spaces = [
                h
                for h in subsets(size)
                if 0 in h and all(x ^ y in h for x in h for y in h)
            ]
            for a in subsets(size):
                candidates = {r: [] for r in range(n + 1)}
                containing = []
                for h in spaces:
                    rank = len(h).bit_length() - 1
                    rows = canonical_rows(h)
                    reps = sorted({min(x ^ y for y in h) for x in a})
                    cover = quotient_cover(n, a, sorted(h))
                    self.assertEqual(
                        cover,
                        {
                            "basis": rows,
                            "rank": rank,
                            "representatives": reps,
                            "coset_count": len(reps),
                            "cover_size": len(reps) * len(h),
                        },
                    )
                    candidates[rank].append((len(reps), rows, reps))
                    if len(reps) == 1:
                        containing.append((rank, rows, reps[0]))
                for rank, choices in candidates.items():
                    result = optimal_cover(n, a, rank)
                    self.assertEqual(
                        (
                            result["coset_count"],
                            result["basis"],
                            result["representatives"],
                        ),
                        min(choices),
                    )
                if not a:
                    self.assertIsNone(affine_span(n, a))
                else:
                    rank, rows, rep = min(containing)
                    self.assertEqual(
                        affine_span(n, a),
                        {
                            "dimension": rank,
                            "basis": rows,
                            "representative": rep,
                        },
                    )

    def test_character_definition(self):
        for n in range(8):
            f = [(-1) ** x * (2**96 + x**3) for x in range(1 << n)]
            expected = [
                sum((-1) ** ((s & x).bit_count()) * y for x, y in enumerate(f))
                for s in range(len(f))
            ]
            self.assertEqual(fwht(f), expected)

    def test_mixed_energy_and_ratios(self):
        for a, b in itertools.product(subsets(4), repeat=2):
            s = statistics(2, a, b)
            # Equivalent difference count, without using the sum histogram.
            energy = sum(
                x ^ y == z ^ w
                for x, y in itertools.product(a, repeat=2)
                for z, w in itertools.product(b, repeat=2)
            )
            sums = {x ^ y for x in a for y in b}
            pairs = len(a) * len(b)
            self.assertEqual(s["energy"], energy)
            self.assertEqual(s["pair_count"], pairs)
            self.assertEqual(s["sumset_size"], len(sums))
            self.assertEqual(
                s["collision_probability"],
                str(Fraction(energy, pairs**2)) if pairs else None,
            )
            for key, values in (("sumset_over_a", a), ("sumset_over_b", b)):
                self.assertEqual(
                    s[key], str(Fraction(len(sums), len(values))) if values else None
                )
            self.assertEqual(sum(v for _, v in s["histogram"]), pairs)

    def test_extreme_dimensions(self):
        top = 1 << 255
        end = 2**256 - 1
        self.assertEqual(basis(256, [top, end, end, 0]), (top, top - 1))
        self.assertEqual(convolution(256, [end, 0], [top]), {top - 1: 1, top: 1})
        rows = [1 << i for i in range(256)]
        self.assertEqual(quotient_cover(256, [end], rows)["cover_size"], 2**256)
        for n, a in [(257, []), (True, [1]), (256, [end + 1]), (0, [1])]:
            with self.assertRaises(ValueError):
                statistics(n, a)

    def test_computation_limits(self):
        # At n=18 even 2048² pairs are below the heuristic's dense threshold.
        # The pair budget must force Walsh, with each subgroup sum equally likely.
        h = range(2048)
        self.assertEqual(convolution(18, h, h), dict.fromkeys(h, len(h)))
        with self.assertRaises(ComputationLimitError):
            convolution(18, h, h, "sparse")
        with self.assertRaises(ComputationLimitError):
            convolution(19, h, h)
        with self.assertRaises(ComputationLimitError):
            convolution(19, [], [], "walsh")
        self.assertEqual(convolution(19, range(2000), range(2000), "sparse")[0], 2000)
