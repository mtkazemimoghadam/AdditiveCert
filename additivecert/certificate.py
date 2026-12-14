"""Portable v1 JSON records checked by recomputation."""

from .core import (
    ComputationLimitError,
    affine_span,
    optimal_cover,
    points,
    quotient_cover,
    statistics,
)

SCHEMA = "additivecert/v1"


def make_certificate(n, A, B=None, generators=None, rank=None, method="auto"):
    """Create a canonical record, optionally with a fixed or optimal cover of A."""
    if generators is not None and rank is not None:
        raise ValueError("choose generators or rank, not both")
    a = points(n, A)
    b = a if B is None else points(n, B)
    result = {
        "schema": SCHEMA,
        "dimension": n,
        "A": list(a),
        "B": list(b),
        "statistics": statistics(n, a, b, method),
        "affine_span_A": affine_span(n, a),
    }
    if generators is not None:
        result["cover"] = quotient_cover(n, a, generators)
    if rank is not None:
        result["cover"] = optimal_cover(n, a, rank)
    return result


def _matches(expected, actual):
    # Python equates 1, 1.0 and True. JSON serialization also coerces tuples
    # to arrays. Walk only the expected schema, even for deeply nested input.
    if type(actual) is not type(expected):
        return False
    if isinstance(expected, dict):
        return expected.keys() == actual.keys() and all(
            _matches(value, actual[key]) for key, value in expected.items()
        )
    if isinstance(expected, list):
        return len(expected) == len(actual) and all(
            _matches(x, y) for x, y in zip(expected, actual)
        )
    return expected == actual


def verify_certificate(record, method="auto"):
    """Check a decoded JSON record. Raise ComputationLimitError if unable to check."""
    if method not in ("auto", "sparse", "walsh"):
        raise ValueError("unknown method")
    if type(record) is not dict or record.get("schema") != SCHEMA:
        return False
    try:
        n, a, b = record["dimension"], record["A"], record["B"]
        if type(a) is not list or type(b) is not list:
            return False
        kwargs = {}
        if "cover" in record:
            cover = record["cover"]
            if type(cover) is not dict or type(cover.get("basis")) is not list:
                return False
            if cover.get("optimality") == "exhaustive":
                kwargs["rank"] = cover["rank"]
            else:
                kwargs["generators"] = cover["basis"]
        expected = make_certificate(n, a, b, method=method, **kwargs)
    except ComputationLimitError:
        raise
    except (KeyError, ValueError, TypeError):
        return False
    return _matches(expected, record)
