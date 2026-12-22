#!/usr/bin/env python3
"""011-functionalgraph.hpp of the working tree against the one of --base (a git ref): setup and queries; no timing gate.

Both headers run the same binary source on the same maps, their runs interleaved; every checksum must agree.
"""
import argparse
import json
import os
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap

_00_memory_cap.ensure()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HEADER = '04-Graphs/011-functionalgraph.hpp'
SOURCE = '96-Local Testing/04-Graphs/011-functionalgraph_benchmark.cpp'


def tree(folder, text):
    """A copy of the include tree with text as the header under test."""
    (folder / '04-Graphs').mkdir(parents=True)
    for name in ('01-Core', '02-Data Structures'):
        (folder / name).symlink_to(ROOT / name)
    for path in (ROOT / '04-Graphs').glob('*.hpp'):
        if path.name != Path(HEADER).name:
            (folder / '04-Graphs' / path.name).write_bytes(path.read_bytes())
    (folder / HEADER).write_text(text)
    (folder / SOURCE).parent.mkdir(parents=True)
    (folder / SOURCE).write_bytes((ROOT / SOURCE).read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', default='HEAD')
    parser.add_argument('--seed', type=int, default=1)
    parser.add_argument('--sizes', type=int, nargs='+', default=[1000, 100000, 1000000])
    parser.add_argument('--samples', type=int, default=3)
    parser.add_argument('--output', type=Path, default=HERE / '011-functionalgraph_benchmark.json')
    args = parser.parse_args()
    compiler, flags = os.environ.get('CXX', 'g++-15'), ['-std=gnu++20', '-O2']
    old = subprocess.check_output(['git', '-C', str(ROOT), 'show', f'{args.base}:{HEADER}'], text=True)
    times = {}
    with tempfile.TemporaryDirectory(prefix='cp-functional-bench-') as folder:
        sides = {'base': Path(folder) / 'base', 'work': Path(folder) / 'work'}
        for side, text in (('base', old), ('work', (ROOT / HEADER).read_text())):
            tree(sides[side], text)
        builds = [subprocess.Popen([compiler, *flags, str(path / SOURCE), '-o', str(path / 'run')]) for path in sides.values()]
        if any(build.wait() for build in builds):
            raise SystemExit('FAIL: a build failed')
        for sample in range(args.samples + 1):  # sample 0 warms up
            sums = {}
            for side, path in sides.items():
                for line in subprocess.check_output([str(path / 'run'), str(args.seed), *map(str, args.sizes)], text=True, timeout=300).splitlines():
                    *key, ms, checksum = line.split()
                    if sums.setdefault(tuple(key), checksum) != checksum:
                        raise SystemExit(f'FAIL: checksums differ on {key}')
                    if sample:
                        times.setdefault(tuple(key), {}).setdefault(side, []).append(float(ms))
    cpu = next((s.split(':', 1)[1].strip() for s in Path('/proc/cpuinfo').read_text().splitlines()
                if s.startswith('model name')), platform.processor())
    rows = [dict(shape=k[0], n=int(k[1]), op=k[2], base_ms=statistics.median(v['base']), work_ms=statistics.median(v['work']))
            for k, v in times.items()]
    record = dict(base=args.base, sizes=args.sizes, seed=args.seed, samples=args.samples, cpu=cpu, platform=platform.platform(), flags=flags,
                  compiler=subprocess.check_output([compiler, '--version'], text=True).splitlines()[0], rows=rows)
    args.output.write_text(json.dumps(record, indent=2) + '\n')
    for r in rows:
        print(f"{r['shape']:7}{r['n']:8} {r['op']:11}{r['base_ms']:10.3f}{r['work_ms']:10.3f}  {r['work_ms'] / max(r['base_ms'], 1e-9):5.2f}")
    print('PASS: every checksum agrees; record:', args.output)


if __name__ == '__main__':
    main()
