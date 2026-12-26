---
paths:
  - "98-Team Notebook/**"
---

# Team Notebook

These rules hold for `98-Team Notebook`. It makes the printed notebook that a team takes to a contest, and the documentation site. Both are built from the library's own files.

## Contents

- **What the Folder Owns:** `98-Team Notebook` owns a curated manifest, the generator and selector, and separate contest notes.
- **Canonical Code:** algorithm code stays canonical in `01`–`08`. Listings include those paths, never diverging copies.
- **Selectable Files:** full types, minis, Lite forms, and Python are all selectable. Debug Lite (`01-Core/02-debug_lite.hpp`) is selectable like any header.
- **Lite Forms:** where an operation has a Lite form (`03-cpp.md`, Lite Forms), the notebook lists the form in place of the declarations it copies. A declaration that another listed operation uses stays, and the header's other operations are listed as before. This holds unless the selection names the header (user decision 2026-12-20).
- **Printing Hooks:** the `debugView` hooks and `<<` print marked optional (`03-cpp.md`, Printing). They are printed by default, and a builder switch leaves them out (user decisions 2026-12-12, 2026-12-20).
- **Labels and Blank Lines:** group labels (`03-cpp.md`, Comments, Labels) print, since they guide a reader on paper too. At most one blank line prints in a row (user decision 2026-12-23).
- **Left Out by Default:** default discovery excludes topic-local `97-Legacy` excerpts, generated expanded solutions, and `OLD` (`02-structure.md`, Archive).
- **Status:** a selection does not mean an algorithm is verified. Show inventory status where practical.
- **Contest Notes:** they may cover strategy, debugging, complexity estimates, mathematical identities, and implementation pitfalls. They keep references apart from unverified folklore.
- **Other Notebooks:** other team notebooks are researched, minus the exclusions in `09-sources.md`.

## Design

- **Typesetting:** the notebook stays LaTeX, built with LuaLaTeX for its fonts: JetBrains Mono for code, Inter for text.
- **Look:** its design uses restrained cyan accents on sections and navigation, thin rules, a clear hierarchy, compact well-aligned columns, and a minimalist technical look. It has a monochrome print mode. It has no decorative background or dark fill that harms printing or reading.

## Building

- **Browser UI:** a small local browser UI offers algorithm checkboxes, and controls for order, page budget, paper size, columns, and font sizes. Ticking a header also ticks its include dependencies, and each printed section names the includes it needs.
- **Saved Configuration:** the UI saves a reproducible manifest and configuration. The command line can generate and build too.
- **Local Server:** a local server binds to loopback only and treats selection paths as project-relative canonical files. A submitted configuration can neither traverse paths nor run arbitrary commands.
- **Missing Tools:** missing fonts and build prerequisites are reported clearly.
- **Page Budget:** page budget and fonts are adjustable. A build reports the actual page count and any overrun. It never silently drops selected material or shrinks below the chosen settings.
- **Generated Files:** generated TeX and PDF files stay separate and git-ignored.

## Site

- **Source:** the documentation site is generated, like the notebook, from the canonical sources, inventories, and evidence documents into the git-ignored `site/`. Nothing generated is checked in.
- **Pages:** each existing header or module gets one page. Each folder gets an overview, with an include chart for `01`–`07` and a notes page where `Docs/00-notes.md` exists.
- **Articles:** a hand-written article is `Articles/<NN-Folder>/<NN-stem>.md`, named like the header's evidence document, or `Articles/<NN-Folder>/00-index.md` for the folder. Its images stand beside it. It holds explanation, arguments, examples, pitfalls, and practice lists.
- **Overview:** the Overview of the header's document (`02-structure.md`) opens the page and takes the place of its lists of operations and bounds. The article does not repeat it (user decision 2026-12-23).
- **Facts from Their Owners:** contracts, operations, complexity, and status stay in their owning documents and reach the page through the generator.
- **Colours:** the site takes the sunset colours of the Overview tables (`07-overview.css`). The printed notebook keeps its cyan (user decision 2026-12-23).
- **Links:** a local link becomes a site link when its target and anchor are on the site, otherwise a repository link.
- **Engines:** one generated `mkdocs.yml` serves Zensical and MkDocs Material (user decisions 2026-10-25). `build` prefers Zensical and falls back to MkDocs. The strict build of `build`, anchor validation included, must pass on each installed engine.
- **Offline:** fonts and scripts are self-hosted, so the built site works offline.
