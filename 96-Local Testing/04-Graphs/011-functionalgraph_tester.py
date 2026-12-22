#!/usr/bin/env python3
"""Partial functional graphs versus explicit orbit and pair-state enumeration.

quick: all partial maps through n=3, 80 random maps and 20000-node chains/
cycles. full: all 8477 partial maps through n=5, 700 random maps and
200000-node chains/cycles in optimized, checked and ASan/UBSan builds.
stress: all maps through n=6, 5000 random maps and 500000-node chains/cycles.
All modes test full unsigned-64 jump/fold counts, preimages, their counts and
accumulated pushes, meetings, noncommutative string and matrix folds, cycle
rotations, Graph/CSR adapters, printing and assertion contracts, and run the
Lite forms of 011-functionalgraph_lite.hpp through the same test functions.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _00_contest_runner import main

if __name__ == '__main__':
    raise SystemExit(main('011-functionalgraph', [
        'successor-negative', 'successor-high', 'undirected', 'two-successors',
        'parallel-successors', 'csr-undirected', 'csr-parallel', 'jump-negative',
        'jump-high', 'distance-negative', 'distance-high', 'reachable-high',
        'meeting-negative', 'meeting-high', 'empty-jump', 'orbit-negative',
        'orbit-high', 'aggregate-size', 'rotated-size',
        'rotated-high', 'fold-size', 'fold-negative', 'fold-high', 'fold-cycle-high',
        'inverse-negative', 'inverse-high', 'inverse-count-high', 'rendezvous-negative', 'rendezvous-high',
        'orbit-length-high', 'push-size', 'step-high', 'step-identity',
        'lite-successor-negative', 'lite-successor-high', 'lite-jump-high', 'lite-distance-negative', 'lite-distance-high',
        'lite-meeting-negative', 'lite-meeting-high', 'lite-orbit-length-high', 'lite-inverse-high', 'lite-fold-size',
        'lite-fold-high', 'lite-fold-cycle-high'], timeout=1500))
