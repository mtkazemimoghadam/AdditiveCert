"""Exact finite additive combinatorics tools."""

from .certificate import make_certificate, verify_certificate
from .core import (
    ComputationLimitError,
    affine_span,
    basis,
    convolution,
    fwht,
    optimal_cover,
    quotient_cover,
    statistics,
    subspaces,
)

__version__ = "0.1.0"
__all__ = [
    "ComputationLimitError",
    "affine_span",
    "basis",
    "convolution",
    "fwht",
    "make_certificate",
    "optimal_cover",
    "quotient_cover",
    "statistics",
    "subspaces",
    "verify_certificate",
]
