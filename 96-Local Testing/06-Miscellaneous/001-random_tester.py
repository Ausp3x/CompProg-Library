"""Seed replay, exact integer mapping and exhaustive reduced-word uniformity proof checks."""
import itertools
import math
import platform
import random
import sys
from fractions import Fraction
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _00_contest_runner import main
from _00_cpp_test_runner import timed_run


def mt64_text(seed, skip):
    """What std::mt19937_64 writes after `skip` words: the 312 state words and the position, from the published recurrences."""
    n, mask, low = 312, (1 << 64) - 1, (1 << 31) - 1
    x, at = [seed], n
    for i in range(1, n):
        x.append((6364136223846793005 * (x[-1] ^ (x[-1] >> 62)) + i) & mask)
    for _ in range(skip):
        if at == n:
            for i in range(n):
                y = (x[i] & ~low & mask) | (x[(i + 1) % n] & low)
                x[i] = x[(i + 156) % n] ^ (y >> 1) ^ (0xB5026F5AA96619E9 if y & 1 else 0)
            at = 0
        at += 1
    return x + [at]


def oracle(binary, args, env):
    modulus = 1 << 64
    rng = random.Random(args.seed)
    seeds = [0, 1, 5489, modulus - 1, args.seed]
    seeds += [rng.getrandbits(64) for _ in range({'quick': 2, 'full': 20, 'stress': 100}[args.mode])]

    def run(rows, parse=int):
        cmd = [str(binary), '--oracle']
        p = timed_run(f'001-random oracle {Path(cmd[0]).name}', cmd, input=''.join(' '.join(map(str, row)) + '\n' for row in rows),
                                          capture_output=True, text=True, env=env, timeout=180)
        if p.returncode:
            raise RuntimeError(f'command={cmd} returncode={p.returncode}\n{p.stderr}')
        lines = p.stdout.splitlines()
        if len(lines) != len(rows):
            raise RuntimeError(f'command={cmd} expected {len(rows)} lines actual={len(lines)}')
        return [list(map(parse, line.split())) for line in lines]

    raw = dict(zip(seeds, run([('raw', seed, 8192) for seed in seeds])))
    cases, expected = [], []
    rejected = 0

    def add(row):
        nonlocal rejected
        words = iter(raw[row[1]])

        def bounded(width):
            nonlocal rejected
            if width == modulus:
                return next(words)
            threshold = modulus % width
            while True:
                word = next(words)
                quotient, remainder = divmod(word * width, modulus)
                if remainder >= threshold:
                    return quotient
                rejected += 1

        if row[0] in 'hp':
            result = list(range(row[2]))
            for i in range(len(result) - 1, 0, -1):
                j = bounded(i + 1)
                result[i], result[j] = result[j], result[i]
            if row[0] == 'p':  # the engine's next word shows how many words the call took
                result.append(next(words))
        else:
            lo, width = (0, row[2]) if row[0] == 'b' else (row[2], row[3] - row[2] + 1)
            result = [lo + bounded(width) for _ in range(row[-1])]
        cases.append(row)
        expected.append(result)

    for seed in seeds:
        for width in [1, 2, 3, 7, 255, 256, 257, (1 << 32) + 1, (1 << 63) + 1, modulus - 1]:
            add(('b', seed, width, 300))
        for lo, hi in [(0, modulus - 1), (0, 0), (modulus - 1, modulus - 1), (17, (1 << 63) + 29)]:
            add(('u', seed, lo, hi, 300))
        for lo, hi in [(-(1 << 63), (1 << 63) - 1), (-(1 << 63), 0), (-7, 9), (-1, -1),
                       (-(1 << 63), -(1 << 63)), ((1 << 63) - 1, (1 << 63) - 1),
                       (-(1 << 31), (1 << 31) - 1), (0, 0)]:
            add(('s', seed, lo, hi, 300))
        for n in [0, 1, 2, 3, 10, 31, 256]:
            add(('h', seed, n))
        for n in [0, 1, 2, 3, 10, 31, 256, 2000]:
            add(('p', seed, n))
    for row, want, got in zip(cases, expected, run(cases)):
        if want != got:
            at = next(i for i, (a, b) in enumerate(zip(want, got)) if a != b) if len(want) == len(got) else -1
            raise RuntimeError(f'smallest known reproducer={row} index={at} expected={want} actual={got}')
    if not rejected:
        raise RuntimeError('expected rejection-path coverage, actual=0')
    print(f'PASS exact Python bounded/shuffle/permutation oracle: {len(cases)} cases, rejected words={rejected}', flush=True)
    states = [('w', seed, skip) for seed in seeds for skip in (0, 1, 311, 312, 313, 1000)]
    for row, got in zip(states, run(states)):
        if got != (want := mt64_text(*row[1:])):
            raise RuntimeError(f'printed state reproducer={row} expected={want[:3]}..{want[-1]} actual={got[:3]}..{got[-1]}')
    print(f'PASS exact Python MT19937-64 state text: {len(states)} cases', flush=True)

    # A build that contracts l + (r - l) * u rounds once (native, and any aarch64 build), the others twice.
    def twice(lo, width, u):
        return lo + width * u

    def once(lo, width, u):
        return float(Fraction(lo) + Fraction(width) * Fraction(u))

    drows, dexp, retries = [], {twice: [], once: []}, 0
    for seed in seeds:
        def unit(it):
            return (next(it) >> 11) * 2.0 ** -53
        it = iter(raw[seed])
        drows.append(('d', seed, 400))
        plain = [unit(it) for _ in range(400)]
        for affine in dexp:
            dexp[affine].append(plain)
        for lo, hi in [(0.0, 1.0), (-2.5, 7.5), (1.0, math.nextafter(1.0, 2.0)), (-8e307, 8e307),
                       (1e-300, 3e-300), (-5.0, -4.999), (0.0, 5e-324)]:
            for affine in dexp:
                it, vals = iter(raw[seed]), []
                for _ in range(300):
                    while (x := affine(lo, hi - lo, unit(it))) >= hi:
                        retries += affine is twice
                    vals.append(x)
                dexp[affine].append(vals)
            drows.append(('dr', seed, lo.hex(), hi.hex(), 300))
    actual = run(drows, float.fromhex)
    rounding = once if actual == dexp[once] and actual != dexp[twice] else twice
    if rounding is once and binary.name != 'native' and platform.machine() in ('x86_64', 'AMD64'):
        raise RuntimeError(f'{binary.name} contracted the affine map without -march=native')
    for row, want, got in zip(drows, dexp[rounding], actual):
        if want != got:
            at = next(i for i, (a, b) in enumerate(zip(want, got)) if a != b) if len(want) == len(got) else -1
            raise RuntimeError(f'randDouble reproducer={row} index={at} expected={want[at]!r} actual={got[at] if at >= 0 else got!r}')
    if not retries:
        raise RuntimeError('expected randDouble rejection coverage, actual=0')
    print(f'PASS exact Python randDouble oracle: {len(drows)} cases, rejected draws={retries}, affine map rounded {rounding.__name__}', flush=True)
    for bits in range(1, 9 if args.mode == 'quick' else 11):
        m = 1 << bits
        for width in range(1, m):
            counts = [0] * width
            for x in range(m):
                q, r = divmod(x * width, m)
                if r >= m % width:
                    counts[q] += 1
            if any(c != m // width for c in counts):
                raise RuntimeError(f'uniformity model bits={bits} width={width} counts={counts}')
    for n in range(1, 8):
        outcomes = set()
        for choices in itertools.product(*(range(i + 1) for i in range(n - 1, 0, -1))):
            a = list(range(n))
            for i, j in zip(range(n - 1, 0, -1), choices):
                a[i], a[j] = a[j], a[i]
            outcomes.add(tuple(a))
        if len(outcomes) != math.factorial(n):
            raise RuntimeError(f'Fisher-Yates choices n={n} actual outcomes={len(outcomes)}')
    print('PASS exhaustive reduced-word balanced preimages and Fisher-Yates choices through n=7', flush=True)


if __name__ == '__main__':
    raise SystemExit(main('001-random', ['below-zero', 'lng-bounds',
                                     'ulng-bounds', 'shuffle-bounds', 'permutation-negative', 'double-empty', 'double-infinite'], oracle,
                          native=True))
