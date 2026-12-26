# Package Ids before Restructure R2 — 2026-12-14

A package is a unit of planned work with an id, such as `DS27`. Older packages had other ids, such as `P001`. This table gives the id that replaced each old one at that time. Open it when a commit message, a branch, or an old note names an id made of `P` and a number. The packages themselves stand in the [plan](../13-Plan/00-index.md).

## About This Record

- **Before R2:** until restructure R2 (package SUP37; [10-decisions.md](../10-decisions.md), 2026-12-11 Library and Plan Restructure, One Kind of Package) the plan had two kinds of ids: packages `P001`–`P352`, each running one or more batches (`C03`, `DS27`, `SUP19`).
- **What R2 Did:** it made each batch a package under its batch id and rewrote every tracked reference once.
  - An old package with one batch became that batch.
  - One with several became the batch its context named (a batch id or a header of that batch on the same line, the evidence document's own header, the heading above, or, for a live hand-off, the batch holding the open work), else all its batches joined by slashes (`GE05/GE27/GE44`).
- **Untracked Text:** commit messages, branch names and other untracked text keep the old ids; this table decodes them.
- **Missing Ids:** those missing below never reached the final plan: `P080` (retired with chain dynamic DP, 2026-10-18) and `P288` (dropped by R1, 2026-12-14); `P900` and higher are test fixtures.
- **Deleted Packages:** packages deleted after R2 keep their ids in `retired` of [packages.json](../13-Plan/packages.json), never reused.

| Old package | Label | Batches (packages since R2) |
|---|---|---|
| P001 | Contest testing pipeline and reusable generators/checkers | SUP01 |
| P002 | 01-Core — template, debug, bitset | C01, C15 |
| P003 | Refresh and check the standalone contest template | SUP05 |
| P004 | 01-Core — barrett, montgomery | C02 |
| P005 | 01-Core — full and mini modular-integer families | C03, C16 |
| P006 | 02-Data Structures — dsu, fenwick, segmenttree, sparsetable, prefix sum, sqrt decomposition, ordered set, monotone stack | DS01, DS02 |
| P007 | 03-Geometry — point, line segment, polygon, convexhull | GE01 |
| P008 | 03-Geometry — closestpair, circle, rotatingcalipers, coordinate transform | GE02 |
| P009 | 03-Geometry — triangle | GE23 |
| P010 | 04-Graphs — graph, traversal, toposort, dsu, shortest path, mst | GR01, GR02 |
| P011 | 04-Graphs — lca, scc, bridges articulation, euleriantrail, functionalgraph | GR03, GR26 |
| P012 | 05-Mathematics — mod arithmetic, search algorithms, equation solvers, sieve algorithms, combinatorics, segmentedsieve | MA01, MA02 |
| P013 | 06-Miscellaneous — random, customhash, compression, bit operations, permutation | MI01, MI02 |
| P014 | 06-Miscellaneous — sequence algorithms, interval algorithms, offline queries, sorting selection | MI03, MI14 |
| P015 | 06-Miscellaneous — enumeration, knapsack, cyclefinding | MI15, MI16, MI17 |
| P016 | 07-Strings — prefixfunction, z, stringhash, trie, manacher, runlength | ST01, ST02, ST19 |
| P017 | 07-Strings — aho, suffixarray, palindrome queries | ST03 |
| P018 | 01-Core — infint | C04 |
| P019 | 01-Core — infintmini, rational | C05, C06 |
| P020 | 01-Core — matrix | C07 |
| P021 | 01-Core — matrixmini | C08 |
| P022 | 01-Core — bitmatrix, bitmatrixmini | C09, C10 |
| P023 | 01-Core — sparsematrix | C13 |
| P024 | 01-Core — sparsematrixmini | C14 |
| P025 | 01-Core — poly | C11 |
| P026 | 01-Core — polymini | C12 |
| P027 | 02-Data Structures — fenwick tree advanced, monoids, lazysegmenttree, dynamicsegmenttree, interval set | DS04, DS05, DS06, DS47 |
| P028 | 02-Data Structures — segtreebeats, segment tree 2d, mergesorttree, aggregation queue | DS07, DS08, DS26 |
| P029 | 02-Data Structures — waveletmatrix, treap, heap deque | DS09, DS10, DS48 |
| P030 | 02-Data Structures — persistentsegmenttree | DS23 |
| P031 | 02-Data Structures — balanced bst | DS24 |
| P032 | 02-Data Structures — lichao, convexhulltrick, radixheap, static range queries, xorbasis | DS11, DS27, DS28, DS50 |
| P033 | 02-Data Structures — trie, cartesiantree, disjointsparsetable, offline rectangle queries | DS13, DS29 |
| P034 | 02-Data Structures — sqrttree, persistentarray, rollbackdsu, persistentdsu, offline deletion | DS30, DS31, DS03, DS51 |
| P035 | 02-Data Structures — weighteddsu, fastset, dsu extensions | DS25, DS32, DS52 |
| P036 | 03-Geometry — halfplaneintersection, minkowskisum, circle polygon, polygon distance | GE03, GE24, GE25 |
| P037 | 03-Geometry — segment union, minimumenclosingcircle, convex polygon query, lattice geometry, fixed radius queries | GE05, GE27, GE44 |
| P038 | 03-Geometry — convex hull updates | GE28 |
| P039 | 03-Geometry — circleunion, geometric median, spherical geometry | GE10, GE30, GE18 |
| P040 | 03-Geometry — spatial index | GE17 |
| P041 | 03-Geometry — point set queries | GE32 |
| P042 | 04-Graphs — all pairs shortest path, shortest path advanced, tree algorithms, hld, levelancestor | GR04, GR05, GR70 |
| P043 | 04-Graphs — twosat, matching bipartite, assignment, dominatortree | GR07, GR10, GR11 |
| P044 | 04-Graphs — max flow | GR08 |
| P045 | 04-Graphs — min cost flow | GR09 |
| P046 | 04-Graphs — matching general | GR25 |
| P047 | 04-Graphs — directedmst, dynamic connectivity, blockcuttree, path cover | GR69, GR12, GR28 |
| P048 | 04-Graphs — cycle basis, planar graph, flow with demands, subgraph enumeration | GR13, GR27, GR32 |
| P049 | 04-Graphs — chordalgraph, edge coloring, graph closure | GR30, GR31, GR34 |
| P050 | 04-Graphs — stablematching, graphicalsequence, reachability, cactusgraph | GR35, GR36, GR37, GR38 |
| P051 | 04-Graphs — graph decomposition, implicit graph, differenceconstraints, graph connectivity | GR39, GR58, GR60, GR65 |
| P052 | 05-Mathematics — primality factorization, multiplicative functions, modinverse, crt | MA03, MA04 |
| P053 | 05-Mathematics — discrete log root | MA05 |
| P054 | 05-Mathematics — combinatorics advanced, modular power towers, lattice paths | MA26, MA41, MA52 |
| P055 | 05-Mathematics — convolution, transform algorithms | MA06, MA12 |
| P056 | 04-Graphs — centroiddecomposition, treeisomorphism | GR06 |
| P057 | 05-Mathematics — polynomial algorithms, linear recurrence | MA07 |
| P058 | 05-Mathematics — linear algebra | MA08 |
| P059 | 05-Mathematics — numerical methods, integer roots | MA09 |
| P060 | 05-Mathematics — floorsum, josephus, continued fraction | MA10 |
| P061 | 05-Mathematics — interpolation, matrixtree | MA11 |
| P062 | 05-Mathematics — game theory, probability | MA13 |
| P063 | 05-Mathematics — optimization | MA14 |
| P064 | 05-Mathematics — simplex | MA27 |
| P065 | 05-Mathematics — polynomial roots | MA29 |
| P066 | 06-Miscellaneous — smalltolarge, hilbertorder, randomized algorithms, hash families, parallelbinarysearch, cdq | MI04, MI05, MI06 |
| P067 | 02-Data Structures — range query offline | DS12 |
| P068 | 06-Miscellaneous — bitset optimization, contestallocator, memoization | MI07 |
| P069 | 06-Miscellaneous — exactcover | MI08 |
| P070 | 06-Miscellaneous — satsolver | MI09 |
| P071 | 06-Miscellaneous — calendar time, encoding | MI10 |
| P072 | 06-Miscellaneous — knapsack advanced, kbest enumeration, fractional programming | MI18, MI34 |
| P073 | 06-Miscellaneous — meetinthemiddle, digitdp, subset dp, profile dp, interval dp, bracket sequences | MI19, MI20, MI21, MI22, MI33 |
| P074 | 04-Graphs — steiner tree | GR33 |
| P075 | 06-Miscellaneous — slope trick | MI23 |
| P076 | 06-Miscellaneous — state space search, game search | MI24, MI25 |
| P077 | 06-Miscellaneous — expression parser | MI26 |
| P078 | 06-Miscellaneous — heuristic optimization | MI27 |
| P079 | 06-Miscellaneous — scheduling, optimal merge | MI28, MI29 |
| P081 | 07-Strings — suffixautomaton, sais, editdistance | ST04, ST06, ST33 |
| P082 | 07-Strings — suffixtree | ST05 |
| P083 | 07-Strings — palindromictree, lyndon, minrotation, lcs | ST07, ST34 |
| P084 | 07-Strings — string matching, bitap, subsequence automaton, bwt | ST08, ST20, ST23 |
| P085 | 07-Strings — wildcardmatching, lexicographic queries, dynamicstringhash | ST21, ST09 |
| P086 | 07-Strings — regular language, radixtrie, onlinez | ST35, ST22, ST24 |
| P087 | 07-Strings — runs | ST10 |
| P088 | 07-Strings — string periodicity, multiple string, string reconstruction | ST11, ST25 |
| P089 | 07-Strings — multidimensional matching | ST26 |
| P090 | 08-Python — search, number theory, combinatorics, sequences, pypy idioms | PY01, PY40 |
| P091 | 08-Python — dsu, fenwick, segmenttree, sparsetable, heaps | PY02, PY20, PY41 |
| P092 | 08-Python — graph | PY03 |
| P093 | 08-Python — strings | PY17 |
| P094 | 08-Python — geometry, geometry advanced | PY18, PY43 |
| P095 | 08-Python — dp | PY19 |
| P096 | 08-Python — prime factor | PY04 |
| P097 | 08-Python — flow, matching | PY34, PY35 |
| P098 | 08-Python — tree, rollback, persistent, bitset, wavelet matrix | PY05, PY36, PY38, PY44 |
| P099 | 08-Python — polynomial, matrix | PY06, PY37 |
| P100 | 08-Python — trie, aho, suffix, eertree, lyndon | PY07, PY42 |
| P101 | 08-Python — offline, randomized | PY08 |
| P102 | 08-Python — lazysegmenttree, ordered multiset, sqrt decomposition, interval map | PY12, PY21, PY48 |
| P103 | 08-Python — line envelope, dp optimization | PY22, PY39 |
| P104 | 08-Python — twosat, lowlink, eulertrail | PY23, PY24, PY25 |
| P105 | 08-Python — shortest paths, mincostflow | PY26, PY27 |
| P106 | 08-Python — number theory advanced, rational | PY28, PY45 |
| P107 | 08-Python — transform algorithms | PY29 |
| P108 | 08-Python — state search, functionalgraph | PY30, PY32 |
| P109 | 08-Python — geometry float | PY31 |
| P110 | 08-Python — dp advanced, game theory | PY33, PY46 |
| P111 | 02-Data Structures — lct | DS14 |
| P112 | 02-Data Structures — eulertourtree | DS15 |
| P113 | 02-Data Structures — toptree | DS16 |
| P114 | 02-Data Structures — succinctbitvector, succincttree, vanemdeboas, matroid oracle | DS17, DS18, DS21 |
| P115 | 02-Data Structures — rangetree, kineticheap, persistentqueue, ordermaintenance | DS22, DS20, DS33, DS53 |
| P116 | 02-Data Structures — retroactivequeue | DS19 |
| P117 | 02-Data Structures — persistentheap, rangeparallelunionfind, rangemode | DS34, DS38, DS39 |
| P118 | 04-Graphs — kshortestwalks | GR29 |
| P119 | 02-Data Structures — dynamicbitvector | DS35 |
| P120 | 02-Data Structures — dynamic wavelet | DS36 |
| P121 | 02-Data Structures — sortablesegmenttree | DS37 |
| P122 | 02-Data Structures — linearrmq, commonintervaltree | DS40, DS41 |
| P123 | 02-Data Structures — pqtree | DS42 |
| P124 | 02-Data Structures — fingertree | DS43 |
| P125 | 02-Data Structures — persistent bst | DS44 |
| P126 | 02-Data Structures — range sequence queries | DS45 |
| P127 | 02-Data Structures — succinct sequence | DS46 |
| P128 | 03-Geometry — exact predicates | GE11 |
| P129 | 03-Geometry — segmentintersection | GE04 |
| P130 | 03-Geometry — polygontriangulation | GE26 |
| P131 | 03-Geometry — circle constructions, linearrangement, visibilitypolygon | GE29, GE16, GE34 |
| P132 | 03-Geometry — geometry3d | GE31 |
| P133 | 03-Geometry — polygon boolean | GE06 |
| P134 | 03-Geometry — delaunay | GE07 |
| P135 | 03-Geometry — manhattan geometry, geometricmst, voronoi | GE09, GE08 |
| P136 | 03-Geometry — pointlocation | GE33 |
| P137 | 03-Geometry — convexhull3d | GE12 |
| P138 | 03-Geometry — halfspaceintersection3d | GE13 |
| P139 | 03-Geometry — visibilitygraph, kinetic geometry, geometric duality | GE14, GE19, GE20 |
| P140 | 03-Geometry — randomizedlp | GE15 |
| P141 | 03-Geometry — algebraic geometry | GE22 |
| P142 | 03-Geometry — constraineddelaunay | GE35 |
| P143 | 03-Geometry — weighted voronoi | GE36 |
| P144 | 03-Geometry — minimumwidthannulus | GE21 |
| P145 | 03-Geometry — delaunay3d | GE37 |
| P146 | 03-Geometry — polygonoffset | GE38 |
| P147 | 03-Geometry — minimumenclosingellipse | GE39 |
| P148 | 03-Geometry — alphashape | GE40 |
| P149 | 03-Geometry — polyhedron boolean | GE41 |
| P150 | 03-Geometry — curve distance | GE42 |
| P151 | 03-Geometry — dynamicconvexhull | GE43 |
| P152 | 04-Graphs — gomoryhutree, stoerwagner, maximumclique, minimummeancycle | GR14, GR16, GR23 |
| P153 | 04-Graphs — matroidintersection | GR15 |
| P154 | 04-Graphs — treedecomposition | GR17 |
| P155 | 04-Graphs — lct, sensitivity analysis, temporal graph, maximumdensitysubgraph | GR18, GR21, GR24 |
| P156 | 04-Graphs — graph isomorphism | GR20 |
| P157 | 04-Graphs — kshortestsimplepaths | GR40 |
| P158 | 04-Graphs — stnumbering, coloring exact, cycle enumeration, feedback set | GR41, GR48, GR49, GR71 |
| P159 | 04-Graphs — triconnectivity | GR42 |
| P160 | 04-Graphs — planarity | GR43 |
| P161 | 04-Graphs — fully dynamic connectivity | GR44 |
| P162 | 04-Graphs — weightedblossom | GR45 |
| P163 | 04-Graphs — gabowmatching | GR22 |
| P164 | 04-Graphs — costscalingflow | GR46 |
| P165 | 04-Graphs — networksimplex | GR47 |
| P166 | 04-Graphs — tjoin, minimumcyclebasis, hamiltonian | GR50, GR53, GR54 |
| P167 | 04-Graphs — incrementalscc | GR51 |
| P168 | 04-Graphs — dynamicmst | GR52 |
| P169 | 04-Graphs — threeedgecomponents, minimumdiameterspanningtree, tree ordering | GR55, GR56, GR62 |
| P170 | 04-Graphs — dynamicstarmincut | GR57 |
| P171 | 04-Graphs — structured graph, graph class recognition | GR59, GR72 |
| P172 | 04-Graphs — grouplabeledshortestpath | GR61 |
| P173 | 04-Graphs — rankedmatching, stableroommates, extremevertexsets | GR63, GR64, GR67 |
| P174 | 04-Graphs — skew symmetric flow | GR66 |
| P175 | 04-Graphs — dynamictreedp | GR68 |
| P176 | 05-Mathematics — summatory functions | MA15 |
| P177 | 05-Mathematics — dirichlet series | MA16 |
| P178 | 05-Mathematics — modular square roots, quadratic congruence | MA17 |
| P179 | 05-Mathematics — lattice reduction | MA24 |
| P180 | 05-Mathematics — integer factor advanced | MA18 |
| P181 | 05-Mathematics — fastfactorial, bernoulli | MA19 |
| P182 | 05-Mathematics — special functions | MA25 |
| P183 | 05-Mathematics — generating functions | MA28 |
| P184 | 05-Mathematics — padic arithmetic, rationalreconstruction | MA20 |
| P185 | 05-Mathematics — finite fields | MA21 |
| P186 | 05-Mathematics — determinant advanced | MA22 |
| P187 | 05-Mathematics — contourintegral | MA23 |
| P188 | 05-Mathematics — polynomial factorization | MA30 |
| P189 | 05-Mathematics — nimber | MA31 |
| P190 | 05-Mathematics — combinatorial linear algebra | MA32 |
| P191 | 04-Graphs — graph counting | GR19 |
| P192 | 05-Mathematics — integer linear algebra | MA33 |
| P193 | 05-Mathematics — multivariate polynomial | MA34 |
| P194 | 05-Mathematics — polynomial matrix | MA35 |
| P195 | 05-Mathematics — relaxed convolution, semiring convolution | MA36, MA37 |
| P196 | 05-Mathematics — discrete log advanced, quadratic integer, zero sum | MA38, MA42, MA44 |
| P197 | 05-Mathematics — floor sum polynomial | MA39 |
| P198 | 05-Mathematics — coding theory | MA40 |
| P199 | 05-Mathematics — partizan games | MA43 |
| P200 | 05-Mathematics — tableau algorithms, convolution specialized, set power series | MA45, MA50, MA51 |
| P201 | 05-Mathematics — algebraic numbers | MA46 |
| P202 | 05-Mathematics — multiprecision float | MA48 |
| P203 | 05-Mathematics — ball arithmetic | MA47 |
| P204 | 05-Mathematics — group algorithms | MA49 |
| P205 | 06-Miscellaneous — rollback framework, persistentallocator, external memory | MI11, MI13 |
| P206 | 06-Miscellaneous — probabilistic sketches, streaming algorithms, derandomization | MI12 |
| P207 | 06-Miscellaneous — alphabetic tree | MI31 |
| P208 | 07-Strings — onlinesuffixtree | ST12 |
| P209 | 07-Strings — dynamicaho, approximate matching, palindrome advanced | ST13, ST37, ST16 |
| P210 | 07-Strings — dynamicsuffixarray | ST36 |
| P211 | 07-Strings — compressed text index | ST14 |
| P212 | 07-Strings — grammar compression | ST15 |
| P213 | 07-Strings — stringisomorphism, debruijn, zivlempel, linear string algorithms, combinatorial words | ST17, ST18, ST38, ST39 |
| P214 | 07-Strings — dynamic suffix automaton | ST27 |
| P215 | 07-Strings — dynamicpalindrome | ST28 |
| P216 | 07-Strings — rindex | ST29 |
| P217 | 07-Strings — dynamiclce | ST30 |
| P218 | 07-Strings — semilocallcs | ST31 |
| P219 | 07-Strings — historical string matching | ST32 |
| P220 | 08-Python — exact geometry | PY09 |
| P221 | 08-Python — succinct, fmindex | PY13, PY14 |
| P222 | 08-Python — algebraic, combinatorial species | PY10 |
| P223 | 08-Python — sat, exact cover, approximation, sketches | PY15, PY16 |
| P224 | Whole-library test-runner, aggregate and build integration audit | SUP02 |
| P225 | Online solution coverage and expansion audit | SUP03 |
| P226 | Curated notebook, contest notes and printable-build audit | SUP04 |
| P227 | 02-Data Structures — hashmap, sortedlist | DS49 |
| P228 | 03-Geometry — ham sandwich | GE45 |
| P229 | 06-Miscellaneous — timer, interactive, grid utilities | MI32 |
| P230 | 08-Python — graph advanced | PY47 |
| P231 | Memory-capped test execution and Compact-alternative rule | SUP06 |
| P232 | 07-Strings — weightedancestor | ST40 |
| P233 | 03-Geometry — circle placement | GE46 |
| P234 | 03-Geometry — enclosing shapes | GE47 |
| P235 | 03-Geometry — rectangle depth | GE48 |
| P236 | 03-Geometry — kgon klink | GE49 |
| P237 | 03-Geometry — wordram geometry | GE50 |
| P238 | Header dependency graph, include-derived prerequisites and notebook dependency selection | SUP07 |
| P239 | Documentation site generator, header pages and dependency charts | SUP08 |
| P240 | Site articles and practice lists: 01-Core | SUP09 |
| P241 | Site articles and practice lists: 02-Data Structures | SUP10 |
| P242 | Site articles and practice lists: 03-Geometry | SUP11 |
| P243 | Site articles and practice lists: 04-Graphs | SUP12 |
| P244 | Site articles and practice lists: 05-Mathematics | SUP13 |
| P245 | Site articles and practice lists: 06-Miscellaneous | SUP14 |
| P246 | Site articles and practice lists: 07-Strings | SUP15 |
| P247 | Parallel test runner and integration build | SUP16 |
| P248 | 04-Graphs — tree path kth | GR73 |
| P249 | 04-Graphs — planar separator, dynamic fundamental cut | GR74, GR75 |
| P250 | Repository portability and contribution workflow | SUP17, SUP18, SUP19 |
| P251 | Mutation testing of the testers | SUP20 |
| P252 | Mutation testing in every package | SUP21 |
| P253 | Symbol extractor (grab), extraction harness and mini-first checks | SUP22 |
| P254 | Completeness re-review of verified rows under the 2026-11-05 priority | SUP23 |
| P255 | 01-Core — modintmini parity | C17 |
| P256 | 01-Core — infintmini parity | C18 |
| P257 | 01-Core — polymini parity | C19 |
| P258 | 01-Core — short aliases to minis | C20 |
| P259 | 05-Mathematics — mini-first retrofit of the factorization family | MA53 |
| P260 | 05-Mathematics — mini-first retrofit of the modint and polynomial dependents | MA54 |
| P261 | 03-Geometry — mini-first retrofit | GE51 |
| P262 | Mini-first retrofit — graphs, miscellaneous, strings | GR76, MI35, ST41 |
| P263 | Concept search in grab (--find over inventory rows) | SUP24 |
| P264 | 02-Data Structures — intervaltree | DS55 |
| P265 | 02-Data Structures — dynamicrlestring, binarygrouping | DS54, DS56 |
| P266 | 03-Geometry — disk hull, point set symmetry | GE55, GE56 |
| P267 | 03-Geometry — segment intersection optimal, geometric spanners | GE52, GE54 |
| P268 | 03-Geometry — convexdecomposition3d, polyhedral geodesic, convexhulld | GE53, GE57, GE58 |
| P269 | 04-Graphs — incrementalplanarity, modulardecomposition, spanner | GR77, GR78, GR79 |
| P270 | 05-Mathematics — ode solvers, continuous optimization, trigonometric transforms | MA55, MA56, MA57 |
| P271 | 05-Mathematics — elliptic curves | MA58 |
| P272 | 06-Miscellaneous — coin systems | MI36 |
| P273 | 07-Strings — ternarysearchtree, context free grammar, cdawg | ST42, ST43, ST44 |
| P274 | Test speed: build cache, shared runner, quick bound | SUP25 |
| P275 | Duplicate re-review under the 2026-11-08 One API rule | SUP26 |
| P276 | Operation-name renames under the 2026-11-08 vocabulary | SUP27 |
| P277 | 04-Graphs — linear levelancestor | GR80 |
| P278 | 02-Data Structures — problem monoids, problem segment trees, xor structures, offline range problems, lichao advanced | DS57, DS58, DS59, DS60, DS61 |
| P279 | 03-Geometry — movable separability, polygon distance advanced, calipers triangulations | GE59, GE67, GE68 |
| P280 | 03-Geometry — natural neighbour, periodic triangulation, hyperbolic triangulation | GE60, GE61, GE62 |
| P281 | 03-Geometry — mesh3, surface reconstruction | GE63, GE64 |
| P282 | 03-Geometry — polygon mesh processing, point set processing | GE65, GE66 |
| P283 | 04-Graphs — graph problems, flow problems, network measures | GR81, GR82, GR83 |
| P284 | 05-Mathematics — continued fraction arithmetic, quadratic diophantine, sequence acceleration, number theory problems | MA59, MA60, MA61, MA62 |
| P285 | 06-Miscellaneous — misc problems, tree enumeration | MI37, MI38 |
| P286 | 07-Strings — suffix problems, alignment advanced | ST45, ST46 |
| P287 | Harness audit: model guard, experiment ids, weekly scan | SUP28, SUP29, SUP30 |
| P289 | Harness review: settings, hooks, scripts, measurements | SUP32, SUP33, SUP34 |
| P290 | 02-Data Structures — dynamic permutation | DS62 |
| P291 | 02-Data Structures — classic structures | DS63 |
| P292 | 02-Data Structures — problem structures | DS64 |
| P293 | 03-Geometry — ellipsoidal geodesics | GE69 |
| P294 | 03-Geometry — geometric coresets | GE70 |
| P295 | 03-Geometry — geometry problems | GE71 |
| P296 | 03-Geometry — polyomino enumeration | GE72 |
| P297 | 05-Mathematics — addition chains | MA63 |
| P298 | 05-Mathematics — combinatorial designs | MA64 |
| P299 | 05-Mathematics — symbolic summation | MA65 |
| P300 | 05-Mathematics — Thue equations | MA66 |
| P301 | 06-Miscellaneous — connected component DP | MI39 |
| P302 | 06-Miscellaneous — cryptography | MI40 |
| P303 | 06-Miscellaneous — decision diagrams | MI41 |
| P304 | 07-Strings — anti-hash | ST47 |
| P305 | 07-Strings — string similarity | ST48 |
| P306 | 02-Data Structures — set families | DS65 |
| P307 | 02-Data Structures — succinct graphs | DS66 |
| P308 | 03-Geometry — collision detection | GE73 |
| P309 | 03-Geometry — crossing free structures | GE74 |
| P310 | 03-Geometry — geometric network design | GE75 |
| P311 | 03-Geometry — geometric reconstruction | GE76 |
| P312 | 03-Geometry — GIS algorithms | GE77 |
| P313 | 03-Geometry — high dimensional search | GE78 |
| P314 | 03-Geometry — lattice polytopes | GE79 |
| P315 | 03-Geometry — motion planning | GE80 |
| P316 | 03-Geometry — optimal triangulation | GE81 |
| P317 | 03-Geometry — packing covering | GE82 |
| P318 | 03-Geometry — persistent homology | GE83 |
| P319 | 03-Geometry — polygon placement | GE84 |
| P320 | 05-Mathematics — multiplicative weights | MA67 |
| P321 | 05-Mathematics — sparse elimination | MA68 |
| P322 | 05-Mathematics — strategic games | MA69 |
| P323 | 06-Miscellaneous — approximation algorithms | MI42 |
| P324 | 06-Miscellaneous — boolean functions | MI43 |
| P325 | 06-Miscellaneous — floorplanning | MI44 |
| P326 | 06-Miscellaneous — functional dependencies | MI45 |
| P327 | 06-Miscellaneous — machine learning | MI46 |
| P328 | 06-Miscellaneous — model checking | MI47 |
| P329 | 06-Miscellaneous — online algorithms | MI48 |
| P330 | 06-Miscellaneous — operating systems | MI49 |
| P331 | 07-Strings — bioinformatics | ST49 |
| P332 | 07-Strings — RNA secondary structure | ST50 |
| P333 | 04-Graphs — dynamic matching | GR84 |
| P334 | 04-Graphs — dynamic shortest paths | GR85 |
| P335 | 04-Graphs — graph drawing | GR86 |
| P336 | 04-Graphs — graph partitioning | GR87 |
| P337 | 04-Graphs — maximum cut | GR88 |
| P338 | 04-Graphs — metric embeddings | GR89 |
| P339 | 04-Graphs — phylogenetics | GR90 |
| P340 | 04-Graphs — planar algorithms | GR91 |
| P341 | 04-Graphs — shortest path preprocessing | GR92 |
| P342 | 04-Graphs — spanning tree problems | GR93 |
| P343 | Comment rules and complexity notation: contest headers, minis, Python modules | SUP35 |
| P344 | Comment rules and complexity notation: Core full headers | SUP36 |
| P345 | Restructure R2: plan tooling | SUP37 |
| P346 | Restructure R3: scope over contest catalogs | SUP38 |
| P347 | Restructure R4: topics with tiers | SUP39 |
| P348 | Restructure R5: grab output and Lite selection | SUP40 |
| P349 | Debug rework: printing protocol and format | SUP41 |
| P350 | Debug Lite | SUP42 |
| P351 | Python debug and __repr__ | SUP43 |
| P352 | Python template and fast I/O | PY49 |
