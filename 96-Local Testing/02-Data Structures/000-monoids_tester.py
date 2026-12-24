#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _00_contest_runner import main

if __name__ == "__main__":
    # GCC collects its garbage sooner: the checked build of g++-14 needs 1604 MB instead of 2077, under the pre-flight cap of 2048
    raise SystemExit(main("000-monoids", ["power-negative", "floor-div-zero", "floor-div-past-lim"], extra=["--param=ggc-min-expand=20"],
                          memory=2400, timeout=1500))
