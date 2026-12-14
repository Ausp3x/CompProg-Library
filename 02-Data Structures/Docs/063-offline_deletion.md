# 063-offline_deletion.hpp — Evidence

Package DS51. New header; no legacy source. A generic add/remove-over-time engine (segment tree on time) the queue-undo adapter and the planned priority-undo adapter (`PriorityUndo`, missing), all driving any undo-only structure through callbacks. Each call asserts its preconditions once.

## Contracts

### OfflineDeletion<X>

Times `[0, n)`, `0 <= n <= 2^29`, so the time tree's `2 * bit_ceil(n)` cells stay inside `int`. `X` is copyable; `insert` and `erase` also need `operator<` on `X` for their ordered map of open copies, so a type without it works with `addInterval` alone.

- `addInterval(l, r, x)`: asserts `0 <= l <= r <= n`; `x` is present at every time in `[l, r)`, and empty intervals add nothing. The interval splits into at most `2 log2(sz)` canonical nodes of a perfect binary tree on `sz = bit_ceil(max(n, 1))` leaves, in O(log(n)).
- `insert(t, x)`, `erase(t, x)`: an event log per key. `insert` opens a copy of `x` at time `t` (`0 <= t <= n`), and `erase` closes the most recently opened copy into `[open, t)`. Copies of equal keys are interchangeable, so the pairing does not change the multiset present at any time. `erase` asserts a live copy opened at time `<= t`, which holds when each key's events arrive in nondecreasing time; copies still open when `solve` runs close at `n`. O(log(m)) map work plus `addInterval`. Kept beside `addInterval` for its different input domain, unpaired events with multiplicities (`duplicates.md`, Kept by the Sweep).
- `addQuery(t)`: asserts `0 <= t < n`; marking a time twice equals marking it once.
- `solve(add, undo, answer)`:
  - It closes open copies, then walks the time tree depth-first. At a node with an asked time below it, it calls `add(x)` for each element assigned there, recurses (`answer(t)` at an asked leaf), then calls `undo()` once per `add`; subtrees without asked times are skipped.
  - Calls are LIFO: each `undo` reverts the most recent `add` not yet reverted. `answer(t)` runs once per asked time, in increasing `t`, and sees exactly the elements whose intervals contain `t`.
  - Each element costs at most `2 log2(sz)` `add`/`undo` pairs, so `solve` makes O(n + m log(n)) calls and runs in O(n + m log(n) c) for a structure whose add plus undo costs `c` in the worst case. An amortized structure such as path compression breaks the bound, because a costly add can be undone and redone; row 09 `RollbackDSU` is the intended client.
  - Calling `solve` again repeats the same calls.
- Memory O(n + m log(n)) `(node, x)` entries, plus O(n + m log(n)) index arrays during `solve`.

### QueueUndo<X, Add, Undo>

`add(const X &)` applies an update and `undo()` reverts the most recently applied one. The structure's state must depend only on the set of applied updates (commuting updates), because `popFront` reorders the stack. `Add` and `Undo` default to `std::function`; passing the lambda types avoids the indirect call.

- `push(x)`: one `add`. `size()` and `empty()` count live updates.
- `popFront()`: asserts a live update and removes the oldest.
  - Entries are B (pushed) or A (reordered). When no A remains, it undoes everything and reapplies it in reverse as A, oldest on top.
  - It then takes the shortest top segment holding at least one A and as many A as B, or every A. It undoes the segment, stably moves the segment's B before its A, drops the topmost A (the oldest), and reapplies the rest.
  - Invariant: A entries are older than every B, the topmost A is the oldest live update, and the applied set equals the stack. So each call removes the oldest update.
- Bound: O(log(n)) amortized `add`/`undo` calls per operation, n the peak number of live updates. Noam527's tutorial (Codeforces blog 83467, read on 2026-11-22, [00-sources.md](00-sources.md#fetched-2026-11-22-source-check)) describes this procedure: its fixing step pops until it has popped as many A as B entries or no A remains, pushes the B entries back first, and reverses the stack when no A remains (pp. 2–3).
  - The tutorial claims O(U log U) stack operations for U updates (p. 3). Its phase sum charges each phase O((s_i + s_(i+1)) log(s_i + s_(i+1))), where s_i and s_(i+1) are live counts, so the factor is the logarithm of the peak live count, as stated here. The per-phase lemma is that n pops of A interleaved with n pushes of B take O(n log n) stack operations. Its proof (the "Upperbound" spoiler, pp. 2–3) was checked and holds. A fix's cost x_i is the number of B entries it moves. If x_i ≥ k and x_j ≥ k for i < j, then j − i > k: after fix i, the entries above its moved B block are A entries, and each later operation lowers their surplus of A over B by exactly one. A later fix reaches that block only once the surplus is negative, and a fix of cost k above it needs k new B entries. So at most 2n/k fixes cost k or more, and the total is the sum of 2n/k over k, which is O(n log n).
  - The bound is tight: alternating pushes and pops cost Θ(n log n), the i-th fixing costing the lowest set bit of i: 1, 2, 1, 4, … (p. 2). The tutorial also argues, informally, that no method for a general commutative structure does better (p. 4).
  - The bound counts calls. A structure whose add is cheap only amortized, such as path compression, loses that bound when its updates are undone and reapplied (comment thread, pp. 6–7).
  - Argued here: a segment with s B entries has at most `max(s, 1)` A entries, so a call makes at most `4(s + 1)` calls, and each update is reversed at most once, since after a reversal it leaves only by removal. The tutorial's lemma above supplies the remaining step: B entries are moved O(log(n)) times each, amortized, before their reversal.
  - Measured: the tester bounds total calls by `4 ops (1 + log2(peak + 1))` on five access patterns and prints the worst ratio ([Commands and Results](#commands-and-results)). The review probe found 10.6, 15.9 and 19.4 calls per operation in the steady state at n = 2^10, 2^16, 2^20, tracking log2(n), and a worst ratio of 1.13 over 27 patterns.
- Memory O(n).

### Violated Preconditions

Under `NDEBUG`:

- `addInterval` with bad bounds records nodes outside the tree, and `solve` indexes outside its arrays (undefined).
- `erase` of an absent key dereferences `end()` (undefined).
- An `n` outside `[0, 2^29]` is clamped for the tree size.
- `popFront` on an empty adapter returns, and the next call recovers through the reversal.

Every loop is bounded by `n`, `m log(n)` or the stack size.

### Legacy Mapping

No legacy code. The planned row's "undoOnly adapter" describes `QueueUndo` itself (its constructor takes the undo-only structure's callbacks); it is not a separate operation. Catalog forms: cp-algorithms `add_query`/`solve` (closed ranges), hitonanode `apply_time_range`/`add_observation`/`generate`, Nyaan `run(add, del, query)` and ei1333 `run(f)` are `addInterval`/`addQuery`/`solve`; maspypy `Add_Remove_Query::add`/`remove`/`calc`, ei1333 `insert`/`erase` and Nyaan `add_edge`/`del_edge` are `insert`/`erase`; ShahjalalShohag `DSUQueue::push`/`pop` are `push`/`popFront`.

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/063-offline_deletion_tester.cpp`, entry `063-offline_deletion_tester.py` (driver `_00_contest_runner.py`; three builds; 9 assertion probes).

| Operation | Group | Oracle |
|---|---|---|
| `addInterval`, `addQuery`, `solve` | `recorder` (n <= 40 with m <= 60; n <= 700 with m <= 2000, at most 60 rounds; full also n <= 10^5 with m <= 2 * 10^5; duplicate ids, empty intervals, repeated `addQuery`, `solve` twice) | A recorder structure: the applied multiset at each answer equals the intervals containing `t`, exact when `n * m <= 2 * 10^6` and by count plus two SplitMix multiset hashes against a difference-array sweep otherwise. Answer order, LIFO completeness (`adds == undos`, empty at the end), adds at most the decomposition size. |
| Pruning | `pruning`: only time 0 asked; no time asked | Adds equal the intervals containing 0; no add without queries |
| `insert`, `erase` | `events` (repeated keys, inserts at `n`, erase at the insert time, copies left open) | Inserts minus erases at times `<= t` per key |
| Clients | `clients`: `RollbackDSU` (row 09) connectivity and an undo-only xor basis (n <= 40 times on 9 vertices; stress adds 30 rounds of n <= 120 on 16 vertices) | BFS components and fresh Gaussian elimination (rank, maximum xor) per asked time |
| `push`, `popFront`, `size`, `empty` | `queueUndo<TYPED>` with `std::function` and lambda types, five patterns (random, all pushes then all pops, push-push-pop, blocks of 64, warm-up then alternation), up to 300 ops; full adds three rounds of 2 * 10^5 ops per pattern, stress one more of 6 * 10^5 | `std::deque` of live updates against the recorder's applied multiset |
| Amortized bound | `queueUndo` | `add` + `undo` calls at most `4 ops (1 + log2(peak + 1))`; worst measured ratio `calls / (ops (1 + log2(peak + 1)))` printed |
| `QueueUndo` client | `queueDsu` (RollbackDSU) | BFS components of the live edges after every operation |
| n = 0 and n = 1, empty queue, `X` without `operator<` | `edgesCase` | Direct values |
| Preconditions | `invalid` | Reversed and out-of-range intervals, out-of-range query and insert, erase of an absent key, erase before its insert, negative and oversized `n`, `popFront` on empty |

## Commands and Results

Library-wide runs of 2026-11-10 (SUP25) on an Intel Core i9-11900H, GNU++20, seed 42, beside the other suites, with the build cache emptied before each cold run. Each passed; the times are this tester's compile + run.

| Command (2026-11-10) | Result |
|---|---|
| `01-run.py --mode full` (GCC 16.2.1) | Pre-flight quick peak 932 MB; optimized 0.1 + 1.3 s, checked 18.9 + 48.3 s, ASan-UBSan 24.4 + 17.8 s; MEMORY peak 1129 MB |
| `CXX=g++-14 01-run.py --mode full` (GCC 14.4.1) | Pre-flight quick peak 945 MB; optimized 0.2 + 2.7 s, checked 36.6 + 184.1 s, ASan-UBSan 40.5 + 35.4 s; MEMORY peak 1114 MB |
| `01-run.py --mode quick` | Optimized 34.2 + 0.1 s, checked 26.8 + 6.9 s; MEMORY peak 908 MB |
| `01-run.py --mode stress --rounds 1` | Pre-flight quick peak 939 MB; optimized 0.1 + 2.2 s, checked 10.1 + 78.9 s, ASan-UBSan 11.3 + 20.9 s; MEMORY peak 781 MB |

Latest per-header run 2026-10-17 on the same machine with CPython 3.14.8, in the optimized, checked and ASan/UBSan builds. MEMORY peaks are dominated by compilation.

| Command (2026-10-17) | Result |
|---|---|
| `063-offline_deletion_tester.py --mode full --seed 20261017` (GCC 16.2.1) | PASS, 3,659,275 checks per configuration, 9 assertion probes, MEMORY peak 555 MB; worst QueueUndo ratio `calls / (ops (1 + log2(peak + 1)))` 1.136 |
| `CXX=g++-14 063-offline_deletion_tester.py --mode full --seed 20261017` (GCC 14.4.1) | PASS, 3,659,275 checks per configuration, 9 assertion probes, MEMORY peak 610 MB |
| `063-offline_deletion_tester.py --mode stress --seed 7` | PASS, 3 configurations, 8,360,815 checks per configuration, MEMORY peak 768 MB; worst QueueUndo ratio 1.128 |
| `02-integration.py --sanitizers` | PASS: 153 standalone and aggregate headers, `999-all.hpp` in two translation units, scalar and AVX2, workspace, sanitizer self-tests; MEMORY peak 1820 MB |
| `03-consistency.py` | No errors |

A hand mutation check (temporary header copies, quick mode seed 7, `-O2 -DNDEBUG`) detected 5 of 5 injected faults: the left decomposition step not advanced, pruning by AND, the oldest update kept by `popFront`, `erase` pairing the oldest copy, and `popFront` stopping early.

```bash
python3 '96-Local Testing/02-Data Structures/063-offline_deletion_tester.py' --mode full --seed 20261017
CXX=g++-14 python3 '96-Local Testing/02-Data Structures/063-offline_deletion_tester.py' --mode full --seed 20261017
python3 '96-Local Testing/02-Data Structures/063-offline_deletion_tester.py' --mode stress --seed 7
python3 '96-Local Testing/02-integration.py' --sanitizers
python3 '96-Local Testing/03-consistency.py'
```


## Sources

| Source | Actual reading and use |
|---|---|
| cp-algorithms *Deleting from a data structure in O(T(n) log n)*, OI Wiki 线段树分治 | Segment tree over time with queries at leaves; amortized structures invalid. |
| hitonanode `offline_dynamic_connectivity.hpp`, maspypy `add_remove_query.hpp`, Nyaan and ei1333 `offline-dynamic-connectivity.hpp` | Observations, insert/erase pairing into half-open intervals with multiplicities, callbacks. |
| ShahjalalShohag `Queue Undo Trick.cpp` (via the sweep) | The queue-undo procedure. |
| Noam527, Codeforces blog 83467, pp. 1–10, read on 2026-11-22 ([00-sources.md](00-sources.md#fetched-2026-11-22-source-check)) | The same procedure, its O(log) amortized factor and the matching lower bound. The upper-bound proof (pp. 2–3, in the copy with its spoilers open) agrees with the argument under `QueueUndo` and completes it. |

Fetched 2026-10-17 by the completeness sweep ([00-sources.md](00-sources.md#fetched-2026-10-17-ds30ds31ds03ds51-sweep)); the implementation was written from the contract.

## Limits and Handoffs

- `PriorityUndo` (priority-queue undo, Codeforces blog 111117) is missing; DS51 adds it (user decision 2026-11-22). Deque undo stays out, with its reason in [00-notes.md](00-notes.md#ds30ds31ds03ds51-omissions).
- Graphs `026-dynamic_connectivity.hpp` owns edge-interval connectivity orchestration and may build on `OfflineDeletion` with row 09; Miscellaneous row 42 owns generic undo logs.

## Aliases

Search aliases (SUP24, grab --find): deleting from a data structure, segment tree divide and conquer (线段树分治), offline deletion, 离线删除, 按时间分治, 时间线段树, 撤销队列.

## History

- 2026-10-17: DS51 first implementation and verification; after the review, `n <= 2^29` is asserted before allocation, `popFront` works in place and recovers after an empty call, `QueueUndo` `size`/`empty` joined the row, `insert`/`erase` were recorded as kept, the amortized bound was stated with its evidence, and an unordered-key test was added; full (seed 20261017) on g++ and g++-14 and stress (seed 7) passed.
- 2026-11-07: SUP24 added the search aliases (`grab --find`); no code or test change.
- 2026-11-07: SUP24 follow-up added the Chinese search aliases (`grab --find`); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
