# Duplicate and Omission Re-review 2026-11-10 (SUP26)

## Overview

The library keeps one form of each operation. A second form is a duplicate and is removed. Later the rules allowed some second forms, such as a function that calls a type's own function. So earlier decisions had to be read again. This review did that for three groups. They are duplicates that still waited for a decision, functions that had been removed, and operations that had been left out. It says which came back and which stayed out, each with its reason. Read it when an operation was removed or left out before that review.

**Terms:**

- **Duplicate:** a second form of an operation in the same place, with the same purpose and results.
- **Omission:** an operation left out on purpose, with a written reason.
- **Prune:** a change that only removed duplicates.
- **Keep, remove, ask:** the decisions about a duplicate. An ask waits for the user.
- **Row:** a line in a folder's list, for one file with its operations.
- **Owner:** the package, a unit of planned work, that a row belongs to.

## Contracts

### Scope

SUP26 re-reviewed three groups under `03-cpp.md` (One API per Operation), as widened on 2026-11-08:

- the pending items of [duplicates.md](../duplicates.md);
- the removals of the 25 `Pxxx: prune duplicates` commits;
- every omission recorded before 2026-11-08.

The decisions that bind it are in the Recorded Decisions of [omissions.md](../omissions.md) and [duplicates.md](../duplicates.md), and in [10-decisions.md](../../10-decisions.md) (2026-11-08 One API by Context, Operation Names, Source Keys; 2026-11-10 SUP26 Re-review).

### Legacy Guard

An item returns to a row only if all three hold:

1. the rule keeps it;
2. a current catalog, judge problem or standard text named it (`OLD`, `97-Legacy` and legacy code never count; since 2026-12-11 only a contest source counts: `01-principles.md`, Completeness);
3. it comes back as a call to its owner, under a name that follows `02-structure.md` (Operation Names).

Implemented operations that the ledger keeps were re-classified under the rule only. Four of those keeps cited no source then; each has a contest source since 2026-12-15 ([00-scope-statements.md](00-scope-statements.md)): `Voronoi::adjacency` (JHUI), `convexPolyhedronIntersection` (NTNU), `BidirectionalFmIndex::count` and `RIndex::count` (CSES 2103).

### Held Items

An item whose source or name is still an open question is not added to its row. It waits in `omissions.md` (Open Questions), and its owner's plan note points there.

| Package | Held items | State on 2026-12-22 |
|---|---|---|
| DS04/DS05/DS06/DS47 | `LazySegmentTree` point combine | settled as `combine` (user decision 2026-12-22) |
| GR07/GR10/GR11 | `TwoSat::answerLexicographic` | open |
| MI18/MI34 | Miscellaneous row 29 `knapsack01`, whose conforming name is a legacy one | open |
| GE23 | `TriangleApprox::circumcircle` and `incircle`, removed names | settled as `circumcircleApprox` and `incircleApprox` (user decision 2026-11-14) |
| MI01/MI02 | `multisetPermutationCount`, a removed name | settled as `distinctPermutationCount` (user decision 2026-11-16) |

### Ownership of the Returned Operations

- **Lists of the New Rows:** the re-review gave its new planned rows their main operations only.
- **Later Changes:** restructure R3 cut these rows to the operations a contest source asks for ([00-scope-research.md](00-scope-research.md)), and later sweeps extended some of them, RE05 the last ([00-index-reread.md](00-index-reread.md)).
- **Completing a List:** the package that implements a row completes the list and confirms the semantics in its `/package` step 3, as for every planned row.
- **Packages That Share a Row:** a returned operation belongs to the package that has the row among its targets. MA53, MA54, GR76, MI35 and ST41 have changed rows only as support targets: they convert the default types of existing code and add none of these operations, so their plan entries name none.
- **Presets in an Advanced Header:** the one-problem presets of `02-Data Structures/014-segtreebeats.hpp` compose the row's own operations, so they stay in that row (Tier Rule, below).

### User Decisions on the Re-review

They date from 2026-11-10 (user decisions). These are recorded in `omissions.md`.

- **Rare Omissions:** omissions left out only as rare, one-catalog, low-value or of no contest use are re-read too. In `08-Python`, "low PyPy value" still counts as a reason.
- **GR13, GR27 and GR32:** their 2026-10-28/29 confirmations yield to the 2026-11-08 adoption.
- **CGAL Families:** the families the 2026-09-27 Geometry audit excluded return as planned Esoteric rows, owned by new research packages.
- **Open Questions:** item-level questions go to the ledgers' Open Questions, and the owning packages settle them.

### User Decisions at `/finish`

They date from 2026-11-10 (user decisions). These are recorded in `omissions.md`, `duplicates.md` (Rulings), `02-structure.md` (Tiers and Core Order) and `10-decisions.md`.

- **NetworkX Families:** the families left out of Graphs join planned row `097-network_measures.hpp`: communities, link analysis, similarity, summarization, small-world, structural holes, swaps and node classification.
- **CGAL Joins:** spatial Sorting, Polygon Repair, Snap Rounding and Interval Skip List stay joined to the planned rows that own their tasks:

  | CGAL family | Joins (current prefixes) |
  |---|---|
  | Spatial Sorting | `03-Geometry/028-spatial_index.hpp` |
  | Polygon Repair | `03-Geometry/030-polygon_boolean.hpp` |
  | Snap Rounding | `03-Geometry/033-linearrangement.hpp` |
  | Interval Skip List | `02-Data Structures/068-intervaltree.hpp`, as `IntervalTree::contains` |

  CGAL 2D mesh refinement joins `03-Geometry/045-constraineddelaunay.hpp` the same way.
- **Tier Rule:** where a one-problem item goes, now in `02-structure.md` (Tiers and Core Order).
- **Members:** a type's member beside a free function for the same operation is another context, so the wrapper stays (`duplicates.md`, Rulings); this settles `Plane3::distanceApprox`, the `DirichletSeries` prefix functions and `BitsetDP::shiftOr` (MI07 names the last).
- **Flags:** every flag that chooses between two operations goes to GR01/GR02's ask, under one ruling: GR01/GR02's `longest` and `lexicographic` flags, the MST `maximum` flags and `eulerianTrail`'s `lexicographic` flag.

## Results

### What Became of the Pending Items? (2026-11-10)

Before, `duplicates.md` held 176 rows in 98 package sections.

| Decision | Before | After |
|---|---|---|
| ask | 78 | 21 |
| keep | 52 | none (moved) |
| remove | 5 | 11 |
| remove (row only) | 41 | 52 |
| Rows | 176 | 84 |
| Package sections | 98 | 50 |

- **Keeps:** 112 keeps moved to "Kept by the Sweep" (151 lines there before, 263 now).

| Change | Items |
|---|---|
| Asks that stay (11) | among them C07 `Matrix(vector<T>, bool axis)` (an empty `v` changes the shape), MI28/MI29 `huffmanCost` and ST26 `count2D` |
| New asks, or keeps reopened as asks | C13 `steadyState`; ST11/ST25 `primitiveRoot` and `borderOccurrenceCounts`; GR01/GR02's flags; GR39/GR58/GR60/GR65 `complementShortestPath`; GR41/GR48/GR49/GR71 `minimumCostCycle`; GR50/GR53/GR54 `minimumHamiltonianCycle`; MA19 `wilsonBlock` |
| Row-only removals that became asks | MI07 `BitsetDP::shiftOr` (name only); MA14 `convexHullTrickDp`, `liChaoDp` |
| Ask to remove (6) | C07 vector products; C07 8-lane REDC, a second implementation of `Montgomery32` `mul8`/`red8`; PY04 `primePi`; PY08 `weightedChoice`; PY26/PY27 `floydPath`; PY10 `necklaceCountColors` |
| Ask to remove, row only (7) | C07 `solveReal`, `invReal`, `rankReal`; PY23/PY24/PY25 `setFalse`; PY28/PY45 `kthRootMod`; GR43 `planarEmbedding`; MI12 `StreamReservoir`; MI31 `alphabeticCodeLengths`; ST17/ST18/ST38/ST39 `injectiveRenamingMatch` |
| Remove (row only) turned keep (6 rows) | `Plane3::distanceApprox` and the Dirichlet prefix functions (members are another context); `circulantMultiply` and `toeplitzMultiply` (row 44 wrappers; SciPy `matmul_toeplitz`); `isIrreducibleModPrime` (a wrapper in another row); `latticeDeterminant` (row 35 lists `gramDeterminant`); MI04/MI05/MI06 `HashMap`, `HashSet`, dropped because row 19 already lacks them |
| Dropped rows | GR04/GR05/GR70's duplicate `EulerTour`; MI11/MI13's second `kWayMerge` keep, since MI04/MI05/MI06's keep covers rows 15 and 44 |
| Keep that stands | `/=(Matrix)`, because MATLAB `mrdivide` names it |

### What Became of the Removed Names? (2026-11-10)

All 25 commits were re-read through their `duplicates.md` diffs and their evidence documents' mappings, and every removed name stays removed. Three removals would return only under their removed names, which guard condition 3 forbids: `multisetPermutationCount` (MI01/MI02, held), `TriangleApprox::circumcircle` and `incircle` (GE23, held), and `dagLongestPaths` (GR01/GR02, in GR01/GR02's flag ask).

### What Became of the Omissions? (2026-11-10)

- **Read:** each folder's dated omission sections and Not adopted lists, plus the Mathematics research-decision sections. These are the about 470 entries the brief counts; the review counted about 490 bullets at HEAD.
- **Two Passes:** the second had no separate refutation round; R3's verdict on every planned operation has since taken its place.
  - The first pass read the composition, wrapper, one-liner, same-answer and one-problem reasons.
  - The second pass read the rare-type reasons.
- **Returned to Existing Rows:** 103 rows got 186 appended entries naming 248 operations, counted as new `missing:` names plus the names in entries appended to planned rows:

  | Folder | Operations | Rows |
  |---|---|---|
  | Data Structures | 68 | 24 |
  | Geometry | 32 | 15 |
  | Graphs | 42 | 19 |
  | Mathematics | 63 | 26 |
  | Miscellaneous | 32 | 11 |
  | Strings | 10 | 7 |
  | Python | 1 | 1 |

  - Every verified row became `partial`, with exactly the returned names after `missing:`.
  - A variant of an existing operation carries its qualifier there, for example `zeroOneBfs ({0, c} weights)`.
- **Reopened Packages:** 15 packages went from verified to `in-progress`: GE23, MI15/MI16/MI17, DS13/DS29, GR08, GR13/GR27/GR32, MA05, MA06/MA12, MA08, MA10, MI18/MI34, MI23, ST05, ST21/ST09, DS49 and MI32.
- **Package Notes:** each reopened package and 45 open ones got one note, "SUP26 re-review 2026-11-10: implement … in `NN-name.hpp`".
- **New Planned Esoteric Rows:** 25 rows, owned by 9 new packages, DS57/DS58/DS59/DS60/DS61, GE59/GE67/GE68, GE60/GE61/GE62, GE63/GE64, GE65/GE66, GR81/GR82/GR83, MA59/MA60/MA61/MA62, MI37/MI38, ST45/ST46:

  | Folder | New rows (current prefixes) |
  |---|---|
  | Data Structures | `070`–`074` |
  | Geometry | `068`–`076` (eight CGAL families and Grenander distance) |
  | Graphs | `095`–`097` |
  | Mathematics | `072`–`075` |
  | Miscellaneous | `057`–`058` |
  | Strings | `055`–`056` |

  Restructure R3 moved some of these rows, whole or in part, to the [backlog](../backlog.md).

- **False Handoffs:** these omissions were recorded as "another row owns it", but that row did not list them. Each now goes to that row: `coprimePairCount`, `harmonicNumberApprox`, `orConvolutionOnline`, `mixedEulerCircuit` and `inclusionTree`. The rest are open questions.
- **Rejected after Review:**
  - `offlineSetIntersection`: Miscellaneous row 22 owns it.
  - `GridDSU`: a grid vertex is `r * w + c`, an argument form.
  - `findPrimeFactor`: `pollardRhoBrent` with `isPrime` answers it.
  - `xnorConvolution`: the index complement of `xorConvolution`.
- **Renamed after Review:**

  | Proposed | Now |
  |---|---|
  | `divModFloor` | `divMod` (`divModFloor` again since MA01/MA02, user decision 2026-11-12) |
  | `onlineOrConvolution` | `orConvolutionOnline` |
  | `resistanceDistanceApprox` | `effectiveResistanceApprox` |
  | `allShortestPaths` | `shortestPathsAll` |
  | `lexicographicMaximumMatching` | `maximumMatchingLexicographic` |
  | `lexicographicVertexCover` | `konigVertexCoverLexicographic` |

  - Row 97's floating measures take `Approx`.
  - `ExtendedLiChaoTree` takes row 21's `addLine`, `addSegment` and `query`.
- **Folder Records:** each `Docs/00-notes.md` in 02–08 has a section "SUP26 Re-review 2026-11-10", one sentence naming the rows that gained operations; the rows hold the operations, and the items not returned keep their reasons. Returned items and their "returned by SUP26" markers left the folders' left-out lists (user decision 2026-11-22).
- **Source Keys:** `BOOST` and `SYMPY` joined the library key list in `09-sources.md`.

### What Did the Refutation Check Change? (2026-11-10)

- **Rejected as Forms:** `BipartiteMatching::fromGraph`, `IntervalSet::isSameInterval`, `IntervalSet::maxExcluded`, `discreteLogPositive`, `Affine2Approx::applyLine`.
- **Rejected for Lack of a Source:** `Timer::expiredEvery`, a sorted heap dump, `countXorPairsLess`, Beats `values`.
- **Rejected as Already Present:** `factorizeSpf` and `divisorsSpf`. Core `fromPowerSums`, `composeExp` and `coefOfRationalFps2` are already owned by Mathematics rows 14 and 40.
- **Moved to Another Owner:**
  - MovableDSU to row 65.
  - PointSetRangeMajority to row 16.
  - Beats `maxRight`/`minLeft` to `LazySegmentTreeBeats`.
  - IncrementalCentroid, GridDecrementalConnectivity and `cyclicBFlow` to Esoteric rows.
  - `countWalks` to Graphs row 53.
- **Corrected Names:** corrected to operation names, for example: `binSearchRealGeometric`, `coprimeFactorization`, `eisensteinNormCount`, `minimumPerimeterTriangleApprox`, `MaxFlow::minCutFewestEdges`.

## Feature-to-Test Map

Tests: none, as the brief says. Each part was checked as follows.

| Feature | Test | Oracle |
|---|---|---|
| Re-classification | A first pass per folder, then a refutation check of every proposed return and flip for four things: already present, same-context form, source seen, owner and name | Refutation verdicts; two `@reviewer` audits |
| Rare omissions and CGAL rows | A second pass | Two `@reviewer` audits |
| Row bookkeeping | Scratch scan: every `missing:` entry is balanced, appears in its row, and does not repeat an existing operation unless it carries a qualifier | No findings after the fixes |
| Counts | Ledger and row recounts from the files against `HEAD` | This document's counts; the second audit reproduced the ledger counts |
| Plan | `plan.py check` | ok |
| Names and links | `03-consistency.py` | No errors |

## Commands and Results

| Run | Result |
|---|---|
| `03-consistency.py` (2026-12-22, limits recheck) | errors [], `name_collisions` 5 |
| `plan.py check` (2026-12-22, limits recheck) | ok |
| `plan.py rank`, `render`, `check` (2026-11-10, re-review) | ok, 285 packages |
| `03-consistency.py` (2026-11-10, re-review) | no errors; its two reports below |
| Core defect probe, `g++ -std=c++20 -O2 -march=native`, with `ModInt<4294967291u>` (2026-11-10, re-review) | two faults, below |

- **`name_collisions`:** `name_collisions` lists 5. The four from SUP23 remain: `canonicalForm`, `distanceApprox` and `minimalPolynomial` on different argument types, and `primitiveRoot`, whose meanings SUP27 settles. The fifth is `polygonsIntersect`: row 17 takes polygons, row 30 takes a `MultiPolygon`.
- **`unsourced_rows`:** `unsourced_rows` lists Mathematics 43 and 56, keyless since before SUP23.
- **Core Defect Probe:** it found two faults:
  - `Matrix` `+=`, `-=` and scalar `*=` abort at `01-Core/07-modint.hpp:106` (exit 134).
  - The matrix product `*=` fails constant evaluation at `13-matrix.hpp:353`.

```bash
python3 '96-Local Testing/03-consistency.py'
python3 '00-Guidelines/13-Plan/plan.py' check
```

## Sources

| Source | Use |
|---|---|
| Each folder's `Docs/00-sources.md`, section "Fetched 2026-11-10 (SUP26 Re-review)" | The fetched pages |
| `Docs/00-sources.md` of `04-Graphs`, `06-Miscellaneous`, and `07-Strings`, section "Fetched 2026-12-22 (SUP26 Limits Recheck)" | The pages fetched on 2026-12-22 |
| SciPy `scipy.linalg.matmul_toeplitz` (<https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.matmul_toeplitz.html>) | It backs the `toeplitzMultiply` keep |

- **Missed Pages:** the second pass's Fetched lists had missed pages. The Source Check of 2026-11-22 filed Codeforces 703D, 522D and 220B (`02-Data Structures/Docs/00-sources.md`) and Luogu P7916 (`04-Graphs/Docs/00-sources.md`), and restructure R3 the maspypy flow files ([00-scope-statements.md](00-scope-statements.md)).
- **Limits Recheck:** the Limits recheck compared the first name of every operation in the rows the re-review created with the source records and filed or cited the six without one: `betweennessCentralityApprox`, `bondPercolation`, `effectiveResistanceApprox`, `unfriendlyPartition`, `strahlerNumber` and `sequenceToGraphAlignment`.
- **NetworkX:** the NetworkX operations without a contest source are in the backlog.

## Limits and Handoffs

- **C07 (Core, Fable):** `01-Core/13-matrix.hpp` recovers the modulus as `uint(int(T(-1))) + 1` in five places. `is_mint32` admits any 32-bit `ModInt`, so a modulus of 2^31 or more fails, as the probe under Commands and Results shows (follow-up on C07).
- **C14:** `SparseMatrixMini` (`01-Core/18-sparsematrixmini.hpp`) lacks its full type's `det`, `solveLin` and `pow` (follow-up on C14).
- **GR69:** the Gabow–Galil–Spencer–Tarjan arborescence was rejected without a measurement against `04-Graphs/025-directedmst.hpp` (follow-up on GR69).

## History

- 2026-11-10: SUP26 re-review in three stages wrote the ledgers, 103 rows, 25 new rows and 9 packages; two `@reviewer` audits (14 and 13 findings) were fixed or put to the user (6 decisions); plan check and consistency passed.
- 2026-12-22: Limits recheck (follow-up 1): the source gaps were closed by R3 and RE05, and ownership moved to Contracts. The six candidates still without an owner were searched in the catalog index and on the web: `digraphPeriod` (AtCoder ABC306 G) joined Graphs row 008, `shortestIntervalTransversal` (Codeforces 1227A) Miscellaneous row 009, `isAperiodic` and `transitiveClosureDag` were omitted as forms of `digraphPeriod` and `transitiveClosure`, and the rest stay in the backlog. RE05 had already judged the maspypy `other/` files and returned `composition_f_x_plus_1x` and `schroder` to Mathematics row 040. Mathematics row 050 names its per-coordinate bounds; three items were handed to C07, C14 and GR69. `@reviewer`: 8 findings, all fixed.
- 2026-12-26: written in the shape of Other Documents (SUP53).
