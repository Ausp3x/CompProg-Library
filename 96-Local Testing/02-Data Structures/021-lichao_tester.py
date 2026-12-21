#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _00_contest_runner import main

if __name__ == "__main__":
    raise SystemExit(main("021-lichao", [
        "tree-domain-empty", "tree-domain-inverted", "per-domain-empty", "tree-query-below", "tree-query-above",
        "per-query-below", "per-query-above", "tree-merge-domain", "tree-merge-self", "tree-undo-empty",
        "tree-undo-exhausted", "compressed-undo-empty", "compressed-undo-exhausted", "per-addline-version",
        "per-addline-negative", "per-addsegment-version", "per-addsegment-negative", "per-query-version",
        "per-query-negative", "compressed-query-nonpoint", "compressed-query-above", "compressed-query-empty",
        "lite-tree-domain-inverted", "lite-per-domain-empty", "lite-tree-query-below", "lite-tree-merge-domain",
        "lite-tree-merge-self", "lite-tree-undo-exhausted", "lite-per-query-above", "lite-per-query-version",
        "lite-per-addline-negative", "lite-per-addline-version", "lite-per-addsegment-version",
        "lite-per-addsegment-negative", "lite-per-query-negative", "lite-compressed-undo-empty",
        "lite-compressed-query-nonpoint", "lite-compressed-query-above"], native=True, memory=2000))
