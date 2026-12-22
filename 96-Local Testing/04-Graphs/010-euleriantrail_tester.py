#!/usr/bin/env python3
"""Euler witnesses versus independent edge-subset path enumeration.

quick: all looped directed n<=2/undirected n<=3 graphs, 120 random cases,
20000-edge chains/cycles. full: directed n<=3/undirected n<=4, 1500 random
graphs with <=10 edges, all two-node edge multiplicities 0..2, 200000-edge
chains/cycles in optimized, checked and ASan/UBSan builds. stress extends
random to 10000 cases and chains/cycles to 500000 edges. Every case also runs
the per-component trails (against eulerianTrail and the subset DP on each
component), the orientation (degree parity), the fewest-trail decomposition (odd
degrees; subset DP, m <= 8), the augmentation (every start; no fewer edges by
enumeration, n <= 4) and the Lite forms.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _00_contest_runner import main

if __name__ == '__main__':
    raise SystemExit(main('010-euleriantrail', ['negative-start', 'high-start', 'empty-start',
        'orientation-directed', 'decomposition-directed', 'augmentation-directed', 'augmentation-start',
        'lite-start', 'lite-trails-start', 'lite-decomposition-head', 'lite-head', 'lite-one-list']))
