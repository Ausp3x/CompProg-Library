# Local Legacy References

These files are excerpts of old code. They are kept unchanged until their operations have moved into the headers of this folder. Read only the excerpt you need, and only as a reference. They do not compile on their own, and nothing in the library uses them. The aggregates and the notebook leave this folder out.

Names, comments, indexing, dependencies, and known defects stand as they were. A comment that says TESTED is old and proves nothing today. The complete originals are in `../../OLD`. The [extraction map](../../00-Guidelines/Ledgers/monolith-map.json) records the exact lines and hashes of each excerpt.

| File | What It Holds | Replaced By | Known Problems |
|---|---|---|---|
| [01-floydwarshall.cpp](01-floydwarshall.cpp) | `floydWarshall` | Informs row 12 (`012-all_pairs_shortest_path.hpp`) | The undefined `sze(d)` prevents standalone compilation, and the free function lacks `inline` for header linkage. |
| [03-subtree_queries.cpp](03-subtree_queries.cpp) | `EulerTourTree`: a static Euler subtree flattening with a range-query adapter, not a dynamic Euler-tour tree | Informs row 14 (`014-tree_algorithms.hpp`) | The whole struct is commented out in the source. It uses the obsolete non-template `SegTree` with an incompatible constructor and method interface. Its historical TESTED comment is not current verification. |
