"""Command line interface for JSON analysis and verification."""

import argparse
import json
import sys
from io import StringIO
from pathlib import Path

from .certificate import make_certificate, verify_certificate

MAX_JSON_BYTES = 16_000_000


def _unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def _reject_constant(token):
    raise ValueError(f"invalid JSON constant {token}")


def load(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_JSON_BYTES + 1)
    if len(raw) > MAX_JSON_BYTES:
        raise ValueError(f"JSON input exceeds {MAX_JSON_BYTES} bytes")
    return json.loads(
        raw.decode("utf-8"),
        object_pairs_hook=_unique_object,
        parse_constant=_reject_constant,
    )


def _analyze(data, method):
    if not isinstance(data, dict) or not {"A", "dimension"} <= data.keys():
        raise ValueError("expected an object with dimension and A")
    unknown = data.keys() - {"A", "B", "dimension", "generators", "rank"}
    if unknown:
        raise ValueError(f"unknown input field {min(unknown)!r}")
    for key in ("A", "B", "generators"):
        if key in data and not isinstance(data[key], list):
            raise ValueError(f"{key} must be an array")
    if "rank" in data and type(data["rank"]) is not int:
        raise ValueError("rank must be an integer")
    return make_certificate(
        data["dimension"],
        data["A"],
        data.get("B"),
        data.get("generators"),
        data.get("rank"),
        method,
    )


def _encode(record):
    # Never emit a certificate that exceeds the verifier's input limit.
    # ensure_ascii=True makes the character and UTF-8 byte counts identical.
    for indent in (2, None):
        encoder = json.JSONEncoder(
            indent=indent, sort_keys=True, separators=(",", ": " if indent else ":")
        )
        output = StringIO()
        for chunk in encoder.iterencode(record):
            if output.tell() + len(chunk) + 1 > MAX_JSON_BYTES:
                break
            output.write(chunk)
        else:
            return output.getvalue() + "\n"
    raise ValueError(f"certificate exceeds {MAX_JSON_BYTES} bytes; use the Python API")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Exact finite additive combinatorics certificates"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)
    analyze = sub.add_parser("analyze", help="compute a certificate from JSON input")
    analyze.add_argument("input")
    analyze.add_argument("-o", "--output")
    verify = sub.add_parser("verify", help="recompute a JSON certificate")
    verify.add_argument("certificate")
    for command in (analyze, verify):
        command.add_argument(
            "--method", choices=["auto", "sparse", "walsh"], default="auto"
        )
    args = parser.parse_args(argv)
    try:
        if args.cmd == "verify":
            ok = verify_certificate(load(args.certificate), args.method)
            print("VALID" if ok else "INVALID")
            return 0 if ok else 1
        text = _encode(_analyze(load(args.input), args.method))
        if args.output:
            Path(args.output).write_text(text, encoding="utf-8", newline="\n")
        else:
            sys.stdout.write(text)
        return 0
    except (OSError, ValueError, RecursionError, ArithmeticError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
