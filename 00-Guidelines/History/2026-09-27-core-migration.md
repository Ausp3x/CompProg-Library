# Core Modular-Family Migration

This is the record of one change to the folder `01-Core`. The types for modular integers got short versions that can be copied alone, and most files of the folder got new numbers. Open it when an old note names a file number that no longer fits. It says what was true on its day, so its numbers and paths are not those of today. The present order of the files stands in [02-structure.md](../02-structure.md).

## About This Record

- **What Changed:** the 2026-09-27 migration implements the approved namespace/co-location rules and adds independently copyable modular mini types.
- **Scope:** after this migration it was **428 numbered targets, 335 algorithm batches, 226 packages and five support passes**. Core had 18 numbered targets.
- **Ids:** existing package IDs and C01–C15 retain their identity; C03/C16 owns C03 and the new C16, in that order.
- **Earlier Record:** the earlier [expansion audit](2026-09-27-inventory-audit.md) remains a historical record.

## Layout at This Migration

The paths are those of 2026-09-27; later renumberings (SUP45, 2026-12-18, among them) moved these headers, and the path map below records the moves of this migration.

| Target | Contents | Owner |
|---|---|---|
| `01-Core/05-modint.hpp` | `modint_detail`, `ModInt`, `ModInt64`, `DynModInt`, `DynModInt64`; existing `mint` preserved | C03 |
| `01-Core/06-modintmini.hpp` | `ModIntMini`, `ModInt64Mini`, `DynModIntMini`, `DynModInt64Mini`; each independently copyable with standard headers/template aliases | C16 |
| `01-Core/07-infint.hpp` through `18-bitset.hpp` | Former Core targets 09–20, shifted down two | Existing owners unchanged |

Core 01–04 and aggregate names 98/99 are unchanged. Both aggregates expose full and mini modular families without alias collisions; Basic retains full types needed by current consumers. Four full-type C++ suites then ran through one `05-modint_tester.py` entry. The mini family has one `06-modintmini_tester.py` entry. Later Core tester and benchmark filenames follow their header numbers.

The [exact path map](../Ledgers/core-path-updates.json) records retired headers, moved artifacts and archived originals. The canonical [structure guide](../02-structure.md), [Core inventory](../../01-Core/00-index.md), batch manifest (`batches.json`, merged into [packages.json](../13-Plan/packages.json) on 2026-12-14), both machine scheduling maps, checklist, dependent includes, source/archive maps, judge-family map and generated outputs used the then-current layout. Detailed modular contracts and evidence remain in [full-family evidence](../../01-Core/Docs/07-modint.md) and [mini evidence](../../01-Core/Docs/08-modintmini.md).

## Style and Preservation

Family-only shared helpers live with their public types in one shallow `<family>_detail` namespace. One-type helpers stay in that struct. Namespace contents use four spaces and a separate labelled closing line. Existing public names remain stable. Barrett and Montgomery remain independently reusable headers. Mini structs have no sibling/full/base/detail/reduction-header dependencies; any necessary helpers and state are inside the copied struct.

Debug, FastIintMul and FastMatMul/FastGaussian keep their public names and receive namespace closing comments. Their algorithms are unchanged. Previously existing unverified integer/matrix implementations remain unverified; this migration is not a claim of finishing their planned features.

Previously archived source material retains its original bytes; only the mutable `OLD/00-index.md` routing metadata is updated for the current count. Four original full modular files are additionally preserved under `OLD/2026-09-27-modint-layout/`, bringing the archive manifest to 205 files. Historical benchmark JSONL contents, old source hashes, original mapping keys and monolith source/body hashes remain unchanged. Live destinations are updated. The moved bitset benchmark log retains its historical path/hash fields; current benchmark drivers use current includes and paths. An old source hash is not a measurement of a later edited source.

## Verification

Fresh migration checks use GCC16.2.1, GNU++20 and CPython3.14 on Linux x86-64. Exact GCC14/Python3.10/PyPy runtime execution is not claimed. Changed Python scripts additionally parse under Python3.10 grammar.

| Check | Fresh result |
|---|---|
| Full modular family | All four types passed six configurations each: optimized, checked and ASan/UBSan in scalar and AVX2 builds; independent Python oracles, static rejection, dynamic cross-TU and Matrix/ModFac compatibility checks |
| Mini modular family | All four structs passed 176,384 independent exact cases per optimized/checked/sanitized configuration; standalone copying, constexpr/rejection, checked failures, ID/reset and cross-TU coverage; final exact-standard-include copy fixture rerun passed |
| Mini performance | 3,552 checked timing measurements in scalar and AVX2/BMI2 builds; source hashes match the frozen final header; see C16 evidence for workloads, medians and limits |
| Core integration | 59 standalone/aggregate headers, scalar/available AVX2 multiple-TU linkage, Workspace LOCAL/non-LOCAL compilation |
| Renamed Bitset and Debug | Bitset quick suite passed three configurations; Debug quick suite passed LOCAL/non-LOCAL and standalone/multiple-TU checks; algorithm bodies preserved apart from namespace comments |
| Online and Workspace tooling | Four online-tool fixture groups passed; real bundler regenerated all 20 sources; Workspace explicitly generated and `--check` passed; all 40 canonical/expanded judge translation units passed syntax checks |
| Notebook | Discovery includes current full/mini/renumbered Core paths; selected template/debug IDs remain valid |
| Documentation and provenance | Consistency validator passes numbering, ownership, dependencies, links, tables/fences, map destinations, includes, aggregates, discovery, 250 judge-family mappings, 205 archive records/hashes and 55 monolith entries; independent review confirms no stale active paths |

The migration ran these commands from the repository root (paths of 2026-09-27; [the path map](../Ledgers/core-path-updates.json) maps them):

```bash
python3 '96-Local Testing/03-consistency.py'
python3 '96-Local Testing/01-Core/05-modint_tester.py' --mode full --seed 20260927
python3 '96-Local Testing/01-Core/06-modintmini_tester.py' --mode full --seed 20260927
python3 '96-Local Testing/01-Core/18-bitset_tester.py' --mode quick --seed 20260927
python3 '96-Local Testing/01-Core/02-debug_tester.py' --mode quick --seed 20260927
python3 '96-Local Testing/02-integration.py'
python3 '96-Local Testing/00-Tools/02-online_tester.py'
python3 '97-Online Testing/03-workspace.py' --check
python3 '98-Team Notebook/01-notebook.py' list
```

Sanitizer runs retain leak checking; an initial sandbox ptrace restriction was resolved by approved execution outside that sandbox. Full/mini evidence distinguishes those reruns from actual arithmetic failures. No fresh performance claim is made for the unchanged full engine or renamed Bitset. No online submission was made. Finite tests and catalog/path checks do not prove all possible algorithm inputs or implement the remaining inventory.

Hashes at this migration for files whose earlier evidence refers to an older name or generated snapshot:

| File at this migration | SHA256 |
|---|---|
| `01-Core/02-debug.hpp` | `2efc4730a89f75b079e5c394b9701cafb5dc38f7528fcd6f24df0a3795e8e08a` |
| `01-Core/18-bitset.hpp` | `01150bfcbf3638f8407bb3e19ad6c421c3e47b61c32ee37df3b610c39b640bd4` |
| `99-Workspace/template.cpp` | `dd51486bf075e4c3dd792dfc7fa380eef3dfd3f97a90f6f44e1806f219f3b068` |

The permanent [consistency validator](<../../96-Local Testing/03-consistency.py>) audits exact Markdown/machine ownership, target numbering, package prerequisites, local links/formatting, current map destinations/includes, Core aggregate coverage, quick-suite discovery, archived hashes, monolith provenance, expansion manifests and missing-workspace reporting. It is read-only except for temporary fixtures. The integration runner now fails clearly for a missing required Workspace snapshot; generation remains explicit.

## Package Scope

SUP01, C15, SUP05, C02 kept their original scope, with C15 on `18-bitset.hpp`; C03/C16 covered both C03 and C16 and their reduced and full contracts.
