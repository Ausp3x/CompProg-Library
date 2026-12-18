# Header Dependency Graph — Evidence (SUP07)

Scope: the include graph of the `01`–`07` headers, typing-order closures and per-folder charts ([05-dependencies.py](../05-dependencies.py)), include-derived package prerequisites enforced by [plan.py](../../00-Guidelines/13-Plan/plan.py) `check`, and dependency selection in the [notebook](../01-notebook.py) (SUP07; reason: [decision log](../../00-Guidelines/10-decisions.md), Dependency graph and documentation site).

## Contracts

- Location (user decision 2026-10-24): the tool lives in this folder and prints closures and charts on demand; nothing generated is checked in.
- Graph: the nodes are every `*.hpp` under `0[1-7]-*/` outside `97-Legacy`. Each node's edges are its quoted includes in source order, in any `[spaces]#[spaces]include "…"` form (user decision 2026-10-24), read after `strip_cpp` (shared with `03-consistency.py`) blanks comments, those on directive lines included. Paths are normalised to repository-relative ones, and system includes are ignored. `.cpp` and Python sources are not nodes: `01`–`07` hold only headers, and no `import` statement reaches a Python module (`04-python.md`, Modules are copy-pasteable), so Python has no edge to follow. Aggregates (`998-basic`, `999-all`) are nodes, but charts and the plan check skip them because no package owns them. An unresolved include is a `03-consistency.py` error. An include inside an `#if` block is a `plan.py check` error, because the graph treats every include as active.
- Closure: the header and its transitive includes, each after its own includes (depth-first post-order in include order), so typing top to bottom compiles. Line counts are `\n` counts, plus one for a final line without it. `closure` on the CLI prints the header, file count, total lines and per-file lines, then points to [10-grab.py](<../../09-Contest Testing/10-grab.py>), which extracts only the declarations a name reaches (user decision 2026-11-05).
- Chart: Mermaid `flowchart LR`, arrow meaning "includes", the folder's headers with external targets grouped by folder, no template edges, and a count of the headers that include only the template.
- Plan (user decision 2026-10-24; rules in the [plan index](../../00-Guidelines/13-Plan/00-index.md), reasons in the decision log): `include_edges` lists (package, prerequisite, header, include) for owned headers in different packages (batches until restructure R2, 2026-12-14). `check` requires each such prerequisite directly, and `doctor --fix` appends the missing ones to `packages.json`. A prerequisite may stand after its package in plan order only while one of the two is verified (`Prerequisite after its package`). The removed ST06 -> ST03 edge was test-only (the SA-IS tester includes the suffix array) and formed a cycle with the new ST03 -> ST06.
- Notebook: a ticked header ticks its unticked closure, placed before it. By default `save --select` inserts each missing dependency before the first source that needs it and reports the additions (user decision 2026-10-24); `--no-deps` keeps the selection as given. A dependency selected later in the order is not moved. A dependency that is not a selectable source fails the save with both names, and the UI label names it. Each section's `Needs:` line lists the direct includes, the template only when it is unselected, with `(not selected)` marks. Unticking a dependency stays possible. A printed header is the whole file, and its includes print as their own sections when selected; extracting only what a name needs is `10-grab.py`'s job.

## Feature-to-Test Map

Testers: [04-dependencies_tester.py](<../../96-Local Testing/00-Tools/04-dependencies_tester.py>) (33 tests) and [03-notebook_tester.py](<../../96-Local Testing/00-Tools/03-notebook_tester.py>).

- quick runs the `-MM` and compile oracles on a 15-header sample, every other repository oracle on all headers, and 20 random DAGs.
- full runs both compiler oracles on every header with 100 random DAGs; stress takes `--rounds` DAGs and adds on-disk random fixtures.

Oracles:

- an independent `os.walk` include scanner;
- `$CXX -std=gnu++20 -MM` closures;
- each closure concatenated in typing order without its quoted includes and compiled with `-fsyntax-only` in an empty directory (174 non-aggregate headers on 2026-11-05);
- the page's tick, order and submit handlers run twice on the same steps: under `node` with a small DOM shim, and on the generated page in headless Chromium, through the browser's DOM, events and form submission (a `data:` URL, Chromium's temporaries in the test's directory); the steps cover typing order unlike path order, the first and last rows' move buttons, unticking after a dependency was unticked, and a box restored without events before two submits;
- iterative post-order and fixed-point reachability on random DAGs;
- raw newline counts;
- a separate owner and prerequisite computation for `plan.py`.

| Feature | Tests |
|---|---|
| `headers` (normalising `../`, 97-Legacy at any depth, angle, indented and commented includes, other suffixes and folders, CRLF) | `test_headers_scan_normalisation_and_exclusions`, `test_headers_scan_empty_root`, `test_repo_graph_matches_scanner` |
| `closure` (chain, diamond, dedup, unknown include as a leaf, typing order) | `test_closure_chain_diamond_dedup`, `test_repo_typing_order`, `test_random_dags`; all 188 headers (2026-11-05) equal `-MM` with g++ and g++-14: `test_repo_mm_closure_all` (`_sample` in quick) |
| `lines` (only `\n` ends a line, a missing final newline counts) | `test_lines_count`, `test_repo_line_counts` |
| `strip_cpp` (layout kept; comments, literals, raw strings, digit separators; directive comments including multi-line ones, directive literals), `includes` (`#if` depth, comments), conditional headers | `test_strip_cpp_keeps_layout_and_directives`, `test_strip_cpp_directive_comment_regressions`, `test_strip_cpp_splices_and_unterminated`, `test_includes_comments_literals_and_depth`, `test_headers_conditional_and_legacy_root` |
| typing order compiles | `test_repo_compile_closure_all` (`_sample` in quick) |
| `describe` (plain closure, no Compact or mini note, closing `10-grab.py` line; on disk in stress), `chart` (exact edge set, no template edge or aggregates, subgraphs, isolated count), CLI exit codes | `test_describe_text`, `test_repo_describe`, `test_random_dags`, `test_chart_edges_groups_and_isolated_count`, `test_cli_fixture_exit_codes_and_output`, `test_cli_repository` |
| `plan.py` `include_edges` (unowned includes ignored), `check` (direct prerequisite required even when reachable transitively; late only while both open; cycles), `move` (refused before an open prerequisite, the file unchanged; otherwise only the mover changes place; bad arguments refused), `set` (never reorders), `doctor --fix` (restores, idempotent, `fix=False` writes nothing) | `test_plan_include_edges_oracle`, `test_plan_include_edges_unowned_files`, `test_plan_check_real_copy_passes`, `test_plan_check_undeclared_include_edge`, `test_plan_check_late_only_while_both_open`, `test_plan_check_cycles`, `test_plan_check_conditional_include`, `test_plan_move_cli`, `test_plan_set_keeps_order`, `test_plan_doctor_fix_restores_prerequisites` |
| Notebook `with_dependencies`, `needs`, `Needs:` lines, `data-deps`, `title` and tick handler, CLI `save --deps/--no-deps` (no `Added dependencies:` line when the save fails), unselectable dependency (error and label warning), tick handler under `node` and in Chromium | `test_with_dependencies_typing_order_and_user_order`, `test_needs_marks_unselected_and_template`, `test_generate_writes_needs_lines`, `test_page_dependency_attributes_and_script`, `test_cli_save_adds_dependencies_unless_disabled`, `test_unselectable_dependency_errors_and_warns`, `test_page_script_ticks_dependencies_under_node`, `test_page_script_ticks_dependencies_in_chromium` |

## Commands and Results

```bash
python3 '96-Local Testing/00-Tools/04-dependencies_tester.py' --mode quick                    # 2026-12-19: PASS, 31 tests, 24 s, peak 127 MB
python3 '96-Local Testing/00-Tools/04-dependencies_tester.py' --mode full --seed 1            # 2026-12-19: PASS, 33 tests, 285 s, peak 690 MB
CXX=g++-14 CCACHE_DISABLE=1 python3 '96-Local Testing/00-Tools/04-dependencies_tester.py' --mode full --seed 1   # 2026-11-27: PASS, 32 tests, 266 s, peaks 1209 MB (pre-flight, cap 2048) and 2090 MB
python3 '96-Local Testing/00-Tools/04-dependencies_tester.py' --mode stress --seed 1          # 2026-11-27: PASS, 32 tests, 41 s, peak 140 MB
python3 '96-Local Testing/00-Tools/03-notebook_tester.py'                                     # 2026-12-19: PASS, 13 tests, 0 SKIP (node and chromium present), peak 196 MB; six runs at once left no Chromium temporaries
python3 '00-Guidelines/13-Plan/plan.py' check                                                 # 2026-12-19: plan check: ok; 42 prerequisites stand after their package, each beside a verified one
```

Graph on 2026-10-24: 177 headers (14 aggregates) and 580 include edges (162 into the template; 357 and 160 outside the aggregates); the largest closures were `05-Mathematics/012-combinatorics_advanced.hpp` (13 files, 5403 lines), `03-Geometry/019-lattice_geometry.hpp` (3268 lines) and `03-Geometry/014-minimumenclosingcircle.hpp` (3039 lines). The repository oracles covered 188 headers, 174 of them non-aggregate, on 2026-11-05. The tool testers' later counts (`04-dependencies` 30 quick and 32 full, `03-notebook` 12, 2026-11-10) are in [00-parallel.md](<../../96-Local Testing/Docs/00-parallel.md>).

## Limits and Handoffs

None.

## History

- 2026-10-24: SUP07 introduced the graph, the include-edge and cycle checks and notebook dependency selection; 58 include edges between batches (53 batch pairs, 11 edges implied by other prerequisites, 47 not even transitive) were not direct prerequisites, `doctor --fix` added the 53 pairs and `check` passed; review fixed 6 findings (a batch cycle, the late-check waiver and `rank`, test gaps, counts); all testers passed on g++ and g++-14.
- 2026-10-24: `/finish` audit and diff review: 14 defects fixed (line counts, mini notes, shared literal-aware stripper, directive comments and splices, a repeated scan, repeated decisions, rank wording, tester docstring and summary line, a legacy-path test, an unrecorded claim); user decisions recorded; added a compile oracle for typing order, comment, any-form include and `#if` handling, Compact needing a reduction, the unselectable-dependency message and a node test (SKIP until installed); all testers passed on g++ and g++-14.
- 2026-10-25: SUP16 `/finish` (user decision 2026-10-25): `plan.py set` now re-ranks before saving. A package set to in-progress out of rank order had made `test_plan_rank_keeps_schedule_and_waived_inversions` fail until `plan.py rank` ran.
- 2026-11-05: SUP22 retired the substitutes (TESTED_MINIS, Compact-skippable includes, mini notes); extraction by 10-grab.py replaces them; testers passed on g++ and g++-14.
- 2026-11-24: `/finish SUP34` (SUP34, user decision 2026-11-24): the plan-rule fixture copied the whole working tree to `/tmp`, git-ignored caches included, and its 2 GB cap killed the full run's pre-flight once `96-Local Testing/.judge-cache` had grown to 19 GB, its copy filling the cap with tmpfs pages; it now copies only the files git lists (tracked and untracked, not ignored) outside `OLD` and `95-Resources`. The full run passed: 32 tests, peak 1,201 MB.
- 2026-11-27: final process change (user decisions 2026-11-26 and 2026-11-27; `plan.py` follow-ups and the limits check): full and stress passed on g++. On `g++-14` the quick pre-flight was killed at its 2,048 MB cap, because C03's uncommitted `01-Core/05-modint.hpp` raises one `-fsyntax-only` unit of the `05-Mathematics` closure from 480 MB to 1,189 MB and two such compiles overlapped; with `CP_TEST_PREFLIGHT_MB=4096` the full run passed. Filed as a follow-up on C03, to settle before C03 lands.
- 2026-11-27: C03's follow-up (user request 2026-11-27): the compile oracle admits each `-fsyntax-only` compile through the shared `Builder` admission at `COMPILE_MB` (1,300 MB) within the cap in force, in place of a fixed pool of four, so the 2,048 MB pre-flight compiles one at a time and the full run two at once. With C03's uncommitted `01-Core/05-modint.hpp` (blob `ed491fe7`) on `g++-14` without ccache, the pre-flight peaked at 1,209 MB and the full run at 2,090 MB; full, stress and `g++-14` with ccache passed too (Commands and Results).
- 2026-12-14: restructure R2 (SUP37) merged the batches into packages: the plan-rule tests read prerequisites from `packages.json`, `rank` and its tests are gone, `move` and `set` keeping the order are tested; 10 plan-rule tests passed.
- 2026-12-19: Limits recheck (follow-up 1): the tick handler is also tested in headless Chromium; review fixed 7 findings (four tick-test gaps, Chromium temporaries outside the test directory, a stale quick result, the reason Python has no edges), and six page-script mutants (dependency order sorted, move guard dropped, untick re-ticking, no resync or no hidden-input reset at submit, dependencies not ticked) fail both tick tests; the unfollowed `.cpp` and Python sources, the late-prerequisite waiver and whole-file printing moved to Contracts; the notebook tester (13 tests) and the full dependencies run (33 tests) passed.
