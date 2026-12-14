# Duplicate and Omission Re-Review 2026-11-10 (SUP26)

SUP26 re-reviewed three groups under `03-cpp.md` (One API per Operation), as widened on 2026-11-08:

- the pending items of [duplicates.md](../duplicates.md);
- the removals of the 25 `Pxxx: prune duplicates` commits;
- every omission recorded before 2026-11-08.

The decisions that bind it are in the Recorded Decisions of [omissions.md](../omissions.md) and [duplicates.md](../duplicates.md), and in [10-decisions.md](../../10-decisions.md) (2026-11-08 One API by Context, Operation Names, Source Keys; 2026-11-10 SUP26 Re-Review).

## Contracts

### Legacy Guard

An item returns to a row only if all three hold:

1. the rule keeps it;
2. a current catalog, judge problem or standard text names it (`OLD`, `97-Legacy` and legacy code never count);
3. it comes back as a call to its owner, under a name that follows `02-structure.md` (Operation Names).

Implemented operations that the ledger keeps were re-classified under the rule only. Limits lists the four keeps that cite no source.

### Held Items

An item whose source or name is still an open question is not added to its row. It waits in `omissions.md` (Open Questions), and its owner's plan note points there.

| Package | Held items |
|---|---|
| DS04/DS05/DS06/DS47 | `LazySegmentTree` point combine |
| GR07/GR10/GR11 | `TwoSat::answerLexicographic` |
| GR09 | `maxCostFlow`: adopted into row 20 on 2026-11-22 (user decision, source CF 884F; `omissions.md`, Recorded Decisions) |
| MI01/MI02, GE23, MI18/MI34 | `multisetPermutationCount`, `TriangleApprox::circumcircle`, `incircle` and Miscellaneous row 29 `knapsack01`: each conforming name is a removed or legacy one |

### User Decisions of 2026-11-10

**Re-review.** These are recorded in `omissions.md`.

- **Rare omissions.** Omissions left out only as rare, one-catalog, low-value or of no contest use are re-read too. In `08-Python`, "low PyPy value" still counts as a reason.
- **GR13, GR27 and GR32.** Their 2026-10-28/29 confirmations yield to the 2026-11-08 adoption.
- **CGAL families.** The families the 2026-09-27 Geometry audit excluded return as planned Esoteric rows, owned by new research packages.
- **Open questions.** Item-level questions go to the ledgers' Open Questions, and the owning packages settle them.

**`/finish`.** These are recorded in `omissions.md`, `duplicates.md` (Rulings), `02-structure.md` (Tiers and Core Order) and `10-decisions.md`.

- **NetworkX families.** The families left out of Graphs join planned row 97: communities, link analysis, similarity, summarization, small-world, structural holes, swaps and node classification.
- **CGAL joins.** Spatial Sorting, Polygon Repair, Snap Rounding and Interval Skip List stay joined to the planned rows that own their tasks:

  | CGAL family | Joins |
  |---|---|
  | Spatial Sorting | Geometry row 28 |
  | Polygon Repair | Geometry row 30 |
  | Snap Rounding | Geometry row 33 |
  | Interval Skip List | Data Structures row 68, as `IntervalTree::contains` |

  CGAL 2D mesh refinement joins Geometry row 45 the same way.
- **Tier rule.** A one-problem item that composes a row's own operations stays in that row. A standalone one goes to an Esoteric row.
- **Members.** A type's member beside a free function for the same operation is another context, so the wrapper stays. This settles `Plane3::distanceApprox`, the `DirichletSeries` prefix functions and `BitsetDP::shiftOr` (MI07 names the last).
- **Flags.** Every flag that chooses between two operations goes to GR01/GR02's ask, under one ruling: GR01/GR02's `longest` and `lexicographic` flags, the MST `maximum` flags and `eulerianTrail`'s `lexicographic` flag.

### Pending Ledger Items

Before, `duplicates.md` held 176 rows in 98 package sections.

| Decision | Before | After |
|---|---|---|
| ask | 78 | 21 |
| keep | 52 | none (moved) |
| remove | 5 | 11 |
| remove (row only) | 41 | 52 |
| Rows | 176 | 84 |
| Package sections | 98 | 50 |

- **Keeps.** 112 keeps moved to "Kept by the Sweep" (151 lines there before, 263 now).
- **Asks.**
  - 11 stay, including C07 `Matrix(vector<T>, bool axis)` (an empty `v` changes the shape), MI28/MI29 `huffmanCost` and ST26 `count2D`.
  - New asks, or keeps reopened as asks:
    - C13 `steadyState`;
    - ST11/ST25 `primitiveRoot` and `borderOccurrenceCounts`;
    - GR01/GR02's flags;
    - GR39/GR58/GR60/GR65 `complementShortestPath`;
    - GR41/GR48/GR49/GR71 `minimumCostCycle`;
    - GR50/GR53/GR54 `minimumHamiltonianCycle`;
    - MA19 `wilsonBlock`.
  - Two row-only removals became asks: MI07 `BitsetDP::shiftOr` (name only) and MA14 `convexHullTrickDp`, `liChaoDp`.
- **Ask to remove** (6):
  - C07 vector products;
  - C07 8-lane REDC, a second implementation of `Montgomery32` `mul8`/`red8`;
  - PY04 `primePi`;
  - PY08 `weightedChoice`;
  - PY26/PY27 `floydPath`;
  - PY10 `necklaceCountColors`.
- **Ask to remove (row only)** (7):
  - C07 `solveReal`, `invReal`, `rankReal`;
  - PY23/PY24/PY25 `setFalse`;
  - PY28/PY45 `kthRootMod`;
  - GR43 `planarEmbedding`;
  - MI12 `StreamReservoir`;
  - MI31 `alphabeticCodeLengths`;
  - ST17/ST18/ST38/ST39 `injectiveRenamingMatch`.
- **Remove (row only) to keep** (6 rows):
  - `Plane3::distanceApprox` and the Dirichlet prefix functions (members are another context);
  - `circulantMultiply` and `toeplitzMultiply` (row 44 wrappers; SciPy `matmul_toeplitz`);
  - `isIrreducibleModPrime` (a wrapper in another row);
  - `latticeDeterminant` (row 35 lists `gramDeterminant`);
  - MI04/MI05/MI06 `HashMap`, `HashSet`, which were dropped because row 19 already lacks them.
- **Dropped rows.**
  - GR04/GR05/GR70's duplicate `EulerTour`.
  - MI11/MI13's second `kWayMerge` keep: MI04/MI05/MI06's keep covers rows 15 and 44.
- **Keep stands.** The recorded keep `/=(Matrix)` stands, because MATLAB `mrdivide` names it.

### Prune Removals

- All 25 commits were re-read through their `duplicates.md` diffs and their evidence documents' mappings.
- Every removed name stays removed.
- Three removals would return only under their removed names, which guard condition 3 forbids:
  - `multisetPermutationCount` (MI01/MI02, held);
  - `TriangleApprox::circumcircle`, `incircle` (GE23, held);
  - `dagLongestPaths` (GR01/GR02), in GR01/GR02's flag ask.

### Omissions

- **Read.** Each folder's dated omission sections and Not adopted lists, plus the Mathematics research-decision sections. These are the about 470 entries the brief counts; the review counted about 490 bullets at HEAD.
- **Two passes.**
  - The first pass read the composition, wrapper, one-liner, same-answer and one-problem reasons.
  - The second pass read the rare-type reasons.
- **Returned to existing rows.** 103 rows got 186 appended entries naming 248 operations, counted as new `missing:` names plus the names in entries appended to planned rows:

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
- **Reopened packages.** 15 packages went from verified to `in-progress`: GE23, MI15/MI16/MI17, DS13/DS29, GR08, GR13/GR27/GR32, MA05, MA06/MA12, MA08, MA10, MI18/MI34, MI23, ST05, ST21/ST09, DS49 and MI32.
- **Package notes.** Each reopened package and 45 open ones got one note, "SUP26 re-review 2026-11-10: implement … in `NN-name.hpp`".
- **New planned Esoteric rows.** 25 rows, owned by 9 new packages, DS57/DS58/DS59/DS60/DS61, GE59/GE67/GE68, GE60/GE61/GE62, GE63/GE64, GE65/GE66, GR81/GR82/GR83, MA59/MA60/MA61/MA62, MI37/MI38, ST45/ST46:

  | Folder | New rows |
  |---|---|
  | Data Structures | 70–74 |
  | Geometry | 68–76 (eight CGAL families and Grenander distance) |
  | Graphs | 95–97 |
  | Mathematics | 72–75 |
  | Miscellaneous | 57–58 |
  | Strings | 55–56 |

- **False handoffs.** These omissions were recorded as "another row owns it", but that row did not list them. Each now goes to that row: `coprimePairCount`, `harmonicNumberApprox`, `orConvolutionOnline`, `mixedEulerCircuit` and `inclusionTree`. The rest are open questions.
- **Rejected after review.**
  - `offlineSetIntersection`: Miscellaneous row 22 owns it.
  - `GridDSU`: a grid vertex is `r * w + c`, an argument form.
  - `findPrimeFactor`: `pollardRhoBrent` with `isPrime` answers it.
  - `xnorConvolution`: the index complement of `xorConvolution`.
- **Renamed after review.**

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
- **Folder records.**
  - Each `Docs/00-notes.md` in 02–08 has a section "SUP26 Re-Review 2026-11-10". Since the 2026-11-22 `/tidy` it is one sentence per folder naming the rows that gained operations; the rows hold the operations, and the items not returned keep their reasons.
  - The `/tidy` of 2026-11-22 deleted every returned item from the folders' "left out" and Not adopted lists, together with the "returned by SUP26" markers that 37 notes bullets and the Graphs `Docs/00-sources.md` list carried (user decision 2026-11-22).
- **Source keys.** `BOOST` and `SYMPY` joined the library key list in `09-sources.md`.

## Feature-to-Test Map

Tests: none, as the brief says. Each part was checked as follows.

| Part | Check | Oracle |
|---|---|---|
| Re-classification | 11 first-pass agents, each read-only and covering one folder; then 5 refutation agents on every proposed return and flip, checking four things: already present, same-context form, source seen, owner and name | Refutation verdicts; two `@reviewer` audits |
| Rare omissions and CGAL rows | 6 second-pass agents | Two `@reviewer` audits |
| Row bookkeeping | Scratch scan: every `missing:` entry is balanced, appears in its row, and does not repeat an existing operation unless it carries a qualifier | No findings after the fixes |
| Counts | Ledger and row recounts from the files against `HEAD` | This document's counts; the second audit reproduced the ledger counts |
| Plan | `plan.py check` | ok |
| Names and links | `03-consistency.py` | No errors |

What the refutation agents changed:

- **Rejected as forms:** `BipartiteMatching::fromGraph`, `IntervalSet::isSameInterval`, `IntervalSet::maxExcluded`, `discreteLogPositive`, `Affine2Approx::applyLine`.
- **Rejected for lack of a source:** `Timer::expiredEvery`, a sorted heap dump, `countXorPairsLess`, Beats `values`.
- **Rejected as already present:** `factorizeSpf` and `divisorsSpf`. Core `fromPowerSums`, `composeExp` and `coefOfRationalFps2` are already owned by Mathematics rows 14 and 40.
- **Moved to another owner:**
  - MovableDSU to row 65.
  - PointSetRangeMajority to row 16.
  - Beats `maxRight`/`minLeft` to `LazySegmentTreeBeats`.
  - IncrementalCentroid, GridDecrementalConnectivity and `cyclicBFlow` to Esoteric rows.
  - `countWalks` to Graphs row 53.
- **Corrected to Operation names**, for example: `binSearchRealGeometric`, `coprimeFactorization`, `eisensteinNormCount`, `minimumPerimeterTriangleApprox`, `MaxFlow::minCutFewestEdges`.

## Commands and Results (2026-11-10)

- `python3 '00-Guidelines/13-Plan/plan.py' rank`, `render`, `check`: ok, 285 packages.
- `python3 '96-Local Testing/03-consistency.py'`: no errors.
  - `name_collisions` lists 5. The four from SUP23 remain: `canonicalForm`, `distanceApprox` and `minimalPolynomial` on different argument types, and `primitiveRoot`, whose meanings SUP27 settles. The fifth is `polygonsIntersect`: row 17 takes polygons, row 30 takes a `MultiPolygon`.
  - `unsourced_rows` lists Mathematics 43 and 56, keyless since before SUP23.
- Core defect probe, `g++ -std=c++20 -O2 -march=native`, with `ModInt<4294967291u>`:
  - `Matrix` `+=`, `-=` and scalar `*=` abort at `01-Core/05-modint.hpp:106` (exit 134);
  - the matrix product `*=` fails constant evaluation at `10-matrix.hpp:353`.

## Sources

- The fetched pages are in each folder's `Docs/00-sources.md`, section "Fetched 2026-11-10 (SUP26 Re-Review)".
- SciPy `scipy.linalg.matmul_toeplitz` (<https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.matmul_toeplitz.html>) backs the `toeplitzMultiply` keep.

## Limits and Handoffs

### Limits

- **Pass-two sources.** Pass two had no separate refutation round. Its Fetched lists miss some pages its returns cite: the NetworkX centrality, rich-club and d-separation pages, the maspypy flow files, the Miscellaneous row 57 files, CF 703D, 522D and 220B, and Luogu P7916. Earlier sweeps cite some of them. The owning packages' completeness research fetches and re-checks each one.
- **Main operations only.** These rows carry main operations only:
  - the CGAL rows (Geometry 68–76);
  - the NetworkX rows (Graphs 97);
  - the one-problem rows (Data Structures 71–74, Graphs 95).

  Their packages' step 3 completes the lists and confirms the semantics, for example `GreedySubtractSegmentTree` and the Geometry 70–72 types.
- **Keeps that cite no source.** `Voronoi::adjacency`, `convexPolyhedronIntersection`, `BidirectionalFmIndex::count` and `RIndex::count` are existing keeps. Their owners cite a source or fold them in when they next run.
- **Secondary owners.** MA53, MA54 and GR76/MI35/ST41 own minis or shared support targets of changed rows and carry no SUP26 note. The full row's owner implements first.
- **Unrecorded candidates.** These were found but never recorded as omissions. They go to restructure R3's backlog with their leads (user decision 2026-12-12; no separate sweep), where SUP38 put them (2026-12-15, [backlog.md](../backlog.md)):
  - NetworkX `is_aperiodic`, `dag_to_branching`, `colliders`, `v_structures`, `transitive_closure_dag`;
  - the maspypy `other/` files, `composition_f_x_plus_1x` and `schroder`;
  - the shortest and thinnest-strip transversals.

### Handoffs

Each handoff below is also in its package's plan note.

- **C07** (Core, Fable): `10-matrix.hpp` recovers MOD as `uint(int(T(-1))) + 1` at lines 127, 295, 306, 353 and 659. `is_mint32` admits any 32-bit ModInt, so MOD ≥ 2^31 fails as the probe shows.
- **SUP27** (renames):
  - Its Core `invReal`, `rankReal` and `solveReal` items are now remove (row only) in C07's section.
  - New renames:
    - `triangulateSimple` → `triangulatePolygon`;
    - `euclideanMstDense` → `euclideanMstQuadratic`;
    - `frechetMatching` → `continuousFrechetWitness`;
    - the `Int` suffix of `orient2dInt` and `incircleInt`;
    - `weightedBlossomDense`/`Sparse` and `gabowWeightedMatching` → `maximumWeightMatching`, `…Dense`, `…Gabow`;
    - Graphs row 35's `weighted…Clustering` prefixes, `weightedAverageClustering` included;
    - `globalMinCutFromExtremeSets`;
    - `composedSumArithmetic` → `composedSumExact`;
    - `count2D` → `match2DCount`;
    - Core `rref<1>` beside BitMatrix `ref`;
    - Strings row 26 `squares (all occurrences)` → `squaresAll`;
    - row 41's second `deBruijnSequence`;
    - the `08-Python` `_02` and `_48` names, and `_38` `bsgs`/`exBsgs`.
  - New word clashes: `primitiveRoot` (Strings 27 against Mathematics 11), `isSquareFree` and `incircle`.
- **Stale records**, each in its owner's plan note:
  - C04: `01-Core/Docs/07-infint.md` says `nextPrime`/`prevPrime` have no owner.
  - C14: `SparseMatrixMini` lacks `det`, `solveLin` and `pow`.
  - MA34: Mathematics row 50 lacks the "(per-coordinate bounds)" note.
- **Folder notes only:**
  - Data Structures row 14 holds one-problem presets in an Advanced header.
  - Gabow–Galil–Spencer–Tarjan arborescence is unmeasured against Graphs row 25.

## History

- 2026-11-10: SUP26 re-review: 22 read-only agents in three stages wrote the ledgers, 103 rows, 25 new rows and 9 packages; two `@reviewer` audits (14 and 13 findings) were fixed or put to the user (6 decisions); plan check and consistency passed.
