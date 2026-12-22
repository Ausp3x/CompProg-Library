"""Search against exhaustive monotone arrays, brute-force minima and analytic roots.

Quick exhausts small endpoints and unimodal arrays through length 6, then 100
random cases. Full covers length 8 and 3000 random cases; stress covers length 9
and 30000 cases. All modes test full signed endpoints and finite-double extremes,
subnormals, adjacent points, precision/call bounds, and every public API:
geometric bisection on analytic thresholds from denorm_min to DBL_MAX in both
signs and orientations, bit-pattern bisection across zero against an
arithmetic IEEE ordinal, Brent minimization on V shapes, plateaus, endpoint and
smooth minima, plus per-random-case geometric, piecewise-linear, grid and convex
checks, stopping-reason and tie-rule checks, and Brent probe traces against an
independent Numerical Recipes reference (random traces in every mode). The
derivative Brent (dbrent) gets the same corpora with an analytic derivative or a
deterministic stand-in: its f and df call sequence and result against a Numerical
Recipes dbrent reference, contract checks (interior paired calls, call count,
least probe, bracket meeting the minimizers), wrong derivatives, the Brent
boundary intervals, limits and tolerances, and smooth minima with their f-call
counts against Brent.
The searches on values run against linear scans on every small sorted, rotated and
mountain array, and the searches of a local extremum (linear, cyclic, on a grid)
against its definition on every small array or grid of any shape, each at both ends
of the signed domain, on implicit functions over all of it, with its bound on the
calls of f and with every index checked; generic callables pin the index type, and the
optimized build checks that violated preconditions still end; larger lengths in full and stress. Printing
of RealSearchResult is compared with literal text. Full and stress use optimized,
checked and ASan/UBSan builds, and an optimized -march=native build where the CPU has
FMA (contracted std::lerp, as on AtCoder).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _00_contest_runner import main

if __name__ == '__main__':
    raise SystemExit(main('002-search_algorithms', [
        'first-order', 'last-order', 'integer-order', 'fib-order', 'binary-iterations',
        'ternary-iterations', 'golden-iterations', 'binary-infinite',
        'ternary-nan', 'golden-infinite', 'ternary-order', 'golden-order',
        'negative-absolute', 'negative-relative', 'infinite-tolerance', 'nan-tolerance',
        'geometric-zero', 'geometric-sign', 'geometric-sign-reversed', 'geometric-infinite', 'bits-infinite', 'bits-nan-tolerance', 'brent-order', 'brent-iterations',
        'brent-infinite', 'brent-nan-tolerance', 'dbrent-order', 'dbrent-iterations',
        'dbrent-infinite', 'dbrent-nan-tolerance', 'interpolation-order', 'rotated-minimum-empty',
        'rotated-search-order', 'peak-empty', 'peak-simple-empty', 'mountain-order', 'peak2d-zero-rows', 'peak2d-zero-columns',
        'peak2d-simple-zero-rows', 'peak2d-simple-zero-columns', 'peak-cyclic-zero', 'extrema-cyclic-zero'], native=True))
