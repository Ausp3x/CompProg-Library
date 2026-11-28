#!/usr/bin/env python3
"""Rhombus sums by RhombusSum, TrianglePrefixSum and TrianglePrefixSumSimple per radius and grid size (row 005 evidence, Benchmarks); timings are not correctness gates."""
import argparse
import json
import os
from pathlib import Path
import platform
import statistics
import subprocess
import tempfile
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap

_00_memory_cap.ensure()

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, default=20261128)
    parser.add_argument('--runs', type=int, default=5)
    parser.add_argument('--compilers', nargs='+', default=[os.environ.get('CXX', 'g++'), 'g++-15'])
    parser.add_argument('--output', type=Path, default=HERE / '005-prefix_sum_benchmark.json')
    args = parser.parse_args()
    if args.runs < 3:
        parser.error('--runs must be at least 3')
    flags = ['-std=gnu++20', '-O2']

    def run(command):
        result = subprocess.run(command, capture_output=True, text=True, timeout=600)
        if result.returncode:
            raise RuntimeError(f'command={command!r} returncode={result.returncode}\n{result.stdout}\n{result.stderr}')
        return result.stdout

    summary, versions = [], {}
    with tempfile.TemporaryDirectory(prefix='cp-prefix-sum-benchmark-') as name:
        for i, compiler in enumerate(args.compilers):
            binary = Path(name) / f'b{i}'
            run([compiler, *flags, str(HERE / '005-prefix_sum_benchmark.cpp'), '-o', str(binary)])
            versions[compiler] = run([compiler, '--version']).splitlines()[0]
            rows = [json.loads(line) for _ in range(args.runs) for line in run([str(binary), str(args.seed)]).splitlines()]
            groups = {}
            for row in rows:
                groups.setdefault((row['n'], row['m'], row['r']), []).append(row)
            for (n, m, r), cases in sorted(groups.items()):
                summary.append(dict(compiler=versions[compiler], n=n, m=m, r=r,
                                    rotated_median_ns=round(statistics.median(c['rotated_ns'] for c in cases), 1),
                                    tables_median_ns=round(statistics.median(c['tables_ns'] for c in cases), 1),
                                    simple_median_ns=round(statistics.median(c['simple_ns'] for c in cases), 1)))
    cpu = next((line.split(':', 1)[1].strip() for line in Path('/proc/cpuinfo').read_text().splitlines()
                if line.startswith('model name')), 'unknown')
    record = dict(seed=args.seed, runs=args.runs, compilers=versions, flags=flags, platform=platform.platform(), cpu=cpu,
                  workload='lng cells uniform in [0, 1000), 10^6 uniform centers inside the grid, the same centers for each type, assertions on; rotated -1 where skipped',
                  results=summary)
    args.output.write_text(json.dumps(record, indent=2) + '\n')
    for r in summary:
        print(f"{r['compiler'][:22]:22} {r['n']:>5}x{r['m']:<6} r={r['r']:>2} rotated={r['rotated_median_ns']:>6.1f}ns "
              f"tables={r['tables_median_ns']:>6.1f}ns simple={r['simple_median_ns']:>6.1f}ns")


if __name__ == '__main__':
    main()
