# 060-permutation_problems.hpp — Evidence

`060-permutation_problems.hpp` holds standalone one-problem permutation constructions that are not compositions of row 07's operations (`02-structure.md`, Tiers and Core Order). It has one today: the lexicographically largest permutation with a given number of inversions. Batch MI02, package MI02 (moved from row 07 by user decision 2026-11-17); dependency C01/C15 (template).

## Contracts

### permutationWithInversions

`permutationWithInversions(n, k)` returns the lexicographically largest permutation of `[0,n)` with exactly `k` inversions, for `n >= 0` and `0 <= k <= n(n-1)/2` (asserted; the bound is computed in `lng`, so it holds for every `int` n). O(n) time, O(n) memory for the result. CSES 2214 (Inverse Inversions) accepts any permutation with `k` inversions, on values `1..n`.

Correctness: the first value `x` among `m` remaining values contributes `x` inversions, and the other `m-1` values at most `(m-1)(m-2)/2`. The greedy places the largest remaining value while `k >= m-1`; the rest can still absorb what is left because `k <= m(m-1)/2`. When `k < m-1`, it places the value with exactly `k` smaller ones left and then the rest ascending, with no further inversion. Each placed value is the largest that keeps `k` reachable, so the result is the lexicographically largest. Equivalently, its Lehmer code is the greedy code `d_i = min(rest, n-1-i)`, the largest code with digit sum `k`, and permutations order as their Lehmer codes do.

## Feature-to-Test Map

| Feature | Verification |
|---|---|
| `permutationWithInversions` | Exhaustive: for every n through 6 (quick), 8 (full) or 9 (stress) and every k in [0, n(n-1)/2], equality with the lexicographically largest permutation with k inversions from a recursive enumeration, itself checked against a brute O(n^2) count and the Mahonian numbers; the greedy Lehmer-code oracle (digits `min(rest, n-1-i)`, decoded in O(n^2)) is checked against the same enumeration. Random n < 70 (quick 100, full 3000, stress 30,000 cases) with k uniform, at descending-prefix ends ±1 and in {0, 1, max-1, max}: a permutation of [0,n) with k inversions by brute force and by a merge-sort counter, equal to the decoded greedy code (maximality beyond the enumeration). Large n: random n in [70, 3000] (quick 5, full 100, stress 300); n = 65537 with k = 2^31 - 2, 2^31 - 1 and 2^31 (its maximum exceeds 2^31); n = 1000 (quick), 100,000 (full) or 500,000 (stress) with k in {0, 1, max/2, max-1, max, random} and three prefix ends; each checked as a permutation, by the merge-sort count and by its Fenwick-computed Lehmer code against the greedy code. A Python greedy Lehmer decode, validated against `itertools.permutations` through n = 7, covers random n up to 300 with random, extreme and prefix-end k (quick 300, full 3000, stress 12,000 cases). |
| Preconditions | 4 checked-build assertion probes: `inversions-large` (n = 3, k = 4), `inversions-large-wide` (n = 65537, k = max + 1), `inversions-negative-k` (n = 3, k = -1), `inversions-negative-n` (n = -1, k = 0) |

A scratch copy of the header returning the reverse complement (the same inversion count, a wrong permutation) failed at once at n = 3, k = 1.

## Commands and Results

Conditions (2026-11-17, MI02 `/finish`, experiment: none): Intel Core i9-11900H, Linux x86-64, GNU++20, CPython 3.14, GCC 16.2.1 (`g++`) and GCC 14.4.1 (`CXX=g++-14`); optimized, checked and ASan-UBSan builds made by [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>), beside other test runs.

| Date | Command | Result |
|---|---|---|
| 2026-11-17 | `python3 '96-Local Testing/06-Miscellaneous/060-permutation_problems_tester.py' --mode quick` | PASS, 2 configurations, 300 Python cases; run optimized 0.06 s, checked 1.33 s; `MEMORY peak=700MB` |
| 2026-11-17 | `python3 '96-Local Testing/06-Miscellaneous/060-permutation_problems_tester.py' --mode full --seed 1` | PASS, 3 configurations, 3000 Python cases, 4 probes; run optimized 0.28 s, checked 1.53 s, ASan-UBSan 0.86 s; `MEMORY peak=813MB` |
| 2026-11-17 | the same with `CXX=g++-14` | PASS, the same counts; run optimized 0.25 s, checked 1.28 s, ASan-UBSan 0.88 s; `MEMORY peak=868MB` |
| 2026-11-17 | `python3 '96-Local Testing/06-Miscellaneous/060-permutation_problems_tester.py' --mode stress --seed 2` | PASS, 12,000 Python cases, 4 probes; run optimized 0.74 s, checked 4.77 s, ASan-UBSan 2.72 s; `MEMORY peak=400MB` |
| 2026-11-17 | `python3 '96-Local Testing/05-extraction.py' ops --filter 06-Miscellaneous/060-permutation_problems.hpp` | PASS, 1 operation in 1 extraction on g++ and g++-14, 0 failures |
| 2026-11-17 | `python3 '96-Local Testing/05-extraction.py' testers --filter 060-permutation_problems_tester` | PASS, quick run on the extracted build (1 name) |
| 2026-11-17 | `python3 '96-Local Testing/02-integration.py' --sanitizers` | PASS on the final headers: 192 standalone and aggregate headers (the new `059-permutation_orders.hpp` and `060-permutation_problems.hpp` included), scalar and available AVX2 multi-TU builds, workspace, sanitizer self-tests; `MEMORY peak=2703MB` |
| 2026-11-17 | `python3 '96-Local Testing/04-mutation.py' run 06-Miscellaneous/060-permutation_problems.hpp` | 84 of 91 killed, record in History |

## Sources

Read 2026-11-17 and implemented locally; no code copied.

- [CSES 2214, Inverse Inversions](https://cses.fi/problemset/task/2214): any permutation of `1..n` with exactly k inversions, n up to 10^6, k up to n(n-1)/2; listed in [00-sources.md](00-sources.md) under the MI02 `/finish` sweep.

## Limits and Handoffs

- The row is verified: every operation it lists has a test. SUP38 (restructure R3, 2026-12-15) moved `sortingBySignedReversals`, `sortingByReversalsApprox`, `sortingByTranspositionsApprox`, `reversalDistanceApproximation` and `signedReversalDistance` from its missing list to the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>): no contest source asks for them exactly (`09-sources.md`, Scope Matching; user decision 2026-12-15).
- Only the lexicographically largest answer is returned. The smallest is the largest answer for k' = n(n-1)/2 - k, reversed with values complemented, a one-line caller composition.
- Counting permutations with k inversions (the Mahonian numbers, CSES 2229) is handed to MA26/MA41/MA52.

## Aliases

Search aliases (grab --find): Inverse Inversions, permutation with k inversions, construct permutation inversions, 逆序对构造, Lehmer code greedy.

## History

- 2026-11-17: MI02 `/finish` moved `permutationWithInversions` here from row 07 (user decision: a standalone one-problem algorithm is Esoteric) and moved and strengthened its tests (maximality at every size, the n = 65537 wide-k cases, the `inversions-large-wide` probe); full passed on g++ and g++-14, stress on g++; first whole-file mutation campaign.
- 2026-11-17: mutation record (mewt 4.0.0, whole file, every mutant), the header's first: 84 killed of 91, 7 equivalent survivors; no tests added; full record: `git show 'bfa4ff3:06-Miscellaneous/Docs/060-permutation_problems.md'`.
