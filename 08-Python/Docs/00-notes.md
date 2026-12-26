# 08 Python — Notes

These notes hold the rules that the Python files of this folder share. They also say which C++ headers each file follows, and which operations were left out and why. Read them before you write a file here or propose an operation for one.

The [folder's page](../00-index.md) lists the operations of every file, and the [list of sources](00-sources.md) says where they come from. Two short forms save space here. `_05` is the file whose name starts with `005`, and `02/05` is the header with number `05` in folder `02`.

## Shared Contracts

These rules bind every module in the folder.

### Names

User decision 2026-11-22 (`/tidy`) applied `04-python.md` (Style) to every row. The removals below stay out; the old-to-new map of that day's merges, renames and splits is in [00-operation-renames.md](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-operation-renames.md>) (Which Names Changed in Rows Only?).

- **Standard-Library Duplicates:** removed are `lowerBound`, `upperBound`, `countRange`, `bisectKey` (`bisect` with `key=`); `modPow` (`pow(a, e, m)`); `isqrt` (`math.isqrt`); `floorDiv`, `floorMod`, `divModFloor` (`//`, `%`, `divmod`); `comb`, `perm` (`math.comb`, `math.perm`); `popcount`, `highbit` (`int.bit_count`, `int.bit_length`); `heapMerge`, `nSmallest`, `nLargest` (`heapq.merge`, `nsmallest`, `nlargest`); `limitDenominator` (`Fraction.limit_denominator`); `norm` (`math.hypot`); the `_27` type `Rng` with its members (`random.Random`); `weightedChoice` (`random.choices`).
- **Doubled Operations:** removed, with the survivor in parentheses, are `isBipartite` (`bipartiteCheck`); `mexOf` (`_05.mex`); `longestIncreasingSubsequenceLength` (`longestIncreasingSubsequence`); `fibonacci` (`fibonacciPair`); `primeFactors` (`factorize`); `primePi` (`primeCount`); `assignmentMin` (`hungarian`); `suffixArrayInt` (`suffixArray` with an alphabet bound); `rangeKthSmallest` (`PersistentValueTree.rangeKth`); `setFalse` (`setValue` on a negated literal); `floydPath` (`restorePathAllPairs`); `kthRootMod` (`kthRootModPrime`); `dotF`, `crossF` (`_11.dot`, `_11.cross`); `necklaceCountColors` (`necklaceCount`); `convexHullCollinear` (`convexHull` with `keep_collinear`); `SortedList.lt` (`kth(rank(x) - 1)`); `Doubling.jump` (`FunctionalGraph.jump`); `FastReader`, `FastWriter`, `remaining` and `tokenizeBytes`, a second implementation of `FastIO` and `bytes.split`.
- **`writeLine`:** a line is written by `writeLine`, the C++ `Interactive` name, because a module-level `print` would shadow the builtin.

### Interpreter and Baseline

- **Python 3.10:** Post-3.10 APIs such as `math.cbrt`, `itertools.batched` and `Fraction.is_integer` are not used unconditionally. Modules rely on these features, all present in 3.10: `int.bit_count`, `bisect` `key=`, `itertools.pairwise`, `math.isqrt`, `comb`, `perm`, `lcm`, multi-argument `gcd`, `pow(a, -1, m)` and `functools.cache`.
- **PyPy:** PyPy specifics beyond `04-python.md`: bytes I/O, no `locals()` or `sys._getframe()` in hot code, strings built with `join`, and the generator trampoline `bootstrap` of `051-pypy_idioms.py`. Integers above 64 bits run in non-JIT support code on PyPy, so bounds count bit length separately from element count.
- **Import Time:** No module raises the recursion limit, reseeds the global RNG or performs I/O at import time.
- **`modMul64`:** `modMul64` of `051-pypy_idioms.py` uses the float-reciprocal method and `__pypy__.intop` behind a guard that detects PyPy, with a plain-`int` fallback that returns identical results. It is the only module allowed to import a PyPy-specific name, and that import is guarded.

### Numeric Policy

- **Division:** Floor division and modulo are Python's (floor toward negative infinity).
- **Fractions:** `Fraction(float)` keeps the binary float, not the intended decimal; exact rational inputs are integer pairs or strings.
- **Bit Operations:** Python big-int bit operations are not constant-time machine instructions: `_22`, `_45` and `_56` charge `O(n / 64)` per word-level operation and state the bit width of every mask. Negative bit patterns are rejected or normalized explicitly.
- **Miller–Rabin:** Deterministic Miller–Rabin in `_14` is proved only below the recorded bound (3.3e24 with the fixed base set); above it `isProbablePrime` is the only honest name. Arbitrary precision does not extend the proof domain.
- **`020-polynomial.py`:** `020-polynomial.py`: NTT paths require an NTT-friendly prime; `convolutionArbitraryMod` reconstructs through three NTT primes; `convolutionExact` packs coefficients into one big int under a documented coefficient bound. FPS inverse, log, exp and sqrt require the characteristic, unit and square-root preconditions the module's Contracts name.
- **`_39` Transforms:** `_39`: XOR, AND and OR inverse transforms stay exact over integers (divisibility by the transform length) or use modular unit inverses; the float `/=` of the reviewed source is never copied. Bitmask transforms require a power-of-two length; gcd and lcm transforms require integer indices within the stated bound.
- **`solveLinearApprox`:** `_21`: `solveLinearApprox` uses partial pivoting with a stated tolerance and reports the residual.
- **Potentials:** `_37`: potentials are initialized by Bellman–Ford when any cost is negative, and a negative cycle in the initial residual graph is a rejected input. Zero potentials are correct only for nonnegative costs.

### Structural and Domain Contracts

- **Containers:** Vertices are `0..n-1`, ranges are half-open `[l, r)`, and an empty-range fold returns the identity. A monoid is a pair of `op`/`e` callables (acted monoids add `mapping`, `composition`, `id`) in place of the C++ monoid object.
- **Graph Inputs:** Graph inputs are adjacency lists (`buildAdj`) or CSR arrays (`buildCsr`). Multigraphs, self-loops and disconnected graphs are accepted unless a function says otherwise; `_34` edge ids distinguish parallel edges, and `_35` reports isolated vertices and empty graphs.
- **Input and Output:** `_01`: `os.read`/`os.write` paths are benchmarked against buffered `sys.stdin.buffer` before use. Interactive programs use `Interactive`, which flushes after every query.
- **`031-ordered_multiset.py`:** `031-ordered_multiset.py`: `list.insert` is linear, so `bisect`-based structures never claim logarithmic insertion. The module states the measured per-operation cost of the bucketed list (amortized square-root blocks) and of the treap (expected logarithmic), derived independently of PyRival's claims. `FastSet` (64-ary bit tree) is the integer-key fast path.
- **Sparse Tables:** `_13`: the sparse table's `O(1)` query holds for idempotent operations only; `DisjointSparseTable` is the non-idempotent alternative, and empty queries need an explicit identity. `LinearRMQ` builds in linear time over word masks, with bounds derived independently of PyRival `RangeMinimumQuery2`.
- **Maximum Flow:** `_15`: `MaxFlow` augments iteratively; the recursive augmentation and fixed capacity-scaling loop of PyRival `dinic.py` are not copied.
- **Segment Trees:** `_08`, `_29`: noncommutative monoids fold left to right; `maxRight`/`minLeft` predicates must be monotone and accept the identity. `_29` has one `apply(l, r, f)`, and a point update is `apply(p, p + 1, f)`, since Python cannot overload by arity.
- **Rerooting:** `_17`: `Rerooting` is the one rerooting owner, with `combine` and `finalize` callbacks. Trees are forests where stated, and node and edge indices are zero-based.
- **Rollback:** `_18`: the rollback DSU uses union by size without path compression. `WeightedDSU.uniteSets` returns `False` when the two are already connected, as C++ Data Structures row 29 does. Offline dynamic connectivity is the segment-tree-over-time reduction.
- **Persistent Trees:** `_19`, `_56`: persistent trees use parallel node arrays with explicit version ids. The wavelet matrix keeps its compact bit vector internal, as C++ row 17 does; the public rank/select type is `_45.SuccinctBitVector`.
- **Mo's Algorithm:** `_26`: Mo variants state their sort order (block or Hilbert), tie rules and mutation rollback, and avoid a tuple per query by packing (`_51.packPair`).
- **Randomized Routines:** `_27`: every randomized routine takes a caller-controlled `random.Random`; Monte Carlo and Las Vegas labels are explicit. `_14` owns its Pollard-rho loop and shares only this RNG policy.
- **State Search:** `_40`: `aStar` reopens closed states under a merely admissible heuristic; a no-reopen contract requires a consistent one. Depth and time budgets and duplicate-state policies are parameters, not defaults.
- **Floating-Point Geometry:** `_41`: tolerances are scale-aware and documented; Welzl's minimum enclosing circle shuffles with the caller's seed; residual checks accompany every returned intersection.
- **DP Templates:** `_43`: digit DP, profile DP and interval DP are templates with callbacks and do not hide problem-specific state proofs. `_58` owns Sprague–Grundy and retrograde analysis.
- **Low PyPy Value:** `_44`, `_45`, `_46`, `_49`, `_50`, `_62`, `_63` have low PyPy value (big-int masking, pointer-heavy nodes, exponential search, probabilistic structures rarely needed in contests). They stay Esoteric with explicit resource bounds.

## Ownership Boundaries

### Mirrored Rows

Every row except `051-pypy_idioms.py` mirrors C++ owner rows. The C++ inventory is the full contract, and the Python row is its documented reduction. `_NN` names module `0NN-*.py`, and owners are given as `folder/row` (`01` Core, `02` Data Structures, `03` Geometry, `04` Graphs, `05` Mathematics, `06` Miscellaneous, `07` Strings).

| Module | Tier | C++ Rows |
|---|---|---|
| `000-template.py` | Basic | 01/01 |
| `001-io.py` | Basic | 01/23, 06/50 |
| `002-search.py` | Basic | 05/02 |
| `003-number_theory.py` | Basic | 05/01, 05/04, 05/06–09, 05/21 |
| `004-combinatorics.py` | Basic | 05/05, 05/12, 05/19, 06/07, 06/53 |
| `005-sequences.py` | Basic | 02/05, 02/08, 02/27, 02/30, 06/04, 06/08, 06/11, 07/09 |
| `006-dsu.py` | Basic | 02/01 |
| `007-fenwick.py` | Basic | 02/02, 02/11 |
| `008-segmenttree.py` | Basic | 02/03 |
| `009-graph.py` | Basic | 04/01–03, 04/05, 04/06, 04/08, 04/43, 06/51 |
| `010-strings.py` | Basic | 07/01–03, 07/05, 07/08, 07/15 |
| `011-geometry.py` | Basic | 03/01–04, 03/15 |
| `012-dp.py` | Basic | 05/67, 06/13, 06/29, 07/18, 07/19 |
| `013-sparsetable.py` | Basic | 02/04, 02/28, 02/54 |
| `014-prime_factor.py` | Advanced | 05/07, 05/08, 05/31 |
| `015-flow.py` | Advanced | 04/19, 04/30, 04/37 |
| `016-matching.py` | Advanced | 04/21–23 |
| `017-tree.py` | Advanced | 04/07, 04/14–17 |
| `018-rollback.py` | Advanced | 02/09, 02/29, 04/26 |
| `019-persistent.py` | Advanced | 02/18 |
| `020-polynomial.py` | Advanced | 01/19, 05/13, 05/14, 05/22 |
| `021-matrix.py` | Advanced | 01/13, 01/15, 05/16 |
| `022-bitset.py` | Advanced | 02/62, 04/40, 06/06, 06/12, 06/22, 07/19 |
| `023-trie.py` | Advanced | 02/26, 07/04 |
| `024-aho.py` | Advanced | 07/06 |
| `025-suffix.py` | Advanced | 07/07, 07/10 |
| `026-offline.py` | Advanced | 02/23, 02/32, 02/33, 02/59, 04/07, 06/16, 06/20, 06/21 |
| `027-randomized.py` | Advanced | 06/01, 06/18 |
| `029-lazysegmenttree.py` | Advanced | 02/00, 02/12 |
| `030-dp_optimization.py` | Advanced | 05/27, 05/53, 06/29, 06/34 |
| `031-ordered_multiset.py` | Advanced | 02/19, 02/36, 02/64 |
| `032-line_envelope.py` | Advanced | 02/21, 02/22 |
| `033-twosat.py` | Advanced | 04/18 |
| `034-lowlink.py` | Advanced | 04/09, 04/27 |
| `035-eulertrail.py` | Advanced | 04/10 |
| `036-shortest_paths.py` | Advanced | 04/05, 04/12, 04/13 |
| `037-mincostflow.py` | Advanced | 04/20, 04/23 |
| `038-number_theory_advanced.py` | Advanced | 05/03, 05/05, 05/10–12, 05/18, 05/30, 05/31, 05/33 |
| `039-transform_algorithms.py` | Advanced | 05/24 |
| `040-state_search.py` | Advanced | 04/13, 04/43, 06/30, 06/35, 06/36 |
| `041-geometry_float.py` | Advanced | 03/01, 03/02, 03/06, 03/08, 03/14 |
| `042-functionalgraph.py` | Advanced | 04/11, 06/14 |
| `043-dp_advanced.py` | Advanced | 04/73, 06/31–33, 06/52 |
| `044-exact_geometry.py` | Esoteric | 03/12 |
| `045-succinct.py` | Esoteric | 02/40 |
| `046-fmindex.py` | Esoteric | 07/29, 07/36 |
| `047-algebraic.py` | Esoteric | 05/15 |
| `048-combinatorial_species.py` | Esoteric | 05/40, 05/64 |
| `049-sat.py` | Esoteric | 06/26 |
| `050-approximation.py` | Esoteric | 05/17 |
| `052-heaps.py` | Basic | 02/25 |
| `053-eertree.py` | Advanced | 07/13 |
| `054-lyndon.py` | Advanced | 07/14, 07/41 |
| `055-geometry_advanced.py` | Advanced | 03/05, 03/07, 03/10, 03/11, 03/13, 03/15 |
| `056-wavelet_matrix.py` | Advanced | 02/17 |
| `057-rational.py` | Advanced | 05/20 |
| `058-game_theory.py` | Advanced | 05/25 |
| `059-graph_advanced.py` | Advanced | 04/24, 04/25, 04/35, 04/36, 04/49, 04/67 |
| `060-sqrt_decomposition.py` | Advanced | 02/06, 02/53 |
| `061-interval_map.py` | Advanced | 02/24 |
| `062-exactcover.py` | Esoteric | 06/25 |
| `063-probabilistic_sketches.py` | Esoteric | 06/45 |

### Shared Tasks

Each task that several modules need has one owner:

- **GF(2) Elimination:** GF(2) elimination is `021-matrix.py`, while `022-bitset.py` keeps bit tricks and `XorBasis`.
- **Meet-in-the-Middle:** Meet-in-the-middle is `040-state_search.py`.
- **Common Subsequence and Substring:** LCS is `012-dp.py`, with the bit-parallel `bitsetLcs` in `022-bitset.py`; longest common substring is `025-suffix.py`.
- **Modular Inverse and CRT:** The Basic modular inverse is `003-number_theory.py` and general CRT `038-number_theory_advanced.py`.
- **Rotation and Lyndon:** `minRotation` is `010-strings.py` and Lyndon factorization `054-lyndon.py`.
- **Running Median:** Running median and removable heaps are `052-heaps.py`, not `031-ordered_multiset.py`.

## Testing

- **Rules:** Testing follows `05-testing.md`.
- **Python Tests:** Python tests add singular and composite-modulus algebra and exact/approximate pairs, and cross-check the C++ variants without copying their assumptions.
- **Oracles:** External oracles may use third-party packages.

## Legacy Obligations

- **`old_crt.py`:** `OLD/Team Notebook/src/math/old_crt.py`: `inv` is the reference for `_03.inverseXgcd` and `findMinX` (pairwise-coprime CRT) for `_38.crt`. Both lack input validation and the non-coprime case, which the active modules add.
- **`old_lcs.py`:** `OLD/Team Notebook/src/misc/old_lcs.py`: the LCS length and witness reference for `_12.lcsWitness`. It prints instead of returning and uses `O(n * m)` memory.
- **`old_lcssubstr.py`:** `OLD/Team Notebook/src/misc/old_lcssubstr.py`: the longest-common-substring witness reference for `_25.longestCommonSubstring`, which returns spans instead of a printed string.

## Left Out

### Inventory Audit (2026-09-27)

An operation left out here comes back only for a concrete Python use case with an inventory update.

**Left Out:**

- **Python Barrett, Montgomery, modint and bigint wrappers; ISA kernels; weighted blossom; dynamic planarity; segment tree beats; link-cut and Euler-tour trees; implicit treap sequence operations (range reverse); persistent union-find; high-dimensional geometry; multivariate symbolic algebra; large-FPS composition; Min_25 and Meissel–Lehmer beyond Lucy; k-shortest walks; min-cost b-flow; Dirichlet series; Nim product; research string indexes beyond the explicit rows:** left out deliberately.

### Catalog Sweep (2026-10-06)

The libraries PyRival and ac-library-python, the problems of Library Checker, and the articles of cp-algorithms were compared with this folder.

**Left Out:**

- **PyRival `tools/stress_tester.py`, `tools/interactive_runner.py`:** contest tooling belongs to `09-Contest Testing`.
- **PyRival `Fraction.py`, `CFraction.py`, `as_integer_ratio.py`:** `fractions.Fraction` and `float.as_integer_ratio` cover them (`_57` keeps continued fractions).
- **PyRival `memoize.py`, `py3k.py`, `ostream.py`, `Node.py`, `LinkedList.py`, `tree_repr.py`, `bootstrap_ast.py`:** `functools.cache`, Python 3 only, no C++-style streams, no pointer linked lists; the AST rewriter is replaced by the generator trampoline.
- **PyRival `Treap.py` hash-set/map variants and `LazySegmentTree` with fixed `max`:** superseded by `_31` treap and `_29` generic lazy tree.
- **PyRival `hill_climbing.py`, `interpolate.py` (float), `maximum_matching.py` (randomized Tutte rank):** heuristics and Monte Carlo cardinality are below the deterministic `edmondsBlossom` in `_16`; float interpolation is covered by `_20.interpolate` over a modulus and `_21.solveLinearApprox`.
- **ac-library-python `modint.py`:** no Python modint wrapper by policy.
- **Library Checker families:** excluded for low PyPy value or research scope:
  - `range_chmin_chmax_add_range_sum` (beats), `dynamic_sequence_range_affine_range_sum`, `range_reverse_range_sum` (implicit treap), `persistent_queue`, `persistent_unionfind`, `range_parallel_unionfind`, `static_range_lis_query`, all `dynamic_tree_*`, `vertex_add_range_contour_*`, `common_interval_decomposition_tree`.
  - `k_shortest_walk`, `min_cost_b_flow`, `general_weighted_matching`, `chordal_graph_recognition`, `chromatic_polynomial`, `counting_c4`, `incremental_scc`, `st_numbering`, `three_edge_connected_components`, `tree_decomposition_width_2`, `global_minimum_cut_of_dynamic_star_augmented_graph`.
  - `convolution_mod_large`, `multivariate_convolution*`, `convolution_F_2_64`, `mul_mod2n_convolution`, `mul_modp_convolution`, `min_plus_convolution_concave_arbitrary`, all `polynomial/*` beyond division, inverse, log, exp, pow, sqrt, Taylor shift, multipoint evaluation and interpolation, all `set_power_series/*` beyond `subset_convolution`, `big_integer/*` (native `int`), `sparse_matrix_det`, `characteristic_polynomial`, `hafnian_of_matrix`, `pfaffian_of_matrix`, `adjugate_matrix`, `bernoulli_number`, `dirichlet_*`, `gcd_of_gaussian_integers`, `nim_product_64`, `sum_of_multiplicative_function*`, `two_square_sum`, `counting_squarefrees`, `many_factorials`, `factorial` (large), `q_binomial_coefficient_prime_mod`, `stirling_*_fixed_k`, `stirling_*_small_p_large_n`, `sum_of_exponential_times_polynomial*`.
  - `runenumerate`, `wildcard_pattern_matching`, `prefix_substring_lcs`, `palindromes_in_deque`, `euclidean_mst`, `manhattanmst`, `convex_layers`, `all_furthest_neighbors`, `count_points_in_triangle`, `static_rectangle_add_rectangle_sum`, `rectangle_add_point_get`, `dynamic_point_set_rectangle_affine_rectangle_sum`, `point_set_range_sort_range_composite`, `point_set_range_composite_large_array`, `range_affine_range_sum_large_array`.
- **cp-algorithms articles:** excluded are Montgomery multiplication, balanced ternary, Gray code, arbitrary-precision arithmetic, sqrt tree, randomized heap, D'Esopo–Pape, MPM/push-relabel, Stoer–Wagner, strong orientation, Kirchhoff, second-best MST, edge/vertex connectivity, tree painting, Delaunay/Voronoi, vertical decomposition, point location, planar faces, 15-puzzle, scheduling, suffix tree, Kraut determinant, counting labeled graphs, bishops placement.

### SUP26 Re-review (2026-11-10)

SUP26 re-read every omission recorded here before 2026-11-08 and kept them all; the decision is in [omissions.md](<../../00-Guidelines/23-Sweep Ledgers/omissions.md>) and the reading in [the re-review](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-duplicate-rereview.md>).

### Omission Sweep (2026-12-25)

The scan of the libraries that Library Checker users link ([00-profile-libraries.md](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-profile-libraries.md>)) covered folders 02 to 07. One of its finds also answers a backlog entry of this folder: `randomPrime` returns to row 027, since KEMUNIKU counts as its contest source ([00-sources.md](00-sources.md#fetched-2026-12-25-omission-sweep)).

## Backlog

Operations that no contest catalog asks for exactly wait in the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>), section 08-Python, until a contest source asks for exactly one of them (`09-sources.md`, Scope Matching); restructure R3 (SUP38, 2026-12-15) moved 9 of this folder's planned or missing operations there ([research](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-scope-research.md>)). The dated sections above record what each sweep adopted, returned or planned on its day: an operation they name that its row no longer lists is in the backlog, and the inventory row decides.
