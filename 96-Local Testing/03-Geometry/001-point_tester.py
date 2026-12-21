#!/usr/bin/env python3
"""Independent exact, exhaustive ordering and floating primitive checks."""
from fractions import Fraction
import math
import os
from pathlib import Path
import random
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _00_contest_runner import main


def option(name, fallback):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else fallback


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def difference(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    if len(a) == 2:
        return a[0] * b[1] - a[1] * b[0]
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def fixtures(path, mode, seed):
    """Python's arbitrary precision checks widening independently of C++ lll."""
    rng = random.Random(seed)
    count = {'quick': 100, 'full': 3000, 'stress': 15000}[mode]
    with path.open('w') as out:
        def emit2(a, b, c):
            delta = difference(a, b)
            det = cross(difference(b, a), difference(c, a))
            values = [2, *a, *b, *c, dot(a, b), cross(a, b), dot(a, a),
                      dot(delta, delta), (det > 0) - (det < 0)]
            out.write(' '.join(map(str, values)) + '\n')

        def emit3(a, b, c, d):
            delta = difference(a, b)
            values = [3, *a, *b, *c, *d, dot(a, b), *cross(a, b), dot(a, a),
                      dot(delta, delta), dot(a, cross(b, c)),
                      dot(difference(b, a), cross(difference(c, a), difference(d, a)))]
            out.write(' '.join(map(str, values)) + '\n')

        for scale in [0, 1, 999999999, 1000000000, 2**31 - 1]:
            for sign in [-1, 1]:
                x = scale * sign
                emit2((x, -x), (-x, x), (x, x))
                emit3((x, x, x), (-x, x, x), (x, -x, x), (x, x, -x))
        emit2((-2**63, 0), (0, 0), (0, 1))
        emit3((-2**63, 0, 0), (0, 0, 0), (0, 1, 0), (0, 0, 1))
        for _ in range(count):
            def point(n):
                return tuple(rng.randint(-10**9, 10**9) for _ in range(n))
            emit2(point(2), point(2), point(2))
            emit3(point(3), point(3), point(3), point(3))
        signed = [(0.0, 0.0), (-0.0, 0.0), (0.0, -0.0), (-0.0, -0.0), (1.0, -0.0), (1.0, 0.0), (-1.0, 0.0),
                  (-1.0, -0.0), (-0.0, 1.0), (0.0, 1.0), (-0.0, -1.0), (0.0, -1.0), (2.0, -0.0), (-3.0, -0.0)]
        for _ in range(8):
            rng.shuffle(signed)
            approx(out, signed)
        for _ in range({'quick': 40, 'full': 600, 'stress': 4000}[mode]):
            approx(out, approx_points(rng))
        for a, b in [((2**62, -2**62), (-2**62, 2**62)), ((2**62, 2**62), (2**62, 2**62)), ((-2**62, 1), (0, 0)), ((5, -7), (0, -3))]:
            complex_record(out, 64, a, b)
        complex_record(out, 32, (2**31 - 1, -(2**31 - 1)), (-(2**31 - 1), -(2**31 - 1)))
        complex_record(out, 8, (-127, 127), (127, 127))
        for _ in range(count):
            for width, bound in [(8, 127), (32, 2**31 - 1), (64, 2**62)]:
                def vector():
                    return (rng.randint(-bound, bound), rng.randint(-bound, bound)) if rng.random() < 0.9 else (rng.randint(-2, 2), rng.randint(-2, 2))
                complex_record(out, width, vector(), vector())
            for _ in range(2):
                angle_record(out, *angle_vectors(rng))
            parallel3_record(out, rng)


def decimal(q):
    """q to 30 significant digits, so strtold reads it within 10^-29 relative of the exact quotient."""
    if q == 0:
        return '0'
    sign, q = '-' if q < 0 else '', abs(q)
    k = len(str(q.numerator)) - len(str(q.denominator))
    while q >= Fraction(10) ** k:
        k += 1
    while q < Fraction(10) ** (k - 1):
        k -= 1
    return f'{sign}{round(q * Fraction(10) ** (30 - k))}e{k - 30}'


def complex_record(out, width, a, b):
    """Record: 5 width a b, the big-integer complex product, then the exact quotient a / b in decimal (none for b = 0)."""
    product = (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])
    if b == (0, 0):
        quotient = ['none', 'none']
    else:
        n = b[0] ** 2 + b[1] ** 2
        quotient = [decimal(Fraction(a[0] * b[0] + a[1] * b[1], n)), decimal(Fraction(a[1] * b[0] - a[0] * b[1], n))]
    out.write(' '.join(map(str, [5, width, *a, *b, *product, *quotient])) + '\n')


def pseudo(v):
    """Exact diamond pseudo-angle in [0, 4) of v != 0: monotone in its CCW angle from +x, no atan2 and no cross product."""
    x, y = v
    if x > 0 and y >= 0:
        return Fraction(y, x + y)
    if x <= 0 and y > 0:
        return 1 + Fraction(-x, y - x)
    if x < 0 and y <= 0:
        return 2 + Fraction(-y, -x - y)
    return 3 + Fraction(x, x - y)


def turn(s, v):
    """Pseudo-angle turn from s to v in [0, 4): orders directions by CCW angle from s; 2 is the opposite direction."""
    return (pseudo(v) - pseudo(s)) % 4


def angle_vectors(rng):
    """Three vectors: random, multiples and perpendiculars of one direction, nudged multiples, small and zero up to 10^9;
    random and nudged multiples below 2^62 (the lng domain of polarLessFrom and angleBetween)."""
    d = (rng.randint(-10**4, 10**4), rng.randint(-10**4, 10**4))

    def pick():
        kind, k = rng.randrange(8), rng.choice([-1, 1]) * rng.randint(1, 10**5)
        if kind == 6:
            return (rng.randint(-2**62 + 1, 2**62 - 1), rng.randint(-2**62 + 1, 2**62 - 1))
        if kind == 7:
            k = rng.choice([-1, 1]) * rng.randint(1, (2**62 - 2) // 10**4)
            return (d[0] * k + rng.randint(-1, 1), d[1] * k + rng.randint(-1, 1))
        if kind == 0:
            return (rng.randint(-10**9, 10**9), rng.randint(-10**9, 10**9))
        if kind == 1:
            return (d[0] * k, d[1] * k)
        if kind == 2:
            return (-d[1] * k, d[0] * k)
        if kind == 3:
            return (d[0] * k + rng.randint(-1, 1), d[1] * k + rng.randint(-1, 1))
        if kind == 4:
            return (rng.randint(-2, 2), rng.randint(-2, 2))
        return (d[0] * abs(k), d[1] * abs(k))
    return pick(), pick(), pick()


def angle_record(out, s, t, p):
    """Record: 6 s t p, then parallel(s, t), sameDirection(s, t), isReflex(s, t), polarLessFrom(s, t, p) (-1 for s = 0),
    angleBetween(s, t, p) (2 when a vector is zero), all from exact pseudo-angle turns."""
    zero = (0, 0)
    nonzero = s != zero and t != zero
    parallel = not nonzero or turn(s, t) in (0, 2)
    same = nonzero and turn(s, t) == 0
    reflex = nonzero and turn(s, t) >= 2

    def key(v):
        return (0,) if v == zero else (1, turn(s, v), dot(v, v))
    less = -1 if s == zero else int(key(t) < key(p))
    if nonzero and p != zero:
        between = 0 if turn(s, p) == 0 or turn(t, p) == 0 else 1 if turn(s, p) < turn(s, t) else -1
    else:
        between = 2
    out.write(' '.join(map(str, [6, *s, *t, *p, int(parallel), int(same), int(reflex), less, between])) + '\n')


def parallel3_record(out, rng):
    """Record: 7 a b, then parallel and sameDirection by the Cauchy-Schwarz equality dot^2 = |a|^2 |b|^2, not a cross product."""
    d = tuple(rng.randint(-10**4, 10**4) for _ in range(3))

    def pick():
        kind, k = rng.randrange(4), rng.choice([-1, 1]) * rng.randint(1, 10**5)
        if kind == 0:
            return tuple(rng.randint(-10**9, 10**9) for _ in range(3))
        if kind == 1:
            return tuple(c * k for c in d)
        if kind == 2:
            return tuple(c * k + rng.randint(-1, 1) for c in d)
        return tuple(rng.randint(-1, 1) for _ in range(3))
    a, b = pick(), pick()
    parallel = dot(a, b) ** 2 == dot(a, a) * dot(b, b)
    out.write(' '.join(map(str, [7, *a, *b, int(parallel), int(parallel and dot(a, b) > 0)])) + '\n')


def approx_key(x, y):
    """Contract key: angle in (-pi, pi], y = +-0 on the axis, the zero vector at 0."""
    if y == 0:
        return 0.0 if x >= 0 else math.pi
    return math.atan2(y, x)


def direction(x, y):
    """Exact direction class: the vector scaled by its largest |coordinate|; zero joins the +x axis at angle 0."""
    fx, fy = Fraction(x), Fraction(y)
    m = max(abs(fx), abs(fy))
    return (Fraction(1), Fraction(0)) if m == 0 else (fx / m, fy / m)


def approx_points(rng):
    """Random doubles, small integers and signed zeros, with power-of-two scalings, flipped zero signs and duplicates."""
    points = []
    for _ in range(rng.randint(0, 8)):
        kind = rng.randrange(3)
        if kind == 0:
            v = (rng.uniform(-1000, 1000), rng.uniform(-1000, 1000))
        elif kind == 1:
            v = (float(rng.randint(-3, 3)), float(rng.randint(-3, 3)))
        else:
            v = (rng.choice([0.0, -0.0, 1.0, -1.0, 2.5]), rng.choice([0.0, -0.0, 1.0, -1.0, -2.5]))
        points.append(v)
        for _ in range(rng.randint(0, 2)):
            e = rng.randint(-60, 60)
            points.append((math.ldexp(v[0], e), math.ldexp(v[1], e)))
        if rng.random() < 0.3:
            points.append(tuple(-c if c == 0 else c for c in v))
        if rng.random() < 0.2:
            points.append(v)
    rng.shuffle(points)
    return points


def approx(out, points):
    """Record: 4 n, then x y key group rank per point; rank orders a group by exact norm."""
    groups, norms = {}, {}
    for x, y in points:
        d = direction(x, y)
        groups.setdefault(d, len(groups))
        norms.setdefault(d, set()).add(Fraction(x) ** 2 + Fraction(y) ** 2)
    ranks = {d: sorted(n) for d, n in norms.items()}
    values = [4, len(points)]
    for x, y in points:
        d = direction(x, y)
        values += [repr(x), repr(y), repr(approx_key(x, y)), groups[d],
                   ranks[d].index(Fraction(x) ** 2 + Fraction(y) ** 2)]
    out.write(' '.join(map(str, values)) + '\n')


if __name__ == '__main__':
    mode = option('--mode', os.environ.get('CP_TEST_MODE', 'full'))
    seed = int(option('--seed', os.environ.get('CP_TEST_SEED', '20260927')))
    with tempfile.TemporaryDirectory(prefix='cp-point-oracle-') as folder:
        path = Path(folder) / 'exact.txt'
        fixtures(path, mode, seed)
        os.environ['CP_POINT_ORACLE'] = str(path)
        raise SystemExit(main('001-point', ['division-zero-2d', 'division-zero-3d', 'unit-zero', 'arg-zero', 'angle-zero',
                                        'signed-angle-zero', 'angle3-zero', 'angle-overflow', 'angle-dot-overflow', 'signed-angle-overflow', 'angle3-overflow', 'canonical-minimum', 'angle-struct-zero',
                                        'angle-step-zero', 'angle-step-through-origin', 'angle-step-back-through-origin', 'segment-angles-turns', 'normal-zero', 'normal3-zero', 'normal3-parallel',
                                        'projection-zero', 'projection3-zero', 'unit-overflow', 'unit3-overflow', 'cdiv-zero', 'with-length-zero', 'polar-from-zero',
                                        'between-zero-s', 'between-zero-t', 'between-zero-p', 'primitive-minimum', 'primitive-minimum-y', 'canonical-minimum-y',
                                        'range-parallel', 'range-clockwise', 'range-contains-zero',
                                        'range-approx-long', 'range-approx-point', 'range-approx-nan', 'range-approx-contains-nan',
                                        'sort-approx-nan', 'sort-approx-inf', 'sort-approx-lite-nan']))
