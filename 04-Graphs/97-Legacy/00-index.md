# Local Legacy References

These files are excerpts of old code. They are kept unchanged for writing and auditing the headers of `04-Graphs`. An excerpt goes once the header it informs is verified. Read only the one you need, and only as a reference. They do not compile on their own, and nothing in the library uses them. The notebook and the headers that include a whole folder leave this folder out.

In the table, `Informs row 12` means that the code helps with writing the header whose name starts with `012`. It is not replaced yet.

Names, comments, indexing, dependencies, and known defects stand as they were. A comment that says TESTED is old and proves nothing today. The complete originals are in `../../OLD`. The [extraction map](../../00-Guidelines/Ledgers/monolith-map.json) records the exact lines and hashes of each excerpt.

| File | What It Holds | Replaced By | Known Problems |
|---|---|---|---|
| [01-floydwarshall.cpp](01-floydwarshall.cpp) | `floydWarshall` | Informs row 12 (`012-all_pairs_shortest_path.hpp`) | The undefined `sze(d)` prevents standalone compilation, and the free function lacks `inline` for header linkage. |
| [03-subtree_queries.cpp](03-subtree_queries.cpp) | `EulerTourTree`: stores a fixed tree in an array, so that every subtree is one range, and answers subtree queries with a segment tree. It is no dynamic Euler-tour tree | Informs row 14 (`014-tree_algorithms.hpp`) | The whole struct is commented out in the source. It uses the obsolete non-template `SegTree` whose constructor and methods do not match those of today's segment trees. Its historical TESTED comment is not current verification. |
