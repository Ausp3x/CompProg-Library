# 08 Python — Sources

This list names the sources that were read for this folder, with the date and what each one gave. Open it to see where an operation comes from, or to check what was really read. What was left out, with the reasons, is in [00-notes.md](00-notes.md).

Each dated section is one reading, oldest first. Sweep means here a search of many contest sites and libraries for missing operations. A short name in capitals, such as `KACTL`, is a key. It stands for one source, which [09-sources.md](../../00-Guidelines/09-sources.md) names under Source Keys. A number such as `012` is a row of the folder's [inventory](../00-index.md). `Filed Copy` names the saved file under `95-Resources`.

## Source Keys

The keys are the library's (`00-Guidelines/09-sources.md`, Source Keys). Two of them mean something narrower here:

| Key | What Was Read |
|---|---|
| OI | the OI Wiki pages named under [Read 2026-09-27](#read-2026-09-27-inventory-audit) |
| STDLIB | the Python 3.10 reference |

## Read 2026-09-27 (Inventory Audit)

The [inventory audit](../../00-Guidelines/History/2026-09-27-inventory-audit.md) and [research-sources.json](../../00-Guidelines/Ledgers/research-sources.json) record: the PyRival git tree (all module paths), PyRival bodies of `SortedList`, `TwoSat`, `RangeMinimumQuery`, `convex_hull_trick`, `max_xor`, `fst`, `dinic`; ac-library-python README and `mincostflow.py`; Python `bisect` and `fractions` documentation; OI Wiki pages for knapsack, digit DP, plug DP, IDA*, slope trick, Garsia–Wachs, simulated annealing, job ordering, expression parsing, subset DP, dynamic DP, majority, two pointers, bidirectional search, alpha–beta; Library Checker task statements for `number_of_subsequences`, `sharp_p_subset_sum`, `number_of_increasing_sequences_between_two_sequences`. All were feature and contract reads: no code was adopted and nothing certifies correctness.

Reviewed-source traps (contracts in [00-notes.md](00-notes.md)): PyRival `fst.py` inverse uses `/=` and converts integers to floats; ac-library-python `mincostflow.py` initializes potentials to zero; PyRival `SortedList` and `RangeMinimumQuery2` state complexity claims without derivation; PyRival `dinic.py` uses recursive augmentation and a fixed capacity-scaling loop; PyRival `mod.py` imports `__pypy__` unconditionally.

## Fetched 2026-10-06 (Catalog Sweep)

| Source | URL | Used For |
|---|---|---|
| PyRival README catalog | https://github.com/cheran-senthil/PyRival | Module list per directory; confirmed scope of `_01`–`_13`, `_51`, `_52` |
| PyRival directory trees | https://github.com/cheran-senthil/PyRival/tree/master/pyrival/{algebra,combinatorics,data_structures,geometry,graphs,linear_algebra,misc,numerical,strings,tools} | Files not in the README (`multiplicative_function`, `Heap`, `SegmentTree`, `binary_lifting_on_tree`, `centroid_decomposition`, `edge_bcc`, `node_bcc`, `heavy_light`, `hopcroft_karp`, `lca`, `maximum_matching`, `rerooter`, `cumsum2d`, `readnumbers`, `polynomial`, `hashing`) |
| PyRival module bodies (99 files, raw) | https://raw.githubusercontent.com/cheran-senthil/PyRival/master/pyrival/<dir>/<file>.py | Function-level API (`def`/`class` lines) for every module; full bodies read for `bootstrap`, `ordersort`, `mod`, `bit_hacks`, `FastIO`, `readnumbers`, `split`, `RangeMinimumQuery`, `rerooter` |
| ac-library-python tree and modules | https://api.github.com/repos/not522/ac-library-python/git/trees/master and raw `atcoder/*.py` | Public API names of `dsu`, `fenwicktree`, `segtree`, `lazysegtree`, `string`, `math`, `convolution`, `maxflow`, `mincostflow`, `scc`, `twosat`; `_06`–`_10`, `_15`, `_20`, `_25`, `_29`, `_33`, `_37`, `_38` operation names |
| Library Checker problem tree | https://api.github.com/repos/yosupo06/library-checker-problems/git/trees/master | 250 families by category; chose which are worth a Python port (`LC` key); landing page https://judge.yosupo.jp/ fetched but JS-rendered, no content |
| cp-algorithms index | https://cp-algorithms.com/ | Section/article list; added Lyndon, de Bruijn, Stern–Brocot, Sprague–Grundy, Josephus, bracket sequences, sqrt decomposition, closest pair, half-plane, Minkowski, Prüfer, Burnside |
| PyPy CPython differences | https://doc.pypy.org/en/latest/cpython_differences.html | Recursion limit approximation, quadratic `+=` on strings, GC behavior |
| PyPy performance page | https://www.pypy.org/performance.html | Frame introspection disables JIT, long ints run in support code, `itertools` cost on small inputs, `join` for strings |
| Python 3.10 `heapq` | https://docs.python.org/3.10/library/heapq.html | `heappush`, `heappop`, `heappushpop`, `heapreplace`, `heapify`, `merge`, `nlargest`, `nsmallest` replace library heaps; `_52` wraps only what they lack |
| Python 3.10 `bisect` | https://docs.python.org/3.10/library/bisect.html | `key=` available from 3.10; linear `insort` cost |
| Python 3.10 `itertools` | https://docs.python.org/3.10/library/itertools.html | `pairwise` is 3.10; `accumulate(initial=)`; combinatoric iterators replace enumeration code |
| Python 3.10 `math` | https://docs.python.org/3.10/library/math.html | `isqrt`, `comb`, `perm`, `lcm`, multi-arg `gcd`, `prod`, `dist`; `cbrt`/`exp2`/`sumprod` are post-3.10 |
| Python 3.10 `fractions` | https://docs.python.org/3.10/library/fractions.html | Constructor forms, `limit_denominator`, `as_integer_ratio`; exact-float caveat |
| Python 3.10 `functools` | https://docs.python.org/3.10/library/functools.html | `cache`, `lru_cache`, `cmp_to_key`, `reduce`, `partial`; memoization replaces PyRival `memoize` |

## Fetched 2026-11-10 (SUP26 Re-review)

The page the SUP26 re-review read to confirm the return of `_10.rabinKarp`.

- <https://cp-algorithms.com/string/rabin-karp.html>

## Fetched 2026-12-25 (Omission Sweep)

KEMUNIKU had `randomPrime` before its first AI sign, so it counts as the contest source that returns the operation from the backlog. Its C++ row is `05-Mathematics/007-primality_factorization.hpp`.

- <https://github.com/kemuniku/cplib/blob/fc8f17f/src/cplib/utils/random_helper.nim>: a uniform prime in an inclusive integer range, by rejection sampling with a primality test. Filed in `14-Web Pages/087-library_checker_profiles-cited_files_and_statements.zip`.
