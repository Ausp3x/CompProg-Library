#!/usr/bin/env python3
"""Times StarrySkyTree, plain and with the index, against its alternatives on random range add and range min (median of 5 passes)."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap

_00_memory_cap.ensure()

HERE = Path(__file__).resolve().parent

if __name__ == '__main__':
    compiler = os.environ.get('CXX', 'g++')
    with tempfile.TemporaryDirectory(prefix='cp-ds05-') as name:
        binary = Path(name) / 'bench'
        subprocess.run([compiler, '-std=gnu++20', '-O2', '-DNDEBUG', str(HERE / '012-lazysegmenttree_benchmark.cpp'), '-o', str(binary)], check=True)
        raise SystemExit(subprocess.run([str(binary)]).returncode)
