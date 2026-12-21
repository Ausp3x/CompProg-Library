#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _00_contest_runner import main

if __name__ == "__main__":
    raise SystemExit(main("029-weighteddsu", ["find-range", "find-negative", "unite-range", "size-negative", "diff-apart", "parity-size", "parity-size-negative", "parity-range",
                                             "bipartite-range", "rollback-undo-empty", "rollback-future", "rollback-diff-apart", "rollback-potential-range",
                                             "rollback-potential-past"]))
