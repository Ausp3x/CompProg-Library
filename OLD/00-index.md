# Legacy Archive

This folder keeps the old code of the library exactly as it was. It holds sources, notebook snippets, tests, tools, generated output, and files of editors and builds. Open it only to look something up. Nothing here is a current instruction or a checked implementation. The current code is in the folders `01` to `08`.

## Where to Look

- **What Became of a File:** the [archive map](../00-Guidelines/Ledgers/archive-map.json) records all 205 files with their hashes, their kinds, and how far each was read.
- **Who Owns an Algorithm Now:** the [inventory audit](../00-Guidelines/History/2026-09-27-inventory-audit.md) maps each family of algorithms to its folder.
- **The Two Large Single-File Libraries:** [monolith-map.json](../00-Guidelines/Ledgers/monolith-map.json) records where each range of lines went.
- **Old Modular Arithmetic:** `2026-09-27-modint-layout/` holds four headers byte for byte as they were before the [Core migration](../00-Guidelines/History/2026-09-27-core-migration.md) merged them. They came after the archive map.

## What to Be Careful With

- **More Collections:** `algs.cpp`, `algsbetter.cpp`, and `test.cpp` of the notebook are collections of algorithms too. The last has an empty `main` and tests nothing.
- **Old Prompts:** `prompts.txt` is replaced by `00-Guidelines`.
- **Old Claims:** what `algsexplain.txt` says must be checked again before use.
- **PDFs:** [09-sources.md](../00-Guidelines/09-sources.md) says which archived PDFs are not used.
- **This Page:** it is the one file here that is maintained.
