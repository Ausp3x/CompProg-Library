# 001-graph.hpp — Evidence

Owned by package GR01 (graph foundations, with `002-traversal.hpp` through `006-mst.hpp`); see the [common graph contract](00-notes.md#gr01gr02-common-contract).

## Contracts

### Scope

The row covers graph storage, construction and graph operations; `Graph::addEdge` may grow a graph between queries. Algorithms that maintain their answers under edge updates belong to their own rows: `026-dynamic_connectivity.hpp`, `063-fully_dynamic_connectivity.hpp`, `070-incrementalscc.hpp` and `071-dynamicmst.hpp` ([00-notes.md](00-notes.md#placement-decisions-recorded)).

### Symbols

In a complexity line `n` and `m` count the vertices and logical edges of the argument, for an operation on two graphs those of both together, and `out` the vertices and edges of the result. With `n_g`, `m_g` and `n_h`, `m_h` the counts of `g` and `h`, the results hold: `cartesianProduct` `n_g * n_h` vertices and `m_g * n_h + n_g * m_h` edges, `tensorProduct` `n_g * n_h` and at most `2 * m_g * m_h`, `strongProduct` the edges of both, `lexicographicProduct` at most `m_g * n_h^2 + n_g * m_h`, `rootedProduct` `n_g * n_h` and `m_g + n_g * m_h`, `coronaProduct` `n_g * (n_h + 1)` vertices and `m_g + n_g * m_h + n_g * n_h` edges, twice the last term when directed. The arcs of every graph, results included, must fit `int`; `addEdge` asserts it.

### GraphEdge and GraphArc

`GraphEdge {u, v, w}` is a logical edge in insertion order. `GraphArc {from, to, id, rev, w}` is an oriented arc: `id` is its logical edge, `rev` the reciprocal arc of an undirected edge and `-1` for a directed arc. An undirected edge, including a loop, has two distinct reciprocal arcs `a` and `a + 1`. Printing (`03-cpp.md`, Printing): `<<` writes the fields in declaration order, `u v w` and `from to id rev w`, and the hooks record them by name.

### Graph

`Graph(n, directed)` with `n >= 0`. `addEdge(u, v, w = 1)` returns the new logical edge ID; it invalidates references and iterators into the storage, and IDs are stable until assignment or destruction. `operator[](u)` returns the arc indices out of `u` in insertion order. `reverse()` is O(n + m): directed arcs swap endpoints, undirected edges keep their orientation, and logical edge IDs are preserved. `read(in, n, m, directed, weighted, base)` consumes exactly `m` records `u v [w]` with `base` 0 or 1; omitted weights become 1. Well-formed input, including successful extraction and in-range endpoints, is a precondition.

`fromAdjacency(adj, directed = false)` builds `adj.size()` vertices from `vector<vector<int>>` lists (weight 1) or `vector<vector<pair<int, lng>>>` lists; every entry must be in `[0, n)`. Directed: one arc `u -> v` per entry `v` of `adj[u]`, in vertex then list order. Undirected: the lists must be symmetric as multisets of (neighbour, weight), so every pair `{u, v}` has the same weight multiset in `adj[u]` and `adj[v]`, and every loop is listed twice in its own list with equal weights. Each mirrored pair becomes one edge, so parallel edges keep their multiplicity; edges come in increasing `(u, v, w)` order with `u <= v`, independent of list order. Asymmetric input is an asserted precondition. `fromMatrix(w, directed = true)` takes a square `vector<vector<lng>>` and adds one arc `u -> v` of weight `w[u][v]` per nonzero entry in row-major order; undirected requires a symmetric matrix and adds one edge per nonzero entry with `u <= v`, a nonzero diagonal entry being a loop. A zero entry means no edge, so zero-weight edges need `addEdge`. Costs: O(n + m) with m the total list length, and O(n^2).

Correctness: `Graph` owns zero-based vertices, insertion-ordered logical edges and oriented arcs. All counts fit `int`; weights use the full `lng` domain. A directed graph's reverse is a separate object. Algorithms return arc indices so orientation and parallel edges stay distinguishable; `g.arcs[a].id` recovers the logical ID. Public storage is inspectable but must not be edited directly.

Correctness of `fromAdjacency`: undirected entries become records `(u, v, w)` of the listing vertex `u`. A least-significant-digit radix sort by weight (eight 8-bit passes on the sign-flipped value, each skipped when its byte is constant), then stable counting sorts by `max(u, v)` and by `min(u, v)`, order them by `(min(u, v), max(u, v), w)` in O(n + m). A group of equal keys holds exactly the entries of the edges with that key: for `u < v` the forward entries (listed at `u`) and the backward ones must be equally many, and a loop group, all forward, must be even. Multiset symmetry is exactly this group-wise condition, so the assertion accepts every valid input and rejects every other, and a valid group yields one edge per mirrored pair (`forward` edges, `forward / 2` for a loop). Under `NDEBUG` an asymmetric input with in-range entries still terminates, with at most one edge per forward entry; an out-of-range entry is undefined there, as in `addEdge`. Directed lists and matrices are direct scans; the unweighted overload skips the weight passes. `fromMatrix` checks row sizes and symmetry in one pass, so with assertions enabled an undirected matrix costs one extra O(n^2) pass with strided reads.

Printing: `<<` of `Graph` and `CsrGraph` writes one edge per line in ID order as `u v w`, nothing for a graph without edges, in O(m); the vertex count and the directedness are not written. The `debugView` hook records one list per vertex under the vertex's number: the heads of its arcs in insertion order, or pairs `(head, weight)` when some weight of the graph differs from 1, in O(n + m). An undirected loop stands twice in its vertex's list. Both types share `graph_detail::writeLines`, which writes each argument from a new line on (a value or a list on one line, a list of lists or of edges on one line per item; an empty list leaves its line empty) and which other headers' records use, and `graph_detail::viewAdjacency`.

### CsrGraph

An immutable owning snapshot of a `Graph` with contiguous adjacency, keeping arc IDs, edge IDs and adjacency order. `operator[]` returns a `std::span` that borrows this object and expires on its assignment or destruction. Construction needs O(1) workspace beyond the result; `reverse()` is O(n + m) including a transient adjacency-list graph.

### DenseGraph

Owns a copy of the full multigraph in `graph` plus `best[u][v]`: the arc index of the lightest `u -> v` arc, or the heaviest when constructed with `maximum = true`, and `-1` when there is none. Equal weights choose the earliest arc. There are no implicit diagonal entries; loops are stored like any other arc. `dijkstraDense` requires the minimum view; `primDense` builds a minimum or maximum forest according to `maximum`. Because the full graph is kept, the O(n²) projection loses no parallel-edge provenance. `<<` writes `best` as a grid, one row per line; the hook records `graph`, `maximum` and `best`.

### Subgraph, lineGraph, inducedSubgraph, contract and simplify

`Subgraph {graph, vertex, edge}` maps each new vertex `i` to the source vertex `vertex[i]` and each new edge `i` to the source edge `edge[i]`. `inducedSubgraph` and `egoGraph` relabel vertices; the other builders keep the numbering, so `vertex` is the identity there. Every utility in this file accepts `Graph` or `CsrGraph` (two-graph operations take any mix) and returns a new owning `Graph`. `<<` of `Subgraph` writes the edges of `graph` one per line, then `vertex` and `edge` on a line each; its hook records the three fields.

- `lineGraph(g)` has one vertex per source edge and edges of weight 1. Directed: an arc `i -> j` for every pair of arcs with `head(i) == tail(j)`, so a directed loop gives a line-graph loop. Undirected: one edge for every vertex `v` and every unordered pair of distinct edges incident to `v` (a loop counts once); parallel edges give two parallel line edges, and `simplify(lineGraph(g))` is the simple line graph. Edge order (user decision 2026-11-14): directed, arc `i` in ID order, then the arcs leaving `head(i)` in adjacency (ID) order; undirected, vertex `v` in increasing order, its incident edge IDs `e_0 < e_1 < ...`, and for each `i` then each `j < i` the edge `(e_j, e_i)`. Cost O(n + m + out) with `out` the line-graph edge count; `addEdge` asserts that it fits `int`.
- `inducedSubgraph(g, vs)` takes distinct in-range vertices (asserted). New vertex `i` is `vs[i]`, so the caller's list is the vertex map. Kept edges are those with both ends in `vs`, with orientation and weight preserved, ordered by the position in `vs` of the scanning endpoint (`u` for undirected edges) and then by adjacency order. Cost O(n + k + d) with `d` the degree sum of `vs`; the O(n) term is the position array.
- `contract(g, label, k)` requires `label.size() == n`, `k >= 0` and every label in `[0, k)`. Edge `i` of the result is `(label[u], label[v], w)` of source edge `i`, so edge IDs are identical and loops and parallel edges are kept. `simplify(contract(...))` gives the quotient graph, for example a bridge tree from 2-edge-connected labels or a condensation from SCC labels. Cost O(n + k + m).
- `simplify(g)` drops loops and keeps, per ordered pair (directed) or unordered pair (undirected), the edge with the smallest `(w, id)`. Kept edges keep their orientation and appear in increasing source ID order. Cost O(n + m).

Correctness: these are direct constructions. `lineGraph` enumerates, per vertex, the pairs of incident edges (undirected) or the arcs leaving each edge's head (directed), emitting each line-graph edge once. `inducedSubgraph` scans only the chosen vertices' adjacency and keeps an undirected edge from its first arc, which has the smaller index, so each edge is taken once with its stored orientation. `contract` relabels endpoints edge by edge. `simplify` scans each vertex's adjacency with a stamp array keyed by the scanning vertex, keeps the smallest `(w, id)` per neighbour (an undirected pair only from its smaller endpoint), then emits the kept IDs in increasing order; every arc is touched twice, so no sort is needed.

### addPath, addCycle and addStar

`Graph` members built from `addEdge`, each returning the first new edge ID (the edge count before the call); a path of fewer than two vertices or an empty star adds nothing. `addPath(vs, w)` adds `vs[i] -> vs[i + 1]`. `addCycle(vs, w)` asserts `vs` non-empty (an empty list adds nothing under `NDEBUG`) and closes the path with `vs.back() -> vs[0]`, so one vertex gives a loop and two give two parallel edges. `addStar(center, vs, w)` adds `center -> v` per `v`. Vertex ranges are checked by `addEdge`'s assertions. Cost O(k) amortized.

### edgeSubgraph and restrictedView

`edgeSubgraph(g, ids)` keeps all `n` vertices and, as edge `i`, source edge `ids[i]` with its orientation and weight; the IDs must be distinct and in range, asserted with an O(m) mark array, so the cost is O(n + m + k). `restrictedView(g, vs, ids)` keeps all `n` vertices and drops the edges listed in `ids` and every edge touching a vertex in `vs` (duplicates allowed, ranges asserted); the rest keep their ID order. It composes `edgeSubgraph`. Hidden vertices stay as isolated vertices, so the numbering and every array indexed by it stay valid.

### complementGraph, graphPower, inDegrees and edgeId

- `complementGraph(g)` is the simple complement: for each pair joined by no edge of `g`, an edge `u-v` (`u < v`) of weight 1 when undirected or an arc `u -> v` (`u != v`) when directed, in `(u, v)` order. Loops and multiplicities of `g` are ignored and no loop is added. A stamp array marks each vertex's neighbours: O(n^2 + m).
- `graphPower(g, k)` with `k >= 0`: an edge (arc) of weight 1 for every pair with `0 < hops(u, v) <= k`, hops along out-arcs, in `(u, v)` order with `u < v` when undirected. `k = 0` gives no edges and `k = 1` the simple underlying graph without loops. One BFS per vertex truncated at depth `k` with a stamp array gives O(n * (n + m)); the result has at most `n^2` edges.
- `inDegrees(g)` counts the arcs entering each vertex: the in-degree when directed, the degree (a loop counted twice) when undirected. Out-degrees are `g[u].size()`.
- `edgeId(g, u, v)` returns the smallest ID of an edge from `u` to `v` (either orientation when undirected), or `-1`, by one scan of `g[u]`, whose insertion order is increasing edge ID. A hashed endpoint index is the caller's trade-off; `DenseGraph::best` gives O(1) lookups by weight.

### disjointUnion, graphJoin, toUndirected and toDirected

- `disjointUnion(g, h)` asserts equal directedness and that `g.n + h.n` fits `int`: `g`'s edges, then `h`'s with vertices shifted by `g.n`, so `h`'s edge `i` becomes edge `g.edges.size() + i`.
- `graphJoin(g, h)` is `disjointUnion(g, h)` followed by a weight-1 edge `u-(g.n + x)` for every `u` of `g` and `x` of `h` in `(u, x)` order; when directed, the arcs `u -> x` and `x -> u` (NetworkX `full_join`). O(n_g * n_h + m).
- `toUndirected(g)` keeps every edge and ID as an undirected edge. `toDirected(g)` copies a directed graph and turns undirected edge `i` into the arcs `2i` (`u -> v`) and `2i + 1` (`v -> u`), a loop into two loop arcs. O(n + m).

### Edge-Set Operations

`graphUnion`, `graphIntersection`, `graphDifference` and `graphSymmetricDifference` take two graphs on the same vertex set (equal `n` and directedness, asserted). Edges are matched by endpoint pair, ordered when directed and unordered when undirected: the `i`-th edge of a pair in `g`, in ID order, matches the `i`-th edge of that pair in `h`, whatever their weights. With multiplicities `c_g` and `c_h` per pair, the results hold `max`, `min`, `max(c_g - c_h, 0)` and `|c_g - c_h|` edges per pair; on simple graphs these are NetworkX `compose`, `intersection`, `difference` and `symmetric_difference`. Union is all of `g`'s edges then `h`'s unmatched ones; intersection is `g`'s matched edges; difference is `g`'s unmatched edges; symmetric difference is `g`'s unmatched then `h`'s unmatched edges; each part in ID order with its source weights.

Correctness: the edges of both graphs, tagged with source and ID, are stably counting-sorted by the normalized pair, so each pair's records are contiguous with `g`'s first, each side in ID order; the rank within a side is compared with the other side's count. O(n + m_g + m_h).

### Products

Every product asserts equal directedness and that `n_g * n_h` fits `int`, numbers vertex `(u, x)` as `u * h.n + x`, and keeps loops and parallel edges by building from edge lists. An edge made from a `g` edge (alone or paired with an `h` edge) takes that `g` edge's weight, one made from an `h` edge alone takes the `h` edge's weight, and added structural edges have weight 1.

- `cartesianProduct(g, h)`: per `g` edge `e` (ID order) and layer `x`, `(e.u, x)-(e.v, x)`; then per `u`, per `h` edge `f`, `(u, f.u)-(u, f.v)`. Directed arcs keep their orientation.
- `tensorProduct(g, h)`: per pair of edges `e`, `f`, the edge `(e.u, f.u)-(e.v, f.v)`, and when undirected and neither is a loop also `(e.u, f.v)-(e.v, f.u)`. This is the Kronecker product of the adjacency matrices with a loop counted once, so a looped single vertex is an identity factor.
- `strongProduct(g, h)`: the Cartesian edges, then the tensor edges.
- `lexicographicProduct(g, h)` (`g[h]`): per `g` edge `e`, an edge `(e.u, x)-(e.v, y)` for every `x`, `y` (an undirected loop uses each unordered pair `x <= y` once), then the `h` edges of every layer as in the Cartesian product. O(n_g * n_h + m_g * n_h^2 + n_g * m_h).
- `rootedProduct(g, h, root)` with `0 <= root < h.n`: each `g` edge joins `(u, root)` and `(v, root)`, then the `h` edges of every layer (NetworkX `rooted_product`).
- `coronaProduct(g, h)`: `g` on vertices `[0, g.n)`, then for each `u` a copy of `h` on `g.n + u * h.n + x` followed by weight-1 edges `u-(copy of x)` for every `x` (arcs both ways when directed); `g.n * (h.n + 1)` must fit `int`.
- `modularProduct(g, h)`: undirected only; a weight-1 edge between `(u, x) < (v, y)` iff `u != v`, `x != y` and `u, v` are adjacent in `g` exactly when `x, y` are adjacent in `h` (adjacency as a set: loops and multiplicities ignored). Its cliques are the common induced subgraphs, so maximum common induced subgraph reduces to maximum clique (row 49). Boolean adjacency matrices, built even when the product is empty, give O(n_g^2 * n_h^2 + n_g^2 + n_h^2 + m_g + m_h) time and O(n_g^2 + n_h^2) workspace.

Correctness: each product is the direct construction of its definition over edge lists (Hammack, Imrich and Klavžar, *Handbook of Product Graphs*, as summarized by NetworkX's operator documentation), so every product edge is emitted exactly once per generating edge or edge pair.

### subdivideEdges

`subdivideEdges(g)` asserts that `n + m` fits `int` and splits edge `i` at the new vertex `n + i`: edge `2 * i` runs from `u` to `n + i` with the edge's weight and edge `2 * i + 1` from `n + i` to `v` with weight 0, directed as `g` is, so that path weights are kept. A loop becomes two parallel edges when undirected, a 2-cycle when directed. O(n + m).

### mycielskian

`mycielskian(g)` (undirected, `2n + 1` fitting `int`): vertices `v`, copies `n + v` and the apex `2n`. `g`'s edges keep their IDs; then, per edge `(u, v)` in ID order, the edges `(n + u, v)` and `(u, n + v)` with its weight; then `(n + v, 2n)` of weight 1 per `v`. On a loopless graph it raises the chromatic number by one and keeps a triangle-free graph triangle-free; a loop yields two parallel edges `(n + u, u)`. O(n + m).

### Lite Forms

`001-graph_lite.hpp` (`03-cpp.md`, Lite Forms) holds `GraphLite`, for solutions that need edge IDs (user decision 2026-12-19); it prints in 39 lines, printing not counted. It keeps `Graph`'s fields `n`, `directed` and `edges` (`GraphEdgeLite {u, v, w}`, by ID) and, instead of the arcs, `adj[u]` as pairs `(to, edge ID)` in insertion order, an undirected edge in both lists and an undirected loop twice in its own. Weights are `lng` as in the header.

- `addEdge(u, v, w = 1)` returns the new edge ID, and `read(in, n, m, directed, weighted, base)` takes the same input as `Graph::read`. The hook of `GraphLite` records the same text as that of `Graph` for the same edges, the one of `GraphEdgeLite` that of `GraphEdge`.
- Kept assertions: `N >= 0`, the vertex range of `addEdge`, and in `read` a successful extraction with both ends at least `base`, so that `u - base` neither overflows nor leaves the range `addEdge` checks. Dropped, since none keeps memory access in bounds: `m >= 0` and `base` in {0, 1} in `read` (a negative `m` reads nothing) and the edge count bound of `addEdge`.
- Left out by the user's decision that it holds nothing else: `arcs` with their reciprocals, `operator[]` (read `adj[u]`), `reverse` (add each edge turned round), `addPath`, `addCycle`, `addStar`, `fromAdjacency`, `fromMatrix`, `CsrGraph`, `DenseGraph` and `<<`. No other operation of the row prints more than 88 lines (`05-extraction.py lite`).

### Legacy Mapping

- `GraphLabels<T>(labels)` → `CoordinateCompression<T>(labels)` (`02-Data Structures/007-ordered_set.hpp`, same strict ordering): `index(x)` returns -1 for an absent label where `GraphLabels` asserted, `value(i)` is `decode(i)` and `labels` is `v`.

### Internals

- `void countingSort(vector<GraphEdge> &es, int k, F key)`
  - Guard, `if (es.empty() || start[key(es[0]) + 1] == int(es.size())) { return; }`: a time-only shortcut: edges whose keys are all equal stay in place without the `k` prefix sums and the copy, which skips the constant bytes of the weight passes of `fromAdjacency`. Without it the stable sort gives the same order; `es.empty()` keeps the shortcut itself from reading `es[0]`.
- `static Graph fromAdjacency(const vector<vector<E>> &adj, bool directed = false)`
  - Guard, `if (directed) { return res; }`: a time-only shortcut: a directed graph is complete here and `es` is empty, so the sorts and the grouping after it would only allocate their O(n) counters.
  - Guard, `if constexpr (!std::is_same_v<E, int>) {`: a time-only shortcut: the weights of an unweighted list are all 1, so each of the eight weight passes would count the edges once and change nothing.
- `int addCycle(const vector<int> &vs, lng w = 1)`
  - Guard, `if (!vs.empty()) { addEdge(vs.back(), vs[0], w); }`: past the assertion `!vs.empty()` under `NDEBUG`, an empty list adds nothing instead of reading `vs.back()` of an empty vector.
- `Subgraph simplify(const G &g)`
  - Guard, `if (v == u || (!g.directed && v < u)) { continue; }`: `v == u` drops the loops; the second half is a time-only shortcut. The scan from the larger end of an undirected pair would find the same edge of least `(w, id)` again and mark it a second time.

## Feature-to-Test Map

`96-Local Testing/04-Graphs/001-graph_tester.py` uses the shared contest runner: optimized `-O2 -DNDEBUG`, checked `-g -D_GLIBCXX_DEBUG` (`-O0` in quick, `-O1` in full and stress), and `-O1` ASan/UBSan in full and stress. Quick tests exhaustive graphs through two vertices, 70 random cases, 100 builder cases and one random second factor per graph (11.5 million checks). Full extends to three vertices (606 exhaustive graphs), 500 random multigraphs, 1,000 builder cases and two second factors (124 million checks). Stress uses 4,000 random and 8,000 builder cases.

| Operation | Test | Oracle |
|---|---|---|
| `GraphEdge`, `GraphArc`, `Graph: addEdge, operator[]` | Edge and arc counts and identities, defaults, full-range weights | Independent edge-list records |
| `Graph: reverse`, `CsrGraph: reverse` | Reverse involution | Involution and edge-ID identity |
| `CsrGraph: operator[]` | CSR equivalence; snapshots, copy and move | Adjacency of the source `Graph` |
| `DenseGraph: best` (minimum or maximum view) | Dense minima and maxima with earliest ties | Independent dense minima and maxima |
| `Graph: read` (base, weighted and directed adapters) | Input adapters | Expected edge lists |
| `Graph: fromAdjacency, fromMatrix` | Every exhaustive and random graph as shuffled weighted and unit lists; builder cases with full-range weights differing in one random byte, loops and parallel edges, and random directed or symmetric matrices; fixtures for defaults, mirrored parallel edges listed in different orders, loops and empty inputs | Directed: the list scan. Undirected: the source edge multiset normalized to `(min, max, w)` and sorted with `std::sort`. Matrices: the row-major nonzero scan, and identity with `fromAdjacency` of the same lists |
| Legacy `GraphLabels` cases (DS row 07 `CoordinateCompression`) | Integer extremes, strings with the empty label, keys with only `operator<`, empty set, copy and move, absent labels | Sorted distinct labels; -1 for an absent label |
| `lineGraph`, `Subgraph` | Each graph and its CSR snapshot | Exact edge sequence built from the edge list in the stated order |
| `inducedSubgraph` | Empty, full and three shuffled random subsets | Exact edge sequence (source edges with both ends in `vs`, grouped by the position of `u` in `vs`, IDs increasing) with relabelled endpoints |
| `contract` | Identity, all-merged and random labels (two spare labels) | Relabelled edges |
| `simplify` | Every graph and every contraction | Ordered pair map of `(w, id)` minima |
| `Subgraph: vertex` | Every `inducedSubgraph`, `simplify`, `edgeSubgraph` and `restrictedView` result | `vs` for `inducedSubgraph`, the identity otherwise |
| `Graph: addPath, addCycle, addStar` | Appended paths, cycles (one and two vertices) and stars on every graph | Expected appended edges and returned IDs |
| `edgeSubgraph`, `restrictedView` | All, empty and shuffled ID subsets; hidden vertices and IDs with duplicates | Set-based filtering of the edge list |
| `inDegrees`, `edgeId` | Every graph, every pair `(u, v)` | Incidence counts; a linear scan for the first matching edge |
| `complementGraph` | Every graph | Adjacency matrix |
| `graphPower` | `k` in {0, 1, 2, 3, n, `INT_MAX`} | Floyd hop distances |
| `toUndirected`, `toDirected`, `subdivideEdges`, `mycielskian` | Every graph | Edge lists from the definitions; fixtures (Mycielskian of K2 is C5) |
| `disjointUnion`, `graphJoin`, `cartesianProduct`, `tensorProduct`, `strongProduct`, `lexicographicProduct`, `rootedProduct` (every root), `coronaProduct`, `modularProduct` | Each graph with random second factors of 0–3 vertices on both sides; fixtures (K2 × K2 as C4, 2K2 and K4; P4 squared; corona as a triangle) | Exact expected edge sequence from the definition, and an adjacency-count identity from the factors' matrices |
| `graphUnion`, `graphIntersection`, `graphDifference`, `graphSymmetricDifference` | Both argument orders and each graph with itself | Count-map matching per endpoint pair; max, min, excess and absolute-difference pair counts |
| Size bounds | `disjointUnion`, `cartesianProduct`, `coronaProduct`, `mycielskian` and `subdivideEdges` with a result of exactly `INT_MAX` vertices, on a graph type holding only `n`, `directed` and `edges`, in a child process limited to 1 GiB of address space (optimized and checked builds; not under ASan, whose shadow memory needs more) | The call passes every assertion and ends in `bad_alloc` |
| `<<`, `debugView` of `GraphEdge`, `GraphArc`, `Graph`, `CsrGraph`, `DenseGraph`, `Subgraph` | `printing` | Literal text of empty values, a graph without edges, unit and other weights, loops and parallel edges, directed and undirected, both views of `DenseGraph` and an empty and a nonempty `Subgraph` |
| `GraphLite: addEdge, read`, `GraphEdgeLite`, their `debugView` | `storage` and `identical` on every graph of `verify`, its adjacency expanded to the arcs it stands for (`LiteView`); the `read` cases of `Graph`; `printing` | The edge-list records of `Graph`; `Graph` itself, arc by arc and in its hook text; literal text |
| Preconditions | 96 assertion probes, among them the eleven `lite-*` ones, which are the probes of `Graph` for the assertions `GraphLite` keeps, `induced-negative`, `induced-end`, `induced-duplicate`, `contract-size`, `contract-count`, `contract-negative`, `contract-end`, `adjacency-negative`, `adjacency-end`, `adjacency-asymmetric`, `adjacency-multiplicity`, `adjacency-loop-once`, `adjacency-weight`, `adjacency-loop-weight`, `matrix-ragged`, `matrix-asymmetric` | Expected assertion failure |

Probe design: the `*-past-end` probes (for `operator[]` of both graphs, `inducedSubgraph` and `restrictedView`) and the root probes use operands past the end or edgeless graphs, so no later assertion can stand in for the checked one. `corona-overflow-window` (65535 × 32768) also requires the failing assertion to name `coronaProduct` on stderr, since a weakened check would end at Graph's `n >= 0` assertion instead; `union-overflow`, `mycielskian-overflow` and `subdivide-overflow` do the same one vertex past the bound of `disjointUnion`, `mycielskian` and `subdivideEdges`, on the storage-free graph type of the size-bound row.

## Commands and Results

Linux x86-64, Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1 (`CXX=g++-14`), clang 23.1.5 with llvm-cov, CPython 3.14, GNU++20, `-Wall -Wextra -Wconversion -Werror`.

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: `06-compare.py tokens` found the 6,846 tokens identical. Printing: `<<` and the `debugView` hook of every struct, `writeLines` and `viewAdjacency` in `graph_detail` for the whole folder, with the tester's printing test. Contracts: `## Contracts` above. It also wrote the Lite forms of `001-graph_lite.hpp` (Lite Forms above), tested through the same test functions.

Review (2026-12-22): one `@reviewer` pass over the conversion found no wrong answer on valid input; its findings changed the bound of `modularProduct` for an empty factor and the result clause of `fromMatrix` for undirected graphs.

The final checks, `07-checks.py` on the ten converted headers of this folder and on `014`, `027` and `085`, whose call sites changed, ran on 2026-12-22 on the final code in two parts (logs `~/.cache/cp-checks/headers-f7b72b55`). Every stage of this header passed:

| Stage | Result |
|---|---|
| `001-graph full g++` | PASS, 3 configurations, 123,612,248 to 123,612,253 checks per configuration, 96 assertion probes; `MEMORY peak=1620MB` |
| `001-graph full g++-14` | PASS, the same counts, `MEMORY peak=1615MB` |
| `001-graph stress` | PASS, 3 configurations, 911,321,664 to 911,321,669 checks per configuration, `MEMORY peak=777MB` |
| `001-graph coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, each Lite form within 88 lines |
| `integration`, `workspace`, `consistency`, `braces` | PASS |

The `migration` stage fails on `014`, `027` and `085` alone: only their call sites changed here, and the packages of those partial rows convert them.

```bash
python3 '96-Local Testing/07-checks.py' --headers 04-Graphs/001-graph.hpp 04-Graphs/002-traversal.hpp 04-Graphs/003-toposort.hpp 04-Graphs/004-dsu.hpp 04-Graphs/005-shortest_path.hpp 04-Graphs/007-lca.hpp 04-Graphs/008-scc.hpp 04-Graphs/014-tree_algorithms.hpp 04-Graphs/017-treeisomorphism.hpp 04-Graphs/027-blockcuttree.hpp 04-Graphs/028-cycle_basis.hpp 04-Graphs/029-planar_graph.hpp 04-Graphs/085-levelancestor.hpp --jobs 6 --only '^extraction (ops|lite)'
python3 '96-Local Testing/07-checks.py' --headers 04-Graphs/001-graph.hpp 04-Graphs/002-traversal.hpp 04-Graphs/003-toposort.hpp 04-Graphs/004-dsu.hpp 04-Graphs/005-shortest_path.hpp 04-Graphs/007-lca.hpp 04-Graphs/008-scc.hpp 04-Graphs/014-tree_algorithms.hpp 04-Graphs/017-treeisomorphism.hpp 04-Graphs/027-blockcuttree.hpp 04-Graphs/028-cycle_basis.hpp 04-Graphs/029-planar_graph.hpp 04-Graphs/085-levelancestor.hpp --jobs 7 --only '^(?!extraction (ops|lite))'
python3 '96-Local Testing/04-Graphs/001-graph_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/04-Graphs/001-graph_tester.py' --mode full --seed 1
python3 '96-Local Testing/04-Graphs/001-graph_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-22, header blob `91dfac46a143`; `05-testing.md`, Coverage), the stage `001-graph coverage` of the run above:

Coverage run (2026-12-22, lite blob `26615f531c1a`), the same stage, for `001-graph_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/04-Graphs/001-graph_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 368 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 30 lines, the same
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/04-Graphs/001-graph_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 180 branches, 30 with an outcome never taken; Lite: 9 branches, 3
```

- Branch outcomes never taken: the failure paths of the assertions on lines 77, 87, 94, 100, 118, 121, 122, 128, 132, 148, 189, 258, 271, 272, 303, 323, 333, 398, 424, 434, 435, 474, 541, 551, 566, 583 and 594, and in the Lite form 21, 31 and 37; and the two halves of `bool(in >> w) && ok` false at line 86 (malformed input, which the assertion after it rejects), and the guard of `addCycle` at line 150 (an empty list).

`--configuration optimized|checked|ASan-UBSan` selects one build for a targeted retry.

Machine code (2026-12-25, header blob `dfe69c6cc857`, base blob `91dfac46a143`): identical against ed5217f1f54a, 3 builds, 2045 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `31f9e2be30ef`, base blob `26615f531c1a`): identical against ed5217f1f54a, 3 builds, 2045 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

The [benchmark driver](<../../96-Local Testing/04-Graphs/00-foundations_benchmark.py>) compares the same BFS kernel on adjacency-list and CSR storage, on chain, star and connected random multigraphs at 32, 3,000 and 100,000 vertices, seed 20260927, with one checked warmup and five samples (repeated for smaller graphs). CSR conversion is timed separately; input construction is excluded. All traversal checksums agree. Both representations store O(n+m), and conversion keeps the input beside the output. Conditions, from the git-ignored `00-foundations_benchmark.json` log that also holds the raw samples: 11th Gen Intel Core i9-11900H (shared host), GCC 16.2.1 20260810, `-std=gnu++20 -O2 -DNDEBUG -mno-avx2`.

| 100,000-vertex random graph (499,999 logical edges) | Median |
|---|---|
| BFS on adjacency lists | 14.34 ms |
| BFS on CSR | 9.27 ms |
| CSR construction | 4.48 ms |

Tiny cases slightly favoured lists, and chain and star results varied. This supports an explicit reusable CSR option, not an automatic threshold or a general speed claim.

```bash
python3 '96-Local Testing/04-Graphs/00-foundations_benchmark.py'
```

## Sources

Retrieved and inspected on 2026-09-27; no source code was copied. The 2026-11-14 additions follow the pages in [00-sources.md](00-sources.md#fetched-2026-11-14-gr01) (definitions only, no code copied).

| Source | Inspected claims and use |
|---|---|
| [OI Wiki, 图的存储](https://oi-wiki.org/graph/save/) (page revision 2026-09-12) | Matrix, list and forward-star trade-offs and paired reverse arcs; used to assess storage coverage. |
| [Boost 1.89, Compressed Sparse Row Graph](https://www.boost.org/doc/libs/1_89_0/libs/graph/doc/compressed_sparse_row.html) | Source-group offsets, O(n+m) storage and immutable CSR use. |

The completeness sweep sources are in [00-sources.md](00-sources.md#fetched-2026-10-07-gr01gr02-re-audit); omitted candidates are in [00-notes.md](00-notes.md#gr01gr02-re-audit-omissions).

## Limits and Handoffs

- The row is verified: every operation it lists has a test. SUP38 (restructure R3, 2026-12-15) moved `unfoldTree`, `Graph::fromGraph6` and `Graph::toGraph6` from its missing list to the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>): no contest source asks for them exactly (`09-sources.md`, Scope Matching; user decision 2026-12-15).

## Aliases

Search aliases (SUP24, grab --find): 图的存储, 邻接表, 邻接矩阵, 前向星, 邻接串列, 线图, 导出子图, 诱导子图, 图的积, 笛卡尔积, 张量积, 强积, 字典积, 补图, 图的幂, 不交并, 图的并, 图的交, 边细分, 自我中心网络; graph product, Cartesian product, Kronecker product, complement graph, graph power, disjoint union, graph join, Mycielski graph, edge subdivision, compose (NetworkX); graph storage, adjacency list, adjacency matrix, forward star.

## History

- 2026-09-27: original GR01, full suite (seed 20260927) passed on g++ 16 with integration and 61 package probes; stress not run.
- 2026-10-06: inventory rewrite reopened the row as partial (line graph, induced subgraph, contraction, simplification).
- 2026-10-07: re-audit, implemented `lineGraph`, `inducedSubgraph`, `contract`, `simplify`; 5 findings fixed (missing operations, evidence claim, complexity lines, brace rule, T/M placement); full suite passed on g++ and g++-14, stress passed; independent review: findings 1–3, 5 and 7–14 confirmed fixed, no correctness defect.
- 2026-10-12: prune, added `Graph::fromAdjacency` and `fromMatrix`, removed `GraphLabels` (cases moved to `CoordinateCompression`); full suite passed on g++ and g++-14, stress passed; independent review: no correctness defect.
- 2026-11-06: SUP22 /finish (user decision 2026-11-06, `03-cpp.md`, Headers): template parameters taking a library type default to it (`template<class G = Graph>`), so `grab` of a function brings that type; calls deduce as before. `01-run.py --filter 04-Graphs` quick, full and `CXX=g++-14` full and `02-integration.py` passed.
- 2026-11-07: SUP24 follow-up added Chinese names to the search aliases: OI Wiki's page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; full and stress inputs and checks unchanged; every library-wide run passed.
- 2026-11-14: GR01, added `Graph::addPath`, `addCycle`, `addStar`, `Subgraph::vertex`, `edgeSubgraph`, `restrictedView`, `subdivideEdges`, `complementGraph`, `disjointUnion`, `graphJoin`, the four edge-set operations, seven products, `mycielskian`, `graphPower`, `toUndirected`, `toDirected`, `inDegrees`, `edgeId`; full suite passed on g++ and g++-14, stress passed; independent review: 8 findings (allTopologicalSorts unbounded under NDEBUG for a negative limit, comment cap, missing complexity symbols and output terms, addCycle on an empty list under NDEBUG, duplicated in-degree and layer loops, evidence wording, an unqualified std name) fixed.
- 2026-11-14: /finish GR01, independent audit: 12 findings (1 medium, 11 low) fixed; GraphArc got its own complexity line; past-end probes for both `operator[]`, `inducedSubgraph` and `restrictedView`, a `corona-overflow-window` probe that requires the corona assertion, and an exact `inducedSubgraph` edge-sequence oracle; full suite passed on g++ and g++-14, stress passed. Review of the fix diff: 8 low findings (evidence wording, probe text match, stderr restore, a notes line for the bounded BFS) fixed.
- 2026-11-27: GR01 limits recheck (experiment none): the ownership boundaries moved from Limits and Handoffs to Contracts (Scope); the review found the size bounds reachable, so five accepted-bound checks at exactly `INT_MAX` vertices and the `union-overflow`, `mycielskian-overflow` and `subdivide-overflow` probes were added; header unchanged; full suite passed on g++ and g++-14, stress passed, extraction of the tester and integration passed.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts) and Lite forms; independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-22: SUP24 added English names to the search aliases (`grab --find`); no code or test change.
