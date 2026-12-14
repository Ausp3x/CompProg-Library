# 015-minrotation.hpp — Evidence

`015-minrotation.hpp` (batch ST07, package ST07) finds the lexicographically minimal and maximal rotations of a sequence, all starts of the minimal rotation, the canonical (minimal) rotation itself, the rotation offset between two sequences and rotation equivalence, plus a suffix-array variant for callers that already hold the suffix array of `s + s`. Contest profile, GNU C++20, no ISA code.

## Contracts

All functions take a random-access sequence with `.size()` at most `INT_MAX / 2` (asserted; rotation indices reach `2n`) whose symbols are totally ordered by `<` (`string`, `string_view`, `vector` of integers or other ordered values). `char` symbols compare as unsigned bytes, so byte 255 is the largest symbol and NUL is valid. Equal symbols are those with neither `a < b` nor `b < a`; `rotationOffset` also uses `==`, which must agree with that equivalence. No input is retained. The rotation by `k` is `s[k, n) + s[0, k)`.

### minRotationIndices, maxRotation

`minRotationIndices(s)` returns `{first, gap}`: `first` is the smallest start `k` in `[0, n)` of a lexicographically minimal rotation, and the minimal rotation starts exactly at `first + t * gap` for `t` in `[0, n / gap)`, where `gap` is the smallest period of `s` dividing `n` (`gap = n` when the start is unique). `maxRotation(s)` returns the smallest start of a maximal rotation. When several starts give the same rotation, the smallest is returned. Empty input gives `{0, 0}` and start 0. O(n) time, O(1) space.

Correctness (two-pointer minimum expression): candidates `i < j` are compared on `k` equal symbols. When `rot(i)[k] > rot(j)[k]`, every start `i + t` (`t <= k`) is strictly worse than `j + t`, so `i` may jump by `k + 1` without discarding a minimal start. Both pointers only move forward, so at most `2n` jumps and `n` matching steps occur. Every index below `max(i, j)` except `min(i, j)` is discarded. So when the loop stops because `k = n`, both pointers are minimal starts with none between them and their distance is the gap; when a pointer leaves `[0, n)`, the other is the unique minimal start. `maxRotation` flips the comparison.

### canonicalRotation

`canonicalRotation(s)` takes `s` by value and returns it rotated to the minimal rotation, as the same container type, in O(n). It needs `begin()`/`end()` usable by `std::rotate`, so not `string_view`.

### rotationOffset, rotationEquivalent

`rotationOffset(a, b)` returns the smallest `k` with `rot(a, k) == b`, or `-1` when `b` is not a rotation of `a` (a length mismatch included); two empty sequences give 0. `rotationEquivalent(a, b)` is `rotationOffset(a, b) >= 0`. O(n) time, O(1) space. Proof: with `x, p` from `minRotationIndices(a)` and `y = minRotationIndices(b).first`, `b` is a rotation of `a` iff the two minimal rotations agree; then `rot(a, k) = b` iff `k + y ≡ x (mod p)`, whose smallest non-negative solution is `(x - y) mod p`.

### minRotation(const SuffixArray<T> &doubled)

Takes a `SuffixArray<T>` (from `007-suffixarray.hpp`) built over `s + s` (even length, equal halves; asserted in O(n)) and returns the same index as `minRotationIndices(s).first`. Suffix `i < n` of `s + s` is `rot(i)` followed by `s[i, n)`, so the first such suffix in suffix order has a minimal rotation; all minimal starts share that length-`n` prefix and are contiguous in the suffix array with `lcp >= n`, so a forward walk over that block finds the smallest start. O(n) beyond the caller's construction, which is O(n) for bytes and dense ranges (`07` builds through SA-IS) and O(n log n) otherwise.

### Legacy Mapping

| Removed (prune, 2026-10-13) | Replacement |
|---|---|
| `minRotation(s)` | `minRotationIndices(s).first` (same algorithm and cost) |

## Feature-to-Test Map

Runner: [`015-minrotation_tester.py`](<../../96-Local Testing/07-Strings/015-minrotation_tester.py>). The oracle materializes every rotation and compares them with `std::vector` ordering.

| Operation | Coverage |
|---|---|
| minRotationIndices, maxRotation | Exhaustive ternary strings through length 7/9/10 (quick/full/stress); 300/3000/20000 random byte strings (a quarter periodic, a third over 256 bytes), each also as extreme-`lng` and signed-`int` vectors; the 256 bytes descending. `first` and `gap` are checked against the two smallest brute-force minimal starts, `maxRotation` against the smallest brute-force maximal start. Unary and period-3 strings of length 20000/300000/1000000 (`{0, 1}` and `{2, 3}`, maximal starts 0 and 1); `first` of a random binary string of that length against the suffix-array variant. |
| canonicalRotation | The same cases against the brute minimal rotation; a large random string against its rotation. |
| rotationOffset, rotationEquivalent | Every rotation of every case (smallest matching brute offset), a modified string (brute search), a shorter string (`-1`), both argument orders. |
| minRotation (suffix array) | Every case whose symbols fit `int`, against brute force; a large random binary string (length up to 10^6) against the linear algorithm. |

Checked builds run two precondition probes: an odd-length suffix array and one whose halves differ.

## Commands and Results

Configurations: optimized, checked (`-D_GLIBCXX_DEBUG`) and ASan-UBSan, as built by [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>), on an Intel Core i9-11900H with GNU++20.

Library-wide runs 2026-11-10 (SUP25; seed 42, beside the other suites, build cache emptied before each cold run), this suite's results:

| Command | Result |
|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | PASS. Compile + run: optimized 0.3 + 1.8 s, checked 24.8 + 7.8 s, ASan-UBSan 24.6 + 28.0 s. Peak 1001 MB, pre-flight quick 803 MB. |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | PASS. Optimized 0.3 + 1.3 s, checked 34.3 + 9.6 s, ASan-UBSan 26.8 + 20.2 s. Peak 1038 MB, pre-flight quick 869 MB. |
| `python3 '96-Local Testing/01-run.py' --mode quick` | PASS. Optimized 20.2 + 0.2 s, checked 21.4 + 4.8 s. Peak 801 MB. |
| `python3 '96-Local Testing/07-Strings/015-minrotation_tester.py' --mode stress --seed 42` (three suites at a time) | PASS. Optimized 0.0 + 2.0 s, checked 7.1 + 2.6 s, ASan-UBSan 6.3 + 40.2 s. Peak 790 MB, pre-flight quick 808 MB. |

ST07 prune run 2026-10-13, the latest with check counts (GCC 16.2.1 20260810, GCC 14.4.1 20260915, Python 3.14.7, Linux x86-64):

```bash
python3 '96-Local Testing/07-Strings/015-minrotation_tester.py' --mode full --seed 20261013
CXX=g++-14 python3 '96-Local Testing/07-Strings/015-minrotation_tester.py' --mode full --seed 20261013
python3 '96-Local Testing/01-run.py' --mode quick --filter 07-Strings --seed 20261013 --no-integration
python3 '96-Local Testing/02-integration.py'
python3 '96-Local Testing/03-consistency.py'
python3 '96-Local Testing/03-consistency.py' --braces '07-Strings/015-minrotation.hpp' '96-Local Testing/07-Strings/015-minrotation_tester.cpp'
```

- Full, seed 20261013: PASS in all three configurations with both assertion probes, 1,209,268 checks per configuration; peak 575 MB on g++ and 555 MB on g++-14 (rerun after the rebase onto `master`, whose `SuffixArray` builds `lcp` with `lcpArray`).
- The quick 07-Strings run passed all 20 suites.
- `02-integration.py` passed 135 standalone and aggregate headers, the scalar and available AVX2 multiple-translation-unit builds and the workspace.
- `03-consistency.py`: no errors; `--braces`: no closing-brace, comment-cap or free-function violations.

2026-10-19 ST03: full on g++ (before `07`'s final code-range cutoff) and quick on the final code passed; counts in [007-suffixarray.md](007-suffixarray.md#commands-and-results).

## Benchmarks

Linear algorithms with one backend each; no speed claim is made and no benchmark is required.

## Sources

Code is independently implemented from the invariants above.

- [KACTL `MinRotation.h`](https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/strings/MinRotation.h) (fetched 2026-10-10): two-pointer minimal rotation returning an index.
- [OI Wiki, 最小表示法](https://oi-wiki.org/string/minimal-string/) (fetched 2026-10-10): the `i, j, k` minimum expression with `min(i, j)` as the answer.
- [cp-algorithms, Lyndon factorization](https://cp-algorithms.com/string/lyndon_factorization.html) (fetched 2026-10-10): smallest cyclic shift by Duval on `s + s` (returns the string); the same operation as `canonicalRotation`.
- [maspypy `minimum_cyclic_shift.hpp`](https://maspypy.github.io/library/string/minimum_cyclic_shift.hpp) (fetched 2026-10-10): index form.
- [cp-algorithms, suffix array](https://cp-algorithms.com/string/suffix-array.html) (fetched 2026-10-10): cyclic-shift sorting, basis of the suffix-array variant.
- Catalog sweep 2026-10-10 in [00-sources.md](00-sources.md); adopted: `minRotationIndices`, `rotationOffset`.

## Limits and Handoffs

- Probe passes predate the 2026-11-12 runner fix; the package's next run rechecks them.
- Not adopted (reasons in [00-notes.md](00-notes.md)): `minCyclicShift` (merged: every catalog treats it as `minRotationIndices().first`), minimal rotation of every prefix, a separate rotation-period function (`minRotationIndices().second`, or `27` `wordRoot`), cyclic comparison beyond `rotationEquivalent`.
- Booth's algorithm is not used: the two-pointer minimum expression has the same O(n) bound with O(1) space and is what KACTL and OI Wiki use.
- Sorting all cyclic shifts belongs to `29` `sortCyclicRotations`, cyclic-shift occurrence counting to `10`.

## Aliases

Search aliases (SUP24, grab --find): minimum representation (最小表示法, OI Wiki: minimal string), lexicographically minimal string rotation, 最小循环表示, 循环同构, 最小循环移位, 最大表示法.

## History

- 2026-10-10: implemented and verified (ST07), independent review found 1 defect, fixed; quick, full and stress passed on g++, full on g++-14.
- 2026-10-13: prune, removed `minRotation(s)` (cases moved to `minRotationIndices(s).first`); full suite passed on g++ and g++-14.
- 2026-10-19: ST03, the suffix-array variant's construction cost restated for SA-IS (no API change); full on g++ before the final code-range cutoff and quick on the final code passed (recorded in [007-suffixarray.md](007-suffixarray.md#commands-and-results)).
- 2026-11-07: SUP24 added the search aliases above (`grab --find`); no code or test change.
- 2026-11-07: SUP24 added Chinese search aliases (`grab --find`: common operation names, Simplified plus Taiwan or Hong Kong variants); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` (`-Wall -Wextra -Wconversion -Werror`, 10 s quick bound), inputs and checks unchanged; the library-wide runs above passed.
