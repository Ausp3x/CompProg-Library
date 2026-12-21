# 02 Data Structures — Sources

## Source Keys and Prior Audit (Condensed)

Status-cell keys are the library's (`00-Guidelines/09-sources.md`, Source Keys). Here OI is the OI Wiki data-structure section and KACTL its data-structures directory; ODS was read from the saved PDF (chapters 4/8/9/10/13) and KOO from Library/codes on 2026-09-27; the CNBLOGS, WIKI and BENDER02 URLs are in [Fetched 2026-11-08](#fetched-2026-11-08-omission-sweep).

The 2026-09-27 completeness audit ([2026-09-27-inventory-audit.md](../../00-Guidelines/History/2026-09-27-inventory-audit.md)) compared named families and public-operation catalogs, not source correctness; it introduced rows 28–60 as planned from LC, OI, MAS, NYA, EI, SUI, HIT, TKO, DYNAMIC, ODS, KOO and the saved KACTL/Stanford notebooks. The OI Wiki merge/split entry and the ei1333 Fibonacci-heap entry were recorded as source leads whose proofs remain implementation work. Machine-readable read-scope records are in [research-sources.json](../../00-Guidelines/Ledgers/research-sources.json) and the Library Checker family map in [library-checker-coverage.json](../../00-Guidelines/Ledgers/library-checker-coverage.json) (snapshot 2026-09-27; `associative_array` and `area_of_union_of_rectangles` added later). DS01/DS02 verification sources for rows 01–08 are listed in the Sources section of each per-header document ([001-dsu.md](001-dsu.md) … [008-monotone_stack.md](008-monotone_stack.md)).

## Fetched 2026-10-06

| Source | URL | Fetched | Used for |
|---|---|---|---|
| Library Checker `data_structure` problem directories (GitHub contents API; the judge front page is script-rendered and returned no list) | https://api.github.com/repos/yosupo06/library-checker-problems/contents/data_structure | 2026-10-06 | 47 problem ids; new since the 2026-09-27 ledger: `associative_array` (row 61), `area_of_union_of_rectangles` (Geometry 13). Mapped families confirmed for rows 02, 03, 05, 07, 10–19, 21, 22, 25, 26, 29, 30, 32, 33, 36, 42, 45, 47, 51–54, 59. |
| Library Checker `tree` problem directories | https://github.com/yosupo06/library-checker-problems/tree/master/tree | 2026-10-06 | `cartesian_tree`, `common_interval_decomposition_tree`, four `dynamic_tree_*` families (rows 27, 55, 37–39). |
| cp-algorithms index | https://cp-algorithms.com/ | 2026-10-06 | Data Structures articles: minimum stack/queue, sparse table, DSU, Fenwick, sqrt decomposition, segment tree, treap, sqrt tree, randomized heap, deleting in O(T(n) log n); Sequences RMQ/MEX. |
| cp-algorithms, Deleting from a data structure | https://cp-algorithms.com/data_structures/deleting_in_log_n.html | 2026-10-06 | Contract of `063-offline_deletion.hpp`: true-cost additions plus a rollback stack; amortized guarantees do not survive rollback. |
| AtCoder Library fenwicktree | https://github.com/atcoder/ac-library/blob/master/document_en/fenwicktree.md | 2026-10-06 | `add`, `sum`; supported value types. |
| AtCoder Library segtree | https://github.com/atcoder/ac-library/blob/master/document_en/segtree.md | 2026-10-06 | `set`, `get`, `prod`, `all_prod`, `max_right`, `min_left` (row 03 already mirrors these). |
| AtCoder Library lazysegtree | https://github.com/atcoder/ac-library/blob/master/document_en/lazysegtree.md | 2026-10-06 | `set`, `get`, `prod`, `all_prod`, point/range `apply`, `max_right`, `min_left`; `op/e/mapping/composition/id` contract for row 12. |
| KACTL data-structures directory | https://github.com/kth-competitive-programming/kactl/tree/main/content/data-structures | 2026-10-06 | FenwickTree, FenwickTree2d, HashMap, LazySegmentTree, LineContainer, MoQueries, OrderStatisticTree, RMQ, SegmentTree, SubMatrix, Treap, UnionFind, UnionFindRollback. |
| OI Wiki ds navigation | https://oi-wiki.org/ds/ | 2026-10-06 | 59 pages: stack/queue/list/hash table, DSU, binary/pairing/leftist heaps, block array/list, sqrt tree, monotone stack/queue, ST, BIT, segment tree merge/split, Li Chao, cat tree, beats and historic extrema, kinetic tournament, dividing tree, BST family (Treap, Splay, WBLT, scapegoat, Cartesian, SBT, AVL, RB, LLRB, AA, skiplist), persistent segtree/block array/BST/trie/heap, nested trees, KD tree, LCT, global balanced binary tree, ETT, top tree, split-decomposition tree, PQ tree, finger tree, Huffman. |
| maspypy library index | https://maspypy.github.io/library/ | 2026-10-06 | `ds/` tree: fenwicktree (01, dual, 2D, dense, range add), segtree (dual, dynamic, dynamic lazy, sparse, beats families, sortable, range assignment, rollback lazy, 2D), sparse_table (disjoint, on segtree, xor), splaytree/rbst/wbt families, unionfind (dual, dynamic, parallel, potentialized, rollback), wavelet_matrix (2D range), offline_query (add/remove, mo, mo_3d, rollback mo, rectangle sums, range xor basis, static monoid products, parallel binary search), piecewise_constant, rmq (range add range min/max/idx), binary_trie, fastset, decremental_fastset, hashmap, intervals, meldable_heap, removable_queue, sliding_window_aggregation, sortable_array, sqrt_tree, static_range_frequency/product, prefix_sum, cumsum_2d, rectangle_union, slide_split_sum, persistent/rollback arrays. |
| Nyaan library index | https://nyaannyaan.github.io/library/ | 2026-10-06 | data-structure, data-structure-2d, segment-tree, rbst trees: BIT variants, binary trie, dynamic BIT/bitset/union-find, erasable priority queue, hash map, line container (1D/2D), parallel/range/rollback/persistent union-find, persistent array/queue, radix heap, segment set, skew heap, SWAG queue/deque, sliding window minimum, slope trick, sparse table, sqrt decomposition, union-find enumerate, vEB, w-ary tree; 2D BIT/segtree/range tree/wavelet with Fenwick or segment-tree nodes, rectangle sums; dynamic/persistent/beats/Li Chao segment trees, range weighted add lazyseg, rbst sequence; treap, lazy reversible rbst. |
| ei1333 library index | https://ei1333.github.io/library/ | 2026-10-06 | structure/: bbst (RB, WB, splay, RBST, persistent variants), class monoid presets, convex-hull-trick (monotone, Li Chao, dynamic, persistent), dynamic-tree (LCT, lazy LCT, subtree LCT, top tree, lazy top tree, builders, diameter), heap (erasable, Fibonacci, leftist, partially retroactive PQ, persistent leftist, radix, skew), others (abstract BIT, compressed 2D BIT, decremental upper hull, deque/queue aggregation, disjoint sparse table, linear RMQ, ±1 RMQ, permutation tree, persistent array, priority sum, slope trick, sqrt decomposition, union rectangle), segment-tree (dual, lazy, persistent, range linear add range min, range tree, beats, fractional cascading), trie (binary, persistent binary), union-find (bipartite, partially persistent, persistent, undo, weighted), wavelet (succinct dictionary, wavelet matrix/tree, rectangle sums). |
| suisen library index | https://suisen-cp.github.io/cp-library-cpp/ | 2026-10-06 | datastructure/: ZDD, binary trie (plain, Patricia), bit vector, Cartesian tree, compressed wavelet matrix, CHT (monotone), deque/queue aggregation, double-ended PQ, dynamic sequences and maps, permutation tree, persistent array, priority queue, sliding window minimum, slope trick, sparse table, splay map/set; bbst (implicit treap families, persistent RB trees), fenwick_tree (compressed, prefix, 2D, 2D sparse, set, persistent, rectangle sums), heap (binary, interval), segment_tree (dual, commutative dual, persistent dual/lazy, compressed, Li Chao, sortable, sparse, 2D, beats), union_find (linked, merge history forest, persistent, undo, component sum, lazy, weighted), util (dynamic/static bitset, priority sum, range set). |
| hitonanode library index | https://hitonanode.github.io/cplib-cpp/ | 2026-10-06 | data_structure/: area of union of rectangles, binary trie, dynamic bitset, fast hash map, fast set, Fibonacci heap, kd tree, lazy RBST, link-cut tree, offline dynamic connectivity, persistent array/queue, radix heap (array), range kth smallest offline, rectangle sums, SWAG, static range inversion, static top tree, wavelet matrix; segmenttree/: ACL beats/lazy/segtree, BIT 1D/2D, merge sort tree, persistent segtree, range add range min, RMQ, range tree (BIT); sparse_table/: disjoint, RMQ, 2D. |
| tko919 library index | https://tko919.github.io/library/ | 2026-10-06 | DataStructure/: 2D BIT/segtree, monotone CHT, deque SWAG, disjoint sparse table, dual/dynamic/dynamic lazy/lazy/persistent lazy segtree, dynamic rectangle sum, fastset, hashmap, lazy kd tree, Li Chao, linked list, persistent array/RBST set/union-find, point set range frequency, range linear add range min, range LIS, range parallel UF, range union set, RBST set, rollback/weighted union-find, beats, slope trick, sortable segtree, static rectangle sums, SWAG, union rectangle, wavelet. |
| noshi91 library index | https://noshi91.github.io/Library/ | 2026-10-06 | data_structure/: banker's/physicist's/realtime persistent queues, bit vector, dual/lazy segment tree, erasable heap, Fenwick, incremental bridge connectivity, pairing heap, parametric heap, partially persistent union-find, partially retroactive queue, persistent skew-binary random-access list, persistent stack, potentialized union-find, queue/stack aggregation, radix heap, randomized queue, range mode query, ternary treap, union enumerate, w-ary tree set, wavelet matrix, xor linked list. |
| DYNAMIC README | https://github.com/xxsds/DYNAMIC | 2026-10-06 | Implemented: searchable partial sums with indels, succinct and gap-compressed dynamic bitvectors, dynamic sparse vector, dynamic string (wavelet tree), RLE string, dynamic BWT/FM-index. TODO: dynamic wavelet matrices, removals on RLE/BWT/FM, allocator, geometric structures. |

Not fetched on 2026-10-06: CSES problem set, Koosaga/ecnerwala/verngutz indexes, PyRival (its sorted-list design is already cited by `08-Python`), Open Data Structures PDF. The Library Checker front page and `judge.yosupo.jp/problem/*` pages render client-side and returned no statements.

## Fetched 2026-10-07 (DS01/DS02 Re-audit Sweep)

| Source | URL | Fetched | Used for |
|---|---|---|---|
| maspypy fenwicktree | https://raw.githubusercontent.com/maspypy/library/main/ds/fenwicktree/fenwicktree.hpp | 2026-10-07 | Fenwick `set`, `get_all` (`values`), `max_right`/`min_left` predicate descent. |
| Nyaan binary indexed tree | https://raw.githubusercontent.com/NyaanNyaan/library/master/data-structure/binary-indexed-tree.hpp | 2026-10-07 | Fenwick point `get` (`operator[]`) and strict `upper_bound`. |
| suisen fenwick tree | https://raw.githubusercontent.com/suisen-cp/cp-library-cpp/main/library/datastructure/fenwick_tree/fenwick_tree.hpp | 2026-10-07 | Fenwick point `get`. |
| maspypy segtree | https://raw.githubusercontent.com/maspypy/library/main/ds/segtree/segtree.hpp | 2026-10-07 | SegmentTree `get_all` (`values`) and point `multiply` (`apply`). |
| cp-algorithms, Disjoint Set Union | https://cp-algorithms.com/data_structures/disjoint_set_union.html | 2026-10-07 | DSU `make_set` (`makeSet`). |
| hitonanode 2D sparse table | https://hitonanode.github.io/cplib-cpp/ | 2026-10-07 | SparseTable2D catalog entry (idempotent rectangle query); implementation written from the contract, not copied. |
| Library Checker `ordered_set` statement | https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/data_structure/ordered_set/task.md | 2026-10-07 | Query types 4/5: largest key `<= x` (`OrderedMultiSet::prev`) and smallest `>= x` (`lowerBound`). |
| OI Wiki pb_ds tree | https://oi-wiki.org/lang/pb-ds/tree/ | 2026-10-07 | Mapped PBDS tree (`OrderedMap`); `join`/`split` considered. |
| Nyaan compress; maspypy index_compression | https://nyaannyaan.github.io/library/misc/compress.hpp ; https://maspypy.github.io/library/ds/index_compression.hpp | 2026-10-07 | CoordinateCompression `operator[]` / `idx_to_val` (`decode`). |
| OI Wiki prefix sums; OI Wiki sqrt decomposition; maspypy prefix_sum, point_set_range_sum_sqrt | https://oi-wiki.org/basic/prefix-sum/ ; https://oi-wiki.org/ds/decompose/ ; https://maspypy.github.io/library/ds/prefix_sum.hpp ; https://maspypy.github.io/library/ds/point_set_range_sum_sqrt.hpp | 2026-10-07 | Considered and not adopted; reasons in [00-notes.md](00-notes.md#ds01ds02-re-audit-omissions). |

## Fetched 2026-10-08 (DS04/DS05/DS06/DS47 Sweep)

Four `@researcher` sweeps for rows 11, 12, 13 and 24; the adopted operations are in those rows and the rejected ones in [00-notes.md](00-notes.md#ds04ds05ds06ds47-omissions).

| Source | URL | Fetched | Used for |
|---|---|---|---|
| maspypy fenwick family | https://maspypy.github.io/library/ds/fenwicktree/ (fenwicktree, fenwicktree_01, fenwicktree_2d, fenwicktree_2d_dense, fenwicktree_range_add, dual_fenwicktree_2d) | 2026-10-08 | Range-add linear build, bit-packed 0/1 set (`kth`, `next`, `prev`), dense 2D build, 2D dual (rejected). |
| suisen fenwick family | https://suisen-cp.github.io/cp-library-cpp/library/datastructure/fenwick_tree/ (fenwick_tree_prefix, compressed_fenwick_tree_prefix, persistent_fenwick_tree, rectangle_add_rectangle_sum, fenwick_tree_set, fenwick_tree_2d_sparse) | 2026-10-08 | Prefix monoid `apply`, set operation names, compressed 2D construction; persistent / rectangle-add / K-d prefix rejected. |
| Nyaan BIT pages | https://nyaannyaan.github.io/library/data-structure/binary-indexed-tree.hpp ; .../dynamic-binary-indexed-tree.hpp ; .../data-structure-2d/2d-binary-indexed-tree.hpp ; .../dynamic-binary-indexed-tree-2d.hpp | 2026-10-08 | 2D rectangle add (`imos`); dynamic hash-map BIT rejected. |
| ei1333 abstract BIT, compressed 2D BIT | https://ei1333.github.io/library/structure/others/abstract-binary-indexed-tree.hpp ; .../abstract-2d-binary-indexed-tree-compressed.hpp | 2026-10-08 | Commutative-monoid prefix contract. |
| OI Wiki Fenwick; cp-algorithms Fenwick; KACTL FenwickTree2d; ACL fenwicktree; hitonanode BIT; tko919 2dbit | https://oi-wiki.org/ds/fenwick/ ; https://cp-algorithms.com/data_structures/fenwick.html ; https://github.com/kth-competitive-programming/kactl/blob/main/content/data-structures/FenwickTree2d.h ; https://atcoder.github.io/ac-library/production/document_en/fenwicktree.html ; https://hitonanode.github.io/cplib-cpp/segmenttree/binary_indexed_tree.hpp ; https://tko919.github.io/library/DataStructure/2dbit.hpp | 2026-10-08 | Range add / range sum decomposition, 2D range add with four trees, offline point universe. |
| ACL lazysegtree; maspypy lazy/dual segtree and acted monoids | https://atcoder.github.io/ac-library/production/document_en/lazysegtree.html ; https://maspypy.github.io/library/ds/segtree/lazy_segtree.hpp ; https://maspypy.github.io/library/ds/segtree/dual_segtree.hpp ; https://raw.githubusercontent.com/maspypy/library/main/alg/acted_monoid/minmincnt_add.hpp | 2026-10-08 | Acted-monoid contract, `values`, dual `set`, min-with-count preset. |
| maspypy range_assignment, rollback, prefix_max, xor segtrees; powersums_assign | https://raw.githubusercontent.com/maspypy/library/main/ds/segtree/{range_assignment_segtree,rollback_lazy_segtree,prefix_max_segtree,xor_segtree}.hpp ; .../alg/acted_monoid/powersums_assign.hpp | 2026-10-08 | Rejected variants (notes). |
| Nyaan lazy utility; ei1333 range linear add; suisen sparse lazy; KACTL LazySegmentTree; OI Wiki seg; AtCoder practice2 L | https://nyaannyaan.github.io/library/segment-tree/lazy-segment-tree-utility.hpp ; https://ei1333.github.io/library/structure/segment-tree/range-linear-add-range-min-segment-tree.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/segment_tree/sparse_lazy_segment_tree.hpp ; https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/data-structures/LazySegmentTree.h ; https://oi-wiki.org/ds/seg/ ; https://atcoder.jp/contests/practice2/tasks/practice2_l | 2026-10-08 | Preset catalog; assign/chmin/flip presets rejected as user structs. |
| maspypy dynamic segtree family | https://maspypy.github.io/library/ds/segtree/dynamic_segtree.hpp ; .../dynamic_segtree_sparse.hpp ; .../dynamic_lazy_segtree.hpp ; .../dynamic_dual_segtree.hpp ; .../sortable_segtree.hpp | 2026-10-08 | Root-handle pool API, fill functor, signed bounds, persistence flag, `enumerate`; sparse variant and count split rejected. |
| OI Wiki segment tree merge/split; Nyaan, tko919, suisen dynamic trees | https://oi-wiki.org/ds/seg-merge-split/ ; https://nyaannyaan.github.io/library/segment-tree/dynamic-segment-tree.hpp ; https://tko919.github.io/library/DataStructure/dynamicsegtree.hpp ; https://tko919.github.io/library/DataStructure/dynamiclazysegtree.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/segment_tree/sparse_segment_tree.hpp | 2026-10-08 | Destructive meld bound, split by key, node recycling, `reserve`; range clear rejected. |
| suisen range_set, range_foldable_map; Nyaan segment-set; tko919 rangeunionset; maspypy intervals, piecewise_constant; OI Wiki ODT | https://suisen-cp.github.io/cp-library-cpp/library/datastructure/util/range_set.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/range_foldable_map.hpp ; https://nyaannyaan.github.io/library/data-structure/segment-set.hpp ; https://tko919.github.io/library/DataStructure/rangeunionset.hpp ; https://maspypy.github.io/library/ds/intervals.hpp ; https://maspypy.github.io/library/ds/piecewise_constant/piecewise_constant.hpp ; https://oi-wiki.org/misc/odt/ | 2026-10-08 | Interval set counts and `mex`/`next`, map `get`/callback assign/`merge`, ODT `split` and the random-data caveat; fast and splay variants rejected. |

## Fetched 2026-10-09 (DS49 Sweep)

Two `@researcher` sweeps for rows 61 and 64; the adopted operations are in those rows and the rejected ones in [00-notes.md](00-notes.md#ds49-omissions).

| Source | URL | Fetched | Used for |
|---|---|---|---|
| maspypy hashmap | https://raw.githubusercontent.com/maspypy/library/main/ds/hashmap.hpp | 2026-10-09 | `get` with default; load 1/2, no erase. |
| Nyaan hashmap family | https://raw.githubusercontent.com/NyaanNyaan/library/master/hashmap/hashmap-base.hpp ; .../hashmap/hashset.hpp ; .../hashmap/hashmap-unerasable.hpp ; .../data-structure/hash-map-variable-length.hpp | 2026-10-09 | Tombstone erase with shrink (not adopted), fixed-size option, `get`. |
| yosupo-library hash, hashmap, hashset | https://raw.githubusercontent.com/yosupo06/yosupo-library/main/src/yosupo/hash.hpp ; .../container/hashmap.hpp ; .../container/hashset.hpp | 2026-10-09 | HashSet `find`; seeded hasher over composite keys (covered by CustomHash). |
| hitonanode fast_hash_map, custom_hash | https://raw.githubusercontent.com/hitonanode/cplib-cpp/master/data_structure/fast_hash_map.hpp ; .../random/custom_hash.hpp | 2026-10-09 | Version-stamp O(1) `clear` for fixed tables. |
| KACTL HashMap; tko919 hashmap; OI Wiki hash | https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/data-structures/HashMap.h ; https://raw.githubusercontent.com/tko919/library/main/DataStructure/hashmap.hpp ; https://oi-wiki.org/ds/hash/ | 2026-10-09 | Baselines (`gp_hash_table`, fixed `operator[]`, textbook open addressing); none uses backward-shift deletion. |
| tatyam SortedMultiset; PyRival SortedList; sortedcontainers; OI Wiki block list | https://raw.githubusercontent.com/tatyam-prime/SortedSet/main/SortedMultiset.py ; https://raw.githubusercontent.com/cheran-senthil/PyRival/master/pyrival/data_structures/SortedList.py ; https://grantjenks.com/docs/sortedcontainers/sortedlist.html ; https://oi-wiki.org/ds/block-list/ | 2026-10-09 | `pop(k)` (`eraseKth`), `contains`, `clear`, range construction, reverse iteration; split/merge bucket policies (sortedcontainers load with split above 2x and merge below 1/2). |
| maspypy my_multiset | https://maspypy.github.io/library/ds/my_multiset.hpp | 2026-10-09 | Checked for the MAS tag: a dynamic segment tree over values, not a bucket list. |

## Fetched 2026-10-10 (DS07/DS08/DS26 Sweep)

Three `@researcher` sweeps for rows 14, 15/16 and 30; the adopted operations are in those rows and the rejected ones in [00-notes.md](00-notes.md#ds07ds08ds26-omissions). Codeforces blog 57319, CF 438D, Luogu P6242 and the Luogu article returned HTTP 403/523, `judge.yosupo.jp` pages rendered empty, and Ji's 2016 paper and LOJ 6029 were known only from search summaries; none of them is cited as read.

| Source | URL | Fetched | Used for |
|---|---|---|---|
| OI Wiki segment tree beats; smijake3 segment tree beats | https://oi-wiki.org/ds/seg-beats/ ; https://smijake3.hatenablog.com/entry/2019/04/28/021457 | 2026-10-10 | Chmin/chmax/add bounds with assignment, historic variants (row 14). |
| maspypy beats family | https://maspypy.github.io/library/ds/segtree/segtree_beats.hpp ; .../beats_kinetic.hpp ; .../beats_multiset_chmin.hpp ; .../beats_summinmax_chminchmax.hpp | 2026-10-10 | Generic beats contract (`fail` set by `mapping`), kinetic and callback variants (left out). |
| ei1333, Nyaan, suisen, hitonanode beats | https://ei1333.github.io/library/structure/segment-tree/segment-tree-beats.hpp ; .../beats-monoid.hpp ; https://nyaannyaan.github.io/library/segment-tree/segment-tree-beats.hpp ; .../segment-tree-beats-abstract.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/segment_tree/segment_tree_beats.hpp ; https://hitonanode.github.io/cplib-cpp/segmenttree/acl_beats.hpp ; .../trees/acl_range-bitwiseandor-range-max.hpp ; .../trees/acl_range-update-gcd-range-max-sum.hpp | 2026-10-10 | BeatsMonoid shape (`op, e, mapping, composition, id, fail`), the and/or preset idea, gcd variant (left out). |
| Historic segment tree notes and problems | https://mzhang2021.github.io/cp-blog/historic-segtree/ ; https://gist.github.com/tjkendev/ad154c067a02648f2c2d8194abe6022d ; https://uoj.ac/problem/164 ; https://uoj.ac/problem/169 ; https://yukicoder.me/problems/no/880 ; https://atcoder.jp/contests/abc256/tasks/abc256_h | 2026-10-10 | Historic max/min/sum definitions and the variants left out. |
| maspypy 2D trees and acted kd-tree | https://maspypy.github.io/library/ds/segtree/segtree_2d.hpp ; .../segtree_2d_dense.hpp ; .../dual_segtree_2d_dense.hpp ; https://maspypy.github.io/library/ds/fenwicktree/dual_fenwicktree_2d.hpp ; https://maspypy.github.io/library/ds/kdtree/kdtree_acted_monoid.hpp ; https://maspypy.github.io/library/test/2_library_checker/data_structure/dynamic_point_rectangle_affine_rectangle_sum.test.cpp | 2026-10-10 | Commutativity requirement, dense layout and `values`, registering points first for `LazyKdTree` (row 15). |
| Library Checker task statements | https://github.com/yosupo06/library-checker-problems/blob/master/data_structure/dynamic_point_set_rectangle_affine_rectangle_sum/task.md ; .../static_range_sum_with_upper_bound/task.md ; https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/data_structure/queue_operate_all_composite/task.md ; .../deque_operate_all_composite/task.md | 2026-10-10 | Query types, rectangle and fold conventions, empty-fold answer (rows 15, 16, 30). |
| suisen, Nyaan, OI Wiki 2D and merge sort trees | https://suisen-cp.github.io/cp-library-cpp/library/datastructure/segment_tree/segment_tree_2d_sparse.hpp ; https://nyaannyaan.github.io/library/data-structure-2d/2d-segment-tree.hpp ; .../abstract-range-tree.hpp ; .../dynamic-binary-indexed-tree-2d.hpp ; https://oi-wiki.org/ds/seg-in-seg/ ; https://oi-wiki.org/ds/balanced-in-seg/ ; https://oi-wiki.org/ds/seg-in-bit/ | 2026-10-10 | Sparse 2D layout, dynamic kth alternatives (rows 15, 16). |
| ei1333, hitonanode, tko919, cp-algorithms merge sort trees | https://ei1333.github.io/library/structure/segment-tree/segment-tree-fractional-cascading.hpp ; https://hitonanode.github.io/cplib-cpp/segmenttree/merge_sort_tree.hpp ; https://tko919.github.io/library/DataStructure/pointsetrangefreq.hpp ; https://cp-algorithms.com/data_structures/segment_tree.html | 2026-10-10 | Fractional cascading, count wrappers, per-value position sets (row 16). |
| SWAG implementations | https://noshi91.github.io/Library/data_structure/stack_aggregation.cpp ; https://noshi91.github.io/Library/data_structure/queue_aggregation.cpp ; https://ei1333.github.io/library/structure/others/deque-operate-aggregation.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/deque_aggregation.hpp ; .../queue_aggregation.hpp ; https://nyaannyaan.github.io/library/data-structure/slide-window-aggregation-deque.hpp ; https://tko919.github.io/library/DataStructure/dequeswag.hpp ; https://maspypy.github.io/library/ds/sliding_window_aggregation.hpp ; https://hitonanode.github.io/cplib-cpp/data_structure/sliding_window_aggregation.hpp ; https://cp-algorithms.com/data_structures/stack_queue_modification.html | 2026-10-10 | Operation names, half-split deque rebuild and its potential argument (row 30). |

Library Checker problem lists came from the local coverage ledger because `judge.yosupo.jp` renders client-side; Luogu P5494 returned HTTP 522.

## Fetched 2026-10-13 (DS09/DS10/DS48 Sweep)

Three `@researcher` sweeps for rows 17, 19 and 25; the adopted operations are in those rows and the rejected ones in [00-notes.md](00-notes.md#ds09ds10ds48-omissions). `judge.yosupo.jp` pages rendered empty and `oi-wiki.org/ds/wavelet/` returned 404; the library index pages were read only to their first 100,000–200,000 characters.

| Source | URL | Fetched | Used for |
|---|---|---|---|
| ei1333 wavelet family | https://ei1333.github.io/library/structure/wavelet/wavelet-matrix.hpp ; .../wavelet-tree.hpp ; .../wavelet-matrix-rectangle-sum.hpp ; .../wavelet-matrix-point-add-rectangle-sum.hpp | 2026-10-13 | Operation names (`rank`, `kth`, `range_freq`, `prev_value`/`next_value` strictness), weighted prefix sums per level, Fenwick nodes for point add (row 17). |
| maspypy wavelet family | https://maspypy.github.io/library/ds/wavelet_matrix/wavelet_matrix.hpp ; .../wavelet_matrix_2d_range.hpp ; .../wavelet_matrix_old.hpp ; https://maspypy.github.io/library/graph/ds/tree_wavelet_matrix.hpp | 2026-10-13 | `max_right` over values, multi-range descents, xor queries and tree-path wavelets (left out). |
| Nyaan, suisen, hitonanode, tko919, noshi91, kopricky wavelets | https://nyaannyaan.github.io/library/data-structure-2d/wavelet-matrix.hpp ; .../fenwick-tree-on-wavelet-matrix.hpp ; .../segment-tree-on-wavelet-matrix.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/wavelet_matrix.hpp ; .../compressed_wavelet_matrix.hpp ; https://hitonanode.github.io/cplib-cpp/data_structure/wavelet_matrix.hpp ; https://tko919.github.io/library/DataStructure/wavelet.hpp ; https://noshi91.github.io/Library/data_structure/wavelet_matrix.cpp ; https://kopricky.github.io/code/DataStructure_Advanced/wavelet_matrix.html | 2026-10-13 | Compressed alphabet, segment-tree nodes per level (`WaveletMatrixMonoid`), aliases (`quantile`, `rangefreq`, `range_min`). |
| MitI-7 wavelet operations table | https://miti-7.hatenablog.com/entry/2018/04/28/152259 | 2026-10-13 | `topK`, `rangeList`, `rangeMinK`, `intersect` (left out). |
| Library Checker statements | https://github.com/yosupo06/library-checker-problems/blob/master/data_structure/static_range_sum_with_upper_bound/task.md ; https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/data_structure/ordered_set/task.md ; .../range_reverse_range_sum/task.md ; .../dynamic_sequence_range_affine_range_sum/task.md ; https://github.com/yosupo06/library-checker-problems/blob/master/data_structure/double_ended_priority_queue/task.md | 2026-10-13 | Query shapes for `sumLess`, key-treap bounds, implicit-treap reversal and actions, interval-heap initial array. |
| Treap references | https://cp-algorithms.com/data_structures/treap.html ; https://github.com/kth-competitive-programming/kactl/blob/main/content/data-structures/Treap.h ; https://oi-wiki.org/ds/treap/ ; https://nyaannyaan.github.io/library/rbst/treap.hpp ; https://nyaannyaan.github.io/library/rbst/lazy-reversible-rbst.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/bbst/reversible_implicit_treap_lazy_segtree.hpp ; .../reversible_implicit_treap_segtree.hpp ; https://maspypy.github.io/library/ds/randomized_bst/rbst_acted_monoid.hpp | 2026-10-13 | Linear build, `unite` bound, upper bounds, `values`, `maxRight`/`minLeft`, reversal through a toggle hook (row 19). |
| Heap references | https://oi-wiki.org/ds/heap/ ; https://oi-wiki.org/ds/binary-heap/ ; https://oi-wiki.org/ds/leftist-tree/ ; https://oi-wiki.org/ds/pairing-heap/ ; https://cp-algorithms.com/data_structures/randomized_heap.html ; https://nyaannyaan.github.io/library/data-structure/skew-heap.hpp ; https://maspypy.github.io/library/ds/meldable_heap.hpp ; https://maspypy.github.io/library/ds/removable_queue.hpp ; https://maspypy.github.io/library/ds/slide_split_sum.hpp ; https://ei1333.github.io/library/structure/heap/skew-heap.hpp ; .../leftist-heap.hpp ; .../fibonacchi-heap.hpp ; .../erasable-heap.hpp ; https://ei1333.github.io/library/structure/others/priority-sum-structure.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/util/priority_sum.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/heap/interval_heap.hpp ; .../heap/binary_heap.hpp ; .../double_ended_priority_queue.hpp ; https://hitonanode.github.io/cplib-cpp/data_structure/fibonacci_heap.hpp ; https://noshi91.github.io/Library/data_structure/pairing_heap.cpp | 2026-10-13 | Heapify, lazy add on meldable heaps, handle erase, randomized heap, `PrioritySum` boundary and both directions (row 25). |

## Fetched 2026-10-14 (DS13/DS29 Sweep)

Four `@researcher` sweeps for rows 26, 27, 28 and 33; the adopted operations are in those rows and the rejected ones in [00-notes.md](00-notes.md#ds13ds29-omissions). `judge.yosupo.jp` pages render client-side, so Library Checker statements were read from the GitHub repository; `cp-algorithms.com/data_structures/disjoint_sparse_table.html` returned 404 and three Codeforces blogs returned 403; library index pages were read only to their first 100,000–300,000 characters.

| Source | URL | Fetched | Used for |
|---|---|---|---|
| Library Checker statements and categories | https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/data_structure/set_xor_min/task.md ; https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/tree/cartesian_tree/task.md ; .../data_structure/point_add_rectangle_sum/task.md ; .../rectangle_add_point_get/task.md ; .../static_rectangle_add_rectangle_sum/task.md ; .../rectangle_sum/task.md ; https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/categories.toml | 2026-10-14 | Erase of absent keys, Cartesian tree root convention, half-open rectangles and time order; no time-ordered rectangle-add rectangle-sum problem (rows 26, 27, 33). |
| Binary tries | https://raw.githubusercontent.com/maspypy/library/main/ds/binary_trie.hpp ; https://raw.githubusercontent.com/ei1333/library/master/structure/trie/binary-trie.hpp ; .../persistent-binary-trie.hpp ; https://nyaannyaan.github.io/library/data-structure/binary-trie.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/binary_trie.hpp ; .../range_query/static_range_xored_mex_query.hpp ; https://hitonanode.github.io/cplib-cpp/data_structure/binary_trie.hpp ; https://oi-wiki.org/string/trie/ ; https://oi-wiki.org/ds/persistent-trie/ ; https://github.com/mochow13/competitive-programming-library/blob/master/Data%20Structures/Persistent%20Trie.cpp ; https://yukicoder.me/problems/no/2977 | 2026-10-14 | Global xor, counted erase, per-version queries, range queries by version difference, meld and LSB-first variants (row 26). |
| Cartesian trees and RMQ reductions | https://suisen-cp.github.io/cp-library-cpp/library/datastructure/cartesian_tree.hpp ; https://maspypy.github.io/library/seq/cartesian_tree.hpp ; https://nyaannyaan.github.io/library/tree/cartesian-tree.hpp ; https://ei1333.github.io/library/graph/others/cartesian-tree.hpp ; https://hitonanode.github.io/cplib-cpp/tree/cartesian_tree.hpp ; https://oi-wiki.org/ds/cartesian-tree/ ; https://cp-algorithms.com/graph/rmq_linear.html ; https://cp-algorithms.com/graph/lca_farachcoltonbender.html | 2026-10-14 | Subtree ranges, tie rules, RMQ to LCA to ±1 RMQ (row 27). |
| Disjoint sparse tables and static products | https://raw.githubusercontent.com/maspypy/library/main/ds/sparse_table/disjoint_sparse_table.hpp ; .../ds/static_range_product.hpp ; .../ds/offline_query/static_monoid_products.hpp ; .../ds/sparse_table/xor_disjoint_sparse_table.hpp ; .../ds/sparse_table/sparse_table_on_segtree.hpp ; https://ei1333.github.io/library/structure/others/disjoint-sparse-table.hpp ; https://hitonanode.github.io/cplib-cpp/sparse_table/disjoint_sparse_table.hpp ; https://tko919.github.io/library/DataStructure/disjointsparsetable.hpp ; https://sotanishy.github.io/cp-library-cpp/data-structure/disjoint_sparse_table.hpp.html ; https://oi-wiki.org/ds/cat-tree/ ; https://cp-algorithms.com/data_structures/sqrt-tree.html ; https://arxiv.org/abs/2406.06321 (abstract) | 2026-10-14 | Empty-range conventions, offline dyadic bucketing, blocked products, Alon–Schieber tradeoff (row 28). |
| Offline rectangle engines | https://raw.githubusercontent.com/maspypy/library/main/ds/offline_query/point_add_rectangle_sum.hpp ; .../rectangle_add_point_sum.hpp ; .../rectangle_add_rectangle_sum.hpp ; .../coefficient_query_2d.hpp ; .../ds/fenwicktree/dual_fenwicktree_2d.hpp ; https://raw.githubusercontent.com/ei1333/library/master/other/static-point-add-rectangle-sum.hpp ; .../dynamic-point-add-rectangle-sum.hpp ; .../dynamic-rectangle-add-point-get.hpp ; https://raw.githubusercontent.com/hitonanode/cplib-cpp/master/data_structure/rectangle_sum.hpp ; .../rectangle_add_rectangle_sum.hpp ; https://raw.githubusercontent.com/NyaanNyaan/library/master/data-structure-2d/rectangle-add-rectangle-sum.hpp ; .../dynamic-binary-indexed-tree-2d.hpp ; https://raw.githubusercontent.com/suisen-cp/cp-library-cpp/main/library/datastructure/fenwick_tree/static_rectangle_add_rectangle_sum.hpp ; .../offline_rectangle_add_point_get.hpp ; .../rectangle_add_rectangle_sum.hpp ; .../compressed_fenwick_tree.hpp ; https://raw.githubusercontent.com/tko919/library/main/DataStructure/dynamicrectsum.hpp ; https://oi-wiki.org/misc/cdq-divide/ ; https://oi-wiki.org/geometry/scanning/ ; https://oi-wiki.org/ds/bit-in-block-array/ | 2026-10-14 | Static sweeps, four-coefficient decomposition, CDQ over time, online registered variants (row 33). |

## Fetched 2026-10-17 (DS30/DS31/DS03/DS51 Sweep)

Five `@researcher` sweeps for rows 09, 10, 34, 35 and 63; the adopted operations are in those rows and the rejected ones in [00-notes.md](00-notes.md#ds30ds31ds03ds51-omissions). `judge.yosupo.jp` pages render client-side, so the persistent_unionfind statement was read from the GitHub repository; Codeforces blogs 83467, 111117 and 154645 returned 403 (all three were read from the user's copies on 2026-11-22, [Source Check](#fetched-2026-11-22-source-check)), Luogu returned 523, and library index pages were read only to their first 100,000–300,000 characters.

| Source | URL | Fetched | Used for |
|---|---|---|---|
| Sqrt trees | https://cp-algorithms.com/data_structures/sqrt-tree.html ; https://oi-wiki.org/ds/sqrt-tree/ ; https://maspypy.github.io/library/ds/sqrt_tree.hpp ; https://sotanishy.github.io/cp-library-cpp/data-structure/sqrt_tree.hpp ; https://info.atcoder.jp/entry/algorithm_lectures/sqrt_tree ; https://oi-wiki.org/ds/cat-tree/ | 2026-10-17 | Layers, the index over layer-0 blocks for O(sqrt(n)) point updates, the highest-differing-bit layer choice, identity conventions, range assignment (left out), three fixed layers with a short direct scan (row 34). |
| Persistent arrays | https://nyaannyaan.github.io/library/data-structure/persistent-array.hpp ; https://ei1333.github.io/library/structure/others/persistent-array.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/persistent_array.hpp ; https://hitonanode.github.io/cplib-cpp/data_structure/persistent_array.hpp ; https://tko919.github.io/library/DataStructure/persistentarray.hpp ; https://maspypy.github.io/library/ds/dynamic_array.hpp | 2026-10-17 | 2^B-ary path copying, arity defaults (B = 3 or 4), shared fill construction, `dump`, in-place set (left out) (row 35). |
| Rollback DSU | https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/data-structures/UnionFindRollback.h ; https://ei1333.github.io/library/structure/union-find/union-find-undo.hpp ; https://nyaannyaan.github.io/library/data-structure/rollback-union-find.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/union_find/undo_union_find.hpp ; .../undo_union_find_component_sum.hpp ; https://maspypy.github.io/library/ds/unionfind/rollback_unionfind.hpp ; https://hitonanode.github.io/cplib-cpp/unionfind/undo_unionfind.hpp ; .../undo_monoid_unionfind.hpp ; https://tko919.github.io/library/DataStructure/rollbackunionfind.hpp ; https://cp-algorithms.com/data_structures/deleting_in_log_n.html | 2026-10-17 | Time tokens, recording redundant unions, `groups`, undoable component weights (`set_weight`), commutative component sums (row 09). |
| Persistent DSU | https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/data_structure/persistent_unionfind/task.md ; https://ei1333.github.io/library/structure/union-find/partially-persistent-union-find.hpp ; .../persistent-union-find.hpp ; https://noshi91.github.io/Library/data_structure/partially_persistent_union_find.cpp ; https://hitonanode.github.io/cplib-cpp/unionfind/partially_persistent_uf.hpp ; .../fully_persistent_uf.hpp ; https://nyaannyaan.github.io/library/data-structure/persistent-union-find.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/union_find/persistent_union_find.hpp ; https://tko919.github.io/library/DataStructure/persistentunionfind.hpp ; https://maspypy.github.io/library/test/2_library_checker/data_structure/persistent_unionfind.test.cpp ; https://oi-wiki.org/ds/persistent-seg/ | 2026-10-17 | Implicit versus explicit time, per-root size histories, version handles, `groups` (left out), union by rank on a persistent segment tree (row 10). |
| Offline deletion | https://cp-algorithms.com/data_structures/deleting_in_log_n.html ; https://oi-wiki.org/topic/segment-tree-offline/ ; https://hitonanode.github.io/cplib-cpp/data_structure/offline_dynamic_connectivity.hpp ; https://maspypy.github.io/library/ds/offline_query/add_remove_query.hpp ; https://nyaannyaan.github.io/library/graph/offline-dynamic-connectivity.hpp ; https://ei1333.github.io/library/other/offline-dynamic-connectivity.hpp ; https://github.com/ShahjalalShohag/code-library/blob/main/Data%20Structures/Queue%20Undo%20Trick.cpp | 2026-10-17 | Segment tree over time with observations, insert/erase pairing into intervals, the queue-undo implementation (row 63). |

## Fetched 2026-10-17 (DS04/DS05/DS06/DS47 Monoid Sweeps)

Both sweeps were run by `@researcher`, which fetched every listed page itself on 2026-10-17; pages that failed are named.

| Source | URL | Fetched | Used for |
|---|---|---|---|
| maspypy `alg/monoid`, `alg/acted_monoid`, `alg/acted_set`, `alg/monoid_pow.hpp` | https://github.com/maspypy/library/tree/main/alg (raw `add_chmin_chmax`, `max2`, `bitwise_function`, `assign`, `add_divide`, `monoid_reverse`, `summax`, `max_max`, `cntsum_affine`, `powersums_assign`, `from_monoid`) | 2026-10-17 | `AddChminChmax`, `Max2`, `BitwiseComposite`, `MonoidAction`, `Opposite`; `Assign`, `AddDivide`, `Dummy`, dihedral and `monoid_pow` rejected (notes). |
| ei1333 `structure/class` and segment trees | https://github.com/ei1333/library/tree/master/structure (raw `class/monoid.hpp`, `acted-monoid.hpp`, `act.hpp`, `range-chmin-chmax-add-range-sum.hpp`, `point-set-range-composite.hpp`) | 2026-10-17 | `Monoid`/`ActedMonoid` adapters (ei1333 orders `mapping(x, f)`), `MonoidAction` covers `Act`; `Range<Action>Range<Fold>` naming. |
| hitonanode `segmenttree/trees` | https://github.com/hitonanode/cplib-cpp/tree/master/segmenttree (raw `acl_range-add-chmax-range-min.hpp`, `acl_range-update-range-sum-min.hpp`, `acl_range-bitwiseandor-range-max.hpp`) | 2026-10-17 | Clamp preset; naming with each action spelled (`RangeAndOrXorRangeAndOrXor`); beats variants left to row 14. |
| suisen `algebra/monoid`, `util/default_operator.hpp`; Nyaan `segment-tree/` | https://github.com/suisen-cp/cp-library-cpp/tree/main/library/algebra ; https://github.com/NyaanNyaan/library/tree/master/segment-tree | 2026-10-17 | `affine_clamp`; Nyaan update/sum presets and weighted range add (covered by `leaf` weights). |
| ACL lazysegtree and segtree documents; KACTL `LazySegmentTree.h`, `SegmentTree.h` | https://atcoder.github.io/ac-library/production/document_en/lazysegtree.html ; https://github.com/kth-competitive-programming/kactl/tree/main/content/data-structures | 2026-10-17 | Flip/inversion example (`RangeFlipRangeInversion`), add/assign/max node. |
| AtCoder problems | https://atcoder.jp/contests/abc343/tasks/abc343_f ; abc261_e ; abc322_f ; abc357_f ; abc223_f ; abc285_f ; abc360_f ; abc430_g ; abc441_g ; https://atcoder.jp/contests/practice2/tasks | 2026-10-17 | `Max2` (343F), `BitwiseComposite` (261E), `RangeAssignFlip<LongestRun>` (322F), `RangeLinearRangeSum` (357F), `BracketBalance` (223F), `ArrayMonoid` (285F), max index and count under add (360F, 430G; 430G read without its editorial). |
| Codeforces and Luogu problems | https://www.luogu.com.cn/problem/CF718C ; CF380C ; CF145E ; CF1114F ; CF1149C ; CF446C ; P2572 ; P2894 ; P7453 ; P6327 ; P4247 ; https://drken1215.hatenablog.com/entry/2025/01/06/121520 (CF 2057D) | 2026-10-17 | Matrix-action sums (718C, P7453, P6327), assign/flip runs (P2572), brackets (380C), `MaxGain` (2057D); one-off problems rejected (notes). codeforces.com pages returned 403; Luogu CF266E, CF1093G, CF2057D and P2486 returned 523 (all four were read from the user's copies on 2026-11-22, [Source Check](#fetched-2026-11-22-source-check)). |
| Codeforces EDU segment-tree problem list; Qiita and drken segment-tree surveys; CSES; Library Checker `data_structure` | https://chuka231.blogspot.com/2021/09/itmo-academy-pilot-course-segment-tree.html ; https://qiita.com/kikutannnb/items/81e48d44282316002d52 ; https://drken1215.hatenablog.com/archive/category/セグメント木 (first 100k characters) ; https://cses.fi/problemset/ ; https://github.com/yosupo06/library-checker-problems/tree/master/data_structure | 2026-10-17 | Weighted-sum and painter patterns (EDU names only; the course pages returned 403, and the user's copies read on 2026-11-22 show the patterns only in comments, [Source Check](#fetched-2026-11-22-source-check)); confirmation that Library Checker data-structure problems are covered or owned elsewhere. |

## Fetched 2026-10-18 (Seeded Folds, Rows 03 and 12)

`@researcher` fetched every listed page itself on 2026-10-18; it read the Nyaan library index only to its first 100k characters.

| Source | URL | Fetched | Used for |
|---|---|---|---|
| ecnerwala cp-book `src/ds/seg_tree.hpp` | https://raw.githubusercontent.com/ecnerwala/cp-book/master/src/ds/seg_tree.hpp | 2026-10-18 | `for_each_l_to_r`/`for_each_r_to_l`: canonical-node iteration in range order, the only library form of `fold`/`foldRight` found |
| ACL, maspypy, Nyaan (header and library index), ei1333, suisen, hitonanode, KACTL, yosupo06, tko919 and noshi91 segment trees | https://raw.githubusercontent.com/atcoder/ac-library/master/atcoder/segtree.hpp ; https://raw.githubusercontent.com/maspypy/library/main/ds/segtree/segtree.hpp ; https://raw.githubusercontent.com/NyaanNyaan/library/master/segment-tree/segment-tree.hpp ; https://nyaannyaan.github.io/library/ ; https://raw.githubusercontent.com/ei1333/library/master/structure/segment-tree/segment-tree.hpp ; https://raw.githubusercontent.com/suisen-cp/cp-library-cpp/main/library/datastructure/segment_tree/segment_tree.hpp ; https://raw.githubusercontent.com/hitonanode/cplib-cpp/master/segmenttree/point-update-range-get_nonrecursive.hpp ; https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/data-structures/SegmentTree.h ; https://raw.githubusercontent.com/yosupo06/Algorithm/master/src/datastructure/segtree.hpp ; https://raw.githubusercontent.com/tko919/library/main/DataStructure/segtree.hpp ; https://noshi91.github.io/Library/data_structure/segment_tree.cpp | 2026-10-18 | No act-fold or right-to-left form; hitonanode's `get(l, r, query)` maps nodes and merges, not a sequential action |
| Library Checker Point Set Range Composite | https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/data_structure/point_set_range_composite/task.md | 2026-10-18 | `f_{r-1}(...f_l(x))`, the `fold` semantics; test target |
| betrue12, 「セグメント木に行列を乗せる」とはどういうことか | https://betrue12.hateblo.jp/entry/2020/03/30/220421 | 2026-10-18 | Matrix segment trees: `O(K^3 log n)` queries, product applied to `dp[L]`, multiplication order |
| OI Wiki 动态 DP; Onaka and Midorikawa, セグメント木と代数構造の理論 (pp. 1–4, 24–26) | https://oi-wiki.org/dp/dynamic/ ; https://elliptic-shiho.github.io/segtree/segtree.pdf | 2026-10-18 | Range matrix products only; no action on an outside value |

## Fetched 2026-10-23 (DS25/DS32/DS52 Sweep)

Three `@researcher` sweeps for rows 29, 36 and 65; the adopted operations are in those rows and the rejected ones in [00-notes.md](00-notes.md#ds25ds32ds52-omissions). `judge.yosupo.jp` rendered only its title (the `unionfind_with_potential`, `unionfind_with_potential_non_commutative_group` and `predecessor_problem` statements were not read; GitHub `task.md` paths for the first two returned 404), and library index pages were read only to their first 100,000–200,000 characters.

| Source | URL | Fetched | Used for |
|---|---|---|---|
| Potential DSU | https://maspypy.github.io/library/ds/unionfind/potentialized_unionfind.hpp ; .../rollback_potentialized_unionfind.hpp ; https://ei1333.github.io/library/structure/union-find/weighted-union-find.hpp ; .../bipartite-graph.hpp ; https://nyaannyaan.github.io/library/data-structure/union-find-with-potential.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/union_find/weighted_union_find.hpp ; https://hitonanode.github.io/cplib-cpp/unionfind/potentialized_unionfind.hpp ; https://tko919.github.io/library/DataStructure/weightedunionfind.hpp ; https://noshi91.github.io/Library/data_structure/potentialized_union_find.cpp ; https://cp-algorithms.com/data_structures/disjoint_set_union.html ; https://oi-wiki.org/ds/dsu/ ; https://github.com/yosupo06/library-checker-problems/issues/1194 | 2026-10-23 | Group potentials and their orientation, `size`, `count`, `groups`, rollback by time token, 2n-node parity DSU and bipartiteness (row 29). |
| Fast set | https://maspypy.github.io/library/ds/fastset.hpp ; https://maspypy.github.io/library/ds/decremental_fastset.hpp ; https://hitonanode.github.io/cplib-cpp/data_structure/fast_set.hpp ; https://tko919.github.io/library/DataStructure/fastset.hpp ; https://nyaannyaan.github.io/library/data-structure/w-ary-tree.hpp ; https://noshi91.github.io/Library/data_structure/w_ary_tree_set.cpp ; https://cp-algorithms.com/data_structures/disjoint_set_union.html | 2026-10-23 | 64-ary levels, linear build from a predicate, `next`/`prev` sentinels, enumeration with erasure, word-level decremental set over a DSU of empty words (row 36). |
| DSU extensions | https://nyaannyaan.github.io/library/data-structure/union-find-enumerate.hpp ; .../dynamic-union-find.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/union_find/linked_union_find.hpp ; .../union_find_component_sum.hpp ; .../union_find_lazy.hpp ; .../merge_history_forest.hpp ; https://noshi91.github.io/Library/data_structure/union_enumerate.cpp ; https://maspypy.github.io/library/ds/unionfind/dual_unionfind.hpp ; https://maspypy.github.io/library/graph/tree_of_unionfind.hpp ; https://hitonanode.github.io/cplib-cpp/unionfind/grid_unionfind.hpp ; https://oi-wiki.org/ds/dsu/ | 2026-10-23 | Cycle-swap member lists, component sums, hash-keyed vertices with `isSameSet`/`size`, component actions with point reads, the merge-history forest and its time queries, deletable and grid DSUs (left out) (row 65). |

## Fetched 2026-10-27 (DS23 Sweep)

One `@researcher` sweep for row 18; the adopted operations are in that row and the rejected ones in [00-notes.md](00-notes.md#ds23-omissions). `judge.yosupo.jp` rendered only its title, so problem metadata came from the v3 API; the `persistent_range_affine_range_sum` statement has template placeholders for its limits. The ei1333, Nyaan, suisen and hitonanode index pages were read to their first 100,000 characters.

| Source | URL | Fetched | Used for |
|---|---|---|---|
| Persistent segment trees | https://suisen-cp.github.io/cp-library-cpp/library/datastructure/segment_tree/persistent_segment_tree.hpp ; .../persistent_lazy_segment_tree.hpp ; .../persistent_dual_segment_tree.hpp ; .../persistent_commutative_dual_segment_tree.hpp ; https://maspypy.github.io/library/ds/segtree/dynamic_segtree.hpp ; .../dynamic_lazy_segtree.hpp ; https://ei1333.github.io/library/structure/segment-tree/persistent-segment-tree.hpp ; https://nyaannyaan.github.io/library/segment-tree/persistent-segment-tree.hpp ; https://hitonanode.github.io/cplib-cpp/segmenttree/persistent_segtree.hpp ; https://tko919.github.io/library/DataStructure/persistentlazysegtree.hpp | 2026-10-27 | Operation catalog (set, get, prod, range apply, `copy_interval`, dump), pool `reserve`/node counts, the commutative tag-in-place dual tree (row 18). |
| OI Wiki persistent and lazy segment trees | https://oi-wiki.org/ds/persistent-seg/ ; https://oi-wiki.org/ds/seg/ | 2026-10-27 | Prefix versions for range k-th, tag permanence (标记永久化) for commutative tags. |
| cp-algorithms segment tree (persistent section) | https://cp-algorithms.com/data_structures/segment_tree.html | 2026-10-27 | Point update and range k-th only; nothing new. |
| Library Checker | https://v3.api.judge.yosupo.jp/problems ; https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/data_structure/persistent_range_affine_range_sum/task.md | 2026-10-27 | `range_kth_smallest`, `static_range_count_distinct`, `persistent_range_affine_range_sum` (affine apply, copy a range between versions, sum). |

## Fetched 2026-10-28 (DS11 Sweep)

Two `@researcher` sweeps for rows 21 and 22; the adopted operations are in those rows and the rejected ones in [00-notes.md](00-notes.md#ds11ds27ds28ds50-omissions). `judge.yosupo.jp` gave metadata only (no `line_add_get_min` statement); Codeforces blog 51684 returned 403 (read from the user's copy on 2026-11-22, [Source Check](#fetched-2026-11-22-source-check)); the ei1333 `convex-hull-trick.hpp` page returned 404; the Nyaan, maspypy and ei1333 index pages were read to their first 100,000 characters; the yukicoder library was not fetched.

| Source | URL | Fetched | Used for |
|---|---|---|---|
| Li Chao trees | https://oi-wiki.org/ds/li-chao-tree/ ; https://cp-algorithms.com/geometry/convex_hull_trick.html ; https://nyaannyaan.github.io/library/segment-tree/li-chao-tree-abstruct.hpp ; https://maspypy.github.io/library/convex/dynamic_lichao.hpp ; .../extended_lichao_1.hpp ; .../extended_lichao_2.hpp ; https://ei1333.github.io/library/structure/convex-hull-trick/li-chao-tree.hpp ; .../dynamic-li-chao-tree.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/segment_tree/li_chao_segment_tree.hpp ; https://tko919.github.io/library/DataStructure/lichaotree.hpp ; https://hitonanode.github.io/cplib-cpp/convex_hull_trick/li_chao_tree.hpp | 2026-10-28 | Li Chao merge (OI Wiki; CF 932F, read on 2026-11-22, [Source Check](#fetched-2026-11-22-source-check)), generic single-crossing function families (Nyaan, maspypy `FUNC`, cp-algorithms), persistence flag, segment conventions; lazy-tag extended trees and range-x queries left out (row 21). |
| Convex hull trick | https://github.com/kth-competitive-programming/kactl/blob/main/content/data-structures/LineContainer.h ; https://ei1333.github.io/library/structure/convex-hull-trick/convex-hull-trick-add-monotone.hpp ; https://maspypy.github.io/library/convex/cht.hpp ; .../cht_monotone.hpp ; .../cht_monotone_F.hpp ; .../line_min_function.hpp ; https://nyaannyaan.github.io/library/data-structure/line-container.hpp ; .../line-container-2d.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/convex_hull_trick.hpp ; .../monotonic_convex_hull_trick.hpp ; https://hitonanode.github.io/cplib-cpp/convex_hull_trick/convex_hull_trick.hpp ; .../add-get-monotone_cht.hpp ; https://oi-wiki.org/dp/opt/slope/ | 2026-10-28 | Lines at either end of a deque, monotone queries in both directions, KACTL floor-division intersections, 128-bit products; rollback CHT, floats and 2D line containers left out (row 22). |
| Library Checker | https://v3.api.judge.yosupo.jp/problems ; https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/data_structure/line_add_get_min/task.md ; .../info.toml ; .../segment_add_get_min/task.md ; .../info.toml | 2026-10-28 | `line_add_get_min`, `segment_add_get_min`: N, Q <= 2 * 10^5, slopes, query points and segment ends at most 10^9 in absolute value, intercepts at most 10^18, segments `[l, r)` (statements fetched at `/finish`). |

## Fetched 2026-11-02 (DS27 Sweep)

One `@researcher` sweep for row 31; the adopted operations are in that row and the rejected ones in [00-notes.md](00-notes.md#ds11ds27ds28ds50-omissions). maspypy has no radix heap (raw path 404); cp-algorithms and KACTL have none (site search); at `/finish` the suisen (https://suisen-cp.github.io/cp-library-cpp/, heap folder: binary and interval heaps only), tko919 (https://tko919.github.io/library/) and ACL (https://atcoder.github.io/ac-library/production/document_en/index.html) indexes showed none either.

| Source | URL | Fetched | Used for |
|---|---|---|---|
| Radix heaps | https://raw.githubusercontent.com/NyaanNyaan/library/master/data-structure/radix-heap.hpp ; https://raw.githubusercontent.com/hitonanode/cplib-cpp/master/data_structure/radix_heap.hpp ; .../radix_heap_array.hpp ; https://raw.githubusercontent.com/iwiwi/radix-heap/master/radix_heap.h ; https://raw.githubusercontent.com/ei1333/library/master/structure/heap/radix-heap.hpp ; https://raw.githubusercontent.com/noshi91/Library/master/data_structure/radix_heap.cpp ; https://docs.rs/radix-heap/latest/radix_heap/struct.RadixHeapMap.html ; https://scrapbox.io/data-structures/Radix%20Heap | 2026-11-02 | `bit_width(key ^ last)` buckets (digits + 1), pull from the lowest nonempty bucket, key+payload form (all catalogs), signed keys by sign-bit flip (iwiwi), array variant with O(1) bucket removal (hitonanode); `top` moving `last` (hitonanode warning); `clear`, float keys, bounded-gap heaps and the Rust extras left out (row 31). |
| Library Checker, AOJ, yukicoder | https://v3.api.judge.yosupo.jp/problems/shortest_path | 2026-11-02 | `shortest_path` metadata; AOJ GRL_1_A and yukicoder 1288, 1320 named by the catalogs' verify lists (statements read on 2026-11-22, [Source Check](#fetched-2026-11-22-source-check)). |

## Fetched 2026-11-02 (DS28 Sweep)

One `@researcher` sweep for row 32; the adopted operations are in that row and the rejected ones in [00-notes.md](00-notes.md#ds11ds27ds28ds50-omissions). The cp-algorithms index has no static distinct, mex or majority article; the Nyaan, hitonanode and suisen listings were read only in part; KACTL and ACL were not fetched. CF 703D, 522D, 220B, 1436E and Luogu P4137 were named from memory; all five were read on 2026-11-22 ([Source Check](#fetched-2026-11-22-source-check)).

| Source | URL | Fetched | Used for |
|---|---|---|---|
| Library Checker | https://v3.api.judge.yosupo.jp/problems ; https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/data_structure/static_range_count_distinct/task.md ; .../static_range_frequency/task.md ; .../majority_voting/task.md (and each `info.toml`) | 2026-11-02 | Statements and limits (N, Q ≤ 5 · 10^5, values ≤ 10^9); no range-mex problem exists; `majority_voting` has point updates and stays outside row 32. |
| ei1333, maspypy | https://ei1333.github.io/library/other/static-range-count-distinct.hpp ; https://maspypy.github.io/library/ds/static_range_frequency.hpp ; https://maspypy.github.io/library/ds/range_mex_change.hpp | 2026-11-02 | The offline Fenwick sweep over last occurrences; position lists for frequency (hash map there, a sorted pair array here); `RangeMexChange` (not adopted). |
| Catalog listings | https://maspypy.github.io/library/ ; https://nyaannyaan.github.io/library/ (first part) ; https://ei1333.github.io/library/ ; https://hitonanode.github.io/cplib-cpp/ (first part) ; https://suisen-cp.github.io/cp-library-cpp/ (first two parts) ; https://cp-algorithms.com/ (index) | 2026-11-02 | Candidate operations; nothing beyond the adopted and rejected ones. |
| suisen, OI Wiki | https://suisen-cp.github.io/cp-library-cpp/library/range_query/static_range_xored_mex_query.hpp ; https://oi-wiki.org/ds/persistent-seg/ | 2026-11-02 | Xored mex (not adopted); persistent segment trees (k-th only; the persistent last-occurrence mex is the standard derivation, Luogu P4137 and CF 1436E named by the sweep and read on 2026-11-22). |

## Fetched 2026-11-02 (DS50 Sweep)

One `@researcher` sweep for row 62; the adopted operations are in that row and the rejected ones in [00-notes.md](00-notes.md#ds11ds27ds28ds50-omissions). The maspypy listing was read in part (offsets 0 and 200000), the Nyaan listing to 100k characters; KACTL was not fetched, Library Checker pages rendered empty, and CF blogs 68953, 149993 and 100683 refused the fetch (68953 and 149993 were read from the user's copies on 2026-11-22, [Source Check](#fetched-2026-11-22-source-check)). Blog 100683 does not exist: Codeforces answers that its URL is invalid (checked by the user on 2026-11-22). No row, omission or claim cites it, so nothing rested on it.

| Source | URL | Fetched | Used for |
|---|---|---|---|
| OI Wiki | https://oi-wiki.org/math/linear-algebra/basis/ | 2026-11-02 | Greedy and Gaussian bases, max/min/k-th, the timestamped prefix basis, intersection by tracking. |
| maspypy | https://raw.githubusercontent.com/maspypy/library/main/linalg/xor/basis.hpp ; .../vector_space.hpp ; .../maximum_weighted_basis.hpp ; https://maspypy.github.io/library/ds/offline_query/range_xor_basis_query.hpp | 2026-11-02 | `solve` (adopted as `represent`), `get_max(x)` (the start value of `max`), `lower_bound` (`rank`), the offline range-basis callback; orthogonal space and the weighted basis (not adopted). |
| ei1333, suisen, hitonanode | https://ei1333.github.io/library/math/matrix/binary-basis.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/linear_algebra/xor_base.hpp ; https://hitonanode.github.io/cplib-cpp/linear_algebra_matrix/f2_linear_space.hpp | 2026-11-02 | `normalize`, `==`, `+`, `&`, `dim`, `f2_intersection`: the reduced basis, `merge`, `intersection`, `size`. |
| PyRival | https://raw.githubusercontent.com/cheran-senthil/PyRival/master/pyrival/linear_algebra/max_xor.py | 2026-11-02 | Maximum with the achieving indices (`represent` of `max()`). |

## Fetched 2026-11-08 (Omission Sweep)

Scope `02`–`07` (SUP23); decisions are in the rows, the folder notes (Omission Sweep 2026-11-08) and `00-Guidelines/23-Sweep Ledgers/omissions.md` (Recorded Decisions).

| URL | Used for |
|---|---|
| https://api.github.com/repos/maspypy/library/contents/alg/acted_monoid | 00: `leaf`, `affine` |
| https://oi-wiki.org/ds/seg-beats/ | 00: `RangeAddAssignRangeMaxHistoricMax`; 14: `RangeChminChmaxAddAssignRangeSumMinMax`, `chmin`, `RangeChminChmaxAddRangeChangeCount`, `TwoArrayChminAddRangeMaxSum` |
| https://oi-wiki.org/ds/fenwick/ | 02: `ctor`; 11: `FenwickRangeMax`, `prod` |
| https://cp-algorithms.com/data_structures/segment_tree.html | 03: `ctor` |
| https://oi-wiki.org/ds/block-array/ | 06: `SortedBlocks`, `assign` |
| https://cp-algorithms.com/data_structures/sqrt_decomposition.html | 06: `SortedBlocks`, `assign` |
| https://nyaannyaan.github.io/library/data-structure/square-root-decomposition.hpp | 06: `BlockDecomp`, `apply` |
| https://nyaannyaan.github.io/library/ | 06: `BlockDecomp`, `apply`; 20: `RBST`, `build`; 39: `StaticTopTree`, `edgeUpdate` |
| https://oi-wiki.org/ds/block-list/ | 06: `BlockList`, `insert`; 20: `Rope` |
| https://oi-wiki.org/ds/ | 06: `BlockList`, `insert` |
| https://suisen-cp.github.io/cp-library-cpp/ | 08: `largestBinarySquare`; 20: `OrderedMonoidMap`, `insert`, `ImplicitSplay`, `build` |
| https://suisen-cp.github.io/cp-library-cpp/library/algorithm/maximum_square.hpp | 08: `largestBinarySquare` |
| https://suisen-cp.github.io/cp-library-cpp/library/algorithm/maximum_rectangle.hpp | 08: `maximalHistogramRectangles`, `maximalBinaryRectangles` |
| https://tko919.github.io/library/Algorithm/maximalrect.hpp | 08: `maximalHistogramRectangles`, `maximalBinaryRectangles` |
| https://tko919.github.io/library/ | 08: `maximalHistogramRectangles`, `maximalBinaryRectangles` |
| https://cses.fi/problemset/ | 08: `countBinaryRectangles` |
| https://cses.fi/problemset/task/1148 | 08: `countBinaryRectangles` |
| https://hitonanode.github.io/cplib-cpp/segmenttree/range-add-range-min.hpp | 12: `StarrySkyTree` |
| https://github.com/hitonanode/cplib-cpp/tree/master/segmenttree | 12: `StarrySkyTree` |
| https://github.com/yosupo06/library-checker-problems/tree/master/data_structure | 12: `StarrySkyTree`; 14: `RangeChminChmaxAddAssignRangeSumMinMax`, `chmin` |
| https://raw.githubusercontent.com/maspypy/library/main/ds/segtree/dynamic_lazy_segtree.hpp | 13: `DynamicLazySegmentTree`, `enumerate` |
| https://github.com/maspypy/library/tree/main/ds/segtree | 14: `RangeChminChmaxAddAssignRangeSumMinMax`, `chmin` |
| https://github.com/hitonanode/cplib-cpp/tree/master/segmenttree/trees | 14: `RangeChminChmaxAddAssignRangeSumMinMax`, `chmin`, `RangeGcdAssignRangeMaxSum` |
| https://www.luogu.com.cn/problem/P6242 | 14: `RangeChminAddRangeSumMaxHistoricMax` |
| https://www.luogu.com.cn/problem/CF920F | 14: `RangeConvergingMapRangeSumMax` |
| https://oi-wiki.org/ds/kdt/ | 15: `DynamicKdTree`, `insert` |
| https://oi-wiki.org/ds/seg-in-bit/ | 16: `FenwickValueTrees`, `countLess` |
| https://suisen-cp.github.io/cp-library-cpp/library/datastructure/range_foldable_map.hpp | 20: `OrderedMonoidMap`, `insert` |
| https://suisen-cp.github.io/cp-library-cpp/library/datastructure/lazy_eval_map.hpp | 20: `OrderedMonoidMap`, `insert` |
| https://ei1333.github.io/library/structure/bbst/lazy-red-black-tree.hpp | 20: `implicit`, `variants` |
| https://ei1333.github.io/library/structure/bbst/lazy-weight-balanced-tree.hpp | 20: `implicit`, `variants`, `WeightBalancedTree` |
| https://maspypy.github.io/library/ds/weight_balanced_tree/wbt_base.hpp | 20: `implicit`, `variants` |
| https://ei1333.github.io/library/ | 20: `implicit`, `variants`; 39: `Diameter`; 44: `PartiallyRetroactivePriorityQueue` |
| https://maspypy.github.io/library/ds/splaytree/splaytree.hpp | 20: `ImplicitSplay`, `build` |
| https://maspypy.github.io/library/ds/randomized_bst/rbst_acted_monoid.hpp | 20: `RBST`, `build` |
| https://maspypy.github.io/library/ | 20: `RBST`, `build`; 59: `staticRangeInversionsFenwick` |
| https://oi-wiki.org/ds/wblt/ | 20: `WeightBalancedTree` |
| https://en.algorithmica.org/hpc/data-structures/ | 20: `BTree`, `insert` |
| https://en.algorithmica.org/hpc/data-structures/b-tree/ | 20: `BTree`, `insert` |
| https://en.algorithmica.org/hpc/data-structures/s-tree/ | 20: `BTree`, `insert` |
| https://raw.githubusercontent.com/maspypy/library/main/ds/offline_query/mo.hpp | 23: `Mo`, `solve` |
| https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/data-structures/MoQueries.h | 23: `Mo`, `solve`, `TreeMo`, `addPathQuery` |
| https://maspypy.github.io/library/ds/point_set_range_sum_sqrt.hpp | 23: `SqrtBlockSum`, `prefix` |
| https://oi-wiki.org/misc/mo-algo-secondary-offline/ | 23: `SqrtBlockSum`, `prefix`, `MoSecondaryOffline`, `addQuery`; 59: `staticRangeInversions` |
| https://oi-wiki.org/misc/mo-algo-on-tree/ | 23: `TreeMo`, `addUpdate` |
| https://oi-wiki.org/misc/modifiable-mo-algo/ | 23: `TreeMo`, `addUpdate` |
| https://oi-wiki.org/misc/mo-algo-2dimen/ | 23: `Mo2D`, `addQuery` |
| https://api.github.com/repos/yosupo06/library-checker-problems/contents/data_structure | 23: `MoSecondaryOffline`, `addQuery` |
| https://hitonanode.github.io/cplib-cpp/data_structure/static_range_inversion.hpp | 23: `MoSecondaryOffline`, `addQuery`; 59: `OnlineRangeInversions`, `count` |
| https://www.luogu.com.cn/problem/CF1044D | 29: `WeightedDSU`, `makeSet` |
| https://cp-algorithms.com/data_structures/disjoint_set_union.html | 29: `WeightedDSU`, `makeSet` |
| https://cp-algorithms.com/data_structures/sqrt-tree.html | 34: `SqrtTree`, `assign` |
| https://oi-wiki.org/ds/sqrt-tree/ | 34: `SqrtTree`, `assign` |
| https://nyaannyaan.github.io/library/data-structure/w-ary-tree.hpp | 36: `WAryTreeSet` |
| https://noshi91.github.io/Library/ | 36: `WAryTreeSet`; 45: `ParametricHeap`, `insert`; 47: `PersistentQueue` |
| https://nyaannyaan.github.io/library/lct/link-cut-base.hpp | 37: `parent` |
| https://maspypy.github.io/library/graph/ds/link_cut_tree.hpp | 37: `parent`, `depth`, `pathMaxRight`, `ctor` |
| https://ei1333.github.io/library/structure/dynamic-tree/link-cut-tree.hpp | 37: `pathMaxRight`, `ctor` |
| https://oi-wiki.org/ds/lct/ | 37: `pathMaxRight` |
| https://oi-wiki.org/ds/ett/ | 38: `componentSize`, `componentFold`, `vertexGet` |
| https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/graph/dynamic_graph_vertex_add_component_sum/task.md | 38: `componentSize`, `componentFold` |
| https://raw.githubusercontent.com/koosaga/olympiad/master/Library/codes/data_structures/HDLT.cpp | 38: `setMark`, `findMarked` |
| https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/tree/dynamic_tree_subtree_add_subtree_sum/task.md | 38: `subtreeFold`, `subtreeApply` |
| https://github.com/yosupo06/library-checker-problems/tree/master/tree | 38: `subtreeFold`, `subtreeApply`; 39: `SubtreeAddSubtreeSum` |
| https://ei1333.github.io/library/structure/dynamic-tree/top-tree.hpp | 39: `TopTree`, `evert` |
| https://ei1333.github.io/library/structure/dynamic-tree/lazy-top-tree.hpp | 39: `TopTree`, `evert` |
| https://oi-wiki.org/ds/top-tree/ | 39: `TopTree`, `search` |
| https://ei1333.github.io/library/graph/tree/static-top-tree-dp.hpp | 39: `StaticTopTree`, `edgeUpdate` |
| https://ei1333.github.io/library/structure/dynamic-tree/subtree-add-subtree-sum.hpp | 39: `SubtreeAddSubtreeSum` |
| https://github.com/yosupo06/library-checker-problems/blob/master/tree/dynamic_tree_subtree_add_subtree_sum/task.md | 39: `SubtreeAddSubtreeSum` |
| https://ei1333.github.io/library/structure/dynamic-tree/diameter.hpp | 39: `Diameter` |
| https://noshi91.github.io/Library/data_structure/bit_vector.cpp | 40: `select0`, `select1` |
| https://suisen-cp.github.io/cp-library-cpp/library/datastructure/bit_vector.hpp | 40: `select0`, `select1` |
| https://arxiv.org/pdf/1601.06939 | 41: `rmqMax`, `BalancedParenthesesTree`, `levelAncestor`, `SuccinctRMQ`, `build` |
| https://arxiv.org/abs/1601.06939 | 41: `rmqMax` |
| https://nyaannyaan.github.io/library/data-structure/van-emde-boas-tree.hpp | 42: `VanEmdeBoas`, `empty` |
| https://ei1333.github.io/library/structure/heap/partially-retroactive-priority-queue.hpp | 44: `PartiallyRetroactivePriorityQueue` |
| https://arxiv.org/abs/2508.09892 | 44: `FullyRetroactivePriorityQueue`, `insertPush` |
| https://erikdemaine.org/papers/Retroactive_TALG/ | 44: `FullyRetroactivePriorityQueue`, `insertPush` |
| https://noshi91.github.io/Library/data_structure/parametric_heap.hpp | 45: `ParametricHeap`, `insert` |
| https://winter-2521.github.io/cp-library/data_structure/linear_add_min_segment_tree.hpp | 45: `LinearAddMinSegmentTree`, `applyLinear` |
| https://github.com/yosupo06/library-checker-problems/blob/master/data_structure/range_linear_add_range_min/task.md | 45: `LinearAddMinSegmentTree`, `applyLinear` |
| https://maspypy.github.io/library/ds/segtree/beats_kinetic.hpp | 45: `LinearAddMinSegmentTree`, `applyLinear` |
| https://www.cnblogs.com/zltzlt-blog/p/18089260 | 45: `KineticMaxSubarray`, `maxSubarray` |
| https://shanlunjiajian.github.io/2022/04/13/matroid/ | 46: `CographicMatroid`, `independent` |
| https://oi-wiki.org/math/matroid/ | 46: `CographicMatroid`, `independent`, `maxWeightBasis` |
| https://hitonanode.github.io/cplib-cpp/ | 46: `GraphicMatroid`, `TransversalMatroid`; 59: `OnlineRangeInversions`, `count` |
| https://tko919.github.io/library/Algorithm/matroid.hpp | 46: `GraphicMatroid`, `TransversalMatroid` |
| https://noshi91.github.io/Library/data_structure/realtime_queue.cpp | 47: `PersistentQueue` |
| https://nyaannyaan.github.io/library/data-structure/persistent-queue.hpp | 47: `PersistentJumpQueue` |
| https://hitonanode.github.io/cplib-cpp/data_structure/persistent_queue.hpp | 47: `PersistentJumpQueue` |
| https://maspypy.github.io/library/ds/meldable_heap.hpp | 48: `PersistentLeftistHeap`, `size` |
| https://ei1333.github.io/library/structure/heap/persistent-leftist-heap.hpp | 48: `PersistentLeftistHeap`, `left` |
| https://oi-wiki.org/ds/persistent-heap/ | 48: `PersistentLeftistHeap`, `left` |
| https://github.com/xxsds/DYNAMIC/blob/master/include/dynamic/internal/succinct_bitvector.hpp | 49: `DynamicBitVector`, `ctor` |
| https://github.com/xxsds/DYNAMIC | 49: `DynamicBitVector`, `ctor`; 50: `DynamicHuffmanWaveletTree`, `access`; 60: `GapEncodedBitVector`, `DynamicSparseVector`, `GapEncodedBitVector`, `access`, `DynamicSparseVector`, `insert`; 67: `DynamicRleString`, `access` |
| https://github.com/xxsds/DYNAMIC/blob/master/include/dynamic/internal/wt_string.hpp | 50: `DynamicWaveletTree`, `ctor` |
| https://maspypy.github.io/library/ds/segtree/sortable_segtree.hpp | 51: `allProd`, `values`, `ctor` |
| https://suisen-cp.github.io/cp-library-cpp/library/datastructure/segment_tree/sortable_segment_tree.hpp | 51: `values`, `maxRight`, `minLeft`, `SortableSequence` |
| https://maspypy.github.io/library/ds/sortable_array.hpp | 51: `SortableArray` |
| https://github.com/yosupo06/library-checker-problems/blob/master/data_structure/point_set_range_sort_range_composite/task.md | 51: `SortableArray`, `ctor` |
| https://tko919.github.io/library/DataStructure/sortablesegtree.hpp | 51: `ctor` |
| https://maspypy.github.io/library/ds/unionfind/parallel_unionfind.hpp | 52: `count` |
| https://nyaannyaan.github.io/library/data-structure/parallel-union-find.hpp | 52: `size` |
| https://tko919.github.io/library/DataStructure/rangeparalleluf.hpp | 52: `size` |
| https://oi-wiki.org/topic/rmq/ | 54: `LinearRMQ` |
| https://ei1333.github.io/library/structure/others/linear-rmq.hpp | 54: `LinearRMQ` |
| https://maspypy.github.io/library/ds/rmq/static_rmq.hpp | 54: `LinearRMQ` |
| https://cp-algorithms.com/sequences/rmq.html | 54: `LinearRMQ` |
| https://oi-wiki.org/ds/divide-combine/ | 55: `minimalInterval`, `build` |
| https://ei1333.github.io/library/structure/others/permutation-tree.hpp | 55: `nodes`, `build` |
| https://suisen-cp.github.io/cp-library-cpp/library/datastructure/permutation_tree.hpp | 55: `nodes` |
| https://github.com/yosupo06/library-checker-problems/blob/master/tree/common_interval_decomposition_tree/task.md | 55: `nodes` |
| https://oi-wiki.org/ds/pq-tree/ | 56: `SplitPQTree`, `reduce` |
| https://oi-wiki.org/ds/finger-tree/ | 57: `front`, `back`, `ctor`, `toVector` |
| https://suisen-cp.github.io/cp-library-cpp/library/datastructure/bbst/persistent_red_black_reversible_lazy_segment_tree.hpp | 58: `copyRange`, `rebuild`, `build`, `values` |
| https://oi-wiki.org/ds/persistent-balanced/ | 58: `copyRange`, `same`, `names` |
| https://ei1333.github.io/library/structure/bbst/persistent-weight-balanced-tree.hpp | 58: `rebuild`, `build`, `values` |
| https://ei1333.github.io/library/structure/bbst/persistent-lazy-weight-balanced-tree.hpp | 58: `rebuild` |
| https://tko919.github.io/library/DataStructure/persistentrbstset.hpp | 58: `rebuild`, `build`, `values`, `same`, `names` |
| https://github.com/yosupo06/library-checker-problems/blob/master/data_structure/static_range_inversions_query/task.md | 59: `staticRangeInversions` |
| https://maspypy.github.io/library/test/2_library_checker/data_structure/static_range_inversions_mo_3.test.cpp | 59: `staticRangeInversionsFenwick` |
| https://raw.githubusercontent.com/xxsds/DYNAMIC/master/include/dynamic/internal/gap_bitvector.hpp | 60: `GapEncodedBitVector`, `DynamicSparseVector`, `GapEncodedBitVector`, `access` |
| https://raw.githubusercontent.com/xxsds/DYNAMIC/master/include/dynamic/internal/sparse_vector.hpp | 60: `GapEncodedBitVector`, `DynamicSparseVector`, `DynamicSparseVector`, `insert` |
| https://nyaannyaan.github.io/library/data-structure/range-union-find.hpp | 65: `IntervalDSU`, `uniteInterval` |
| https://en.wikipedia.org/wiki/Order-maintenance_problem | 66: `SingleLevelOrderMaintenance`, `OrderMaintenance`, `label` |
| https://erikdemaine.org/papers/DietzSleator_ESA2002/paper.pdf | 66: `SingleLevelOrderMaintenance`, `OrderMaintenance`, `label` |
| https://doc.cgal.org/latest/Manual/packages.html | 68: `IntervalTree`, `insert` |
| https://www.cnblogs.com/TianMeng-hyl/p/14989441.html | 69: `BinaryGrouping`, `insert` |

## Fetched 2026-11-10 (SUP26 Re-review)

Pages the SUP26 re-review agents read to confirm the returns ([00-notes.md](00-notes.md#sup26-re-review-2026-11-10)).

- <https://raw.githubusercontent.com/maspypy/library/main/ds/sparse_table/sparse_table.hpp>
- <https://raw.githubusercontent.com/maspypy/library/main/ds/segtree/range_assignment_segtree.hpp>
- <https://raw.githubusercontent.com/maspypy/library/main/alg/monoid/add_divide.hpp>
- <https://raw.githubusercontent.com/maspypy/library/main/ds/segtree/rollback_lazy_segtree.hpp>
- <https://raw.githubusercontent.com/maspypy/library/main/ds/wavelet_matrix/wavelet_matrix.hpp>
- <https://raw.githubusercontent.com/maspypy/library/main/ds/fastset.hpp>
- <https://raw.githubusercontent.com/maspypy/library/main/linalg/xor/vector_space.hpp>
- <https://raw.githubusercontent.com/maspypy/library/main/convex/extended_lichao_1.hpp>
- <https://raw.githubusercontent.com/suisen-cp/cp-library-cpp/main/library/union_find/union_find_lazy.hpp>
- <https://raw.githubusercontent.com/hitonanode/cplib-cpp/master/unionfind/grid_unionfind.hpp>
- <https://judge.yosupo.jp/problem/majority_voting>
- <https://miti-7.hatenablog.com/entry/2018/04/28/152259>
- <https://oi-wiki.org/ds/fenwick/>
- <https://oi-wiki.org/basic/prefix-sum/>
- <https://cp-algorithms.com/data_structures/treap.html>
- <https://grantjenks.com/docs/sortedcontainers/sortedlist.html>
- <https://yukicoder.me/problems/no/2977>
- <https://uoj.ac/problem/164>

## Fetched 2026-11-11 (DS01 Sweep)

| Source | URL | Fetched | Used for |
|---|---|---|---|
| maspypy segtree | https://raw.githubusercontent.com/maspypy/library/main/ds/segtree/segtree.hpp | 2026-11-11 | `set_many_sorted` and `prod_ids` (row 03 `SegmentTree::setManySorted`, `SegmentTree::prodIds`). |
| maspypy sparse_table | https://raw.githubusercontent.com/maspypy/library/main/ds/sparse_table/sparse_table.hpp | 2026-11-11 | `max_right`/`min_left` by binary search over the idempotent `prod`, asserting `check(e)`; row 04 descends the levels instead, which needs neither idempotence nor `e`. |
| maspypy unionfind | https://maspypy.github.io/library/ds/unionfind/unionfind.hpp | 2026-11-11 | `get_all` (row 01 `DSU::leaders`). |
| Rows 01–04 catalogs | https://cp-algorithms.com/data_structures/disjoint_set_union.html ; https://cp-algorithms.com/data_structures/fenwick.html ; https://cp-algorithms.com/data_structures/sparse-table.html ; https://cp-algorithms.com/data_structures/segment_tree.html ; https://oi-wiki.org/ds/fenwick/ ; https://oi-wiki.org/ds/sparse-table/ ; https://raw.githubusercontent.com/atcoder/ac-library/master/document_en/dsu.md ; https://atcoder.github.io/ac-library/production/document_en/segtree.html ; https://nyaannyaan.github.io/library/data-structure/sparse-table.hpp ; https://nyaannyaan.github.io/library/segment-tree/segment-tree.hpp ; https://suisen-cp.github.io/cp-library-cpp/library/datastructure/sparse_table.hpp ; https://hitonanode.github.io/cplib-cpp/sparse_table/sparse_table.hpp ; https://hitonanode.github.io/cplib-cpp/unionfind/unionfind.hpp ; https://hitonanode.github.io/cplib-cpp/segmenttree/binary_indexed_tree.hpp ; https://ei1333.github.io/library/structure/others/sparse-table.hpp ; https://ei1333.github.io/library/structure/segment-tree/segment-tree.hpp ; https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/data-structures/RMQ.h ; https://maspypy.github.io/library/ds/fenwicktree/fenwicktree.hpp ; https://github.com/cheran-senthil/PyRival/blob/master/pyrival/data_structures/FenwickTree.py | 2026-11-11 | Nothing else is absent from rows 01–04; the rest are aliases or owned by other rows. OI Wiki Fenwick and the Nyaan, suisen and hitonanode indexes were read to their first 100k characters only. |

## Fetched 2026-11-12 (DS01 /finish)

| Source | URL | Fetched | Used for |
|---|---|---|---|
| OI Wiki Fenwick, 时间戳优化 | https://oi-wiki.org/ds/fenwick/ (characters 100,000 to the end) | 2026-11-12 | A `tag` per node, stale nodes reset in `add` and skipped in `getsum`, O(1) `reset` by incrementing `Tag`: row 02 `FenwickTimestamp`. |
| OI Wiki 并查集, 带删除并查集 and UVa 11987 | https://oi-wiki.org/ds/dsu/ | 2026-11-12 | Virtual node per element so elements stay leaves; delete gives the element a new virtual node, move re-parents it under the target root (SPOJ JMFILTER, UVa 11987). Row 65 `MovableDSU` (DS25/DS32/DS52) owns it; row 01 keeps none. |

## Fetched 2026-11-12 (DS02 Sweep)

| Source | URL | Fetched | Used for |
|---|---|---|---|
| hitonanode offline_sum_of_linear | https://hitonanode.github.io/cplib-cpp/utilities/offline_sum_of_linear.hpp | 2026-11-12 | Arithmetic-progression range adds through a second-order difference: row 05 `DifferenceArray::addArithmetic` (`06-Miscellaneous/Docs/00-notes.md` already assigns it to row 05). |
| maspypy Static_Range_Product_Group | https://maspypy.github.io/library/ds/static_range_product_group.hpp | 2026-11-12 | Prefix products over a group, `inv(p[l]) * p[r]`: row 05 `PrefixProduct`. |
| OI Wiki 前缀和 & 差分 | https://oi-wiki.org/basic/prefix-sum/ | 2026-11-12 | Higher-dimensional prefix sums axis by axis: row 05 `PrefixSum3D`, `DifferenceArray3D`. |
| OI Wiki 块状数组, cp-algorithms sqrt decomposition, LOJ 6279 (hzwer 数列分块入门; read on 2026-11-22, [Source Check](#fetched-2026-11-22-source-check)) | https://oi-wiki.org/ds/block-array/ | 2026-11-12 | Range add with sorted block copies, count below or at most a value, predecessor below x: row 06 `SortedBlocks::countLeq`, `maxLess`. |
| Nyaan SquareRootDecomposition, maspypy sqrt_decomposition | https://nyaannyaan.github.io/library/data-structure/square-root-decomposition.hpp | 2026-11-12 | Caller block policy with whole and partial update and query: row 06 `BlockDecomp`. |
| OI Wiki 块状链表 | https://oi-wiki.org/ds/block-list/ | 2026-11-12 | Block linked list, split of an overfull block: row 06 `BlockList`. |
| libstdc++ PBDS design and `split_join_fn_imps.hpp` (GCC master and GCC 4.6) | https://raw.githubusercontent.com/gcc-mirror/gcc/master/libstdc++-v3/include/ext/pb_ds/detail/bin_search_tree_/split_join_fn_imps.hpp | 2026-11-12 | `split` clears `other` and moves keys greater than the split key; `join` needs non-overlapping ranges and throws `join_error` otherwise; GCC up to 15 counts the moved part with `std::distance`: row 07 `OrderedMultiSet::split`, `join`. |
| suisen maximum_square, maximum_rectangle; tko919 maximalrect | https://suisen-cp.github.io/cp-library-cpp/library/algorithm/maximum_rectangle.hpp | 2026-11-12 | Half-open witnesses, the downward zero-count filter for maximal rectangles: row 08 `largestBinarySquare`, `maximalHistogramRectangles`, `maximalBinaryRectangles`. |
| CSES 1148, 3413, 3414 | https://cses.fi/problemset/task/1148 | 2026-11-12 | Per-size n x m rectangle table, total squares, total rectangles: row 08 `countBinaryRectangles`, `countBinarySquares`, `countBinaryRectanglesTotal`. |
| suisen step_sum | https://suisen-cp.github.io/cp-library-cpp/library/util/step_sum.hpp | 2026-11-12 | Prefix sums per residue class, `sum(k, l, r)` over i ≡ k (mod step): row 05 `StepSum`. |
| maspypy pbds | https://maspypy.github.io/library/ds/pbds.hpp | 2026-11-12 | Comment "お手軽だけど、座圧＋BITとかの方がかなり速いので注意！" (convenient, but coordinate compression plus a BIT is considerably faster); no code for it: row 07 `OrderedMultiSetOffline`, a Fenwick over `CoordinateCompression` ranks (user decision 2026-11-12). |
| ei1333 sqrt-decomposition | https://ei1333.github.io/library/structure/others/sqrt-decomposition.hpp | 2026-11-12 | Range ±1 counters with weighted level sums: planned row 71 `CounterBlocks`; derived counts beside `countLess`: row 06 `countGeq`, `countGreater`, `countEqual`. |
| OI Wiki 悬线法 (UVa 1619 Feel Good, Luogu P1169) | https://oi-wiki.org/misc/hoverline/ | 2026-11-12 | Max of min times sum over subarrays, the checkerboard parity xor: row 08 `maxMinTimesSum`, `largestCheckerboardSquare`, `largestCheckerboardRectangle`. |
| OI Wiki 单调栈 (POJ 3250 Bad Hair Day) | https://raw.githubusercontent.com/OI-wiki/OI-wiki/master/docs/ds/monotonic-stack.md | 2026-11-12 | Sum of next-greater distances: row 08 `nextGreaterDistanceSum`. |
| AtCoder ABC420 F, ABC311 G; CSES 3227 (statements fetched in the DS02 `/finish`, 2026-11-12: ABC420 F counts all-`.` rectangles of area at most K, N * M <= 5 * 10^6; ABC311 G maximizes sum times minimum over subgrids, N, M, A <= 300; CSES 3227 asks the largest histogram rectangle of every k-window, n <= 2 * 10^5) | https://atcoder.jp/contests/abc420/tasks/abc420_f | 2026-11-12 | Rectangle count with area at most K: row 08 `countBinaryRectanglesAreaAtMost`; 2D min times sum (https://atcoder.jp/contests/abc311/tasks/abc311_g): row 08 `maxMinTimesSum2D`; sliding largest histogram rectangle (https://cses.fi/problemset/task/3227): planned row 73. |

## Fetched 2026-11-22 (Source Check)

The user supplied these copies on 2026-11-22. They are local and git-ignored under `95-Resources/13-Papers/` and `95-Resources/14-Web Pages/` (`95-Resources/00-index.md`, Storage); the manifest `95-Resources/99-sources.json` lists them. Page numbers are the PDF's, with the printed ones in parentheses.

| Source and local copy | SHA-256 | Read | Finding |
|---|---|---|---|
| N. Alon, B. Schieber, "Optimal Preprocessing for Answering On-Line Product Queries", TR 71/87, Tel Aviv University, 1987, arXiv 2406.06321, https://arxiv.org/abs/2406.06321; `13-Papers/006-optimal_preprocessing_for_online_product_queries-alon_1987.pdf` (CC BY 4.0) | `3e167f21bb92acd53f8defa917dda6c757aa964a8616bbd45eb31bcbe707db64` | pp. 1–7: abstract, §1, §2.1, §2.2 | Confirms row 28. The two-step construction of §2.1 is `DisjointSparseTable`; §2.2 proves its Θ(n log n) preprocessing necessary; linear preprocessing allows Θ(α(n)) steps per query and no fewer. Details in [028-disjointsparsetable.md](028-disjointsparsetable.md). |
| B. Chazelle, B. Rosenberg, "The complexity of computing partial sums off-line", IJCGA 1(1) (1991) 33–45, https://doi.org/10.1142/S0218195991000049; `13-Papers/007-partial_sums_off_line-chazelle_1991.pdf` (a scan without text layer, read as rendered pages) | `4b50fe897598f23449df5632b0e7ecece45b66dd0813811df3a1ecb30dc0b964` | pp. 1–3 (33–35): abstract, §1, §2 | Confirms row 28: for any n and m, some m interval sums need Ω(n + m α(m, n)) semigroup operations offline, in the arithmetic model over a faithful commutative semigroup; the abstract says the bound is tight. |
| R. K. Ahuja, K. Mehlhorn, J. B. Orlin, R. E. Tarjan, "Faster algorithms for the shortest path problem", JACM 37(2) (1990) 213–223, https://doi.org/10.1145/77600.77615; `13-Papers/008-faster_algorithms_for_shortest_paths-ahuja_1990.pdf` | `9ca4b1ba399a12c7f73dc000d3f9794fb93bbaf90e5646db0114583181d6852b` | pp. 1–6 (213–218): abstract, §1, §2, start of §3 | The row 31 omission: §2's one-level radix heap has ⌈lg(C + 1)⌉ + 2 buckets for keys within C of the last minimum and moves each element O(log C) times. §3 and §4 give Dijkstra in O(m + n log C / log log C) and O(m + n sqrt(log C)); see [00-notes.md](00-notes.md#ds11ds27ds28ds50-omissions). |
| D. E. Knuth, *The Art of Computer Programming*, vol. 3, 2nd ed., Addison-Wesley, 1998, https://www-cs-faculty.stanford.edu/~knuth/taocp.html; `13-Papers/009-art_of_computer_programming_vol3-knuth_1998.pdf` (a scan without text layer, read as rendered pages) | `d7687bd3c164fa6db5b689251bfac02733e06ea69e3fb7a77d57b4e8684a438e` | pp. 544–545 (533–534): §6.4 Deletions, Algorithm R | Confirms row 61's backward-shift condition; details in [061-hashmap.md](061-hashmap.md). |
| Noam527, "[Tutorial] Supporting Queue-like Undoing on DS", Codeforces blog 83467, https://codeforces.com/blog/entry/83467; `14-Web Pages/007-codeforces_blog_83467-queue_like_undoing.pdf` | `9063d66eeb6a1b47484b042865ef17a1df8369b5f7cad8c5605027284f175f1f` | pp. 1–10 (post and comments); this copy shows the "Upperbound" spoiler and its nested proof open (pp. 2–3) | Row 63 `QueueUndo`: the same procedure, its O(log) amortized factor with a proof, which agrees with the evidence, and a matching lower bound. Details in [063-offline_deletion.md](063-offline_deletion.md). |
| Monogon, "[Tutorial] Supporting Priority-Queue-like Undoing on DS", Codeforces blog 111117, https://codeforces.com/blog/entry/111117; `14-Web Pages/008-codeforces_blog_111117-priority_queue_like_undoing.pdf` | `13ab92dc660eb4567ac9155e0d2ff6aeeb615f8fbbdd03b4997a6614fb2f8765` | pp. 1–4 (post) | Online priority-queue undo with a proof of its bound; see [00-notes.md](00-notes.md#ds30ds31ds03ds51-omissions). |
| cadmiumky, "Deque-like Undoing", Codeforces blog 154645, https://codeforces.com/blog/entry/154645; `14-Web Pages/008-codeforces_blog_154645-deque_like_undoing.pdf` | `08b99b901b2c5c6d96e46f2b58fed5b24f633fa82a299f0395e02fddf664a0da` | pp. 1–2 (post) | Deque undo with duplicated power-of-two buckets; the author states it has no proof. See [00-notes.md](00-notes.md#ds30ds31ds03ds51-omissions). |
| CEOI 2009 Day 1, Harbingers, official statement (URL not recorded); `14-Web Pages/009-ceoi_2009_harbingers-official_statement.pdf` | `bd91d7ab77ece9d1bff00a902ddd08c42e2f06ad15b3c3a90f28287cad625294` | pp. 1–2 | A tree DP: each town's time is the minimum over its ancestors u of dp(u) + S_v + V_v (dist(v) − dist(u)); N ≤ 10^5, V_i ≤ 10^9, 1 s, 32 MB. The rollback-CHT problem of the row 21 and 22 omission ([00-notes.md](00-notes.md#ds11ds27ds28ds50-omissions)). |
| oj.uz, Harbingers (CEOI09_harbingers), https://oj.uz/problem/view/CEOI09_harbingers; `14-Web Pages/009-oj_uz_ceoi09_harbingers-harbingers.pdf` | `9857d421eedbbb27649611091b5ba847dea5fd9445b2bfaafa8b2c6a5bb5aa96` | pp. 1–2 | The same problem, 1000 ms and 32 MiB. |
| infinity, "Fully Persistent Convex Hull Trick", Codeforces blog 51684, https://codeforces.com/blog/entry/51684; `14-Web Pages/009-codeforces_blog_51684-fully_persistent_convex_hull_trick.pdf` | `41f54cc16d71c4845717fbcea1c39885e44396e75dea0bd2c1e0cceb432ae948` | pp. 1–4, 7 | A persistent stack of lines with jump pointers: O(N log N) space and O(log N) worst-case insert and query for slopes inserted in increasing order. The comments give the rollback variant with binary-search insertion and link CEOI 2009 Harbingers. |
| DrSwad, "A Beautiful Technique for Some XOR Related Problems", Codeforces blog 68953, https://codeforces.com/blog/entry/68953; `14-Web Pages/010-codeforces_blog_68953-xor_related_technique.pdf` | `aa249e7586383529e205be41f82a0e8a5f26ba5389b17d6af615878b78571b4c` | pp. 1–7 (post), comments in part | Basis insertion by leading bit in O(d) per vector, the maximum subset xor, the k-th largest span value and counts of representations in prefixes; no timestamped prefix basis. It agrees with row 62's operations, and no claim rests on it alone. |
| Shoeib, "XOR Basis with deletion", Codeforces blog 149993, https://codeforces.com/blog/entry/149993; `14-Web Pages/010-codeforces_blog_149993-xor_basis_with_deletion.pdf` | `71fafcb69bdea82690922d22337cb89794f60b3fb62cf42680c15d80dba8f832` | pp. 1–2 (question and six comments) | A question with answers in the comments. WorldWarV deletes offline by divide and conquer over time: each value's live interval goes to the segment-tree nodes it covers, and a DFS keeps a rollback basis. This is row 63 `OfflineDeletion` with an undo basis ([00-notes.md](00-notes.md#ds11ds27ds28ds50-omissions)). The same comment says an online method behind a link (not in the copy) costs about O(B^2) per operation, and it describes the timestamp swap of row 62 `PrefixXorBasis`. |
| Codeforces 266E, More Queries to Array..., https://codeforces.com/problemset/problem/266/E, and Luogu CF266E, https://www.luogu.com.cn/problem/CF266E; `14-Web Pages/011-codeforces_266e-more_queries_to_array.pdf`, `14-Web Pages/011-luogu_cf266e-more_queries_to_array.pdf` | `521d7699963a77f0a6b50323f0bdff360e07b9798263a7c99db1cfc8753d222f` (CF); `2f0d2fc4e72f259aee6d6503b2ab2dfeb22b8b3a6a39a8a2defb8cf5c3125876` (Luogu) | CF pp. 1–2; Luogu p. 2 | Range assignment and the sum of a_i (i − l + 1)^k over [l, r] for k ≤ 5, modulo 10^9 + 7; n, m ≤ 10^5, 5 s. The CF copy drops the formula image; the Luogu copy shows it. Power sums under assignment, as `RangeLinearRangeSum` covers ([000-monoids.md](000-monoids.md)). |
| Codeforces 1093G, Multidimensional Queries, https://codeforces.com/problemset/problem/1093/G, and Luogu CF1093G, https://www.luogu.com.cn/problem/CF1093G; `14-Web Pages/011-codeforces_1093g-multidimensional_queries.pdf`, `14-Web Pages/011-luogu_cf1093g-multidimensional_queries.pdf` | `4d85b99861fc75b500cb49ae9680bc9cd6ab1f2df2aff283bad9f44a9598d6eb` (CF); `f56097798f6463b66ecce4fd67bea54ffd04f646ea9c0e8f0407f9fa9b2559e9` (Luogu) | CF pp. 1–2; Luogu pp. 1–2 | Point set of a k-dimensional point and the largest Manhattan distance between two points of [l, r]; n, q ≤ 2 · 10^5, k ≤ 5, coordinates within 10^6, 6 s. |
| Codeforces 2057D, Gifts Order, https://codeforces.com/problemset/problem/2057/D, and Luogu CF2057D, https://www.luogu.com.cn/problem/CF2057D; `14-Web Pages/011-codeforces_2057d-gifts_order.pdf`, `14-Web Pages/011-luogu_cf2057d-gifts_order.pdf` | `bea21047ec8e2229a3aa1beb45d007959e4b92140619cf069e32e79b2f2ff368` (CF); `2a5acc1502f5a36f76202cc181122e12211148bcdd1c21c94e3a5535193bd75b` (Luogu) | CF pp. 1–2; Luogu pp. 1–2 | The maximum of max − min − (r − l) over all segments, after each point set; n, q ≤ 2 · 10^5 in total, 2 s. An optimal segment has its extremes at its ends, so the answer is the larger `MaxGain` value over a_i − i and over −(a_i + i), which confirms the `MaxGain` use in [000-monoids.md](000-monoids.md). |
| Luogu P2486, [SDOI2011] 染色 (coloring), https://www.luogu.com.cn/problem/P2486; `14-Web Pages/011-luogu_p2486-sdoi2011_coloring.pdf` (CJK text layer broken, read as rendered pages) | `198e0a9755cac45d73931706c924b82189766b9a29aed79a69cfbcba2f3bc841` | pp. 1–3 | On a tree, paint the path a–b with color c, or count the maximal same-color runs on the path a–b; n, m ≤ 10^5, colors up to 10^9, 1 s, 125 MB. This is the `RangeAssignRangeRunCount` use in [000-monoids.md](000-monoids.md), on a path decomposition. |
| Codeforces EDU, ITMO Academy pilot course, "Segment Tree, part 1" and "Segment Tree, part 2", https://codeforces.com/edu/course/2/lesson/4 and https://codeforces.com/edu/course/2/lesson/5; `14-Web Pages/012-codeforces_edu_course_2_lesson_4-segment_tree_part_1.pdf`, `14-Web Pages/012-codeforces_edu_course_2_lesson_5-segment_tree_part_2.pdf` | `6a949686104bf7fa7624cadbb556a69b9f9cf04f43c5e94937fa60ce20e99d17` (part 1); `9449df81e359510c4ffdb30f4d58edc273d73e4761d803b7f94d957cc80741e9` (part 2) | part 1 pp. 1–4; part 2 pp. 1–4, 10, 15, 19 | Each copy holds only the step 1 theory and the comments, not the practice statements. Part 1: point set and range sum on half-open [l, r), then minimum and other functions. Part 2: range add with point get, other commutative and noncommutative operations. Its comments describe step 4 problem C, Painter (paint [x, x + l) black or white, then report the number and total length of black segments; p. 15, p. 19), and step 4 problem D as weighted sums (p. 10). So the painter and weighted-sum patterns of the 2026-10-17 sweep rest on comments, not on the statements. |
| Codeforces 932F, Escape Through Leaf, https://codeforces.com/problemset/problem/932/F; `14-Web Pages/013-codeforces_932f-escape_through_leaf.pdf` | `44abdae58de5388501bf3f437685d56603b42f939a9f0a27a2e33f7ceea70117` | p. 1 | The minimum over subtree nodes y of a_x b_y + dp(y), n ≤ 10^5, \|a_i\|, \|b_i\| ≤ 10^5: the Li Chao merge application of row 21 `merge`. |
| Codeforces 703D, Mishka and Interesting Sum, https://codeforces.com/problemset/problem/703/D; `14-Web Pages/014-codeforces_703d-mishka_and_interesting_sum.pdf` | `f2b0c67ce5d4c82af74d9f55df7599fc1d44154f1b317ebdd9151d5079319b91` | p. 1 | The xor of the values that occur an even number of times in [l, r], n, m ≤ 10^6, 3.5 s: the range xor combined with the xor of the distinct values, which the last-occurrence sweep gives (planned row 73 `staticRangeDistinctSum`). |
| Codeforces 522D, Closest Equals, https://codeforces.com/problemset/problem/522/D; `14-Web Pages/014-codeforces_522d-closest_equals.pdf` | `fb2b8fd7ab59934c0500a8486e442fc292d91718a8a0f7b1ae7c4324707744bd` | p. 1 | The least distance between two equal elements inside [l, r], −1 when there is none; n, m ≤ 5 · 10^5, 3 s. Planned row 73 `staticRangeClosestEqual`. |
| Codeforces 220B, Little Elephant and Array, https://codeforces.com/problemset/problem/220/B; `14-Web Pages/014-codeforces_220b-little_elephant_and_array.pdf` | `eac1e1861f5e77c7319e571a475bb3f02a4bb977e4386b3bd13e00cf9f1619ea` | p. 1 | The number of values x that occur exactly x times in [l, r]; n, m ≤ 10^5, 4 s. Planned row 73 `staticRangeCountValueEqualsFrequency`. |
| Codeforces 1436E, Complicated Computations, https://codeforces.com/problemset/problem/1436/E; `14-Web Pages/014-codeforces_1436e-complicated_computations.pdf` | `2eccda7ff3253511712f498762ec2374e830aa79dd8b36f65595f89def87fb2b` | p. 1 | The MEX of the MEXes of all subarrays, n ≤ 10^5, 1 ≤ a_i ≤ n, 1 s. Here MEX is the least positive integer absent, so row 32's `rangeMex` (least nonnegative) needs the values shifted down by one. An application of the last-occurrence mex sweep, not a row-32 operation. |
| Luogu P4137, Rmq Problem / mex, https://www.luogu.com.cn/problem/P4137; `14-Web Pages/014-luogu_p4137-rmq_problem_mex.pdf` (CJK text layer broken, read as rendered pages) | `4cf6d92c5c487a91c326c415bcdc696bfac145de7683ad686423a2022c9b78f7` | pp. 1–2 | The least natural number absent from [l, r] (sample: 0 is answered when 0 is absent); n, m ≤ 2 · 10^5, 0 ≤ a_i ≤ 2 · 10^5, 1 s, 128 MB. Row 32 `rangeMex` and `PersistentRangeMex` answer it directly. |
| Aizu GRL_1_A, Single Source Shortest Path, https://onlinejudge.u-aizu.ac.jp/problems/GRL_1_A; `14-Web Pages/015-aoj_grl_1_a-single_source_shortest_path.pdf` | `0845b88a522ebf7117d80a66a998e556348b372db41a17d63ce204029b0ccafb` | pp. 1–2 | \|V\| ≤ 10^5, \|E\| ≤ 5 · 10^5, costs 0 to 10^4: a radix-heap Dijkstra verify problem (row 31). |
| yukicoder 1288, yuki collection, https://yukicoder.me/problems/no/1288; `14-Web Pages/015-yukicoder_1288-yuki_collection.pdf` | `1f0221e71583fc925106f0959ce206573d68b368917d00ec23e2cc7e9db69780` | p. 1 | The largest total value of removed `yuki` subsequences, N ≤ 2000, V_i ≤ 10^9, 5 s; a verify problem the catalogs list for radix heaps (row 31). |
| yukicoder 1320, Two Type Min Cost Cycle, https://yukicoder.me/problems/no/1320; `14-Web Pages/015-yukicoder_1320-two_type_min_cost_cycle.pdf` | `c5764d87509e6bc496f50a0636d1086fe34396fd73fa04ff3839744c669a91cf` | p. 1 | The minimum-cost cycle of a directed or undirected graph (T), N, M ≤ 2000, w_i ≤ 10^9, 2 s; a radix-heap verify problem (row 31). |
| LibreOJ 6279, 数列分块入门 3, https://loj.ac/p/6279; `14-Web Pages/016-loj_6279-sequence_blocks_intro_3.pdf` | `00f982d8c137b43560ff4e8782969c74577097bfd0ea4592d6d4b8498378aaed` | pp. 1–2 (rendered; the text layer is broken) | Range add and the predecessor of c in [l, r] (−1 when none), n ≤ 10^5, 1500 ms: row 06 `SortedBlocks::add` and `maxLess`. |
| Library Checker, Minimum Cost b-flow, https://judge.yosupo.jp/problem/min_cost_b_flow; `14-Web Pages/003-library_checker_min_cost_b_flow-minimum_cost_b_flow.pdf` | `b9a938a47b34c41771f4d482ab85bc6e870b64c4597474799aad0767b031629e` | p. 1 | Backs no Data Structures claim. The sweeps below cite it only because Library Checker pages rendered client-side; `04-Graphs` owns the problem. |

## Fetched 2026-11-27 (DS02 Limits Recheck)

| Source | URL | Fetched | Used for |
|---|---|---|---|
| OI Wiki 前缀和 & 差分 (footer commit `3753eecca`, 2026-11-26; filed as `95-Resources/14-Web Pages/031-oi_wiki-prefix_sum.html`) | https://oi-wiki.org/basic/prefix-sum/ | 2026-11-27 | Prefix sums one axis at a time over k dimensions in O(k * N), the 2^k-term inclusion-exclusion, the O(2^k) multidimensional difference update: row 05 `PrefixSumND`, `DifferenceArrayND`. |
| GCC 15.2.0 libstdc++ PBDS `bin_search_tree_/split_join_fn_imps.hpp` (filed as `95-Resources/14-Web Pages/030-gcc_15_2_0-pbds_bst_split_join.hpp`) | https://github.com/gcc-mirror/gcc/blob/releases/gcc-15.2.0/libstdc++-v3/include/ext/pb_ds/detail/bin_search_tree_/split_join_fn_imps.hpp | 2026-11-27 | Byte-identical to the installed GCC 15.3.0 file; `std::distance` counts the moved part (line 136): row 07 `OrderedMultiSet::split` cost limit. |

## Fetched 2026-11-27 (Omission Sweep)

Candidates of the 2026-11-27 catalog survey, applied the same day; the catalog pages they came from are listed in `00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md` (Sources), and the decisions are in the rows, the folder notes (Omission Sweep 2026-11-27) and `00-Guidelines/23-Sweep Ledgers/omissions.md` (Recorded Decisions).

| URL | Used for |
|---|---|
| https://loj.ac/p/176 | candidate check |
| https://raw.githubusercontent.com/to-omer/competitive-library/master/crates/competitive/src/data_structure/range_minimum_subset_size.rs | `RangeMinimumSubsetSize` |
| https://raw.githubusercontent.com/ShahjalalShohag/code-library/main/Data%20Structures/MOs%20Online.cpp | `MoOnline` |
| https://raw.githubusercontent.com/titan-23/Library_py/main/titan_pylib/data_structures/union_find/fully_retroactive_union_find.py | `FullyRetroactiveDSU` |
| https://raw.githubusercontent.com/kopricky/My-Algorithm/master/Academic/fully_retroactive_union_find.hpp | `FullyRetroactiveDSU` |
| https://raw.githubusercontent.com/old-yan/CP-template/main/DS/RollbackSqrtTree.md | `SqrtTree::pushBack`, `SqrtTree::popBack` |

## Fetched 2026-11-28 (Omission Sweep)

The sources the user placed for the catalog survey, sampled on 2026-11-28 (`00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md`, Sampled and Applied 2026-11-28); the decisions are in the rows, the package notes and follow-ups, and the folder notes (Omission Sweep 2026-11-28). Items counts the candidate decisions of this folder citing the key.

| Key | Source | URL | Filed Copy | Items |
|---|---|---|---|---|
| ALGOWIKI | MIT Algorithm Wiki, problem families index, saved page | https://algorithm-wiki.org/families | `95-Resources/14-Web Pages/050-algorithm_wiki-index.pdf` | 1 |
| EOA | Kao (ed.), Encyclopedia of Algorithms, 2nd ed. (2016) | https://link.springer.com/referencework/10.1007/978-1-4939-2864-4 | `95-Resources/13-Papers/058-encyclopedia_of_algorithms-kao_2016.pdf` | 1 |
| MEHTASAHNI | Mehta, Sahni (eds.), Handbook of Data Structures and Applications, 2nd ed. (2018) | https://www.routledge.com/Handbook-of-Data-Structures-and-Applications/Mehta-Sahni/p/book/9780367572006 | `95-Resources/13-Papers/064-handbook_of_data_structures-mehta_2018.pdf` | 30 |
| NAVARRO | Navarro, Compact Data Structures: A Practical Approach (2016) | https://doi.org/10.1017/CBO9781316588284 | `95-Resources/13-Papers/067-compact_data_structures-navarro_2016.pdf` | 19 |

## Returned from the Backlog (User Decision 2026-12-18)

The user returned these general forms from the backlog to their rows as planned operations, although no contest source asks for them exactly ([omissions.md](../../00-Guidelines/23-Sweep%20Ledgers/omissions.md), Recorded Decisions, 2026-12-18). The asked case and its source come from the removed backlog lead.

| Row | Operation | Asked case and source |
|---|---|---|
| 059 | `OnlineRangeInversions::count` with repeated values | online range inversions of a permutation, Luogu P5046 https://www.luogu.com.cn/problem/P5046 |
| 065 | `MovableDSU`: uniteSets, move, findSet, size | the same operations plus set sums, UVa 11987 Almost Union-Find (superset) |
| 015 | `DynamicSegmentTree2D` (any commutative monoid, online points) | point add and rectangle sum, Library Checker point_add_rectangle_sum https://judge.yosupo.jp/problem/point_add_rectangle_sum |
| 013 | `DynamicLazySegmentTree::meld` (pending range actions) | meld without lazy tags, OI Wiki https://oi-wiki.org/ds/seg-merge-split |
| 014 | `DynamicLazySegmentTreeBeats` | no contest source found |

## Fetched 2026-12-19 (Omission Sweep)

Candidates of the RE01 omission sweep of `045-kineticheap.hpp`, `026-geometry3d.hpp` and `053-dynamicconvexhull.hpp`, applied the same day; the decisions are in the rows, the package notes and `00-Guidelines/23-Sweep Ledgers/omissions.md` (Recorded Decisions, 2026-12-19). Rows marked not fetched failed on 2026-12-19 (Luogu's origin unreachable, HTTP 523; Hydro's proof-of-work page, not bypassed; CSDN HTTP 521; solved.ac HTTP 410), and no adopted operation rests on one alone.

| URL | Used for |
|---|---|
| https://oi-wiki.org/ds/kinetic-tournament-tree/ | `KineticSegmentTree` generic over F (高次情况) |
| https://maspypy.github.io/library/ds/segtree/beats_kinetic.hpp | candidate check |
| https://koosaga.com/307 | `KineticSegmentTree` generic over F, `EnvelopeInsertOnly`, practice list (`bearAndBowling`, `awesomestVertex`) |
| https://gist.github.com/koosaga/5a15cc4e51c3ba0de93e911bb6882ec4 | kinetic segment tree code (read on retry) |
| https://www.acmicpc.net/problem/26460 | `KineticMaxSubarray::chmax` |
| https://www.acmicpc.net/problem/18342 | candidate check |
| https://www.acmicpc.net/problem/26144 | candidate check |
| https://codeforces.me/contest/573/problem/E | `bearAndBowling` |
| https://codeforces.me/contest/1178/problem/G | `awesomestVertex` |
| https://acm.taifua.com/bzoj/p/2388.html | `LinearAddMinSegmentTree::max` (BZOJ 2388, accepted by the user on this mirror) |
| https://hzwer.com/3257.html | `LinearAddMinSqrt` |
| https://github.com/yosupo06/library-checker-problems/tree/master/data_structure | candidate check |
| https://atcoder.jp/contests/jsc2024-final/tasks/jsc2024_final_d?lang=en | candidate check |
| https://www.cnblogs.com/Xttttr/p/18015339 | `KineticMaxSubarray::chmax`, `awesomestVertex`; lead for P5073 |
| https://www.cnblogs.com/my-blog-Natsume/p/24006062 | candidate check |
| https://www.cnblogs.com/dccy/p/22432172 | candidate check |
| https://www.cnblogs.com/FurinaHateComma/p/18740711 | lead for P4118 and P5073 |
| https://tioj.ck.tp.edu.tw/problems/2203 | candidate check |
| https://loj.ac/p/6727 (through https://api.loj.ac/api/problem/getProblem; `95-Resources/14-Web Pages/058-loj_6727-henry_y_sequence.json`) | `QuadraticAddMinSegmentTree` (read on retry: 0 <= a <= 1e3, 0 <= b <= 1e8, n, q <= 1e5) |
| https://loj.ac/p/2845 (through https://api.loj.ac/api/problem/getProblem; `95-Resources/14-Web Pages/058-loj_2845-roi2018_innophone.json`) | `innophone` (read on retry: 0 <= y_i <= x_i <= 1e9, n <= 1.5e5) |
| `95-Resources/14-Web Pages/057-github_oiertfx_2020-2020.pdf` pp. 50-61 | CNOI 2020 李白天: `affine`, `QuadraticAddMinSegmentTree`, `EnvelopeInsertOnly`, generic F, `bearAndBowling`, `innophone` |
| https://www.luogu.com.cn/problem/P4118 (placed by the user, `95-Resources/14-Web Pages/058-luogu_p4118-ynoi2018_sixth_block.pdf`, pp. 1-3) | `KineticMaxSubarraySqrt`: signed range add, range max subarray with the empty subarray allowed, n, m <= 1e5, abs(x) <= 1e9 |
| https://www.luogu.com.cn/problem/P5073 (placed by the user, `95-Resources/14-Web Pages/058-luogu_p5073-ynoi2015_happiest_girl.pdf`, pp. 1-2) | `MaxSubarrayGlobalAdd`: signed global add, range max subarray with the empty subarray allowed, n <= 3e5, m <= 6e5, abs(x) <= 5e7 |
| https://www.luogu.com.cn/problem/P6792 | not fetched: second source for `KineticMaxSubarray::chmax` |
| https://www.luogu.com.cn/training/571221 | not fetched: KTT problem list |
| https://www.luogu.com.cn/article/iukueca4 | not fetched: KTT column |
| https://hydro.ac/d/bzoj/p/2388 | not fetched: BZOJ key mirror of BZOJ 2388 |
| https://blog.csdn.net/Lyh1gguyg/article/details/142706175 | not fetched: KTT notes |

## Fetched 2026-12-20 (Omission Sweep)

Omission Sweep 05 (`00-Guidelines/23-Sweep Ledgers/omissions.md`, Recorded Decisions, 2026-12-20) added one operation here.

| Filed Copy | Title | URL | Used for |
|---|---|---|---|
| `95-Resources/14-Web Pages/060-luogu_p3747-six_provinces_2017_sequence.html` | Luogu P3747 [六省联考 2017] 相逢是问候 | https://www.luogu.com.cn/problem/P3747 | row 071 `RangeExponentiate` |

## Fetched 2026-12-21 (DS11 Sweep)

The completeness sweep of rows 21 and 22 by DS11 (two `@researcher` passes), read for the operations they name and filed the same day under `95-Resources/14-Web Pages/` (manifest `95-Resources/99-sources.json`); the decisions are the user's of 2026-12-21, recorded in [021-lichao.md](021-lichao.md) and [022-convexhulltrick.md](022-convexhulltrick.md).

| Source | SHA-256 | Read | Used for |
|---|---|---|---|
| hitonanode/cplib-cpp `convex_hull_trick/add-get-monotone_cht.hpp`, https://github.com/hitonanode/cplib-cpp/blob/HEAD/convex_hull_trick/add-get-monotone_cht.hpp; `14-Web Pages/078-github_hitonanode_convex_hull_trick_add_get_monotone_cht-add_get_monotone_cht.hpp` | `4dcef67aaf544bcebdf79cc0f16a8be75a047ae9d5f6e54c9e9ba94ae57f53a1` | the parts on the use given | `MonotoneCHT::merge`, `addParabola` (`add_convex_parabola`), `queryParabola` (`parabola_get`) |
| hitonanode/cplib-cpp `convex_hull_trick/convex_hull_trick.hpp`, https://github.com/hitonanode/cplib-cpp/blob/HEAD/convex_hull_trick/convex_hull_trick.hpp; `14-Web Pages/078-github_hitonanode_convex_hull_trick_convex_hull_trick-convex_hull_trick.hpp` | `8a6b5b63b44ff871c7c14d2a98a05cfac58c81d57aa2cbf80fda88160afea64f` | the parts on the use given | `parabola_lower_bound`: the parabola wrappers on arbitrary slopes (`LineContainer`) |
| ShahjalalShohag/code-library `Dynamic Programming Optimizations/Persistent CHT.cpp`, https://github.com/ShahjalalShohag/code-library/blob/HEAD/Dynamic%20Programming%20Optimizations/Persistent%20CHT.cpp; `14-Web Pages/078-github_shahjalalshohag_dynamic_programming_optimizations_persistent_cht-persistent_cht.cpp` | `449e484ea9f1616a8b9d589dc1a43f09c38ca6cee29ffaa86ceab202863f1d7c` | the parts on the use given | `PerMonotoneCHT` (binary lifting over the hull chain) |
| GMKirkon/ITMO teambook `kactl/content/data-structures/RationalLineContainer.h`, https://github.com/GMKirkon/ITMO_Shuffle_Duffle_Muzzle_Muff_teambook/blob/HEAD/kactl/content/data-structures/RationalLineContainer.h; `14-Web Pages/078-github_gmkirkon_itmo_teambook_kactl_data_structures_rationallinecontainer-rationallinecontainer.h` | `45ac319b336d46b952220536b844332f471511d26d384af20cb62b34fd3ec6e1` | the parts on the use given | `persistent_incremental_CHT`: a second notebook asking for `PerMonotoneCHT` |
| maspypy/library `convex/static_segment_cht.hpp`, https://github.com/maspypy/library/blob/HEAD/convex/static_segment_cht.hpp; `14-Web Pages/078-github_maspypy_convex_static_segment_cht-static_segment_cht.hpp` | `c13051cb2648c67f7aca9d1ff914631987e1f06b7aecec7c2232bc14679de7da` | the parts on the use given | `StaticSegmentCHT` |
| maspypy/library `convex/cht_monotone.hpp`, https://github.com/maspypy/library/blob/HEAD/convex/cht_monotone.hpp; `14-Web Pages/078-github_maspypy_convex_cht_monotone-cht_monotone.hpp` | `d4d28628008d095688cef173785e6ccd20d1f7f6ac64895dfc107da73ccfc902` | the parts on the use given | The node hull of `StaticSegmentCHT` (row 22's `MonotoneCHT` with `queryMonotone`) |
| Codeforces blog 136495, *Convex Hull Trick, but slightly cooler?*, https://codeforces.com/blog/entry/136495; `14-Web Pages/078-codeforces_blog_136495-convex_hull_trick_but_slightly_cooler.json` | `f7de4fa059ea5245053358eec5e5e45d95a7d512f7cb947d2acc61bcfd596a7f` | the parts on the use given | The k-th best line at a point: the planned Esoteric row (user decision 2026-12-21) |
| Codeforces blog 130766, *[Tutorial] Li Chao Tree Extended 2*, https://codeforces.com/blog/entry/130766; `14-Web Pages/078-codeforces_blog_130766-tutorial_li_chao_tree_extended_2.json` | `b639ebfacc7e03b4d55a1858a993ea24a9155b9a19ddfa730aafac9a4204cf6c` | the parts on the use given | The k-th best line at a point: the planned Esoteric row |
| VNOI Wiki *Li-chao Tree*, https://wiki.vnoi.info/algo/data-structures/lichao-tree; `14-Web Pages/078-vnoi_wiki_algo_data_structures_lichao_tree-lichao_tree.md` | `77dc54f31df37bbf9f0204de31f2100cc879b6c11f8d3b3d6ae9d3bbc70c0537` | the parts on the use given | The k-th best line at a point: the planned Esoteric row; the other operations are in row 21 already |
| Luogu P4097 *【模板】李超线段树 / [HEOI2013] Segment*, https://www.luogu.com.cn/problem/P4097; `14-Web Pages/078-luogu_p4097-heoi2013_segment_li_chao_template.html` | `721662a071297850725482e04f54b4987c8b87f3ec9c0a5380bae7e07d6015dd` | the parts on the use given | The smallest-id tie rule of `LiChaoTreeCompressed::query` |
