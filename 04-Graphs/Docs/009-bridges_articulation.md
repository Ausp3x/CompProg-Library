# 009-bridges_articulation.hpp — Evidence

Owned by package GR03 (lowlink, strong orientation, streaming bridges, orientations, local bridges); omissions are in [00-notes.md](00-notes.md#gr03gr26-re-audit-omissions), [00-notes.md](00-notes.md#gr03-omissions-2026-11-15) and [00-notes.md](00-notes.md#gr03-follow-ups-2026-12-22); GR03 sources are in [00-sources.md](00-sources.md#fetched-2026-11-15-gr03) and [00-sources.md](00-sources.md#fetched-2026-12-22-gr03-follow-ups).

## Contracts

### Scope

The row covers static lowlink with its bridges, articulation points, blocks, two-edge-connected components and strong orientation, bridges over an edge stream, local bridges, and orientations of an undirected graph: with even out-degrees, serving given pairs, maximizing the least reach, beside fixed one-way edges, and k-arc-connected. Block-cut and bridge-tree queries and two-edge-connectivity augmentation are row 27, incremental bridge maintenance is row 26, and dominators, st-numbering and ear decomposition, triconnectivity/SPQR and three-edge components are rows 24, 60, 61 and 74. Balanced orientations (in- and out-degree at most one apart) are row 10.

### Printing

`<<` writes the fields in declaration order, one line per scalar or flat array and one per inner list, through `graph_detail::writeLines` (`03-cpp.md`, Printing): `LowlinkResult`, `StrongOrientationResult` (`disconnected` as two numbers) and `ReachabilityOrientationResult`. `BridgesStreaming` writes its kept edges, one `u v index` line each. Every `debugView` hook records the fields by name (`count` and `kept` for the stream). All cost the size of what they write.

### LowlinkResult, lowlink, StrongOrientationResult and strongOrientation

The header computes static undirected multigraph lowlink in `O(n + m)` time and memory, output included. Inputs are the verified `Graph` or `CsrGraph`; vertices, edge IDs and arc IDs keep their foundation contracts, and weights are ignored across the full signed 64-bit domain. The graph is never changed, and traversals are iterative. Returned arrays own their storage, while edge and arc references use the input numbering. The number of returned vertex blocks must fit `int`, checked when a block is appended. Result storage is read-only to callers.

| API / fields | Meaning |
|---|---|
| `lowlink(g)` | Complete `LowlinkResult` for every connected component, isolated vertices included. Directed input violates a checked precondition. |
| `tin`, `low`, `parent_arc`, `roots` | DFS discovery permutation; least of `tin[u]` and the discovery times that back edges of `u`'s subtree reach; entering arc (`-1` at roots); original component roots in increasing minimum-vertex order. |
| `bridges`, `is_bridge` | Logical edge IDs whose deletion increases the number of connected components, in DFS finish order; parallel edges stay distinct. |
| `is_art` | Vertex deletion increases the number of connected components. Neither an isolated vertex nor a loop makes a vertex an articulation point. |
| `cut_components` | `cut_components[u]` is the number of connected components of the graph with `u` and its incident edges deleted. With `c` original components and `k(u)` DFS children `x` of `u` with `low[x] >= tin[u]`, it equals `c - 1 + k(u)` at a DFS root and `c + k(u)` elsewhere; `is_art[u]` is `k(u) > (u is a root)`. The count after deleting edge `e` is the component count plus `is_bridge[e]`, so it needs no field. |
| `component`, `components` | Vertex partition after deleting every bridge (two-edge-connected or edge-biconnected components), singletons included. Component IDs follow increasing minimum vertex. |
| `block_edges`, `block_vertices`, `edge_block` | Vertex-biconnected blocks with edge membership and unique vertex lists; every edge occurs in exactly one block. A bridge is a two-vertex, one-edge block, each loop its own one-vertex block, and a vertex with no incident edge an empty-edge singleton block. Blocks follow DFS emission order. |
| `orientation` | One arc ID per logical edge: DFS tree edges point away from the root, other non-loop edges toward an ancestor, loops take their first encountered arc. |
| `strongOrientation(g)` | A `StrongOrientationResult` with the same per-edge arc choices (`arcs`), the SCC vertex partition (`component`, `groups`) and the minimum attainable number of SCCs (`count`). The orientation is returned even when the graph cannot be strongly connected. |
| `ok`, `bridge`, `disconnected` | Robbins test: connected and bridgeless. The empty graph succeeds vacuously and has zero SCCs. `bridge` is an obstruction edge ID or `-1`; `disconnected` is a pair of vertices in different components or `{-1,-1}`. Both witnesses can be present. |

Vertex blocks overlap at articulation vertices, so they are not a partition. Under the loop convention a vertex may lie in several blocks only because of loops, so callers must use `is_art` rather than count block memberships. An isolated vertex with loops has one block per loop and no empty-edge block. Distinct non-loop blocks share at most one vertex. A connected non-loop graph's bridge-deleted components are strongly orientable even when they contain articulation vertices (two cycles meeting at one vertex).

The result is a static snapshot with no incremental state, shared cache or borrowed adjacency; call again after changing the graph. IDs and member order are deterministic for a fixed adjacency order, but no sorted block or bridge order is promised.

### BridgesStreaming

`BridgesStreaming(n)` reads an edge stream on `n` vertices in O(n) memory, for inputs whose edges do not fit in memory (OI Wiki 双连通分量, LOJ #2788). `add(u, v)` asserts `0 <= u, v < n` and fewer than `INT_MAX` edges, and returns the edge's stream index `0, 1, ...`; loops and parallel edges are allowed. `bridges()` returns the increasing stream indices of the bridges among all edges added so far and may be called between adds; it costs O(n) time and O(n) workspace, each `add` O(α(n)) amortized. It runs a bridge-only lowlink on the kept edges itself (a CSR adjacency of edge IDs, discovery and low times, and the parent edge of each vertex in place of a DFS stack), not `lowlink`, whose `Graph` copy and full result would cost about four times the stream's own memory ([00-notes.md](00-notes.md#gr03-omissions-2026-11-15)). Measured on 2026-11-27 at the LOJ #2788 bounds (n = 100,000, m = 6,000,000 random edges ending in one pendant bridge; static `-O2 -DNDEBUG` build on g++ 16.2, peak RSS by `getrusage` in a scratch driver that is not kept, three runs each): 6.4–7.4 MB after the stream, 9.2–9.4 MB with the `bridges()` call, against 32.6–33.8 MB when it called `lowlink`, the same answer from both. `kept` (at most `2(n − 1)` edges) and the two DSUs are public state that callers must not mutate.

An edge is kept when it joins two trees of the first forest `F1` or, failing that, of the second forest `F2` built from the edges `F1` rejected; `F1` is a maximal spanning forest of the stream and `F2` one of the rest. An edge in neither is not a bridge, since `F2` already joins its endpoints. For a kept edge `e`, a bridge of the stream is a bridge of the kept subgraph `H`. Conversely, suppose `e` lies on a cycle of the stream but is a bridge of `H`, splitting `H − e` into sides `A` and `B`. Some other stream edge `f` crosses the cut. `f` is not kept, so `F1` and `F2` each join its endpoints by a path, which must cross the cut through `e`; then `e` lies in both forests, impossible since `F2` takes only edges `F1` rejected. So `e` is a bridge of the stream exactly when it is one of `H` (the two-forest certificate of Nishizeki and Poljak).

Nishizeki and Poljak (1994), named in the GR03 sweep ([00-sources.md](00-sources.md#fetched-2026-11-15-gr03)) and read on 2026-11-22 ([00-sources.md](00-sources.md#fetched-2026-11-22-source-check)), prove the two-forest step for graphs that are k-edge-connected as a whole (Theorem 1.2); the per-edge statement above is this package's own argument, the same exchange as their proof. The LOJ #2788 statement (bridges of a loopless multigraph with up to 6,000,000 edges in 16 MiB) matches this contract, which also allows loops, in memory as measured above; the oracles check loopless and looped streams.

### evenOutdegreeOrientation

`evenOutdegreeOrientation(g, arcs)` asserts undirected input (loops and parallel edges allowed) and fills `arcs` with one arc ID per edge (`g.arcs[arcs[e]].id == e`; the edge points from that arc's `from`). It returns true exactly when every out-degree is even, which is possible exactly when every connected component has an even number of edges (each edge adds one to one out-degree; a loop adds one to its vertex). Otherwise the orientation still has the fewest odd vertices: exactly the smallest vertex of each odd-edge component. It uses the forest of `dfsForest(g)` (row 02), rooted at each component's smallest vertex; directed input under `NDEBUG` keeps its tree arcs, a meaningless but in-bounds result. Non-tree edges take their first arc, and tree edges are fixed in reverse preorder, children before parents: a child whose out-degree is odd takes its parent edge, otherwise the parent does. Every non-root vertex ends even, and the root's parity is the component's edge count. O(n + m) time and memory (CSES Even Outdegree Edges, whose statement matches this contract without loops and parallel edges).

### localBridges

`localBridges(g, weighted = false)` asserts undirected input and, when `weighted`, every edge weight `>= 0`. It returns `{e, span}` in increasing edge ID for every non-loop edge `e = (u, v)` with no third vertex adjacent to both `u` and `v` (no triangle; parallel copies of `u–v` are separate local bridges). `span` (`lll`) is the fewest edges, or with `weighted` the least total weight, of a `u`–`v` path avoiding `e` (other parallel copies may be used), and `-1` when none exists, which is exactly when `e` is a bridge (NetworkX `local_bridges(G, with_span=True, weight)`, which rejects multigraphs and reports a missing span as infinity; parallel copies are this header's extension, and a loop never counts as a common neighbour here, while NetworkX counts it).

Cost: triangle membership costs O(m · sqrt(m)). Each distinct vertex pair joined by an edge scans the neighbours of its endpoint of smaller (degree, index) once against the marked neighbours of the other, and every parallel copy takes that result; degrees count copies, and at most 2·sqrt(m) vertices have degree above sqrt(m), which bounds the scans between them. Scanning per copy would cost O(m²) on a bundle of parallel edges. Bridges come from `lowlink` and need no search. The other local bridges are handled once per vertex pair, at the copy of least ID: its copies are listed from the endpoint of smaller degree (O(m · sqrt(m)) over all pairs, by the triangle argument), and one BFS (Dijkstra when `weighted`) from `u` skips every `u → v` arc and stops at `v`, in O(n + m) (O((n + m) · log(n + m)), each vertex settled once). A path avoiding `e` that uses another copy is that copy alone, since it enters `v` from `u`, so each copy's span is the least of the search result and the least weight among the other copies (1 unweighted); unweighted, a pair with several copies spans 1 and runs no search. Total O(n + m · sqrt(m) + b · (n + m)) for `b` searched pairs, memory O(n + m); per-copy searches would cost O(k · (n + m)) on a bundle of k copies. Under `NDEBUG` a negative weight still ends within that bound, since no settled vertex is relaxed again.

### reachabilityOrientation

`reachabilityOrientation(g, pairs)` asserts undirected input and pair ends in `[0, n)`, and returns an orientation in which every pair `(x, y)` has a directed path `x → y`, as one arc ID per edge in `arcs`; `ok = false` with empty arrays when there is none. `forced[e]` is true when every orientation serving the pairs gives edge `e` the arc `arcs[e]`; it is false for loops. Pairs with `x = y` ask nothing. O(n + m + q) time, O(n + m) memory. Codeforces 555E asks only whether an orientation exists; CEOI 2017 One-Way Streets (Luogu P4652) guarantees one and asks which edges are forced and to which direction.

Proof. The lowlink orientation makes each two-edge-connected component strongly connected (Correctness), so a pair is served exactly when every bridge on its path in the bridge forest points along it. A pair in two components of `g` cannot be served. Let bridge `(p, u)` separate the DFS subtree of `u`, whose discovery times are `[i, i + size)`. A pair crosses it upward exactly when its first vertex lies in the subtree and its second does not, so some first vertex in the subtree has a partner with discovery time below `i` or at least `i + size`; the least and the greatest partner time over the subtree decide that, and the second vertices decide the downward crossings. Both kept per vertex and folded into the parent in reverse discovery order, they cost O(1) per vertex and pair, with no LCA. A bridge crossed both ways is infeasible, and at a DFS root any crossing means a pair in two components. A bridge crossed one way is forced; an uncrossed bridge may be reversed; and reversing every edge of one two-edge-connected component keeps it strongly connected, so none of its edges is forced.

### maxMinReachOrientation

`maxMinReachOrientation(g)` asserts undirected input and returns `{r, arcs}`: the greatest `r` such that some orientation lets every vertex reach at least `r` vertices, itself included, and such an orientation as arc IDs. `r = 0` on the empty graph. O(n + m) (Codeforces 732F, connected there).

Proof. In any orientation the SCCs of a connected component of `g` have a sink, which lies inside one two-edge-connected component, since no directed cycle uses a bridge; its vertices reach no more than that component's size. So `r` is at most the size of the largest two-edge-connected component of each connected component. Pointing every bridge toward the largest one (`t`) attains it: each vertex reaches `t`'s component, which is strongly connected. The construction first points every bridge at the parent side, then turns the bridges on the path from the root to `t` downward.

### mixedStrongOrientation

`mixedStrongOrientation(g, fixed, arcs)` asserts undirected input and `fixed.size() == m`. Edge `e` is one-way from `g.edges[e].u` to `g.edges[e].v` when `fixed[e]`, else two-way. It returns whether that mixed graph is strongly connected (true for `n ≤ 1`) and then fills `arcs` with an orientation that is still strongly connected and leaves the fewest edges two-way: `arcs[e] = -1` exactly on the bridges, which stay two-way, and one-way edges keep their direction. On false, `arcs` is unchanged. O(n + m) (POJ 1438 One-way Traffic; Boesch and Tindell's theorem for mixed graphs).

Proof. Pass one is a DFS from vertex 0 along the arcs still allowed, which orients each two-way edge as first scanned; a tree edge `v → u` is oriented only when `low[u] < tin[u]`. If `low[u] ≥ tin[u]`, no arc but the tree edge leaves the subtree `D(u)`: an edge between `D(u)` and an unfinished vertex outside it was scanned from the inside first. If that tree edge is one-way, or some vertex is never reached, the graph is not strongly connected. Otherwise every vertex reaches vertex 0 by induction on `tin` (through an arc to a smaller time, or back over the two-way tree edge), so the graph `G1` after pass one is strongly connected. Pass two does the same on the reversed arcs.

An edge `e` left two-way by both passes is a bridge. Let pass one have entered `u` from `v` by `e`, so that `U = D(u)` is left in `G1 − e` by no arc. Suppose pass two also entered `u` from `v`, with subtree `A`, which no arc of `G1 − e` enters. If an arc `x → w` of `G1 − e` entered `U`, then `w` reaches `u` in `G1` without `e` (it can leave `U` only by `e`, at `u`), so `w` and `x` lie in `A`; and `v` reaches `x` without `e` (a simple path that used `v → u` could leave `U` only by `u → v`), so `v` lies in `A`, although it is the parent. So `e` alone joins `U` to the rest. If pass two entered `v` from `u`, its subtree `A` contains `v` but not vertex 0, and no arc of `G1 − e` enters it; but pass one's tree path from 0 to `v` avoids `e`, a contradiction. Conversely a bridge must stay two-way, so the number of two-way edges is least.

### kArcConnectedOrientation

`kArcConnectedOrientation(g, k, arcs)` asserts undirected input and `k ≥ 0`. It returns whether `g` is `2k`-edge-connected and then fills `arcs` with an orientation in which every ordered pair of vertices has `k` arc-disjoint paths; by Nash-Williams' theorem one exists exactly then. Loops and parallel edges are allowed; `n ≤ 1` and `k = 0` always succeed; on false, `arcs` is unchanged. For `k = 1` `strongOrientation` answers the same question in O(n + m). O(n³ · k³ + n · m) time, O(n · k + m) memory. No contest problem found asks for `k > 1` ([00-sources.md](00-sources.md#fetched-2026-12-22-gr03-follow-ups)).

`lowlink_detail::adjacencyOrder` computes a maximum adjacency order with vertex buckets capped at `c = 2k`, and the rank of each edge `e = ab`, `b` later: how many edges join `b` to the vertices up to `a` in scan order. By Nagamochi and Ibaraki, an edge of rank at least `c` joins two vertices that no cut below `c` separates, the edges of rank at most `c` keep every cut's size up to `c`, and the last vertex's own cut has the smaller of `c` and its degree of them. These hold with the cap too. For `j ≤ c` let forest `j` be the edges of rank `j`. A new tree of it starts only when no unscanned vertex has rank `j` or more, which the cap does not change, so once a rank-`j` edge has reached `b`, every vertex scanned up to `b` joins the same tree. The ends of an edge of rank `i` are therefore joined in each of the forests `1` to `min(i, c)`, and no smaller cut separates them; and each forest is maximal among the edges the earlier ones leave, so together they keep `min(c, size)` edges of every cut.

`lowlink_detail::smallCut` contracts the edges of rank at least `c` and repeats until the last vertex has degree below `c`, whose contracted set it returns, or one vertex is left. Each round contracts at least one edge, so it costs O(n · (n + edges)). With `z` given, whose degree is below `c`, it starts every order from `z`, so the returned side never holds `z`; no edge at `z` reaches rank `c`, so `z` stays uncontracted, and once two vertices are left their cut is the one around `z` alone, which it ignores.

The orientation follows Lovász' splitting-off. For `z = n − 1, …, 1`: keep the edges of rank at most `c`, after which the last vertex of the order has degree exactly `c`, and swap it into place `z`. Pair its `c` edges one pair at a time: edges `uz` and `zv` are replaced by `uv` when every cut that does not separate `z` alone keeps `c` edges. Lovász' theorem gives each edge `uz` a partner, since the degree of `z` stays even. When `v` fails, `smallCut` returns a side `X` that holds `u` and `v` and has at most `c + 1` edges out before the split; every other neighbour of `z` in `X` fails for the same reason and is skipped. At most `c` tests per pair, `k` pairs per vertex and O(n² · k) per test give O(n³ · k³). At the end one vertex and no edge is left. Undoing the splits in reverse, the arc of `uv` becomes a path through `z` in its direction: a vertex set that separates two other vertices keeps its `k` arcs out, and `{z}` has `k` in and `k` out. Dropped edges take any direction, and returning an edge never lowers a cut.

### Lite Forms

`009-bridges_articulation_lite.hpp` (`03-cpp.md`, Lite Forms) holds a form of each operation that grab prints in more than 88 lines, over adjacency lists (`00-notes.md`, Lite Forms); undirected edges stand in both lists and a loop twice in its own. An oriented edge is a pair `{tail, head}`; the pairs follow the edges `{u, v}`, `u ≤ v`, in sorted order, parallel copies together. Grab prints, printing not counted:

- `lowlinkLite(g)` 68 lines, returning `LowlinkResultLite`: bridges as `{parent, child}`, components and blocks as vertex lists, the orientation as pairs.
- `strongOrientationLite(g)` 88 lines, calling `lowlinkLite`.
- `evenOutdegreeOrientationLite(g, arcs)` 47 lines, over its own breadth-first forest.
- `localBridgesLite(g, weighted)` 46 lines, over `(to, w)` lists: `{u, v, span}` in sorted order.
- `reachabilityOrientationLite(g, pairs)` 66 lines, with its own lowlink.
- `maxMinReachOrientationLite(g)` 86 lines, calling `lowlinkLite`.
- `kArcConnectedOrientationLite(g, k, arcs)` 85 lines, with `smallCutLite` and `adjacencyOrderLite`.

The logarithm in their bounds is the sort that numbers the edges (`edgeIdsLite`), which `kArcConnectedOrientationLite` avoids with its own list. `kArcConnectedOrientationLite` contracts one edge per round and picks the next vertex by a scan, which costs the factor `n` its bound names. `localBridgesLite` searches bridges too, since it runs no lowlink; its bound counts them in `b`, and it finds a triangle by binary search in the sorted lists, the logarithm beside `m · sqrt(m)`. Left out: `LowlinkResult::cut_components`, `edge_block`, `block_edges` and the flags that follow from the returned pairs, `StrongOrientationResult::count`, `component` and `groups` (`lowlinkLite` returns the components), and the operations within 88 lines, `BridgesStreaming` and `mixedStrongOrientation`. Kept assertions: heads in `[0, n)`, pair ends in range, weights `≥ 0` when `weighted`, and symmetric lists with each loop twice in every form but `localBridgesLite` and `kArcConnectedOrientationLite`, which read each edge from one list. `k ≥ 0` is not asserted; a negative `k` counts as 0, as in the header under `NDEBUG`.

### Correctness

The explicit DFS stack keeps the next adjacency position of each active vertex and simulates recursive discovery and return exactly. Skipping only the reverse arc of the tree edge keeps a second parallel edge as a back edge. An undirected DFS has no cross edges between finished subtrees. On return from child `u` of `v`, `low[u]` is the minimum discovery index reachable from `u`'s subtree by tree edges and at most one upward non-tree edge. So `(v,u)` is a bridge exactly when `low[u] > tin[v]`, a non-root `v` is an articulation point exactly when some child has `low[u] >= tin[v]`, and a DFS root is one exactly when it has at least two children. Loops affect none of these conditions.

Each non-loop edge enters the edge stack once: on tree discovery or from the descendant endpoint of a back edge. At `low[u] >= tin[v]`, the edges above and including `(v,u)` form exactly one maximal vertex block: a connection from its child-side vertices to an earlier open block avoiding `v` would force `low[u] < tin[v]`, and the open back-edge chains link every popped part without a separating internal vertex. Loops are emitted at once as one-edge blocks and do not disturb the stack; bridge and isolated-vertex singleton blocks complete the convention. A marking array deduplicates each block's vertices without sorting, so output work is linear.

Deleting all bridges and traversing the rest gives the two-edge-connected partition. In the reported orientation, each such component's root reaches all its vertices by downward tree edges, and every non-root vertex reaches an ancestor through the back-edge escape of its entering tree edge, so repeated escapes reach the root and the component is strongly connected. No bridge lies on a directed cycle in any orientation, and different original components cannot communicate, so every orientation has at least one SCC per bridge-deleted component; this construction attains that bound. This also proves Robbins' connected-and-bridgeless criterion and the obstruction witnesses.

Each vertex and arc is scanned a constant number of times, each edge is pushed and popped once, and every block's vertex list is at most twice its edge list except isolated singletons. All bounds are worst-case, output included.

### Legacy Mapping

The originals of the removed adapters (bridge and articulation lowlink, not SCC) stay in `OLD/algorithms.cpp`, `OLD/[1] algorithms.cpp` and the Team Notebook sources under `OLD`.

- `Tarjan(n, adj)` → `auto low = lowlink(g)` with `g = Graph::fromAdjacency(adj)`: `is_art`, `low` and `tin` (was `t_in`); the bridge pairs are `minmax(g.edges[e].u, g.edges[e].v)` over `e` in `low.bridges`. `adj` must hold exactly `n` lists, because lists past `n` become vertices, and be symmetric as multisets with a loop listed twice; a loop changes no bridge or articulation answer, so dropping it is equally valid. `tin` and `low` keep their meanings, but the DFS may number vertices differently. `vst` (all true) and `timer` (`n`) have no counterpart.
- `BridgeAlgo(n, adj)`, `build(adj)` and `dfs(cur, prv, adj)` → the same call, with the bridge pairs collected in a `set`. Each call returns a fresh result, so nothing needs a reset.
- `lowlink_detail::graph(n, adj)` → `Graph::fromAdjacency(adj)` under the list conditions of the `Tarjan` line; it keeps loops and adds the edges in increasing `(min, max)` order, where the old builder dropped loops and kept list order.
- `StrongOrientation(n, m)`, `addEdge(u, v, id)`, `solve()` (`OLD/Team Notebook/src/algs.cpp:1474`, `algsbetter.cpp:1477`, `test.cpp:315`) → `strongOrientation(g)` with the edges added in ID order: its `{comp_cnt + bridge_cnt, orient}` is `count` and `arcs`, where `orient[id] == '>'` exactly when `g.arcs[arcs[id]].from == g.edges[id].u`.
- `OLD/Team Notebook/src/graph/old_cutpoints-bridges.cpp`: its vertex-block feature is covered by `block_vertices`; isolated vertices, exact parallel-edge parent skipping and stable bridge IDs repair gaps in that reference. The bridge-only `old_bridgealgo.cpp` is covered by `bridges`/`is_bridge`.

## Feature-to-Test Map

`96-Local Testing/04-Graphs/009-bridges_articulation_tester.py` uses the shared contest runner. Exhaustive cases run in increasing graph size, then reproducible random cases and named large shapes. Quick covers all looped simple graphs through three vertices, all looped graphs of multiplicity at most two through two vertices, 100 random multigraphs through seven vertices and 20,000-vertex shapes. Full extends the exhaustive bounds to four and three vertices, uses 1,500 random multigraphs through eight vertices and 200,000-vertex shapes. Stress adds all loopless simple graphs through six vertices, 12,000 random trials and 500,000-vertex shapes. Quick, full and stress also run 60, 600 and 3,000 dense multigraphs through seven vertices for `k ≤ 7`: unions of random Hamiltonian cycles, two dense halves joined by exactly `2k` edges, and random edges. Random trials periodically duplicate an existing edge as a metamorphic fixture. The sanitizer build (`-O1 -g -D_GLIBCXX_ASSERTIONS`) also enables leak detection, `-fno-sanitize-recover=all`, frame pointers and non-PIE linking.

| Feature | Independent verification |
|---|---|
| Bridge flags and IDs | Delete each logical edge and recount components, loops and parallel edges included. |
| Articulation vertices | Delete each vertex and compare the global component count, including roots, isolated vertices and disconnected graphs. |
| Vertex blocks and edge membership | Enumerate every vertex subset, keep maximal subsets that stay connected after each one-vertex deletion, recover all internal non-loop edges, then add the documented loop and isolated blocks. Compare vertex and edge lists and every edge-to-block index. |
| Edge components | Independent traversal after removing the deletion-oracle bridges; labels, complete groups and minimum-vertex order. |
| `lowlink`: DFS diagnostics (`tin`, `low`, `parent_arc`, `roots`) | Discovery permutation, exact root set, acyclic parent arcs, and independently enumerated descendant and back-edge pairs for every lowlink value. |
| `strongOrientation`, `StrongOrientationResult`, `orientation`: Robbins and witnesses | Every selected arc ID validated; transitive closure checks the exact SCC equivalence. Obstruction edges and vertices against independent deletion and component oracles and the minimum-component lower bound. |
| `lowlink` on `Graph::fromAdjacency` lists (the removed `Tarjan`/`BridgeAlgo` cases) | Every enumerated and random case rebuilt from its symmetric lists (loops listed twice): sorted bridge endpoint pairs and articulation flags against the deletion oracles. Repeated calls after adding a parallel edge and then a new edge return fresh bridges. `tin`/`low` are checked independently on the original multigraph: `tin` must be a permutation, the DFS forest is rebuilt from `tin` alone (each vertex's parent is its neighbour with the largest earlier discovery time, a property of every undirected DFS), every non-loop edge must join an ancestor and a descendant, and each `low[u]` must equal the minimum discovery time over `u`'s subtree and the back edges (including extra parallel copies of tree edges) leaving it. |
| `cut_components` | Deletion oracle: BFS component count of the graph without each vertex, for every enumerated and random case (Graph and CSR), plus the 200,000-vertex chain, cycle and parallel star. |
| Boundaries and lifetime | Empty graphs, singleton loops, dyads, parallel parent edges, several cycles meeting at a cutpoint, disconnected isolated vertices, full-range ignored weights, copied and moved results, graph mutation and repeated calls. |
| Scale and stack safety | Long chain, closed chain and parallel-edge star (plus root loop), with exact known block, bridge and articulation expectations. |
| `BridgesStreaming`: `add`, `bridges` | Every small case streamed edge by edge: `add` returns 0, 1, ..., `kept.size() <= 2(n − 1)` after each add, `bridges()` after every prefix against an edge-deletion union-find oracle and twice at the end (Graph and CSR cases). Full: about 260,000 shuffled edges on 200,000 vertices (chain, random forest, short cycles, parallel edges, loops) checked at one third and at the end against a tester-side iterative Tarjan that every small case validates against the deletion oracle; a 300,001-edge dense stream on 1,000 vertices ending in one pendant bridge |
| `evenOutdegreeOrientation` | `arcs` prefilled with junk (every edge gets an arc whatever the forest); size, `g.arcs[arcs[e]].id == e`, result true iff every component's edge count is even, odd out-degree exactly at each odd-edge component's smallest vertex (components by tester BFS, union-find on large cases); the random large graph (Graph and CSR), chain and cycle; triangle and triangle-with-loop fixtures |
| `localBridges` (unweighted and weighted) | Triangles from explicit neighbour sets, spans by 128-bit Bellman–Ford on the graph minus `e`; unweighted (default argument, weights ignored) and weighted with weights 0..3 and near the 64-bit maximum, Graph and CSR; zero-weight square, triangle, parallel copies with a loop and bridge fixtures; a 1000×100 grid with a doubled edge and a loop (weighted spans to 1.2e19) plus a 100,000-vertex chain tail (quick: a 10×100 grid); a 200,000-vertex wheel with a pendant edge for the degree-ranked triangle test; 200,000 parallel copies of `0–1` closing one triangle (one scan per distinct pair); 200,000 copies of `0–1` beside the path `0–2–3–1` with no triangle (exact unweighted and weighted spans, one search per pair) |
| `reachabilityOrientation`, `ReachabilityOrientationResult` | Every enumerated and random case, three pair lists each, Graph and CSR: existence, every pair served (closure), `forced` against the sides of each bridge from the deletion oracle, and that oracle against all `2^m` orientations for `m ≤ 6`; the long chain with pairs forcing all or two parts of it and a conflict; a cycle served both ways |
| `maxMinReachOrientation` | Every case, Graph and CSR: the value from the deletion oracle's components, confirmed over all `2^m` orientations for `m ≤ 6`, and the least reach of the returned orientation by closure; long chain and cycle |
| `mixedStrongOrientation` | Every case with three random `fixed` sets, Graph and CSR: existence by closure of the mixed graph, `arcs` prefilled and unchanged on failure, one-way edges kept, `-1` exactly on the deletion oracle's bridges, the result strongly connected; the fewest two-way edges over all `3^f` choices for `f ≤ 5` free edges; long chain and cycle with one fixed edge |
| `kArcConnectedOrientation` | Every case and the dense multigraphs, Graph and CSR, every `k` up to one past the answer (at most 7): existence against the least cut over all vertex sets, `arcs` prefilled and unchanged on failure, and every vertex set of the result has `k` arcs out (Menger); circulant and random unions of cycles on 60 vertices (24 in quick) for `k = 1, 2, 3, 5` by `k` augmenting paths from and to vertex 0, `k + 1` rejected on the circulant; `k = INT_MAX` |
| Lite forms: `lowlinkLite`, `strongOrientationLite`, `evenOutdegreeOrientationLite`, `localBridgesLite`, `reachabilityOrientationLite`, `maxMinReachOrientationLite`, `kArcConnectedOrientationLite` | Every `Graph` case above through the same oracles, their pairs mapped back to arcs of the graph: DFS forest rebuilt from `tin`, bridges, articulation flags, components, blocks, witnesses and closure for the first two; the long chain and cycle, the random large graph and a 10×100 grid with a pendant edge, in every mode, for the others |
| Calls outside the domain under `NDEBUG` | `unchecked()` in the optimized build: a negative weight, unmirrored lists and loops listed once, and `k = -1` and `INT_MIN`, each ending in bounds (the first would run out its time limit) |
| `<<` and `debugView` | `printing()`: literal text for the empty value and a triangle with a pendant edge of each result struct, for the stream before and after three edges, and for the three Lite result hooks |
| Checked preconditions | 23 death probes. The original nine: `stream-end`, `even-directed`, `local-directed`, `local-negative` (a negative weight with `weighted`), directed Graph and CSR passed to each free function, and an out-of-range entry in undirected lists through `Graph::fromAdjacency` (`adjacency-endpoint`). Unmirrored lists and a loop listed once are `001-graph_tester` probes. The `INT_MAX` block-count assertion bounds a count no test can allocate, so review checks it, not a runtime fixture. |

## Commands and Results

2026-12-22 (GR03 follow-ups), after the review's fixes. Linux x86-64 (WSL2), AMD Ryzen AI 9 HX 370, GCC 16.0.1 20260322 (experimental) and GCC 14.3.0 (`CXX=g++-14`), clang 21.1.8 with llvm-cov, CPython 3.14.4, GNU++20, `-Wall -Wextra -Wconversion -Werror`; seed 1. The stages of `07-checks.py GR03` ran in parts, since the machine is short of memory:

| Stage | Result |
|---|---|
| `009-bridges_articulation full g++` | PASS, 3 configurations, 4,251 cases and 6,425,755 checks per configuration, 23 assertion probes; `MEMORY peak=1607MB` |
| `009-bridges_articulation full g++-14` | PASS, the same counts, `MEMORY peak=1585MB` |
| `009-bridges_articulation stress` | PASS, 3 configurations, 52,955 cases and 44,171,728 checks per configuration, `MEMORY peak=1534MB` |
| `009-bridges_articulation coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, each Lite form within 88 lines |
| quick mode of the eight dependent testers (012, 013, 014, 021, 026, 027, 031, 085) | PASS |
| `migration`, `workspace`, `consistency`, `braces` | PASS |
| `integration` | PASS: 223 standalone and aggregate headers, scalar and AVX2 multi-TU, workspace, Core full fixtures under the Windows ABI; peak 8070 MB. On the contributor's machine the Windows build of `07-dynmodint32_cases.cpp` did not compile with mingw GCC 13 (`01-Core/07-modint.hpp:702`, a file this package does not change) |
| `10-merge whole`, `12-hooks whole` | PASS on `master`'s copies, on the maintainer's machine; on the contributor's, `test_sandbox_probe`, `test_notify` and `test_notify_click` failed, which depend on the machine |

`/merge-pr 6` (2026-12-22, Intel Core i9-11900H, GCC 16.2.1 and 14.4.1) reran on the final headers the full suites on both compilers, stress, coverage, the quick suites of 026 and 027, extraction `ops` and `lite`, `migration`, `workspace`, `consistency` and `integration`, and all passed; the rows `integration` and `10-merge whole` and the coverage record are its results.

```bash
python3 '96-Local Testing/07-checks.py' GR03
python3 '96-Local Testing/04-Graphs/009-bridges_articulation_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/04-Graphs/009-bridges_articulation_tester.py' --mode full --seed 1
python3 '96-Local Testing/04-Graphs/009-bridges_articulation_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-22, header blob `a838ab0240a5`; `05-testing.md`, Coverage), the stage `009-bridges_articulation coverage`, rerun by `/merge-pr 6` on the maintainer's machine.

Coverage run (2026-12-22, lite blob `5a72727fe4fc`), the same stage, for `009-bridges_articulation_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/04-Graphs/009-bridges_articulation_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 329 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 267 lines, the same
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/04-Graphs/009-bridges_articulation_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 201 branches, 13 with an outcome never taken; Lite: 174 branches, 5
```

- Branch outcomes never taken: the failure paths of the assertions on lines 36, 43, 53, 135, 171, 190, 192, 272, 307 and 386, and in the Lite form 12, 137, 209 and 287; line 182, `rev == -1`, true only for directed input under `NDEBUG`; line 231, the search queue running empty, which a non-bridge never lets happen; and line 411 (Lite 309), no partner left for an edge, which Lovász' theorem excludes.

Earlier runs: 2026-11-27 (GR03 limits recheck, the lean `BridgesStreaming::bridges`, experiment none). Intel Core i9-11900H, Linux x86-64, GNU++20, CPython 3.14, the runner's optimized, checked and ASan/UBSan builds; GCC 16.2.1 unless stated, beside other worktree sessions. No timing benchmark is claimed; the `bridges()` memory measurement is under `BridgesStreaming`.

| Command | Result |
|---|---|
| `009-bridges_articulation_tester.py --mode full --seed 20261127` | PASS, 3 configurations, 3,649 cases and 3,803,854 checks per build, 9 probes; runs 2.05 s optimized, 44.08 s checked, 38.44 s ASan-UBSan; pre-flight quick peak 57 MB; peak 1393 MB |
| `CXX=g++-14 009-bridges_articulation_tester.py --mode full --seed 20261127` (GCC 14.4.1, floor) | PASS, 3 configurations, same counts; peak 1391 MB |
| `009-bridges_articulation_tester.py --mode stress --seed 42` | PASS, 3 configurations, 49,945 cases and 27,228,147 checks per build; runs 12.62 s optimized, 136.43 s checked, 188.28 s ASan-UBSan; peak 1587 MB |
| `05-extraction.py ops --filter 04-Graphs/009-bridges_articulation.hpp` | PASS, 8 operations in 8 distinct extractions on g++ and g++-14 |
| `05-extraction.py testers --filter 009-bridges_articulation` | PASS, 1 quick run on the extracted build |
| `02-integration.py` | PASS: 192 standalone and aggregate headers, scalar and available AVX2 multi-TU, workspace; peak 3452 MB |
| `03-consistency.py` | No errors |

```bash
python3 '96-Local Testing/04-Graphs/009-bridges_articulation_tester.py' --mode full --seed 20261127
CXX=g++-14 python3 '96-Local Testing/04-Graphs/009-bridges_articulation_tester.py' --mode full --seed 20261127
python3 '96-Local Testing/04-Graphs/009-bridges_articulation_tester.py' --mode stress --seed 42
python3 '96-Local Testing/05-extraction.py' ops --filter 04-Graphs/009-bridges_articulation.hpp
python3 '96-Local Testing/05-extraction.py' testers --filter 009-bridges_articulation
python3 '96-Local Testing/02-integration.py'
python3 '96-Local Testing/03-consistency.py'
```

Machine code (2026-12-25, header blob `f9f61bb94217`, base blob `a838ab0240a5`): identical against ed5217f1f54a, 3 builds, 1807 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `e5c221a4629c`, base blob `5a72727fe4fc`): identical against ed5217f1f54a, 3 builds, 1807 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

The implementation is independent code from the stated invariants; no source body was copied. These references were retrieved and read on 2026-09-27, including their degenerate-input conventions:

- [cp-algorithms, “Strong Orientation”](https://cp-algorithms.com/graph/strong-orientation.html), last update 2024-06-24: Robbins' theorem, DFS orientation, and the extension minimizing the SCC count to original components plus bridges.
- [KACTL, “BiconnectedComponents.h”](https://github.com/kth-competitive-programming/kactl/blob/main/content/graph/BiconnectedComponents.h), Simon Lindholm, dated 2017-04-17, CC0: edge-ID parent exclusion and linear edge-stack decomposition. It omits bridges from callback blocks; this API includes bridge dyads and accounts for loops and isolates.
- [OI Wiki, “双连通分量”](https://oi-wiki.org/graph/bcc/), page reports update 2026-08-17: edge- versus vertex-biconnectivity, bridge-deletion decomposition, lowlink vertex blocks, singleton convention, and the difference and tree-edge coverage formulation. Its sample code drops loops; this API keeps loop edge ownership.

Filed for the operations of 2026-12-22 (read then; statements only, no solution was copied):

- [Codeforces 555E](https://codeforces.me/contest/555/problem/E) (`95-Resources/14-Web Pages/080-codeforces_me_555e-case_of_computer_network.html`) and [CEOI 2017 One-Way Streets](https://www.luogu.com.cn/problem/P4652) (`95-Resources/14-Web Pages/080-luogu_p4652-ceoi2017_one_way_streets.html`): `reachabilityOrientation`.
- [Codeforces 732F](https://codeforces.me/contest/732/problem/F) (`95-Resources/14-Web Pages/080-codeforces_me_732f-tourist_reform.html`): `maxMinReachOrientation`.
- [POJ 1438](https://www.ptezoj.com/d/poj/p/P1438) (`95-Resources/14-Web Pages/080-ptezoj_poj_1438-one_way_traffic.html`): `mixedStrongOrientation`.

`kArcConnectedOrientation` comes from the omission sweep of 2026-11-28 (user decision). Its theorems, and the mixed-graph one, were read on 2026-12-22 in two filed books, whose title, URL and SHA-256 `99-sources.json` records; the original papers were not fetched:

- Schrijver, *Combinatorial Optimization* (`95-Resources/13-Papers/071-combinatorial_optimization-schrijver_2003.pdf`): Nash-Williams' orientation theorem and its `k`-arc-connected form (Theorem 61.6 and Corollary 61.6a, PDF pages 1106 and 1110); Lovász' splitting-off, as the lemma on `k`-edge-connectors with given degrees credited to him and Mader (Lemma 63.5α, page 1129); the minimum cut between the last two vertices of a maximum adjacency ("legal") order, which is the one around the last, after Nagamochi and Ibaraki (statement 15.9, page 282); strong orientation of mixed graphs, by Frank and by Boesch and Tindell (Theorem 61.4, page 1104).
- Nishizeki and Poljak 1994 (`95-Resources/13-Papers/026-k_connectivity_and_forest_decomposition-nishizeki_1994.pdf`): Nagamochi and Ibaraki's forests, whose first `j` keep `j`-edge-connectivity (Theorem 2.1, PDF page 4).

The capped ranks are argued under `kArcConnectedOrientation`, and the tests check them by cut enumeration.

These sources establish the static scope of `lowlink` and `strongOrientation`; streaming bridges are `BridgesStreaming`, and higher or dynamic connectivity belong to other rows (Limits and Handoffs).

Sources for `cut_components` (fetched 2026-10-07) are in [00-sources.md](00-sources.md#fetched-2026-10-07-gr03gr26-re-audit); rejected candidates are in [00-notes.md](00-notes.md#gr03gr26-re-audit-omissions).

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): BCC (biconnected components), 2-edge-connected components, bridges, articulation points, cut vertices (OI Wiki: 割点和桥); Library Checker `biconnected_components`, `two_edge_connected_components`; 双连通分量, 割边, 点双连通分量, 边双连通分量, 点双, 边双, 关节点, 双连通组件.

Search aliases (GR03, grab --find): streaming bridges, bridges in linear memory, two spanning forests certificate, even out-degree orientation, Even Outdegree Edges, local bridges, edges in no triangle, NetworkX `local_bridges`; 偶数出度定向, 局部桥.

Search aliases (GR03 follow-ups, grab --find): Case of Computer Network, One-Way Streets, orient edges to connect pairs, Tourist Reform, maximize minimum reachable vertices, One-way Traffic, mixed graph strong orientation, Boesch–Tindell, Robbins theorem, k-arc-connected orientation, Nash-Williams orientation, splitting-off, AGC035 B Even Degrees, CSES 2179; 无向图定向, 强连通定向, P8436, P8435, P3388.

## History

- 2026-09-27: original GR03, full suite (seed 20260927, 3,643 cases, 1,450,632 checks, 9 probes) and integration passed on g++ 16; stress not run.
- 2026-10-07: re-audit, added `LowlinkResult::cut_components`; 3 findings fixed (independent oracle for legacy `t_in`/`low`, lone closing braces, `lowlink_detail::graph` complexity line); full suite, stress and integration passed on g++ 16; independent review: all eight package findings confirmed fixed, its own brute-force checks of every addition passed under ASan/UBSan/`_GLIBCXX_DEBUG`.
- 2026-10-12: prune, removed `Tarjan`, `BridgeAlgo` and `lowlink_detail::graph` (cases moved to `lowlink` on `Graph::fromAdjacency` lists, five legacy probes replaced by `adjacency-endpoint`); full suite passed on g++ and g++-14, stress passed; independent review: no correctness defect, equivalence confirmed on its own 30,000 random forests and multigraphs.
- 2026-11-06: SUP22 /finish (user decision 2026-11-06, `03-cpp.md`, Headers): template parameters taking a library type default to it (`template<class G = Graph>`), so `grab` of a function brings that type; calls deduce as before. `01-run.py --filter 04-Graphs` quick, full and `CXX=g++-14` full and `02-integration.py` passed.
- 2026-11-07: SUP24 added the search aliases; no code or test change.
- 2026-11-07: SUP24 follow-up added Chinese names to the search aliases: OI Wiki's page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; full and stress inputs and checks unchanged; every library-wide run passed.
- 2026-11-15: GR03, added `BridgesStreaming`, `evenOutdegreeOrientation` and `localBridges` (user decision); independent review: 3 defects fixed (unbounded weighted search on a negative weight under `NDEBUG`, quadratic triangle scan on parallel bundles, out-of-bounds directed input under `NDEBUG`) and the `bridges()` bound corrected to O(n); full (seed 20261115) on g++ and g++-14, stress, extraction and integration passed after the fixes.
- 2026-11-16: GR03 /finish GR03: review fixes: `evenOutdegreeOrientation` reuses `dfsForest` from `002-traversal.hpp`; `localBridges` searches each vertex pair once (copies listed from the lower-degree end, a breadth-first search only for single edges, spans from the two least copy weights) and its bound names the searched pairs; a bare parallel bundle beside a path joined the tests. Full (seed 20261116) on g++ and g++-14, stress (seed 20261117), extraction and integration passed.
- 2026-11-27: GR03 limits recheck: the ownership boundaries moved to Contracts (Scope), the source comparisons into the contracts they qualify; review finding fixed: `BridgesStreaming::bridges` runs its own bridge-only lowlink, cutting the peak at the LOJ #2788 bounds from 33 MB to 9 MB; full (seed 20261127) on g++ and g++-14, stress (seed 42), extraction and integration passed.
- 2026-12-22: GR03 follow-ups: converted (comments, layout, `<<` and hooks); added `kArcConnectedOrientation` (omission sweep), `reachabilityOrientation`, `maxMinReachOrientation` and `mixedStrongOrientation` (completeness research), and seven Lite forms; independent review: no wrong answer, 14 findings fixed (missing assertions and unbounded or out-of-bounds calls outside the domain in the Lite forms, two time bounds, contract lines, a test skipped outside quick mode, dead code, source records)
- 2026-12-22: `/merge-pr 6`: the command limit raised from 720 s to 1500 s. The ASan-UBSan stress run (seed 1) hit 720 s in the gates at load 22; split into four parts it passed all 52,955 cases, 704 s in all at load 16 on the Core i9-11900H, spread evenly over the oracles. Checks unchanged.
- 2026-12-22: `/merge-pr 6` review (no wrong answer on valid input): `lowlinkLite` closes every root's component, so `maxMinReachOrientationLite` stays in bounds under `NDEBUG` on unmirrored lists whose arcs enter a finished root (`{{}, {0}}`, now in `unchecked()`); the theorems of `kArcConnectedOrientation` cited from filed books.
