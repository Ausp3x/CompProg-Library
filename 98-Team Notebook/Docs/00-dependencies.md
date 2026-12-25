# 05-dependencies.py

## Overview

Library files include other library files. If you type a file by hand in a contest, you also have to type those. `05-dependencies.py` reads the `#include` lines and lists the files to type, in an order that compiles. It can also draw a chart of the includes of a folder.

Other tools use what it finds. The notebook adds the files that a chosen file needs. The website shows them on the page of each file. The project also keeps a list of all work to be done, its plan. If one file includes another, the plan must say that the work on the first needs the work on the second. A script checks this.

To type only what one function needs, use [`grab`](<../../09-Contest Testing/00-index.md>).

**Terms:**

- **Header:** a library file in C++, such as `001-dsu.hpp`.
- **Closure:** a header together with all headers that it needs, directly or through others.
- **Typing order:** an order in which every header comes after the ones it includes.
- **Mermaid:** a language for charts. GitHub and the website draw them.

### How to Use It

Run these in the folder `98-Team Notebook`.

| Command | What It Does |
|---|---|
| `python3 05-dependencies.py closure '05-Mathematics/012-combinatorics_advanced.hpp'` | Lists the closure of this header in typing order, with the number of lines. |
| `python3 05-dependencies.py closure` | Does so for every header. |
| `python3 05-dependencies.py chart '07-Strings'` | Prints the chart of this folder. |
| `python3 05-dependencies.py chart` | Prints the chart of every folder. |

## Contracts

### Scope

This document covers [`05-dependencies.py`](../05-dependencies.py), the prerequisites that [`plan.py`](../../00-Guidelines/13-Plan/plan.py) `check` derives from the includes, and how [`01-notebook.py`](../01-notebook.py) adds dependencies to a selection. The tool lives in this folder and prints on demand, and nothing generated is checked in (user decision 2026-10-24). Reason: [decision log](../../00-Guidelines/10-decisions.md), Dependency Graph and Documentation Site (2026-10-24). Package: SUP07.

### Graph

- **Nodes:** every `*.hpp` under `0[1-7]-*/` outside `97-Legacy`. `.cpp` and Python sources are none: `01`–`07` hold only headers, and no `import` statement reaches a Python module (`04-python.md`, Modules are copy-pasteable), so Python has no edge to follow.
- **Edges:** a node's quoted includes in source order, in any form `[spaces]#[spaces]include "…"` (user decision 2026-10-24). Paths are made relative to the repository. System includes are ignored.
- **Comments:** the includes are read after `strip_cpp`, shared with `03-consistency.py`, has blanked comments, those on directive lines included.
- **Aggregates:** `998-basic` and `999-all` are nodes, but charts and the plan check skip them, because no package owns them.
- **Errors:** an include that does not resolve is an error of `03-consistency.py`. An include inside an `#if` block is an error of `plan.py check`, because the graph treats every include as active.

### Closure

- **Order:** the header and its transitive includes, each after its own includes (depth-first post-order in include order). Typing from top to bottom therefore compiles.
- **Line Counts:** the number of `\n`, plus one for a last line without it.
- **Output:** `closure` prints the header, the number of files, the total of lines, and the lines of each file. It then points to [`10-grab.py`](<../../09-Contest Testing/10-grab.py>), which extracts only the declarations that a name reaches (user decision 2026-11-05).

### Chart

- **Form:** a Mermaid `flowchart LR`, in which an arrow means "includes". It holds the folder's headers, and external targets grouped by folder. It has no edges to the template, and gives the number of the folder's other headers, which include at most the template.
- **Links:** with `links` (header to URL, passed by [`06-site.py`](../06-site.py)), each header in it opens its page.

### Plan

- **Rule:** when a header of one package includes a header of another, the second package must be a direct prerequisite of the first (user decision 2026-10-24). The rules are in the [plan index](../../00-Guidelines/13-Plan/00-index.md) and the reasons in the decision log.
- **`include_edges`:** it lists (package, prerequisite, header, include) for owned headers in different packages. Before restructure R2 (2026-12-14) it did so for batches.
- **`check` and `doctor --fix`:** `check` requires each such prerequisite directly. `doctor --fix` appends the missing ones to `packages.json`.
- **Order of the Plan:** a prerequisite may stand after its package only while one of the two is verified (`Prerequisite after its package`).

### Notebook

- **In the Browser:** a ticked header ticks its unticked closure, placed before it. A dependency can still be unticked.
- **On the Command Line:** `save --select` puts each missing dependency before the first source that needs it and reports what it added (user decision 2026-10-24). `--no-deps` keeps the selection as given. A dependency selected later in the order is not moved.
- **Unselectable Dependency:** a dependency that is not a selectable source fails the save, and the error names both files. The label in the browser names it too.
- **`Needs:` Line:** each section lists the direct includes, marked `(not selected)` where that holds. The template is listed only when it is not selected.
- **Whole Files:** a printed header is the whole file, and its includes print as sections of their own when selected. Extracting only what a name needs is the job of `10-grab.py`.

## Feature-to-Test Map

The testers are [`04-dependencies_tester.py`](<../../96-Local Testing/00-Tools/04-dependencies_tester.py>) (33 tests) and [`03-notebook_tester.py`](<../../96-Local Testing/00-Tools/03-notebook_tester.py>).

- Quick runs the `-MM` and compile oracles on a sample of 15 headers, every other oracle on all headers of the repository, and 20 random DAGs.
- Full runs both compiler oracles on every header, and 100 random DAGs.
- Stress takes `--rounds` DAGs and adds random fixtures on disk.

The oracles:

- an independent scanner for includes, with `os.walk`;
- the closures that `$CXX -std=gnu++20 -MM` prints;
- each closure, in typing order and without its quoted includes, compiled with `-fsyntax-only` in an empty directory (every header but the aggregates);
- iterative post-order and fixed-point reachability on random DAGs;
- raw counts of newlines;
- a separate computation of owners and prerequisites for `plan.py`;
- the page's handlers for tick, order, and submit, run twice on the same steps: under `node` with a small stand-in for the DOM, and on the generated page in headless Chromium, through the browser's DOM, events, and form submission.
  - Chromium gets a `data:` URL and keeps its temporary files in the test's directory.
  - The steps cover a typing order unlike the path order, the move buttons of the first and last row, unticking after a dependency was unticked, and a box restored without events before two submits.

| Feature | Test |
|---|---|
| `headers` (`../` in paths, 97-Legacy at any depth, angle, indented and commented includes, other suffixes and folders, CRLF) | `test_headers_scan_normalisation_and_exclusions`, `test_headers_scan_empty_root`, `test_repo_graph_matches_scanner` |
| `closure` (chain, diamond, no repeats, an unknown include as a leaf, typing order) | `test_closure_chain_diamond_dedup`, `test_repo_typing_order`, `test_random_dags` |
| Every header's closure equals `-MM` with g++ and g++-14 | `test_repo_mm_closure_all` (`_sample` in quick) |
| `lines` (only `\n` ends a line, a missing final newline counts) | `test_lines_count`, `test_repo_line_counts` |
| `strip_cpp` (layout kept; comments, literals, raw strings, digit separators; comments and literals on directive lines, over several lines too), `includes` (`#if` depth, comments), conditional headers | `test_strip_cpp_keeps_layout_and_directives`, `test_strip_cpp_directive_comment_regressions`, `test_strip_cpp_splices_and_unterminated`, `test_includes_comments_literals_and_depth`, `test_headers_conditional_and_legacy_root` |
| Typing order compiles | `test_repo_compile_closure_all` (`_sample` in quick) |
| `describe` (plain closure, no Compact or mini note, the last line about `10-grab.py`; on disk in stress) | `test_describe_text`, `test_repo_describe`, `test_random_dags` |
| `chart` (exact edges, no edge to the template or the aggregates, subgraphs, number of isolated headers, `links`) | `test_chart_edges_groups_and_isolated_count` |
| Exit codes of the command line | `test_cli_fixture_exit_codes_and_output`, `test_cli_repository` |
| `plan.py` `include_edges` (unowned includes ignored) | `test_plan_include_edges_oracle`, `test_plan_include_edges_unowned_files` |
| `plan.py check` (a direct prerequisite is required even when it is reachable through others; a later one only while both are open; cycles; conditional includes) | `test_plan_check_real_copy_passes`, `test_plan_check_undeclared_include_edge`, `test_plan_check_late_only_while_both_open`, `test_plan_check_cycles`, `test_plan_check_conditional_include` |
| `plan.py move` (refused before an open prerequisite, the file unchanged; otherwise only the mover changes place; bad arguments refused), `set` (never reorders) | `test_plan_move_cli`, `test_plan_set_keeps_order` |
| `plan.py doctor --fix` (restores, the same result twice, `fix=False` writes nothing) | `test_plan_doctor_fix_restores_prerequisites` |
| Notebook `with_dependencies`, `needs`, `Needs:` lines | `test_with_dependencies_typing_order_and_user_order`, `test_needs_marks_unselected_and_template`, `test_generate_writes_needs_lines` |
| Notebook `data-deps`, `title`, and tick handler, under `node` and in Chromium | `test_page_dependency_attributes_and_script`, `test_page_script_ticks_dependencies_under_node`, `test_page_script_ticks_dependencies_in_chromium` |
| Notebook `save --deps/--no-deps` (no `Added dependencies:` line when the save fails), unselectable dependency (error and warning in the label) | `test_cli_save_adds_dependencies_unless_disabled`, `test_unselectable_dependency_errors_and_warns` |

## Commands and Results

| Run | Result |
|---|---|
| Dependencies, quick (2026-12-19) | PASS, 31 tests, 24 s, peak 127 MB |
| Dependencies, full (2026-12-19) | PASS, 33 tests, 285 s, peak 690 MB |
| Dependencies, full with g++-14 and without ccache (2026-11-27) | PASS, 32 tests, 266 s, peaks 1209 MB (pre-flight, cap 2048) and 2090 MB |
| Dependencies, stress (2026-11-27) | PASS, 32 tests, 41 s, peak 140 MB |
| Notebook (2026-12-19) | PASS, 13 tests, 0 SKIP (node and chromium present), peak 196 MB; six runs at once left no temporary files of Chromium |
| `plan.py check` (2026-12-19) | ok; 42 prerequisites stand after their package, each beside a verified one |

```bash
python3 '96-Local Testing/00-Tools/04-dependencies_tester.py' --mode quick
python3 '96-Local Testing/00-Tools/04-dependencies_tester.py' --mode full --seed 1
CXX=g++-14 CCACHE_DISABLE=1 python3 '96-Local Testing/00-Tools/04-dependencies_tester.py' --mode full --seed 1
python3 '96-Local Testing/00-Tools/04-dependencies_tester.py' --mode stress --seed 1
python3 '96-Local Testing/00-Tools/03-notebook_tester.py'
python3 '00-Guidelines/13-Plan/plan.py' check
```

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
- 2026-12-19: Limits recheck (follow-up 1): the tick handler is also tested in headless Chromium; review fixed 7 findings (four tick-test gaps, Chromium temporaries outside the test directory, a stale quick result, the reason Python has no edges); the unfollowed `.cpp` and Python sources, the late-prerequisite waiver and whole-file printing moved to Contracts; the notebook tester (13 tests) and the full dependencies run (33 tests) passed.
- 2026-12-24: SUP08 follow-ups: `chart` takes `links`, which open a header's page from its node on the site; full (33 tests) passed.
- 2026-12-26: SUP53: rewritten in the shape of `02-structure.md` (Other Documents). An independent agent compared it with the old text and the code. The number in a chart also counts the template itself. Two readers read the Overview. The second stumbled on the sentence about the plan, whose new wording no reader has seen.
