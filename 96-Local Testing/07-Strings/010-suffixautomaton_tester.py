"""Suffix automaton: direct substring enumeration and suffix-array differential checks.

Every mode checks online extend against per-prefix substring sets, every
distinct substring's state (endpos classes, len/link, minimalLength,
endposSize), counts, first/last/all occurrences, kth distinct and kth with
multiplicity against sorted (multi)sets, lexicographicWalk order and early
stop, matching statistics, longest common substring, rotation occurrences,
shortest absent string by length-ordered enumeration, the suffix-link tree and
distinctSubstringsOnline, for dense (S=2, 3, 26) and map (all bytes) variants.
Quick/full/stress enumerate ternary texts through lengths 5/7/8 and run
60/600/3000 random binary/ternary/byte rounds; large unary/random/Fibonacci
texts of 3000/200000/700000 symbols are checked against SuffixArray (distinct
count, total length, kth distinct, occurrence counts and positions).
Full/stress add ASan/UBSan; checked adds 13 death probes.
The Lite forms run through the same checks as the operations they copy.
Literal text of << and the debugView hooks is checked in every mode.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _00_contest_runner import main


if __name__ == '__main__':
    raise SystemExit(main('010-suffixautomaton', [
        'dense-domain', 'unbuilt-count', 'unbuilt-last', 'unbuilt-occurrences', 'unbuilt-endpos',
        'unbuilt-kth', 'unbuilt-kth-multi', 'unbuilt-cyclic', 'unbuilt-absent', 'stale-after-extend',
        'lite-dense-domain', 'lite-unbuilt-count', 'lite-unbuilt-kth'], extra=('-Wshadow',)))
