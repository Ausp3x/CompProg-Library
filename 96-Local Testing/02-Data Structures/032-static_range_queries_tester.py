#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _00_contest_runner import main

if __name__ == "__main__":
    raise SystemExit(main("032-static_range_queries", ["distinct-reversed", "distinct-right", "distinct-negative", "distinct-empty-right",
                                                      "frequency-reversed", "frequency-right", "frequency-negative", "frequency-default-right",
                                                      "mex-reversed", "mex-right", "mex-negative",
                                                      "persistent-reversed", "persistent-right", "persistent-negative", "persistent-default-right", "persistent-size",
                                                      "majority-reversed", "majority-right", "majority-negative",
                                                      "lite-persistent-reversed", "lite-persistent-right", "lite-persistent-negative", "lite-persistent-empty-right", "lite-persistent-size",
                                                      "lite-majority-reversed", "lite-majority-right", "lite-majority-negative", "lite-majority-empty-right",
                                                      "frequent-reversed", "frequent-right", "frequent-negative", "frequent-zero-threshold", "frequent-zero-threshold-empty", "frequent-negative-threshold"]))
