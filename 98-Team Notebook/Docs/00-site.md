# Documentation Site — Evidence (SUP08)

Scope: the documentation-site generator [06-site.py](../06-site.py) for Zensical or MkDocs Material and its Markdown module [_06_markdown.py](../_06_markdown.py), with its pages, charts, link rewriting and article merge (SUP08). Reasons: [decision log](../../00-Guidelines/10-decisions.md), Dependency Graph and Documentation Site (2026-10-24). Rules: [07-notebook.md](../../00-Guidelines/07-notebook.md).

## Contracts

- Location (user decision 2026-10-25): the generator lives in this folder and writes the git-ignored `site/`, which holds `mkdocs.yml`, `docs/`, `html/` and the engines' `.cache`. `generate` uses the standard library only. It builds every page first and then replaces `site/docs`, so no stale page survives.
- Engines (user decisions 2026-10-25):
  - Zensical is an alpha release (0.1.7), installed with pipx. Material for MkDocs announces its end of life on 2027-05-05 and stays the fallback until then.
  - The generated `mkdocs.yml` serves both Zensical and MkDocs Material.
  - `build` runs `<engine> build -f site/mkdocs.yml --strict`. `serve` generates once and runs `<engine> serve -f site/mkdocs.yml --dev-addr 127.0.0.1:<port>`; restart it after edits, and end it with Ctrl+C (exit code 130).
  - `--engine auto`, the default, takes the first usable engine: Zensical, then MkDocs. An engine is usable when it is on PATH and the Python on its `#!` line imports what the site needs: `zensical`, or `material` and `pymdownx`. The `#!/bin/sh` launcher that pip and uv write for a long path or one with spaces is read too. Arch's `mkdocs-material` package does not pull in `python-pymdown-extensions` (found 2026-10-25). An engine whose Python lacks Pygments builds with a `NOTE`: code then has no colours and no line numbers (found 2026-12-23; `mkdocs-material` does not pull it in either).
  - With no usable engine, the command names each engine's problem and how to install it, and exits 1.
- Pages: one per inventory row (plan.py `inventories`) whose header or module exists, at `<folder, lowercase with hyphens>/<NN-stem>.md`, the evidence document's name. A page holds, in order:
  - an H1 with the file name;
  - a facts line with folder, topic, tier, Core's Basic flag, status, line count, last commit date (`git log %cs`; omitted outside git) and the GitHub source and evidence links;
  - the `#include` line and the `10-grab.py` command for the first name of the row (headers; user decision 2026-12-23);
  - the evidence document's `## Overview`, when it has one (`02-structure.md`; user decision 2026-12-23), then the article. The Overview takes the place of the next two lists;
  - `## Operations`, one bullet per `;` outside parentheses and brackets, where a half-open `[l, r)` counts as a bracket pair;
  - `## Complexity` (user decision 2026-10-25), which lists each declaration with its complexity comment, every `// T:` or `// S:` line of the header (`03-cpp.md`, Complexity Comments). The declaration is the code after that line up to the first `{` or `;` outside parentheses. Each is one code span whose delimiters outrun any backtick inside (`05-Mathematics/010-crt.hpp` has some). At most the next 11 lines are read; the tester fails on a declaration they or a brace inside brackets cut short;
  - the evidence sections, copied verbatim with their titles: `## Contracts`, then `## Dependencies` (headers in the include graph), `## Limits and Handoffs` and `## Sources`;
  - `## Tests`, the tracked files of plan.py `tests_for`;
  - `## Aliases`, the document's search words, so that the site's search finds a header by them;
  - `## Source`, the file in a collapsed `??? abstract` block, fenced by more backticks than any run inside it, with the line numbers that the Overview's copy list names.
- Dependencies come from [05-dependencies.py](../05-dependencies.py) `closure`. The section lists the direct includes, the typing order with line counts and total, and the direct includers except aggregates, each with its row status. A sentence points to `09-Contest Testing/10-grab.py`, linked on GitHub once tracked, for extracting only the declarations a name reaches. Python imports are not followed, since no module exists yet.
- Folders: `index.md` holds the inventory Scope paragraph, a link to the notes page when `Docs/00-notes.md` exists (copied whole) and the folder article. For `01`–`07` it adds the `chart` Mermaid flowchart, whose nodes open the headers' pages, or a sentence when every header includes only the template. The inventory tables follow per topic with their Tier column, header cells linked to existing pages. Once a row's document has an Overview, the table has a column What It Does with the first sentence of each. The home page counts rows, pages and verified rows per folder, then lists every topic with each folder's rows linked to its section on the folder page (`02-structure.md`, Topics). The nav lists the home page, then per folder its overview, notes and pages in inventory order, grouped by topic.
- Articles (user decisions 2026-10-25):
  - `Articles/<NN-Folder>/<NN-stem>.md` is merged into that header's page after the include line, and `Articles/<NN-Folder>/00-index.md` into the folder overview after the notes link, each without its first `# ` line.
  - Other files under `Articles/<NN-Folder>/` are assets such as images, copied beside the folder's pages.
  - An article without an existing inventory header, module or folder, or a file outside a known folder, raises `SiteError` naming it.
- Links: copied Markdown (scope, cells, evidence sections, notes, articles) is relinked relative to its own file.
  - Site targets: a header, its evidence document or article, a folder and its index, article or notes, and an article asset. The rewrite targets the site page when the target has a page and the anchor exists there.
  - Anchors into a copied document (evidence, article, notes, and the inventory, whose topic headings head the tables) are that document's own heading ids. The page maps each to the id the same heading gets on the page, which differs when an earlier part repeats the heading (user decision 2026-10-25). A link to a heading the page does not copy goes to GitHub.
  - Repository links: any other link goes to `<origin>/blob|tree/master/<path>`, with `?raw=true` for an image, else with the link's own query (`?plain=1`), when the path is tracked (`git ls-files`; outside git, any existing path) and an `origin` remote is set. Credentials are removed from the remote, an SSH alias (`github-work:u/r.git`) is resolved with `ssh -G`, and a host that serves SSH alone (`ssh.github.com`, `altssh.gitlab.com`) stands for its site. The links name `master`, so a file not yet pushed returns 404 there. Failing that, the label stays as plain text.
  - Read: `[label](url "title")` with brackets nested in the label and parentheses 32 deep in the URL (GitHub's limit), `[label][id]`, `[id][]` and `[id]`, images, `<url>`, bare `https://`, `ftp://` and `www.` addresses, e-mail addresses (`mailto:` and `xmpp:` ones, and those written with escapes or entities, too), and `href` and `src` in raw HTML tags. A reference link becomes an inline one, with the first definition of its id in the whole source document, since a copied section may lack it; the definitions themselves are not written.
  - In raw HTML, as in the Overview tables, a link to a page names its `.html` file, since the engines change `.md` in Markdown links only, and a link without a target shows its text alone.
  - Unchanged: external and `mailto:` links, and what is no link on GitHub (escaped brackets, inline code, formulas, fences).
- Markdown (every form of the old limits is read: user decision 2026-12-23; whole documents by GitHub's rules: decided by the session, `10-decisions.md`, 2026-12-23): a copied document shows on the site what GitHub shows: the same blocks, text, emphasis, code, links and images. Python-Markdown, which both engines use, reads many forms otherwise, so `_06_markdown.py` reads each document by the rules of GitHub Flavored Markdown and `rewrite` writes it in one spelling that the renderer can read only one way:
  - Blocks: lists indented by four a level, a blank line between blocks, `<!-- -->` between neighbouring lists or quotes that are apart, every code block a fence with no more than the language and options `superfences` accepts, both heading kinds as `#`, tables with outer pipes and full rows, and task boxes as `<input>`, tabs in code as spaces up to stops of four, as the renderer writes them. A table without rows is written in HTML, since the renderer would add an empty one.
  - Inline: emphasis as `<em>`, `<strong>` and `<del>`, hard breaks as `<br>`, links inline, an image's alternative text without its markup, a `|` in a table cell's formula as `&#124;`, and each character that could act as markup as an entity (`&#42;`), in link titles and tag attributes too.
  - Outside GitHub's rules, read as the site shows them: `$…$`, `$$…$$`, `\(…\)`, `\[…\]` and `\begin{…}…\end{…}` are formulas, copied character for character, and `!!!` and `???` open a box whose content is indented by four. A line opens one only when the renderer reads the whole line so (`!!! type "Title"`, the title's Markdown read); any other, such as `!!! note Some title.`, is text.
  - Raw HTML keeps its tags, and the text in a raw block shows as it is, as on GitHub. The tags GitHub shows as text (`<title>`, `<script>` and seven more) are text here too, and what a browser hides (comments, `<?…?>`, `<!X …>`, `<![CDATA[…]]>`) is left out. Every `<pre>` is written on one line, its line breaks as `&#10;`. An empty `<b></b>` stands before a tag that a later block closes, such as `<details>`, so that the renderer reads the blocks between as Markdown, before an element with text after its end, which the renderer would scramble, and in place of a comment inside a text. Raw images, links or text with only blank lines between them share a line, as on GitHub.
  - Not followed (user decision 2026-12-24): GitHub's parser misses code spans after an unmatched run of two or more backticks, forgets openers after a run of four or more `*`, can put a link inside a link, and shows a box in a task item that is underlined into a heading. Here the later spans and emphasis are read, no link holds another, and that box is text. It also adds a space to the lines of a fence indented by a tab in an item, never ends a comment that a blank line cuts inside raw HTML, which hides the rest of the page, and links the second part of an address with two `@` (`a@b.cd@e`, left out of the random tests); here those lines, the rest of the page and that text show as written (user decision 2026-12-24). In an item without blank lines, raw text after a comment starts a new line here and continues the line on GitHub (decided by the session).
  - Outside the specification, and in no document of the repository (user decision 2026-12-24): GitHub's alerts (`> [!NOTE]`), footnotes, `math` fences, `` $`x`$ `` formulas and emoji codes (`:tada:`) show as the plain Markdown they are. Boxes and `$` formulas serve instead; the markup of articles is chosen with the first ones, where these are decided again (follow-up on SUP09).
- Heading ids (user decision 2026-12-23, replacing the port of Python-Markdown's inline rules of 2026-10-25): the generator writes each id on its heading, `## Title {#title}`, which the `attr_list` extension reads, so no renderer version changes them.
  - An id is GitHub's: the shown text in lowercase, letters, marks, digits, `-` and connectors such as `_` kept, each space a hyphen, repeats numbered `-1`, `-2`. Underscores at a word's edge are dropped, since they could act as emphasis where the id is written; a link with them still finds its heading. A heading of which nothing stays is `section`. The only other differences from the 78 ids in github-slugger's fixtures, recorded from GitHub, are circled letters (`ⓐ`), which GitHub keeps, and characters newer than GitHub's Unicode version.
  - `validation.anchors: warn` with `--strict` fails the build on any anchor the site lacks.
- Rendering:
  - The Markdown extensions the rewritten pages need: `attr_list`, `sane_lists`, `tables`, `admonition`, `pymdownx.details`, `pymdownx.superfences`, `pymdownx.arithmatex`.
  - Search with the `offline` plugin, light and dark palettes, heading permalinks, code copy buttons, and Mermaid through a `superfences` custom fence.
  - Math: `pymdownx.arithmatex` (generic) with MathJax 3 for `$…$` and `$$…$$`, configured as cp-algorithms does but loading the SVG build `tex-svg-full.js`, which needs no font files and bundles every TeX extension.
  - The `privacy` plugin (user decision 2026-10-25) self-hosts every font and script the pages load under `assets/external`: Google Fonts, MathJax, Mermaid and the `iframe-worker` shim that `file://` search needs. The tester checks MathJax, Mermaid and the shim there. The first build downloads them; later builds reuse `site/.cache`, since the engine runs in `site/`, and a build after a cache wipe needs the network again. Both engines honour the plugin; Zensical's also stores files its own bundle names, such as a video player no page loads. The built pages open offline from `file://` with search, math and charts; only Material's request for the repository's star count goes unanswered.
  - The theme takes the sunset colours of the Overview tables (user decision 2026-12-23): `stylesheets/theme.css` holds those of the site and widens the text column so that an example line of 100 characters and the function tables fit; `stylesheets/overview.css` is a copy of [07-overview.css](../07-overview.css), the one look of all Overview tables. Below 1440 pixels the tables wrap their code at spaces.
  - `03-consistency.py` skips `site/`; the tester checks its Markdown hygiene.

## Feature-to-Test Map

Tester: [06-site_tester.py](<../../96-Local Testing/00-Tools/06-site_tester.py>), 69 tests, 68 of them in quick mode.

- quick: unit and fixture tests; 1500 random inline texts and 500 random block documents against GitHub's parser; `engine()` and the CLI on fake engine scripts, never starting a real one; 5 random fixture trees; every repository oracle on a temporary generation; the strict fixture builds once per engine executable found (every `zensical` or `mkdocs` on PATH, plus `CP_SITE_ENGINES`), and a built page opened offline in Chromium.
- full runs 8000 inline texts, 3000 block documents and 20 random trees and adds, per engine, the strict repository build with its built heading ids.
- stress runs `--rounds` random trees (default 200), three of them built strictly with every engine, 100 inline texts and 40 block documents per round.
- A missing engine, Chromium or `cmarkgfm` SKIPs its tests; Arch's `python-cmarkgfm`, `pipx inject mkdocs-material cmarkgfm` or `pip install cmarkgfm` into an engine's environment provides the last (`/setup-check` reports it). A strict build lost to a network failure (name resolution, a download timing out) is retried up to four times, then SKIPs; any other warning fails at once.
- Module pages and a Python Dependencies section are tested on fixtures, since the inventory holds no such module yet.

Oracles:

- GitHub's own parser (`cmarkgfm`, in the Python of an engine or of the tester). Its page of the original and Python-Markdown's page of the rewritten text must show the same runs of text in the same blocks (list starts, items, quotes, cells, headings, code with its spaces), with the same emphasis, code spans, breaks, task boxes, links, titles, images and their alternative text, the same table rows, and the written ids must be those of the headings' shown text. This runs on every copied document, with `MATH` in place of its inline formulas, and on the fixed forms and random documents.
- Python-Markdown and pymdown-extensions themselves, run by an engine's `#!` Python, for formulas, boxes and the ids of every page.
- Hand-computed fixture pages and engine messages.
- An independent reader of headings, ids, fences and code spans, validated against the built HTML.
- Copied documents located on their pages by the words of their lines, whatever the markup is written with; an independent link resolver; a regex inventory parse; an `os.walk` include scanner; an independent complexity-line parser; byte newline counts; `git log -1` per file.

Tests whose docstrings start with "Regression (SUP08)" reproduce the defects fixed in SUP08.

| Feature | Tests |
|---|---|
| `rewrite`: blocks and inline text (`Reader`, `inline`, `links`, `emphasis`, `code`, `cells`), each form alone, combined and on every copied document | `test_rewrite_cases`, `test_forms_as_on_github`, `test_inline_as_on_github`, `test_blocks_as_on_github`, `test_repo_as_on_github` |
| Formulas and boxes; time on long input | `test_math_and_boxes`; `test_rewrite_time` |
| `slug`, `tidy`, `numbered`, `heading_ids`, `outline`, the ids of each page | `test_slug_cases`, `test_heading_ids_cases`, `test_repo_heading_ids`, `test_repo_ids_python_markdown`, `test_random_trees` |
| `sections` (verbatim spans), `trimmed`, `items`, `page_name`, `folder_slug` | `test_sections_cases`, `test_repo_evidence_sections`, `test_trimmed_cases`, `test_trimmed_title_after_blank_lines`, `test_items_cases`, `test_repo_operations`, `test_names`, `test_repo_pages_match_inventory` |
| `complexity`, `literal` (Complexity section; backticks in comments) | `test_complexity_cases`, `test_header_complexity`, `test_repo_complexity`, `test_repo_complexity_code_spans`, `test_random_trees` |
| `git`, `repository`, `ssh_host` (scp and `ssh://` remotes, aliases, SSH-only hosts, trailing slashes, credentials), `changed`, `tracked`, git missing | `test_repository_urls`, `test_changed_dates`, `test_header_last_commit_git_fixture`, `test_repo_last_commit`, `test_tracked_files_only`, `test_missing_git` |
| `Site` pages and targets, `href`, `link`, `relink` (code spans, images, missing pages and anchors, no remote) | `test_site_pages_targets`, `test_href_and_link`, `test_relink_cases`, `test_overview_cell_anchor_links`, `test_repo_links_resolve`, `test_random_trees` |
| `page_ids`, `map_ids`, `definitions`, per-source anchors (a definition repeated in a section, repeated headings, inventory topic headings beside a folder article) | `test_first_definition_counts`, `test_anchors_per_source`, `test_folder_article`, `test_inventory_anchor_beside_folder_article`, `test_repo_copied_anchor_links`, `test_random_trees` |
| Folder overview and folder article, header and module pages, section order, dependencies, home with its topic table, chart links | `test_overview_pages`, `test_repo_chart_links`, `test_folder_article`, `test_header_page_dsu`, `test_header_page_python`, `test_converted_page` (the Overview, its tables' links, search words, What It Does), `test_header_section_order`, `test_dependencies_sections`, `test_repo_dependencies`, `test_home_page` |
| `files` (nav, YAML, plugins, orphan articles and assets), article assets and images, `generate` | `test_files_nav_yaml`, `test_files_orphan_articles`, `test_article_assets_and_images`, `test_generate_writes_only_out` |
| `engine` (preference and default, fallback, forcing, missing modules, a missing `#!` interpreter, non-Python `#!`), `run` and the CLI (arguments, working directory, exit codes) | `test_engine_choice`, `test_cli_generate`, `test_cli_engine_commands`, `test_cli_interrupt`, `test_cli_missing_engines`, `test_cli_orphan_exit`, `test_cli_honours_patched_site` |
| Generated Markdown hygiene (the `03-consistency.py` rules) | `test_fixture_markdown_rules_and_links`, `test_repo_markdown_rules` |
| Strict builds per engine (fixture, offline math, charts and chart links in Chromium, broken anchor and missing page fail, privacy leaves no CDN URL and self-hosts MathJax SVG, Mermaid and the search shim, repository with built ids), the retry after a lost download | `test_build_fixture_strict`, `test_build_broken_anchor_fails`, `test_build_privacy_self_hosted`, `test_repo_strict_build_and_ids`, `test_persistent_network_failure_skips`, `test_dead_url_fails`, `test_other_failure_is_not_retried` |

## Commands and Results

Latest run, 2026-12-24, after SUP51 put the Overview on the pages, with Zensical 0.1.7 and the system MkDocs 1.6.1 (Material 9.8.2, pymdown-extensions 12.1), Python-Markdown 3.11.4, `cmarkgfm`, and Pygments 2.21.0:

```bash
python3 '96-Local Testing/00-Tools/06-site_tester.py' --mode full    # PASS, 69 tests, none skipped, 275.6 s beside other runs after its quick run, peak 742 MB
python3 '98-Team Notebook/06-site.py' build --engine zensical        # strict build passed, 37 s with its downloads, 4 s without
python3 '98-Team Notebook/06-site.py' build --engine mkdocs          # strict build passed, 44 s
```

The Overview tables of the 19 pages of `02-Data Structures` were measured in Chromium in windows of 800, 1300, 1600, and 1920 pixels. With Zensical none is wider than its page. With MkDocs one of `005-prefix_sum.hpp` is 1 pixel wider in the two narrow windows. The tables, their links, the theme, the colours of the code, and the folded copy list were also looked at on single pages, with both engines and in both themes.

The run before, 2026-12-24 (SUP08), with Zensical 0.1.7 and two MkDocs 1.6.1: the system one (Arch: Material 9.8.2, pymdown-extensions 12.1) and one in a scratch venv (Material 9.8.3, pymdown-extensions 14.0.1, `cmarkgfm`). All use Python-Markdown 3.11.4. `ALL` names the Zensical and the venv's `mkdocs`; the system one is on PATH. The testers ran side by side, so their times are upper bounds.

```bash
CP_SITE_ENGINES=$ALL python3 '96-Local Testing/00-Tools/06-site_tester.py' --mode full                          # PASS, 68 tests, 3 engines, 195.4 s, peak 720 MB
CP_SITE_ENGINES=$ALL python3 '96-Local Testing/00-Tools/06-site_tester.py' --mode quick                         # PASS, 67 tests, 3 engines, 71.4 s, peak 329 MB
python3 '96-Local Testing/00-Tools/06-site_tester.py' --mode quick                                              # PASS, 67 tests, system MkDocs alone, Zensical and cmarkgfm SKIP, 79.9 s, peak 292 MB
CP_SITE_ENGINES=$ALL python3 '96-Local Testing/00-Tools/06-site_tester.py' --mode stress --seed 5 --rounds 60   # PASS, 68 tests, 214.5 s, peak 719 MB
python3 '96-Local Testing/00-Tools/04-dependencies_tester.py' --mode full                                       # PASS, 33 tests, 96.9 s, peak 600 MB
python3 '96-Local Testing/00-Tools/09-setup_tester.py' --mode full                                              # PASS, 107 tests, 78.4 s, peak 375 MB
python3 '98-Team Notebook/06-site.py' build --engine zensical                                                   # 195 pages, strict build passed
python3 '98-Team Notebook/06-site.py' build --engine mkdocs                                                     # 195 pages, strict build passed (system MkDocs)
python3 '98-Team Notebook/06-site.py' serve --engine zensical --port 8765                                       # HTTP 200 on 127.0.0.1 alone after 10 s; 404 until its first build ends
python3 '98-Team Notebook/06-site.py' serve --engine mkdocs --port 8766                                         # HTTP 200 on 127.0.0.1 alone after 19 s
python3 '00-Guidelines/13-Plan/plan.py' check                                                                   # plan check: ok
python3 '96-Local Testing/03-consistency.py'                                                                    # no errors
```

Two more comparisons with GitHub's parser, by scratch scripts that compare blocks, text, emphasis, code and links:

- All 296 tracked Markdown files, whether the site copies them or not: none differs.
- The 672 examples of the GitHub Flavored Markdown specification, blanks aside: 11 differ. Nine are nested `<strong>` that looks the same. The others are a PHP snippet holding `>`, of which a browser shows a part, and `<!-->`. Counting blanks, examples 1 to 3 differ too: tabs in code are written as spaces.

`07-checks.py` derives its stages from header targets, which SUP08 lacks.

## Completeness Sweep

`@researcher` compared the planned features with the generated sites of Nyaan, ei1333, hitonanode, suisen and maspypy (online-judge-verify-helper), cp-algorithms, the AtCoder Library documentation and KACTL; the `/finish` audit added OI Wiki, another Material site. Adopted: the `#include` line, status beside dependency links, last commit dates, provenance (the evidence Sources section), dark mode and permalinks, and cp-algorithms' MathJax configuration. Not adopted:

- Bundled listings (the closure expanded into one file): each page lists the typing order with links, and a bundle would repeat up to 5403 lines per page.
- A page per tester: the Tests list links each tester.
- Tags: topic, tier and status already group the nav and tables.
- OI Wiki's article markup extensions (`footnotes`, `def_list`, `pymdownx.tabbed`, `tasklist`, `snippets`), Disqus comments and a feedback widget: article markup is chosen with the first articles (SUP09), and comments do not suit a local site. OI Wiki self-hosts MathJax, as the `privacy` plugin does here.
- Usage examples, practice problems, conventions and install pages: hand-written content for the SUP09, SUP10, SUP11, SUP12, SUP13, SUP14, SUP15 articles.
- KACTL's per-file hash: a notebook feature, not a site feature.
- Authors (needs an API key) and RSS: no use for a local library site.
- Per-operation signature tables (AtCoder, ei1333): rows name operations without signatures, and contracts stay one block per header from the evidence document.

## Sources

| Source | Use |
|---|---|
| [cp-algorithms mkdocs.yml](https://raw.githubusercontent.com/cp-algorithms/cp-algorithms/main/mkdocs.yml) | arithmatex generic with MathJax 3 from unpkg, highlight, superfences, details, admonition, toc permalinks, code copy |
| [cp-algorithms: Segment Tree](https://cp-algorithms.com/data_structures/segment_tree.html) | Article layout, last update date, practice-problem lists (SUP09, SUP10, SUP11, SUP12, SUP13, SUP14, SUP15) |
| [Nyaan's library page](https://nyaannyaan.github.io/library/modint/montgomery-modint.hpp), [ei1333](https://ei1333.github.io/library/structure/segment-tree/segment-tree.hpp), [suisen](https://suisen-cp.github.io/cp-library-cpp/library/datastructure/segment_tree/segment_tree.hpp) | Include line, depends-on and required-by lists with status, verified-with, code and bundled code, last update |
| [AtCoder Library document](https://atcoder.github.io/ac-library/production/document_en/segtree.html) | Per-operation constraints and complexity (not adopted) |
| [KACTL](https://github.com/kth-competitive-programming/kactl) | Source, license and per-file hash conventions (not adopted) |
| [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) and its [blog](https://squidfunk.github.io/mkdocs-material/blog/) | Theme, search, offline and privacy plugins, Mermaid and math setup; maintenance mode since 2025-11-11 with critical and security fixes for at least 12 months |
| [Zensical migration guide](https://zensical.org/docs/compatibility/mkdocs/migration/) | Reads `mkdocs.yml`; `hooks` unsupported (unused here); plugin support not listed, so it was tested (Commands) |
| [hitonanode](https://hitonanode.github.io/cplib-cpp/), [maspypy](https://maspypy.github.io/library/), [online-judge-verify-helper](https://online-judge-tools.github.io/verification-helper/document.html) | Generated library sites: verification-file index, front-matter titles, MathJax |
| [OI Wiki mkdocs.yml](https://raw.githubusercontent.com/OI-wiki/OI-wiki/master/mkdocs.yml) | Material with self-hosted MathJax, `uslugify` toc slugs, article markup extensions (not adopted yet) |
| GitHub Flavored Markdown Spec 0.29 (2019-04-06), [spec.txt](https://raw.githubusercontent.com/github/cmark-gfm/7fe8904ee31fa24b772ae565c4908b1394850de6/test/spec.txt), filed as `95-Resources/14-Web Pages/085-github_cmark_gfm-spec.txt` (SHA-256 `7d8e5814befec287ac116786d81ff14e0adc9b13295b4494649e995408fd871c`) | Its 672 examples, run through `_06_markdown.py` (Commands and Results) |
| Python-Markdown 3.11.4 and pymdown-extensions 14.0.1 (installed source) | What the renderer reads otherwise; `arithmatex` and `superfences` patterns; checked by rendering |
| [github-slugger 2.0.0, test/fixtures.json](https://raw.githubusercontent.com/Flet/github-slugger/2.0.0/test/fixtures.json), filed as `95-Resources/14-Web Pages/085-github_flet_slugger-fixtures.json` (SHA-256 `26e59aec9fb3adee7a56445049ef2d537126b28581802903b529d2556778b248`) | Headings with the ids GitHub gave them |
| [html-pipeline 2.14.3, toc_filter.rb](https://raw.githubusercontent.com/gjtorikian/html-pipeline/v2.14.3/lib/html/pipeline/toc_filter.rb), filed as `95-Resources/14-Web Pages/085-github_html_pipeline-toc_filter.rb` (SHA-256 `5ce810ef8de1152c30aa0fa23618a13bbb5a3809664db0a604972c919f74bd01`) | The characters a heading id keeps |
| [cmarkgfm](https://github.com/theacodes/cmarkgfm) (installed package, GitHub's `cmark-gfm`) | Oracle |

## Limits and Handoffs

None.

## History

- 2026-10-25: SUP08 introduced the generator, header and folder pages, include charts, link rewriting and article merge; the new tester found 4 defects, all fixed; all modes passed with and without MkDocs; review: 8 findings fixed (Operations split at `[l, r)`, links to untracked files, heading-id escapes and emphasis order, section titles kept, article images and assets, evidence figures, pipx venv detection, credentials, missing git, index order, shared row status).
- 2026-10-26: /finish: Zensical and MkDocs engines, self-hosted assets, per-source anchors, Complexity section, folder articles; Python-Markdown's heading pipeline and table cell rule ported (user decisions); tester updated (5 defects found and fixed); two reviews, 16 findings fixed; all modes passed on three engines and none.
- 2026-11-05: SUP22 retired the Compact-only reduction includes and untested-mini notes from the Dependencies section, which now points to `10-grab.py`; default-PATH quick and full passed.
- 2026-11-10: SUP25: `06-site_tester` retries a strict build lost to a network failure up to four times, then reports SKIP; quick (62) and full (63) passed on g++ and g++-14.
- 2026-12-15: SUP39 (topics with a Tier column): folder pages, the nav and the facts line group by topic, the tables carry the Tier column, and the home page lists every topic; `06-site_tester.py` quick passed but for `test_heading_pipeline_python_markdown` and `test_emphasis_python_markdown`, which fail at HEAD too on Python-Markdown 3.11.4 (follow-up on SUP08).
- 2026-12-24: SUP08 follow-ups: Python-Markdown's ported rules replaced by `_06_markdown.py`, which reads a document as GitHub does and rewrites it for the renderer, so that every copied document shows the same and every Markdown form of the old limits is read; ids written on the headings, repeats `-1` as on GitHub; chart nodes linked; MathJax script error, pip launchers, SSH aliases and SSH-only hosts fixed; Ctrl+C ends `serve` without a traceback; two reviews, 43 findings, among them wrong text on 8 pages and a crash, all fixed.
- 2026-12-24: `/finish`: the full audit's 17 findings fixed, none of which showed in a document of the repository: entities without `;` in URLs, text after a raw element's end, nested tags of one name, box lines and titles, `<pre>` inside another tag, markup in titles and attributes, dotless hosts and e-mail endings, block tags GitHub knows, tabs after two markers, quadratic time on long labels and headings, links with a query or to the repository root; and an item whose first line is empty before a line of blanks, found by the extended random tests. The review of these fixes found 8 more, in no document either: addresses after an open `[` or inside `_…_`, cubic time on trimmed addresses, text after a block's end inside a link, an unclosed `(` in a URL, and rarer forms of labels, addresses, tables and items; the review of those, 6 more of the same kinds. All fixed. Quick (67), full (68) and stress passed on three engines, quick on the system MkDocs alone; 13 more seeds of the random tests found nothing on the final code.
- 2026-12-24: SUP51: the Overview on the header pages, the sunset theme, the `10-grab.py` command, search words, line numbers of the source, and the column What It Does; in raw HTML, a link to a page names its `.html` file, and the tester follows the links of the tables too; quick and full passed. With Zensical, code in the tables no longer breaks inside a name, every table fits its page, and the text of the top bar is white.
