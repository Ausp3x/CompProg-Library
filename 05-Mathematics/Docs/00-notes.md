# 05 Mathematics — Notes

These notes hold the rules that the mathematics headers share, and say which folder owns a task that could stand in several. They also explain planned headers, and say what was left out and why. Read them before you write a header here or propose an operation.

The operations are on the [folder's page](../00-index.md). A tested header's own document says more about it. These notes leave out the first zero of a header's number: `07` is the header whose name starts with `007`.

## Shared Contracts

### Domains

- **Separate Domains:** Domains are part of the contract: finite fields, composite residue rings, integers or rationals and approximate reals are not interchangeable. Beyond `03-cpp.md` (API Contracts), every operation states its modulus assumptions (prime, unit), characteristic, coefficient bounds and singular cases.
- **Signed 64-Bit Inputs:** They include the minimum; wide (128-bit) results keep the magnitude 2^63 from narrowing.
- **Binomials:** `PrimeCombinatorics` in `05` requires a prime modulus and `n < mod`; `FieldCombinatorics` requires `1, ..., n` to be units of its field. Large-index and composite-modulus binomials belong to `12` and `37`, except row 05 `combiLarge` for small k.
- **Randomized and Approximate Methods:** Randomized operations take retry budgets beside the seed, and approximate methods state their conditioning (`03-cpp.md`, API Contracts). Row `16` names its exact and approximate pivoting operations separately.
- **Roots and Logarithms:** Prime-field roots and logs are Advanced (`11`); prime-power and composite roots (`33`) and large-order discrete-log techniques (`54`) are separate Esoteric families.
- **Polynomial Families:** Fast composition, factorization, multivariate and polynomial-matrix families stay in their own Esoteric headers instead of mixing tiers into `14`.
- **One Home Each:** Integer roots are canonical in `21` (`55` calls them); inverse tables live in `09`; divisor and multiple zeta and Möbius transforms over [1, n] live in `24`, and over the divisors of one n in `08` `DivisorArray`.

## Ownership Boundaries

| Folder | What It Owns | What Stays Here |
|---|---|---|
| Core | `15-bitmatrix.hpp`; `13-matrix.hpp`; `19-poly.hpp`; the fixed-iteration `steadyState` of `17-sparsematrix.hpp` | matrix algebra modulo 2 (the `…Gf2` operations of row `016`); `044`; `014` and `052`; `26`, which owns the stationary distributions that test irreducibility |
| Data Structures | the XOR linear basis (`062-xorbasis.hpp`); the line containers `021-lichao.hpp` and `022-convexhulltrick.hpp` | `27`, which bridges to the line containers and owns the Monge, Knuth and Aliens DP optimizations |
| Geometry | lattice counts inside polygons (`019-lattice_geometry.hpp`) | `34` and `55`, which own only the arithmetic circle and curve counts |
| Graphs | graph-facing counting (LGV, Tutte; `053-graph_counting.hpp`) | the matrix-tree counts, BEST included (`23`; user decision 2026-11-08); the kernels stay in `23`, `48` and `67` |
| Miscellaneous | slope trick (`034-slope_trick.hpp`), Gray codes (`006-bit_operations.hpp`), random sampling (`018-randomized_algorithms.hpp`), knapsack (`13`, `29`), digit sums and base conversion (`031-digitdp.hpp`) and parallel binary search (`20`) | |
| Strings | distinct-subsequence counting (`019-lcs.hpp`, `020-subsequence_automaton.hpp`) and de Bruijn sequences (`041-debruijn.hpp`) | |

### Inside the Folder

- **Composition and Inversion:** Rows 014 and 052 own composition and compositional inverse (`014` the block Horner and Newton forms, `052` the `O(n log^2 n)` forms by power projection), beside Core `19-poly.hpp`; `040` keeps Lagrange inversion as coefficient extraction.
- **Determinants and Forms:** Row `044` owns the characteristic and minimal polynomials, the Frobenius form, the diagonalization of triangular matrices and the black-box algorithms, beside Core `13-matrix.hpp`.
- **Stationary Distributions:** Core `17-sparsematrix.hpp` keeps its fixed-iteration `steadyState`; `26` owns the stationary distributions that test irreducibility.

## Row Notes

Each item explains operations of a planned header, or records what a package decided for a header that exists. The other explanations of a tested header stand in its own document.

- **`005-combinatorics.hpp`:**
  - `combiNegative` follows GMP's signed `C(-n, k) = (-1)^k * C(n + k - 1, k)`; maspypy's unsigned `C_negative` is `combiWR`.
  - `LogCombinatorics` builds its table by a Kahan-compensated sum of `logl(i)` instead of one `lgammal` call per entry: the same accuracy class in 45% of the cycles ([benchmarks](005-combinatorics.md#benchmarks)). Keeping both would be a second implementation of the same operation (`03-cpp.md`, One API per Operation). (User decision 2026-11-14.)
  - `circularPermutation(a, 0)` follows `permuNR(a, 0)` and asserts `a <= n`, so the operation composes `permuNR` instead of repeating its guards. (User decision 2026-11-14.)
  - `FieldCombinatorics` repeats `PrimeCombinatorics`' selection guards and products instead of sharing them: `PrimeCombinatorics` checks its dynamic modulus before every early return and needs `n < mod`, so sharing the bodies would put a check hook into every operation of both structs.
- **`012-combinatorics_advanced.hpp`:**
  - `binomialSmallPrimeOffline` became `BinomialSmallPrimeTable`; `stirling1SmallPrimeLargeN`, `stirling2SmallPrimeLargeN` and `stirlingQueries` became `StirlingSmallPrime` (user decision 2026-10-19).
  - `qBinomial` and `qFactorial` are members of `QCombinatorics`, and `motzkin (table and nth)` is `motzkinTable` plus `motzkinPaths` between heights (MA26, MA41, and MA52, 2026-10-19).
  - `ballotGeneral` is the slope-mu ballot (cycle lemma) and `pathsBelowLine` the integer-slope count from any start (Korolyuk), because no floor-sum method counts paths (MA26, MA41, and MA52, 2026-10-19).
  - `zeroPowerZeroConvention` is a contract (MA26, MA41, and MA52, 2026-10-19).
- **`016-linear_algebra.hpp`:** `determinantInteger` is Bareiss, because Euclidean reduction over Z has no polynomial bound on entry growth (MA08, 2026-10-28).
- **`017-numerical_methods.hpp`:** `DualNumber` lists sub and neg beside add, mul and div, and `finiteDifference` takes any derivative order up to 60.
- **`020-continued_fraction.hpp`:** A follow-up of the MA01 sweep (2026-11-12): confirm that `sternBrocotRange` gives maspypy `farey_lr`'s Farey neighbours.
- **`022-interpolation.hpp`:**
  - lagrangeInterpolate: O(n^2); lagrangeEvaluate: value at x from points; lagrangeEquidistant: points 0..n, O(n).
  - `factorialPowerConvert` left row 12 for `factorialBasisConvert` of this row (user decision 2026-10-19).
- **`023-matrixtree.hpp`:** eulerianCircuitCountBest: BEST bridge.
- **`025-game_theory.hpp`:** grundy: memoized game DAG; subtractionGame: period detection with proof bound; wythoff: cold positions; retrogradeAnalysis: win, lose, draw on a finite game graph.
- **`027-optimization.hpp`:** divideConquerDp: monotone opt; knuthDp: quadrangle inequality; smawk: totally monotone row minima; larsch: online Monge; aliensTrick: Lagrangian relaxation, integer penalty, count tie rule; mongeCheck: quadrangle inequality on small instances; mongeShortestPath: unconstrained O(n log n) with predecessors and edge count, exactly d edges or a count in [L, R] by penalty binary search; convexHullTrickDp: bridge to Data Structures `022-convexhulltrick.hpp`; liChaoDp: bridge.
- **`029-polynomial_roots.hpp`:** realRootsApprox, realRootsApproxSimple: tolerance; polyRootsApprox: residual.
- **`031-summatory_functions.hpp`:** FloorBlockTable: quotient-indexed memo; dujiaoSieve: prefix of f from a Dirichlet relation; mobiusSum: Mertens; min25Sieve: prime prefix sums then multiplicative prefix; lucyHedgehog: prime counting O(n^(3/4)); primeCount: Meissel–Lehmer, practical to about 1e13 (OI Wiki gives O~(n^(2/3)) only to LMO); primeCountTable: the whole pi(n / i) table, O(n^(2/3) log^(1/3) n); primeCountLmo: O(n^(2/3) log^(1/3) n) time, O~(n^(1/3)) space segmented; primeCountDelegliseRivat: the LMO refinement with a smaller log factor; divisorSummatory: sum of d(i); countByFactorType: needs prime counting, so it sits here (MA03/MA04).
- **`032-dirichlet_series.hpp`:** DirichletSeries: truncated prefix representation on quotient blocks; eulerProduct: from prime-power coefficients.
- **`034-quadratic_congruence.hpp`:** `fourSquares` reduces to `threeSquares` (maspypy), which replaces the planned randomized Rabin–Shallit four-square search: the same O(log(n)) expected primality tests, but deterministic (MA17).
- **`035-lattice_reduction.hpp`:** lllReduce: delta parameter.
- **`036-integer_factor_advanced.hpp`:** ecm: curve budget; bpsw: probable-prime screening.
- **`037-fastfactorial.hpp`:** factorialModPrime: O(sqrt(p) log p); factorialLarge: many queries, sorted block products.
- **`038-bernoulli.hpp`:** bernoulliTable: B1 sign convention option; faulhaber: sum of i^k as a polynomial; powerSum: sum of i^k for i < n mod p; sumOfExponentialTimesPolynomialLimit: infinite formal sum; mixedPolyExpSum: polynomial given by samples.
- **`040-generating_functions.hpp`:** eulerTransform: multiset construction (MSET; `unlabelledMultiset` removed 2026-11-08 as its alias); logarithmicTransform: connected structures; burnsideCount: orbits from fixed-point counts; polyaEnumeration: cycle index evaluation; lagrangeInversion: coefficient of the compositional inverse; coefficientExtraction: nth coefficient of a rational function, wrapping row 15 `bostanMori` (user decision 2026-11-08); rookPolynomial: board; fpsComposeExp: f(e^(cx)), while the e^x - 1 case stays row 12 `stirlingTransform`; simplePermutationTable: its own online-convolution algorithm (maspypy `simple_permutations`).
- **`041-padic_arithmetic.hpp`:** lte: lifting the exponent.
- **`042-finite_fields.hpp`:** findIrreducible: random, degree d; fieldIsomorphism: embedding between representations; GF2k::carrylessMultiply wraps row 65 `carrylessMultiply` (user decision 2026-11-08).
- **`043-rationalreconstruction.hpp`:** rationalReconstruct: x mod m with bounded numerator and denominator; crtReconstructRational: from modular images. `rationalInterpolate` (Cauchy) is not planned: no contest source found (SUP38; searched again 2026-12-22).
- **`044-determinant_advanced.hpp`:** hessenbergReduce: similarity; charPolyHessenberg: O(n^3); determinantAPlusXB: polynomial determinant; determinantWiedemann: black box, Monte Carlo; vandermondeDeterminant: product of differences; determinantPolynomialMatrix wraps row 51 `PolyMatrix::det`, which owns the evaluation-and-interpolation algorithm (user decision 2026-11-08).
- **`046-polynomial_factorization.hpp`:** equalDegreeFactor: randomized; rootsModPrime: all roots, randomized splitting.
- **`047-nimber.hpp`:** nimMulTable: small width precomputed; nimSolveQuadratic: x^2 + a x + b = 0; nimToField: basis conversion to GF(2^(2^k)) polynomial basis.
- **`048-combinatorial_linear_algebra.hpp`:** permanentRyser: Gray-code inclusion-exclusion; hafnian: O(2^n n^2).
- **`049-integer_linear_algebra.hpp`:** solveDioEqMulti: its solution set is a rank `n - 1` lattice, and chained `extendedGcd` coefficients overflow 128 bits without HNF size reduction (MA01).
- **`050-multivariate_polynomial.hpp`:** mpolyDivision: division with remainder.
- **`051-polynomial_matrix.hpp`:** pRecursiveNthTerm: product M(0)...M(n-1); findPRecursive: order r, degree d from samples; reedsSloane: recurrence synthesis modulo composite.
- **`052-relaxed_convolution.hpp`:** SemiRelaxedConvolution: one operand known; dcDifferentialEquation: divide and conquer f' = g(f); powerProjection: weighted coefficients of f^k for all k; powerEnumerate: coefficients of f^k.
- **`053-semiring_convolution.hpp`:** minPlusConvolutionConvexConvex: merge, O(n); minPlusConvolutionBoundedRange: small value range.
- **`054-discrete_log_advanced.hpp`:**
  - pollardRhoLog: randomized, expected sqrt.
  - A follow-up of the MA01 sweep (2026-11-12): a table of `pow(a, e)` through the discrete log (maspypy `ModFast`).
- **`055-floor_sum_polynomial.hpp`:** floorSumPolynomial: sum of i^a floor((p i + q)/m)^b for all a, b up to a bound; floorProduct: the sum over x = 1..L of A^x B^floor((P x + R) / Q) for square matrices A and B (LOJ 6440, 万能欧几里得), a composition over floorMonoidProduct (user decision 2026-12-20); floorMonoidProduct: noncommutative monoid of U and R steps, generic Euclidean; convexFloorSum: sum of floor of a convex function; gaussCircleCountHull: O(r^(2/3)).
- **`058-partizan_games.hpp`:** zeroSumMatrixGame: mixed strategy by LP, value; misereOutcome: small game graph search.
- **`059-zero_sum.hpp`:** egzWitness: n of 2n - 1 elements summing to 0 mod n, constructive; zeroSumSubsequence: from any n elements, prefix sums; SidonSequence: n terms below p(p - 1) by CRT, O(p) build; query maps a sum to its index pair in O(1).
- **`060-tableau_algorithms.hpp`:** hookLengthCount: standard Young tableaux; rsk: permutation to tableau pair.
- **`062-ball_arithmetic.hpp`:** Ball: midpoint plus radius; Ball::rationalInInterval: simplest rational inside the ball, wrapping row 20 `rationalInInterval`.
- **`063-multiprecision_float.hpp`:** fromDecimalString: correctly rounded; toDouble: correctly rounded; bigPi: stated ulp bound.
- **`064-group_algorithms.hpp`:** PermutationGroup::schreierSims: base and strong generating set; PermutationGroup::enumerateElements: bounded; kthRootPermutation: p with p^k = q.
- **`065-convolution_specialized.hpp`:** convolutionGf2_64: binary extension field, carryless; multiplicativeConvolutionModPrime: index product mod p via primitive root; multiplicativeConvolutionMod2k: index product mod 2^k; karyXorConvolution: digit-wise addition mod k, kth roots of unity or the cyclotomic ring Z[x]/Phi_k when the modulus lacks them; schonhageStrassen: large exact integer convolution, reference.
- **`066-set_power_series.hpp`:** spsPolynomialComposite: f(S) for polynomial f, O(2^n n^2); spsComposition: composition with an FPS.
- **`067-lattice_paths.hpp`:** `increasingSequencesBetweenBounds` moved here, beside the rectangle transfer it uses (MA26, MA41, and MA52, 2026-10-19).

## Testing

- **Small Domains:** Check small signed domains exhaustively against references.
- **Properties:** Check factor products and primality, equation substitution, CRT residuals, convolution against the O(n m) product, interpolation reconstruction, normal-form identities, root intervals and algebraic invariants.

## Legacy Obligations

Each evidence document maps its legacy names to the originals in `OLD` (`02-structure.md`, Archive).

- **Number Theory and Combinatorics (MA01/MA02):** `OLD/5-Mathematics/01-exgcdandmodpow.hpp` to `04-sieves.hpp` and `12-combinatorics.hpp`: rows `01`–`06` (MA01/MA02).
- **Factors, Totients, and CRT (MA03/MA04):** `05-primesandfactors.hpp`, `06-phiandinverse.hpp`, `07-chiremthmandgarner.hpp`: rows `07`–`10` (MA03/MA04).
- **Discrete Logarithms and Roots:** `08-modlogandmodroot.hpp`: rows `11` (MA05) and `33` (MA17, `modRoot` modulo prime powers and composites).
- **Floor Sums and Josephus:** `14-miscellaneous.hpp`: rows `18` and `19` (MA10; `getFloorSum` is `floorSum`, the recursive `josephus` is `josephus`).
- **Numerical Methods:** `13-numericalmethods.hpp` and `OLD/Team Notebook/src/math/simpsoninteg.hpp`, `issquare.hpp`: rows `17` and `21` (MA09).
- **Matrices:** `OLD/Team Notebook/src/math/old_gaussjordan.cpp`, `old_matrix.cpp` and the `Matrix` of `OLD/Team Notebook/src/algs.cpp` and `algsbetter.cpp`: row `16` (MA08). `00-matrix.hpp` is shared with Core Matrix (C07), which owns its arithmetic and `FastMatMul`.
- **Core References:** `OLD/5-Mathematics/09-montgomery.hpp` is a Core reference; `10-poly.hpp` and `11-moly.hpp` are references for Core Poly.
- **Former Excerpts:** The former `97-Legacy` excerpts `ModFac` (`OLD/[1] algorithms.cpp`) and `FastConv` (`OLD/algorithms.cpp`): rows 05 and 24; provenance in the [transfer record](../../00-Guidelines/History/2026-09-27-monolith-transfer.md).

## Left Out

### Catalog Sweep (2026-10-06)

Left out from the catalogs of the 2026-10-06 sweep ([00-sources.md](00-sources.md#fetched-2026-10-06-catalog-sweep)), each with its owner or reason.

**Left Out:**

- **Library Checker `number_of_subsequences` (distinct subsequence count):** Strings/DP family, not arithmetic.
- **Library Checker `intersection_of_f2_vector_spaces`, maspypy `linalg/xor`, ei1333 `binary-basis`, suisen `xor_base`, Nyaan `sweep`:** XOR basis is Data Structures `062-xorbasis.hpp`.
- **cp-algorithms Balanced Ternary, Gray code, bit manipulation, submask enumeration, arbitrary precision, Montgomery:** Miscellaneous bit operations/enumeration and Core InfInt/Montgomery.
- **cp-algorithms Simulated Annealing, KACTL HillClimbing:** heuristic search belongs to Miscellaneous randomness/search.
- **cp-algorithms balanced bracket sequences:** Catalan and ballot applications already in rows 05 and 67.
- **KACTL IntPerm, maspypy `kth_next_permutation`, `factorial_digit_system`:** Miscellaneous `007-permutation.hpp`.
- **maspypy `digit_sum`, `digit_frequency`:** Miscellaneous `031-digitdp.hpp`.
- **maspypy `de_bruijn`, `longest_increasing_subsequence`, `cartesian_tree`, `common_interval_decomposition`:** Strings and sequence structures.
- **noshi91 Axiotis–Tzamos knapsack:** Miscellaneous `029-knapsack_advanced.hpp`.
- **hitonanode matroid intersection/union/parity, linear sum assignment, base polyhedron:** Graphs optimization families.
- **hitonanode `convolution_on_tree`:** Graphs tree family, in its backlog since SUP38.
- **Nyaan `sat-solver`, `two-sat`, `gray-code`, `bigint*`, `rational`:** Graphs 2-SAT, Miscellaneous and Core types.
- **OI Wiki concentration inequalities, abstract algebra, order theory, matroids, Jordan normal form:** theory pages without an algorithm, or Graphs owners.
- **FLINT `arb_calc` and Calcium symbolic expressions:** beyond rows 39, 61, 62 scope; `acb_modular` and `acb_theta` wait in the backlog under row 62 (user decision 2026-12-12).
- **GMP radix conversion and assembly chapters:** Core InfInt and performance material.

### MA01 and MA02 (2026-10-07)

What the research of the package left out, one reason each.

**Left Out:**

- **`gcd128` (maspypy):** GNU `std::gcd` accepts `__int128` directly, so no wrapper is needed.
- **Binary gcd (hitonanode, Nyaan):** the installed libstdc++ `std::gcd` is already Stein's algorithm, and `gcd64` uses it.
- **`firstModInRange` (maspypy `first_mod_range_of_linear`):** row 18, beside `minOfModOfLinear`.
- **Factorization above the sieve bound (hitonanode `Sieve::factorize`):** row 07 `factorize`.
- **`powTable`, the completely multiplicative i^K table (hitonanode `enumerate_kth_pows`):** row 08 `multiplicativeTable`.

### MA03 and MA04 (2026-10-09)

What the research of the package left out, one reason each.

**Left Out:**

- **`factorizeSpf` and `divisorsSpf` hybrids (maspypy):** `LinearSieve::factorize` below the table, `factorize` above; `isPrimeSpf` is the only hybrid worth a name.
- **`findPrimeFactor` (maspypy):** `factorize(n)[0].fi`; SUP26 confirmed it, since `pollardRhoBrent` with `isPrime` answers it, a form between two operations.
- **`fermatFactor` (cp-algorithms):** fast only for close factors; rho dominates.
- **`fermatProbablePrime` (OI Wiki):** Monte Carlo and strictly weaker than deterministic Miller–Rabin.
- **`DivisorArray` with a user semigroup (product-form Möbius):** `T` with `+` and `-` covers the transforms; the product form is `exp` and `log` of a modint table at the call site.
- **`inverseEuler`:** `a^(phi(m) - 1)` needs a factorization and is dominated by `inverseXgcd`.
- **`crtFixedPrimes` (maspypy `crt3`):** owned by the arbitrary-modulus convolution of row `13`.

### MA06 and MA12 (2026-10-09)

What the research of the package left out, one reason each.

**Left Out:**

- **`convolutionSquare` (Nyaan, maspypy):** `convolutionNtt(a, a)` detects the aliasing and does one forward transform.
- **64-bit-prime NTT products and `convolution_all`:** owned by row 65, row 13 `convolutionArbitraryMod` and row 14 `productTree`.
- **Split-FFT arbitrary modulus (KACTL `convMod`) and the real two-for-one trick:** implementation alternatives of `convolutionArbitraryMod` and `convolutionFft`; `convolutionFft` uses the latter inside.
- **Many-operand pointwise product (suisen):** an implementation detail.
- **Zeta with a custom semigroup (max or min over subsets):** a two-line loop at the call site, or `kroneckerPowerTransform` over a semiring type with `+` and `*` redefined.
- **XNOR convolution:** `xorConvolution` with complemented indices, which SUP26 confirmed; `xor_submask_lower_bound` is a bit trick for Miscellaneous.

### MA07 (2026-10-10)

What the research of the package decided, one reason each.

**Added:**

- **Reversal (BENQ `rev`):** joined row 14 on 2026-12-22.

**Left Out:**

- **FPS hyperbolic functions:** no contest source names them; the trigonometric ones joined row 14 on 2026-12-22 (Core-Only Operations).
- **Pseudo-division, polynomial lcm, `tryDivide`, inflate and deflate:** integer-ring or trivial wrappers, no contest source found.
- **Content and primitive parts (row 46):** wait in the backlog.
- **Polynomial power without a modulus:** `fpsPow(a, k, k deg a + 1)`, stated in the contract.
- **Graeffe step and power projection:** internal to `bostanMori`; `powerProjection` is row 52.
- **Products of `(1 - x^{a_i})` and `(1 + x^{a_i})`:** rows 12 and 40.
- **Shift of sampling points:** row 22 `samplePointShift`.
- **Rational `fpsPow` with a non-unit lowest coefficient:** it needs a `q`-th root from row 11 (`kthRootModPrime`); the contract asserts constant term 1.
- **Weighted prefix sums `sum a_i w^i`:** a call-site reduction documented in `015-linear_recurrence.md` (substitute `c_j w^j`, `a_i w^i`). The polynomial inhomogeneous term joined row 15 as `nthTermInhomogeneousLinearRecurrence` (Luogu P5808; Omission Sweep (2026-12-20)).
- **Reeds–Sloane and P-recursive interpolation (maspypy `interpolate_p_recursive`):** row 51.
- **Wiedemann and sparse determinants:** row 44.
- **`interpolate_poly_exp_sum`:** row 38.
- **Multiple k-th term queries for one recurrence:** no catalog interface beats one `bostanMori` per query.

**Kept:**

- **Overlaps recorded rather than moved:** row 46 keeps the integer (subresultant) resultants and discriminants, row 14 the field Euclidean ones. Row 22 `subproductTree` keeps the multipoint tree, row 14 `productTree` only the product.

### MA05 (2026-10-16)

What the research of the package left out, one reason each.

**Left Out:**

- **Least positive discrete log (KACTL `modLog`, PyRival):** `discreteLogEx(a, b, m, k * a mod m) + 1` when that is not -1.
- **Precomputed-modulus order object (suisen `OrderMod`):** one factorization of `lambda(m)` per query costs O(m^(1/4)); many discrete-log queries for one prime and base are row 54 `DiscreteLogTable`.
- **Lifting primitive roots to `p^e`, and random primitive roots (maspypy, suisen):** internal choices of `primitiveRoot`.
- **An element of maximal order `lambda(m)` (OI Wiki):** `compositeGroupDecompose`, which waits in the backlog under row 54 since SUP38; the 2026-12-20 omission sweep did not propose it (`omissions.md`, MA38).
- **Square-root special cases (the p = 3 mod 4 power, Atkin, Legendre's algorithm):** dominated by Cipolla and Core `trySqrt`, which already takes the p = 3 mod 4 power.

### MA17 (2026-10-17)

What the research of the package decided, one reason each.

**Added:**

- **`BinaryQuadraticForm::reducedForms`:** class-group enumeration; `classNumber` is its size.

**Left Out:**

- **`unitRootMod` (an element of exact order k modulo a composite, OI Wiki):** the unit group is not cyclic; `compositeGroupDecompose` (row 54's, in the backlog since SUP38, not proposed by the 2026-12-20 omission sweep) would own generators and orders.
- **Factorization-taking overloads (FLINT `n_sqrtmod_primepow`, `n_sqrtmodn`):** the prime-power operations already take (p, e).
- **`pellFour` (x^2 - D y^2 = +-4, OI Wiki):** `pellGeneralized(D, +-4)`.
- **Stern–Brocot Pell search (maspypy `pell_equation`):** the same continued-fraction path, found by comparisons.
- **Brute-force and PQa generalized Pell (SymPy `diop_bf_DN`, OI Wiki):** Lagrange–Matthews–Mollin is polynomial in the period and the root count, with no Nagell-bound scan.
- **Indefinite forms (cycle reduction, NUCOMP):** the principal indefinite form is the Pell family; general real quadratic class groups are research-level.
- **Row 57 `gaussianPrimeFactor` and `fourSquaresFromHurwitz`:** they overlap `twoSquares` and `fourSquares`; the row 57 package settles them (handoff in [034-quadratic_congruence.md](034-quadratic_congruence.md)).

### MA10 (2026-10-18)

What the research of the package decided, one reason each.

**Added:**

- **`maxOfModOfLinear` (maspypy):** the mirror of `minOfModOfLinear` (`duplicates.md`, Rulings, ruling 3).
- **`forEachJointQuotientBlock`:** OI Wiki multi-dimensional blocks, suisen.
- **`josephusTime`:** Concrete Mathematics 3.3 renumbering.
- **`continuedFractionQuadratic`:** cp-algorithms.
- **`fareyKth`:** maspypy, OI Wiki.

**Left Out:**

- **`floorSumUnsigned`:** it is `ulng(floorSum(n, m, a, b))` (removed by user decision 2026-10-18).
- **`josephusZeroBased` and `josephusOneBased`:** index base (removed by user decision 2026-10-18).
- **`josephusLarge`:** `josephus` itself became the run-skipping survivor, no slower than the plain loop it replaced ([019-josephus.md](019-josephus.md); removed by user decision 2026-10-18).
- **Minimum by binary search with floor sums (suisen, O(log(m)^2)):** dominated by `minOfModOfLinear`.
- **Josephus with k = 2 by halving (CSES 2164):** `josephusKth` is already O(log(n)) at k = 2; a start position s adds s mod n.
- **Josephus k = 3 closed forms and the Halbeisen–Hungerbühler matrix method:** no contest catalog, high-precision constants, or an unproven running time.
- **Stern–Brocot auxiliary trees (suisen, maspypy, Nyaan):** they combine `sternBrocotRange`, `sternBrocotLca` and `sternBrocotAncestor`.

### MA26, MA41, and MA52 (2026-10-19)

What the research of the package decided, one reason each.

**Added:**

- **`binomialRowCompositeMod`:** suisen.
- **`BinomialPrefixSumTable`:** maspypy.
- **The prefix-sum weight r:** suisen.
- **`boundedStarsBars`:** OI Wiki.
- **`powerTowerCapped`:** suisen, SPOJ POWTOW.
- **`gridPathsBoundaryTransfer`:** hitonanode.
- **`bizleyPaths`:** Bizley, arXiv 1606.08412.

**Left Out:**

- **`binomialPrefixSumMultipoint` (ei1333, arbitrary field x):** its general form is row 51 `multipointPrefixProductEval`; integer n is Mo's algorithm or the table, and one large x is `binomialPrefixSum`.
- **`binomialSmallKOffline` (suisen):** row 37 `binomialLargeIndex` and row 05 `combiLarge`.
- **Modular subset-sum feasibility (maspypy, hitonanode):** knapsack, owned by Miscellaneous.
- **Pentation (a↑↑↑n mod m):** no catalog implements it.
- **Exact preperiod reduction (suisen) and order-based periods:** other routes to `tetrationMod`; row 11 owns multiplicative orders.
- **Comparing two towers exactly:** no catalog implementation; `powerTowerCapped` compares with a bound.
- **Sato's matrix formula and kernel-method step sets (Krattenthaler 10.5):** rational boundaries go through `increasingSequencesBetweenBounds` with heights floor((a x + b) / c); bounded-height DP or row 15 covers step sets.
- **Schroeder paths between heights:** the same reflection as `motzkinPaths` with flat steps of length 2; no catalog.

**Kept:**

- **`stirling1Row`, `stirling2Row`, `eulerianRow` and `partitionCount` (row 12):** intended duplicates of Core Poly (user decision 2026-10-19).
- **`tetrationMod`, `dyckPaths`, `pathsBelowDiagonal` (general endpoints) and `inclusionExclusion` (pruned search):** they stay (user decision 2026-10-19).

### MA08 (2026-10-28)

What the research of the package decided, one reason each.

**Added:**

- **`luSolve`:** maspypy `solve_linear_lower`; reuses `luDecompose`.
- **`FieldBasis`:** maspypy `linalg/basis`, OI Wiki basis.
- **`identityMatrix` and `matrixProduct`:** the named `Mat` operations (Library Checker `matrix_product`).

**Left Out:**

- **`triangularSolve` (maspypy):** `luSolve` on a factorization is the reusable form; a triangular A is solved by `solveLinear`, or by `luSolve` after `luDecompose`.
- **`maximumWeightBasis` (maspypy):** a weighted linear matroid basis, a candidate for Data Structures row 46 `LinearMatroid`.
- **`mcrt` (PyRival, a different modulus per row):** integer linear algebra, in the backlog since SUP38 with `modularSolve (composite modulus)`; the 2026-12-20 omission sweep proposes it for row 49 (`omissions.md`, MA33), pending `/omission-sweep apply`.

**Kept:**

- **`rref`:** it stays, and `gaussJordan` left row 16 (user decision 2026-10-28).
- **`nullspace`:** it stays beside the basis of `solveLinear(A, 0)` (user decision 2026-10-28).

### MA09 (2026-11-03)

The user accepted the scope (user decision 2026-11-03).

**Added:**

- **`ceilKthRoot`:** suisen `kth_root_round`.
- **`newtonSafeRoot`:** Numerical Recipes `rtsafe`.
- **`doubleExponentialIntegrate`:** tanh-sinh, Numerical Recipes 4.5.

**Left Out:**

- **`horner` (row 17):** it left as `polyEval` of row 14 (another name, `/duplicate-sweep` 2026-10).
- **The remainder of a k-th root:** `ikthRoot` returns the floor only (user decision 2026-11-03). The remainder is `n - r^k`, and `isqrtRemainder` keeps the k = 2 form (GMP `mpz_sqrtrem`).
- **`riddersRoot` (Numerical Recipes 9.2):** a bracketing method dominated by `brentRoot`.
- **Adaptive Gauss–Kronrod or Gauss–Lobatto (Numerical Recipes 4.7):** `simpsonAdaptive` and panelled `gaussLegendreIntegrate` cover adaptive and high-order quadrature.
- **`trapezoidIntegrate` and the open midpoint rule (Numerical Recipes 4.2, 4.4):** the base level of `rombergIntegrate`; endpoint singularities go to `doubleExponentialIntegrate`.

**Kept:**

- **`kahanSum`:** it stays beside the never-worse `neumaierSum`: a different recurrence, so a row operation and kept.

### Omission Sweep (2026-11-08)

The 2026-11-08 sweep (user decisions, `00-Guidelines/23-Sweep Ledgers/omissions.md`, Recorded Decisions) adopted every candidate except exact duplicates, second implementations and items another row owns. The items under Added are those that the sections above had left out or handed off.

**Added:**

- **`LogCombinatorics` (row 05):** Nyaan `FloatBinomial`, hitonanode `lognCr`.
- **`inverseO1` (Nyaan, maspypy; row 09):** O(1) online queries on arbitrary values against O(log p) for `inverseXgcd` and `inverseFermat`.
- **`partitionsKPartsTable` and `partitionsDistinctKPartsTable` (OI Wiki; row 12):** recurrence over any ring, since the reduction through `partitionsBoundedParts` needs a prime modulus > n.
- **`falsePositionRoot` (Illinois; row 17):** lighter than `brentRoot`.
- **`fpsComposeExp` (row 40):** Nyaan, suisen, maspypy.
- **`hessenbergSolve` (row 44):** hitonanode.
- **`multipointPrefixProductEval` (row 51):** maspypy `multipoint_evaluation_for_prefix_product`.
- **`DiscreteLogTable` and `indexCalculus` (row 54):** suisen `IndexCalculus`.

**Left Out:**

- **`newtonSystem` in row 17 (NR):** moved to row 69 `continuous_optimization`, which lists it; row 17 stays scalar (user decision 2026-11-03).
- **`BinaryQuadraticForm: compose (NUCOMP), square (NUDUPL)` (FLINT):** a second implementation of row 34 `compose` with the same results, which already covers the whole `lng` domain through `__int128`.
- **`coefOfRationalFps2d` in row 50 (MAS):** the same operation as row 40 `bivariateRationalCoefficient`, which owns it.

### SUP26 Re-review (2026-11-10)

SUP26 re-read every omission recorded here before 2026-11-08 under `00-Guidelines/03-cpp.md` (One API per Operation, 2026-11-08), its legacy guard and the user decisions of 2026-11-10 (`00-Guidelines/23-Sweep Ledgers/omissions.md`). It returned 63 operations to 26 existing rows and created the Esoteric rows 72–75; their earlier omission bullets are deleted here, and every other omission stands ([evidence](../../00-Guidelines/23-Sweep%20Ledgers/Docs/00-duplicate-rereview.md)). The SUP26 name `divMod` is `divModFloor` again since 2026-11-12 (user decision), and `orConvolutionOnline` replaces the proposed `onlineOrConvolution`.

### MA01 (2026-11-12)

The sweep read the sources of rows 01 to 03 again. The user made some choices on that day, after the batch was first finished, and one in `/finish` on 2026-11-13; the items concerned name them. A supplementary `@researcher` sweep on 2026-11-12 read what the first had left unread (maspypy `mod/`, `nt/` and `other/` in full, Nyaan and ei1333 past their first 100k characters, Library Checker `number_theory`, NR3 `mins.h`) and found nothing missing for rows 01–03. One follow-up concerns Miscellaneous row 44: Nyaan's branch-light `fast_lb` on a sorted array, if adopted at all.

**Added:**

- **`FixedBasePower` (row 01):** OI Wiki 光速幂, sqrt tables; maspypy `Power_Query`, base-B digit tables for any exponent. It is one type with `k` digit levels, `k = 2` being the sqrt form.
- **`binSearchRealBits` (row 02, after `@reviewer`):** bisection on the order-preserving integer image of the doubles (the 2026-10-07 sweep had mapped it to `binSearch`).
  - It takes any finite bracket, zero and mixed signs included, in at most 64 reductions.
  - Geometric bisection needs one sign and takes from 51 fewer to 2 more reductions. It takes up to 51 fewer on `[denorm_min, DBL_MAX]` and 38 fewer on `[denorm_min, 1e-310]`, where the bit pattern is linear in the subnormals, and at most 2 more elsewhere (a `@reviewer` scratch run of 20,000 thresholds per bracket, not kept as a command).
  - Both stay: Bits is wider, Geometric faster on ranges reaching into the subnormals.
- **`brentSearchRealBracketDerivative` (NR `dbrent`, row 02):** fewer evaluations when `f'` is cheap (user decision 2026-11-12).
- **`countNonRepresentable` (row 03):** Selmer's gap count over the round-robin table, with the two-coin closed forms `frobeniusNumberSylvester` and `countNonRepresentableSylvester` (user decision 2026-11-12).
- **`countRepresentableSylvester(a, b, x)` (planned in row 18, MA10):** the number of representable `t` in `[0, x]` for two coins, in O(log) (user decision 2026-11-12).
  - For coprime `a, b` and `x < a * b`, each `t` has at most one form `a * i + b * j` (arXiv 1910.03079, Corollary 12), so the count is `sum over i <= x / a of floor((x - a * i) / b) + 1`, one `floorSum`.
  - For `x >= a * b - a - b` it is `x + 1 - (a - 1) * (b - 1) / 2`. A common `g = gcd(a, b)` divides out with `x / g`.
  - Row 03 cannot include `018-floorsum.hpp`, because MA10 depends on MA01.
- **`bracketMinimum` (planned in row 69, in the backlog since SUP38):** NR `mnbrak`, NR3 `Bracketmethod` (`GOLD = 1.618034`, `GLIMIT = 100`, `TINY = 1e-20`): downhill bracketing on an unbounded domain for the closed-bracket minimizers (user decision 2026-11-12).
- **`solveDioEqMulti` (planned in row 49):** OI Wiki, n-variable Bézout; its reason is in Row Notes (user decision 2026-11-12).
- **`residueShortestPathDijkstra` (row 03):** OI Wiki 同余最短路, Dijkstra on the residues in O(k * m * log(k * m)), slower and lighter than the round robin. At 14 lines against 18 it falls short of the half-the-lines test of `01-principles.md` (Priority), so it is a recorded exception (`23-Sweep Ledgers/omissions.md`; user decision 2026-11-13, in `/finish`).

**Left Out:**

- **`modMulLongDouble` (KACTL `ModMulLL`):** a floating-point Barrett reduction (`01-principles.md`, Profiles: the 20% benchmark rule outside Core), valid only for `m < 2^63` with an 80-bit `long double`; Core `03-barrett.hpp` and `05-montgomery.hpp` own fast fixed-modulus products.
- **Cubic interpolation of values and derivatives (Davidon; NR 10.3 discusses and rejects it, with no routine):** not lighter, wider or more capable than `brentSearchRealBracketDerivative`, and no measured crossover.
- **maspypy `binary_search_real_abs_rel` (mixed absolute and relative tolerance):** `binSearchRealGeometric` with a `denorm_min` endpoint and `abs_tol` covers it.

### MA02 (2026-11-14)

Under Added, the first two items follow the adopt-all policy of 2026-11-08. The others joined at `/finish`, where the user reversed what the package session had settled alone.

**Added:**

- **`doubleFactorial` and `doubleFactorialExact` (row 05):** GMP `mpz_2fac_ui`; the Core modint evidence hands double factorial to this row.
- **`circularPermutation` (row 05):** OI Wiki 圆排列.
- **`multiFactorial` and `multiFactorialExact` (row 05):** GMP `mpz_mfac_uiui`; `doubleFactorialExact` wraps the exact form (user decision 2026-11-14).
- **`combiNonAdjacent` (row 05):** OI Wiki 不相邻的排列 (user decision 2026-11-14).
- **`logFactorialLarge`, `logBinomialLarge` and `logPermutationLarge` (row 05):** table-free (`lgammal`), the wider form beyond any table (user decision 2026-11-14).
- **`FieldCombinatorics` (Nyaan `Binomial_rational`; row 05):** factorial tables over any field where `1..n` are units, `Rational` included (user decision 2026-11-14).
- **`SieveOfErathSpf` (maspypy `spf_table`, suisen `Sieve`; row 04):** the SPF table by Eratosthenes, kept beside `LinearSieve` as faster below a measured crossover (23–35% fewer cycles from `n = 1000` to 5e4, a tie near 2e6, 6% more at 5e6) and again from 1e7 (24% fewer at 1e8) (user decision 2026-11-14).
- **`OddBitSieve` (cp-algorithms, suisen, Nyaan, PyRival bit sieves; row 04):** odd-only bit-packed primality with block prime counts beside the byte `SieveOfErath`, wider through its 16 times smaller table (`n` below `2^32`) (user decision 2026-11-14).

**Left Out:**

- **Wheel-30 bit storage (cp-algorithms, Nyaan):** it has `OddBitSieve`'s operations and its domain below `2^32` with a smaller constant, so it would be a second implementation (`03-cpp.md`, One API per Operation).

### Omission Sweep (2026-11-27)

Left out from the candidates of the 2026-11-27 catalog survey (`00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md`; user decisions in `00-Guidelines/23-Sweep Ledgers/omissions.md`, Recorded Decisions): second implementations and slower algorithms that Priority does not admit.

**Left Out:**

- **Solovay–Strassen test (HAC):** a Monte Carlo Euler-pseudoprime test, neither lighter, wider, faster nor more capable than the deterministic row 07 `isPrime` and row 36 `bpsw`, the ground of the recorded `fermatProbablePrime` omission (`01-principles.md`, Priority).
- **Sieve of Sundaram (WIKI):** O(n log n), slower than row 04 `SieveOfErath` and `OddBitSieve` on the same domain with the same results, and not half their lines (`01-principles.md`, Priority).

### Omission Sweep (2026-11-28)

Left out from the candidates of the 2026-11-28 sample of the sources the user placed (`00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md`, What Was Applied? (2026-11-28)).

**Left Out:**

- **Gauss-sum and finite-field primality tests (CRANDALL):** slower forms of the cyclotomy proof that `aprcl` (Jacobi sums) and `ecpp` give, with the same results and no wider domain (`03-cpp.md`, One API per Operation; `01-principles.md`, Priority); `aprcl` and `ecpp` wait in the backlog under row 36 since SUP38, so these stay out with them.
- **The Goldwasser–Kilian primality test (CRANDALL):** a slower elliptic-curve primality proof with the same certificate output as `ecpp` (Atkin–Morain, row 36's, in the backlog), not lighter once row 71 `pointCountSchoof` is counted, nor wider, faster or more capable (`01-principles.md`, Priority).
- **Willans's and Wormell's prime formulas (HACKERS):** exponential-time forms of row 31 `nthPrime` with the same results, not lighter, wider, faster or more capable (`01-principles.md`, Priority).

### Omission Sweep (2026-12-20)

The fifth omission sweep (`00-Guidelines/23-Sweep Ledgers/omissions.md`, Recorded Decisions, 2026-12-20) adopted operations into 55 Mathematics rows, Data Structures row 071 and Miscellaneous row 054, each named in its owning package's plan note or follow-up, and opened rows 083 to 089.

**Added:**

- **`toeplitzSolve` (row 044):** it joined beside Core Matrix's (`02-structure.md`, Tiers and Core Order; user decision).

**Left Out:**

- **`dirichletConvolutionTableMultiplicative` (OI):** left row 08, since `multiplicativeTable` with `h(p^e) = sum f(p^i) g(p^(e-i))` in its hook is OI Wiki's O(n) linear sieve, another form of the same operation (`03-cpp.md`, One API per Operation).
- **`nthTermCompanionMatrix` (NTNU):** O(d^3 log k), slower than row 15's `kitamasa` and `bostanMori` on the same prime-field domain and not half their lines; noncommutative coefficients have no contest source. It stays row 15's test oracle.
- **`sqrtModPrimeTonelliShanks` (LC, KACTL, OI):** `kthRootModPrime(a, 2, p)` answers Library Checker sqrt_mod and KACTL ModSqrt (user decision 2026-12-20).
- **`fpsPowBinary` (LC, NTNU):** `polyPowMod(a, k, x^n)` is the any-modint truncated power (user decision 2026-12-20).
- **`circulantDeterminant` (backlog row 44):** the shift instance of `permutantDeterminant`, which joined row 44; it left the backlog.
- **`connectedComponentsBySubset` (MAS):** left row 66, since Graphs row 53 `countConnectedSubgraphs` owns it (user decision 2026-12-20).

**Kept:**

- **`compositionByProjection` (row 052):** beside Core Poly `compose` (`02-structure.md`, Tiers and Core Order; user decision).
- **`Permutation` (row 064):** a wrapper calling Miscellaneous row 07 (user decision).

### Omission Sweep (2026-12-22)

RE05 read the full indexes of maspypy, Nyaan, ei1333, hitonanode, noshi91, suisen, tko919, OI Wiki and CSES against every inventory (`00-Guidelines/23-Sweep Ledgers/Docs/00-index-reread.md`; one verdict per entry in `00-Guidelines/23-Sweep Ledgers/index-reread.tsv`). It adopted operations into rows 008, 012, 014, 015, 016, 018, 020, 022, 024, 026, 028, 032, 034, 037, 038, 039, 040, 050, 051, 054, 057, 065, 066, 067, 070, 075, 077, 088, each named in its owning package's plan note or follow-up.

### Core-Only Operations (2026-12-22)

By the rule the user set on 2026-12-22 (`02-structure.md`, Tiers and Core Order), the operations under Added joined these rows: a contest source names them, and only Core had them; [00-sources.md](00-sources.md) lists the files read.

**Added:**

- **`transposedNttDoubling`:** row 013.
- **The trigonometric series, their inverses, `powerSumsOfValues` and `polyReverse`:** row 014.
- **Matrix algebra modulo 2, the Boolean product and power, and the floating-point decompositions:** row 016 (`qrDecompose`, `choleskyDecompose`, `eigenSymmetric`, `eigenGeneral`, `svd` and what they give).
- **`rankFactorization`:** row 016; it joined with them although Core lacks it too.
- **`partialFractions`, `sumOfExponentials`:** row 043; `padeApproximant`, `sumOfRationals` and `partialFractionSimple` stay beside Core `19-poly.hpp`.
- **`FrobeniusForm`, `diagonalizeTriangular`, `solveLinearSparse`:** row 044.
- **`charPolyDivisionFree`:** row 044 (Core `detBerkowitz`; the backlog kept `berkowitz` for want of a source over a ring).
- **`solveLinearLanczos`:** row 044, kept beside `solveLinearWiedemann` because it takes any shape (Priority, wider).
- **`fpsCompositionalInverseByProjection`:** row 052.

**Left Out:**

- **`UpperTriangular3d` (HIT):** a narrowing of the monoid `MatrixProduct` in Data Structures `000-monoids.hpp` with the same results (`03-cpp.md`, One API per Operation).
- **Jordan normal form (OI):** the page states definitions and theorems, no algorithm; `diagonalizeTriangular` covers the computed case a library has.
- **`conj`, `ldl`, loop hafnian, Hankel solve, block Wiedemann, BiCGSTAB, GMRES, preconditioners, `subresultants` and general Hermite interpolation:** no contest source found (an independent check of about 30 contest libraries, 2026-12-22), so Core alone has them. `ldl` is a lead since 2026-12-25, in the backlog.

### Omission Sweep (2026-12-25)

The scan of the libraries that Library Checker users link ([00-profile-libraries.md](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-profile-libraries.md>)) adopted operations into rows 002, 003, 007, 012, 014, 016, 017, 018, 022, 025, 026, 028, 040, 049, 053, 064, 067, 077, each named in its owning package's plan note or follow-up; [00-sources.md](00-sources.md#fetched-2026-12-25-omission-sweep) gives their contracts and sources. 38 candidates or leads went to the backlog.

## Backlog

Operations that no contest catalog asks for exactly wait in the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>), section 05-Mathematics, until a contest source asks for exactly one of them (`09-sources.md`, Scope Matching); restructure R3 (SUP38, 2026-12-15) moved 545 of this folder's planned or missing operations there ([research](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-scope-research.md>)); two returned on 2026-12-18 ([00-sources.md](00-sources.md#returned-from-the-backlog-2026-12-18-user-decision)). The dated sections above record what each sweep adopted, returned or planned on its day: an operation they name that its row no longer lists is in the backlog, and the inventory row decides.
