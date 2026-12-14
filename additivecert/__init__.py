"""Exact finite additive combinatorics tools."""
from .core import (basis, affine_span, quotient_cover, fwht, convolution,
                   statistics, subspaces, optimal_cover)
from .certificate import make_certificate, verify_certificate
__version__='0.1.0'
