# 011-functionalgraph.hpp — Evidence

Owned by package GR26 (functional graphs); omissions are in [00-notes.md](00-notes.md#gr03gr26-re-audit-omissions) and its [GR26 section](00-notes.md#gr26-omissions-2026-12-22).

## Contracts

### Scope

The row covers static all-vertex queries, ordered cycle and walk aggregates and one-orbit constant-memory analysis. Successor updates and fully dynamic functional-graph maintenance need a dynamic-tree design and are outside this static row. Generic Floyd and Brent cycle finding on an arbitrary step function is Miscellaneous `014-cyclefinding.hpp` ([00-notes.md](00-notes.md#ownership-boundaries)).

### FunctionalGraph

The header owns static partial successor functions. The canonical input is a `vector<int>` of size at most `INT_MAX` whose entries are vertices in `[0,n)` or `-1`. The `Graph`/`CsrGraph` adapter requires directed input with at most one outgoing arc per vertex; two parallel arcs are invalid even when their targets agree. Edge weights are ignored; aggregates use a separate vertex-indexed label vector. The structure owns its data, so later input edits do not invalidate queries. Public preprocessing arrays are read-only; reassignment rebuilds the snapshot.

A missing successor ends the walk; it creates no shared absorbing vertex or implicit self-loop. A terminal vertex is real: its zero-step jump and self-distance succeed, one further step gives `-1`, and two terminated walks never meet at `-1`. An empty graph can be constructed and has no cycles; every vertex query still requires a valid vertex.

`FunctionalGraph` exposes `successor`, connected `component`, `cycle` ID (`-1` when terminating), `entry` (first cycle vertex or terminal), `depth` (edges to entry) and `position` (`-1` off the cycle). Each `cycles[c]` follows successors from that cycle's smallest vertex. Cycle components are numbered by increasing smallest cycle vertex, then terminating components by increasing terminal vertex. `tin/tout` are half-open subtree intervals of the reverse forest obtained by deleting cycle arcs; each cycle vertex and each terminal is a separate reverse-tree root. The order of the trees, and of the children of a vertex, is not part of the contract. The other fields (`node`, `pre`, `mate`, `cohort`, `cohort_at`) are internal and explained under Correctness and Bounds.

`jump(u,k)` accepts the whole unsigned 64-bit count range. `distance(u,v)` returns the shortest directed walk length, or `-1`; `reachable` is its Boolean form; self-distance is zero. `orbitLength(u)` is the number of different vertices the walk from `u` visits, `u` included.

`firstMeeting(u,v)` returns the first time at which walkers moving one edge per tick occupy the same real vertex, or `-1`; this synchronous contract differs from intersecting the two reachable sets. `rendezvous(u,v)` lets each walker choose its own number of steps: it returns the `(x, y)` with `jump(u, x) = jump(v, y)` a real vertex that has the least `max(x, y)`, then the least `min(x, y)`, then `x >= y`, or `(-1, -1)` when the walks share no vertex (POI 2012 Rendezvous). LeetCode 2359 wants the common vertex with the least longer walk and, on a tie, the least index: with `{x, y}` present, take the least `(max(distance(u, w), distance(v, w)), w)` over the reachable ones among `jump(u, x)`, `entry[u]` and `entry[v]`. With equal entries every other common vertex is farther from both, and with different entries the two entries are the only candidates.

`jumpAll(k)` returns `jump(u, k)` for every vertex in O(n) time and memory for any `ulng` k.

`jumpInverse(u, k)` lists every `v` with `jump(v, k) = u`, exactly `k` steps and not the first arrival, so a walk may already have passed `u`; the order is unspecified and any `ulng` k is allowed. The time is O(1 + output). `jumpInverseCount(u, k)` is the length of that list in O(log n) without building it. Codeforces 208E asks for this number, on which listing would be quadratic (a star queried at its centre).

`predecessorCountAll(k)` returns for every `v` the number of `u` with `distance(u, v)` in `[0, k]`, `v` included, each `u` once (ICPC World Finals 2019 H). `pushSumAll(values, k)` returns for every `v` the sum of `values[u]` over all steps `x` in `[1, k]` and all `u` with `jump(u, x) = v`: every vertex passes its value along `x` times, and the results of the `k` choices of `x` are added; a value that walks past an end is lost. `T` is a commutative ring constructible from `ulng` (a modint, or `ulng` itself modulo 2^64). A signed `T` must hold `k` times the sum of `|values|`: the pass adds and subtracts values along the way, but each value enters any partial sum at most `k` times. AtCoder ABC310 G asks this sum divided by `k`. Both take O(n) time and memory for any `ulng` k.

`<<` writes `successor`, separated by single spaces (nothing for an empty graph); the `debugView` hook records the row's fields in the order `successor`, `component`, `cycle`, `entry`, `depth`, `position`, `tin`, `tout`, `cycles`.

### cycleAggregates and cycleAggregate

`cycleAggregates(values, mon)` folds each canonical stored cycle in successor order under the monoid `mon` (`S`, `op`, `e`; [stored-object contract](<../../02-Data Structures/Docs/000-monoids.md#monoid-contract>); formerly `(values, identity, op)`). `cycleAggregate(u, values, mon)` rotates the fold to `entry[u]` and excludes all tail labels; it returns `{false, e()}` for a terminating component. `M` is deduced from `mon`, so callers pass a preset object or `Monoid{id, op}`. The label count must equal n. These direct variants need no aggregate preprocessing and work with ordered, noncommutative monoids.

### FunctionalFoldResult and FunctionalGraphFold

`FunctionalGraphFold<M>(g, values, mon = {})` (formerly `<T, Op>` with `(id, op)`) owns a graph, a label snapshot and the monoid, kept as `m`, and stores one ordered block per vertex. `M` follows the [stored-object contract](<../../02-Data Structures/Docs/000-monoids.md#monoid-contract>): `op` associative with two-sided identity `e()`, static or `const` member functions. The caller's arithmetic and storage must hold every intermediate aggregate. `fold(u,k)` folds up to k **visited vertices**, starting with u, and returns `{next,count,value}`. The terminal is included once, then `next=-1`, and `count<k` reports early termination. A zero count returns u and `e()`. Cyclic walks always consume the full count, `UINT64_MAX` included. Every label sum formed while folding stays within the walk of `k` vertices. Labels can also represent outgoing edges, with the terminal's label the identity when there is no edge to count. `cycleAggregate(u)` gives the rotated full-cycle result from the precomputed blocks.

`maxStep(u, pred, limit = ULLONG_MAX)` returns the largest `k <= limit` such that `pred(fold(u, k).value)` holds, never more than the vertices available on a terminating walk. `pred` must hold for `e()` (asserted) and be monotone: once false for some `k`, false for every larger `k`. The smallest `k` at which a monotone predicate becomes true (`step_until` in other libraries) is `maxStep` of its negation plus one, when that is at most `limit`. The search climbs the tail by jump pointers (a pointer is taken only if its steps are within the bound and the predicate still holds, otherwise one vertex), then counts whole laps by exponential search on powers of the rotated lap aggregate, squaring only while the predicate accepts the next power, and finally climbs through the last partial lap. `S` must hold more than the answer: the constructor folds blocks of up to `n` labels, and the search tries folds of up to `n` vertices past the answer and of up to about twice the answer, and one whole lap when `limit` leaves room for one after the tail. Squaring stops at the first rejected power, so nothing longer is formed. With a predicate that is not monotone or an operation that is not associative (rounded floating-point sums) the result is some `k <= limit`, still in the stated number of operations: a rejected skip of `len` steps bounds the rest of its climb by `len - 1` steps, and the last climb covers one lap at most. Cost: O(log(n + 1) + log(k + 1)) operations and predicate calls for answer k; O(log(k + 1)) temporary label values.

`<<` writes the successors on the first line and the labels in vertex order on the second (`S` needs a stream `<<`; two empty lines for an empty graph); the `debugView` hook records `FunctionalGraph`'s fields, then `values`. `FunctionalFoldResult` prints `next count value`, and its hook the same three by name.

### FunctionalOrbit and functionalOrbit

`functionalOrbit(next,start)` is an independent Floyd alternative for one starting vertex, avoiding whole-graph preprocessing when only one orbit is needed. It uses constant auxiliary memory and returns `{entry,tail,cycle_length}`, with zero cycle length for termination. Only `next.size()` and `start` are asserted, once at entry; the successor domain (`next[u]` is `-1` or a vertex) is the caller's contract and is not checked per step, since checking the whole vector would cost O(n). `<<` writes `entry tail cycle_length`, and the hook records the three by name.

### Correctness and Bounds

Indegree-zero peeling removes every vertex outside cycles: in a terminating component every vertex peels, and in a cyclic component the cycle vertices keep one incoming cycle edge, so scanning the survivors finds exactly the cycles. The peel order also visits every child before its parent in the reverse forest, so it sums subtree sizes and finds the deepest child of each vertex. Reversing it propagates component, entry and depth and hands out preorder intervals: the deepest child of `v` starts at `tin[v] + 1`, and the others fill `v`'s interval from its end. The roots of a cycle are numbered from its last vertex to its first, so that the successor of every vertex but a terminal and the last vertex of a cycle precedes it in preorder. Everything is iterative and O(n) in time and memory. Past a violated precondition, with assertions off, every operation stays bounded (`03-cpp.md`, Toolchain and Judges): the constructor treats a successor outside `[-1, n)` as the end of the walk, the fold structs give a missing label the identity, and each operation that loops returns its no-answer value for a vertex outside `[0, n)`. The Lite forms do the same.

Jump pointers (Myers's scheme) sit in preorder: `node[tin[u]]` holds the index `up` of the successor, and an index `skip` that lies `len` steps on, where a vertex whose successor `p` has the same `len` as `p`'s own `skip` joins both blocks and itself (`2 * len + 1` steps), and any other vertex points at `p` with `len = 1`. Roots (a terminal, the last vertex of a cycle) have `len = 0`. The length depends on the distance to the root alone. A climb takes `skip` when it does not overshoot and `up` otherwise, and reaches any vertex on the way to the root in O(log n) steps. `top` is the start of the run of consecutive indices ending at `i` in which each index is the successor of the next, so a target inside the run is read off as `pre[i - left]`.

`jump` climbs `k <= depth[u]` steps this way. Past the tail, `mate[u]`, the cycle vertex in step with `u` (`jump(u, x) = jump(mate[u], x)` for `x >= depth[u]`), gives the answer by its position and `k` modulo the cycle length, and a terminating walk returns absence, so full 64-bit counts need no further levels. Query time is O(log(n+1)), with O(1) work after reaching a cycle. `jumpAll` visits the vertices in preorder and keeps the current root path indexed by depth: the last vertex seen at each smaller depth is the ancestor there.

A target outside a cycle is reachable exactly when it is an ancestor in the source's reverse tree, at the depth difference. A cycle target in the same component is reached after the source's tail plus the forward cycle offset. So distance and reachability are O(1), and a distance is at most n−1.

Preimages: `cohort` holds the vertices sorted by `tin[mate]`, then depth, then `tin` (two stable counting passes over the preorder). For `u` on a cycle, `jump(v, k) = u` holds exactly when `depth[v] <= k` and `v` is in step with the cycle vertex `w` that lies `k` steps before `u`; these are the leading vertices of `w`'s group, which starts at `w` itself. For any other `u`, the preimages are the vertices of `u`'s subtree at depth `depth[u] + k`; they all have one mate, so they are consecutive in `cohort`. Since the deepest child comes first, the vertex at index `tin[u] + k` lies `k` levels below `u` exactly when some vertex does, and it is then the first of them. Both runs are read until their condition fails, or their end is found by binary search.

Walkers of different depths cannot meet while either is in a tail, since a common tail vertex would give them equal remaining depths; so terminating walks never meet then, and cyclic walks meet exactly when they have the same mate, first at the larger tail depth. Walkers of equal depth can meet only when their entries agree. Their pointers then have equal lengths, so both climb together, taking `skip` while the two targets differ and one step otherwise, until they stand on one vertex. `firstMeeting` takes O(log(n+1)) time and returns at most n−1 for a present meeting.

For `rendezvous`, walkers with the same entry have a lowest common vertex in one reverse tree (the entry at the latest), and any other common vertex is later on both walks, so lifting the deeper walker and one `firstMeeting` give the least `x` and `y` at once. With different entries on one cycle, the first common vertex of a walk that waits at its own entry is that entry, and every common vertex lies past one of the two entries, so the two candidates are "`v` walks to `entry[u]`" and "`u` walks to `entry[v]`", and the smaller by the stated order is the answer.

`predecessorCountAll` and `pushSumAll` share one pass over sources `u` with weight `w` for `x` in `[0, k]` (`pushSumAll` first moves every value one step and uses `k - 1`). On its reverse tree, `u` adds `w` to itself and `-w` to its ancestor `k + 1` steps on, and subtree sums collect the rest. On the cycle, the steps left after the tail cover whole laps, kept as one sum per cycle, and an arc from `entry[u]`, kept as differences at its two ends; for `predecessorCountAll` the arc is cut at one lap, so each source counts once. The step counts are `k - depth[u]`, never `k + 1`, so `UINT64_MAX` does not overflow.

A fold stores with each vertex the ordered product of the `len` labels its pointer passes, built from the successor's block and its `skip`'s block, so any walk is folded by the same climb in O(log(n+1)) operations and in walk order. A long cyclic fold is the tail, whole laps of one fixed rotated cycle, and a final prefix; repeated squaring computes powers of that lap aggregate, which needs only associativity, since it is always the same ordered product, and neither commutativity nor inverses. Missing successors truncate before a nonexistent label is read. Construction uses O(n) monoid operations and storage; a walk fold O(log(n+1)+log(k+1)) operations, a preprocessed cycle fold O(log(n+1)), a direct one-cycle aggregate O(cycle length), and direct all-cycle aggregation O(n). These bounds count constant-size monoid values; variable-sized labels add their own costs.

`functionalOrbit` runs Floyd's two-speed pointers, which Laaksonen (16.4, Sources) describes for the cyclic case; the argument here is self-contained and covers termination too. Write `x_0 = start`, `x_(i+1) = next[x_i]`, and `x_(i+1) = -1` once `x_i = -1`, as the code's `step(-1) = -1` does. After `t` rounds the pointers hold `x_t` and `x_(2t)`. A terminating orbit repeats no real vertex, since a repeat would cycle forever, so the pointers cannot meet at a real vertex and one of them reaches `-1` within `μ + 1` rounds, `μ` here the depth of the last real vertex; retracing from `start` finds that vertex. A cyclic orbit with tail length `μ` and cycle length `λ` never reaches `-1`, and `x_i = x_j` with `i < j` holds exactly when `i >= μ` and `λ` divides `j − i` (each vertex has one successor, so the walk repeats only from its first repeated vertex on). So `x_t = x_(2t)` with `t >= 1` holds exactly when `t >= μ` and `λ` divides `t`, and the first meeting comes at the least such `t`, at most `μ + λ`. Then one pointer restarts at `x_0` while the other continues from `x_t`, both one step per round: after `i` rounds they hold `x_i` and `x_(t+i)`, which are equal for `i = μ`, since `λ` divides `t`, and differ for `i < μ`, since `x_i` lies on the tail and `x_(t+i)` on the cycle. So they meet at the entry after exactly `μ` rounds, and one lap from it measures `λ`. O(μ + λ + 1) time, O(1) auxiliary memory.

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header, with what it protects.

- `explicit FunctionalGraph(vector<int> next = {})`
  - Guard, `for (int &v : successor) { assert(-1 <= v && v < n); if (0 <= v && v < n) { ++degree[v]; } else { v = -1; }}`: past the assertion under `NDEBUG`, a successor outside `[-1, n)` ends the walk, where every later loop would otherwise read outside the arrays.
- `FunctionalGraphFold(FunctionalGraph g, vector<S> labels, M mon = {})`
  - Guard, `labels.resize(graph.n, m.e())`: past the assertion under `NDEBUG`, a missing label is the identity and a surplus one is dropped, instead of a read outside `labels`.
- `explicit SuccessorsLite(const vector<int> &successor)`
  - Guard, `for (int &v : next) { assert(-1 <= v && v < n); if (0 <= v && v < n) { ++degree[v]; } else { v = -1; }}`: as in `FunctionalGraph`, on the stored copy. The derived constructors read their own parameter only at vertices with a depth or a pointer of more than one step, whose successor is valid.
- `FunctionalGraphFoldLite(const vector<int> &next, const vector<T> &values, F op, std::type_identity_t<T> e)`
  - Guard, `this->values.resize(n, e)`: as in `FunctionalGraphFold`; the blocks written per vertex would otherwise leave `leap`.

### Lite Forms

`011-functionalgraph_lite.hpp` (`03-cpp.md`, Lite Forms) takes the successor array itself, `-1` where a walk ends ([00-notes.md](00-notes.md#lite-forms)). Grab prints, printing not counted, `FunctionalGraphLite` in 83 lines, `JumpInverseLite` in 79 and `FunctionalGraphFoldLite` in 88, bases included.

- `SuccessorsLite`, the shared base: `successor`, `cycle`, `entry`, `depth`, `position`, `cycles` as the header's, and the header's jump pointers `skip` and `len`, by vertex instead of by preorder index. `SuccessorIntervalsLite` adds `tin` and `tout`; its preorder differs from the header's.
- `FunctionalGraphLite(next)`: `jump`, `distance`, `reachable`, `firstMeeting`, `orbitLength`, in the header's bounds.
- `JumpInverseLite(next)`: `jumpInverse` and `jumpInverseCount`, a struct of its own because they do not fit beside the walk queries. It sorts `cohort` with `std::ranges::sort`, so setup is O(n log n), and finds both ends of a run by binary search, so `jumpInverse` takes O(log n + output): the header's deepest-child preorder and counting passes do not fit.
- `FunctionalGraphFoldLite(next, values, op, e)`: `fold`, returning `FunctionalFoldResultLite`, and `cycleAggregate`, in the header's bounds, the monoid given as the callable `op` and its identity `e`.
- Left out: `component` (a cycle ID and an entry identify it); `successors`, since the forms take the array; the direct `cycleAggregate` of labels given per call, which `FunctionalGraphFoldLite` answers for stored ones; `jumpAll`, `rendezvous`, `cycleAggregates`, `predecessorCountAll`, `pushSumAll` and `maxStep`, which do not fit under the cap beside the operations contests use more; `functionalOrbit`, which grab prints within 88 lines from the header.
- Kept assertions: every successor, vertex argument and label count (the 12 probes `lite-*`). Dropped: the size bound of `next`.

## Feature-to-Test Map

[011-functionalgraph_tester.py](<../../96-Local Testing/04-Graphs/011-functionalgraph_tester.py>) runs the header through the shared contest runner, with [independent C++ oracles](<../../96-Local Testing/04-Graphs/011-functionalgraph_tester.cpp>). Quick exhausts maps through n=3, adds 80 random cases and 20,000-vertex fixtures, and omits sanitizers. Full exhausts n=5, adds 700 random cases and 200,000-vertex fixtures. Stress exhausts n=6, adds 5,000 random cases and 500,000-vertex fixtures.

| Features | Independent verification |
|---|---|
| Cycle and tail decomposition, canonical ordering and components | All 8,477 partial successor maps through n=5; visited-vertex sequences find first repeats and termination independently, cycle rotations are normalized by their minimum vertex, and terminal components are checked separately. |
| Jump, orbit length, distance and reachability | Explicit unique-orbit positions and membership on every vertex pair; counts include zero, n and n+1, 2^63−1, 2^63, `UINT64_MAX−1` and `UINT64_MAX`. |
| Synchronous first meeting | Explicit simulation in the product state space `(u,v)` until coincidence, termination or a repeated pair; the oracle uses no depth or phase formula. |
| `jumpInverse`, `jumpInverseCount` | Every vertex and every count of the jump list and through 2n+3, on every enumerated and random map: the sorted list and its length against the jumps of all vertices; counts at every depth on a star of up to 500,000 vertices, on chains, cycles and tails against `jumpAll`. |
| `rendezvous` | Every vertex pair of every small map: the least triple over all pairs of positions of the two explicit walks; meeting vertices on the large fixtures. |
| `predecessorCountAll` | Every count as for `jumpInverse`: a count along the explicit walks; the closed form on the terminal chain. |
| `pushSumAll` | Every count as for `jumpInverse`, over `ulng`, `ModIntMini` and `ModInt`: doubling over all 64 bits of the count, itself checked against literal walks through 2n+3; the full-range count on the large cycle. |
| Reverse-tree intervals, jump pointers and adapters | Every Graph, CSR and vector construction on every small case; independent ancestor walks, the vertex each pointer and each preorder run names, and component order; all ignored weight extremes and the direct `successors` helper. |
| Floyd single-orbit analysis | Returned entry, tail and cycle length against visited sequences for every small starting vertex; large terminating and cyclic orbit fixtures. |
| Direct and preprocessed cycle aggregates | Literal successor-order folds in canonical and entry-rotated order; terminal false/identity result; strings and noncommutative 2×2 matrices through `Monoid`; a capturing-lambda sum modulo 7 and 10^9+7 (runtime state) for `cycleAggregates`. |
| `FunctionalGraphFold::fold`, `FunctionalFoldResult`: walk folds | Literal walks for every count through 2n+3, including terminal consumption once, zero counts and lengths beyond termination; random labels on the large fixtures; the same walk oracle for `FunctionalGraphFold` over the capturing-lambda modular sum. |
| Full-width ordered folds | A separate fixed-64-level reference stores truncated block lengths, without cycle decomposition or repeated-cycle powers. Exact 128-bit signed sums on every exhaustive map; noncommutative matrix products on 700 random maps and permutations. |
| Boundaries and ownership | Default and explicit empty constructors, singleton terminal and self-loop, disconnected components, copies and moves, input mutation, snapshot and reassignment, label and graph lifetime; 200,000-vertex terminal chains, cycles and long tails. |
| `jumpAll` | Every vertex against the explicit orbit position for every count in the jump list plus every count through 2n+3, on every enumerated and random map; full-range counts on the 200,000-vertex terminal chain and cycle. |
| `maxStep` | Every enumerated map through n=4 and every random map: step-by-step walk oracle for every vertex, limits {0, 1, 2, n, 2n+3, `UINT64_MAX`}, nonnegative-sum thresholds {0, 1, 2, 5, n, 3n} and ordered string-prefix predicates (targets are walk folds of length 0, 1, n, 2n+3), so order errors are visible. The oracle stops after a step cap past which a still-true predicate means every further lap adds nothing, and then answers the limit. Large chain and full-range cycle fixtures. |
| `<<` and `debugView` of `FunctionalOrbit`, `FunctionalGraph`, `FunctionalFoldResult`, `FunctionalGraphFold` and the hooks of the Lite structs | `printing()`: literal text for a five-vertex map with a cycle and a terminating component, and for the empty map. |
| Lite forms: `FunctionalGraphLite`, `JumpInverseLite`, `FunctionalGraphFoldLite` | The same test functions as the header's (`walkResult`, `inverseResult`, `foldResult`, `large`) on every enumerated, random and large map, and the 64-level reference folds. |
| Every shape above 13 vertices | `branching()`: 60 random maps of 100 to 299 vertices (deep and shallow trees, with and without a cycle) with every operation but `cycleAggregates` and `cycleAggregate` against explicit walks (`maxStep` on random labels, goals and limits), `rendezvous` against the least pair; `large()` on a random map, a deep and a shallow random tree of up to 500,000 vertices. |
| Boundedness past a broken contract | `bounded()`: `maxStep` with a predicate that is not monotone and with rounded sums (at most 200 predicate calls on 4,096 vertices), `fold` and `maxStep` short of a lap whose sum leaves `lng`, signed `pushSumAll` within its bound under UBSan, and, in the build without assertions, vertices -1, `n`, `INT_MIN` and `INT_MAX` in every operation that loops, header and Lite (no such call allocates or reads the graph). Constructors past a broken contract allocate, so they ran once in a scratch probe: 40,000 random maps of up to 11 vertices with successors outside `[-1, n)` and 0 to 23 labels, optimized and under ASan/UBSan without assertions, header and Lite: every answer equals the one on the map with those successors set to `-1` and the labels cut or filled with the identity. |
| Preconditions | 45 checked subprocess probes, 12 of them on the Lite forms: invalid successors and vertices, empty queries, directed, outdegree and parallel-arc adapter requirements, label and value counts, the Floyd start, and `maxStep` vertex and identity-predicate requirements. |

## Commands and Results

AMD Ryzen AI 9 HX 370 under WSL2, Linux x86-64, GNU++20, `-Wall -Wextra -Wconversion -Werror`; GCC 16.0.1 (Ubuntu's 20260322 snapshot) and GCC 14.3.0 (`CXX=g++-14`), clang 21.1.8 with llvm-cov, CPython 3.14.4. All runs below are of 2026-12-22 on the final header and Lite form (logs `~/.cache/cp-checks/GR26`); they replace the runs of 2026-10-17 and 2026-11-10 on the doubling tables.

| Stage of `07-checks.py GR26` | Result |
|---|---|
| `011-functionalgraph full g++` | PASS, 3 configurations, 9,238 maps, 25,372,038 checks per configuration (20 more without assertions), 45 assertion probes; `MEMORY peak=1504MB` |
| `011-functionalgraph full g++-14` | PASS, the same counts; `MEMORY peak=1511MB` |
| `011-functionalgraph stress` | PASS, 3 configurations, 131,427 maps, 443,931,102 checks per configuration (20 more without assertions; ASan-UBSan run 396 s); `MEMORY peak=1556MB` |
| `011-functionalgraph coverage` | PASS, record below |
| extraction `ops`, `testers`, `lite` | PASS: 26 names measured, 19 over 88 lines, none without a Lite form |
| `migration`, `workspace`, `consistency`, `braces`, `08-plan`, `20-consistency`, `24-migration` | PASS |
| `integration` | FAIL in the Windows ABI stage alone, which builds `01-Core` fixtures and none of this row's files: the installed mingw-w64 GCC 13 rejects `07-modint.hpp` line 702 (follow-up on SUP16). It fails the same way on the committed code before this run (`3d6659d`). Run on the final header with that stage skipped (the `python3 -c` command below, log `integration_without_windows.log`), every other stage passes: 221 headers and aggregates, scalar and AVX2 multi-TU, workspace, the AVX2 pragma form |
| `10-merge`, `12-hooks` (in the list because their docstrings name `03-consistency.py`, which gained this header in `CONVERTED`) | FAIL, both on this machine and not through this change: `12-hooks` fails the same two notification tests on `3d6659d` under WSL (follow-up on SUP32), and `10-merge` fails the same sandbox test on `3d6659d` in a checkout outside the home folder and passes in one inside it (follow-up on SUP47) |

Reviews (2026-12-22):

- The package review confirmed three regressions past broken contracts (an endless last climb of `maxStep`, endless climbs from an invalid vertex and an endless cycle scan from an invalid successor with assertions off), an unstated bound of signed `pushSumAll`, untested branching maps above 13 vertices and errors in this document.
- The full audit of `/finish` found undefined behavior on valid input: the Lite `fold` folded a whole lap when none was left, so signed labels could overflow although the answer fits. It also found Lite constructors that wrote outside their arrays past a broken contract, `maxStep` in O(n) steps with rounded sums, and no `maxStep` test on branching maps.
- The review of those fixes found the same whole lap in `maxStep` when `limit` leaves none, and a wrong statement here of the folds `maxStep` tries.

All are fixed, their reproducers pass, and the table holds the runs after the last fix. An earlier stress run timed out in its ASan-UBSan build, and one full run stopped on a signed overflow in the tester's own `pushSumAll` oracle; neither showed a failed check, and the tester was made faster and its oracle widened to 128 bits.

```bash
python3 '96-Local Testing/07-checks.py' GR26 --jobs 5
python3 '96-Local Testing/07-checks.py' GR26 --jobs 5 --only '^(011|extraction|migration|workspace|consistency|braces)'
python3 '96-Local Testing/07-checks.py' GR26 --only '^(08-plan|20-consistency|24-migration)'
python3 -c "
import importlib.util, sys
sys.path.insert(0, '96-Local Testing'); sys.argv = ['02-integration.py']
spec = importlib.util.spec_from_file_location('integration', '96-Local Testing/02-integration.py')
m = importlib.util.module_from_spec(spec); sys.modules['integration'] = m; spec.loader.exec_module(m)
m.MINGW = 'no-mingw'; sys.exit(m.main())"
python3 '96-Local Testing/04-Graphs/011-functionalgraph_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/04-Graphs/011-functionalgraph_tester.py' --mode full --seed 1
python3 '96-Local Testing/04-Graphs/011-functionalgraph_tester.py' --mode stress --seed 1
python3 '96-Local Testing/04-Graphs/011-functionalgraph_benchmark.py' --base 3d6659d --sizes 100000 --samples 7
python3 '96-Local Testing/04-Graphs/011-functionalgraph_benchmark.py' --base 3d6659d --sizes 1000 1000000 --samples 3
```

Coverage run (2026-12-22, header blob `541775743d42`; `05-testing.md`, Coverage), the stage `011-functionalgraph coverage` of the run above:

Coverage run (2026-12-22, lite blob `911cb3c5aa91`), the same stage, for `011-functionalgraph_lite.hpp`.

```bash
# lines: g++ 16.0.1 --coverage -fkeep-inline-functions, read by gcov 16.0.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/04-Graphs/011-functionalgraph_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 241 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 106 lines, the same
# branches: clang++ 21.1.8 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 21.1.8
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/04-Graphs/011-functionalgraph_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 158 branches, 14 with an outcome never taken; Lite: 70 branches, 4
```

- Branch outcomes never taken: the failure paths of the assertions on lines 20, 21, 52, 56, 103, 105, 183, 192, 200, 214, 277 and 308, and in the Lite form 16, 36 and 151; the exit of `while (true)` at line 294, a constant; and at line 56, and 16 of the Lite form, a successor of at least `n`, a guard reachable only past the violated precondition with assertions off (the constructors allocate, so no permanent test may call them so; the scratch probe above did).

## Benchmarks

`FunctionalGraph` and `FunctionalGraphFold` kept their successor powers and block folds in tables of O(n log n) entries until 2026-12-22; jump pointers replaced both. [The driver](<../../96-Local Testing/04-Graphs/011-functionalgraph_benchmark.py>) builds one program against the header of `--base` and the working one, runs them interleaved, requires equal checksums and writes the git-ignored `011-functionalgraph_benchmark.json`. Conditions: AMD Ryzen AI 9 HX 370 under WSL2, GCC 15.2.0 (`g++-15`), `-std=gnu++20 -O2`, seed 1, one warm-up run, medians of 7 samples (n = 100,000) and 3 samples (others), under the exclusive reservation of the memory gate. Labels are `lng` sums; every map is randomly relabelled: `random` a uniform map, `tree` a random recursive tree, `deep` a tail of random steps up to 8 into a cycle, `chain` one terminating path, `cycle` one cycle. Each query row is 200,000 queries. Milliseconds, doubling / jump pointers (base `3d6659d`):

| Map, n | build | fold-build | jump-tail | jump-far | meeting | fold-tail | fold-walk | fold-far | max-step |
|---|---|---|---|---|---|---|---|---|---|
| random, 1,000 | 0.026 / 0.014 | 0.005 / 0.002 | 1.94 / 1.96 | 0.674 / 0.692 | 1.76 / 1.73 | 2.68 / 3.68 | 10 / 9.57 | 37.3 / 14.1 | 15.9 / 19.5 |
| tree, 1,000 | 0.03 / 0.011 | 0.004 / 0.002 | 1.35 / 2.17 | 0.114 / 0.139 | 2.78 / 2.46 | 2.13 / 2.82 | 2.71 / 1.88 | 2.35 / 1.76 | 3.24 / 2.36 |
| deep, 1,000 | 0.029 / 0.013 | 0.005 / 0.002 | 2.29 / 1.62 | 0.695 / 0.694 | 2.13 / 2.08 | 3.06 / 4.22 | 9.55 / 13.1 | 37.8 / 18.5 | 15.8 / 19.9 |
| chain, 1,000 | 0.035 / 0.012 | 0.005 / 0.002 | 4.68 / 0.204 | 0.11 / 0.138 | 0.083 / 0.163 | 5.36 / 8.7 | 5.79 / 6.42 | 5.8 / 3.16 | 11.2 / 7.47 |
| cycle, 1,000 | 0.009 / 0.012 | 0.005 / 0.003 | 0.102 / 0.215 | 0.673 / 0.709 | 0.163 / 0.21 | 0.96 / 0.407 | 6.58 / 10.5 | 34.6 / 25.7 | 14.8 / 24 |
| random, 100,000 | 12.6 / 6.21 | 9.8 / 2.88 | 5.35 / 5.97 | 1.09 / 1.09 | 7.22 / 4.85 | 9.18 / 14.9 | 21.5 / 26.5 | 47.1 / 29.8 | 39.5 / 42.3 |
| tree, 100,000 | 8.34 / 3.95 | 8.96 / 2.93 | 2.33 / 5.45 | 0.459 / 0.486 | 9.76 / 5.81 | 4.86 / 8.05 | 3.92 / 4.09 | 3.51 / 3.86 | 6.4 / 4.5 |
| deep, 100,000 | 8.29 / 4.01 | 9.44 / 2.69 | 6.9 / 3.27 | 1.25 / 1.33 | 6.23 / 3.76 | 14.2 / 16.8 | 37.4 / 49 | 71 / 53.7 | 122 / 62.2 |
| chain, 100,000 | 11.4 / 2.67 | 9.39 / 1.04 | 13 / 1.54 | 0.479 / 0.522 | 0.085 / 0.165 | 34.3 / 34.2 | 29 / 20.5 | 11.9 / 9.13 | 117 / 25.7 |
| cycle, 100,000 | 2.26 / 2.78 | 2.37 / 0.578 | 0.19 / 1.33 | 1.56 / 1.53 | 0.478 / 0.529 | 1.35 / 1.27 | 46.4 / 37.4 | 134 / 73.6 | 279 / 71.2 |
| random, 1,000,000 | 434 / 161 | 125 / 48 | 17.4 / 28.2 | 3.67 / 3.76 | 30.9 / 26.9 | 35.9 / 69.6 | 115 / 112 | 134 / 120 | 109 / 143 |
| tree, 1,000,000 | 254 / 109 | 110 / 35.8 | 5.13 / 22 | 1.26 / 1.45 | 46.3 / 35.5 | 15.2 / 29.8 | 17 / 24.2 | 16.8 / 23.6 | 34.4 / 26.3 |
| deep, 1,000,000 | 350 / 142 | 133 / 43 | 30.1 / 8.3 | 5.18 / 5.26 | 28.6 / 12.8 | 57.5 / 70.3 | 175 / 206 | 237 / 223 | 481 / 239 |
| chain, 1,000,000 | 541 / 181 | 140 / 12.5 | 84.7 / 3.63 | 1.47 / 1.58 | 0.085 / 0.19 | 118 / 172 | 107 / 146 | 70.3 / 95.3 | 323 / 162 |
| cycle, 1,000,000 | 107 / 152 | 64 / 13.6 | 0.495 / 3.79 | 7.85 / 7.95 | 2.48 / 2.48 | 4.33 / 6.35 | 151 / 198 | 319 / 307 | 709 / 336 |

`build` constructs the graph (jump pointers include the order `jumpInverse` needs, which the old header lacked), `fold-build` copies it and builds the folds, `-tail` counts stay within the tail, `fold-walk` counts are below n, `-far` counts are 64-bit. The CPU was not isolated: against an earlier run the same day on nearly the same code, about 120 of the 135 ratios moved by less than 20% and the largest by a factor of 1.54, so only large differences that hold at several sizes count.

The ratios below come from the unrounded medians, their ends rounded outward. On every map but the bare cycle `build` takes 0.23 to 0.55 of its old time and `fold-build` 0.08 to 0.54; on the cycle `build` takes 1.23 to 1.43 (the preimage order has no table to replace there) and `fold-build` 0.21 to 0.54. The tables' `n log n` entries (about 20 per vertex at a million vertices, and as many labels) disappear.

Queries that climb a short tail pay for it: `jump-tail` takes 1.60 to 4.29 times as long on the random trees (0.03 against 0.11 µs a query at a million vertices), 1.01 to 1.63 on random maps and 2.11 to 7.65 on the bare cycle, where every tail is empty; `fold-tail` takes up to 1.97 times as long. Long tails gain: `jump-tail` takes 0.04 to 0.12 of its old time on the chain and 0.27 to 0.71 on `deep`.

With the setup counted (`build`, and `fold-build` for folds and `maxStep`), 200,000 queries of one kind take, on every map but the bare cycle, 0.29 to 0.60 of the old time at a million vertices and 0.17 to 1.02 at 100,000; on the cycle 0.26 to 1.68. At 1,000 vertices, where 200 queries fall on each vertex, the query time decides, and the total ranges from 0.04 to 1.62, on the cycle to 2.06. The pointers were adopted for the linear setup and memory with the same query bound (`01-principles.md`, Priority); the tables do not stay beside them (contributor decision 2026-12-22 (mattblferrer), for the maintainer to confirm).

## Sources

Inspected on 2026-09-27. The header was implemented independently; no implementation was copied.

| Source | Inspected scope and use |
|---|---|
| Antti Laaksonen, [Competitive Programmer's Handbook](https://cses.fi/book/book.pdf), saved repository edition, filed as `95-Resources/01-competitive_programmers_handbook-laaksonen.pdf` (SHA-256 `3a04509c7cc2bde6717907d52821c7dd159f92c3a73199f5f6664bf0218a947e`), sections 16.3–16.4 (printed pages 154–156) | Successor components, doubling recurrence, Floyd entry and cycle recovery, and the constant-memory single-orbit trade-off. This jump also reduces post-tail counts modulo the cycle length and handles missing successors. |
| [USACO Guide, Functional Graphs](https://usaco.guide/silver/func-graphs), retrieved 2026-09-27 | Rooted-tree and cycle component model, single-orbit Floyd and all-vertex decomposition examples. Its single-orbit and whole-graph workloads are kept distinct. |
| [maspypy, graph/functional_graph.hpp](https://maspypy.github.io/library/graph/functional_graph.hpp), retrieved 2026-09-27 | `dist`, `jump`, `collect_cycle`, `meet_time` and aggregate APIs. It uses a cut-cycle tree and group inverses for some folds; this header uses explicit cycles, reverse-tree intervals and monoid blocks, supports noncommutative operations without inverses, and adds termination semantics. |

Sources for `jumpAll` and `maxStep` (fetched 2026-10-07) are in [00-sources.md](00-sources.md#fetched-2026-10-07-gr03gr26-re-audit); rejected candidates are in [00-notes.md](00-notes.md#gr03gr26-re-audit-omissions). The header was planned with no active legacy implementation.

## Limits and Handoffs

- `jump` takes O(log(n + 1)) by jump pointers inside a tail. An O(1) form through row 85's ladder `LevelAncestor` on the reverse forest, plus the existing cycle branch, is benchmarked against it once row 85 is verified (user decision 2026-11-27, follow-up on GR26); on 2026-12-22 row 85 was still `partial`.

## Aliases

Search aliases (SUP24, GR26, grab --find): successor graph, pseudotree, kth_next, kth_iterate, infinite_paths, meet_time, collect_cycle, max_step, k-th preimage, blood cousins, 基环内向森林, 倍增, 基环树, 内向基环树, 函数图, 基环森林, 内向树, 判圈算法, 龟兔赛跑算法.

## History

- 2026-09-27: original GR26, full suite (seed 20260927, 9,178 cases, 8,243,815 checks, 28 probes) and integration passed on g++ 16; stress not run.
- 2026-10-07: re-audit, added `jumpAll` and `maxStep`; 2 findings fixed; full suite, optimized stress and integration passed on g++ 16; independent review: all eight package findings confirmed fixed, its own brute-force checks of every addition passed under ASan/UBSan/`_GLIBCXX_DEBUG`.
- 2026-10-14: floor check, full suite (seed 20261014) passed with g++-14.
- 2026-10-17: DS04/DS05/DS06/DS47 monoid pass (stored-object monoid contract and `prod`/`allProd` names, stateful-monoid tests added); full (seed 20261017) on g++ and g++-14 and stress (seed 7) passed, peak 805/835/407 MB.
- 2026-11-06: SUP22 /finish (user decision 2026-11-06, `03-cpp.md`, Headers): template parameters taking a library type default to it (`template<class G = Graph>`), so `grab` of a function brings that type; calls deduce as before. `01-run.py --filter 04-Graphs` quick, full and `CXX=g++-14` full and `02-integration.py` passed.
- 2026-11-07: SUP24 follow-up added Chinese names to the search aliases: OI Wiki's page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound and a raised command limit of 1500 s; full and stress inputs and checks unchanged; library-wide quick, full (g++ and g++-14) and stress runs passed. Header edit for `-Werror` without demotions: `[[maybe_unused]]` on names only an `assert` uses.
- 2026-11-27: GR26 limits recheck: the ownership boundaries moved to Contracts (Scope); the `functionalOrbit` correctness argument completed (termination, meeting time, entry after exactly the tail length), so it rests on no unread Floyd source; the O(1) `jump` handed to a follow-up on GR26 (user decision).
- 2026-12-22: GR26 follow-ups 2 and 3 (branch claim FU261222): jump pointers in place of the doubling tables, `jumpInverse`, `jumpInverseCount`, `rendezvous`, `orbitLength`, `predecessorCountAll`, `pushSumAll`, printing, the Lite forms and the SUP35 conversion; the public helper `segment` dropped; three reviews (Commands and Results), which found one undefined behavior on valid input each in the Lite `fold` and in `maxStep`, every finding fixed or decided by the contributor; full (seed 1) on g++ 16.0.1 and g++-14.3, stress and coverage passed.
