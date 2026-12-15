# Ultra Competitive Programming Library

Start with [CLAUDE.md](CLAUDE.md) (Claude Code) or [AGENTS.md](AGENTS.md) (other agents), then the [guideline index](00-Guidelines/00-index.md). Work is scheduled in the [session checklist](01-prompts.md), rendered from the plan manifest in `00-Guidelines/13-Plan/`. People start at [README.md](README.md) and [CONTRIBUTING.md](CONTRIBUTING.md); licensing is in [LICENSE](LICENSE) and [THIRD-PARTY.md](THIRD-PARTY.md).

| Folder | Purpose |
|---|---|
| [00-Guidelines](00-Guidelines/00-index.md) | Focused standing instructions and decision history |
| [01-Core](01-Core/00-index.md) | Foundational full and mini types; full types receive extreme optimization |
| [02-Data Structures](<02-Data Structures/00-index.md>) | Contest data structures |
| [03-Geometry](03-Geometry/00-index.md) | Exact and approximate geometry |
| [04-Graphs](04-Graphs/00-index.md) | Graph and tree algorithms |
| [05-Mathematics](05-Mathematics/00-index.md) | Contest mathematics, including scalar FFT/NTT/FPS |
| [06-Miscellaneous](06-Miscellaneous/00-index.md) | General contest utilities and techniques |
| [07-Strings](07-Strings/00-index.md) | String algorithms |
| [08-Python](08-Python/00-index.md) | Deliberate Python subset |
| [09-Contest Testing](<09-Contest Testing/00-index.md>) | Small problem-specific batch/interactive/scored testing tools |
| [95-Resources](95-Resources/00-index.md) | Offline books, papers, team notebooks and lecture references |
| [96-Local Testing](<96-Local Testing/00-index.md>) | Maintained library regression suites |
| [97-Online Testing](<97-Online Testing/00-index.md>) | Judge solutions and generated submission files |
| [98-Team Notebook](<98-Team Notebook/00-index.md>) | Configurable canonical-source notebook and contest notes |
| [99-Workspace](99-Workspace) | Standalone `template.cpp` and temporary contest work |
| [OLD](OLD/00-index.md) | Preserved legacy sources/materials; not active library dependencies |

## Topics

Every topic of the folder inventories with the folders holding its rows and how many, whatever their tier (`00-Guidelines/02-structure.md`, Topics). `python3 '00-Guidelines/13-Plan/plan.py' render` writes the table, and the validator fails while it is out of date.

<!-- topics:begin -->

| Topic | Rows |
|---|---|
| 3D Geometry | [03 Geometry](<03-Geometry/00-index.md#3d-geometry>) 6 |
| Algebra | [05 Mathematics](<05-Mathematics/00-index.md#algebra>) 6, [08 Python](<08-Python/00-index.md#algebra>) 1 |
| Arrangements and Point Location | [03 Geometry](<03-Geometry/00-index.md#arrangements-and-point-location>) 2 |
| Big Numbers and Rationals | [01 Core](<01-Core/00-index.md#big-numbers-and-rationals>) 3 |
| Bits | [01 Core](<01-Core/00-index.md#bits>) 2, [06 Miscellaneous](<06-Miscellaneous/00-index.md#bits>) 2, [08 Python](<08-Python/00-index.md#bits>) 1 |
| Circles | [03 Geometry](<03-Geometry/00-index.md#circles>) 8 |
| Cliques, Coloring and Subgraphs | [04 Graphs](<04-Graphs/00-index.md#cliques-coloring-and-subgraphs>) 6, [08 Python](<08-Python/00-index.md#cliques-coloring-and-subgraphs>) 1 |
| Combinatorics | [05 Mathematics](<05-Mathematics/00-index.md#combinatorics>) 8, [08 Python](<08-Python/00-index.md#combinatorics>) 1 |
| Compression and Text Indexes | [07 Strings](<07-Strings/00-index.md#compression-and-text-indexes>) 7, [08 Python](<08-Python/00-index.md#compression-and-text-indexes>) 1 |
| Connectivity | [04 Graphs](<04-Graphs/00-index.md#connectivity>) 10, [08 Python](<08-Python/00-index.md#connectivity>) 1 |
| Contest Utilities | [06 Miscellaneous](<06-Miscellaneous/00-index.md#contest-utilities>) 6, [08 Python](<08-Python/00-index.md#contest-utilities>) 2 |
| Continued Fractions | [05 Mathematics](<05-Mathematics/00-index.md#continued-fractions>) 3, [08 Python](<08-Python/00-index.md#continued-fractions>) 1 |
| Convex Hull Trick | [02 Data Structures](<02-Data Structures/00-index.md#convex-hull-trick>) 3, [08 Python](<08-Python/00-index.md#convex-hull-trick>) 1 |
| Convex Hulls | [03 Geometry](<03-Geometry/00-index.md#convex-hulls>) 5 |
| Convolution | [05 Mathematics](<05-Mathematics/00-index.md#convolution>) 7, [08 Python](<08-Python/00-index.md#convolution>) 1 |
| Cryptography | [06 Miscellaneous](<06-Miscellaneous/00-index.md#cryptography>) 1 |
| Curves and Surfaces | [03 Geometry](<03-Geometry/00-index.md#curves-and-surfaces>) 4 |
| Cuts | [04 Graphs](<04-Graphs/00-index.md#cuts>) 8 |
| Cycles | [04 Graphs](<04-Graphs/00-index.md#cycles>) 3 |
| Degree Sequences and Counting | [04 Graphs](<04-Graphs/00-index.md#degree-sequences-and-counting>) 2 |
| Delaunay and Voronoi | [03 Geometry](<03-Geometry/00-index.md#delaunay-and-voronoi>) 5 |
| Diophantine Equations | [05 Mathematics](<05-Mathematics/00-index.md#diophantine-equations>) 3 |
| Disjoint Sets | [02 Data Structures](<02-Data Structures/00-index.md#disjoint-sets>) 6, [08 Python](<08-Python/00-index.md#disjoint-sets>) 2 |
| Dominators | [04 Graphs](<04-Graphs/00-index.md#dominators>) 1 |
| Dynamic Connectivity | [04 Graphs](<04-Graphs/00-index.md#dynamic-connectivity>) 2 |
| Dynamic Programming | [05 Mathematics](<05-Mathematics/00-index.md#dynamic-programming>) 1, [06 Miscellaneous](<06-Miscellaneous/00-index.md#dynamic-programming>) 6, [08 Python](<08-Python/00-index.md#dynamic-programming>) 2 |
| Dynamic Trees | [02 Data Structures](<02-Data Structures/00-index.md#dynamic-trees>) 3, [04 Graphs](<04-Graphs/00-index.md#dynamic-trees>) 2 |
| Enumeration and Search | [06 Miscellaneous](<06-Miscellaneous/00-index.md#enumeration-and-search>) 7, [08 Python](<08-Python/00-index.md#enumeration-and-search>) 2 |
| Euler and Hamiltonian Paths | [04 Graphs](<04-Graphs/00-index.md#euler-and-hamiltonian-paths>) 3, [08 Python](<08-Python/00-index.md#euler-and-hamiltonian-paths>) 1 |
| Fenwick Trees | [02 Data Structures](<02-Data Structures/00-index.md#fenwick-trees>) 2, [08 Python](<08-Python/00-index.md#fenwick-trees>) 1 |
| Floor Sums | [05 Mathematics](<05-Mathematics/00-index.md#floor-sums>) 2 |
| Flows | [04 Graphs](<04-Graphs/00-index.md#flows>) 7, [08 Python](<08-Python/00-index.md#flows>) 2 |
| Formal Languages | [07 Strings](<07-Strings/00-index.md#formal-languages>) 2 |
| Functional Graphs | [04 Graphs](<04-Graphs/00-index.md#functional-graphs>) 1, [06 Miscellaneous](<06-Miscellaneous/00-index.md#functional-graphs>) 1, [08 Python](<08-Python/00-index.md#functional-graphs>) 1 |
| Games | [05 Mathematics](<05-Mathematics/00-index.md#games>) 4, [06 Miscellaneous](<06-Miscellaneous/00-index.md#games>) 1, [08 Python](<08-Python/00-index.md#games>) 1 |
| Graph Classes | [04 Graphs](<04-Graphs/00-index.md#graph-classes>) 5 |
| Graphs and Traversal | [04 Graphs](<04-Graphs/00-index.md#graphs-and-traversal>) 4, [08 Python](<08-Python/00-index.md#graphs-and-traversal>) 1 |
| Half-Planes and Linear Programming | [03 Geometry](<03-Geometry/00-index.md#half-planes-and-linear-programming>) 3 |
| Hash Tables | [02 Data Structures](<02-Data Structures/00-index.md#hash-tables>) 1 |
| Hashing and Sketches | [06 Miscellaneous](<06-Miscellaneous/00-index.md#hashing-and-sketches>) 4, [08 Python](<08-Python/00-index.md#hashing-and-sketches>) 1 |
| Heaps | [02 Data Structures](<02-Data Structures/00-index.md#heaps>) 5, [08 Python](<08-Python/00-index.md#heaps>) 1 |
| Input and Output | [01 Core](<01-Core/00-index.md#input-and-output>) 2, [08 Python](<08-Python/00-index.md#input-and-output>) 1 |
| Interval Sets | [02 Data Structures](<02-Data Structures/00-index.md#interval-sets>) 2, [08 Python](<08-Python/00-index.md#interval-sets>) 1 |
| Intervals and Scheduling | [06 Miscellaneous](<06-Miscellaneous/00-index.md#intervals-and-scheduling>) 2 |
| Isomorphism | [04 Graphs](<04-Graphs/00-index.md#isomorphism>) 2 |
| Knapsack | [06 Miscellaneous](<06-Miscellaneous/00-index.md#knapsack>) 3, [08 Python](<08-Python/00-index.md#knapsack>) 1 |
| Lattice Geometry | [03 Geometry](<03-Geometry/00-index.md#lattice-geometry>) 2 |
| Linear Algebra | [01 Core](<01-Core/00-index.md#linear-algebra>) 6, [05 Mathematics](<05-Mathematics/00-index.md#linear-algebra>) 5, [08 Python](<08-Python/00-index.md#linear-algebra>) 1 |
| Linear Programming | [05 Mathematics](<05-Mathematics/00-index.md#linear-programming>) 1 |
| Linear Recurrences | [05 Mathematics](<05-Mathematics/00-index.md#linear-recurrences>) 1, [08 Python](<08-Python/00-index.md#linear-recurrences>) 1 |
| Manhattan Geometry | [03 Geometry](<03-Geometry/00-index.md#manhattan-geometry>) 1 |
| Matching | [04 Graphs](<04-Graphs/00-index.md#matching>) 9, [08 Python](<08-Python/00-index.md#matching>) 1 |
| Matroids | [02 Data Structures](<02-Data Structures/00-index.md#matroids>) 1, [04 Graphs](<04-Graphs/00-index.md#matroids>) 1 |
| Modular Arithmetic | [01 Core](<01-Core/00-index.md#modular-arithmetic>) 6, [05 Mathematics](<05-Mathematics/00-index.md#modular-arithmetic>) 8, [08 Python](<08-Python/00-index.md#modular-arithmetic>) 1 |
| Monoids | [02 Data Structures](<02-Data Structures/00-index.md#monoids>) 2 |
| Multiplicative Functions | [05 Mathematics](<05-Mathematics/00-index.md#multiplicative-functions>) 3, [08 Python](<08-Python/00-index.md#multiplicative-functions>) 1 |
| Number Theory | [05 Mathematics](<05-Mathematics/00-index.md#number-theory>) 5 |
| Numerical Methods | [05 Mathematics](<05-Mathematics/00-index.md#numerical-methods>) 6, [08 Python](<08-Python/00-index.md#numerical-methods>) 1 |
| Offline Techniques | [02 Data Structures](<02-Data Structures/00-index.md#offline-techniques>) 6, [06 Miscellaneous](<06-Miscellaneous/00-index.md#offline-techniques>) 6, [08 Python](<08-Python/00-index.md#offline-techniques>) 1 |
| Optimal Merging | [06 Miscellaneous](<06-Miscellaneous/00-index.md#optimal-merging>) 2 |
| Optimization | [06 Miscellaneous](<06-Miscellaneous/00-index.md#optimization>) 6 |
| Ordered Sets and Search Trees | [02 Data Structures](<02-Data Structures/00-index.md#ordered-sets-and-search-trees>) 9, [08 Python](<08-Python/00-index.md#ordered-sets-and-search-trees>) 1 |
| Other Geometry | [03 Geometry](<03-Geometry/00-index.md#other-geometry>) 4 |
| Other Graph Algorithms | [04 Graphs](<04-Graphs/00-index.md#other-graph-algorithms>) 2 |
| Other Problems | [06 Miscellaneous](<06-Miscellaneous/00-index.md#other-problems>) 4 |
| Other Structures | [02 Data Structures](<02-Data Structures/00-index.md#other-structures>) 5 |
| Palindromes | [07 Strings](<07-Strings/00-index.md#palindromes>) 5, [08 Python](<08-Python/00-index.md#palindromes>) 1 |
| Parsing and Formats | [06 Miscellaneous](<06-Miscellaneous/00-index.md#parsing-and-formats>) 3 |
| Pattern Matching | [07 Strings](<07-Strings/00-index.md#pattern-matching>) 10, [08 Python](<08-Python/00-index.md#pattern-matching>) 1 |
| Periodicity and Lyndon Words | [07 Strings](<07-Strings/00-index.md#periodicity-and-lyndon-words>) 6, [08 Python](<08-Python/00-index.md#periodicity-and-lyndon-words>) 1 |
| Permutation Trees | [02 Data Structures](<02-Data Structures/00-index.md#permutation-trees>) 2 |
| Permutations | [06 Miscellaneous](<06-Miscellaneous/00-index.md#permutations>) 3 |
| Persistence | [02 Data Structures](<02-Data Structures/00-index.md#persistence>) 1 |
| Planar Graphs | [04 Graphs](<04-Graphs/00-index.md#planar-graphs>) 2 |
| Point Sets | [03 Geometry](<03-Geometry/00-index.md#point-sets>) 5 |
| Polygons | [03 Geometry](<03-Geometry/00-index.md#polygons>) 6, [08 Python](<08-Python/00-index.md#polygons>) 1 |
| Polynomials | [01 Core](<01-Core/00-index.md#polynomials>) 2, [05 Mathematics](<05-Mathematics/00-index.md#polynomials>) 7, [08 Python](<08-Python/00-index.md#polynomials>) 1 |
| Prefix Function and Z | [07 Strings](<07-Strings/00-index.md#prefix-function-and-z>) 4, [08 Python](<08-Python/00-index.md#prefix-function-and-z>) 1 |
| Primes and Sieves | [05 Mathematics](<05-Mathematics/00-index.md#primes-and-sieves>) 4, [08 Python](<08-Python/00-index.md#primes-and-sieves>) 1 |
| Primitives | [03 Geometry](<03-Geometry/00-index.md#primitives>) 5, [08 Python](<08-Python/00-index.md#primitives>) 2 |
| Probability | [05 Mathematics](<05-Mathematics/00-index.md#probability>) 1 |
| Proximity | [03 Geometry](<03-Geometry/00-index.md#proximity>) 6 |
| Randomization | [06 Miscellaneous](<06-Miscellaneous/00-index.md#randomization>) 2, [08 Python](<08-Python/00-index.md#randomization>) 1 |
| Range Queries | [02 Data Structures](<02-Data Structures/00-index.md#range-queries>) 8, [08 Python](<08-Python/00-index.md#range-queries>) 2 |
| Rotating Calipers | [03 Geometry](<03-Geometry/00-index.md#rotating-calipers>) 2 |
| Satisfiability | [04 Graphs](<04-Graphs/00-index.md#satisfiability>) 1, [06 Miscellaneous](<06-Miscellaneous/00-index.md#satisfiability>) 1, [08 Python](<08-Python/00-index.md#satisfiability>) 2 |
| Searching | [05 Mathematics](<05-Mathematics/00-index.md#searching>) 1, [08 Python](<08-Python/00-index.md#searching>) 1 |
| Segment Trees | [02 Data Structures](<02-Data Structures/00-index.md#segment-trees>) 9, [08 Python](<08-Python/00-index.md#segment-trees>) 3 |
| Sequences | [06 Miscellaneous](<06-Miscellaneous/00-index.md#sequences>) 2, [08 Python](<08-Python/00-index.md#sequences>) 1 |
| Shortest Paths | [04 Graphs](<04-Graphs/00-index.md#shortest-paths>) 10, [08 Python](<08-Python/00-index.md#shortest-paths>) 1 |
| Sorting and Compression | [06 Miscellaneous](<06-Miscellaneous/00-index.md#sorting-and-compression>) 3 |
| Spanning Trees | [04 Graphs](<04-Graphs/00-index.md#spanning-trees>) 5 |
| Stacks and Queues | [02 Data Structures](<02-Data Structures/00-index.md#stacks-and-queues>) 3 |
| String Hashing | [07 Strings](<07-Strings/00-index.md#string-hashing>) 3 |
| Subsequences and Alignment | [07 Strings](<07-Strings/00-index.md#subsequences-and-alignment>) 8 |
| Succinct Structures | [02 Data Structures](<02-Data Structures/00-index.md#succinct-structures>) 5, [08 Python](<08-Python/00-index.md#succinct-structures>) 1 |
| Suffix Structures | [07 Strings](<07-Strings/00-index.md#suffix-structures>) 12, [08 Python](<08-Python/00-index.md#suffix-structures>) 1 |
| Sweep Line | [03 Geometry](<03-Geometry/00-index.md#sweep-line>) 5, [08 Python](<08-Python/00-index.md#sweep-line>) 1 |
| Template and Debug | [01 Core](<01-Core/00-index.md#template-and-debug>) 2 |
| Trees | [04 Graphs](<04-Graphs/00-index.md#trees>) 9, [08 Python](<08-Python/00-index.md#trees>) 1 |
| Triangulations | [03 Geometry](<03-Geometry/00-index.md#triangulations>) 3 |
| Tries | [02 Data Structures](<02-Data Structures/00-index.md#tries>) 1, [07 Strings](<07-Strings/00-index.md#tries>) 3, [08 Python](<08-Python/00-index.md#tries>) 1 |
| Visibility and Motion Planning | [03 Geometry](<03-Geometry/00-index.md#visibility-and-motion-planning>) 3 |
| Wavelet Trees and Range Counting | [02 Data Structures](<02-Data Structures/00-index.md#wavelet-trees-and-range-counting>) 4, [08 Python](<08-Python/00-index.md#wavelet-trees-and-range-counting>) 1 |
| Xor Basis | [02 Data Structures](<02-Data Structures/00-index.md#xor-basis>) 1 |

<!-- topics:end -->
