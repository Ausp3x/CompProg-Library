# Layout and Overviews — Evidence (SUP51)

Scope: the layout rules of the headers (order, spacing, labels; `03-cpp.md`, Style and Comments), the shape of the header documents (`02-structure.md`, Header Documents), and the tools that write and check them: [_00_layout.py](../_00_layout.py), [09-overview.py](../09-overview.py) and [07-overview.css](<../../98-Team Notebook/07-overview.css>).

## Contracts

- `_00_layout.py` parses a header without a compiler, so the validator runs it on GitHub too: the declarations at file scope, in detail namespaces and in structs, each with its lines, its comments and its label.
- `moved(old, new)` compares two versions of a header block by block. It is empty when both hold the same declarations with the same code, whatever their order, blank lines and labels.
- `09-overview.py` writes the tables of an Overview. The document holds the only copy of the cells a person writes; `text <doc>` prints them as plain lines and `write` puts them back. Order, groups and bounds come from the header, line counts and copy lists from `10-grab.py`.
- `violations(path)` in `09-overview.py` is the part of the document check that needs no compiler. The stage `overview` of `07-checks.py` adds what does: the examples run and print the results they show, and each copy list compiles.

## Sample Comparison

The user approved a hand-made Overview of `04-Graphs/006-mst.hpp` on 2026-12-23. The tool, given its plain cells, writes the same Which One to Use and function tables and the same prose. What differs, each explained:

- Three line counts of the Lite table (82, 72, 67 against 81, 71, 66). The sample was one too low; the lines were counted by hand.
- Links are one folder deeper, since the document stands in `04-Graphs/Docs`.
- Shared pieces of the copy list stand in the order of their paths.
- `SparseTable` needs no `Max`, since it has no default argument. The sample listed it, so the users of `SparseTable` now list `Max` themselves.

All 43 copy lists compile, and all 45 results of the examples are what `debug` prints. The sample breaks two of its own rules, which the conversion of `006-mst` fixes: the topic "Pairs without a path" has four words where three are allowed, and `primSparse`, `primSparseMaximum` and `primDense` have red rows although they are short enough to type (55 to 63 lines).
