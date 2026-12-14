import copy
import itertools
import random
import unittest
from collections import Counter
from fractions import Fraction

from additivecert import (
    affine_span,
    basis,
    convolution,
    fwht,
    make_certificate,
    optimal_cover,
    quotient_cover,
    statistics,
    subspaces,
    verify_certificate,
)


def span(b):
    s = {0}
    for x in b:
        s |= {x ^ y for y in s}
    return s


class ExactTests(unittest.TestCase):
    def test_all_pairs_f2_3(self):
        sets = [tuple(i for i in range(8) if mask >> i & 1) for mask in range(256)]
        for a in sets:
            for b in sets:
                expected = Counter(x ^ y for x in a for y in b)
                self.assertEqual(convolution(3, a, b, "walsh"), expected)
                self.assertEqual(convolution(3, a, b, "sparse"), expected)

    def test_energy_quadruples(self):
        for mask in range(256):
            a = [i for i in range(8) if mask >> i & 1]
            e = sum(x ^ y == z ^ w for x, y, z, w in itertools.product(a, repeat=4))
            s = statistics(3, a)
            self.assertEqual(s["energy"], e)
            self.assertEqual(s["pair_count"], len(a) ** 2)
            self.assertEqual(
                s["collision_probability"], str(Fraction(e, len(a) ** 4)) if a else None
            )

    def test_subspace_counts(self):
        for n in range(7):
            for r in range(n + 1):
                bs = list(subspaces(n, r))
                ss = {frozenset(span(b)) for b in bs}
                num = den = 1
                for i in range(r):
                    num *= 2**n - 2**i
                    den *= 2**r - 2**i
                self.assertEqual(len(ss), num // den)
                self.assertEqual(len(bs), len(ss))
                for b in bs:
                    self.assertEqual(basis(n, b), b)

    def test_optimal_against_brute(self):
        for n in range(1, 4):
            N = 1 << n
            for r in range(n + 1):
                # Independently enumerate spans of all r-tuples.
                hs = {
                    frozenset(span(b))
                    for b in itertools.combinations(range(1, N), r)
                    if len(span(b)) == 1 << r
                }
                for mask in range(1 << N):
                    a = {i for i in range(N) if mask >> i & 1}
                    count = min(
                        len({frozenset(x ^ y for y in h) for x in a}) for h in hs
                    )
                    result = optimal_cover(n, a, r)
                    self.assertEqual(result["coset_count"], count)
                    self.assertEqual(result["subspaces_examined"], len(hs))

    def test_affine_and_quotient(self):
        rng = random.Random(78)
        for n in range(1, 10):
            for _ in range(30):
                a = rng.sample(range(1 << n), min(15, 1 << n))
                gens = [rng.randrange(1 << n) for _ in range(4)]
                b = affine_span(n, a)
                self.assertTrue(
                    set(a) <= {b["representative"] ^ x for x in span(b["basis"])}
                )
                c = quotient_cover(n, a, gens)
                h = span(gens)
                self.assertEqual(
                    c["coset_count"], len({frozenset(x ^ y for y in h) for x in a})
                )
                self.assertEqual(c["cover_size"], len(c["representatives"]) * len(h))

    def test_transform_involution(self):
        for n in range(10):
            a = [i - 7 for i in range(1 << n)]
            self.assertEqual(fwht(fwht(a)), [x * len(a) for x in a])

    def test_certificate_tampering(self):
        for kwargs in ({}, {"rank": 2}, {"generators": [1, 4]}):
            cert = make_certificate(4, [1, 3, 5], [0, 2, 4], **kwargs)
            self.assertTrue(verify_certificate(cert, "sparse"))
            self.assertTrue(verify_certificate(cert, "walsh"))
            bad = copy.deepcopy(cert)
            bad["statistics"]["energy"] += 1
            self.assertFalse(verify_certificate(bad))
            bad = copy.deepcopy(cert)
            bad["A"].append(16)
            self.assertFalse(verify_certificate(bad))
            bad = copy.deepcopy(cert)
            bad["statistics"]["a_size"] = 3.0
            self.assertFalse(verify_certificate(bad))
            if "cover" in cert:
                bad = copy.deepcopy(cert)
                bad["cover"]["coset_count"] += 1
                self.assertFalse(verify_certificate(bad))
        self.assertFalse(verify_certificate(None))

    def test_validation(self):
        for a in ([-1], [16], [True], [1.0]):
            with self.assertRaises(ValueError):
                statistics(4, a)
        with self.assertRaises(ValueError):
            statistics(-1, [])
        with self.assertRaises(ValueError):
            optimal_cover(7, [1], 1)
        with self.assertRaises(ValueError):
            convolution(19, [1], [1], "walsh")
        with self.assertRaises(ValueError):
            fwht([1, 2, 3])
        self.assertEqual(statistics(0, [0])["energy"], 1)
        self.assertEqual(statistics(4, [1, 1])["a_size"], 1)
        self.assertIsNone(affine_span(3, []))


if __name__ == "__main__":
    unittest.main()
