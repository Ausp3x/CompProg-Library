# 02-debug.hpp — Evidence

`02-debug.hpp` (package C01 with `01-template.hpp`; see [01-template.md](01-template.md)) is the `LOCAL`-only formatting and tracing layer. It claims no general C++ reflection.

## Contracts

The format itself (brackets, `INF`, layout, limits) is [00-notes.md](00-notes.md) (Template and Debug); this section states what the format leaves open and each operation's domain. Decisions marked SUP41 were made by SUP41 and confirmed by the user (user decision 2026-12-22).

### Debug::to_string

`Debug::to_string(x)` returns the text `debug(x)` prints after its prefix. One builder turns the value into a tree of nodes and one layout pass writes it. What prints a type is asked in this order: `debugView`, `debugString`, the built-in kinds below, `<<`, `val()`, an enum's number, an aggregate's members; a type none of them covers is a compile error naming the hooks.

- Scalars: `bool` and bit proxies (`IS_BIT_PROXY`: a class convertible to `bool` with `flip()`) print `true` and `false`; `char` is quoted; every other integer prints its digits, 8-bit ones too. Floating point prints the shortest text that reads back to the same value (`std::to_chars`; `long double` in its own format); `__float128` is outside the domain.
- Strings, character arrays and pointers print in double quotes and need NUL termination unless they carry a length; a null pointer prints `nullptr`. Control characters print as `\0`, `\a`, `\b`, `\t`, `\n`, `\v`, `\f`, `\r` or `\x1b`; quotes, backslashes and bytes from 128 on stay as they are.
- `queue`, `stack` and `priority_queue` print their backing container in its order (`Debug::container`), a heap in heap order.
- `optional(value)`, `nullopt`, `variant[index](value)`, `variant(valueless)`, `monostate`; pairs, tuples and types with `tuple_size` and an ADL `get` in parentheses.
- Aggregates of at most eight members, arrays included, print as tuples, an empty one as `{}`; a larger one prints a marker naming the hooks. References, bit-fields and bases are outside the domain. `aggregateSize` counts the members by how many `{}` initialize the type, or, when a member cannot be initialized by `{}` (no default constructor, or an explicit one), by how many values convertible to anything do, each array then outside the domain.
- Enums print through their own `<<`, else as their number. An unscoped enum whose stream text is its number or its raw byte has no `<<` of its own. The number has the width of the underlying type for `bin` and `hex`; an unscoped enum as wide as its promoted type takes that type, so that `INF` applies to it.
- NaN prints `nan` whatever its sign; `std::complex` prints as the tuple of its parts.
- Ranges print in iteration order; one that iterates only when not `const` is copied. Unordered containers and PBDS hash tables print sorted by key when the key has `<`, else in iteration order. A range must be finite; a single-pass one is read once.
- `<<` and `debugString` text drops its trailing line breaks, keeps inner ones under its first column, and is aligned as a number when it is `INF` or a decimal number as a whole, signed or not (`1-2` and `e4` are text).

### Layout

- Padding covers the outermost sequence that spans several lines, map keys and `true`, `false` and `INF` included: floats are filled on the right so that their points align, then everything on the left to one width (SUP41).
- A sequence of at least two elements goes one element per line when an element is a sequence, a string or a bitset; a map entry counts by its value. Everything else stays on its line.
- A record that spans several lines or exceeds 120 columns opens with `[`, puts each field on its own line two spaces further in, and closes after the last field (SUP41). A record inside one being tried on one line is not tried again, so nested broken records cost the text times their depth, and a try ends at its first line break or past 480 bytes.

### Shortened Output

- The count is of range elements that are not nonempty sequences themselves, and of nodes; 1,000 print in full. Above it every range, and every run of `out.node` calls, with more than 6 elements keeps 3 at each end. The builder clips while it reads, so it holds about 1,000 nodes whatever the size, and skips the middle of a random-access range without reading it; other ranges are read to their end.
- Strings and `<<` or `debugString` text are measured in bytes; a cut moves up to three bytes to keep a UTF-8 character whole.
- `debug` and `debugv` count calls by source line. Call 1,001 says that the rest is suppressed, and the program's normal exit prints how many were (SUP41: the notice also covers a run that ends in an abort).

### Hooks

`debugView(x, out)` is found by ADL, as a hidden friend or a free function or template, of the type or a base, and called once per printing (`Debug::dot` prints it when it reports no node); a hook, `debugString` too, that the type reaches only through a conversion to another type is ignored, whatever other hooks its namespace holds; one of an integer does not take an enum. An array has no hook of its own and prints its elements; a pointer also reaches hooks of the types it converts to by itself (`const void*`, `bool`). One unnamed `out(value)` prints the value, a sequence with `[]` for `{}`; anything else is a record of its calls in order, unnamed values without a name. `out.node` calls print in `debug` as fields `label: value` in one list (SUP41), the label alone when the value has no text, and `Debug::tree` draws them. `out.edge` exists only where nodes are drawn, so a type that prints one thing and draws another asks `if constexpr (requires { out.edge(0, 0); })`: it reports its nodes there and its values in the `else`, and a plain print does no work for the drawing (user decision 2026-12-24). `Debug::dot` draws `out.edge(u, v, label)`, an edge between two nodes already reported, counted from 0, and `out.edge(u, v)`, the same dashed and without a label; `Debug::tree` leaves both out. A hook that is no template and takes `Debug::Builder::View` prints, but `Debug::tree` and `Debug::dot` cannot draw its nodes. Nodes come in preorder, each at most one deeper than the one before. `debugString(x)`, returning text, stays for types that print one raw token (`Bitset`) (SUP41).

### Debug::all, Debug::indexed, Debug::masks, Debug::bin, Debug::hex

Each wraps its argument by reference, so the argument must live until the wrapper is printed; inside one `debug` call it does. `all` lifts every limit and prints finite numbers exact. `indexed` gives a sequence's elements, or a string's characters, their index as key, also inside `all`, `bin` or `hex`; a map keeps its keys, and any other value prints as it is. `masks` does the same with each index in binary, all with the digits of the greatest, for a table by bitmask; the values keep their form and are padded apart from the masks (user decision 2026-12-24). `bin` and `hex` print every integer inside the value from its two's complement bits, with at least `width` digits, `hex` after `0x`; keys `indexed` adds stay decimal.

### Debug::slice

`Debug::slice(range, l, r, ...)` is half-open, `0 <= l <= r` asserted, one pair per dimension, ends past the range cut off. Lvalues are borrowed, rvalues owned, nested prvalue ranges included; a temporary container without random access (`set`, `list`) is copied to a vector first.

### Debug::tree

`tree(x, levels = 8)` draws the nodes `x` reports to depth `levels`; a node whose descendants are cut names their number. `tree(x, levels, v)` starts at the node labelled `v`; `tree(x, levels, l, r)`, `l < r`, at the smallest node labelled `[a, b)` that holds `[l, r)`, in each tree of a forest, kept under the innermost line above that tree's ranges (`version: 1`; a line beside the ranges, such as `size: 5`, does not replace it). Vertex labels are unique, and only nodes at or below the start count toward the limit. No match prints `<no nodes>`. Node values print on one line. Above 1,000 drawn nodes each node keeps the first and last 3 of its children.

- `heap(a, root = 1)`: `a[root]` is the root and `i` has the children `2 * i + 1 - root` and `2 * i + 2 - root`; `root` is 0 or 1.
- `rooted(g, root = 0, data...)`: the depth-first tree of an adjacency list, `g[v]` holding neighbors, `(neighbor, label)` pairs or structs of those two members, the label printed at the child; every vertex lies in `[0, size)`, which is asserted; vertices the root does not reach are left out. Each `a` of `data` adds a value at every vertex `v`: `a(v)` when `a` can be called with an `int`, else `a[v]`, `v < size(a)` asserted; a vertex with several values, its edge's label first, prints them as a tuple, and the root has no such label (user decision 2026-12-24). It keeps its own stack, so long paths are safe.

Both keep a reference: `a`, `g` and `data` outlive the result, so a temporary serves only inside the one `debug(...)` call.

### Debug::dot

`dot(g, file, directed = true)` writes Graphviz and returns the text `wrote <file>`, so that `debug(Debug::dot(g, file))` disappears without `LOCAL` (SUP41). It draws three kinds of `g` (user decision 2026-12-24), also inside `all`, `indexed`, `masks`, `bin` or `hex`, which change nothing here:

- Targets by vertex: a sequence, a map, or a type whose hook reports one field per vertex. An entry holds targets, targets with labels (a tuple, a struct or a sequence, the target first), or `{label: target}` transitions, where a sequence is several targets with that label (an automaton with sets of states); a single target stands for itself (a functional graph). Targets that print with a leading `-` are absent transitions. Every target is a vertex, except in a map, which may leave out one without targets. The types of a map tell where its targets are: the value, when it has the key's type (the parent of each state, also when that is a container), its elements, or their first parts. Where none of these has the key's type (a struct, another integer type), what prints with the parts of the first key, numbers for numbers and strings for strings, is a target.
- `Debug::edges(list)`: each element is an edge `(u, v)` or `(u, v, labels...)`, a tuple, an array or a struct, drawn once each; vertices without edges do not appear. A bare edge list is no adjacency list (below).
- A type whose hook reports nodes, `rooted` and `heap` included: the trees `Debug::tree` draws, each vertex with its line as label, without its limits, and the edges it reports by `out.edge` (the transitions and suffix links of `SuffixAutomaton` and `PalindromicTree`); fields beside the nodes are left out.

What is none of these writes no file and returns `no graph: ` with the reason: a target that is no vertex, an entry that is a record or holds a container beside its target, fields without targets whose names are no numbers, an element of `edges` without two parts, maps by label or as elements, nodes that a hook reports inside a value or that belong to a hook that is no template. A type that reports nodes only for drawing is read as it prints when it stands inside another value. A hook that reports nothing is an empty graph. `g` that is no sequence, map or record fails an assertion.

Some values read as another graph than the one meant, and `dot` cannot tell, as long as each number is a vertex:

- an edge list without `Debug::edges`: element `i` is the edge of vertex `i`, as in a weighted functional graph;
- an adjacency matrix: row `i` lists the targets 0 and 1;
- a map from neighbor to weight for each vertex: the weight is the target, as in the transitions `{label: target}` of an automaton;
- a map to values of the key's type that are no vertices (counts or distances in a `map<int, int>`, weights in a `map<int, map<int, int>>`): each is a target, since a map may leave out vertices;
- a transition table that marks an absent transition by 0 and not by -1: each is an edge to vertex 0;
- lists of targets by letter without a map (`vector<array<vector<int>, 2>>`): each list is a target and its labels;
- a grid that holds a cell for each cell (`vector<vector<pair<int, int>>>`, its parents): the first number is a target of the row, the second its label;
- a list of whole edges `(u, v, w)` for each vertex: `u` is the target;
- a sequence of structs or tuples of numbers (`{len, link}`, `{l, r}`): the first member is the target of vertex `i`, the others its label.

By default every edge is an arrow. With `directed = false` edges have no arrows, and one listed from both ends with the same label is drawn once; one listed from a single end is drawn too, and a loop listed twice is one loop. The caller chooses, since a symmetric directed graph cannot be told from an undirected one (user decision 2026-12-22). An unwritable file fails an assertion, and under `NDEBUG` returns `could not write <file>`.

### debug, debugv, trace

`debug(...)` prints `[L<line>] [<expressions>]:` and its values, on the same line when each takes one line, else each from the start of a line of its own (SUP41). There each of several values stands behind its expression, `x: 5`, or below it, `dp:`, when it takes several lines; a value that prints as its expression (a literal) has no name, and no value has one when the call holds a pack (`v...`) or a comma of template arguments keeps the text from being cut into one expression per value (user decision 2026-12-24). A macro that expands to several arguments beside such commas can make the two counts equal by chance, and then the names are wrong. `debugv(x)` prints `x` and returns it, an lvalue as an lvalue. `trace(x)` prints `>> x`, and `<< x` when its scope ends, `x` a string or what converts to one implicitly (`trace(string(name))` for a `string_view`); between them output is indented by two spaces per level, at most 128. Each argument is evaluated once, also when the print is suppressed. `std::cout` is flushed before each output, and one `debug` is one write to `std::cerr`. `Debug::color` starts true when stderr is a terminal, `NO_COLOR` is unset or empty and `TERM` is not `dumb` (user decision 2026-12-22), and can be set. A terminal that shows the codes as text (an old Windows console) takes `set NO_COLOR=1`. The codes and the lines of `tree` (`├─`, `└─`, `│`, in UTF-8) are the only output of the headers that is not plain ASCII of their own; a Windows console shows those lines after `chcp 65001`. `<<` and `debugString` text prints its bytes unchanged. Without `LOCAL`, `debug` and `trace` expand to `void(0)`, `debugv(x)` to `(x)`, and the namespace does not exist. An rvalue `debugv` returns is moved once under `LOCAL` only, so its type needs a move constructor there. Tracing is single-threaded, and tracers end in nesting order.

### Debug Lite

`02-debug_lite.hpp` is the form for pasting and for the notebook: a contest file includes it in place of `02-debug.hpp`. `debug`, `debugv` and `trace` keep their contracts, and `Debug::to_string` gives the text of `02-debug.hpp` for every value it takes (the rare types listed below apart), limits, padding, records and hooks included, so a type prints in both from the same hook. `out.node` calls print as the flat list `debug` shows, so every library type prints, the Lite types without `<<` included.

- Left out: `Debug::all`, `indexed`, `masks`, `bin`, `hex`, `edges`, `slice`, `tree`, `heap`, `rooted`, `dot`, `container`, setting `Debug::color` (the colour follows the same rule), the assertion on `dep`, the deleted copies of `Tracer` and the indentation of a line break inside the printed expression.
- With `LOCAL` it does not compile beside `02-debug.hpp`, which `998-basic.hpp` and `999-all.hpp` include: both define the namespace `Debug`.
- Compile errors, never another text, by user decision 2026-12-23: a single-pass range (`istream_view`, a `subrange` of `istream_iterator`; any whose iterators are no `std::forward_iterator`), a struct of more than 8 members, or of several with one that `{}` does not initialize, an unordered container whose keys have no `<`, and `std::nullopt` itself. The same holds for rarer types: a range that iterates only when not `const` and cannot be copied, and an unordered container whose elements cannot be copied or whose `<` does not take `const` keys.
- Adaptors are known by a member type `container_type`, `pop()` and `swap`, and print their member `c`. So `queue`, `stack`, `priority_queue` and the classes derived from them print as in `02-debug.hpp`, but one that is `final`, hides `pop()` or `swap`, or names another member `c` may not compile, and one that is a range too prints as the range. A class of the user's own with those three members prints its `c` alone, or does not compile without one it can reach.
- Another text, for three more kinds of type: a struct whose only member is a reference, which `02-debug.hpp` does not take either, prints the value referred to; a struct whose only member is `[[no_unique_address]]`, empty and without a default constructor prints `{}`; and a view whose function changes from call to call (a counter) prints the values of a later walk.
- A value is built at most five times, plus once for each one-line sequence of two or more elements around it: once to count its elements, then once to measure the outermost sequence and, when that spans several lines, three times to pad its numbers, the last of which prints; one that stays on its line is built once more. The text of a value is copied once per level of nesting: a linked list of 300 nested records takes 0.5 s and one of 1,000, which prints 2 MB, 12 to 18 s (`g++ -O2`, CPU time beside other work, 2026-12-23), where `02-debug.hpp` takes 0.02 s.
- A hook runs twice per build, the first call only counting its `out.node` calls. So a hook reports the same each time, and a range is walked to its end, also a random-access one, which `02-debug.hpp` skips. A `<<` or `debugString` that itself calls `Debug::to_string` on its parts runs again in every build of every level, which doubles the time per level at least (a chain of 20 levels: 5.5 s); such a type takes a `debugView` hook instead.
- `<<` text holding a vertical tab or a form feed prints a line break there, since they mark breaks inside the header. A named field whose text is empty (`bitset<0>`) prints its name alone, and a record that holds more than 480 bytes of invalid UTF-8 may stay on one line where `02-debug.hpp` breaks it.

### Internals

The deleted hooks that take a `Rival`, which converts from everything, make a hook reached by a user-defined conversion unusable: overload ranking picks them or finds a tie, while a hook of the type itself or a base needs no such conversion and wins. The deleted templates for enums win over a hook an enum would reach by promotion, and lose to any hook that takes the enum itself, a template for every type included, by their trailing pack. `integer` prints a negative value from the negated unsigned bits, so the minimum of each type needs no signed overflow. `split` keeps the first character of a word in `first`: a `'` in one that starts with a digit separates digits, and any other opens a character, one with a prefix (`u8','`) included. `Drawing::held` and `LISTS` read from the types of a map where its targets are, since the text of an optional, a variant, an empty container or a hook's fields differs between vertices of one type; `alike` compares printed parts only where the types say nothing. `clip` keeps the last kid of every node, so the rightmost path `Tree::node` walks stays valid. Printing takes time linear in the elements read plus the text, `O(n * log(n))` for a hashed container.

Debug Lite has no tree: `build` returns text with its depth, and `join` alone shifts lines. A line after `\n` belongs to a sequence or a stream text and moves with the column its item starts in; one after `\v` belongs to a broken record and moves only with the records and sequences around it; `\f` is the empty line between blocks. `number` pads to the widest number seen so far, so the widths settle in three rounds: the first finds whether a float needs exponent form, the second the digits after the point, the third the whole width; the fourth prints. The first is a counting build (`dry`), which also tells whether the sequence spans several lines; it drops the texts of a sequence's elements, since laying out what is cut later would take quadratic memory.

## Feature-to-Test Map

The tests `testScalars` to `testRandomNesting`, `testPrint` and `testTracer` are in `02-debug_tester.cpp`, which `02-debug_lite_tester.cpp` compiles again on Debug Lite (`DEBUG_LITE` guards the few checks of what it leaves out), `testDot`, `testHookEdges` and `testDrawnNodes` in `02-debug_dot_tester.cpp`, `testRandomDots` in `02-debug_dot_random_tester.cpp`, `testViews` and the others in `02-debug_tools_tester.cpp`, unless named; the oracle is literal text derived by hand from the format rules unless the cell says otherwise.

| Operation | Test | Oracle |
|---|---|---|
| Integers, `INF`, enums, `val()`, bit proxies | `testScalars`, `testRanges` | Literals at `INF32` and `INF64`, one below them, their negatives and the limits of 8 to 128 bits; -128 to 255 exhaustively against `std::to_string` |
| Floating point | `testFloats` | Literals; seeded random `strtod`/`strtof` round trips with at most 17 significant digits |
| Strings, characters, `<<` text, bitsets | `testStrings`, `testLimits` | All 256 bytes against a table of the named escapes; 1,000 and 1,001 characters; a cut beside a UTF-8 character; trailing and inner line breaks |
| Tuples, aggregates (`aggregateSize`), `complex`, optional, variant | `testTuplesAndAggregates` | Literals for sizes 0 to 9, members that convert from anything, arrays, a member without a default, members only their initializer can start, a custom tuple protocol, absent, nested and valueless states |
| Ranges, maps, unordered and PBDS containers, views | `testRanges` | Literals; unordered containers by key; a key without `<` against its iteration order; `indexed_set` of pairs; input-only `istream_view` |
| `container` (queue, stack, priority_queue) | `testAdaptors` | Literals, unchanged-state checks, move-only elements |
| Layout and padding | `testLayout`, `testRandomNesting` | Literals to depth 4; seeded random nested vectors against an independent block-of-lines formatter, itself checked on a hand-written case |
| Records, `debugView`, `debugString` | `testRecords`, `testHooks` | Literals: named, unnamed and empty hooks, 120 and 121 columns, UTF-8 columns, 60 nested broken records, 20,000 matrices in one record, hook precedence, base, free and template hooks, and `debugView` and `debugString` hooks reached only by conversion, several in one namespace |
| Limits, `all` | `testLimits` | 1,000 and 1,001 elements, nodes and empty rows; ranges of 6 and 7; two runs of nodes apart; 20,000 fields before 20,000 nodes; a skipped random-access range of 10^9; an input-only range consumed once |
| `all`, `indexed`, `masks`, `bin`, `hex` | `testViews` | Literals: type limits, masks of 0 to 2,048 elements, widths, two's complement, narrow enums, nesting, one wrapper inside another, a null pointer, reference semantics |
| `slice` | `testSlice` | Literals: 1D to 3D, borrowed, owned, const, empty and clipped ranges, packed bool, temporary set, map and lists; assertion failures; an inverted range under `NDEBUG` |
| `tree`, levels, zoom | `testTree`, `testZoom` | Literal drawings: levels, vertex and range zoom, a forest of versions, lines below and beside a range, an outer line drawn again after an inner one, nodes outside the zoom, runs of 6 and 7, 1,000 and 1,001 nodes |
| `heap`, `rooted` | `testHeapAndRooted` | Literal drawings: roots 0 and 1, empty heaps, loops, repeated edges, weights, edge structs, values from vectors, `vector<bool>`, a C array and a function with and without labels, a path of 10^6 vertices |
| `dot` | `testDot`, `testHookEdges`, `testRandomDots` | Literal file text: directed (symmetric too), undirected from both ends or one, loops, parallel, weighted, automaton, single target, quoted names, nodes as trees, a rooted tree with values, a map without a vertex, pairs, arrays, vectors, nested pairs, optionals, variants and structs with a hook as vertices, targets of another type that look like the vertices, several targets for a label, nodes without labels, a hook that is no template, reports nothing, or values and nodes, named fields as vertices, wrappers against the bare graph; edges of a hook, labelled and dashed, directed or not, beside a tree; edge lists of tuples, pairs, arrays and structs; 26 inputs that are no graph, with no file left; depths out of range under `NDEBUG`; the line count of a 1,002-vertex star. Seeded random maps, a tenth of the mode's rounds, for each of 11 vertex types (numbers, strings, pairs, vectors, nested pairs, optionals, variants, structs with a hook, one of them with fields that vary) and 3 kinds of entry (parents, labelled targets, lists by label), up to 7 for four of the types, against lines built from the typed values; the sanitized build runs seven of the types |
| Nodes only where they are drawn | `testRecords`, `testDrawnNodes`, `testHookEdges` | Literal text in both headers, drawing, zoom and Graphviz |
| Library hooks (segment, lazy segment, persistent segment and Li Chao trees, `Bitset`) | `testLibraryHooks` | Literal debug and tree text from structures traced by hand |
| `debug`, `debugv` | `testPrint`; `02-debug_compile_tester.py` | Literal stderr text: tall values, their names (commas in brackets, literals and template arguments, digit separators, prefixed characters, literals, a pack, also of one value), trace indentation, colour, 1,000 and 1,001 prints; value category of `debugv` |
| `trace`, `Tracer`, `dep`, `indent` | `testTracer` | Literals, ownership traits, extreme depths |
| Real streams, `color` | `02-debug_compile_tester.py` | Exact output through one pipe (order, no colour, exit report) and a pseudo-terminal (colour; none with `NO_COLOR=1` or `TERM=dumb`) |
| Disabled macros | `02-debug_no-local_tester.cpp`; `02-debug_compile_tester.py` | No side effects or output; `debugv(x)` is `x` with its value category |
| Standalone inclusion, multiple translation units | `02-debug_compile_tester.py` | `-Wall -Wextra -Werror` builds and linked runs, same and mixed `LOCAL` |
| Debug Lite: values, layout, records, hooks, limits, `debug`, `debugv`, `trace` | `02-debug_lite_tester.cpp`; `02-debug_compile_tester.py` (streams, colour, disabled macros, multiple translation units; rejected: single-pass ranges, nine members, a member without a default, a range neither `const`-iterable nor copyable, hashed elements without a copy, a hashed key without `<`, a heap with another `c`, `std::nullopt`) | The same literals as `02-debug.hpp` |
| Debug Lite against `02-debug.hpp` | `02-debug_lite_shared_tester.cpp`: `testRandom`, `testNodes`, `testNames`, `testChains`, `testBranches`, `testLookalikes`, `testLibrary` | The text of `02-debug.hpp` on seeded random nestings of 12 types, some past 1,000 elements, chains of 100 nested sequences and records, trees of 1,000 nested structs and 200 nested records with two children per level, 5,000 stream texts of 20 lines, types that only look like a map, an adaptor, a hashed container or an enum without `<<`, runs of 0 to 3,000 nodes with a wide value where they are cut, nodes after an unnamed value or without labels, the names cut from 20,000 random argument texts, nested records, `Bitset` and Lite types |
| Preconditions | 17 cases in the checked build | SIGABRT with an assertion message: slice low and inverted, tracer depth, empty zoom, no levels, heap root low and high, rooted root low and high, rooted neighbor out of range, fewer values than vertices, a depth jump in a tree and in `dot`, a hook's edge to a node below 0 or not reported yet, `dot` of a scalar, unwritable `dot` file |

The Windows branch (`_isatty`) runs only in the Windows check below (Commands and Results), which is no part of the suite. Quick runs the optimized build with 500 random rounds, full 5,000 in the optimized, checked and sanitized builds, stress 30,000. The comparison of both headers (`02-debug_lite_shared_tester.cpp`) runs at most 1,000 rounds per type.

On 2026-12-22 the hooks of all 25 converted testers of `02-Data Structures` and `03-Geometry` also compiled through `Debug::to_string` (a scratch shim calling it beside each `viewOf`).

On 2026-12-22 and 2026-12-23 a scratch shim compared `Debug::to_string` of both headers at every `viewOf` call of the 38 testers that include `00-print.hpp` or make one, in quick mode with GCC 16.2.1: 175 instantiations, no difference.

## Commands and Results

2026-12-25 (C01 follow-ups 2 to 6 and SUP42 follow-up 1; Intel Core i9-11900H, GCC 16.2.1, GCC 14.4.1, Clang 23.1.5), on header blob `4e4f53029c2f` and lite blob `394dd27a6397`, all PASS. Each is a stage of `python3 '96-Local Testing/07-checks.py' C01`: one run of all 230 stages passed 228; the other two test tools of the repository (a fixture without the second template, the length of the `/finish` skill) and passed once both were fixed. A case that its coverage listing showed missing was then added to `02-debug_dot_tester.cpp`, and the stages that build it passed again on the same headers. The peaks of the full modes and of the integration run come from the first run on these headers, whose builds were not cached yet:

| Command | Compiler | Memory peak |
|---|---|---|
| `python3 '96-Local Testing/01-Core/02-debug_tester.py' --mode full --seed 1` | GCC 16.2.1 | 3020 MB |
| `CXX=g++-14 python3 '96-Local Testing/01-Core/02-debug_tester.py' --mode full --seed 1` | GCC 14.4.1 | 3005 MB |
| `python3 '96-Local Testing/01-Core/02-debug_tester.py' --mode stress --seed 1` | GCC 16.2.1 | 722 MB, builds from the cache |
| `python3 '96-Local Testing/01-Core/02-debug_compile_tester.py' --mode full --seed 1` (also `CXX=g++-14`, and `--mode stress`) | both | 335 MB |
| `python3 '96-Local Testing/05-extraction.py' ops --mode full --filter 02-debug` and `testers --mode full --filter 02-debug` | GCC 16.2.1, GCC 14.4.1 | not recorded |
| `python3 '96-Local Testing/02-integration.py' --sanitizers` | GCC 16.2.1 | 7433 MB |
| `python3 '96-Local Testing/07-checks.py' --coverage 01-Core/02-debug.hpp` | GCC 16.2.1, Clang 23.1.5 | 5318 MB |

The same run passed the quick mode of every tester that includes `01-template.hpp` or `02-debug.hpp`, the tool testers, the workspace check, the validator and its brace check.

Windows check (2026-12-25, header blob `4e4f53029c2f`, lite blob `394dd27a6397`, template blob `c549a2c36fd9`, mingw-w64 GCC 16.2.0 and wine 11.23, all PASS): `x86_64-w64-mingw32-g++ -std=gnu++20 -O2 -Wall -Wextra -static -Wl,--stack=268435456 -Wa,-mbig-obj` built `02-debug_tester.cpp`, `02-debug_tools_tester.cpp`, `02-debug_dot_tester.cpp`, `02-debug_dot_random_tester.cpp`, `02-debug_lite_tester.cpp`, `02-debug_lite_shared_tester.cpp` and `02-debug_no-local_tester.cpp`, which ran under wine with seed 335597 and 5,000 rounds. The `STREAMS` program of `02-debug_compile_tester.py`, built with `-DLOCAL` for each header, wrote exactly `PLAIN` to a file (`cmd /c "streams.exe > out.txt 2>&1"`, line ends aside), and on a pseudo-terminal coloured all 1,003 labels, none with `NO_COLOR=1` or `TERM=dumb`.

Reviews of 2026-12-22: the package review (12 findings), the full audit of `/finish` (the full mode of the `Bitset` tester, aggregates with an initializer only, `debugString` by conversion, zoom in a forest, a null pointer in `indexed`, an inverted `slice` under `NDEBUG`, quadratic records, narrow enums) and the reviews of its fixes (arrays, enums and `nullptr` beside hooks of other types). All are fixed, each with a test.

Review of SUP42 (2026-12-22): 10 findings on Debug Lite, its tests and documents, two of them wrong text (a single-pass range that iterates while `const`; a `debugString` returning `string_view` and a class with `flip()` and an explicit `operator bool`), a record of many multi-line fields in quadratic memory and nested one-element sequences in cubic time. All are fixed.

Reviews of `/finish SUP42` (2026-12-23): the full audit (12 findings: wrong text for a scoped enum with `+` and `<<`, for a map-like type whose `begin` is not `const` and for a member that is `[[no_unique_address]]`, a user's own container class, exponential time in nested values, 773 MB for long lists of multi-line texts, gaps in the documents), the review of its fixes (7) and one review of those fixes (8). Each is fixed with a test or listed under Debug Lite above.

Review of C01 (2026-12-24): 9 findings, no wrong answer or undefined behavior on a documented input: `trace(string(name))` declared a function and printed nothing (both headers, now with braces and a test), the lifetime condition of `heap` and `rooted` was not written down, and the rest were a test gap of the template and sentences of the documents. All are fixed.

Reviews of the follow-ups (2026-12-24): the first (11 findings) found nodes that Debug Lite dropped after one without a label, and wrong graphs of `Debug::dot` for a graph inside `all`, `indexed`, `masks`, `bin` or `hex` and for pairs as vertices; the second, of those fixes and the hooks of the two automata (8 findings), found that `dot` took a tuple for a target and its label by its first part alone and refused parents of array and vector vertices, and that the hooks of the automata's Lite forms did not follow the full types. The third, of the fixes of the second (13 findings), found three rare wrong graphs (a map from optionals or variants to themselves, an empty first key, nodes a hook reports beside a value inside another), inputs drawn as another graph that this document did not name, and three test gaps; since then the types of a map decide, not the look of its first key. All are fixed, each code change with a test; the fixes of the third were read by the fourth. The fourth, of those fixes and the hooks of the two segment trees (3 findings and a comment), found no wrong answer or undefined behavior: drawing a lazy tree does not compile inside a container for an action type without `==` ([012-lazysegmenttree.md](<../../02-Data Structures/Docs/012-lazysegmenttree.md>)), new template parameters were declared with `class`, and no test drew a segment tree of `bool`. The last two are fixed and the first is documented; those changes, the later `typename` in older lines (which also rewrote the signature of `tied` in Debug Lite) and the generator of the second workspace template are verified by the checks above alone.

Coverage run (2026-12-25, header blob `4e4f53029c2f`): the coverage stage above, 499 lines with a counter in 33 builds and 293 branches.

- Lines never executed, 37, and function bodies never emitted, 6:
  - `AGG_SIZE_GEQ`, `anySize`, `aggregateSize`, the lambda by which `Debug::dot` recognizes `Edges`, and the initializer of `SPACES` in `indent` run only in constant evaluation: static assertions test the first three, the texts of `Debug::edges` the fourth, the literal text of nested `trace` calls the last.
  - The others are short functions the optimizer inlines or folds away: `get` of the three `container` overloads, `enumerator`, the key lambda of `sequence`, two empty call operators and an empty `edge`, `at` of `Rooted`, `held`, the assertion on `os`, `element`, `all`, `bin`, `hex` and `edges`. The four testers of this header, built with `g++ -O0 --coverage -fkeep-inline-functions`, run each of them; there only the lines of constant evaluation have no count.
- Branches with an outcome never taken, 3: `sizeof(T) == 4` in `INF` is a constant of the instantiation; `os` in the result of `Debug::dot` is false only for a file that cannot be written with assertions off, a violated precondition that returns a text; the last is the failure path of the assertion on `dep`.

Coverage run (2026-12-25, lite blob `394dd27a6397`): the same stage, 140 lines with a counter in 33 builds, each executed, and 130 branches; no function body is left out. Branches with an outcome never taken, 7, are constants of each instantiation in the number branch of `build` (`std::is_signed_v<T>`, `sizeof(T) == 4`, `sizeof(T) == 8`, `F`, `INT`).

## Sources

- `OLD/1-Core/02-debug.hpp`: the feature and API reference of the first version. Names SUP41 replaced: `write`, `writeRange` by `Debug::to_string`; `debugO` by `debug`; `IS_OPTIONAL`, `IS_VARIANT`, `IS_BITSET` by overloads of `Builder::build`; `AGG_SIZE_EXACT` by `aggregateSize`; the inclusive `slice(v, l, r)` by the half-open `slice(v, l, r + 1)` (user decision 2026-12-12).
- `OLD/[1] algorithms.cpp` lines 31–228: its aggregate heuristic and invalid adaptor downcast are replaced by the explicit aggregate domain and legal pointer-to-member access.
- [cppreference, `std::visit`](https://en.cppreference.com/w/cpp/utility/variant/visit2.html), revision 187035, inspected 2026-09-27: visitation throws `bad_variant_access` on valueless input, and one-variant dispatch takes constant time whatever the alternative count. This is the C++17/20 free function, not the C++26 member page of the same name. No external code was copied.
- Installed GCC 16.2.1 libstdc++ headers, inspected 2026-09-27: `/usr/include/c++/16/variant` lines 1952–1987 check the valueless state before visitation; `/usr/include/c++/16/optional` lines 1250–1304 check engagement before dereference and separate the throwing `value()`; `/usr/include/c++/16/bits/stl_queue.h` lines 152–161 and 591–594 and `stl_stack.h` lines 154–156 expose the standard protected backing-container member. They support the standard API contracts and the legal inherited-member access, not the old implementation.
- Catalog sweeps of 2026-10-06 and 2026-12-22: [00-sources.md](00-sources.md); the items not adopted are in [00-notes.md](00-notes.md) (Template and Debug).

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24 and SUP41, grab --find): 调试, 调试输出, 调试宏, 调试模板, 可视化, デバッグ出力, 変数ダンプ, 可視化, отладочный вывод, dbg, dump, watch.

## History

- 2026-09-27: original C01 verification, full (seed 335597) and stress (seed 42) passed on GCC 16.2.1, including `_GLIBCXX_DEBUG`.
- 2026-09-27: integer/style maintenance, full suite passed 16/16; Workspace refresh handed to SUP05.
- 2026-09-27: post-migration namespace review, full suite, consistency and workspace check passed.
- 2026-10-06: re-audit, 6 findings fixed (bit proxies, row names, ALL_CAPS predicates, closers, tester braces), shortest floating and enum formatting added, full and stress passed on g++.
- 2026-10-06: full (seed 335597) and stress (seed 1) passed on g++, Workspace regenerated.
- 2026-10-08: restyle (slice comment reworded, behavior unchanged), full suite (seed 20261008, 16/16 steps) passed on g++ and g++-14, integration, consistency and workspace check passed.
- 2026-10-30: SUP18 arm64 portability (user decision 2026-10-30, fixed in SUP18): the `1.0L / 3` expectation follows the target's `long double` format (x87, binary128, binary64), x86-64 output unchanged; quick passed on x86-64 and on aarch64 under qemu-user, full passed on g++ and g++-14.
- 2026-11-07: SUP24 added Chinese search aliases; no code or test change.
- 2026-11-10: SUP25 test speed: builds moved to the shared ccache `Builder`; inputs and checks unchanged; the runs above passed.
- 2026-12-22: SUP42 added Debug Lite and its testers, moved `testPrint` and `testTracer` to the tester both headers run, and fixed the padding of a sequence that is a map value: its own key, outside it, no longer counts.
- 2026-12-22: SUP41 rewrote the header around `debugView` and `<<` with the format of [00-notes.md](00-notes.md) (Template and Debug), and its tester around literal text; the findings of its reviews were fixed (Commands and Results), among them wrong aggregate sizes, exponential and quadratic layouts of records, wrong lines above a zoomed tree and hooks taken through conversions.
- 2026-12-23: `/finish SUP42`, three reviews of Debug Lite, their findings fixed or listed in its contract, all final checks passed on g++ and g++-14.
- 2026-12-23: limits recheck, none open; the first Windows run of both headers (mingw-w64, wine) passed, no code change.
- 2026-12-24: C01: `trace` with braces in both headers, the lifetime condition of `heap` and `rooted`; independent review, 9 findings fixed; all final checks passed on g++ and g++-14, with the coverage and Windows runs.
- 2026-12-25: C01 follow-ups 2 to 6, SUP42 follow-up 1 (user decisions 2026-12-24): `Debug::dot` names what is no graph instead of drawing a wrong one, draws edge lists (`Debug::edges`) and the edges hooks report; `Debug::masks`; values by vertex in `Debug::rooted`; nodes that only `tree` and `dot` see; names beside values in a call of several lines, in both headers. Four independent reviews, their findings fixed; all final checks passed on g++ and g++-14, with the coverage and Windows runs.
