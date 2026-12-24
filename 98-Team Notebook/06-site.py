#!/usr/bin/env python3
# Third-party: MATHJAX follows the documentation of Material for MkDocs (MIT); see THIRD-PARTY.md.
"""Documentation site for Zensical or MkDocs Material, generated from the canonical sources: one page per existing 01-08 header
or module from its inventory row, evidence document and include graph, one overview with an include chart and one
notes page per folder, and the hand-written articles in Articles/<NN-Folder>/<NN-stem>.md."""

from __future__ import annotations

import argparse
import importlib.util
import json
import posixpath
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote, unquote

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SITE = HERE / "site"  # generated and git-ignored: mkdocs.yml, docs/, html/
ARTICLES = "98-Team Notebook/Articles"
BRANCH = "master"
WHOLE = ("01-Core/01-template.hpp", "01-Core/02-debug.hpp")  # macro headers, copied whole: grab leaves out their names
OVERVIEW = "Overview"  # leads the page of a converted header, in place of the lists of operations and complexity
SECTIONS = ("Contracts", "Limits and Handoffs", "Sources")  # copied from the evidence document, titles kept
LINK = re.compile(r"\[([^\]]+)\]\((<[^>]+>|[^\s)]+)\)")
MATHJAX = """window.MathJax = {
  tex: {inlineMath: [["\\\\(", "\\\\)"]], displayMath: [["\\\\[", "\\\\]"]], processEscapes: true, processEnvironments: true},
  options: {ignoreHtmlClass: ".*|", processHtmlClass: "arithmatex"}
};
"""
CONFIG = """site_name: CompProg Library
{repo}edit_uri: ""
docs_dir: docs
site_dir: html
use_directory_urls: false
validation:
  anchors: warn
theme:
  name: material
  features: [navigation.indexes, navigation.top, search.highlight, search.suggest, content.code.copy]
  palette:
    - scheme: default
      primary: custom
      accent: custom
      toggle: {{icon: material/brightness-4, name: Dark mode}}
    - scheme: slate
      primary: custom
      accent: custom
      toggle: {{icon: material/brightness-7, name: Light mode}}
plugins: [search, offline, privacy]  # privacy: fonts and scripts self-hosted under assets/external
markdown_extensions:
  - admonition
  - attr_list
  - sane_lists
  - tables
  - pymdownx.details
  - pymdownx.highlight
  - pymdownx.arithmatex: {{generic: true}}
  - pymdownx.superfences:
      custom_fences:
        - name: mermaid
          class: mermaid
          format: !!python/name:pymdownx.superfences.fence_code_format
  - toc: {{permalink: true}}
extra_javascript: [javascripts/mathjax.js, "https://unpkg.com/mathjax@3/es5/tex-svg-full.js"]  # SVG: no font files to self-host
extra_css: [stylesheets/theme.css, stylesheets/overview.css]
nav:
{nav}
"""
THEME = """/* The sunset colours of the site; the Overview tables take theirs from overview.css. */
:root { --md-primary-fg-color: #7a2048; --md-primary-fg-color--light: #a8325a; --md-primary-fg-color--dark: #54264f; --md-accent-fg-color: #c4501f; }
[data-md-color-scheme="default"] { --md-typeset-a-color: #a8325a; }
[data-md-color-scheme="slate"] { --md-typeset-a-color: #ff9d7a; --md-accent-fg-color: #ffb27d; }
.md-header, .md-tabs { background: linear-gradient(to right, #54264f, #a8325a 60%, #c4501f); }
.md-header, .md-header__title, .md-header .md-search__button { color: #fff; }  /* Zensical's own is dark in the light theme */
.md-header .md-search__button, .md-header .md-search__button::after { background-color: rgba(0, 0, 0, .25); }
.md-header .md-search__button::before { background-color: #fff; }  /* the search icon */
.md-grid { max-width: 72rem; }  /* an example line of 100 characters and the widest function table fit */
.md-typeset .overview code, .md-typeset .overview td.time { white-space: normal; }
@media (min-width: 720px) { .md-typeset .overview code { word-break: normal; overflow-wrap: normal; } }  /* breaks at spaces, never inside a name */
"""


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


DEPS = load("site_dependencies", HERE / "05-dependencies.py")
MD = load("site_markdown", HERE / "_06_markdown.py")
SEARCH = load("site_search", ROOT / "09-Contest Testing/_11_search.py")
PLAN = load("site_plan", ROOT / "00-Guidelines/13-Plan/plan.py")


class SiteError(ValueError):
    pass


Fragment = tuple[str, str | None, int | None]  # Markdown, repository file its links are relative to, its first line there


def literal(text: str) -> str:
    """`text` as one inline code span, its delimiters longer than any backtick run inside."""
    ticks = "`" * (1 + max(map(len, re.findall("`+", text)), default=0))
    return f"{ticks} {text} {ticks}" if len(ticks) > 1 else f"`{text}`"


def sections(markdown: str) -> dict[str, tuple[int, str]]:
    """Level-2 section title -> (line index of its heading, the heading line through its body, trailing blank lines
    dropped), as written."""
    lines, out, title = markdown.split("\n"), {}, None
    heads = {n for n, _ in MD.outline(markdown)[0]}
    for i, line in enumerate(lines):
        if i in heads and line.startswith("## "):
            title = line[3:].strip()
            out[title] = [i, i + 1]
        elif title:
            out[title][1] = i + 1
    return {t: (a, "\n".join(lines[a:b]).rstrip("\n")) for t, (a, b) in out.items()}


def trimmed(text: str, title: bool) -> tuple[str, int]:
    """Copied document text without leading blank lines (and its `# ` title when `title`), with the number of lines
    removed in front."""
    m = re.match(r"\n*(?:# .*(?:\n\n*|$))?" if title else r"\n*", text)
    return text[m.end():].rstrip("\n"), text[:m.end()].count("\n")


def summary(overview: str) -> str:
    """The first sentence of an Overview, its links reduced to their labels."""
    text = LINK.sub(r"\1", " ".join(next((p for p in overview.split("\n\n")[1:] if p.strip()), "").split()))
    return re.split(r"(?<=[.!?])\s+(?=[A-Z`])", text)[0]


def complexity(code: str) -> list[tuple[str, str]]:
    """(declaration, comment) for each `// T:` or `// S:` complexity line (03-cpp.md) of a header; the declaration is
    the code after it up to the first `{` or `;` outside parentheses."""
    lines, out = code.split("\n"), []
    for i, line in enumerate(lines):
        if m := re.match(r"\s*// ([TS]: .*\S)", line):
            text, depth, decl = " ".join(l.strip() for l in lines[i + 1:i + 12] if not l.strip().startswith("//")), 0, ""
            for c in text:
                if not depth and c in "{;":
                    break
                depth += (c == "(") - (c == ")")
                decl += c
            out.append((" ".join(decl.split()).rstrip(" :="), m[1]))
    return out


def items(operations: str) -> list[str]:
    """An Operations cell split at its top-level `;`, outside brackets (a half-open `[l, r)` opens and closes one)."""
    out, depth, start = [], 0, 0
    for i, c in enumerate(operations + ";"):
        depth += (c in "([") - (c in ")]")
        if c == ";" and not depth:
            out.append(operations[start:i].strip()); start = i + 1
    return [x for x in out if x]


def page_name(target: str) -> str:
    """`02-Data Structures/001-dsu.hpp` -> `001-dsu`, `08-Python/001-io.py` -> `001-io` (the evidence document stem)."""
    return Path(target).stem


def folder_slug(folder: str) -> str:
    return folder.lower().replace(" ", "-")


def git(root: Path, *args: str) -> str | None:
    """Output of a git command in `root`, or None when git or the checkout is missing."""
    try:
        run = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    except OSError:
        return None
    return run.stdout if run.returncode == 0 else None


def ssh_host(name: str) -> str:
    """The web host of an SSH remote's host: an alias (a name without a dot) is looked up in the user's SSH configuration,
    and `ssh.github.com` or `altssh.gitlab.com`, which serve SSH alone, stand for the site after their first label."""
    try:
        run = "." not in name and subprocess.run(["ssh", "-G", "--", name], capture_output=True, text=True)
    except OSError:
        run = None
    found = run and re.search(r"^hostname (\S+)$", run.stdout, re.M)
    return re.sub(r"^(?:alt)?ssh\.(?=[^.]+\.)", "", found[1] if found else name)


def repository(root: Path) -> str | None:
    """https URL of the `origin` remote without credentials, or None (links to files without a page then keep only
    their text)."""
    url = (git(root, "config", "--get", "remote.origin.url") or "").strip()
    url = re.sub(r"^(?:(?:[^@/:]+@)?([^@/:]+):(?!//)|ssh://(?:[^@/]+@)?([^:/]+)(?::\d+)?/)",
                 lambda m: f"https://{ssh_host(m[1] or m[2])}/", url)
    url = re.sub(r"^https://[^/@]+@", "https://", url).rstrip("/").removesuffix(".git")
    return url if url.startswith("https://") else None


def changed(root: Path) -> dict[str, str]:
    """Repository path -> date of the last commit that touched it (empty outside a git checkout)."""
    out = {}
    for entry in (git(root, "log", "--format=%x00%cs", "--name-only", "--", "0[1-8]-*") or "").split("\0")[1:]:
        date, *paths = entry.strip("\n").split("\n")
        for p in paths:
            if p:
                out.setdefault(p, date)
    return out


def tracked(root: Path) -> set[str] | None:
    """Tracked files and their directories, or None outside a git checkout (then every existing path counts)."""
    files = git(root, "ls-files", "-z")
    if files is None:
        return None
    paths = set(files.split("\0")) - {""}
    return paths | {p[:m.start()] for p in paths for m in re.finditer("/", p)}


class Site:
    def __init__(self, root: Path = ROOT, repo: str | None = None):
        self.root, self.repo, self.graph = root, repo, DEPS.headers(root)
        self.rows, self.topics = PLAN.inventories(root), PLAN.inventories(root, topics=True)
        self.folders = list(dict.fromkeys(t.split("/")[0] for t in self.rows))
        self.pages = {t: f"{folder_slug(t.split('/')[0])}/{page_name(t)}.md" for t in self.rows if (root / t).is_file()}
        self.targets = {**self.pages, **{f"{t.split('/')[0]}/Docs/{page_name(t)}.md": p for t, p in self.pages.items()},
                        **{f"{ARTICLES}/{t.split('/')[0]}/{page_name(t)}.md": p for t, p in self.pages.items()}}
        for f in self.folders:
            self.targets.update({f: f"{folder_slug(f)}/index.md", f"{f}/00-index.md": f"{folder_slug(f)}/index.md",
                                 f"{ARTICLES}/{f}/00-index.md": f"{folder_slug(f)}/index.md"})
            if (root / f / "Docs/00-notes.md").is_file():
                self.targets[f"{f}/Docs/00-notes.md"] = f"{folder_slug(f)}/notes.md"
        articles = self.root / ARTICLES
        self.assets = {a.relative_to(root).as_posix(): f"{folder_slug(a.relative_to(articles).parts[0])}/"
                       + "/".join(a.relative_to(articles).parts[1:]) for a in articles.rglob("*")
                       if a.is_file() and a.suffix != ".md" and a.relative_to(articles).parts[0] in self.folders}
        self.targets.update(self.assets)
        self.tracked, self.anchors = tracked(root), {}
        self.ids: dict[str, dict[str, dict[str, str]]] = {}  # page -> copied document -> its own id -> page id

    def known(self, path: str) -> bool:
        """Whether a repository path is in the checkout a clone gets (tracked; any existing path outside git)."""
        return not path or not path.startswith(("..", "/")) and (  # "": the root
            path in self.tracked if self.tracked is not None else (self.root / path).exists())

    def status(self, target: str) -> str:
        return PLAN.row_status(self.rows[target][0])

    def href(self, target: str, page: str, anchor: str = "", image: bool = False, query: str = "") -> str | None:
        """Link from `page` to a repository path: its site page or asset when it has one with that anchor, else
        GitHub (the raw file for an image, else with the link's `query`)."""
        site = self.targets.get(target)
        own = self.ids.get(site, {}).get(target)  # a document copied onto the page: its ids map to the page's
        ids = own if own is not None else {a: a for a in self.anchors.get(site, ())}
        local = ids.get(anchor, ids.get(MD.tidy(anchor))) if anchor else ""
        if site and local is not None:
            return posixpath.relpath(site, posixpath.dirname(page)) + (f"#{local}" if local else "")
        if self.repo and self.known(target):
            kind = "tree" if (self.root / target).is_dir() else "blob"
            return f"{self.repo}/{kind}/{BRANCH}/{quote(target)}".rstrip("/") + ("?raw=true" if image else query and f"?{query}") + (
                f"#{anchor}" if anchor else "")
        return None

    def link(self, label: str, target: str, page: str) -> str:
        url = self.href(target, page)
        return f"[{label}]({url})" if url else label

    def relink(self, text: str, source: str | None, page: str, ids: dict[int, str] | None = None) -> str:
        """Markdown for `page` as `MD.rewrite` writes it, its headings with `ids` (line -> id), its local links, written
        relative to repository file `source`, replaced; generated text (no `source`) keeps its links."""
        def moved(url: str, image: bool) -> str | None:
            if not source or re.match(r"[a-zA-Z][\w+.-]*:|//", url):
                return url
            path, _, anchor = url.partition("#")
            path, _, query = path.partition("?")
            path, anchor = unquote(path), unquote(anchor)
            target = posixpath.normpath(posixpath.join("/" + posixpath.dirname(source), path))[1:] if path else source
            return self.href(target, page, anchor, image, query)

        def tag(url: str, image: bool) -> str | None:  # the engines turn `.md` into a page's address in Markdown links only
            new = moved(url, image)
            return new if not new or re.match(r"[a-zA-Z][\w+.-]*:|//", new) else re.sub(r"\.md(?=#|$)", ".html", new)
        return MD.rewrite(text, MD.heading_ids(text) if ids is None else ids, self.definitions(source), moved, tag)

    def definitions(self, source: str | None) -> dict[str, tuple[str, str]]:
        """The link definitions of a repository document, which a section copied from it may use."""
        file = self.root / source if source else None
        return MD.outline(file.read_text(encoding="utf-8"))[1] if file and file.is_file() else {}

    def evidence(self, target: str) -> dict[str, tuple[int, str]]:
        """The sections of a header's document, empty without one."""
        path = self.root / target.split("/")[0] / "Docs" / f"{page_name(target)}.md"
        return sections(path.read_text(encoding="utf-8")) if path.is_file() else {}

    def table(self, folder: str, targets: list[str]) -> list[str]:
        """Inventory rows as written in `00-index.md`, the file cell made a link, with a column for the first sentence of each
        Overview once a row has one; relinked with the other copied text."""
        second = "Basic" if folder == "01-Core" else "Tier"
        what = {t: summary(self.evidence(t)[OVERVIEW][1]).replace("|", "\\|") for t in targets if t in self.pages and OVERVIEW in self.evidence(t)}
        head = [f"| {'Module' if targets[0].endswith('.py') else 'Header'} |{' What It Does |' if what else ''} {second} | Operations | Status |",
                "|---|---|---|---|" + ("---|" if what else "")]
        return head + ["| " + " | ".join([f"[`{t.split('/')[1]}`](<{t.split('/')[1]}>)", *([what.get(t, "")] if what else []), *self.rows[t][0]]) + " |"
                       for t in targets]

    def document(self, path: str, title: bool) -> list[Fragment]:
        """A copied article or notes document (without its `# ` title when `title`), as one fragment if it exists."""
        if not (self.root / path).is_file():
            return []
        text, offset = trimmed((self.root / path).read_text(encoding="utf-8"), title)
        return [(text, path, offset)] if text else []

    def overview(self, folder: str) -> list[Fragment]:
        index = (self.root / folder / "00-index.md").read_text(encoding="utf-8")
        scope = next((l for l in index.split("\n") if l.startswith("Scope:")), "")
        out = [(f"# {folder.replace('-', ' ', 1)}", None, None), (scope, f"{folder}/00-index.md", None)]
        if f"{folder}/Docs/00-notes.md" in self.targets:
            out.append(("[Folder notes](notes.md): contracts and ownership rules shared by the folder's headers.", None, None))
        out += self.document(f"{ARTICLES}/{folder}/00-index.md", True)
        if any(h.startswith(folder + "/") for h in self.graph):
            links = {t: posixpath.relpath(p, folder_slug(folder)).removesuffix("md") + "html"  # built pages, as Mermaid needs
                     for t, p in self.pages.items()}
            chart = DEPS.chart(self.graph, folder, links)
            out.append(("## Include Chart\n\n" + (f"Arrows point from a header to the headers it includes; the template "
                        f"is left out, and a header opens its page.\n\n```mermaid\n{chart}\n```" if "-->" in chart else
                        "Every header of this folder includes only the template."), None, None))
        topics = {}
        for t, topic in self.topics.items():
            if topic and t.startswith(folder + "/"):  # a row outside a topic is the validator's error
                topics.setdefault(topic, []).append(t)
        lines = index.split("\n")
        for topic, targets in topics.items():  # the topic heading's line, so its id maps like a copied document's
            out.append(("\n".join([f"## {topic}", ""] + self.table(folder, targets)), f"{folder}/00-index.md",
                        lines.index(f"## {topic}")))
        return out

    def header(self, target: str, dates: dict[str, str]) -> list[Fragment]:
        folder, file = target.split("/")
        page, name, (cells, tier) = self.pages[target], page_name(target), self.rows[target]
        evidence = f"{folder}/Docs/{name}.md"
        code = (self.root / target).read_text(encoding="utf-8").rstrip("\n")
        lines = DEPS.lines(self.root, target)
        facts = [self.link(folder.replace("-", " ", 1), folder, page), *filter(None, [self.topics[target]]), tier] + (
            [f"Basic: {cells[0]}"] if folder == "01-Core" else []) + [self.status(target), f"{lines} lines"] + (
            [f"last commit {dates[target]}"] if target in dates else [])
        github = [f"[{label}]({self.repo}/blob/{BRANCH}/{quote(p)})" for label, p in (("source", target), ("evidence", evidence))
                  if self.repo and self.known(p)]
        out = [(f"# {file}", None, None), (" · ".join(facts + github), None, None)]
        found = self.evidence(target)
        if file.endswith(".hpp"):
            out.append((f'```cpp\n#include "{target}"\n```', None, None))
            if target not in WHOLE and (names := SEARCH.names(cells[-2])):
                out.append((f"Copy a name with everything it needs:\n\n```bash\npython3 '09-Contest Testing/10-grab.py' {names[0]}\n```", None, None))
        if OVERVIEW in found:
            out.append((found[OVERVIEW][1], evidence, found[OVERVIEW][0]))
        out += self.document(f"{ARTICLES}/{folder}/{name}.md", True)
        if OVERVIEW not in found:
            operations = items(cells[-2].replace("\\|", "|"))  # a table's cell escapes its pipes
            out.append(("## Operations\n\n" + "\n".join(f"- {i}" for i in operations), f"{folder}/00-index.md", None))
            if bounds := complexity(code) if file.endswith(".hpp") else []:
                out.append(("## Complexity\n\n" + "\n".join(f"- {literal(d)}: {literal(c)}" for d, c in bounds), None, None))
        for title in SECTIONS:
            if title == "Limits and Handoffs" and target in self.graph:
                out.append((self.dependencies(target, page), None, None))
            if title in found and found[title][1] != f"## {title}":
                out.append((found[title][1], evidence, found[title][0]))
        tests = [t for t in PLAN.tests_for(self.root, target) if self.known(t)]
        if tests:
            out.append(("## Tests\n\n" + "\n".join(f"- {self.link(f'`{t}`', t, page)}" for t in tests), None, None))
        if found and (words := " ".join(SEARCH.aliases((self.root / evidence).read_text(encoding="utf-8")).split())):
            out.append((f"## Aliases\n\n{words}", None, None))  # so that the site's search finds the page by them
        fence = "`" * max([3] + [len(r) + 1 for r in re.findall(r"`{3,}", code)])
        body = "\n".join(f"    {l}" if l.strip() else "" for l in
                         [fence + ("cpp" if file.endswith(".hpp") else "python") + ' linenums="1"', *code.split("\n"), fence])
        out.append((f'## Source\n\n??? abstract "{file}, {lines} lines"\n\n{body}', None, None))
        return out

    def dependencies(self, target: str, page: str) -> str:
        order = DEPS.closure(self.graph, target)
        lines = lambda h: DEPS.lines(self.root, h)
        name = lambda h: self.link(f"`{h}`", h, page) + (f" ({self.status(h)})" if h in self.rows else "")
        direct = self.graph[target]
        out = ["## Dependencies", "", "Includes: " + (", ".join(name(h) for h in direct) if direct else "nothing") + ".", "",
               f"Typing order (each file after the files it includes): {len(order)} files, "
               f"{sum(map(lines, order))} lines.", "", "| Lines | File |", "|---|---|"]
        out += [f"| {lines(h)} | {name(h)} |" for h in order]
        out += ["", f"Extract only the declarations a name reaches with {name('09-Contest Testing/10-grab.py')}."]
        users = [h for h, ds in self.graph.items() if target in ds and not re.search(r"/99[89]-", h)]
        out += ["", "Included by: " + (", ".join(name(h) for h in users) if users else "no header") + "."]
        return "\n".join(out)

    def home(self) -> list[Fragment]:
        rows = ["| Folder | Rows | Pages | Verified |", "|---|---|---|---|"]
        for f in self.folders:
            targets = [t for t in self.rows if t.startswith(f + "/")]
            rows.append(f"| [{f.replace('-', ' ', 1)}]({folder_slug(f)}/index.md) | {len(targets)} | "
                        f"{sum(t in self.pages for t in targets)} | {sum(self.status(t) == 'verified' for t in targets)} |")
        topics = {}  # each topic's rows by folder, linked to its section of the folder page
        for f in self.folders:
            parts = self.overview(f)
            ids = self.page_ids(parts)
            mine = [v for t, v in self.topics.items() if v and t.startswith(f + "/")]
            for topic in dict.fromkeys(mine):
                at = next(k for k, (text, src, _) in enumerate(parts)
                          if src == f"{f}/00-index.md" and text.startswith(f"## {topic}\n"))
                topics.setdefault(topic, []).append(
                    f"[{f.replace('-', ' ', 1)}]({folder_slug(f)}/index.md#{ids[at][0]}) {mine.count(topic)}")
        table = ["| Topic | Rows |", "|---|---|"] + [f"| {t} | {', '.join(v)} |" for t, v in sorted(topics.items())]
        return [("# CompProg Library", None, None),
                ("Generated from the library's inventories, evidence documents, include graph and sources by "
                 "`98-Team Notebook/06-site.py`. Each header page shows how to use the header and what each call "
                 "costs, its contracts, dependencies in typing order, tests, and source. Compile a header from the repository root with "
                 "`g++ -std=gnu++20 -I.`, or type its typing order from the top.", None, None), ("\n".join(rows), None, None),
                ("## Topics\n\nEach task's rows in every folder, whatever their tier.\n\n" + "\n".join(table), None, None)]

    def page_ids(self, parts: list[Fragment]) -> list[dict[int, str]]:
        """Per part of a page, line -> id of each heading, unique on the page."""
        heads = [(k, n, MD.slug(title, {**MD.outline(text)[1], **self.definitions(src)}))
                 for k, (text, src, _) in enumerate(parts) for n, title in MD.outline(text)[0]]
        out = [{} for _ in parts]
        for (k, n, _), i in zip(heads, MD.numbered([s for *_, s in heads])):
            out[k][n] = i
        return out

    def map_ids(self, page: str, parts: list[Fragment]) -> list[dict[int, str]]:
        """The `page_ids`; records them and, for each copied document, which page id each of its own ids became."""
        ids = self.page_ids(parts)
        self.anchors[page], self.ids[page] = {i for part in ids for i in part.values()}, {}
        for part, (_, src, offset) in zip(ids, parts):
            if offset is not None:
                own = MD.heading_ids((self.root / src).read_text(encoding="utf-8"))
                self.ids[page].setdefault(src, {}).update({own[offset + n]: i for n, i in part.items() if offset + n in own})
        return ids

    def files(self) -> dict[str, str]:
        """Site path (relative to the site directory) -> content of every generated text file; the article assets
        to copy are `self.assets`."""
        known = {f"{ARTICLES}/{t.split('/')[0]}/{page_name(t)}.md" for t in self.pages} | set(self.assets) | {
            f"{ARTICLES}/{f}/00-index.md" for f in self.folders}
        orphans = sorted(a for p in (self.root / ARTICLES).rglob("*") if p.is_file()
                         and (a := p.relative_to(self.root).as_posix()) not in known)
        if orphans:
            raise SiteError("Article or asset without an existing inventory header, module or folder: " + ", ".join(orphans))
        dates = changed(self.root)
        raw = {"index.md": self.home()}
        for f in self.folders:
            raw[f"{folder_slug(f)}/index.md"] = self.overview(f)
            if f"{f}/Docs/00-notes.md" in self.targets:
                raw[f"{folder_slug(f)}/notes.md"] = self.document(f"{f}/Docs/00-notes.md", False)
        raw.update({p: self.header(t, dates) for t, p in self.pages.items()})
        ids = {p: self.map_ids(p, parts) for p, parts in raw.items()}
        for t, p in self.pages.items():  # a document with no heading copied still owns its ids: none are here
            self.ids[p].setdefault(f"{t.split('/')[0]}/Docs/{page_name(t)}.md", {})
        for f in self.folders:
            self.ids[f"{folder_slug(f)}/index.md"].setdefault(f"{f}/00-index.md", {})
        out = {f"docs/{p}": "\n\n".join(self.relink(text, src, p, i) for (text, src, _), i in zip(parts, ids[p])) + "\n"
               for p, parts in raw.items()}
        nav = ['  - Home: index.md']
        for f in self.folders:
            nav += [f"  - {json.dumps(f.replace('-', ' ', 1))}:", f"    - {folder_slug(f)}/index.md"]
            if f"{f}/Docs/00-notes.md" in self.targets:
                nav.append(f"    - Notes: {folder_slug(f)}/notes.md")
            topics = {}
            for t, topic in self.topics.items():
                if topic and t in self.pages and t.startswith(f + "/"):
                    topics.setdefault(topic, []).append(f"{json.dumps(t.split('/')[1])}: {self.pages[t]}")
            for topic, items in topics.items():
                nav += [f"    - {json.dumps(topic)}:"] + [f"      - {i}" for i in items]
        repo = f"repo_url: {json.dumps(self.repo)}\n" if self.repo else ""
        out["mkdocs.yml"] = CONFIG.format(repo=repo, nav="\n".join(nav))
        out["docs/javascripts/mathjax.js"] = MATHJAX
        out["docs/stylesheets/theme.css"] = THEME
        out["docs/stylesheets/overview.css"] = (HERE / "07-overview.css").read_text(encoding="utf-8")
        return out


def generate(root: Path = ROOT, out: Path | None = None) -> int:
    out = out or SITE
    site = Site(root, repository(root))
    files = site.files()
    shutil.rmtree(out / "docs", ignore_errors=True)
    for name, text in files.items():
        (out / name).parent.mkdir(parents=True, exist_ok=True)
        (out / name).write_text(text, encoding="utf-8")
    for asset, name in site.assets.items():
        (out / "docs" / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / asset, out / "docs" / name)
    return sum(name.endswith(".md") for name in files)


ENGINES = {"zensical": {"zensical": "zensical"},  # executable -> {module its Python needs: package to install}
           "mkdocs": {"material": "mkdocs-material", "pymdownx": "pymdown-extensions"}}
INSTALL = ("install Zensical (pipx install zensical) or MkDocs Material with pymdown-extensions "
           "(pipx install mkdocs-material --include-deps)")


NO_COLOURS = ("NOTE: its Python lacks Pygments, so code has no colours and no line numbers (pip: Pygments; Arch: "
              "python-pygments; Ubuntu: python3-pygments)\n")


def interpreter(exe: str) -> list[str] | None:
    """The Python a script runs in, from its `#!` line or the `exec` line of pip's `#!/bin/sh` launcher (for a long path or one
    with spaces), or None when it names none."""
    head, second = (Path(exe).read_bytes()[:9000].decode(errors="replace") + "\n\n").split("\n")[:2]
    if second.startswith("'''exec' "):
        return shlex.split(second)[1:2]
    return head[2:].split() if head.startswith("#!") and "python" in head else None


def engine(name: str = "auto") -> tuple[str, str] | str:
    """(engine, executable) for the first usable engine of `name` (`auto`: Zensical, then MkDocs), or why none is:
    not found, or its Python lacks a module the site needs."""
    reasons = []
    for e in ENGINES if name == "auto" else [name]:
        if not (exe := shutil.which(e)):
            reasons.append(f"{e} not found")
            continue
        try:
            py = interpreter(exe)
            lacks = [pkg for mod, pkg in ENGINES[e].items()
                     if py and subprocess.run([*py, "-c", f"import {mod}"], capture_output=True).returncode]
        except OSError as err:
            reasons.append(f"{e} at {exe} cannot run its Python ({err.strerror})")
            continue
        if not lacks:
            return e, exe
        reasons.append(f"{e} at {exe} lacks {', '.join(lacks)} (install them for its Python)")
    return "; ".join(reasons) + f"; {INSTALL}"


def run(name: str, command: str, *args: str) -> int:
    found = engine(name)
    if isinstance(found, str):
        print(found, file=sys.stderr)
        return 1
    print(f"Using {found[0]} ({found[1]})", flush=True)
    if (py := interpreter(found[1])) and subprocess.run([*py, "-c", "import pygments"], capture_output=True).returncode:
        print(NO_COLOURS, end="", flush=True)
    # The privacy plugin caches downloads under the working directory.
    try:
        return subprocess.run([found[1], command, "-f", str(SITE / "mkdocs.yml"), *args], cwd=SITE).returncode
    except KeyboardInterrupt:  # Ctrl+C ends serve
        return 130


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("generate", help="write site/mkdocs.yml and site/docs/")
    for name, text in (("build", "generate, then build site/html/ strictly"), ("serve", "generate, then serve on 127.0.0.1")):
        cmd = sub.add_parser(name, help=f"{text} with Zensical, or MkDocs when Zensical is missing")
        cmd.add_argument("--engine", choices=["auto", *ENGINES], default="auto")
        if name == "serve":
            cmd.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    try:
        pages = generate()
    except SiteError as e:
        print(e, file=sys.stderr)
        return 1
    print(f"Generated {pages} pages in {SITE}", flush=True)
    if args.command == "build":
        return run(args.engine, "build", "--strict")
    if args.command == "serve":
        return run(args.engine, "serve", "--dev-addr", f"127.0.0.1:{args.port}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
