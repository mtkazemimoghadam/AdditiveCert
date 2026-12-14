import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from additivecert import ComputationLimitError, make_certificate, verify_certificate
from additivecert.__main__ import main

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class RecordTests(unittest.TestCase):
    def test_canonical_types_and_values(self):
        cert = make_certificate(3, [3, 2, 2], [], generators=[3, 1, 2])
        self.assertEqual(cert["A"], [2, 3])
        self.assertEqual(cert["B"], [])
        self.assertTrue(verify_certificate(json.loads(json.dumps(cert))))
        for changes in [
            {"unknown": 0},
            {"A": [3, 2]},
            {"A": [2, 2, 3]},
            {"A": (2, 3)},
            {"schema": "additivecert/v2"},
            {"B": None},
            {"cover": None},
            {"affine_span_A": {**cert["affine_span_A"], "dimension": True}},
            {"cover": {**cert["cover"], "representatives": [False]}},
            {"cover": {**cert["cover"], "basis": [1, 2]}},
        ]:
            self.assertFalse(verify_certificate({**cert, **changes}), changes)

    def test_false_optimality(self):
        record = make_certificate(3, [0, 1], generators=[2])
        self.assertTrue(verify_certificate(record))
        record["cover"].update(optimality="exhaustive", subspaces_examined=7)
        self.assertFalse(verify_certificate(record))

    def test_verification_limits(self):
        cert = make_certificate(19, [1])
        self.assertTrue(verify_certificate(cert))
        with self.assertRaises(ComputationLimitError):
            verify_certificate(cert, method="walsh")
        with self.assertRaises(ValueError):
            verify_certificate(cert, method="other")
        dense = make_certificate(12, range(2048))
        with self.assertRaises(ComputationLimitError):
            verify_certificate(dense, method="sparse")

    def test_determinism(self):
        a = [1, 1, 3, 7]
        for kwargs in ({}, {"rank": 0}, {"rank": 3}, {"generators": []}):
            cert = make_certificate(3, a, method="sparse", **kwargs)
            self.assertEqual(
                cert, make_certificate(3, reversed(a), a, method="walsh", **kwargs)
            )
            self.assertTrue(verify_certificate(cert))


class CLITests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "input.json"
        self.output = Path(directory.name) / "output.json"

    def invoke(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(list(map(str, args)))
        return code, out.getvalue(), err.getvalue()

    def test_sample_round_trip(self):
        expected = (EXAMPLES / "sample_certificate.json").read_text(encoding="utf-8")
        for method in ("sparse", "walsh", "auto"):
            args = ("analyze", EXAMPLES / "sample.json", "--method", method)
            self.assertEqual(self.invoke(*args), (0, expected, ""))
            self.assertEqual(self.invoke(*args, "-o", self.output), (0, "", ""))
            self.assertEqual(self.output.read_text(encoding="utf-8"), expected)
            self.assertEqual(
                self.invoke("verify", self.output, "--method", method),
                (0, "VALID\n", ""),
            )

    def test_bad_input(self):
        for text in [
            "[]",
            "{}",
            '{"dimension":2,"A":""}',
            '{"dimension":2,"A":{}}',
            '{"dimension":2,"A":[],"B":null}',
            '{"dimension":2,"A":[],"rank":null}',
            '{"dimension":2,"A":[],"generators":null}',
            '{"dimension":2,"A":[],"rnak":1}',
            '{"dimension":2,"A":[],"rank":1,"generators":[]}',
            '{"dimension":2,"A":[],"A":[2]}',
            '{"dimension":2,"A":[NaN]}',
            '{"dimension":2,"A":[true]}',
            '{"dimension":2,"A":[1.0]}',
            "[" * 10000 + "]" * 10000,
        ]:
            self.path.write_text(text, encoding="utf-8")
            code, out, err = self.invoke("analyze", self.path)
            self.assertEqual((code, out), (2, ""), text[:100])
            self.assertIn("error:", err)

    def test_verdicts(self):
        self.path.write_text(json.dumps(make_certificate(19, [1])), encoding="utf-8")
        self.assertEqual(
            self.invoke("verify", self.path, "--method", "walsh")[:2], (2, "")
        )
        self.path.write_text("{}", encoding="utf-8")
        self.assertEqual(self.invoke("verify", self.path), (1, "INVALID\n", ""))
        self.path.write_text('{"x":{"a":1,"a":1}}', encoding="utf-8")
        self.assertEqual(self.invoke("verify", self.path)[0], 2)

    def test_size_limit_and_compact_fallback(self):
        self.path.write_text('{"dimension":0,"A":[0]}', encoding="utf-8")
        cert = make_certificate(0, [0])
        limit = len(json.dumps(cert, separators=(",", ":"))) + 1
        with patch("additivecert.__main__.MAX_JSON_BYTES", limit):
            self.assertEqual(self.invoke("analyze", self.path, "-o", self.output)[0], 0)
            self.assertEqual(self.output.stat().st_size, limit)
            self.assertEqual(self.invoke("verify", self.output)[0], 0)
        contents = self.output.read_bytes()
        with patch("additivecert.__main__.MAX_JSON_BYTES", limit - 1):
            self.assertEqual(self.invoke("verify", self.output)[0], 2)
            self.assertEqual(self.invoke("analyze", self.path, "-o", self.output)[0], 2)
            self.assertEqual(self.output.read_bytes(), contents)
