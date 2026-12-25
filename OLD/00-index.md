# Legacy Archive

This folder keeps the old code of the library exactly as it was. It holds sources, notebook snippets, tests, tools, generated output, and files of editors and builds. Open it only to look something up. Nothing here is a current instruction or a checked implementation. The current code is in the folders `01` to `08`.

## Where to Look

- **What Became of a File:** the [archive map](../00-Guidelines/Ledgers/archive-map.json) lists all 205 files. It says what kind of file each one is, how much of it was read when the map was made, and which current headers took over its algorithms.
- **Who Owns an Algorithm Now:** the same map names the current headers under `targets`. The [inventory audit](../00-Guidelines/History/2026-09-27-inventory-audit.md) of September 2026 tells how the families of algorithms were first divided among the folders.
- **The Two Large Single-File Libraries:** `algorithms.cpp` and `[1] algorithms.cpp` each hold many algorithms in one file. [monolith-map.json](../00-Guidelines/Ledgers/monolith-map.json) records where each range of their lines went.
- **Old Modular Arithmetic:** `2026-09-27-modint-layout/` holds four headers byte for byte as they were before the [Core migration](../00-Guidelines/History/2026-09-27-core-migration.md) merged them.

## What to Be Careful With

- **Collections with Other Names:** `algs.cpp`, `algsbetter.cpp`, and `test.cpp` of the old notebook are collections of algorithms. The last has an empty `main` and tests nothing.
- **Old Prompts:** `prompts.txt` is replaced by `00-Guidelines`.
- **Old Claims:** what `algsexplain.txt` says must be checked again before use.
- **PDFs:** [09-sources.md](../00-Guidelines/09-sources.md) says which archived PDFs are not used.
- **This Page:** it is the one file here that is maintained.
