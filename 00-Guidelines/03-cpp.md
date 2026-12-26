---
paths:
  - "0[1-7]-*/**/*.hpp"
  - "**/*.cpp"
  - "96-Local Testing/**/*.py"
---

# C++

These rules hold for the C++ code of the library: what it may use, how a header is built, and how it looks. Open them before you write or review C++ code. `08-Python` follows `04-python.md` instead.

## Toolchain and Judges

- **Language:** GNU C++20, `-std=gnu++20`, compiled with `-O2`. C++23 features are not allowed.
  - GNU extensions are allowed: `bits/stdc++.h`, PBDS, `__int128`, `__builtin_*`.
  - Clang and MSVC are not targets. The coverage run builds with clang (`05-testing.md`, Coverage) and other checks may. Code clang rejects is fixed only when it is invalid C++ (ill-formed, with or without a required diagnostic, or undefined behavior), never for a clang-only quirk (user decision 2026-12-12).
  - A contest catalog (`09-sources.md`, Source Keys) decides which operations exist, never where the code must compile: the target judges are the three below (user decision 2026-12-12).
- **Compiler Floor:** GCC 14, checked with the local `g++-14`. Passing on a newer local GCC does not prove the floor.
- **Target Judges:** there are three.
  - Codeforces: GCC 14, Windows x86-64, `-static -Wl,--stack=268435456`, no `NDEBUG`.
  - AtCoder: GCC 15.2 Linux, `-march=native`.
  - Library Checker: GCC 15.2 Linux, `-march=native` too, which on its CPU enables AVX2, BMI2, and FMA without a pragma (the `compile` lines of its `langs.toml`, `051-library_checker-langs.toml`, read 2026-11-30).
- **Judge CPUs:** the pages were saved 2026-11-22 (`95-Resources/14-Web Pages/`, manifest `99-sources.json`).
  - Library Checker: an AMD EPYC 7B13 limited to one core on Google Cloud `c2d-highcpu-8`, with GCC 15.2 for C++17, C++20, and C++23 (`judge.yosupo.jp/help`, `001-library_checker-help.pdf`).
  - Codeforces: an Intel Core i3-8100 ("Judging on" in Polygon's index page, `002-polygon-index.pdf`).
  - AtCoder: no source for its CPU was found.
  - Local speed evidence is from neither of these CPUs (`05-testing.md`, Benchmarks, Other CPUs).
- **Codeforces Portability:** `long` is 32-bit there, so never use `long`, `unsigned long`, or `%ld`; use the aliases of Types. `std::random_device` and `std::chrono::steady_clock` are available everywhere.
- **System Calls:** for Codeforces, do not rely on `/dev/urandom`, `getrandom`, `mmap`, `sys/resource.h`, or POSIX-only headers in library code. There are two exceptions (user decisions 2026-12-12, 2026-12-22):
  - A Core full header may call `mmap`, `munmap`, `madvise`, `fstat`, and `fileno` under `#ifdef __linux__` when a portable path without them gives identical results (InfInt's arena, the fast I/O reader and writer).
  - `02-debug.hpp` and `02-debug_lite.hpp` may call `isatty` (`02-debug.hpp` `_isatty` under `_WIN32`) in `LOCAL` builds to turn colour off when their output is no terminal.
- **Stack Alignment:** the stack on Codeforces is aligned to 16 bytes only, so code an AVX2 target covers passes no object of 32 bytes or more by value to a function that may stay out of line; an `always_inline` kernel copies nothing and may take one (user decision 2026-12-06).
- **ISA Kernels:** they are compile-time guarded on `__AVX2__`, `__FMA__`, `__BMI2__`; the scalar path is the default. There is no runtime dispatch.
  - These three are the whole instruction set a header may name: a hand-written vector kernel uses nothing beyond them, a header may also read them to choose between two forms with identical results, and it reads no AVX-512 macro and no CPU name such as `__tune_znver3__` (user decisions 2026-11-30).
- **Target Pragma:** on judges without `-march=native` the user enables kernels with `#pragma GCC target("avx2,bmi2,fma")` after the standard includes and before the library's, or with the same options on the command line. Before `<bits/stdc++.h>` the pragma fails to compile `std::string` on GCC 14 (user decision 2026-12-06). The header never adds global pragmas or floating-point flags.
- **Inline Assembly:** it is allowed in a Core full header only (user decision 2026-11-17): behind a compile-time guard on its architecture, outside constant evaluation, beside a C++ path with identical results, and adopted like any other speed change (`05-testing.md`, Benchmarks). An empty-template barrier (`__asm__("" : "+r"(x))`) holds no instruction and compiles on every GCC target, so it needs neither the guard nor the second path (user decision 2026-11-21).
- **Assertions:** judges run with assertions enabled. An assertion must not change an operation's asymptotic cost and must stay out of hot inner loops; check preconditions once at the entry of an operation.
- **Without Assertions:** a violated precondition must stay bounded when `NDEBUG` removes the assertion: no infinite loop and no unbounded allocation (for example `while (n > 1 && n % p == 0)` instead of relying on `assert(n >= 1)`). The result may be meaningless; the process must still terminate within the operation's normal bounds.

## Headers

- **Includes:** `#pragma once`; include direct dependencies with relative paths, including `../01-Core/01-template.hpp` when aliases from it are used. There are no circular dependencies.
- **Compiles Alone:** a header compiles alone, with every other header, and across multiple translation units (inline functions and variables or templates; no non-inline definitions in headers).
- **Name Collisions:** there are none between the public names of a full and a mini type.
- **Macros:** no `#define` or `#undef` outside `01-template.hpp`, `02-debug.hpp`, and `02-debug_lite.hpp`: extraction copies declarations, never macros (`05-testing.md`, Extraction; user decision 2026-11-06).
- **Conditionals:** a preprocessor conditional tests only compiler and platform macros (`__AVX2__`, `__x86_64__`, `__GLIBCXX__`, `LOCAL`, `NDEBUG`). A measurement or configuration switch never lands, since each switch doubles the code a reader must follow. The validator rejects any other name, and `long` outside `long long` and `long double` (Toolchain and Judges). A test-build hook is an exception recorded in the validator's `SWITCHES` list (user decision 2026-11-18).
- **Default Type Arguments:** a deduced template parameter that stands for a library struct its header's include closure declares must default to it (`template<typename G = Graph>`, `template<typename P = point>`, `template<typename L = LCA>`; a container of such structs too, `template<typename Polygon = vector<point>>`).
  - So `grab` of the function brings the type, and the extraction probes instantiate the function where its other parameters have defaults too. Calls still deduce.
  - Callables, other sequences, scalars, problem-chosen monoids, and Core types (Core Type Parameters) take none, and a header does not include a type's header only for a default (user decision 2026-11-06).
  - `grab` infers a missing one from the members the template uses, and `05-extraction.py ops` fails on it in verified rows (`05-testing.md`, Extraction).
- **Core Type Parameters:** a contest header (`02`–`07`) takes each Core type or reducer an operation computes with as a template parameter, which dependents forward.
  - Its default is the mini or dependency-free code in the family's detail namespace. A full type runs only when the caller passes it (`phi<Montgomery64>(n)`, `bellTable<ModInt<998244353>>(n)`).
  - The short aliases `mint`, `iint`, and `FPS` belong to the minis; full types go by their struct names.
  - A full type without a mini that has no ISA code or reduction backend and includes only `01-template.hpp` and minis (today `Rational`, until its mini row is added) counts as a mini here.
  - Generic code uses only operations both tiers provide (`02-structure.md`, Inventory Contract), detects capabilities with `requires`, and names no full type or full-only concept.
- **Full-Only Operations:** an operation that needs a capability its mini still lacks records `full-only until <mini operation>` in its evidence document. The record stays while that operation is listed after `missing:` on the mini's `partial` row (`02-structure.md`, Inventory Contract), or, for a type with no mini yet, until its mini lands.
- **Missing Minis:** every full type has a mini (`02-structure.md`, Tiers and Core Order) unless its evidence records `No mini (user decision <date>)`. Until one of the two exists, `plan.py waiting` lists each type with neither a mini row nor a planned mini entry (`00-Guidelines/13-Plan/Docs/00-plan.md`, waiting).

## Lite Forms

- **What It Is:** a Lite form (user decisions 2026-12-11, 2026-12-12) is a short self-contained copy of one contest operation, for pasting and for the notebook. It follows the Contest profile wherever it sits (`01-principles.md`, Profiles), is no Core type and no operation of its own (One API per Operation), and the aggregates `998-basic.hpp` and `999-all.hpp` leave it out.
- **File:** the forms of a header sit in one file `<prefix>-<stem>_lite.hpp` beside it in `02`–`07`, sharing its inventory row, tester, and evidence document, with no row of its own. It includes only `01-template.hpp`, and every struct and function it defines is named with the suffix `Lite` (`dijkstraLite`).
- **Debug Lite:** `01-Core/02-debug_lite.hpp` keeps debug's macro names (`debug`, `trace`) instead of the suffix, since a contest file includes one of the two. It is the only Lite form in `01-Core`, where a type's hand-typed form is its mini (`01-principles.md`, Profiles; user decision 2026-12-19).
- **Length:** each form in a file (a struct or free function it defines, with what that uses) prints in at most 88 lines as `grab` prints it, printing, blank lines, and group labels not counted (Printing; user decisions 2026-12-20, replacing the count of the whole file of 2026-12-15, and 2026-12-23). Debug Lite, pasted whole, counts its file and has a cap of its own, 200 lines (188 by user decision 2026-12-22, raised for the names beside values: `10-decisions.md`, 2026-12-24 Debug Review).
- **Which Operations Get One:** an operation of `02`–`07` gets a form when `grab` prints more than 88 lines for it, counted the same way, and its row is `Basic` or `Advanced` (user decision 2026-12-20) or the notebook selects it (`07-notebook.md`), the session that adds it to the selection writing its form. `python3 '96-Local Testing/05-extraction.py' lite` lists those operations.
- **Algorithm:** a form copies its operation with the fastest algorithm of its header, or, when that cannot fit, the standard simpler one that does, its complexity line giving its own bound and the evidence the reason. When none fits, the operation gets no form and its folder's `Docs/00-notes.md` says why. The remaining lines take the members or companion functions contests use most; the evidence names those left out with the reason, and rows keep their order (user decision 2026-12-20). A slower algorithm a row keeps for asymptotically less memory gets a form of its own.
- **Assertions and Hooks:** a form keeps every assertion that keeps memory access in bounds (indices, ranges, boxes) and may drop the others. It keeps its full type's `debugView` hooks, fitted to its own fields, but no `<<`, which would repeat them; a form whose full type has no hook (its `<<` prints one token) keeps `<<` (user decisions 2026-12-20).
- **Types and Input:** a form's number type is a template parameter without a default (an exception to the defaults of Headers). Each folder states in its `Docs/00-notes.md` the one input convention its forms take (graphs `vector<vector<int>>` or `vector<vector<pair<int, lng>>>`, 0-based; in geometry one small point type, counted in each form). The forms of one folder that share such a type open with it byte for byte the same, so that two forms pasted into one file keep one copy (`grab` prints the first only) and the validator reports copies that differ (user decision 2026-12-14).
- **Names:** a form keeps its full type's names (user decision 2026-12-21). The validator checks the fields and the parameters, and `LITE_NAMES_PENDING` in `03-consistency.py` lists a form whose findings wait on a filed follow-up, with their count.
  - A field of a struct `XLite` whose header defines a struct `X` is a field of `X` or of a base of `X`, or, when `X` stores a monoid `m`, one of `op`, `e`, `mapping`, `composition`, and `id`, which replace it.
  - Where `X` holds a struct of its include closure (as a field's type or a template parameter's default), the form may inline that struct under names of its own, and its fields go unchecked.
  - A constructor parameter that initializes a field of any Lite struct takes the field's name (`N` for `n`) or a name `X`'s constructors pass to that field.
  - A public function `fooLite` or member `XLite::f` whose full `foo` or `X::f` has an overload with as many parameters names them as such an overload does; a form whose parameter count differs is left to review.

## Printing

- **Forms:** each header makes its types printable (user decision 2026-12-12); `02-debug.hpp` knows printing protocols only and names no library type. A header takes its printing when it is converted (Comments, Conversion).
  - `<<` is the contest output form and `>>` the input form, both operations of the row, written `<<` and `>>` there (`<< (stream)` only in a row that also names a shift `<<`). An operator a struct only inherits stands in its base's row alone (user decision 2026-12-20).
  - A type whose `<<` prints more than one token also has the hook `debugView`, the debug form.
- **The Hook:** `debugView(x, out)` is a hidden friend template only debug instantiates. It describes the value with `out(value)`, `out("name", value)`, or `out.node(depth, label, value)`, reports nodes by index, and never follows pointers. Nodes that only `Debug::tree` and `Debug::dot` should show, and edges between them (`out.edge(u, v, label)`, which only `Debug::dot` draws), stand behind `if constexpr (requires { out.edge(0, 0); })`, with the values for every other reader in its `else` (user decision 2026-12-24). It is no operation (One API per Operation).
- **Not Counted:** `grab` keeps the hooks and `<<` with the protected helpers only they call, the notebook prints them marked optional, and no line count includes them (user decisions 2026-12-12, 2026-12-20).
- **Format:** `<<` writes plain contest output: each value as the stream formats it (floating point in the stream's precision), without brackets, `INF`, or limits (an InfInt infinity prints `INF`). What debug prints from the hooks (brackets, `INF`, layout, limits, trees) is the format of `01-Core/Docs/00-notes.md` (Template and Debug); Python's `__repr__` follows it (`04-python.md`) (user decision 2026-12-20).
- **What `<<` Prints:** it depends on the shape, items apart by one space (user decisions 2026-12-19, 2026-12-20).
  - An array structure prints its current values. A structure that keeps no input prints the array it stores.
  - A grid prints one row per line, 3D planes apart by a blank line. An array of any dimension count prints flat in row-major order (its hook gives the shape).
  - A persistent structure prints its newest version (its hook lists every version).
  - A DSU prints each vertex's leader, a hash its digest, a record its fields in declaration order, and a set or multiset its elements in order.
  - A container of functions (Li Chao, CHT) prints its functions in id order as `m b`.
- **Which Types:** every struct the row names gets `<<`, a result struct whose fields the row names included, and an alias of a type the header does not define none (`01-template.hpp` gives its `lll` and `ulll` a stream `<<`). `>>` exists only for a value read from contest input. `<<` and the hook take `const` values, through a `const` protected walk where reading would mutate (path compression).

## Types

| Alias | Underlying | Use |
|---|---|---|
| `int` | | indices, sizes, counters that fit 31 bits |
| `uint` | `uint32_t` | packed words, masks, intentional wraparound |
| `lng` | `int64_t` | signed 64-bit values |
| `ulng` | `uint64_t` | unsigned 64-bit words and modular arithmetic |
| `lll` / `ulll` | `__int128_t` / `__uint128_t` | wide intermediates |

- **Width:** prefer `int` for indices; use `lng` only when 31 bits do not suffice. Pick intermediate widths as deliberately as stored widths: no silent overflow outside explicitly modular unsigned arithmetic.
- **Sizes:** use `size_t` only where a standard interface requires it (`std::bitset`, `index_sequence`, allocators). A container's `size()` being unsigned does not require unsigned loop variables.
- **Small Types and Aliases:** `int8_t`, `uint8_t`, `int16_t`, `uint16_t` have no aliases; use them as spelled. Aliases are exact type identities.
- **Changing a Type:** changing a signedness or width is a semantic change: review preconditions, overflow, comparisons, sentinels, and deduction, and update tests.

## API Contracts

- **Ranges:** zero-based indices and half-open ranges `[l, r)`; document any exception in the comment above the operation.
- **Documented Contract:** every struct and free function has one (a type's `friend` algorithms and `static` builders are part of the type's contract): domain and width limits, exactness, result meaning, mutation, setup or reset requirements, aliasing and ownership, cache lifetime and what invalidates it. A `64` suffix describes storage, not support for every 64-bit modulus; state the real range.
- **Preconditions and No Answer:** preconditions take `assert`. A valid no-answer result is a non-colliding sentinel, a `bool` status plus out-parameter, or a small status enum. Use `std::optional` only when those are more cumbersome. Absence is never the same value as a legitimate empty or zero result.
- **Exact and Approximate:** such variants have distinct names and contracts even when they share code. State tolerances and coordinate bounds.
- **Randomness:** randomized algorithms and hashes take their seed or base as an argument, for a reproducible run; one with a default draws it once per process, shared by all objects (`CustomHash::rnd`, in a Lite form the clock), never a fixed number (user decision 2026-12-23). They state whether failure is Monte Carlo (wrong answer with probability p) or Las Vegas (runtime only).
- **Monoids:** an operation over an associative fold takes a monoid `M` (`S`, `op`, `e`; an acted monoid adds `F`, `mapping`, `composition` new after old, `id`), never a separate identity and function. Presets, adapters, and laws: row 00 of `02-Data Structures`.
  - A structure stores the monoid as `[[no_unique_address]] M m`, constructors and functions take a defaulted `M mon = {}` as their last argument (`LCAFold` keeps its optional `root` after it), and calls go through the object (`m.op`), so presets, stateful structs, and lambdas through `Monoid`/`ActedMonoid` all work.
  - Range products are `prod(l, r)` and `allProd()` (products along a walk or tree path keep `fold` and `pathFold`).
  - Carrying a value `x` through a range under an action of the monoid is `fold(l, r, x, act)` (left to right, `act(x, s)`) or `foldRight(l, r, x, act)` (right to left, `act(s, x)`).
- **Access:** these rules hold (user decision 2026-12-11):
  - A member function of a struct its inventory row names is public when the row names it or when it is a constructor, destructor, operator, conversion function, or protocol name (`begin`, `end`, `rbegin`, `rend`, `size`, `empty`, `data`, `swap`, `get`, `hash`, the hidden friend `debugView` of Printing). Every other member function is a helper.
  - The helpers stand last in their struct, after one blank line and one `protected:` written at the struct's own indentation, the `friend` declarations they need first. Fields, nested types, aliases, and constants stay public, and the struct holds no other access label.
  - A declaration of the same header outside the struct that calls a helper is declared its `friend`. A tester reaches a helper through a struct it derives (`struct Open : T { using T::helper; };`). Another header calls only what the row names.
  - A header not yet converted (Comments, Conversion) keeps its helpers where they are until its conversion.
- **Type Headers:** they have no public free functions. A type header is every `01-Core` header except `01-template.hpp`, `02-debug.hpp`, and `02-debug_lite.hpp` (full and mini), and every `02-Data Structures` header whose inventory row starts with a struct (structs and their operations, not rows of standalone functions such as `008-monotone_stack.hpp`). Every public operation of the type sits with the type, but for the Two Exceptions. These rules hold:
  - An operation that takes at least one value of the type is a `friend` defined inside the struct, operators included (`exp(f, n)`, `gcd(a, b)`, `a * b`). ADL alone finds it, so it never collides with a `std::` or Mathematics function of the same name.
  - An operation that builds a value of the type from other data is a `static` member (`Poly<T>::interpolate(xs, ys)`, `Poly<T>::cyclotomic(n)`).
  - An operation of the family that does not depend on the type's template parameters is a `static` member of one non-template companion struct named `<Type>Companion`, declared directly after the type (`PolyCompanion::convolutionLng(a, b)`). Companion functions keep the family word in their names. A header has at most one companion; a non-template type puts these in the type itself.
  - Kernels, caches, and helpers shared by these stay in `<family>_detail` and are not public API.
  - A mini (`*mini.hpp`) follows the same rules under its own names (`PolyMiniCompanion`, `polymini_detail`).
- **Two Exceptions:** each is defined in its detail namespace and made public by a using-declaration after it:
  - `batchSqrt` of `01-Core/07-modint.hpp`, a function on plain words that belongs to no residue type (user decisions 2026-11-25, 2026-11-29);
  - `monoidPow` of `02-Data Structures/000-monoids.hpp`, which takes any monoid and belongs to no preset (user decision 2026-12-22).
- **Free Functions:** every `02`–`07` header that is no type header keeps them, including algorithm headers that define result or helper structs (suffix array, suffix automaton, dominator tree, compression, and similar builders) and the geometry primitives and graph representations whose operations are free (`03-Geometry/001-point.hpp`, `002-line_segment.hpp`, `006-circle.hpp`, `04-Graphs/001-graph.hpp`). Never wrap an algorithm in a struct only to hold it.
- **Detail Namespace:** shared helpers for one family go in one `<family>_detail` namespace in the same header, indented four spaces, closed with `} // namespace <family>_detail`, never re-exported with `using namespace`. No nested detail namespaces, no anonymous namespaces in headers, no `internal` or `utils` namespaces.

## One API per Operation

- **One Form per Context:** an operation has one form per context. A context is where a reader looks for it: a type's members, a row's family, or a named family inside a row (unlabelled beside labelled constructions).
- **What Goes:** an operation or header is removed only when another public operation in the same context already has exactly its purpose and results and the only differences are these forms:
  - another function name;
  - an index base or range convention;
  - an argument or result shape (out-parameters, a pair with a sentinel, a flag choosing between operations, a projected field, a one-vertex overload of a multi-source function);
  - a legacy default argument (`modPow`'s `INF64` modulus);
  - a narrowing;
  - a legacy input format a builder converts;
  - a second include path.
- **Second Implementations:** a second implementation of an algorithm, with the same domain and results as an existing operation, goes too. Neither it nor a form of What Goes is added; the owning package removes existing ones (`/package` with `duplicates.md`), and its evidence document maps each removed name to its replacement.
- **What Stays:** any other difference, however small, makes a separate operation that stays:
  - a different algorithm, a slower one when `01-principles.md` (Priority) admits it (Edmonds–Karp beside Dinic, Kuhn beside Hopcroft–Karp);
  - another unit, scale, or derived formula (`Timer::elapsedMs` beside `elapsedSec`, `ceilDiv` beside `floorDiv`);
  - a named special case or batch form (`Fenwick::get`, `lastTrue`, `TwoSat::setValue`, `phiTable`, `CoordinateCompression::ranks`);
  - a larger or different domain, including inputs the other rejects (`maxZeroSubmatrix`, `LiChaoTree`);
  - reuse of a caller's precomputation (`fctGcd`, `convexHullSorted`).
- **Only Form:** an operation's only form stays even when closed-range or sentinel-based (`solveModEq`).
- **Wrappers and Compositions:** they stay too. Each calls the operations it wraps or composes; a copy of their code needs a case-by-case reason, such as cutting a heavy dependency, recorded in the folder's `Docs/00-notes.md`. Its name follows `02-structure.md` (Operation Names).
  - A wrapper offers an operation in another context (Mathematics `Permutation` beside Miscellaneous row 07, `Ball::rationalInInterval`, `unlabelledSequence` beside `labelledSequence`).
  - A composition combines public operations, and a contest source names it as a task (`01-principles.md`, Completeness), one-problem tricks included (`bernoulliPolynomial`, `staticRangeInversionsFenwick`).
- **Kept by Decision:** although they differ only in form, these stay: type aliases and the template macros, `tryX`/`X` pairs, and intended duplication (minis, `08-Python`, the contest implementations of Core operations, `02-structure.md`, Tiers and Core Order).
- **Not Operations:** public data members, the helpers under `protected:` (API Contracts), Lite forms (Lite Forms), and the `debugView` hooks (Printing).
- **Pinned Extractions:** a pinned unchanged extraction (`03-consistency.py` checks its `OLD` hash) keeps its body until its package rewrites it; only its inventory row drops the duplicates now.
- **Confirmed List:** decisions and the list are in `00-Guidelines/23-Sweep Ledgers/duplicates.md`.

## Style

### Lines and Lists

- **Indentation:** four spaces.
- **Line Length:** these rules hold (user decision 2026-12-06). A line holds at most 135 characters without its indentation; a comment keeps 120 (Comments) and a preprocessor line is exempt. A longer line breaks at existing white space only, and white space is all that changes: the tokens stay as they are, but for a string literal split in two.
  - A block moves its body to the following lines, one level deeper, and closes by Closing Braces. Each branch of an `if`/`else` chain then starts its own line, and `template<...>` may stand on a line of its own.
  - Several statements on one line split between statements, at the same level, and a statement tagged `// guard` (Comments) ends its line.
  - One statement breaks as Broken Statements says.
  - A string literal that is too long splits into adjacent literals; a braced list of values follows Wrapped Lists.
- **Broken Statements:** one statement breaks before a binary operator, `?`, or `:`, or after a comma, at the shallowest nesting that fits and there at the operator that binds least (user decision 2026-12-06). Its continuation starts in the column of the first token of what the break divides (user decision 2026-12-12):
  - Inside brackets that is the token after the innermost bracket that encloses the break.
  - Outside every bracket it is the token after the last assignment operator or `return` before the break, and for a declaration of several variables broken after a comma its first declarator.
  - Where that is the column of the block the broken line opens, the continuation stands one level deeper than the block.
  - A continuation's length counts from the indentation of its statement's first line.
  - A statement with a break that has no such column (after `=`, before `requires`, an expression without assignment or `return`), or whose rest does not fit from it, continues one level deeper instead, two when the broken line opens a block.
  - A lambda passed as an argument moves its body to the next line instead when a break would fall inside it.

  ```cpp
  uint neg = symbolMask<2>(m) ^ symbolMask<3>(m)
             ^ symbolMask<5>(m);
  return k < s[1] ? chains<2>(a, out)
         : k < s[2] ? chains<4>(a, out) : chains<8>(a, out);
  constexpr int INV_TABLE = 65536, INV_PRIME = 262144,
                INV_SKEW = 8;
  ```
- **Checking the Length:** the validator checks the cap on the headers in `CONVERTED` (Comments, Enforcement). A header takes the cap when it is converted (Comments, Conversion), with the unchanged token sequence (adjacent string literals joined; `06-compare.py tokens <header> [ref]` compares it) as its evidence. Where declarations move too, the unchanged blocks and machine code (`06-compare.py same <header> --moved`; `05-testing.md`, Benchmarks) stand in its place (user decision 2026-12-23).
- **Wrapped Lists:** a braced list of values that does not fit one line (an array, vector, or struct initializer, a nested list, an initializer list passed as an argument or looped over) takes the first or second form below (user decision 2026-11-21):
  - When its first item follows the opening brace on the same line, each later line starts under that first item.
  - When the opening brace ends its line, each line of items is indented four spaces from the line that opens the list.
  - In both, the closing brace follows the last item on its line, `;` or the code that continues follows it there, and each line is filled to the line length before the next begins (user decision 2026-12-06).
  - Parenthesized argument lists and long expressions follow Broken Statements, also when broken within the cap.
  - Existing lists change when their file is next edited, and the validator does not check the forms yet.

  The lists below are cut short to show the two forms; a list that fits one line stays on it.

  ```cpp
  vector<int> small = {2, 3, 5, 7, 11, 13,
                       17, 19, 23};
  inline constexpr uint16_t TABLE[8] = {
      15591, 2018, 166, 7429,
      8064, 16045, 10503, 4399};
  ```
- **Braces:** they stand on every `if`, `else`, loop, and similar statement; ternaries excepted. Single-line blocks have spaces inside: `if (ok) { work(); }`.
- **Closing Braces:** a multi-line block ends on the line of its last statement, `return res;}`. This applies to control blocks, function bodies, and lambda bodies, and nests: `}}`. `else` starts a new line after `;}`. Exceptions: struct, class, union, and enum bodies end with `};` on its own line; namespaces end with `} // namespace name` on its own line.
- **Steps per Line:** one logical step per line: a short method may be one line; tightly coupled statements may share a line (`u = find(u); v = find(v);`); unrelated setup, mutation, and branching are split. Keep loop headers and short braced conditionals compact.

### Names

- **Case:** structs `CamelCase`; functions and methods `camelCase`; fields and locals short lowercase or `snake_case`; compile-time constants `ALL_CAPS`; `constexpr` functions stay `camelCase`. Protocol names, operators, aliases such as `mint` and `iint`, template parameters such as `T` and `MOD`, and constructor size parameters such as `N` and `M` are exceptions.
- **Same Concept:** use the same name for the same concept everywhere: `n` size, `m` second size or edge count, `l`/`r` range bounds, `i`/`j`/`k` indices, `u`/`v` vertices, `w` weight, `x`/`y` coordinates, `res` result.

### Order and Spacing

- **Order in a Struct:** group methods: construction (including `static` builders), access, mutation, queries, `friend` operators, then `friend` algorithms grouped by family, then the helpers under `protected:` (API Contracts); one blank line between groups, which holds the label in a labelled struct (Comments, Labels); keep tiny overloads together. `19-poly.hpp` instead keeps each `static` builder inside its algorithm family. Never reorder data members to satisfy layout.
- **Order:** these rules hold (user decision 2026-12-23; *(judged)* marks what `@reviewer` decides, the validator checks the rest):
  - At file scope and in detail namespaces a function stands below everything it calls *(judged for templates, where the compiler does not complain)*. This rule wins over the others here.
  - Functions and structs at file scope stand in groups, one task per group, from the most basic task to the most specialised. In a group a base form comes first and its variants directly after it: a name that adds a word to the base name, its inverse, or its mirror. A variant that its base form calls stands directly above it *(judged)*.
  - A result struct stands above the first function that returns it. An alias or a deduction guide follows its type.
  - A detail block stands directly above the first declaration that uses it, above the label when that declaration opens a group.
  - Pairs stand in one order (user decision 2026-12-24): min before max, previous before next, left before right, front before back, push before pop, prefix before suffix. An alias still follows its type (`MaxGain` before `MinGain`).
  - Two structs of a folder that share methods hold them in the same order, reads and changes compared separately. Monoids are exempt.
  - A new function that these rules leave open goes at the end of its group *(judged)*.
- **Spacing:** these rules hold (user decision 2026-12-23):
  - Exactly one blank line separates two declarations at file scope or in a detail namespace.
  - None separates overloads of one name, a type from the alias or deduction guide after it, or one-line aliases, constants, variables, and forward declarations that follow each other.
  - A label has two blank lines above it at file scope, one in a struct, and always one below.

### Expressions

- **Pointers and References:** attach `*` and `&` to the name: `T *p`, `T &x`, `T &operator+=(const T &o)`.
- **Template Parameters:** they are declared with `typename`, never `class`, template template parameters included (`template<template<typename> typename W, typename T>`; user decision 2026-12-24). The validator checks it on `01`–`07` and the C++ files of `96-Local Testing`; `07-modint.hpp` follows with SUP36.
- **Casts:** functional `T(x)` when unambiguous; `static_cast` otherwise; never hide a narrowing with a cast. Comparing a signed index with an unsigned size is acceptable when the bound is justified.
- **Lambdas:** a named one is `auto f = [&](args) -> T { ... };` with the return type only when deduction is ambiguous. Recursive lambdas take `auto &&f` first and call `f(f, ...)`.
- **Arithmetic:** prefer `std::midpoint(l, r)` where its rounding fits. Constant factors first: `2 * n`, `32 * k`.
- **Standard Names:** qualify them with `std::` except this closed list: `int8_t uint8_t int16_t uint16_t int32_t uint32_t int64_t uint64_t size_t ptrdiff_t string string_view istream ostream cin cout cerr pair tuple array bitset vector deque priority_queue queue stack map multimap unordered_map unordered_multimap set multiset unordered_set unordered_multiset abs max min gcd lcm reverse sort swap lower_bound upper_bound binary_search unique fill iota accumulate next prev`. Everything else, including `move`, `forward`, `exchange`, `midpoint`, traits, and concepts, is qualified.

## Comments

### Shapes

- **Allowed Shapes:** in every converted header (Conversion below; user decisions 2026-12-04 for Core full headers and 2026-12-05 for all others) a comment is one line of at most 120 characters in one of these shapes, and a header holds no other comment:
  - the complexity line (Complexity Comments), only on an operation the header's inventory row names;
  - the contract line, the data line, and the tag `// guard`, as below;
  - the namespace closer (API Contracts);
  - the group label (Labels), which stands above a group and not above a declaration.
- **Exempt Headers:** `01-Core/02-debug.hpp` and `02-debug_lite.hpp` take the shapes without complexity lines, and `01-Core/01-template.hpp` holds no comment but its motto line (`06-online.md`).
- **Contract Line:** `// D: ...; R: ...; E: ...; N: ...`: the domain the caller must meet (`D`), the result (`R`), the effect on an argument or on state (`E`), and the no-answer value (`N`).
  - Each clause appears at most once, in this order, and only where the signature does not show it; an operation whose contract is evident carries no line.
  - It stands directly above its declaration, below the complexity line when there is one, on a public operation and on an internal function alike: `// R: out = a^(-1); N: false when gcd(a, mod()) != 1, out unchanged`.
- **Data Line:** `// name = ...`, directly above a table, field, or constant: what an entry, value, or bit means, as an equation whose first name the next line declares (`NAME_*` for a family of constants). Further equations follow after `; `: `// p = the primes, one per lane; ni = p^(-1) mod 2^32`.
- **Guard Tag:** `// guard` trails a line a reader would remove or simplify with every test still passing. It is the only trailing comment and the only comment inside a function body. What each one protects stands under `### Internals` in the Contracts: an item `` - `declaration` `` per function holding guards, and below it one `` - Guard, `statement`: reason `` per tagged line.
- **Notation in Comments:** contract and data lines write formulas in the notation of complexity lines (` * ` for every product, `b^(-1)`, binary operators between spaces), may use comparisons, `mod`, and `in [a, b)`, and end without a full stop. No comment names a date, a package, or a file.
- **Everything Else:** the rest (full contracts, staleness and invalidation rules, sentinel policies, proofs, provenance, measurements, the reason for a form and for each guard) goes to the header's evidence document under `## Contracts`, one subsection per struct or function family in the shape of `02-structure.md` (Header Documents), linked from the inventory row. A fact cut from a comment that the document lacks moves there in the same change. This holds for every header.

### Labels

- **Label Line:** `// --- NAME ---`, alone on its line, names a group of functions, structs, or methods. The name has one to four words and at most 36 characters, uses only capitals, digits, spaces, and hyphens, says what the group is for (never `OTHER` or `MISCELLANEOUS`), and stands once in its file scope or struct (this and the rest of Labels: user decision 2026-12-23).
- **Which Files:** a file gets labels when 8 or more functions and structs at file scope carry a complexity line, overloads counted once. So does a file of three or more that mixes structs with free functions, so that a function stands beside the struct for its task (user decision 2026-12-24).
- **Which Structs:** a struct gets them when it has 15 or more public member functions; overloads count once, all operators together once, helpers and `debugView` not at all.
- **Below the Limits:** there are no labels.
- **Lite Files:** a Lite file or struct counts for itself, but its order follows the full header; a helper in it stands directly above its first user *(judged)* and is not counted.
- **Above the First Label:** in a file stand only detail blocks and the types they need; in a struct only fields, nested types, aliases, constants, and `static_assert`. Everything else public stands under a label.
- **Group Size:** a group at file scope holds two to ten functions and structs, one alone only when it fits no other group *(judged)*.
- **Labels of a Struct:** they stand in this order without the empty ones *(which method goes where is judged)*. Helpers stay under `protected:` without a label.
  - `CONSTRUCTION` fills the object from nothing (constructors, destructor, copy and move, `static` builders, `build`, `reset`, `reserve`).
  - `ACCESS` reads what is stored (`[]`, `size`, `begin`, `values`).
  - `MUTATION` changes it, also when the method returns something (`pop`, `rollback`, `swap`), with `clear` last (user decision 2026-12-24).
  - `QUERIES` computes an answer, `()` included, and a cache the caller cannot see is no change. With more than ten queries, task names of two to ten methods each (`SUBSTRINGS`, `OCCURRENCES`) replace it.
  - `OPERATORS` holds the other operators, conversions, `<<`, `>>`, and `debugView`.
  - `ALGORITHMS` holds the `friend` functions that are no operators and `static` functions that build nothing.

### Enforcement

- **Validator:** on the headers and modules in `CONVERTED` of `03-consistency.py` it rejects a comment outside these shapes, inside a function body, not directly above its declaration (a label excepted), over 120 characters, or naming a date, package, or file, and a `### Internals` that lacks a tagged line or lists one the header does not hold (`96-Local Testing/00-Tools/20-consistency_tester.py`).
- **Layout:** a converted header outside `LAYOUT_PENDING` of `03-consistency.py` also keeps Order, Spacing, and Labels as far as a script can see them (`_00_layout.py`), and its document the shape of `02-structure.md` (Header Documents). Never held to these are `01-template.hpp`, `02-debug.hpp`, `02-debug_lite.hpp`, and the aggregates, which hold no groups. `LAYOUT_PENDING` lists the headers converted before 2026-12-23; SUP51 empties it (SUP36 for `07-modint.hpp`), and no other package waits for it.
- **Reviewer:** `@reviewer` checks the rest: that a complexity line stands on a public operation, that each contract and data line is true and needed, and that each tag's reason is true.

### Conversion

- **Scope:** a package writes every header and module it creates or changes in the shapes, the whole file, with its Contracts (user decision 2026-12-05), a header also within the line length of Style (user decision 2026-12-06) and with its helpers under `protected:` (API Contracts; user decision 2026-12-11), and adds it to `CONVERTED`.
- **Conversion Order:** printing (Printing) and its test (`05-testing.md`, Coverage) are part of a conversion, which runs in this order (user decisions 2026-12-20, 2026-12-23):
  1. comments and line length, shown by the unchanged token sequence (Style);
  2. access labels;
  3. order, spacing, and group labels, shown by the unchanged blocks and machine code (Style);
  4. printing and its test;
  5. the document's Contracts and other sections, then its Overview (`02-structure.md`, Header Documents).
- **Who Converts:** the packages below convert the files they name. Each other file is converted by its package when it next changes it. `96-Local Testing/08-migration.py` names each file's owner, `/package`'s brief lists a package's files (step 4), and the validator fails on a file with none.
  - SUP36 converts the Core full headers left by then.
  - SUP35 converts `01-template.hpp`, the aggregates of every folder (Core's included), the headers of verified rows of `02`–`07` (its first run: the 67 of 2026-12-19; user decision 2026-12-20), and the minis and Python modules (`04-python.md`) of verified packages with no open follow-up (user decision 2026-12-19).
  - The debug rework package (SUP41) converts `02-debug.hpp`.

### Headers Not Yet Converted

A header not yet converted keeps these rules of 2026-12-01.

- **Four Kinds:** a comment is one line of at most 120 characters (a complexity line may be longer) and of one of four kinds (user decisions 2026-12-01, replacing the test of a trick or invariant not evident from the code):
  - the complexity line (Complexity Comments);
  - a note line, at most two directly below a complexity line: the domain of each argument or template parameter, the no-answer value or what is asserted, for an internal helper the value it returns as a formula, a lifetime or aliasing condition, for example `// mod in [1, 2^32); inv asserts a unit; sqrt returns -1 when no root.`;
  - an invariant or encoding: a fact the code after it relies on and does not state (a range, a loop invariant, the meaning of a field, table entry, constant, or bit);
  - a guard, on a line a reader would remove or simplify with every test still passing: what it protects, in a few words.
- **Never in a Comment:** why a form was chosen, a measurement or a speed claim; history, dates, decisions, package ids; a reference to a test, document, or file; staging, dispatch, and invalidation rules, which are contracts; a derivation longer than one statement; a paraphrase of the name or of the line. In doubt the comment is deleted, and it stays deleted when a reader with the header's Contracts open can still verify the line and is not tempted to change it.
- **Comment Count:** a struct, free function, `friend` algorithm, or `static` builder carries at most three comment lines directly above it: the complexity line, alone on its line, and its note lines (user decision 2026-12-01, replacing the note written after `;` on that line and the limit of two lines). Elsewhere at most two comment-only lines follow each other. A file may open with one comment line. No block comments.
- **Rejected by the Validator:** a verified header with more than two consecutive comment-only lines, or more than three where the first is a complexity line (`// T:`, `// S:`), or with counted comment-only lines above 8% of its non-blank lines.
  - A complexity line and the note line directly below one are not counted (user decisions 2026-11-14: required lines never count; 2026-12-01: the first note line holds the words that stood on the complexity line). A trailing comment is not counted, and one counted line is always allowed.
  - `02-Data Structures/000-monoids.hpp` is exempt from the 8% share, which the user kept when the comment rules changed (user decision 2026-12-01).

## Complexity Comments

- **Place and Form:** one comment line, holding the bounds and their conditions only (Comments), directly above every struct and free function except template and debug code, and in a header under the shapes of Comments above the operations its inventory row names and no internal helper.
  - Functions and simple structs take `// T: O(...); M: O(...)`. Structures with setup, update, and query take `// S: O(...); U: O(...); Q: O(...); M: O(...)`.
  - Components are separated by `; ` (user decision 2026-12-04); a header not yet converted (Comments) still writes `, `.
- **Notation:** these rules hold (user decisions 2026-12-01):
  - A component is its letter, `: `, and one or more bounds separated by `, `. A bound is `O(...)` or `NA` (inapplicable), never a reference to another function in its place.
  - Inside `O()` the binary operators `+ - * /` stand between single spaces, `^` is attached without spaces, a function takes parentheses with its arguments separated by `, `, and no multiplication is implicit: `O(n * m^2)`, `O(x / log(x))`, `O(a * log(b) + c * log(log(max(n))))`.
  - After a bound come its labels: `amortized`, `expected`, `at compile time`, `per <unit>`, `for <condition>`.
- **References:** a component whose bounds are another declaration's is the reference `as name` in place of a copy (`// T: as tryInv; M: O(1)`): `name` carries a complexity line in the same header or one it includes whose component of that letter holds bounds, which the validator checks (user decision 2026-12-04, replacing the bound written in full and tagged `[as name]`, which a header not yet converted keeps).
- **Length:** a complexity line holds at most 120 characters like every comment, a header not yet converted excepted: the worst case first, then the cases that fit, the others in the Contracts (user decision 2026-12-04).
- **Symbols:** `n`, `m`, `k`, `q` sizes and counts; `V`, `E` vertices and edges; `w` word width; `b` bit length; `L` string length; `S` alphabet size; `out` output size; a public member or constant as the code writes it (`mod()`, `MOD`, `N`); `abs(e)` for an absolute value. Define any other symbol in the `D` clause of the contract line (`D: p = mod() = q * 2^s + 1 prime`), or in a note line where the header is not yet converted.
- **Worst Case First:** state it first; a second bound of the same component names its case with `for <condition>` (`T: O(log(p)^2) expected, O(log(p)) for p = 3 mod 4`), never `O(a) or O(b)`.
- **Memory:** `M` is stored data for a struct and auxiliary space for a function, excluding caller-owned inputs. A workspace, cache, or output term that exceeds the stored bound is a second bound with its label: `M: O(n), O(n^2) for the workspace`.
- **Methods, Kernels, Big Integers:** a method, `friend` algorithm, or `static` builder gets its own comment only when its bound differs from the struct comment. ISA kernels need no comment; the public dispatcher's bound covers them. For big integers distinguish operation counts from bit complexity.
