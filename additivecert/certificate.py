"""Portable v1 JSON records; verification recomputes, not a formal proof."""
from .core import points, statistics, quotient_cover, optimal_cover, affine_span

SCHEMA='additivecert/v1'


def make_certificate(n,A,B=None,generators=None,rank=None,method='auto'):
    if generators is not None and rank is not None:
        raise ValueError('choose generators or rank, not both')
    a=points(n,A); b=a if B is None else points(n,B)
    result={'schema':SCHEMA,'dimension':n,'A':list(a),'B':list(b),
            'statistics':statistics(n,a,b,method),'affine_span_A':affine_span(n,a)}
    if generators is not None: result['cover']=quotient_cover(n,a,generators)
    if rank is not None: result['cover']=optimal_cover(n,a,rank)
    return result


def verify_certificate(record,method='auto'):
    """Return False for invalid/tampered records; bounded by core limits."""
    try:
        if not isinstance(record,dict) or record.get('schema')!=SCHEMA: return False
        n,a,b=record['dimension'],record['A'],record['B']
        cover=record.get('cover')
        kwargs={}
        if cover is not None:
            if not isinstance(cover,dict): return False
            if cover.get('optimality')=='exhaustive': kwargs['rank']=cover['rank']
            else: kwargs['generators']=cover['basis']
        expected=make_certificate(n,a,b,method=method,**kwargs)
        # Strict JSON comparison avoids Python's True == 1 and 1.0 == 1.
        import json
        return json.dumps(expected,sort_keys=True,allow_nan=False)==json.dumps(record,sort_keys=True,allow_nan=False)
    except (KeyError,ValueError,TypeError,OverflowError,ArithmeticError):
        return False
