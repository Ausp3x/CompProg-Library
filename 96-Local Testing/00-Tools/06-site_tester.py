#!/usr/bin/env python3
"""Checks for 98-Team Notebook/06-site.py, the documentation-site generator for Zensical and MkDocs Material, and its
Markdown module _06_markdown.py.

quick: every unit and fixture test (pure helpers, git helpers on throw-away repositories, Site pages and targets, href,
link, relink, per-source heading ids, folder overviews and folder articles, header pages with Complexity, dependencies,
home page, files/nav/YAML, orphan articles, generate, engine() on fake engines, CLI with the engine call patched out),
5 seeded random fixture trees, Renderer (the fixed forms, 1500 random inline texts and 500 random block documents; 8000 and
3000 in full, 100 and 40 per --rounds in stress), the strict fixture builds (one per engine executable: valid site, broken
anchor and missing page fail, privacy plugin leaves no CDN URL when online), an offline look at a built page in Chromium,
and every repository oracle on the generated pages of the real tree (inventory page set, evidence sections, Complexity
bullets, link and anchor resolution, per-source anchored links, Markdown rules, typing orders and line counts, includes and
includers, last-commit dates, heading ids, every copied document as GitHub shows it, chart links) without the repository
build.
full: quick plus 20 random trees and the strict build of the repository site with its built heading ids, per engine.
stress: full plus --rounds random trees (default 200; random include DAGs, tiers, notes, articles, folder articles,
complexity lines, evidence documents with random unicode, repeated and page-colliding headings, code spans, fences of
both kinds and links of every kind), three of them also built strictly with every engine.
Engines: every distinct executable (by real path) named `zensical` or `mkdocs` in any PATH directory, not only the
first on PATH, plus those named in CP_SITE_ENGINES (paths separated by os.pathsep); each builds the fixtures and, in
full mode, the repository site. An absent engine SKIPs its builds. Engine-choice tests use fake executables and fake
packages, created once per run; they never start an engine or a server.
Oracles: hand-computed fixture pages, rewritten texts and engine messages; GitHub's own parser (cmarkgfm, in an engine's
`#!` Python or this one) for what a document shows, against the rewritten document in Python-Markdown (the `#!` Python of an
engine, else this one, when it imports markdown, pymdownx and yaml), and for the text of its headings; Python-Markdown for
formulas, boxes and the ids of every page; built HTML; an independent reader of headings, ids, fences and code spans;
per-source anchors located by finding the words of each copied document's lines on its page; an independent link resolver
over the generated files; a regex inventory parse; an os.walk include scanner; an independent complexity-line parser; byte
newline counts; `git log -1` per file. Modes/seeds also come from CP_TEST_MODE/CP_TEST_SEED. Without cmarkgfm, or
Python-Markdown and yaml, the tests that need them SKIP. No test writes into the repository: generation goes to temporary
directories, CLI tests use a module copy whose ROOT is a fixture. Failing tests print the seed, mode and retained fixture
directory. Tests whose docstrings start with "Regression (SUP08)" reproduce fixed defects of 06-site.py.

The feature-to-test map is in 98-Team Notebook/Docs/00-site.md.
"""
from __future__ import annotations

import argparse
import contextlib
import functools
import html
import importlib.util
import io
import itertools
import json
import os
import posixpath
import random
import re
import shutil
import socket
import string
import subprocess
import sys
import tempfile
import time
import unicodedata
import unittest
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap

_00_memory_cap.ensure()

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "98-Team Notebook" / "06-site.py"
SCRIPTS = ("98-Team Notebook/06-site.py", "98-Team Notebook/_06_markdown.py", "98-Team Notebook/05-dependencies.py",
           "98-Team Notebook/07-overview.css", "00-Guidelines/13-Plan/plan.py", "09-Contest Testing/_11_search.py")
ARTICLES = "98-Team Notebook/Articles"
REPO = "https://github.com/u/r"
GRAB = "09-Contest Testing/10-grab.py"
MODE, SEED, ROUNDS = "full", 42, 200
FULL_ONLY = {"test_repo_strict_build_and_ids"}
LINK = re.compile(r"\[([^\]]+)\]\((<[^>]+>|[^\s)]+)\)")
LABELED = re.compile(r"""!?\[((?:[^\[\]`]|`[^`]*`)*)\]\(\s*(?:<[^>\n]*>|(?:[^\s()]|\([^\s()]*\))*)(?:\s+(?:"[^"]*"|'[^']*'))?\s*\)""")
TIERS = ["Basic", "Advanced", "Esoteric"]
TOPICS = ["Basic", "Trees", "Guide", "Half-Planes, and Hulls"]  # topic names, some an article's section names too


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SITE = load(TOOL, "site_under_test")
DEPS = SITE.DEPS
MD = SITE.MD
EXTENSIONS = ["admonition", "attr_list", "sane_lists", "tables", "pymdownx.details", "pymdownx.highlight",
              "pymdownx.arithmatex", "pymdownx.superfences", "toc"]  # those of the site's configuration


def write(root: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_bytes(text.encode("utf-8"))


def count_lines(path: Path) -> int:
    data = path.read_bytes()
    return data.count(b"\n") + (bool(data) and not data.endswith(b"\n"))


def readable(text: str) -> str:
    """A generated page in the marks its sources use: without the ids written on its headings, the entities as characters
    and the emphasis tags as `*`, `**` and `~~`."""
    text = re.sub(r"(?m)^(.*#.*) \{#[^ }]+\}$", r"\1", text)
    text = re.sub(r"</?(em|strong|del|code)>", lambda m: {"em": "*", "strong": "**", "del": "~~", "code": "`"}[m[1]], text)
    return re.sub(r"&#(\d+);", lambda m: chr(int(m[1])), text)


@functools.lru_cache(maxsize=2048)
def words(text: str) -> tuple[str, ...]:
    """Per line of a document or page, its letters and digits, each link as its label: what copying must keep whatever
    the markup is written with (a heading without any: its line). A line that defines a link is empty, and `<details>` counts on
    the line of its `<summary>`, where the page writes it."""
    text = re.sub(r"<details>\n(?=<summary>)", "\n<details>", re.sub(r"<a\b[^>]*>", "<a>", text))
    text = re.sub(r"<input [^>]*checked>", "x", re.sub(r"<br>|<input [^>]*disabled>|<b></b>", "", readable(text)))
    while (new := LABELED.sub(r"\1", text)) != text:
        text = new
    lines = ["" if not f and re.match(r" {0,3}\[[^\]]+\]:\s*\S+", l) else l for l, f in zip(text.split("\n"), in_fence(text))]
    return tuple("".join(c for c in html.unescape(l) if c.isalnum()) or "".join(l.split()) * l.startswith("#") for l in lines)


def fence_run(line: str) -> tuple[str, int, str]:
    s = line.lstrip(" \t>")
    c = s[:1]
    n = len(s) - len(s.lstrip(c)) if c in ("`", "~") else 0
    return c, n, s[n:]


def in_fence(md: str) -> list[bool]:
    """Per line, whether it belongs to a fenced block by CommonMark's rules: a run of 3 or more backticks (no other
    backtick on the line) or tildes opens it, a bare run of as many or more of them, or the end, closes it."""
    out, fence = [], None
    for line in md.split("\n"):
        c, n, rest = fence_run(line)
        out.append(bool(fence) or n >= 3 and not (c == "`" and "`" in rest))
        if fence:
            fence = None if c == fence[0] and n >= fence[1] and not rest.strip() else fence
        elif out[-1]:
            fence = (c, n)
    return out


def outside(md: str):
    """Lines outside fenced blocks (fence lines excluded)."""
    return [line for line, f in zip(md.split("\n"), in_fence(md)) if not f]


def code_pass(text: str) -> list[tuple[int, int, str]]:
    """(start, end, text) of each code span by CommonMark's rules: a run of backticks, none of them escaped, up to the next
    run of the same length; a run without one is literal."""
    out, i = [], 0
    while i < len(text):
        if text[i] != "`":
            i += 1 + (text[i] == "\\")
            continue
        n = len(text[i:]) - len(text[i:].lstrip("`"))
        end = next((m.end() for m in re.finditer("`+", text[i + n:]) if len(m[0]) == n), None)
        if end:
            body = text[i + n:i + end]
            out.append((i, i + n + end, body[1:-1] if body[0] == body[-1] == " " and body.strip() else body))
        i += n + (end or 0)
    return out


def tag_end(text: str, i: int) -> int:
    """The end of the CommonMark tag, comment or angle-bracket link that starts at `text[i]`, or 0 when none does."""
    if text.startswith("<!--", i):
        return text.find("-->", i) + 3 if "-->" in text[i:] else 0
    if m := re.compile(r"<(?:[A-Za-z][A-Za-z0-9.+-]+:[^\s<>]*|[^\s<>@]+@[^\s<>]+|/[A-Za-z][A-Za-z0-9-]*\s*)>").match(text, i):
        return m.end()
    if not (m := re.compile(r"<[A-Za-z][A-Za-z0-9-]*").match(text, i)):
        return 0
    i = m.end()
    while m := re.compile(r"\s+[A-Za-z_:][\w.:-]*").match(text, i):  # the attributes, one by one
        i = m.end()
        if v := re.compile(r"\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s\"'=<>`]+)").match(text, i):
            i = v.end()
    m = re.compile(r"\s*/?>").match(text, i)
    return m.end() if m else 0


def heading_id(text: str) -> str:
    """The heading's text (code spans and backslash-escaped characters literal; elsewhere links, images and tags dropped,
    entities decoded) as GitHub forms its id, no `_` beside a hyphen or an end."""
    lit, plain, last = [], [], 0  # literal pieces become numbered private-use tokens while the markup is processed
    for a, b, literal in code_pass(text) + [(len(text), len(text), None)]:
        i = last
        while i < a:
            if text[i] == "\\" and i + 1 < a and text[i + 1] in string.punctuation:
                lit.append(text[i + 1]); plain.append(chr(0x100000 + len(lit) - 1)); i += 2
            else:
                plain.append(text[i]); i += 1
        if literal is not None:
            lit.append(literal); plain.append(chr(0x100000 + len(lit) - 1))
        last = b
    text, out, i = LINK.sub(r"\1", re.sub(r"!\[[^\]]*\]\([^)]*\)", "", "".join(plain))), [], 0
    while i < len(text):
        if text[i] == "<" and (end := tag_end(text, i)):
            i = end
        else:
            out.append(text[i]); i += 1
    return github_id("".join(lit[ord(c) - 0x100000] if ord(c) >= 0x100000 else c for c in html.unescape("".join(out))))


def github_id(text: str) -> str:
    """The id of a heading whose shown text is `text`: lowercase, each space a `-`, and of the rest only `-` and what Ruby's
    `\\p{Word}` holds kept, as html-pipeline's toc_filter.rb does: letters, marks, digits and connectors like `_`."""
    word = ("Lu", "Ll", "Lt", "Lm", "Lo", "Mn", "Mc", "Me", "Nd", "Nl", "Pc")
    out = "".join("-" if c in " \n" else c for c in text.lower() if unicodedata.category(c) in word or c in "- \n")
    return "-".join(part.strip("_") for part in out.split("-")) or "section"


def unique(ids: list[str]) -> list[str]:
    """Repeats numbered as on GitHub: `x`, `x-1`, `x-2`, each the first one free."""
    out = []
    for a in ids:
        out.append(next(b for b in itertools.chain([a], (f"{a}-{k}" for k in itertools.count(1))) if b not in out))
    return out


def line_ids(md: str, page: bool = False) -> dict[int, str]:
    """Line index -> id of each `#` heading outside fences; on a generated `page` also those in quotes, items and boxes,
    where only nesting indents a line."""
    out = {}
    for i, (line, fenced) in enumerate(zip(md.split("\n"), in_fence(md))):
        line = re.sub(r" \{#[^ }]+\}$", "", line[re.match(r"(?:    |> ?|(?:[-*+]|\d+\.) )*", line).end():]) if page else line
        if not fenced and (m := re.fullmatch(r" {0,3}#{1,6}(?:[ \t]+(.*?))??(?:[ \t]+#+)?[ \t]*", line)):
            out[i] = heading_id(m[1] or "")
    return dict(zip(out, unique(list(out.values()))))


def written_ids(page: str) -> dict[int, str]:
    """Line index -> the id written on each heading of a generated page."""
    return {i: m[1] for i, (line, f) in enumerate(zip(page.split("\n"), in_fence(page)))
            if not f and (m := re.search(r"#{1,6} .* \{#([^ }]+)\}$", line))}


def heading_ids(page: str) -> set[str]:
    return set(written_ids(page).values())


def h2(md: str) -> list[str]:
    return [l[3:].strip() for l in outside(readable(md)) if l.startswith("## ")]


def own_sections(md: str) -> dict[str, tuple[int, str]]:
    """Level-2 title -> (line index of its heading, the heading line through its body without trailing empty lines);
    a repeated title keeps its last section."""
    lines, spans, cur = md.split("\n"), {}, None
    for i, (line, fenced) in enumerate(zip(lines, in_fence(md))):
        if not fenced and line.startswith("## "):
            cur = line[3:].strip(); spans[cur] = [i, i + 1]
        elif cur is not None:
            spans[cur][1] = i + 1
    out = {}
    for title, (a, b) in spans.items():
        while b > a + 1 and not lines[b - 1]:
            b -= 1
        out[title] = (a, "\n".join(lines[a:b]))
    return out


def body_range(text: str, title: bool) -> tuple[int, int]:
    """Lines a copied article or notes document keeps: from the first non-empty line, past its `# ` title line and
    the empty lines after it when `title`, to the last non-empty line."""
    lines, i = text.split("\n"), 0
    skip = lambda i: next((k for k in range(i, len(lines)) if lines[k]), len(lines))
    i = skip(0)
    if title and i < len(lines) and lines[i].startswith("# "):
        i = skip(i + 1)
    end = len(lines)
    while end > i and not lines[end - 1]:
        end -= 1
    return i, end


SECTION_TITLES = ("Contracts", "Limits and Handoffs", "Sources")


def span(text: str) -> str:
    """`text` as one code span: delimiters one backtick longer than its longest run, padded when it has one."""
    n = max([len(r) for r in re.findall("`+", text)] + [0])
    return f"`{text}`" if not n else f"{'`' * (n + 1)} {text} {'`' * (n + 1)}"


def layout(root: Path, targets: list[str], folders: list[str]) -> dict[str, tuple[str, list[tuple[int, int]]]]:
    """Repository document -> (site page, line ranges copied there) for every document a page copies: each existing
    header's article body and evidence document (its non-empty Overview, Contracts, Limits and Handoffs and Sources sections; no
    ranges when nothing or no file is there), and each folder's notes and folder-article body."""
    out = {}

    def document(path: str, page: str, title: bool):
        if (root / path).is_file():
            a, b = body_range((root / path).read_text(encoding="utf-8"), title)
            if a < b:
                out[path] = (page, [(a, b)])
    for t in targets:
        f, name = t.split("/")[0], pname(t)
        page, ev = f"{fslug(f)}/{name}.md", root / f / "Docs" / f"{name}.md"
        document(f"{ARTICLES}/{f}/{name}.md", page, True)
        found = own_sections(ev.read_text(encoding="utf-8")) if ev.is_file() else {}
        out[f"{f}/Docs/{name}.md"] = (page, [(a, a + s.count("\n") + 1) for title, (a, s) in found.items()
                                             if title in (*SECTION_TITLES, "Overview") and s != f"## {title}"])
    for f in folders:
        document(f"{f}/Docs/00-notes.md", f"{fslug(f)}/notes.md", False)
        document(f"{ARTICLES}/{f}/00-index.md", f"{fslug(f)}/index.md", True)
    return out


def placement(doc: str, ranges: list[tuple[int, int]], page: str, ctx: str = "") -> dict[int, int]:
    """Document line -> page line for the copied ranges, each found as the one place where the words of its lines appear
    on the page line after line; lines without a word are left out."""
    d, out = words(doc), {}
    lines = [j for j, w in enumerate(words(page)) if w]
    p = [words(page)[j] for j in lines]
    for a, b in ranges:
        mine = [k for k in range(a, b) if d[k]]
        want = [d[k] for k in mine]
        at = [s for s in range(len(p) - len(want) + 1) if p[s:s + 1] == want[:1] and p[s:s + len(want)] == want]
        if want and len(at) != 1:
            near = max(range(len(p)), key=lambda s: next((k for k, (x, y) in enumerate(zip(p[s:], want)) if x != y), len(want)))
            k = next((k for k, (x, y) in enumerate(zip(p[near:], want)) if x != y), len(want))
            raise AssertionError(f"{ctx}copied lines {a}-{b} appear {len(at)} times on the page; first other: "
                                 f"{want[k:k + 1]} against {p[near + k:near + k + 1]}")
        out.update({k: lines[at[0] + i] for i, k in enumerate(mine)})
    return out


def id_map(doc: str, lines: dict[int, int], page: str) -> dict[str, str]:
    """A copied document's own heading id -> the id its copied heading has on the page."""
    own, ids = line_ids(doc), written_ids(page)
    return {own[k]: ids[j] for k, j in lines.items() if k in own and j in ids}


def bounds(code: str) -> list[tuple[str, str]]:
    """(declaration, comment) for each `// T:` / `// S:` complexity line: the next 11 lines that are not `//` comments,
    joined, cut at the first `{` or `;` outside parentheses, whitespace collapsed, trailing spaces, `:` and `=` dropped."""
    lines, out = code.split("\n"), []
    for i, line in enumerate(lines):
        s = line.strip()
        if re.fullmatch(r"// [TS]: .*", s):
            text = " ".join([l.strip() for l in lines[i + 1:] if not l.strip().startswith("//")][:11])
            depth, cut = 0, len(text)
            for j, c in enumerate(text):
                if c in "{;" and depth == 0:
                    cut = j
                    break
                depth += (c == "(") - (c == ")")
            out.append((re.sub(r"[\s:=]+$", "", " ".join(text[:cut].split())), s[3:]))
    return out


def code_spans(line: str) -> list[tuple[int, int]]:
    return [(a, b) for a, b, _ in code_pass(line)]


def line_links(line: str) -> list[tuple[str, str]]:
    """(label, URL) of each link of one line outside code spans."""
    masked = line
    for a, b in code_spans(line):
        masked = masked[:a] + "\0" * (b - a) + masked[b:]
    return [(line[m.start(1):m.end(1)], line[m.start(2):m.end(2)]) for m in LINK.finditer(masked)]


def links(md: str) -> list[str]:
    """URLs of the links outside fences and code spans, those of raw HTML named by the page's Markdown file, as in the others."""
    out = []
    for line in outside(md):
        for a, b in code_spans(line):
            line = line[:a] + " " * (b - a) + line[b:]
        out += [m[2] for m in LINK.finditer(line)]
        for url in map(html.unescape, re.findall(r'<a href="([^"]*)"', line)):
            assert "://" in url or not re.search(r"\.md(?=#|$)", url), f"no engine rewrites the raw link {url}"
            out.append(url if "://" in url else re.sub(r"\.html(?=#|$)", ".md", url))
    return out


def md_violations(text: str) -> list[str]:
    """The Markdown rules of 03-consistency.py (fences and code spans read by CommonMark's rules)."""
    out, fence, width, lines = [], None, None, text.splitlines()
    for i, line in enumerate(lines):
        c, n, rest = fence_run(line)
        if fence:
            if c == fence[0] and n >= fence[1] and not rest.strip():
                fence = None
            continue
        if n >= 3:
            fence, width = (c, n), None
            continue
        if line != line.rstrip():
            out.append(f"trailing whitespace at {i + 1}")
        if re.match(r"#+ ", line) and ((i and lines[i - 1]) or (i + 1 < len(lines) and lines[i + 1])):
            out.append(f"heading without blank lines at {i + 1}")
        if line.startswith("|"):
            for a, b in code_spans(line):
                line = line[:a] + "x" * (b - a) + line[b:]
            w = len(re.split(r"(?<!\\)\|", line.strip())[1:-1])
            if width is not None and w != width:
                out.append(f"table width {w} != {width} at {i + 1}")
            width = w
        else:
            width = None
    return out + ["unclosed fence"] * bool(fence)


def quoted_include(line: str) -> str | None:
    rest = line.lstrip(" \t")
    if not rest.startswith("#"):
        return None
    rest = rest[1:].lstrip(" \t")
    if not rest.startswith("include"):
        return None
    rest = rest[7:].lstrip(" \t")
    return rest[1:rest.index('"', 1)] if rest.startswith('"') and '"' in rest[1:] else None


def scan(root: Path) -> dict[str, list[str]]:
    out = {}
    for top in sorted(p for p in root.iterdir() if p.is_dir() and re.fullmatch(r"0[1-7]-.*", p.name)):
        for cur, dirs, files in os.walk(top):
            dirs[:] = [d for d in dirs if d != "97-Legacy"]
            for f in files:
                if f.endswith(".hpp"):
                    rel = os.path.relpath(os.path.join(cur, f), root)
                    out[rel] = [os.path.normpath(os.path.join(os.path.dirname(rel), x)) for l in
                                Path(cur, f).read_text(encoding="utf-8").split("\n") if (x := quoted_include(l))]
    return out


def post_order(graph: dict[str, list[str]], h: str, order=None) -> list[str]:
    order = [] if order is None else order
    if h not in order:
        for d in graph.get(h, []):
            post_order(graph, d, order)
        if h not in order:
            order.append(h)
    return order


def pname(target: str) -> str:
    return target.split("/")[1].rsplit(".", 1)[0]


def fslug(folder: str) -> str:
    return folder.lower().replace(" ", "-")


def git(root: Path, *args: str, date: str | None = None) -> str:
    env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    if date:
        env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
    r = subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.com",
                        "-c", "commit.gpgsign=false", *args], capture_output=True, text=True, env=env)
    if r.returncode:
        raise AssertionError(f"git {' '.join(args)} exited {r.returncode}: {r.stderr}")
    return r.stdout


ENGINES = {"zensical": ("zensical",), "mkdocs": ("material", "pymdownx")}  # modules each engine's Python imports
SEARCH = {"zensical": "search.json", "mkdocs": "search/search_index.json"}  # each engine's built search index
EXTERNAL = re.compile(r"https?://(?:unpkg\.com|fonts\.googleapis\.com|cdn\.jsdelivr\.net)(?:[/:?#]|$)")
_PY, _ENGINES, _NET, _VENVS = [], [], [], []


def shebang(exe: str) -> list[str] | None:
    """The command on a script's `#!` line, or in pip's `#!/bin/sh` launcher, when it names a Python, else None."""
    with open(exe, "rb") as f:
        head, second = (f.readline(4096).decode(errors="replace").strip() for _ in range(2))
    if m := re.fullmatch(r"""'''exec' (["'])(.+)\1 "\$0" "\$@\"""", second):
        return [m[2]]
    return head[2:].split() if head.startswith("#!") and "python" in head else None


def engines() -> list[tuple[str, str, str | None]]:
    """(engine, executable, why unusable or None) for every distinct executable (by real path) named `zensical` or
    `mkdocs` in any PATH directory, not only the first, or listed in CP_SITE_ENGINES (os.pathsep-separated paths); an
    executable whose `#!` Python cannot import the engine's modules is unusable."""
    if not _ENGINES:
        extra = [Path(p) for p in os.environ.get("CP_SITE_ENGINES", "").split(os.pathsep) if p]
        found, seen = [], set()
        for name, mods in ENGINES.items():
            for c in [Path(d) / name for d in os.environ.get("PATH", "").split(os.pathsep) if d] + [
                    p for p in extra if p.name == name]:
                if c.is_file() and os.access(c, os.X_OK) and (real := os.path.realpath(c)) not in seen:
                    seen.add(real)
                    py, why = shebang(str(c)), None
                    if py and subprocess.run([*py, "-c", f"import {', '.join(mods)}"], capture_output=True).returncode:
                        why = f"{c}: its Python ({' '.join(py)}) cannot import {', '.join(mods)}"
                    found.append((name, str(c), why))
        _ENGINES.append(found)
    return _ENGINES[0]


def venv_python() -> list[str] | None:
    """The `#!` Python of an engine on PATH, else this interpreter, whichever first imports markdown, pymdownx, yaml."""
    if not _PY:
        cands = [py for _, exe, why in engines() if not why and (py := shebang(exe))] + [[sys.executable]]
        _PY.append(next((py for py in cands if subprocess.run(
            [*py, "-I", "-c", "import markdown, pymdownx.slugs, yaml"], capture_output=True).returncode == 0), None))
    return _PY[0]


def online() -> bool:
    """Whether the hosts the privacy plugin downloads from are reachable."""
    if not _NET:
        try:
            for host in ("unpkg.com", "fonts.googleapis.com", "cdn.jsdelivr.net"):
                socket.create_connection((host, 443), timeout=5).close()
            _NET.append(True)
        except OSError:
            _NET.append(False)
    return _NET[0]


def pythons() -> dict[str, str]:
    """Bare venv Pythons, created once per run: `bare` (no packages), `good` (stub zensical, material, pymdownx
    and pygments packages), `plain` (`good` without pygments) and `material` (stub material only)."""
    if not _VENVS:
        temp = tempfile.TemporaryDirectory(prefix="site-venvs-")
        out = {}
        for name, mods in (("bare", ()), ("good", ("zensical", "material", "pymdownx", "pygments")),
                           ("plain", ("zensical", "material", "pymdownx")), ("material", ("material",))):
            env = Path(temp.name) / name
            subprocess.run([sys.executable, "-m", "venv", "--without-pip", str(env)], check=True, capture_output=True)
            py = env / "bin" / "python"
            lib = subprocess.run([str(py), "-c", "import sysconfig; print(sysconfig.get_paths()['purelib'])"],
                                 check=True, capture_output=True, text=True).stdout.strip()
            write(Path(lib), {f"{m}/__init__.py": "" for m in mods})
            out[name] = str(py)
        _VENVS.extend([out, temp])  # the TemporaryDirectory is removed at exit
    return _VENVS[0]


PM = """import json, re, sys, markdown
out = []
for d in json.load(sys.stdin):
    md = markdown.Markdown(extensions=json.loads(sys.argv[2]), extension_configs={"pymdownx.arithmatex": {"generic": True}})
    h = md.convert(d)
    out.append(h if sys.argv[1] == "html" else re.findall(r'<h[1-6][^>]*?\\sid="([^"]*)"', h))
print(json.dumps(out))
"""
GITHUB = """import json, sys, cmarkgfm
from cmarkgfm.cmark import Options
print(json.dumps([cmarkgfm.github_flavored_markdown_to_html(d, options=Options.CMARK_OPT_UNSAFE) for d in json.load(sys.stdin)]))
"""
YAML = """import json, sys, yaml
class L(yaml.SafeLoader): pass
def tagged(loader, suffix, node):
    value = loader.construct_mapping(node, deep=True) if isinstance(node, yaml.MappingNode) else loader.construct_scalar(node)
    return {"tag": suffix, "value": value}
L.add_multi_constructor("tag:yaml.org,2002:python/", tagged)
print(json.dumps(yaml.load(sys.stdin.read(), Loader=L)))
"""


BROWSER_PROBE = r"""
const errors = [], attach = Element.prototype.attachShadow, began = Date.now();
Element.prototype.attachShadow = function () { return attach.call(this, {mode: 'open'}); };
addEventListener('error', e => { if (e.message) errors.push(e.message); });
const timer = setInterval(() => {
  const links = [...document.querySelectorAll('.mermaid')].flatMap(m => m.shadowRoot ? [...m.shadowRoot.querySelectorAll('svg a')] : []);
  const math = document.querySelectorAll('.arithmatex').length, svg = document.querySelectorAll('.arithmatex mjx-container svg').length;
  if ((CHART ? links.length : math && math === svg) || Date.now() - began > 15000) {
    clearInterval(timer);
    const pre = document.createElement('pre');
    pre.id = 'cp-result';
    pre.textContent = JSON.stringify({errors, math, svg, links: links.map(a => a.getAttribute('xlink:href') || a.getAttribute('href'))});
    document.body.append(pre);
  }
}, 100);"""


def pm_ids(docs: list[str], kind: str = "ids") -> list:
    """Per document, the heading ids Python-Markdown renders with the site's extensions, or its HTML (kind "html")."""
    def part(some: list[str]) -> list:
        r = subprocess.run([*venv_python(), "-I", "-c", PM, kind, json.dumps(EXTENSIONS)], input=json.dumps(some), capture_output=True, text=True, timeout=600)
        if r.returncode:
            raise AssertionError(f"Python-Markdown oracle exited {r.returncode}: {r.stderr[-1500:]}")
        return json.loads(r.stdout)
    n = min(6, os.cpu_count() or 1, len(docs) // 50 + 1)  # processes, each taking every n-th document
    with ThreadPoolExecutor(n) as pool:
        parts = list(pool.map(part, [docs[k::n] for k in range(n)]))
    return [parts[i % n][i // n] for i in range(len(docs))]


def github_html(docs: list[str]) -> list[str]:
    """The documents as GitHub's own parser renders them (cmarkgfm, in an engine's Python or this one), else a SKIP."""
    for py in [py for _, exe, why in engines() if not why and (py := shebang(exe))] + [[sys.executable]]:
        r = subprocess.run([*py, "-I", "-c", GITHUB], input=json.dumps(docs), capture_output=True, text=True, timeout=600)
        if not r.returncode:
            return json.loads(r.stdout)
        if "No module named 'cmarkgfm'" not in r.stderr:
            raise AssertionError(f"cmarkgfm oracle exited {r.returncode}: {r.stderr[-1500:]}")
    raise unittest.SkipTest("SKIP: no python with cmarkgfm (an engine's or this one)")


class Shown(HTMLParser):
    """What rendered Markdown shows: `out`, each table row and each run of text with the blocks that hold it, its emphasis,
    code, breaks, boxes, links and images with their alternative text; `heads`, the text of each heading, as GitHub takes its id from."""
    HOLD = {"ul", "ol", "li", "pre", "blockquote", "table", "tr", "td", "th", "details", "summary", *(f"h{k}" for k in range(1, 7))}
    MARKS = {"em", "strong", "del", "code"}

    def __init__(self, text: str):
        super().__init__()
        self.open, self.out, self.new, self.heads, self.strong = [], [], True, [], 0
        self.feed(text)
        self.close()
        self.out = [(a, re.sub(r"(?m)[ \t]+$", "", b).strip("\n") if a.endswith("pre") else re.sub(r"^(?:\s*<br>)+|(?:<br>\s*)+$|(?<= ) +", "",
                                                                              re.sub(r"\s+", " ", b)).strip()) for a, b in self.out]
        self.out = [(a, b) for a, b in self.out if a in ("hr", "row") or re.sub(r"</?\w+>|\s", "", b)]
        for k in range(len(self.out) - 2, -1, -1):  # GitHub writes a task's box before the item's first paragraph
            if self.out[k][1] in ("\u2610", "\u2611") and self.out[k][0] == self.out[k + 1][0]:
                self.out[k:k + 2] = [(self.out[k][0], f"{self.out[k][1]} {self.out[k + 1][1]}")]

    def add(self, text: str) -> None:
        if self.new:
            self.out.append(["/".join(self.open), ""])
        self.new = False
        self.out[-1][1] += text

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.new |= tag in self.HOLD or tag in ("p", "div")
        if tag == "tr":
            self.out.append(["row", ""])  # an empty one counts too
        if tag in self.HOLD:
            self.open.append(tag + (a["start"] if tag == "ol" and a.get("start", "1") != "1" else ""))
            self.heads += [""] * bool(re.fullmatch(r"h\d", tag))
        elif tag == "hr":
            self.out.append(["hr", ""])
            self.new = True
        elif tag == "input":
            self.add("\u2611" if "checked" in a else "\u2610")
        elif tag == "a":
            self.add(f"<a {unquote(a.get('href') or '')} {a.get('title') or ''}>")
        elif tag == "img":
            self.add(f"<img {unquote(a.get('src') or '')} {a.get('title') or ''}|{' '.join((a.get('alt') or '').split())}>")
        elif tag == "strong":  # one inside another looks the same, and GitHub writes one
            self.strong += 1
            self.add("<strong>" * (self.strong == 1))
        elif tag == "br" or tag in self.MARKS and "pre" not in self.open:
            self.add(f"<{tag}>")

    def handle_endtag(self, tag):
        self.new |= tag in self.HOLD or tag in ("p", "div")
        while tag in self.HOLD and self.open and self.open.pop().rstrip("0123456789" if tag == "ol" else "") != tag:
            pass
        if tag == "strong":
            self.strong -= 1
            self.add("</strong>" * (self.strong == 0))
        elif tag == "a" or tag in self.MARKS and "pre" not in self.open:
            self.add(f"</{tag}>")

    def handle_data(self, data):
        if self.open and re.fullmatch(r"h\d", self.open[-1]):
            self.heads[-1] += data
        if data.strip() or not self.new or "pre" in self.open:
            self.add(data)


def mathless(text: str) -> str:
    """The document with `MATH` for each inline formula outside code, which GitHub's parser reads as text."""
    span = re.compile(r"(`+)(?!`).*?(?<!`)\1(?!`)|\\.|\$[^\s$`](?:[^$`]*[^\s$`])?\$")
    return "\n".join(l if f else span.sub(lambda m: "MATH" if m[0][0] == "$" else m[0], l) for l, f in zip(text.split("\n"), in_fence(text)))


def parse_yaml(text: str):
    """mkdocs.yml as JSON data (python tags as {"tag", "value"}), or None when no yaml module is available."""
    try:
        import yaml  # noqa: F401
        py = [sys.executable]
    except ImportError:
        py = venv_python()
    if not py:
        return None
    r = subprocess.run([*py, "-c", YAML], input=text, capture_output=True, text=True)
    if r.returncode:
        raise AssertionError(f"mkdocs.yml is not valid YAML: {r.stderr[-1500:]}")
    return json.loads(r.stdout)


def build(exe: str, out: Path) -> subprocess.CompletedProcess:
    """The strict build 06-site.py runs, in `out` (the privacy plugin caches under the working directory, so a retry
    fetches only what failed). A build whose only warnings are lost downloads retries; a network failure that persists
    is offline, a SKIP as in online(), and any other failure (a dead URL, a broken link beside a lost download) is the
    build's."""
    for attempt in range(4):
        if attempt:
            time.sleep(2 * attempt)
        r = subprocess.run([exe, "build", "-f", str(out / "mkdocs.yml"), "--strict"], cwd=out, capture_output=True,
                           text=True, timeout=900, env={**os.environ, "NO_MKDOCS_2_WARNING": "1"})
        text = plain(r)
        other = [line for line in text.splitlines() if re.search(r"\b(WARNING|ERROR)\b", line) and "Couldn't retrieve" not in line]
        if not r.returncode or other or not any(lost in text for lost in ("NameResolutionError", "Couldn't retrieve")):
            return r
    if any(net in plain(r) for net in ("NameResolutionError", "ConnectionError", "ConnectTimeout", "ReadTimeout", "timed out", "Temporary failure", "Max retries")):
        raise unittest.SkipTest("SKIP: offline (the privacy plugin's downloads kept failing)")
    return r  # a failure that is not the network (a dead URL) fails the test


def plain(r: subprocess.CompletedProcess) -> str:
    """A build's output without ANSI colour codes (Zensical colours every character even when piped)."""
    return re.sub(r"\x1b\[[0-9;]*m", "", r.stdout + r.stderr)


class Attrs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        self.urls += [v for k, v in attrs if k in ("src", "href") and v]


def fake_engines(bin: Path, **kinds: str | None) -> Path:
    """bin/<engine> fake scripts by kind: `bare`, `good`, `plain` or `material` (`#!` names that venv's Python), `sh` (a
    non-Python `#!`), `env` (`#!/usr/bin/env python`, bin/python running the good venv), `noexec` (good but not
    executable), `gone` (its `#!` Python does not exist), `long` or `longbare` (pip's `#!/bin/sh` launcher of the good or
    bare venv); None or absent: no such engine. Running one only creates bin/ran."""
    bin.mkdir(parents=True, exist_ok=True)
    py, ran = pythons(), str(bin / "ran")
    for name, kind in kinds.items():
        if kind is None:
            continue
        if kind == "env":
            (bin / "python").write_text(f"#!/bin/sh\nexec {py['good']} \"$@\"\n")
            (bin / "python").chmod(0o755)
        head = {"sh": "/bin/sh", "env": "/usr/bin/env python", "noexec": py["good"], "gone": str(bin / "gone/python"),
                "long": "/bin/sh", "longbare": "/bin/sh"}.get(kind) or py[kind]
        if kind == "long":  # as pip writes it
            head += f"\n'''exec' \"{py['good']}\" \"$0\" \"$@\"\n' '''"
        elif kind == "longbare":  # as uv writes it
            head += f"\n'''exec' '{py['bare']}' \"$0\" \"$@\"\n' '''"
        (bin / name).write_text(f"#!{head}\n" + (f"touch '{ran}'\n" if kind == "sh" else f"open({ran!r}, 'w').close()\n"))
        (bin / name).chmod(0o644 if kind == "noexec" else 0o755)
    return bin


class Ids(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth, self.ids = 0, []

    def handle_starttag(self, tag, attrs):
        if tag == "article":
            self.depth += 1
        elif self.depth and re.fullmatch(r"h[1-6]", tag) and (a := dict(attrs).get("id")) is not None:
            self.ids.append(a)

    def handle_endtag(self, tag):
        self.depth -= tag == "article" and self.depth > 0


def built_ids(html: Path) -> list[str]:
    p = Ids()
    p.feed(html.read_text(encoding="utf-8"))
    return p.ids


def read_docs(out: Path) -> dict[str, str]:
    return {p.relative_to(out / "docs").as_posix(): p.read_text(encoding="utf-8") for p in sorted((out / "docs").rglob("*.md"))}


T = "#pragma once\n"


def inc(*names: str) -> str:
    return "".join(f'#include "{n}"\n' for n in names)


DSU_EVIDENCE = """# 001-dsu.hpp — evidence

Intro paragraph [ignored](../001-dsu.hpp).

## Contracts

### DSU

- `findSet(x)` returns the root; see [adv](../02-adv.hpp) and [its contracts](02-adv.md#contracts).
- Same document: [limits](#limits-and-handoffs) and [second](#dsu-1).
- [notes](<00-notes.md>), [core](../../01-Core/05-thing.hpp), [pct](../../02-Data%20Structures/001-dsu.hpp).
- [line](<../../02-Data Structures/02-adv.hpp#L1>), [web](https://cp-algorithms.com/x.html), [mail](mailto:a@b.c).
- Literal `[code](../001-dsu.hpp)` and ``[two](../001-dsu.hpp) ` tick``; label [`DSU::findSet`](../001-dsu.hpp).
- [gone](../nothere.hpp), [folder](..), [index](../00-index.md#advanced), [bad anchor](../00-index.md#nope).
- [tester](../../96-Local%20Testing/02-Data%20Structures/001-dsu_tester.py), [tests](<../../96-Local Testing/>).
- [escape](../../../outside.md), [absolute](ABS).

```text
[fenced](../001-dsu.hpp)
## Not a heading
```

~~~~
```
[tilde](../001-dsu.hpp)
~~~
## Still fenced
~~~~

### DSU

Second DSU heading; after the fences [again](../001-dsu.hpp).

## Limits and Handoffs

- Recursion-free; [geometry](../../03-Geometry/001-point.hpp#point).

## Tests

Not copied [hidden](../001-dsu.hpp).

## Sources

- [KACTL](https://github.com/kactl/kactl/blob/main/content/data-structures/UnionFind.h)
"""
ARTICLE = """# DSU article title

## Overview

Union by size keeps the depth below $\\log_2 n$; the cost is $x^2$ at worst.

$$
\\sum_{i} a_i
$$

See [the contracts](<../../../02-Data Structures/Docs/001-dsu.md#contracts>), [this overview](#overview) and
[the advanced header](../../../02-Data%20Structures/02-adv.hpp).
"""


def fixture(root: Path) -> None:
    thing = T + inc("01-template.hpp", "03-barrett.hpp") + "struct Thing {\n" + "  int f;\n" * 20 + "};\n"
    write(root, {
        "01-Core/00-index.md": "# 01 Core — inventory\n\nScope: fixture Core; contracts in [00-notes.md](Docs/00-notes.md), "
        "sources in [00-sources.md](Docs/00-sources.md).\n\n## Arithmetic\n\n| Header | Basic | Operations | Status |\n|---|---|---|---|\n"
        "| `01-template.hpp` | yes | macros: fi, se; chmin (a; b) | verified; [01-template.md](Docs/01-template.md) |\n"
        "| `03-barrett.hpp` | no | Barrett: mul; reduce | verified |\n\n## Things\n\n| Header | Basic | Operations | Status |\n|---|---|---|---|\n"
        "| `05-thing.hpp` | no | Thing: f (x; y); g;; h | partial; missing h |\n"
        "| `06-thingmini.hpp` | yes | ThingMini: f | existing-unverified |\n"
        "| `07-planned.hpp` | no | Planned: q | planned |\n",
        "01-Core/01-template.hpp": "#pragma once\n#include <bits/stdc++.h>\nusing namespace std;\n",
        "01-Core/03-barrett.hpp": T + inc("01-template.hpp") + "struct Barrett {};\n",
        "01-Core/05-thing.hpp": thing,
        "01-Core/06-thingmini.hpp": T + inc("01-template.hpp") + "struct ThingMini {};",
        "01-Core/999-all.hpp": inc("01-template.hpp", "03-barrett.hpp", "05-thing.hpp", "06-thingmini.hpp"),
        "01-Core/Docs/00-notes.md": "# 01 Core — notes\n\n## Shared\n\nSee [the thing](../05-thing.hpp) and "
        "[DS](<../../02-Data Structures/00-index.md#advanced>).\n",
        "01-Core/Docs/00-sources.md": "# Sources\n",
        "01-Core/Docs/05-thing.md": "# 05-thing.hpp — evidence\n\n## Contracts\n\n- Thing pairs with "
        "[DSU contracts](../../02-Data%20Structures/Docs/001-dsu.md#dsu).\n\n## Sources\n\n- Original.\n",
        "02-Data Structures/00-index.md": "# 02 Data Structures — inventory\n\nScope: DS fixture; notes in "
        "[00-notes.md](Docs/00-notes.md), [sources](Docs/00-sources.md) and [Core](../01-Core/00-index.md).\n\n## Basic\n\n"
        "| Header | Tier | Operations | Status |\n|---|---|---|---|\n"
        "| `001-dsu.hpp` | Basic | DSU: findSet, uniteSets; groups (sorted; stable); makeSet | verified; [evidence](Docs/001-dsu.md) |\n"
        "| `03-red.hpp` | Esoteric | Red: mul | verified |\n\n## Advanced\n\n| Header | Tier | Operations | Status |\n|---|---|---|---|\n"
        "| `02-adv.hpp` | Advanced | Adv: q | in-progress |\n| `04-missing.hpp` | Advanced | M: r | planned |\n",
        "02-Data Structures/001-dsu.hpp": T + inc("../01-Core/01-template.hpp") + "struct DSU {};\n",
        "02-Data Structures/02-adv.hpp": T + inc("001-dsu.hpp", "../01-Core/05-thing.hpp") + "struct Adv {};\n",
        "02-Data Structures/03-red.hpp": T + inc("../01-Core/01-template.hpp", "../01-Core/03-barrett.hpp")
        + "struct RedCompact {\n};\n",
        "02-Data Structures/999-all.hpp": inc("001-dsu.hpp", "02-adv.hpp", "03-red.hpp"),
        "02-Data Structures/Docs/00-notes.md": "# 02 Data Structures — notes\n\n## Rules\n\n- See [dsu](../001-dsu.hpp) and "
        "[core notes](../../01-Core/Docs/00-notes.md#shared).\n",
        "02-Data Structures/Docs/001-dsu.md": DSU_EVIDENCE.replace("ABS", str(root / "01-Core/01-template.hpp")),
        "02-Data Structures/Docs/02-adv.md": "# 02-adv.hpp — evidence\n\n## Contracts\n\n- Adv uses [DSU](001-dsu.md#dsu).\n\n"
        "## Limits and Handoffs\n\n## Sources\n",
        "03-Geometry/00-index.md": "# 03 Geometry — inventory\n\nScope: geometry fixture.\n\n## Basic\n\n"
        "| Header | Tier | Operations | Status |\n|---|---|---|---|\n| `001-point.hpp` | Basic | Point: dot; cross | verified |\n",
        "03-Geometry/001-point.hpp": T + inc("../01-Core/01-template.hpp") + "struct Point {};\n",
        "08-Python/00-index.md": "# 08 Python — inventory\n\nScope: Python fixture.\n\n## Basic\n\n"
        "| Module | Tier | Operations | Status |\n|---|---|---|---|\n| `01-x.py` | Basic | readInts; Fast: read, write | planned; pyrival |\n"
        "| `02-y.py` | Advanced | y | planned |\n",
        "08-Python/01-x.py": 'DOC = """\n````\n"""\n\n   \ndef readInts():\n    return 1\n',
        "08-Python/Docs/01-x.md": "# 01-x.py — evidence\n\n## Contracts\n\n- readInts returns [ints](../01-x.py).\n",
        "09-Contest Testing/10-grab.py": "",
        "96-Local Testing/02-Data Structures/001-dsu_tester.py": "",
        "96-Local Testing/02-Data Structures/001-dsu_tester.cpp": "",
        "96-Local Testing/02-Data Structures/02-adv_tester.py": "",
        f"{ARTICLES}/02-Data Structures/001-dsu.md": ARTICLE,
    })
    (root.parent / "outside.md").write_text("# outside\n")


def converted(root: Path) -> None:
    """Gives the fixture's 001-point.hpp a document in the shape of 02-structure.md, Overview."""
    write(root, {"03-Geometry/Docs/001-point.md": """# 001-point.hpp

## Overview

A `Point` in the plane. It has [two](001-point.md#rows) numbers.

### Rows

- a
  - b
    - c

      ```cpp
      x;
      ```

- d

1. one
   - two

### Functions

<table class="overview">
<tr><th>Call</th><th>Gives</th></tr>
<tr data-seen="0"><td><code>dot(a, b)</code></td><td><a href="#rows-1">Rows</a> of <a href="../../02-Data%20Structures/001-dsu.hpp"><code>DSU</code></a></td></tr>
<tr><td>x</td><td><a href="../../96-Local%20Testing/02-Data%20Structures/001-dsu_tester.py">tester</a> and <a href="../none.hpp">gone</a></td></tr>
</table>

### Copying by Hand

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><td># no heading</td></tr>
</table>

</details>

### Rows

After the folded list.

## Contracts

### Scope

See [the rows](#rows-1).

## Aliases

点, dot product.
"""})


PAGES = {"01-Core/01-template.hpp": "01-core/01-template.md", "01-Core/03-barrett.hpp": "01-core/03-barrett.md",
         "01-Core/05-thing.hpp": "01-core/05-thing.md", "01-Core/06-thingmini.hpp": "01-core/06-thingmini.md",
         "02-Data Structures/001-dsu.hpp": "02-data-structures/001-dsu.md",
         "02-Data Structures/03-red.hpp": "02-data-structures/03-red.md",
         "02-Data Structures/02-adv.hpp": "02-data-structures/02-adv.md", "03-Geometry/001-point.hpp": "03-geometry/001-point.md",
         "08-Python/01-x.py": "08-python/01-x.md"}
NOTES = {"01-Core": "01-core/notes.md", "02-Data Structures": "02-data-structures/notes.md"}
FOLDERS = ["01-Core", "02-Data Structures", "03-Geometry", "08-Python"]


class Base(unittest.TestCase):
    def setUp(self):
        self.base = Path(tempfile.mkdtemp(prefix="site-test-"))
        self.root = self.base / "library"
        self.root.mkdir()
        self.addCleanup(self.clean)

    def clean(self):
        result = self._outcome.result
        if any(t is self or getattr(t, "test_case", None) is self for t, _ in result.failures + result.errors):
            print(f"\nREPRO seed={SEED} mode={MODE} rounds={ROUNDS} test={self.id()} fixture={self.base}", file=sys.stderr)
        else:
            shutil.rmtree(self.base)

    def per_engine(self, check):
        """check(engine, executable) once per engine executable from engines(), each in its own subtest; an engine
        with no executable and an unusable executable are SKIPs."""
        found = engines()
        for name in ENGINES:
            if not any(e == name for e, _, _ in found):
                with self.subTest(engine=name):
                    self.skipTest(f"SKIP: {name} not on PATH or in CP_SITE_ENGINES")
            for _, exe, why in (e for e in found if e[0] == name):
                with self.subTest(engine=name, exe=exe):
                    if why:
                        self.skipTest(f"SKIP: {why}")
                    check(name, exe)

    def need_venv(self):
        if not venv_python():
            self.skipTest("SKIP: no python with markdown, pymdownx and yaml (an engine's or this one)")

    def check_copied_links(self, pages: dict[str, str], repo: str | None, root: Path, targets: list[str],
                           folders: list[str], ctx: str = "") -> int:
        """Every anchored link of a copied document into a copied document, found on the page through the copied
        line and its (line-unique) label: a site link to the id of the page heading copied from the target's heading
        of that id, with the same text, or else (that heading not copied) a repository link or only its label.
        Returns the number of links checked."""
        lay = layout(root, targets, folders)
        texts = {d: (root / d).read_text(encoding="utf-8") for d in lay if (root / d).is_file()}
        where = {d: placement(texts[d], lay[d][1], pages[lay[d][0]], f"{ctx}{d}: ") for d in texts}
        run = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, text=True)
        tracked = set(run.stdout.split("\0")) if run.returncode == 0 else None
        known = lambda p: p in tracked if tracked is not None else (root / p).is_file()
        n = 0
        for d, text in texts.items():
            page, fence, lines = lay[d][0], in_fence(text), text.split("\n")
            for k, j in where[d].items():
                if fence[k]:
                    continue
                src, dst, paired, it = line_links(lines[k]), line_links(pages[page].split("\n")[j]), {}, 0
                for i, (label, _) in enumerate(src):  # relink keeps or drops each link in order
                    if it < len(dst) and words(dst[it][0]) == words(label):
                        paired[i], it = dst[it][1], it + 1
                for i, (label, url) in enumerate(src):
                    raw = unquote(url[1:-1] if url.startswith("<") else url)
                    path, _, anchor = raw.partition("#")
                    target = posixpath.normpath(posixpath.join(posixpath.dirname(d), path)) if path else d
                    if [l for l, _ in src].count(label) > 1 or "://" in raw or not anchor or target not in texts:
                        continue
                    tp, own = lay[target][0], {a: x for x, a in line_ids(texts[target]).items()}
                    got, at = paired.get(i), where[target].get(own.get(anchor, -1))
                    msg = f"{ctx}{d} line {k + 1}: [{label}]({url}) became {got!r} on {page}"
                    if at is not None and at in written_ids(pages[tp]):
                        self.assertEqual(got, posixpath.relpath(tp, posixpath.dirname(page)) + "#" + written_ids(pages[tp])[at], msg)
                        self.assertEqual(words(pages[tp])[at], words(texts[target])[own[anchor]], msg)
                    else:
                        self.assertEqual(got, f"{repo}/blob/master/{quote(target)}#{anchor}" if repo and known(target) else None, msg)
                    n += 1
        return n

    def check_links(self, pages: dict[str, str], repo: str | None, root: Path, ctx: str = "", assets=frozenset()):
        """Every link of every generated page: a generated page and one of its heading ids, a copied asset, or an
        existing repo path."""
        ids = {p: heading_ids(t) for p, t in pages.items()}
        run = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, text=True)
        files = set(run.stdout.split("\0")) - {""} if run.returncode == 0 else None  # None: not a checkout
        for p, text in pages.items():
            for url in links(text):
                u = url[1:-1] if url.startswith("<") else url
                if u.startswith("mailto:"):
                    continue
                if "://" in u:
                    for kind in ("blob", "tree"):
                        if repo and u.startswith(f"{repo}/{kind}/master/"):
                            path = unquote(u[len(f"{repo}/{kind}/master/"):].partition("#")[0].removesuffix("?raw=true"))
                            self.assertTrue((root / path).is_file() if kind == "blob" else (root / path).is_dir(),
                                            f"{ctx}{p}: {u} names no repository {kind}")
                            if files is not None:
                                self.assertTrue(path in files if kind == "blob" else any(f.startswith(path + "/") for f in files),
                                                f"{ctx}{p}: {u} names an untracked {kind}")
                            self.assertFalse(path.startswith(("..", "/")), f"{ctx}{p}: {u}")
                    continue
                path, _, anchor = u.partition("#")
                target = os.path.normpath(os.path.join(os.path.dirname(p), path)) if path else p
                if target in assets and not anchor:
                    continue
                self.assertIn(target, set(pages), f"{ctx}{p}: link {u} resolves to no generated page")
                if anchor:
                    self.assertIn(anchor, ids[target], f"{ctx}{p}: link {u}: no heading id {anchor!r} in {target}")


class Units(Base):
    def test_slug_cases(self):
        """Headings with the id GitHub gives them, but for underscores at a word's edge."""
        for text, want in [("Hello World", "hello-world"), ("A  B", "a--b"), ("A &amp; B", "a--b"), ("_a_ b __c__ d_e", "a-b-c-d_e"),
                           ("`a  b` c", "a--b-c"), ("`&amp;` x", "amp-x"),
                           ("[`DSU::find`](x.md) and <em>it</em>", "dsufind-and-it"), ("Cafe\u0301", "cafe\u0301"), ("Caf\u00e9", "caf\u00e9"),
                           ("Ünïcödé Σ", "ünïcödé-σ"), ("x_y-z.w", "x_y-zw"), ("a__b", "a__b"), ("C++ (2020)", "c-2020"), ("PolyMini<T>", "polymini"),
                           ("PolyMini<T, N = 3>", "polyminit-n--3"), ("[a](<b c.md>) d", "a-d"), ("", "section"), ("...", "section"),
                           ("中文 x2", "中文-x2"), ("\\_\\_init\\_\\_", "init"), ("\\*a\\* `\\_b\\_`", "a-b"), ("``a`b`` c", "ab-c"),
                           ("\\`_x_\\`", "x"), ("\\`[a](b.md)\\` c", "a-c"), ("`Map<K, V>` a", "mapk-v-a"),
                           ("a \\\\`_b_`", "a-b"), ("``_a_`", "a"), ("x ``` y `_a_` z", "x--y-a-z"), ("[A &amp; _B_](y.md) c", "a--b-c"),
                           ("![i](c) x", "-x"), ("x² ½ Ⅳ a‿b", "x--ⅳ-a‿b"), ("a \\<b\\>", "a-b")]:
            with self.subTest(text=text):
                self.assertEqual(MD.slug(text), want)
                self.assertEqual(heading_id(text), want, "heading_id oracle")
        for text, want in [("[a[0]](b)", "a0"), ("*a **b*** `_c_` d", "a-b-c-d"), ("[x][r] y", "x-y"), ("[none] y", "none-y"), ("`a\\`_b_`", "ab")]:
            with self.subTest(text=text):  # forms the oracle leaves out
                self.assertEqual(MD.slug(text, {"r": ("u", "")}), want)

    def test_heading_ids_cases(self):
        """Which lines are headings, and the numbers of repeated ids."""
        for md, want in [("# T\n\n## T\n\n## T-1\n\n## T\n", {0: "t", 2: "t-1", 4: "t-1-1", 6: "t-2"}), ("## ...\n\n#\n", {0: "section", 2: "section-1"}),
                         ("#### Deep\n\n####### seven\n\n#no space\n\n  ## two\n\n## Trailing   \n", {0: "deep", 6: "two", 8: "trailing"}),
                         ("x\n## A\n\n```\n## B\n```\n## A\n", {1: "a", 6: "a-1"}), ("```\n## a\n````\n## b\n", {3: "b"}),
                         ("```\n## a\n~~~\n## b\n", {}), ("````\n## a\n```\n## b\n````\n## c\n", {5: "c"}), ("~~~\n## a\n```\n## b\n~~~\n## c", {5: "c"}),
                         ("## C#\n\n## T ##\n\n## x ##  \n", {0: "c", 2: "t", 4: "x"}), ("", {})]:
            with self.subTest(md=md):
                self.assertEqual(MD.heading_ids(md), want)
                self.assertEqual(line_ids(md), want, "line_ids oracle")
        for md, want in [("T\nU\n---\nx", {0: "t-u"}), ("> ## Q\n\n- ## I\n\n  ## J", {0: "q", 2: "i", 4: "j"}), ("!!! note\n    ## A\n", {1: "a"}),
                         ("    # code\n\n<div>\n# raw\n</div>\n\n$$\n# x\n$$\n", {}), ("## [a][r]\n\n[r]: u\n", {0: "a"}), ("- a\n---\nb", {})]:
            with self.subTest(md=md):
                self.assertEqual(MD.heading_ids(md), want)
        self.assertEqual(MD.numbered(["a", "a-1", "a", "a"]), ["a", "a-1", "a-2", "a-3"])
        self.assertEqual(unique(["a", "a-1", "a", "a"]), ["a", "a-1", "a-2", "a-3"])

    def test_rewrite_cases(self):
        """Each form alone, as GitHub reads it and in the one spelling the renderer reads the same way."""
        for text, want in [
                ("", ""), ("a\n", "a"), ("p\n- a\n- b", "p\n\n- a\n- b"), ("p\n2. a", "p\n2&#46; a"), ("3. a\n4. b", "3. a\n4. b"),
                ("- a\n  - b\n    - c\n- d", "- a\n    - b\n        - c\n- d"), ("- a\n\n  b\n- c", "- a\n\n    b\n\n- c"),
                ("1) a\n   - b", "1. a\n    - b"), ("- a\n* b", "- a\n\n<!-- -->\n\n* b"), ("> a\n\n> b", "> a\n\n<!-- -->\n\n> b"),
                ("- a\n-\n- b", "- a\n- <!-- -->\n- b"), ("- a\nlazy\n# H", "- a\n    lazy\n\n# H {#h}"), ("- a\n---\nb", "- a\n\n---\n\nb"),
                ("- [ ] a\n- [x] b", '- <input type="checkbox" disabled> a\n- <input type="checkbox" disabled checked> b'),
                ("- ```cpp\n  x\n  ```", "- <!-- -->\n\n    ```cpp\n    x\n    ```"), ("- a\n\n      c", "- a\n\n    ```\n    c\n    ```"),
                ("p\n\n    c\n     d\n\n    e", "p\n\n```\nc\n d\n\ne\n```"), ("```\nx\n`````\ny", "```\nx\n```\n\ny"), ("~~~\n```\n~~~", "````\n```\n````"),
                ("```cpp title=main\nx\n```", "```cpp\nx\n```"), ("```c++ main.cpp\nx", "```c++\nx\n```"), ("p\n## A\nq", "p\n\n## A {#a}\n\nq"),
                ("T\n---\nx", "## T {#t}\n\nx"), ("T\n=", "# T {#t}"), ("## C#", "## C&#35; {#c}"), ("## a ## ", "## a {#a}"), ("#", "# <!-- --> {#section}"),
                ("p\n| a |\n|---|\n| `x\\|y` | z |\n", "p\n\n| a |\n| --- |\n| `x|y` |"), ("a | b\n:-|-:\n1", "| a | b |\n| :--- | ---: |\n| 1 |  |"),
                ("**a** _b_ ~~c~~ x*y z*w", "<strong>a</strong> <em>b</em> <del>c</del> x<em>y z</em>w"), ("a * b*", "a &#42; b&#42;"), ("***a***", "<em><strong>a</strong></em>"),
                ("\\*a\\* \\<b\\> `\\*`", "&#42;a&#42; &#60;b&#62; `\\*`"), ("a<b, T<int> <i>x</i>", "a&#60;b, T<int> <i>x</i>"),
                ("a  \nb\\\nc", "a<br>\nb<br>\nc"), ("`` a ` ``  `&#1;`", "`` a ` ``  <code>&#38;&#35;&#49;&#59;</code>"), ("`a\n#b`", "<code>&#97;&#32;&#35;&#98;</code>"),
                ("&copy; &foo; {#a}", "&copy; &#38;foo; &#123;#a}"), ("[a](u \"t\") [b](<c d>) [e](f(g))", "[a](u \"t\") [b](c%20d) [e](f%28g%29)"),
                ("[a][r] [r] [R][] [x] [no][r]\n\n[r]: u 't'\n[r]: v", '[a](u "t") [r](u "t") [R](u "t") &#91;x&#93; [no](u "t")'), ("[[a](u)](v)", "&#91;[a](u)&#93;(v)"),
                ("![i *j*](u) !a", "![i j](u) !a"), ("https://a.b/c_d. <https://a.b> x@y.z", "[https&#58;//a&#46;b/c&#95;d](https://a.b/c_d). "
                                                      "[https&#58;//a&#46;b](https://a.b) [x&#64;y&#46;z](mailto:x@y.z)"),
                ("$a_b*c$ $5 and $6", "$a_b*c$ &#36;5 and &#36;6"), ("$$\n- x\n$$\ny", "$$\n- x\n$$\n\ny"), ("\\[a\\] c\n- b", "&#91;a&#93; c\n\n- b"),
                ("!!! note\n    - a\n      - b", "!!! note\n\n    - a\n        - b"), ('??? tip "T"\n    x', '??? tip "T"\n\n    x'),
                ("<details>\n<summary>S</summary>\n\n**b**\n\n</details>", '<b></b><details> <summary>S</summary>\n\n<strong>b</strong>\n\n</details>'),
                (">\t\tc\n\n-\t\td", "> ```\n>   c\n> ```\n\n<!-- -->\n\n- <!-- -->\n\n    ```\n      d\n    ```"), ("- a\n\t- b", "- a\n    - b"),
                ("ftp://a.b x", "[ftp&#58;//a&#46;b](ftp://a.b) x"), ("a <title> <?b?> <b>c</b>", "a &#60;title> <b></b> <b>c</b>"),
                ("<script>\nx\n</script>", "&#60;script&#62;\nx\n&#60;/script&#62;"), ("</a b> </a >", "&#60;/a b> </a >"),
                ("- [ ] ", '- <input type="checkbox" disabled>'), ("## # a #b #", "## # a #b {#-a-b}"), ("```\na\tb", "```\na   b\n```"),
                ("<div>a</div> b.c", "<b></b><div>a</div> b&#46;c"), ("<div>\n<pre>\na\n  b</pre></div>", "<div>\n<pre>&#10;a&#10;  b</pre></div>"),
                ("!!! note Some title.\n    x", "&#33;!! note Some title.\nx"), ('??? "a *b*"\n    x', '??? "a <em>b</em>"\n\n    x'), ("???", "&#63;??"),
                ("<!-- a\n\n# b -->\nc", "<!-- -->\n\nc"), ('<a href="u">x</a>', '<a href="u">x</a>')]:
            with self.subTest(text=text):
                self.assertEqual(MD.rewrite(text, MD.heading_ids(text), {}), want)

    def test_rewrite_time(self):
        """Long runs of what opens a construct and never ends it take no more than about quadratic time."""
        for name, unit in [("bracket", "["), ("open tag", "<a "), ("tick", "` `` "), ("dollar", "$a "), ("option", 'a="b" '), ("star", "*a "), ("list", "- "),
                           ("link", "[a]("), ("math", "$$\nx\n"), ("title", '[a](b "'), ("label", "a" * 20), ("heading", "\t" * 20), ("parentheses", "[a](" + "(()"), ("mail", "a@b."),
                           ("comment", "  <!--"), ("element", "<div>"), ("pre", "<pre>\n"), ("www", "(www."), ("host", "http://a_b/"), ("scheme", "mailto:"), ("closed", "[a](")]:
            with self.subTest(name=name):
                text, start = {"option": "```cpp ", "label": "[", "heading": "# a"}.get(name, "") + unit * 1000 + {"www": "!" * 1000, "host": ")" * 1000, "closed": ")" * 1000}.get(name, "b"), time.process_time()
                MD.rewrite(text, {}, {})
                self.assertLess(time.process_time() - start, 5)

    def test_sections_cases(self):
        md = ("# T\n\nintro\n\n## A\n\n\nbody a\n```\n## not\n```\n\n\n## B\n~~~~\n## x\n~~~\n## still\n~~~~\nb\n"
              "  ## indented\n### sub\n\n## Empty\n\n\n## Last\nz")
        want = {"A": (4, "## A\n\n\nbody a\n```\n## not\n```"), "B": (13, "## B\n~~~~\n## x\n~~~\n## still\n~~~~\nb\n"
                                                             "  ## indented\n### sub"), "Empty": (23, "## Empty"), "Last": (26, "## Last\nz")}
        self.assertEqual(SITE.sections(md), want)
        self.assertEqual(own_sections(md), want)
        self.assertEqual(SITE.sections("no sections\n"), {})
        self.assertEqual(SITE.sections("## A\nx\n## B\n\n## A\ny\n\n"), {"A": (4, "## A\ny"), "B": (2, "## B")}, "the last A wins")
        self.assertEqual(SITE.sections("##  Spaced  title\nx"), {"Spaced  title": (0, "##  Spaced  title\nx")})

    def test_trimmed_cases(self):
        for text, title, want in [("# T\n\nbody\n\n", True, ("body", 2)), ("# T\n\nbody\n", False, ("# T\n\nbody", 0)),
                                  ("\n\nbody\n", False, ("body", 2)), ("\n\nbody\n", True, ("body", 2)), ("# T\n", True, ("", 1)),
                                  ("body", True, ("body", 0)), ("## H\nx\n", True, ("## H\nx", 0)), ("", True, ("", 0)),
                                  ("# T\n\n\n## H\n\nx\n\n\n", True, ("## H\n\nx", 3)), ("#T\nx", True, ("#T\nx", 0)),
                                  ("# Only a title", True, ("", 0))]:
            with self.subTest(text=text, title=title):
                self.assertEqual(SITE.trimmed(text, title), want)
                a, b = body_range(text, title)
                self.assertEqual(("\n".join(text.split("\n")[a:b]), a if a < b else want[1]), want, "body_range oracle")

    def test_trimmed_title_after_blank_lines(self):
        """Regression (SUP08): trimmed() drops a `# ` title preceded by blank lines, so a page gets no second h1."""
        text = "\n\n# T\n\nbody\n"
        a, b = body_range(text, True)
        self.assertEqual(("\n".join(text.split("\n")[a:b]), a), ("body", 4), "body_range oracle")
        self.assertEqual(SITE.trimmed(text, True), ("body", 4))

    def test_complexity_cases(self):
        code = "\n".join(["#pragma once", "// T: O(1)", "template <typename T>", "T id(T x) { return x; }",
                         "// S: O(n), U: O(log(n)), Q: O(log(n)), M: O(n)", "// n in [0, 2^31); find returns -1 when absent.",
                         "struct Fenwick : Base<int> {", "    // T: O(n)", "    Fenwick(int n,",
                         "            int init = {}) : a(n, init) {}", "    // T: O(log(n))", "    template <typename U>",
                         "        requires (std::is_integral_v<U> && requires(U x) { x + x; })", "    U get(U x) const;", "};",
                         "// T: O(1)", "inline std::array<int, 3> table = {1, 2, 3};", "// T: O(1)",
                         "constexpr auto sq = [](int x) { return x * x; };", "  //   T: O(1) two spaces", "// M: O(1) not T or S",
                         "x; // T: O(1) not alone", "//T: O(1) no space", "// T: O(k)", "int f(",
                         *[f"    int a{k}," for k in range(9)], "    int z)", "    const {", "}"])
        want = [("template <typename T> T id(T x)", "T: O(1)"), ("struct Fenwick : Base<int>", "S: O(n), U: O(log(n)), Q: O(log(n)), M: O(n)"),
                ("Fenwick(int n, int init = {}) : a(n, init)", "T: O(n)"),
                ("template <typename U> requires (std::is_integral_v<U> && requires(U x) { x + x; }) U get(U x) const", "T: O(log(n))"),
                ("inline std::array<int, 3> table", "T: O(1)"), ("constexpr auto sq = [](int x)", "T: O(1)"),
                ("int f( " + " ".join(f"int a{k}," for k in range(9)) + " int z)", "T: O(k)")]
        self.assertEqual(bounds(code), want, "bounds oracle")
        self.assertEqual(SITE.complexity(code), want)
        self.assertEqual(SITE.complexity("#pragma once\nint x;\n"), [])
        self.assertEqual(SITE.complexity("// T: O(1)\n// domain\n\nstruct A\n{\n};"), [("struct A", "T: O(1)")])

    def test_items_cases(self):
        for cell, want in [("a; b", ["a", "b"]), ("f (x; y); g;; h", ["f (x; y)", "g", "h"]),
                           ("A: x, y (p; (q; r)); B", ["A: x, y (p; (q; r))", "B"]), (" ; ;", []), ("one", ["one"]),
                           ("", []), ("a;", ["a"]),
                           ("randDouble ([0, 1) and [l, r)), shuffle; rng (global instance)",
                            ["randDouble ([0, 1) and [l, r)), shuffle", "rng (global instance)"]),
                           ("f [a; b]; g (x; [l, r)); h", ["f [a; b]", "g (x; [l, r))", "h"])]:
            with self.subTest(cell=cell):
                self.assertEqual(SITE.items(cell), want)

    def test_names(self):
        for target, want in [("02-Data Structures/001-dsu.hpp", "001-dsu"), ("08-Python/001-io.py", "001-io"),
                             ("08-Python/003-number_theory.py", "003-number_theory"), ("01-Core/19-poly.hpp", "19-poly"),
                             ("05-Mathematics/012-combinatorics_advanced.hpp", "012-combinatorics_advanced")]:
            self.assertEqual(SITE.page_name(target), want)
            self.assertEqual(pname(target), want)
        self.assertEqual(SITE.folder_slug("02-Data Structures"), "02-data-structures")
        self.assertEqual(SITE.folder_slug("01-Core"), "01-core")

    def test_repository_urls(self):
        self.assertIsNone(SITE.repository(self.root), "outside git")
        git(self.root, "init", "-q")
        self.assertIsNone(SITE.repository(self.root), "no origin")
        git(self.root, "remote", "add", "origin", "x")
        for url, want in [("git@github.com:u/r.git", "https://github.com/u/r"), ("https://github.com/u/r.git", REPO),
                          ("https://github.com/u/r", REPO), ("git@gitlab.example.org:g/s/p.git", "https://gitlab.example.org/g/s/p"),
                          ("https://user:token@github.com/u/r.git", REPO), ("ssh://git@github.com/u/r.git", REPO),
                          ("ssh://github.com/u/r", REPO), ("ssh://git@github.com:2222/u/r.git", REPO), ("ssh://git@ssh.github.com:443/u/r.git", REPO),
                          ("ssh://git@altssh.gitlab.com:443/g/p.git", "https://gitlab.com/g/p"), ("git@ssh.dev:u/r.git", "https://ssh.dev/u/r"),
                          ("ssh://user@git.example.org:22/g/s/p.git", "https://git.example.org/g/s/p"), ("http://github.com/u/r.git", None), ("/srv/r.git", None),
                          ("alice@example.org:g/p.git", "https://example.org/g/p"), ("github.com:u/r.git", REPO), ("https://github.com/u/r/", REPO),
                          ("https://github.com/u/r.git/", REPO), ("file:///srv/r.git", None)]:
            with self.subTest(url=url):
                git(self.root, "remote", "set-url", "origin", url)
                self.assertEqual(SITE.repository(self.root), want)
        bin = self.base / "ssh-bin"  # a host without a dot is an SSH alias, resolved as `ssh -G` prints it
        write(bin, {"ssh": '#!/bin/sh\n[ "$1 $2" = "-G --" ] || exit 9\necho user git\n[ "$3" = work ] && echo hostname ssh.github.com'
                           ' || echo "hostname $3"\n'})
        (bin / "ssh").chmod(0o755)
        (self.base / "no-ssh").mkdir()
        (self.base / "no-ssh/git").symlink_to(shutil.which("git"))
        for path, url, want in [(f"{bin}:{os.environ['PATH']}", "work:u/r.git", REPO), (f"{bin}:{os.environ['PATH']}", "ssh://git@work/u/r.git", REPO),
                                (f"{bin}:{os.environ['PATH']}", "git@other:u/r.git", "https://other/u/r"),
                                (str(self.base / "no-ssh"), "work:u/r.git", "https://work/u/r")]:
            with self.subTest(path=path, url=url), patch.dict(os.environ, {"PATH": path}):
                git(self.root, "remote", "set-url", "origin", url)
                self.assertEqual(SITE.repository(self.root), want)

    def test_changed_dates(self):
        self.assertEqual(SITE.changed(self.root), {})
        write(self.root, {"01-Core/a.hpp": "a\n", "02-Data Structures/b c.hpp": "b\n", "README.md": "r\n",
                          "09-Contest Testing/x.py": "x\n", "08-Python/01-x.py": "p\n"})
        git(self.root, "init", "-q")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "one", date="2020-01-02T03:04:05+00:00")
        write(self.root, {"01-Core/a.hpp": "a2\n", "README.md": "r2\n"})
        git(self.root, "commit", "-q", "-am", "two", date="2021-03-04T05:06:07+00:00")
        want = {"01-Core/a.hpp": "2021-03-04", "02-Data Structures/b c.hpp": "2020-01-02", "08-Python/01-x.py": "2020-01-02"}
        self.assertEqual(SITE.changed(self.root), want)
        for p, d in want.items():
            self.assertEqual(git(self.root, "log", "-1", "--format=%cs", "--", p).strip(), d)

U = "../001-dsu.hpp"  # the local link of the composed documents, from an evidence document of the fixture


class Composer:
    """Seeded random documents: `inline`, any run of the characters and constructs of inline text; `blocks`, every kind of
    block, nested up to three deep with any indentation and spacing. Each ends with two link definitions."""
    INLINE = ["*", "**", "_", "__", "***", "a", "b", " ", " ", "x_1", "`", "`c`", "`c `", "`` ` ``", "[", "]", "(u)", "](u)", "](<u v>)", '](u "t")',
              "[a](b_c)", "![i](p.png)", "[one]", "[two][]", "[x][one]", f"[l]({U})", "&", "&amp;", "&copy;", "&foo;", "\\", "\\*", "\\<", "\\[", "\\~", "~~",
              "~", "{", "}", "{#a}", "#", "|", "!", "https://e.org/a_b", " www.e.org ", "https://e.org/x.", ")", ".", ",", "é", "→", "≤", "\n", "\t\n", "\n2. ", "![x_1 *b*](p.png)", "-", "+",
              "1.", "=", ":", '"', "'", "  \n", "\\\n", " a@b.cd ", " x@2.0.0 ", " a@b.cd2 ", " mailto:a@b.cd ", " http://localhost:80/x ", "](u?a&region=1 'x\\|y `z` [q](r)')",
              "<https://e.org/?a&amp;b=1>", "((x))", "[l, r) ", "<doi:10.1/x_y>", "<https://e.org/`a`|b>", "a@b.cd", "www.e.org", "https://e.org",
              "](u(b 't')", "<a@b.cd>", "xmpp:"]
    TAGS, LESS = ["<b>", "</b>", '<i title="{a}">', '<b title="[x](y) `a` x|y *z*">', '<noscript>'], ["<T, N = 3>", "<", ">"]  # apart: a browser hides text in tags
    WORDS = ["alpha", "beta `c` d", "x_1 y", "e 1. f", "**B**", "a < b", "D<T, N = 3>", f"[l]({U})", "[one]", "#5 x"]
    RAW = ["\n<div>\nraw *x*\n</div>\n", "\n<details>\n<summary>S</summary>\n\nin **b** [l](u)\n\n- i\n\n</details>\n", "\n<!-- c -->\n", "\n<br>\n", "\n<!-- c\n\n# d -->\n",
           "\n<!-- c --> x *y*\n\nq", "\n<pre>\na *b*\n\n  # c\n</pre>\n", "\n<table>\n<tr><td>\n\n**t**\n\n- i\n\n</td></tr>\n</table>\n",
           "\n<div>a</div> x_y.z (b). <div>c</div>\n", "\n<hr> x.y <div>z</div>\n", "\n<details>\n<details>\nx\n</details>\n\n**b** [l](u)\n\n</details>\n",
           "\n<div>\n<pre>\na\n  b\n</pre>\n</div>\n", "\n<ul><li>a\n<li>b.c</ul>\n",
           '\n<a href="u">\n<div>a</div> b.c\n</a><hr>\n']
    FENCES = ["```cpp\nx\n  - y\n\nz\n```", "```\nopen", "~~~ c++ main.cpp\na\n```\nb\n~~~~", "```cpp title=main\n# x\n```"]

    def __init__(self, seed: int):
        self.rng = random.Random(seed)

    def inline(self) -> str:
        """No run of two or more backticks outside a code span, after which GitHub's parser misses later spans, no
        formula, box or `<!`, no run of four or more `*`, whose openers it forgets, and no address with two `@`, whose first
        part it counts for the second."""
        tokens = self.INLINE + self.rng.choice([self.TAGS, self.LESS, self.LESS])
        while True:
            text = "".join(self.rng.choice(tokens) for _ in range(self.rng.randint(1, 9)))
            spans = [0, *(k for span in code_pass(text) for k in span[:2]), len(text)]
            if not any("``" in text[a:b] for a, b in zip(spans[::2], spans[1::2])) and not re.search(r"(?s)\\\[.*\\\]|\\\(.*\\\)|^!!!|[*_]{4}|<!|@[\w./\\-]*@", text, re.M):
                return text + self.DEFINED

    DEFINED = "\n\n[one]: u1 'T one'\n[two]: <u 2>\n"

    def blocks(self) -> str:
        self.words, self.raw = (self.WORDS[:5], self.RAW) if self.rng.random() < .5 else (self.WORDS, self.RAW[2:3])
        while re.search(r"(?m)^[ >]*(?:2|10)\. +```", text := self.body(0, 4)):  # in a paragraph, a run of backticks as in `inline`
            pass
        return text + self.DEFINED

    def paragraph(self) -> str:
        return "\n".join(self.rng.choice(self.words) for _ in range(self.rng.choice([1, 1, 2])))

    def item(self, depth: int) -> str:
        rng, mark = self.rng, self.rng.choice(["- ", "- ", "* ", "1. ", "2. ", "1) ", "-  ", "10. ", "-", "- [ ] ", "- [x] "])
        lines, pad = self.body(depth + 1, rng.choice([1, 1, 2, 3])).split("\n"), " " * (len(mark) if rng.random() < .7 else 4)
        if mark == "-":
            lines, pad = ["", *lines] if rng.random() < .5 else [""], "  "
        elif "[" in mark:
            lines, pad = ["todo", *([""] + lines[1:] if lines[1:] else [])], "  "
        return "\n".join([mark + lines[0], *(pad + l if l else l for l in lines[1:])])

    def block(self, depth: int, first: bool) -> str:
        rng, kind = self.rng, 0 if first and self.rng.random() < .7 else self.rng.randrange(16)
        if 4 <= kind < 7 and depth < 3:
            return rng.choice(["\n", "\n\n"]).join(self.item(depth) for _ in range(rng.randint(1, 3)))
        if kind == 7:
            return rng.choice(self.FENCES)
        if kind == 8 and depth < 3:
            return "\n".join(("> " + l).rstrip() for l in self.body(depth + 1, 2).split("\n"))
        if kind == 9:
            return rng.choice(["## ", "# ", "### "]) + rng.choice(self.words + ["C#", "a ##", "a ## ", ""])
        if kind == 10:
            return "| h | k |\n|---|:-:|" + rng.choice(["\n| a `x\\|y` | " + rng.choice(self.words) + " |\n| 1 |", ""])
        if kind in (11, 12):
            return rng.choice(["    code\n     more\n\n    x", "---", "***", "- - -"])
        if kind == 13:
            return self.paragraph() + "\n" + rng.choice(["---", "===", "-"])
        return rng.choice(self.raw) if kind == 14 else self.paragraph()

    def body(self, depth: int, most: int) -> str:
        return "".join((self.rng.choice(["\n", "\n\n", "\n\n"]) if i else "") + self.block(depth, depth > 0 and not i) for i in range(most))


class Renderer(Base):
    """The rewritten documents against GitHub's own parser and Python-Markdown (each SKIP without it)."""

    def setUp(self):
        super().setUp()
        self.need_venv()

    def check_github(self, docs: dict[str, str]) -> None:
        """Each document, rewritten with its local links moved, shows in Python-Markdown the blocks, text, emphasis, code,
        links and images that GitHub's parser shows for the original, and its headings have the ids of their shown text; a
        document where that parser puts a link inside a link, which no browser shows, is left out."""
        link = lambda url, image: "moved/" + url if url.startswith("../") else url
        pages = github_html(list(docs.values()))
        nested = [bool(re.search(r"(?s)<a (?:(?!</a>).)*<a ", h)) for h in pages]
        self.assertLess(sum(nested), len(docs) / 100 + 1)
        docs, pages = {k: d for (k, d), n in zip(docs.items(), nested) if not n}, [h for h, n in zip(pages, nested) if not n]
        want = [Shown(h) for h in pages]
        new = [MD.rewrite(d, MD.heading_ids(d), {}, link) for d in docs.values()]
        got = pm_ids(new, "html")
        bad = []
        for (name, doc), text, w, h in zip(docs.items(), new, want, got):
            w.out = [(a, re.sub(r"<(a|img) \.\./", r"<\1 moved/../", b)) for a, b in w.out]
            g, ids = Shown(h).out, re.findall(r'<h[1-6][^>]*?\sid="([^"]*)"', h)
            if g != w.out or ids != unique([github_id(t) for t in w.heads]):
                at = next((i for i, (x, y) in enumerate(zip(w.out, g)) if x != y), min(len(w.out), len(g)))
                bad.append((len(doc), f"{name}: GitHub {w.out[at:at + 2]}, site {g[at:at + 2]}, ids {ids}, headings {w.heads}"
                            + (f"\n{doc!r}\n{text!r}" if len(doc) < 2000 else "")))
        self.assertFalse(bad, f"{len(bad)} of {len(docs)} differ from GitHub (seed {SEED}); " + min(bad)[1] if bad else "")

    def test_forms_as_on_github(self):
        """Each form alone, among them every one an earlier generator misread."""
        self.check_github({f"form {i}": d for i, d in enumerate([
            f"T [a]({U})\n---\n\nU\n===\nx\n", f"> ## Q\n>\n> [a]({U})\n> lazy\nmore [b]({U})\n", f"- ## I\n- b [a]({U})\n\n    ## J\n",
            f'[a]({U} "t") [a[0]]({U}) [w](https://e.org/x_(y(z))_(b))\n', f"[a]({U}\n\"t\") z\n", f"[a][r] [r] [R][] [a]\n[r] [x][no]\n\n[r]:\n  {U}\n  'two lines'\n",
            f"p\n\n    [a]({U})\n\n    # no\n\n[b]({U})\n", f"a `b\n[c]({U}) d` [e]({U})\n", f"  ```\n  # no [a]({U})\n  ```\n\n## Yes\n",
            f"> ```\n> # no [a]({U})\n> ```\n\n## Yes\n", f"- a\n\n    ```\n    # no [a]({U})\n    ```\n\n## Yes\n", f"[a\nb]({U}) c\n", f"a\n***\n[b]({U})\n",
            "<hr>\n\n## Yes\n", f"![i]({U}) [![i]({U})](https://e.org)\n", "```\nx\n  ```\n## Open\n", f"## [a]({U}) {{b}} `c`\n",
            f"<details>\n<summary>s</summary>\n\n## yes\n\n**b** [a]({U})\n\n</details>\n\n## Yes\n",
            "| a | b |\n|---|---|\n| `x\\|y` | z\\|w |\n", "`O((m/log(m))*log(m))` O((m/log(m))*log(m)) and O(sqrt(m)*log(m)^2)\n", "operator*, inverse, a operator*\n",
            "3. a\n4. b\n\n- c\n\n1. d\n", "- a\n- \n- c\n", "- a\n-\n- b\n\n2.\n", "## C#\n\n## a ## \n", "p\n| a |\n|---|\n| b |\n", "- p\n  | a |\n  |---|\n  | b |\n",
            "- ```\n  x\n  ```\n", "- a\n---\nb\n", "\\<b\\> a\\~b \\\" \\, \\: c\\\nd\n", "[a]: X\n[a]: Y\n\n[a]\n", "[a] [b] [c]\n\n[b]: X (t)\n[c]: Y\n",
            "T\\<int> x\n", "# a \\\n", "# ![alt](p.png) b\n", "# x\n\n# x\n\n# x-1\n", "a\nb\n---\nc\n", "### See [a][b]\n\n[b]: u\n", "`c\n    >\n# H\n",
            "see https://e.org/a_b, www.e.org. and <https://e.org/{a}>\n", "```cpp title=main\n# x\n```\n\n```cpp:main.cpp\ny\n````\nz\n", "- [ ] a\n- [x] b\n  - [ ] c\n",
            ">\t\tfoo\n\n-\t\tbar\n\n1.\tx\n\n\ty\n\t- z\n", "ftp://a.b/c, (www.e.org/x_(y)) <title> <TextArea> </b c>\n", "<title>\nx\n</title>\n",
            "a\n\n    \u00a0\n\nb\n", "a*→*b a**≤**b **×**a **a→**b\n", f"<!-- c --> [a]({U}) **b**\n", "<?p x ?> **a**\n", "- a\n  <!-- x\n  # y -->\n- b\n",
            "- <pre>\n  a *b*\n\n  # c\n  </pre>\n  d\n", "a `b\n2. c` d\n", "![a<b>c</b>](p) ![seg_tree](p) ![&amp;](u) ![a \\* b](u) ![a ![b *c*](u) `f`](v)\n",
            "a\t\nb  \t\nc \t  \nd\n", "[r]: u\n---\n", "| [a](u) *c* | d |\n|:-:|--:|\n\n- | a |\n  |---|\n", "> - [ ] t\n\n- - [x] t\n\n1) [ ] u\n", '<a href="foo  \nbar">x</a>\n',
            "<!X y> **b**\n", "<div>\nraw *x*\n</div>\ny *z*\n", "<pretty>\n*a*\n</pretty>\n", "- a\n\n<!-- c -->\n\n- b\n", "a <!-- b\nc --> d <!--> e\n", "a\n    <!-- c -->\nb\n", "~~~.{#a}`` ` ``}\nx\n", "[one][\\\nx]\n\n[one]: u\n", "- a <pre>\n  b `c\n  d`\n  *e*</pre>\n", "~~a ~b~~ c~~\n\n[one]:,\\\nx [one]\n", "a\n    <pre>\n*b*\n    <div>\n*c*\n", "<script>\n<b>x</b> y\n</script>\n",
            "<details><summary>S</summary>\n\n- a\n\n  <details><summary>T</summary>\n\n  x\n\n  </details>\n\n- b\n\n</details>\n\n## end\n",
            '[x](https://e.org/?a=1&region=us) [y][r] [t](u "a &copy=2 &copy; \\" z")\n\n[r]: https://e.org/?a&timestamp=1 \'a&reg b\'\n',
            "<pre>a\n b</pre> x.y\n\nn\n", "<section>a</section> x.y\n", "<caption>x</caption> *y*\n", "<div>\n<https://e.org> <b, c> d\n</div>\n", "a\n\n<div id=\"foo\"\n*hi*\n", "<ul><li>a</li></ul> x.y\n", "<hr> x.y\n\nn\n", "<div>\n<div>a</div>\n\n*b*\n\n</div>\n",
            "<details>\n<summary>S</summary>\n<details><summary>T</summary>x</details>\n\n## H\n\nsee [x](u.md)\n\n</details>\n\n*z*\n",
            "<table><tr><td><pre>\nif x:\n    y\n</pre>\n</td></tr></table>\n", "<div>\n<pre>\na\n  b\n\nc *d*\n</pre>\n</div>\n",
            '| h |\n|---|\n| [a](u "x\\|y") <b title="x\\|y">c</b> |\n', '[a](u "x `y` [q](r) *s*") <b title="[x](y) `a`">c</b> <img alt="*x* `y`" src="p">\n',
            "x@2.0.0 u@127.0.0.1 a@b.cd\u00e9 a@b.cd. a_b@c.de mailto:a@b.cd xmpp:a@b.cd/x/y q xmailto:a@b.cd a@b.cd@e.f (mailto:a@b.cd)\n",
            "http://localhost:8000/x http://_a.b http://\u00e9.b https://a_b http://a.b.c_d/ http://\n", "<https://e.org/?a&amp;b=1> <mailto:a@b.cd> <a@b.cd>\n",
            "<title> *x*\n", "a\n<col>\n*b*\n\nc\n", "<link>\n\n*c*\n", ">\t-\t\tfoo\n", ">\t-\tfoo\n>\n>      bar\n", "-\t-\t\tfoo\n\n\t\tbar\n", "1.\t>\t\tx\n",
            "text  <!-- c -->\nnext  <!-- c --> <!-- d -->\nlast <!-- c -->  \nend\n", "<object>x</object> *x*\n", "a\n<video>x</video> *x*\n",
            "!<!-- c -->[t](u) `c`<!-- c -->`c`\n", "<div>&nbsp;a&nbsp;</div>\n&nbsp;b.c\n", "[a](<u\u00a0v>) [b](u\u3000v)\n", "a\n|-|-|\nc\n|-|\nd\n",
            "- [ ] \n- [x] a\n", "-\n  \n  a\n", "-\n \n  a\n", "[a](u" + "(" * 31 + "x" + ")" * 31 + ")\n", "[\\!]\n\n[\\!]: u\n", "# a #\n\n# #\n\n## \\#\n\n#\ta\t#\t\n",
            "<div>\n!!! note Some title.\n</div>\n\n!!! note Some title.\n    *x*\n\n??? what does [x](a.hpp) do?\n",
            "Range [l, r) <doi:10.1/x> [<foo:bar>] [<mailto:a@b.cd>] [<https://e.org/`a`>] [<https://e.org/$x$>\n", "| h |\n|---|\n| [<https://e.org/x\\|y>] |\n",
            "_a@b.cd, c@d.ef_ __a@b.cd__ _a@b.cd._ _see www.e.org_ x\n", "_x@e.org_\n", "www.e.org\u00e9x_1 www.\u00e9 http://e\u00e9_x.b_c\n", "_https://e.org_\n", "_see www.e.org_\n", "www.\n", "www.a_\n", "http://a_\n",
            '<a href="u">\n<h2>a</h2> b.c\n</a>\n'.replace("h2", "section"), '<span>\n<div>a</div> b.c\n</span>\n', '<a href="u">\n<hr> b.c\n</a>\n',
            '[r] [s] [a](u(b "t") [a](u(b(c "t") [a](u(b)c [a](u(b\n) x\n\n[r]: https://e.org/a(b\n[s]: a((b \'t\'\n', "[a](u" + "(" * 32 + "x" + ")" * 32 + ") [a](u" + "(" * 33 + "x" + ")" * 33 + ")\n",
            "[" + "a" * 1000 + "] [" + "b" * 1001 + "]\n\n[" + "a" * 1000 + "]: u\n\n[" + "b" * 1001 + "]: u\n",
            "WWW.a.b HTTP://a.b www. a www..b x www.a._b x www.-a x xhttp://a.b 1http://a.b\n", "a\\@b.cd a&#64;b.cd a\\.b@c.d <foo\\+@bar.example.com>\n",
            "1mailto:a@b.cd _mailto:a@b.cd .mailto:a@b.cd -xmpp:a@b.cd xmpp:mailto:a@b.cd a:a@b.cd /a@b.cd XMPP:a@b.cd MAILTO:a@b.cd\n",
            "xmpp:a@b.cd/ xmpp:a@b.cd/x- xmpp:a@b/c.d xmpp:a@b.cd/x/ mailto:a@b.cd/x xmpp:a@b.cd/x/y q\n",
            "<img src='a'>\n\n<img src='b'>\n\n<!-- c -->\n\n<a href='u'><img src='c'></a>\n\nx\n\n<img src='d'>\n", "- <img src='a'>\n\n  <img src='b'>\n- <img src='c'>\n\n<img src='d'>\n",
            "<p>a</p>\nb <div>\n<hr> x_y.z (b)\n</div>\n", "<p align='center'>\n  <img src='a'>\n\n  <img src='b'>\n</p>\n\n<img src='c'>\n",
            "<picture>\n<source srcset='a'>\n<img src='a'>\n</picture>\n\n<img src='b'>\n", "See https://my_site.com.\n", "See https://my_site.com. x\n",
            "[r]\n\n[r]: v\n\"t\" x\n", "\u3000a\n\n# \u00a0b\n", "https://e.org/a\u3000b https://e.org/x&sup2; https://e.org/x&amp;\n", "<a@b.c_> <a@b..c> <a@b-c.d>\n",
            "[" + "\u00e9" * 501 + "] [" + "\\!" * 501 + "] [" + "\u00e9" * 500 + "]\n\n[" + "\u00e9" * 501 + "]: u\n\n[" + "\\!" * 501 + "]: u\n\n[" + "\u00e9" * 500 + "]: u\n",
            "www.e.org\\x_1 www.e\\.org/x a@b.cd+a@b.cd\n", "- >\n\n\n  x\n", "- >\n\n  x\n", "|\n|-|\nx\n", "| a |\n|-|\n|\nb\n", "| a |\n|-|\n||\nb\n",
            "<table>\n<tr><td>\n\n## x\n\n- a\n\n</td></tr>\n</table>\n", "# a\u0300 x²½ ![i](c) y\n"])})

    def test_inline_as_on_github(self):
        compose = Composer(SEED)
        self.check_github({f"inline {i}": compose.inline() for i in range({"quick": 1500, "full": 8000}.get(MODE, 100 * ROUNDS))})

    def test_blocks_as_on_github(self):
        compose = Composer(SEED)
        self.check_github({f"blocks {i}": compose.blocks() for i in range({"quick": 500, "full": 3000}.get(MODE, 40 * ROUNDS))})

    def test_math_and_boxes(self):
        """What GitHub does not have: formulas keep every character and hold no link, code or heading, and boxes hold
        Markdown, nested ones included."""
        link = f"[l]({U})"
        docs = [f"see $c{link}_a*b*$ and {link} \\(c_1 {link}\\) \\$ {link}$\n", f"$$\n# no {link}\n$$\n\n\\[\n# no\n\\]\n\n\\begin{{align}}\na_1 &= b\n\\end{{align}}\n\n## Yes\n",
                f'!!! note "T"\n    ## A\n\n    - x\n      - {link}\n\n    ??? tip\n        ```cpp\n        # no\n        ```\n\n## B\n', "| $\\|a\\|$ | $\\\\|x\\\\|$ |\n|---|---|\n| 1 | $a|b$ |\n",
                f'!!! note "see {link} and *b*"\n    x\n\n??? "{link}"\n    y\n\n???+ tip more\n    z\n\n!!! note Some {link}\n    *w*\n\n???{link}\n\n!!!\tnote\n    v\n']
        new = [MD.rewrite(d, MD.heading_ids(d), {}, lambda url, image: "moved") for d in docs]
        inline, display, box, table, titles = html_ = pm_ids(new, "html")
        shown = lambda h: [html.unescape(x) for x in re.findall(r'class="arithmatex">(.*?)</(?:span|div)>', h, re.S)]
        self.assertEqual(shown(inline), [f"\\(c{link}_a*b*\\)", f"\\(c_1 {link}\\)"])
        self.assertEqual(inline.count('href="moved"'), 2, inline)
        self.assertEqual([x.split() for x in shown(display)], [["\\[", "#", "no", *link.split(), "\\]"], ["\\[", "#", "no", "\\]"],
                                                                 ["\\[\\begin{align}", "a_1", "&=", "b", "\\end{align}\\]"]])
        self.assertEqual(shown(table), ["\\(|a|\\)", "\\(\\|x\\|\\)"])  # the pipe of the last one ends its cell
        self.assertEqual([re.findall(r'<h\d id="([^"]*)"', h) for h in html_], [[], ["yes"], ["a", "b"], [], []])
        self.assertRegex(titles, r'(?s)<p class="admonition-title">see <a href="moved">l</a> and <em>b</em></p>\s*<p>x</p>.*<summary><a href="moved">l</a></summary>'
                                 r'\s*<p>y</p>.*<details class="tip more" open="open">.*<p>z</p>.*<p>&#33;!! note Some <a href="moved">l</a>\s*<em>w</em></p>'
                                 r'\s*<p>&#63;\?\?<a href="moved">l</a></p>\s*<div class="admonition note">.*<p>v</p>')
        self.assertRegex(box, r'(?s)<div class="admonition note">\s*<p class="admonition-title">T</p>\s*<h2 id="a">.*<ul>\s*<li>x\s*<ul>\s*<li><a href="moved">l</a></li>'
                              r'.*<details class="tip">.*# no.*</details>\s*</div>\s*<h2 id="b">')


class Fixture(Base):
    def setUp(self):
        super().setUp()
        fixture(self.root)

    def site(self, repo=REPO, files=True):
        """A site of the fixture and its files, the pages as `readable` gives them."""
        s = SITE.Site(self.root, repo)
        self.raw = s.files() if files else {}
        return s, {k: readable(v) for k, v in self.raw.items()}

    def pages(self) -> dict[str, str]:
        """The pages of the last `site()` as generated."""
        return {k[5:]: v for k, v in self.raw.items() if k.endswith(".md")}

    def test_site_pages_targets(self):
        s, _ = self.site(files=False)
        self.assertEqual(s.pages, PAGES)
        self.assertEqual(list(s.pages), [t for t in s.rows if t in PAGES], "inventory order")
        want = dict(PAGES)
        for t, p in PAGES.items():
            f = t.split("/")[0]
            want[f"{f}/Docs/{pname(t)}.md"] = want[f"{ARTICLES}/{f}/{pname(t)}.md"] = p
        for f in ("01-Core", "02-Data Structures", "03-Geometry", "08-Python"):
            want[f] = want[f"{f}/00-index.md"] = want[f"{ARTICLES}/{f}/00-index.md"] = f"{fslug(f)}/index.md"
        want.update({f"{f}/Docs/00-notes.md": p for f, p in NOTES.items()})
        self.assertEqual(s.targets, want)
        self.assertEqual(s.folders, ["01-Core", "02-Data Structures", "03-Geometry", "08-Python"])

    def test_href_and_link(self):
        for repo in (REPO, None):
            s, _ = self.site(repo)
            page = "02-data-structures/001-dsu.md"
            gh = lambda kind, p, a="": f"{REPO}/{kind}/master/{quote(p)}" + (f"#{a}" if a else "") if repo else None
            cases = [("02-Data Structures/001-dsu.hpp", "index.md", "", "02-data-structures/001-dsu.md"),
                     ("02-Data Structures/001-dsu.hpp", page, "dsu-1", "001-dsu.md#dsu-1"),
                     ("01-Core/05-thing.hpp", page, "", "../01-core/05-thing.md"),
                     ("02-Data Structures/001-dsu.hpp", page, "nope", gh("blob", "02-Data Structures/001-dsu.hpp", "nope")),
                     ("02-Data Structures/04-missing.hpp", page, "", None), ("02-Data Structures", "index.md", "",
                                                                             "02-data-structures/index.md"),
                     ("01-Core/Docs/00-notes.md", page, "shared", "../01-core/notes.md#shared"),
                     ("96-Local Testing", page, "", gh("tree", "96-Local Testing")),
                     ("96-Local Testing/02-Data Structures/001-dsu_tester.py", page, "L3",
                      gh("blob", "96-Local Testing/02-Data Structures/001-dsu_tester.py", "L3")),
                     ("01-Core/Docs/00-sources.md", page, "", gh("blob", "01-Core/Docs/00-sources.md")),
                     ("../outside.md", page, "", None), (str(self.root / "01-Core/01-template.hpp"), page, "", None),
                     ("/etc", page, "", None)]
            for target, frm, anchor, want in cases:
                with self.subTest(repo=repo, target=target, anchor=anchor):
                    self.assertEqual(s.href(target, frm, anchor), want)
            self.assertEqual(s.link("lbl", "02-Data Structures/04-missing.hpp", page), "lbl")
            self.assertEqual(s.link("lbl", "02-Data Structures/02-adv.hpp", page), "[lbl](02-adv.md)")
            self.assertEqual(s.link("lbl", "01-Core/Docs/00-sources.md", page),
                             f"[lbl]({REPO}/blob/master/01-Core/Docs/00-sources.md)" if repo else "lbl")

    def test_relink_cases(self):
        src, page = "02-Data Structures/Docs/001-dsu.md", "02-data-structures/001-dsu.md"
        absolute = str(self.root / "01-Core/01-template.hpp")
        for repo in (REPO, None):
            s, _ = self.site(repo)
            gh = lambda kind, p, a, label: f"[{label}]({REPO}/{kind}/master/{quote(p)}{'#' + a if a else ''})" if repo else label
            cases = [
                (src, page, "[a](../02-adv.hpp)", "[a](02-adv.md)"),
                (src, page, "[a](02-adv.md#contracts)", "[a](02-adv.md#contracts)"),
                (src, page, "[a](#limits-and-handoffs)", "[a](001-dsu.md#limits-and-handoffs)"),
                (src, page, "[a](#dsu-1)", "[a](001-dsu.md#dsu-1)"), (src, page, "[a](<00-notes.md>)", "[a](notes.md)"),
                (src, page, "[a](../../01-Core/05-thing.hpp)", "[a](../01-core/05-thing.md)"),
                (src, page, "[a](../../02-Data%20Structures/001-dsu.hpp)", "[a](001-dsu.md)"),
                (src, page, "[a](<../../02-Data Structures/02-adv.hpp#L1>)", gh("blob", "02-Data Structures/02-adv.hpp", "L1", "a")),
                (src, page, "[a](https://x.org/a.md) [m](mailto:a@b.c)", "[a](https://x.org/a.md) [m](mailto:a@b.c)"),
                (src, page, "`[a](../001-dsu.hpp)` ``x [b](../001-dsu.hpp) ` x``", "`[a](../001-dsu.hpp)` ``x [b](../001-dsu.hpp) ` x``"),
                (src, page, "`[a](../001-dsu.hpp)` and [b](../001-dsu.hpp)", "`[a](../001-dsu.hpp)` and [b](001-dsu.md)"),
                (src, page, "[`DSU::findSet`](../001-dsu.hpp)", "[`DSU::findSet`](001-dsu.md)"),
                (src, page, "[a](../nothere.hpp)", "a"), (src, page, "[a](..) [b](../)", "[a](index.md) [b](index.md)"),
                (src, page, "[a](../00-index.md#advanced)", "[a](index.md#advanced)"),
                (src, page, "[a](../00-index.md#nope)", gh("blob", "02-Data Structures/00-index.md", "nope", "a")),
                (src, page, "[a](../../96-Local%20Testing/02-Data%20Structures/001-dsu_tester.py)",
                 gh("blob", "96-Local Testing/02-Data Structures/001-dsu_tester.py", "", "a")),
                (src, page, "[a](<../../96-Local Testing/>)", gh("tree", "96-Local Testing", "", "a")),
                (src, page, "[a](../../../outside.md)", "a"), (src, page, f"[a]({absolute})", "a"), (src, page, "[a](/etc)", "a"),
                (src, page, "```\n[a](../001-dsu.hpp)\n```\n[b](../001-dsu.hpp)", "```\n[a](../001-dsu.hpp)\n```\n\n[b](001-dsu.md)"),
                (src, page, "~~~~\n```\n[a](x)\n~~~\n[b](y)\n~~~~\n[c](..)", "````\n```\n[a](x)\n~~~\n[b](y)\n````\n\n[c](index.md)"),
                (f"{ARTICLES}/02-Data Structures/001-dsu.md", page,
                 "[a](<../../../02-Data Structures/Docs/001-dsu.md#contracts>) [b](#overview)",
                 "[a](001-dsu.md#contracts) [b](001-dsu.md#overview)"),
                ("02-Data Structures/00-index.md", "02-data-structures/index.md",
                 "[n](Docs/00-notes.md) [e](Docs/001-dsu.md) [s](Docs/00-sources.md)", "[n](notes.md) [e](001-dsu.md) s"),
                ("01-Core/Docs/05-thing.md", "01-core/05-thing.md", "[x](../../02-Data%20Structures/Docs/001-dsu.md#dsu)",
                 "[x](../02-data-structures/001-dsu.md#dsu)"),
                (src, page, "[a](../02-adv.hpp?plain=1#L1)", f"[a]({REPO}/blob/master/02-Data%20Structures/02-adv.hpp?plain=1#L1)" if repo else "a"),
                (src, page, "[a](../../) [b](../02-adv.hpp?plain=1)", f"[a]({REPO}/tree/master) [b](02-adv.md)" if repo else "a [b](02-adv.md)"),
                (src, page, "[a](../../96-Local%20Testing/x%23y.md)", "a"),
                ("01-Core/00-index.md", "01-core/index.md", "[s](Docs/00-sources.md)", gh("blob", "01-Core/Docs/00-sources.md", "", "s")),
                (src, page, "Vertices `[0, n)` and [a](../02-adv.hpp).", "Vertices `[0, n)` and [a](02-adv.md)."),
                (src, page, "\\`[a](../001-dsu.hpp)\\` and `\\`[b](../001-dsu.hpp)` `c\\` [d](..)`", "`[a](001-dsu.md)` and "
                 "`\\`[b](001-dsu.md)` `c` [d](index.md)`"),  # no escapes inside a code span: `\\` is one
            ]
            for source, frm, text, want in cases:
                with self.subTest(repo=repo, text=text):
                    self.assertEqual(readable(s.relink(text, source, frm)), want)

    def test_first_definition_counts(self):
        """Regression (SUP08): a definition inside a copied section hid the document's first one of that id."""
        path = self.root / "02-Data Structures/Docs/001-dsu.md"
        path.write_text(path.read_text().replace("## Contracts\n", "[dup]: https://first.org\n\n## Contracts\n\nsee [dup]\n\n[dup]: https://second.org\n", 1))
        self.assertIn("see [dup](https://first.org)", self.site()[1]["docs/02-data-structures/001-dsu.md"])

    def test_overview_pages(self):
        s, files = self.site()
        links = {"02-Data Structures/001-dsu.hpp": "001-dsu.html", "02-Data Structures/02-adv.hpp": "02-adv.html",
                 "02-Data Structures/03-red.hpp": "03-red.html", "01-Core/05-thing.hpp": "../01-core/05-thing.html",
                 "01-Core/03-barrett.hpp": "../01-core/03-barrett.html"}
        links = {t: u for t, u in links.items() if t in PAGES}
        chart = DEPS.chart(DEPS.headers(self.root), "02-Data Structures", links)
        self.assertEqual(chart.count("\n  click "), len(links))
        ds = ("# 02 Data Structures\n\nScope: DS fixture; notes in [00-notes.md](notes.md), sources and "
              "[Core](../01-core/index.md).\n\n[Folder notes](notes.md): contracts and ownership rules shared by the folder's "
              "headers.\n\n## Include Chart\n\nArrows point from a header to the headers it includes; the template is left "
              f"out, and a header opens its page.\n\n```mermaid\n{chart}\n```\n\n## Basic\n\n| Header | Tier | Operations | Status |\n| --- | --- | --- | --- |\n"
              "| [`001-dsu.hpp`](001-dsu.md) | Basic | DSU: findSet, uniteSets; groups (sorted; stable); makeSet | verified; "
              "[evidence](001-dsu.md) |\n| [`03-red.hpp`](03-red.md) | Esoteric | Red: mul | verified |\n\n## Advanced\n\n"
              "| Header | Tier | Operations | Status |\n| --- | --- | --- | --- |\n| [`02-adv.hpp`](02-adv.md) | Advanced | Adv: q | in-progress |\n"
              "| `04-missing.hpp` | Advanced | M: r | planned |\n")
        self.assertEqual(files["docs/02-data-structures/index.md"], ds)
        names = dict(re.findall(r'(n\d+)\["([^"]+)"\]', chart))
        edges = {(names[a], names[b]) for a, b in re.findall(r"(n\d+) --> (n\d+)", chart)}
        self.assertEqual(edges, {("02-adv.hpp", "001-dsu.hpp"), ("02-adv.hpp", "05-thing.hpp"), ("03-red.hpp", "03-barrett.hpp")})
        core = files["docs/01-core/index.md"]
        self.assertIn("\n\n## Arithmetic\n\n| Header | Basic | Operations | Status |\n| --- | --- | --- | --- |\n| [`01-template.hpp`](01-template.md) "
                      "| yes | macros: fi, se; chmin (a; b) | verified; [01-template.md](01-template.md) |\n", core)
        self.assertIn("| `07-planned.hpp` | no | Planned: q | planned |\n", core)
        self.assertIn(f"sources in [00-sources.md]({REPO}/blob/master/01-Core/Docs/00-sources.md).", core)
        self.assertNotIn("## Core", core)
        self.assertIn("```mermaid\n", core)
        geo = files["docs/03-geometry/index.md"]
        self.assertIn("## Include Chart\n\nEvery header of this folder includes only the template.\n\n## Basic", geo)
        self.assertNotIn("mermaid", geo)
        self.assertNotIn("notes", geo.lower())
        py = files["docs/08-python/index.md"]
        self.assertNotIn("## Include Chart", py)
        self.assertIn("## Basic\n\n| Module | Tier | Operations | Status |\n| --- | --- | --- | --- |\n| [`01-x.py`](01-x.md) | Basic | readInts; "
                      "Fast: read, write | planned; pyrival |\n| `02-y.py` | Advanced | y | planned |\n", py)
        self.assertEqual(files["docs/02-data-structures/notes.md"], "# 02 Data Structures — notes\n\n## Rules\n\n- See "
                         "[dsu](001-dsu.md) and [core notes](../01-core/notes.md#shared).\n")
        self.assertIn("[DS](../02-data-structures/index.md#advanced)", files["docs/01-core/notes.md"])

    def test_anchors_per_source(self):
        """A heading id on a page belongs to the document it was copied from: an anchored link into a copied document
        lands on the page id its own heading got; a link to any other target uses the page's ids."""
        art = self.root / ARTICLES / "02-Data Structures/001-dsu.md"
        art.write_text(ARTICLE + "\n### DSU\n\nArticle DSU: [own](#dsu), [evidence](<../../../02-Data Structures/Docs/001-dsu.md#dsu>), "
                       "[tests](<../../../02-Data Structures/Docs/001-dsu.md#tests>), [header](<../../../02-Data Structures/001-dsu.hpp#dsu>).\n")
        for repo in (REPO, None):
            s, files = self.site(repo)
            dsu = files["docs/02-data-structures/001-dsu.md"]
            ids = written_ids(self.pages()["02-data-structures/001-dsu.md"])
            self.assertEqual(line_ids(self.pages()["02-data-structures/001-dsu.md"], True), ids)
            at = {v: k for k, v in ids.items()}
            self.assertEqual([dsu.split("\n")[at[i]] for i in ("dsu", "dsu-1", "dsu-2")], ["### DSU"] * 3)
            self.assertLess(at["dsu"], at["contracts"], "the article's DSU comes first and takes `dsu`")
            tests = f"[tests]({REPO}/blob/master/02-Data%20Structures/Docs/001-dsu.md#tests)" if repo else "tests"
            self.assertIn(f"Article DSU: [own](001-dsu.md#dsu), [evidence](001-dsu.md#dsu-1), {tests}, [header](001-dsu.md#dsu).", dsu)
            self.assertIn("[second](001-dsu.md#dsu-2)", dsu, "the evidence's own #dsu-1")
            self.assertIn("[DSU contracts](../02-data-structures/001-dsu.md#dsu-1)", files["docs/01-core/05-thing.md"])
            self.assertIn("[DSU](001-dsu.md#dsu-1)", files["docs/02-data-structures/02-adv.md"])
            self.assertEqual(s.ids["02-data-structures/001-dsu.md"], {
                f"{ARTICLES}/02-Data Structures/001-dsu.md": {"overview": "overview", "dsu": "dsu"},
                "02-Data Structures/Docs/001-dsu.md": {"contracts": "contracts", "dsu": "dsu-1", "dsu-1": "dsu-2",
                                                      "limits-and-handoffs": "limits-and-handoffs", "sources": "sources"}})
            self.assertEqual(s.ids["02-data-structures/03-red.md"], {"02-Data Structures/Docs/03-red.md": {}}, "no evidence file")
            pages = self.pages()
            self.assertGreaterEqual(self.check_copied_links(pages, repo, self.root, list(PAGES), FOLDERS), 6)
            self.check_links(pages, repo, self.root)

    def test_folder_article(self):
        """Articles/<NN-Folder>/00-index.md: merged without its title after the scope and notes link, before the include
        chart; relinked relative to itself; its anchors map per source; not an orphan."""
        before = {repo: self.site(repo)[1] for repo in (REPO, None)}
        art = f"{ARTICLES}/02-Data Structures"
        write(self.root, {f"{art}/00-index.md": "# Data structures guide\n\nStart with [the DSU](<../../../02-Data Structures/001-dsu.hpp>)"
                          " and [usage](#usage).\n\n## Usage\n\nPick by [contracts](<../../../02-Data Structures/Docs/001-dsu.md#contracts>);"
                          " ![fig](fig.png).\n", f"{art}/fig.png": "PNG",
                          f"{ARTICLES}/08-Python/00-index.md": "# Python guide\n\n## Python usage\n\nSee [x](../../../08-Python/01-x.py).\n",
                          f"{ARTICLES}/03-Geometry/00-index.md": "# Only a title\n"})
        notes = self.root / "02-Data Structures/Docs/00-notes.md"
        notes.write_text(notes.read_text() + "- [guide](<../../98-Team Notebook/Articles/02-Data Structures/00-index.md#usage>), "
                         "[top](<../../98-Team Notebook/Articles/02-Data Structures/00-index.md>).\n")
        for repo in (REPO, None):
            s, files = self.site(repo)
            body = "Start with [the DSU](001-dsu.md) and [usage](index.md#usage).\n\n## Usage\n\nPick by [contracts](001-dsu.md#contracts); ![fig](fig.png)."
            ds = before[repo]["docs/02-data-structures/index.md"]
            self.assertIn("headers.\n\n## Include Chart", ds)
            self.assertEqual(files["docs/02-data-structures/index.md"], ds.replace("headers.\n\n## Include Chart", f"headers.\n\n{body}\n\n## Include Chart"))
            self.assertTrue(files["docs/08-python/index.md"].startswith("# 08 Python\n\nScope: Python fixture.\n\n## Python usage\n\n"
                                                                     "See [x](01-x.md).\n\n## Basic\n\n| Module |"))
            self.assertEqual(files["docs/03-geometry/index.md"], before[repo]["docs/03-geometry/index.md"], "a title-only article adds nothing")
            self.assertIn("- [guide](index.md#usage), [top](index.md).", files["docs/02-data-structures/notes.md"])
            self.assertEqual(s.ids["02-data-structures/index.md"][f"{art}/00-index.md"], {"usage": "usage"})
            self.assertEqual(s.assets, {f"{art}/fig.png": "02-data-structures/fig.png"})
            pages = self.pages()
            for p, text in pages.items():
                self.assertEqual(md_violations(text), [], p)
            self.check_links(pages, repo, self.root, assets={"02-data-structures/fig.png"})
            self.assertGreaterEqual(self.check_copied_links(pages, repo, self.root, list(PAGES), FOLDERS), 2)

    def test_inventory_anchor_beside_folder_article(self):
        """Regression (SUP08): the inventory's topic headings carry their source line, so a link to `00-index.md#basic`
        lands on the topic heading (page id `basic-1`), not on a folder-article heading `## Basic` (page id `basic`)."""
        write(self.root, {f"{ARTICLES}/02-Data Structures/00-index.md": "# Guide\n\n## Basic\n\nStart here.\n"})
        notes = self.root / "02-Data Structures/Docs/00-notes.md"
        notes.write_text(notes.read_text() + "- [tier](../00-index.md#basic), "
                         "[article](<../../98-Team Notebook/Articles/02-Data Structures/00-index.md#basic>).\n")
        _, files = self.site()
        ov = files["docs/02-data-structures/index.md"]
        ids = written_ids(self.pages()["02-data-structures/index.md"])
        tier = next(k for k in ids if ov.split("\n")[k + 2].startswith("| Header |"))
        self.assertEqual((ids[tier], ov.split("\n")[tier]), ("basic-1", "## Basic"))
        self.assertIn("[article](index.md#basic)", files["docs/02-data-structures/notes.md"])
        self.assertIn("[tier](index.md#basic-1)", files["docs/02-data-structures/notes.md"])

    def test_header_complexity(self):
        write(self.root, {"02-Data Structures/02-adv.hpp": T + inc("001-dsu.hpp", "../01-Core/05-thing.hpp") +
                          "// S: O(n), Q: O(1), M: O(n)\n// q in [0, n).\nstruct Adv {\n    // T: O(log(n))\n    int q(int i,\n"
                          "          int d = {}) const { return i; }\n};\n",
                          "08-Python/01-x.py": 'S = """\n// T: O(1)\nint f() {}\n"""\n'})
        _, files = self.site()
        adv = files["docs/02-data-structures/02-adv.md"]
        self.assertIn("\n\n## Operations\n\n- Adv: q\n\n## Complexity\n\n- `struct Adv`: `S: O(n), Q: O(1), M: O(n)`\n"
                      "- `int q(int i, int d = {}) const`: `T: O(log(n))`\n\n## Contracts\n", adv)
        self.assertEqual(h2(adv), ["Operations", "Complexity", "Contracts", "Dependencies", "Tests", "Source"])
        for p in ("02-data-structures/001-dsu.md", "08-python/01-x.md", "01-core/05-thing.md"):
            self.assertNotIn("## Complexity", files["docs/" + p], p)

    def test_overview_cell_anchor_links(self):
        """An anchored link in an inventory cell is a site link like any other relinked text, on the first files()."""
        index = self.root / "02-Data Structures/00-index.md"
        index.write_text(index.read_text().replace("| Adv: q | in-progress |", "| Adv: q | in-progress; "
                                                   "[contracts](Docs/02-adv.md#contracts) |"))
        s = SITE.Site(self.root, None)
        first, second = s.files(), s.files()
        self.assertIn("| [`02-adv.hpp`](02-adv.md) | Advanced | Adv: q | in-progress; [contracts](02-adv.md#contracts) |\n",
                      first["docs/02-data-structures/index.md"])
        self.assertEqual(first, second, "files() depends on an earlier call")

    def test_header_page_dsu(self):
        for repo in (REPO, None):
            s, files = self.site(repo)
            page = files["docs/02-data-structures/001-dsu.md"]
            gh = lambda p: f"{REPO}/blob/master/{quote(p)}"
            facts = "[02 Data Structures](index.md) · Basic · Basic · verified · 3 lines" + (
                f" · [source]({gh('02-Data Structures/001-dsu.hpp')}) · [evidence]({gh('02-Data Structures/Docs/001-dsu.md')})"
                if repo else "")
            self.assertTrue(page.startswith(f'# 001-dsu.hpp\n\n{facts}\n\n```cpp\n#include "02-Data Structures/001-dsu.hpp"\n'
                                            "```\n\nCopy a name with everything it needs:\n\n```bash\npython3 '09-Contest Testing/10-grab.py' DSU\n```\n\n"
                                            "## Overview\n\nUnion by size"), page[:600])
            self.assertNotIn("DSU article title", page)
            self.assertIn("\n\n## Operations\n\n- DSU: findSet, uniteSets\n- groups (sorted; stable)\n- makeSet\n\n## Contracts", page)
            literal = ["`[code](../001-dsu.hpp)`", "``[two](../001-dsu.hpp) ` tick``", "[fenced](../001-dsu.hpp)",
                       "[tilde](../001-dsu.hpp)", "[web](https://cp-algorithms.com/x.html)", "[mail](mailto:a@b.c)",
                       "[KACTL](https://github.com/kactl/kactl/blob/main/content/data-structures/UnionFind.h)"]
            linked = ["[adv](02-adv.md)", "[its contracts](02-adv.md#contracts)", "[second](001-dsu.md#dsu-1)",
                      "[notes](notes.md)", "[core](../01-core/05-thing.md)", "[pct](001-dsu.md)", "[`DSU::findSet`](001-dsu.md)",
                      "[folder](index.md)", "[index](index.md#advanced)", "[again](001-dsu.md)",
                      "[the contracts](001-dsu.md#contracts)", "[this overview](001-dsu.md#overview)",
                      "[the advanced header](02-adv.md)", "[limits](001-dsu.md#limits-and-handoffs)"]
            github = {"line": gh("02-Data Structures/02-adv.hpp") + "#L1",
                      "bad anchor": gh("02-Data Structures/00-index.md") + "#nope",
                      "tester": gh("96-Local Testing/02-Data Structures/001-dsu_tester.py"),
                      "tests": f"{REPO}/tree/master/96-Local%20Testing", "geometry": gh("03-Geometry/001-point.hpp") + "#point"}
            for x in literal + linked + ([f"[{k}]({v})" for k, v in github.items()] if repo else []):
                self.assertIn(x, page)
            for label in ["gone", "escape", "absolute"] + ([] if repo else list(github)):
                self.assertIn(label, page)
                self.assertNotIn(f"[{label}](", page, label)
            for hidden in ("ignored", "hidden", "Not copied", "DSU article title"):
                self.assertNotIn(hidden, page)
            want = {"001-dsuhpp", "overview", "operations", "contracts", "dsu", "dsu-1", "dependencies", "limits-and-handoffs", "sources",
                    "tests", "source"}
            self.assertEqual(heading_ids(self.pages()["02-data-structures/001-dsu.md"]), want)
            tests = ["96-Local Testing/02-Data Structures/001-dsu_tester.cpp", "96-Local Testing/02-Data Structures/001-dsu_tester.py"]
            self.assertIn("## Tests\n\n" + "\n".join(f"- [`{t}`]({gh(t)})" if repo else f"- `{t}`" for t in tests) + "\n\n", page)
            self.assertTrue(page.endswith('## Source\n\n??? abstract "001-dsu.hpp, 3 lines"\n\n    ```cpp linenums="1"\n    #pragma once\n'
                                          '    #include "../01-Core/01-template.hpp"\n    struct DSU {};\n    ```\n'), page[-300:])
            self.assertIn("\n\n## Limits and Handoffs\n\n- Recursion-free; ", page)
            self.assertIn("\n\n## Sources\n\n- [KACTL]", page)

    def test_header_page_python(self):
        _, files = self.site()
        page = files["docs/08-python/01-x.md"]
        self.assertTrue(page.startswith(f"# 01-x.py\n\n[08 Python](index.md) · Basic · Basic · planned · 7 lines · [source]({REPO}/"
                                        f"blob/master/08-Python/01-x.py) · [evidence]({REPO}/blob/master/08-Python/Docs/01-x.md)"
                                        "\n\n## Operations\n\n- readInts\n- Fast: read, write\n\n## Contracts\n\n- readInts "
                                        "returns [ints](01-x.md).\n\n## Source\n\n"), page)
        self.assertNotIn("#include", page)
        self.assertTrue(page.endswith('??? abstract "01-x.py, 7 lines"\n\n    `````python linenums="1"\n    DOC = """\n    ````\n    """\n'
                                      '\n\n    def readInts():\n        return 1\n    `````\n'), page[-300:])
        self.assertEqual(count_lines(self.root / "08-Python/01-x.py"), 7)

    def test_converted_page(self):
        """A header whose document opens with an Overview: it leads the page and replaces the lists of operations and bounds, the
        links of its tables are rewritten, the search words show, and the folder page has its first sentence."""
        converted(self.root)
        _, files = self.site()
        page = files["docs/03-geometry/001-point.md"]
        self.assertEqual(h2(page), ["Overview", "Contracts", "Dependencies", "Aliases", "Source"])
        self.assertIn("\n\n## Aliases\n\n点, dot product.\n\n## Source\n", page)
        self.assertIn('<a href="001-point.html#rows-1">Rows</a>', page)
        self.assertIn('<a href="../02-data-structures/001-dsu.html">`DSU`</a>', page)
        self.assertIn(f'<a href="{REPO}/blob/master/96-Local%20Testing/02-Data%20Structures/001-dsu_tester.py">tester</a> and <a>gone</a>', page)
        self.assertIn("- a\n    - b\n        - c\n\n            ```cpp\n            x;\n            ```\n\n- d\n", page)
        self.assertIn("\n1. one\n    - two\n", page)
        self.assertIn("| Header | What It Does | Tier | Operations | Status |\n| --- | --- | --- | --- | --- |\n| [`001-point.hpp`](001-point.md) | A `Point` in "
                      "the plane. | Basic | Point: dot; cross | verified |", files["docs/03-geometry/index.md"])
        self.assertNotIn("Copy a name", files["docs/01-core/01-template.md"], "grab leaves out its names")

    def test_header_section_order(self):
        _, files = self.site()
        order = {"02-data-structures/001-dsu.md": ["Overview", "Operations", "Contracts", "Dependencies", "Limits and Handoffs", "Sources",
                                                  "Tests", "Source"],
                 "02-data-structures/02-adv.md": ["Operations", "Contracts", "Dependencies", "Tests", "Source"],
                 "02-data-structures/03-red.md": ["Operations", "Dependencies", "Source"],
                 "01-core/05-thing.md": ["Operations", "Contracts", "Dependencies", "Sources", "Source"],
                 "08-python/01-x.md": ["Operations", "Contracts", "Source"]}
        for p, want in order.items():
            self.assertEqual(h2(files["docs/" + p]), want, p)
        self.assertIn(f"[01 Core](index.md) · Things · Core · Basic: no · partial · {count_lines(self.root / '01-Core/05-thing.hpp')} "
                      "lines · [source]", files["docs/01-core/05-thing.md"])
        self.assertIn("· Basic: yes · existing-unverified · 3 lines ·", files["docs/01-core/06-thingmini.md"])

    def test_dependencies_sections(self):
        _, files = self.site()
        graph, n = scan(self.root), lambda h: count_lines(self.root / h)
        link = {h: f"[`{h}`]({os.path.relpath(p, '02-data-structures')})" for h, p in PAGES.items()}
        status = {"01-Core/01-template.hpp": "verified", "02-Data Structures/001-dsu.hpp": "verified",
                  "01-Core/03-barrett.hpp": "verified", "01-Core/05-thing.hpp": "partial",
                  "02-Data Structures/02-adv.hpp": "in-progress", "01-Core/06-thingmini.hpp": "existing-unverified"}
        name = lambda h: f"{link[h]} ({status[h]})"
        adv = "02-Data Structures/02-adv.hpp"
        order = post_order(graph, adv)
        self.assertEqual(order, ["01-Core/01-template.hpp", "02-Data Structures/001-dsu.hpp", "01-Core/03-barrett.hpp",
                                 "01-Core/05-thing.hpp", adv])
        grab = f"Extract only the declarations a name reaches with [`{GRAB}`]({REPO}/blob/master/{quote(GRAB)})."
        want = ("## Dependencies\n\nIncludes: " + ", ".join(name(h) for h in graph[adv]) + ".\n\nTyping order (each file after "
                f"the files it includes): 5 files, {sum(map(n, order))} lines.\n\n| Lines | File |\n| --- | --- |\n"
                + "".join(f"| {n(h)} | {name(h)} |\n" for h in order)
                + f"\n{grab}\n\nIncluded by: no header.\n\n")
        self.assertIn(want, files["docs/02-data-structures/02-adv.md"])
        red = files["docs/02-data-structures/03-red.md"]
        red_order = ["01-Core/01-template.hpp", "01-Core/03-barrett.hpp", "02-Data Structures/03-red.hpp"]
        self.assertIn(f"Typing order (each file after the files it includes): 3 files, {sum(map(n, red_order))} lines.\n\n"
                      "| Lines | File |\n| --- | --- |\n" + "".join(f"| {n(h)} | {link[h]} (verified) |\n" for h in red_order), red)
        self.assertIn(f"\n\n{grab}\n\nIncluded by: no header.", red)  # a `*Compact` header gets no reduction note
        self.assertNotIn("Compact", red.partition("## Dependencies")[2].partition("## Source")[0])
        _, plain = self.site(repo=None)
        self.assertIn(f"\n\nExtract only the declarations a name reaches with `{GRAB}`.\n\n", plain["docs/02-data-structures/03-red.md"])
        self.assertIn(f"Included by: {name(adv)}.", files["docs/02-data-structures/001-dsu.md"])
        tpl = files["docs/01-core/01-template.md"]
        self.assertIn("Includes: nothing.", tpl)
        users = [h for h, ds in graph.items() if "01-Core/01-template.hpp" in ds and not re.search(r"/99[89]-", h)]
        self.assertEqual(sorted(re.findall(r"`([^`]+)`", re.search(r"Included by: (.*)\.\n", tpl)[1])), sorted(users))
        self.assertNotIn("## Dependencies", files["docs/08-python/01-x.md"])

    def test_home_page(self):
        """The folder table, then every topic once, sorted, with each folder's rows linked to its section (a folder
        article's heading of the same name takes the plain id, so the link takes the suffixed one)."""
        write(self.root, {f"{ARTICLES}/02-Data Structures/00-index.md": "# Guide\n\n## Advanced\n\nStart here.\n"})
        _, files = self.site()
        self.assertTrue(files["docs/index.md"].startswith("# CompProg Library\n\nGenerated from"))
        self.assertTrue(files["docs/index.md"].endswith(
            "| Folder | Rows | Pages | Verified |\n| --- | --- | --- | --- |\n| [01 Core](01-core/index.md) | 5 | 4 | 2 |\n"
            "| [02 Data Structures](02-data-structures/index.md) | 4 | 3 | 2 |\n| [03 Geometry](03-geometry/index.md) | 1 | 1 | 1 |\n"
            "| [08 Python](08-python/index.md) | 2 | 1 | 0 |\n\n## Topics\n\nEach task's rows in every folder, whatever their tier.\n\n"
            "| Topic | Rows |\n| --- | --- |\n| Advanced | [02 Data Structures](02-data-structures/index.md#advanced-1) 2 |\n"
            "| Arithmetic | [01 Core](01-core/index.md#arithmetic) 2 |\n| Basic | [02 Data Structures](02-data-structures/index.md#basic) 2, "
            "[03 Geometry](03-geometry/index.md#basic) 1, [08 Python](08-python/index.md#basic) 2 |\n"
            "| Things | [01 Core](01-core/index.md#things) 3 |\n"), files["docs/index.md"])
        self.assertIn("advanced-1", self.site()[0].anchors["02-data-structures/index.md"])

    def test_files_nav_yaml(self):
        for repo in (REPO, None):
            _, files = self.site(repo)
            md = {"index.md", *(f"{fslug(f)}/index.md" for f in ("01-Core", "02-Data Structures", "03-Geometry", "08-Python")),
                  *NOTES.values(), *PAGES.values()}
            self.assertEqual(set(files), {"mkdocs.yml", "docs/javascripts/mathjax.js", "docs/stylesheets/theme.css", "docs/stylesheets/overview.css",
                                          *("docs/" + p for p in md)})
            self.assertIn("MathJax", files["docs/javascripts/mathjax.js"])
            data = parse_yaml(files["mkdocs.yml"])
            if data is None:
                self.skipTest("SKIP: no yaml module (system python or the MkDocs venv)")
            page = lambda t: {t.split("/")[1]: PAGES[t]}
            nav = [{"Home": "index.md"},
                   {"01 Core": ["01-core/index.md", {"Notes": "01-core/notes.md"},
                                {"Arithmetic": [page(t) for t in PAGES if t.startswith(("01-Core/01", "01-Core/03"))]},
                                {"Things": [page(t) for t in PAGES if t.startswith(("01-Core/05", "01-Core/06"))]}]},
                   {"02 Data Structures": ["02-data-structures/index.md", {"Notes": "02-data-structures/notes.md"},
                                           {"Basic": [page("02-Data Structures/001-dsu.hpp"), page("02-Data Structures/03-red.hpp")]},  # topics
                                           {"Advanced": [page("02-Data Structures/02-adv.hpp")]}]},
                   {"03 Geometry": ["03-geometry/index.md", {"Basic": [page("03-Geometry/001-point.hpp")]}]},
                   {"08 Python": ["08-python/index.md", {"Basic": [page("08-Python/01-x.py")]}]}]
            self.assertEqual(data["nav"], nav)
            flat = []
            walk = lambda x: [walk(v) for v in x] if isinstance(x, list) else [walk(v) for v in x.values()] if isinstance(
                x, dict) else flat.append(x)
            walk(data["nav"])
            self.assertEqual(sorted(flat), sorted(md), "every page exactly once")
            self.assertEqual(data.get("repo_url"), repo)
            self.assertEqual((data["docs_dir"], data["site_dir"], data["use_directory_urls"], data["validation"]),
                             ("docs", "html", False, {"anchors": "warn"}))
            ext = {next(iter(e)) if isinstance(e, dict) else e: e for e in data["markdown_extensions"]}
            self.assertEqual(ext["toc"], {"toc": {"permalink": True}}, "no slugify: every heading carries its id")
            self.assertEqual(sorted(ext), sorted(EXTENSIONS), "the tests render with the site's extensions")
            self.assertEqual(ext["pymdownx.superfences"]["pymdownx.superfences"]["custom_fences"][0]["format"],
                             {"tag": "name:pymdownx.superfences.fence_code_format", "value": ""})
            self.assertIn("javascripts/mathjax.js", data["extra_javascript"])
            self.assertEqual(data["extra_css"], ["stylesheets/theme.css", "stylesheets/overview.css"])
            self.assertEqual({(x["primary"], x["accent"]) for x in data["theme"]["palette"]}, {("custom", "custom")})
            self.assertEqual(data["plugins"], ["search", "offline", "privacy"])

    def test_files_orphan_articles(self):
        write(self.root, {f"{ARTICLES}/02-Data Structures/09-none.md": "# x\n", f"{ARTICLES}/01-Core/07-planned.md": "# p\n",
                          f"{ARTICLES}/Misc/x.md": "# m\n"})
        with self.assertRaises(SITE.SiteError) as e:
            SITE.Site(self.root, REPO).files()
        self.assertEqual(str(e.exception), "Article or asset without an existing inventory header, module or folder: "
                         f"{ARTICLES}/01-Core/07-planned.md, {ARTICLES}/02-Data Structures/09-none.md, {ARTICLES}/Misc/x.md")

    def test_generate_writes_only_out(self):
        out = self.base / "out"
        write(out, {"docs/stale.md": "old", "docs/sub/old.md": "old", "keep.txt": "k", "html/x.html": "h"})
        before = {p: p.read_bytes() for p in self.base.rglob("*") if p.is_file() and out not in p.parents}
        n = SITE.generate(self.root, out)
        after = {p: p.read_bytes() for p in self.base.rglob("*") if p.is_file() and out not in p.parents}
        self.assertEqual(after, before, "generate wrote outside out")
        files = SITE.Site(self.root, None).files()
        self.assertEqual(n, sum(k.endswith(".md") for k in files))
        written = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
        self.assertEqual(written, set(files) | {"keep.txt", "html/x.html"})
        for k, v in files.items():
            self.assertEqual((out / k).read_text(encoding="utf-8"), v, k)

    def test_header_last_commit_git_fixture(self):
        git(self.root, "init", "-q")
        git(self.root, "remote", "add", "origin", "git@github.com:u/r.git")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "one", date="2020-01-02T03:04:05+00:00")
        (self.root / "02-Data Structures/001-dsu.hpp").write_text(T + inc("../01-Core/01-template.hpp") + "struct DSU { };\n")
        git(self.root, "commit", "-q", "-am", "two", date="2021-03-04T05:06:07+00:00")
        out = self.base / "out"
        SITE.generate(self.root, out)
        dsu, red = (out / "docs/02-data-structures/001-dsu.md").read_text(), (out / "docs/02-data-structures/03-red.md").read_text()
        self.assertIn(f"verified · 3 lines · last commit 2021-03-04 · [source]({REPO}/blob/master/02-Data%20Structures/001-dsu.hpp)", dsu)
        self.assertIn("· last commit 2020-01-02 · [source]", red)
        self.assertTrue(all(re.match(r"0[1-8]-", p) for p in SITE.changed(self.root)))

    def test_tracked_files_only(self):
        """Inside git, only tracked files get repository links and Tests entries (a clone generates the same pages)."""
        self.assertIsNone(SITE.tracked(self.root), "outside git")
        write(self.root, {".gitignore": "*_benchmark.jsonl\n", "96-Local Testing/02-Data Structures/001-dsu_benchmark.jsonl": "{}\n"})
        git(self.root, "init", "-q")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "one")
        write(self.root, {"96-Local Testing/02-Data Structures/001-dsu_untracked.py": "x\n"})
        known = SITE.tracked(self.root)
        self.assertIn("96-Local Testing/02-Data Structures/001-dsu_tester.py", known)
        self.assertTrue({"96-Local Testing", "96-Local Testing/02-Data Structures", "02-Data Structures"} <= known)
        self.assertFalse({"96-Local Testing/02-Data Structures/001-dsu_benchmark.jsonl",
                          "96-Local Testing/02-Data Structures/001-dsu_untracked.py", ""} & known)
        page = self.site()[1]["docs/02-data-structures/001-dsu.md"]
        tests = page.split("## Tests\n\n")[1].split("\n\n")[0]
        self.assertIn("001-dsu_tester.py", tests)
        self.assertNotIn("jsonl", page)
        self.assertNotIn("001-dsu_untracked", page)

    def test_missing_git(self):
        with patch.object(SITE.subprocess, "run", side_effect=FileNotFoundError("git")):
            self.assertIsNone(SITE.git(self.root, "status"))
            self.assertIsNone(SITE.repository(self.root))
            self.assertEqual(SITE.changed(self.root), {})
            self.assertIsNone(SITE.tracked(self.root))
            self.assertIn("docs/02-data-structures/001-dsu.md", SITE.Site(self.root, None).files())

    def test_article_assets_and_images(self):
        art = f"{ARTICLES}/02-Data Structures"
        write(self.root, {f"{art}/fig.png": "PNG", f"{art}/img/a.svg": "<svg/>", f"{art}/001-dsu.md": ARTICLE +
                          "\n![fig](fig.png) ![a](<img/a.svg>) ![t](<../../../96-Local Testing/02-Data Structures/001-dsu_tester.py>)"
                          " ![x](missing.png) [plain](fig.png) `![c](fig.png)`\n"})
        for repo in (REPO, None):
            s = SITE.Site(self.root, repo)
            self.assertEqual(s.assets, {f"{art}/fig.png": "02-data-structures/fig.png", f"{art}/img/a.svg": "02-data-structures/img/a.svg"})
            page = readable(s.files()["docs/02-data-structures/001-dsu.md"])
            raw = f"![t]({REPO}/blob/master/{quote('96-Local Testing/02-Data Structures/001-dsu_tester.py')}?raw=true)" if repo else "t"
            self.assertIn(f"![fig](fig.png) ![a](img/a.svg) {raw} x [plain](fig.png) `![c](fig.png)`", page)
        out = self.base / "out"
        SITE.generate(self.root, out)
        self.assertEqual((out / "docs/02-data-structures/fig.png").read_text(), "PNG")
        self.assertEqual((out / "docs/02-data-structures/img/a.svg").read_text(), "<svg/>")
        write(self.root, {f"{ARTICLES}/Misc/b.png": "x", f"{ARTICLES}/c.png": "y"})
        with self.assertRaises(SITE.SiteError) as e:
            SITE.Site(self.root, REPO).files()
        self.assertEqual(str(e.exception), "Article or asset without an existing inventory header, module or folder: "
                         f"{ARTICLES}/Misc/b.png, {ARTICLES}/c.png")

    def test_fixture_markdown_rules_and_links(self):
        for repo in (REPO, None):
            s, _ = self.site(repo)
            pages = self.pages()
            for p, text in pages.items():
                self.assertEqual(md_violations(text), [], p)
                self.assertEqual(written_ids(text), line_ids(text, True), p)
                self.assertEqual(s.anchors[p], heading_ids(text), p)
            self.check_links(pages, repo, self.root)
            self.assertGreaterEqual(self.check_copied_links(pages, repo, self.root, list(PAGES), FOLDERS), 4)


class Cli(Base):
    """06-site.py copied into a fixture, so its ROOT and SITE are the fixture's."""

    def setUp(self):
        super().setUp()
        fixture(self.root)
        for s in SCRIPTS:
            (self.root / s).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / s, self.root / s)
        self.mod = load(self.root / SCRIPTS[0], f"site_cli_{id(self)}")
        self.assertEqual(self.mod.SITE, self.root / "98-Team Notebook/site")

    def main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with patch.object(sys, "argv", ["06-site.py", *argv]), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = self.mod.main()
        return rc, out.getvalue(), err.getvalue()

    def test_cli_generate(self):
        rc, out, err = self.main("generate")
        n = sum(1 for _ in (self.mod.SITE / "docs").rglob("*.md"))
        self.assertEqual((rc, out, err), (0, f"Generated {n} pages in {self.mod.SITE}\n", ""))
        self.assertEqual(n, 1 + 4 + len(NOTES) + len(PAGES))
        self.assertTrue((self.mod.SITE / "mkdocs.yml").is_file())

    def test_cli_engine_commands(self):
        """build and serve run the chosen engine as [exe, command, -f, SITE/mkdocs.yml, *args] in SITE (patched
        subprocess for the engine; never a real server) and print `Using <engine> (<exe>)` after generating."""
        yml, n = str(self.mod.SITE / "mkdocs.yml"), 1 + 4 + len(NOTES) + len(PAGES)
        for k, (zs, ms, argv, used, want, rc) in enumerate([
                ("good", "good", ["build"], "zensical", ["build", "-f", yml, "--strict"], 0),
                ("good", "good", ["build", "--engine", "mkdocs"], "mkdocs", ["build", "-f", yml, "--strict"], 3),
                ("good", "good", ["build", "--engine", "zensical"], "zensical", ["build", "-f", yml, "--strict"], 1),
                ("bare", "good", ["build"], "mkdocs", ["build", "-f", yml, "--strict"], 0),
                ("material", "good", ["build", "--engine", "auto"], "mkdocs", ["build", "-f", yml, "--strict"], 0),
                (None, "good", ["build"], "mkdocs", ["build", "-f", yml, "--strict"], 0),
                ("good", "good", ["serve"], "zensical", ["serve", "-f", yml, "--dev-addr", "127.0.0.1:8000"], 0),
                ("good", "good", ["serve", "--engine", "mkdocs", "--port", "8123"], "mkdocs",
                 ["serve", "-f", yml, "--dev-addr", "127.0.0.1:8123"], 0),
                ("plain", "good", ["build"], "zensical", ["build", "-f", yml, "--strict"], 0),
                ("good", None, ["serve", "--port", "9"], "zensical", ["serve", "-f", yml, "--dev-addr", "127.0.0.1:9"], 0)]):
            with self.subTest(zensical=zs, mkdocs=ms, argv=argv):
                bin = fake_engines(self.base / f"bin{k}", zensical=zs, mkdocs=ms)
                got, out, err, calls = self.run_fake(bin, rc, *argv)
                exe = str(bin / used)
                self.assertEqual((got, err, calls), (rc, "", [([exe, *want], self.mod.SITE)]))
                self.assertEqual(out, f"Generated {n} pages in {self.mod.SITE}\nUsing {used} ({exe})\n"
                                 + self.mod.NO_COLOURS * (zs == "plain"))
                self.assertFalse((bin / "ran").exists(), "an engine ran outside the patched call")

    def test_cli_interrupt(self):
        """Regression (SUP08): Ctrl+C, the way to end serve, printed a traceback."""
        bin = fake_engines(self.base / "bin", zensical="good")
        for command in ("serve", "build"):
            got, _, err, calls = self.run_fake(bin, None, command)
            self.assertEqual((got, err, len(calls)), (130, "", 1))

    def run_fake(self, bin: Path, rc: int | None, *argv):
        """main() with PATH = bin, recording (command, cwd) of each call of a fake engine instead of running it; the
        call ends with exit code rc, or with Ctrl+C when rc is None."""
        calls, real = [], subprocess.run

        def run(cmd, *a, **k):
            if str(Path(cmd[0]).parent) == str(bin):
                calls.append((list(cmd), k.get("cwd")))
                if rc is None:
                    raise KeyboardInterrupt
                return subprocess.CompletedProcess(cmd, rc)
            return real(cmd, *a, **k)
        with patch.dict(os.environ, {"PATH": str(bin), "PYTHONPATH": ""}), patch.object(self.mod.subprocess, "run", run):
            got, out, err = self.main(*argv)
        return got, out, err, calls

    def test_cli_missing_engines(self):
        hint = self.mod.INSTALL
        for k, (zs, ms, argv, want) in enumerate([
                (None, None, ["build"], f"zensical not found; mkdocs not found; {hint}"),
                (None, "good", ["build", "--engine", "zensical"], f"zensical not found; {hint}"),
                ("bare", "material", ["serve"], "zensical at {z} lacks zensical (install them for its Python); mkdocs at "
                 "{m} lacks pymdown-extensions (install them for its Python); " + hint),
                ("good", "bare", ["serve", "--engine", "mkdocs"], "mkdocs at {m} lacks mkdocs-material, pymdown-extensions "
                 "(install them for its Python); " + hint)]):
            with self.subTest(zensical=zs, mkdocs=ms, argv=argv):
                bin = fake_engines(self.base / f"bin{k}", zensical=zs, mkdocs=ms)
                rc, out, err, calls = self.run_fake(bin, 0, *argv)
                self.assertEqual((rc, err, calls), (1, want.replace("{z}", str(bin / "zensical")).replace("{m}", str(bin / "mkdocs")) + "\n", []))
                self.assertIn("Generated", out)
                self.assertNotIn("Using", out)
        for argv in (["build", "--engine", "sphinx"], ["generate", "--engine", "mkdocs"]):
            with self.subTest(argv=argv), self.assertRaises(SystemExit) as e:
                self.main(*argv)
            self.assertEqual(e.exception.code, 2)

    def test_cli_orphan_exit(self):
        write(self.root, {f"{ARTICLES}/03-Geometry/09-none.md": "# x\n"})
        rc, out, err = self.main("generate")
        self.assertEqual((rc, out), (1, ""))
        self.assertIn(f"{ARTICLES}/03-Geometry/09-none.md", err)
        self.assertFalse((self.mod.SITE / "docs").exists())

    def test_cli_honours_patched_site(self):
        """main() with the module's SITE patched (the documented way to keep a test out of the repository's site/)."""
        elsewhere = self.base / "elsewhere"
        with patch.object(self.mod, "SITE", elsewhere):
            rc, out, _ = self.main("generate")
        self.assertEqual(rc, 0)
        self.assertIn(str(elsewhere), out)
        self.assertTrue((elsewhere / "docs/index.md").is_file(), "generate() ignored the patched SITE")
        self.assertFalse((self.root / "98-Team Notebook/site").exists(), "main() wrote to the default site directory")


class Engines(Base):
    """engine() against fake engines in a temporary bin directory; PATH is only that directory."""

    def test_engine_choice(self):
        hint = SITE.INSTALL
        for word in ("pipx install zensical", "mkdocs-material", "pymdown-extensions"):
            self.assertIn(word, hint)
        lacks = lambda e, exe, pkgs: f"{e} at {exe} lacks {pkgs} (install them for its Python)"
        Z, M = ("zensical", "{z}"), ("mkdocs", "{m}")
        cases = [("auto", dict(zensical="good", mkdocs="good"), Z), ("zensical", dict(zensical="good", mkdocs="good"), Z),
                 ("mkdocs", dict(zensical="good", mkdocs="good"), M), ("auto", dict(zensical="bare", mkdocs="good"), M),
                 ("auto", dict(zensical="material", mkdocs="good"), M), ("auto", dict(zensical="noexec", mkdocs="good"), M),
                 ("auto", dict(mkdocs="good"), M), ("auto", dict(zensical="sh", mkdocs="bare"), Z),
                 ("auto", dict(zensical="env", mkdocs="bare"), Z), ("mkdocs", dict(mkdocs="sh"), M),
                 ("zensical", dict(zensical="bare", mkdocs="good"), f"{lacks('zensical', '{z}', 'zensical')}; {hint}"),
                 ("auto", dict(zensical="material", mkdocs="material"),
                  f"{lacks('zensical', '{z}', 'zensical')}; {lacks('mkdocs', '{m}', 'pymdown-extensions')}; {hint}"),
                 ("auto", dict(mkdocs="bare"), f"zensical not found; {lacks('mkdocs', '{m}', 'mkdocs-material, pymdown-extensions')}; {hint}"),
                 ("auto", {}, f"zensical not found; mkdocs not found; {hint}"), ("mkdocs", dict(zensical="good"), f"mkdocs not found; {hint}"),
                 ("auto", dict(zensical="noexec"), f"zensical not found; mkdocs not found; {hint}"),
                 ("auto", dict(zensical="gone", mkdocs="good"), M), ("auto", dict(zensical="long", mkdocs="bare"), Z),
                 ("auto", dict(zensical="longbare", mkdocs="good"), M),
                 ("zensical", dict(zensical="gone"), f"zensical at {{z}} cannot run its Python (No such file or directory); {hint}")]
        for k, (name, kinds, want) in enumerate(cases):
            with self.subTest(name=name, kinds=kinds):
                bin = fake_engines(self.base / f"bin{k}", **kinds)
                with patch.dict(os.environ, {"PATH": str(bin)}):
                    got = SITE.engine(name)
                fill = lambda x: x.replace("{z}", str(bin / "zensical")).replace("{m}", str(bin / "mkdocs"))
                self.assertEqual(got, (want[0], fill(want[1])) if isinstance(want, tuple) else fill(want))
                self.assertFalse((bin / "ran").exists(), "engine() ran an engine")
        bin = fake_engines(self.base / "default", zensical="good", mkdocs="good")
        with patch.dict(os.environ, {"PATH": str(bin)}):
            self.assertEqual(SITE.engine(), ("zensical", str(bin / "zensical")), "auto, preferring Zensical, is the default")


class Build(Base):
    """Strict builds of the fixture site, once per engine executable from engines()."""

    def setUp(self):
        super().setUp()
        fixture(self.root)

    def generated(self) -> Path:
        out = Path(tempfile.mkdtemp(prefix="out-", dir=self.base))
        SITE.generate(self.root, out)
        return out

    def test_build_fixture_strict(self):
        converted(self.root)

        def check(name, exe):
            out = self.generated()
            r = build(exe, out)
            self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-3000:])
            for p, text in read_docs(out).items():
                ids = built_ids(out / "html" / Path(p).with_suffix(".html"))
                self.assertEqual(len(ids), len(set(ids)), p)
                self.assertEqual(ids, list(written_ids(text).values()), p)
            for f, chart in (("01-core", True), ("02-data-structures", True), ("03-geometry", False), ("08-python", False)):
                self.assertEqual('class="mermaid"' in (out / f"html/{f}/index.html").read_text(), chart, f)
            self.assertTrue((out / "html" / SEARCH[name]).is_file(), SEARCH[name])
            self.assertIn('class="arithmatex"', (out / "html/02-data-structures/001-dsu.html").read_text())
            point = (out / "html/03-geometry/001-point.html").read_text()
            for f in (out / "html").rglob("*.html"):  # an engine rewrites Markdown links only, and checks no other
                self.assertNotRegex(f.read_text(), r'href="[^":]*\.md["#]', f)
            for part in ('<table class="overview">', "<summary>Show the List</summary>", 'id="rows-1"', 'href="001-point.html#rows-1"'):
                self.assertIn(part, point)
            if (py := shebang(exe)) and subprocess.run([*py, "-c", "import pygments"], capture_output=True).returncode:
                print(f"SKIP: line numbers and colours of code ({exe}: its Python lacks Pygments)")
            else:
                self.assertIn('class="linenos"', point)
            self.assertFalse((self.root / ".cache").exists() or (self.root.parent / ".cache").exists(), "cache outside out")
        self.per_engine(check)

    def test_build_broken_anchor_fails(self):
        def check(name, exe):
            out = self.generated()
            with open(out / "docs/02-data-structures/02-adv.md", "a") as f:
                f.write("\n[broken](001-dsu.md#no-such-anchor)\n")
            r = build(exe, out)
            self.assertNotEqual(r.returncode, 0, "strict build accepted a broken anchor")
            self.assertIn("no-such-anchor", plain(r))
            (out / "docs/02-data-structures/02-adv.md").write_text("[gone](no-page.md)\n")
            r = build(exe, out)
            self.assertNotEqual(r.returncode, 0, "strict build accepted a link to a missing page")
            self.assertIn("no-page.md", plain(r))
        self.per_engine(check)

    def test_build_privacy_self_hosted(self):
        """plugins: [search, offline, privacy]: no unpkg.com, fonts.googleapis.com or cdn.jsdelivr.net URL is left in
        a src or href attribute of a built page; they point into assets/external, which holds MathJax's SVG build (no
        font files to fetch), Mermaid and the iframe-worker shim (needs network)."""
        if not online():
            self.skipTest("SKIP: offline (unpkg.com, fonts.googleapis.com or cdn.jsdelivr.net unreachable)")

        def check(name, exe):
            out = self.generated()
            r = build(exe, out)
            self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-3000:])
            pages = sorted((out / "html").rglob("*.html"))
            self.assertGreaterEqual(len(pages), 1 + 4 + len(NOTES) + len(PAGES))
            for page in pages:
                parser = Attrs()
                parser.feed(page.read_text(encoding="utf-8"))
                self.assertEqual([u for u in parser.urls if EXTERNAL.match(u)], [], page)
                self.assertTrue(any("assets/external/" in u for u in parser.urls), page)
            ext = [p.relative_to(out / "html/assets/external").as_posix() for p in (out / "html/assets/external").rglob("*") if p.is_file()]
            self.assertIn("unpkg.com/mathjax@3/es5/tex-svg-full.js", ext, "MathJax SVG needs no font files")
            for part in ("mermaid", "iframe-worker"):
                self.assertTrue(any(part in e for e in ext), f"{part} is self-hosted: {ext}")
            self.check_browser(out / "html")
        self.per_engine(check)

    def check_browser(self, site: Path) -> None:
        """Built pages opened from file:// in headless Chromium without network: math and charts render, each chart link
        is an existing page and no script throws (Material keeps a chart in a closed shadow root, opened here)."""
        chromium = shutil.which("chromium") or shutil.which("chromium-browser")
        if not chromium:
            print("\nSKIP chromium: not installed; the built pages were not opened in a browser", flush=True)
            return
        for name, chart in (("001-dsu.html", False), ("index.html", True)):
            page = site / "02-data-structures" / name
            probe = page.with_name("probe-" + name)
            text = page.read_text(encoding="utf-8")
            probe.write_text(text.replace("<head>", f"<head><script>{BROWSER_PROBE.replace('CHART', json.dumps(chart))}</script>", 1), encoding="utf-8")
            run = subprocess.run([chromium, "--headless", "--disable-gpu", "--host-resolver-rules=MAP * ~NOTFOUND", "--dump-dom",
                                  "--virtual-time-budget=20000", f"--user-data-dir={self.base / 'profile'}", probe.as_uri()],
                                 capture_output=True, text=True, timeout=90, env={**os.environ, "TMPDIR": str(self.base)})
            probe.unlink()
            if "ERR_FILE_NOT_FOUND" in run.stdout:
                print("\nSKIP chromium: its sandbox hides the temporary directory", flush=True)
                return
            found = re.search(r'<pre id="cp-result">(.*?)</pre>', run.stdout, re.S)
            self.assertTrue(found, f"{name}: chromium exit {run.returncode}, no result: {run.stderr[-1500:]}")
            got = json.loads(html.unescape(found[1]))
            self.assertEqual(got["errors"], [], name)
            if chart:
                self.assertGreater(len(got["links"]), 0, name)
                for url in got["links"]:
                    self.assertTrue((page.parent / url).is_file(), url)
            else:
                self.assertGreater(got["math"], 0, name)
                self.assertEqual(got["math"], got["svg"], name)


class Repository(Base):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="site-repo-")
        cls.out = Path(cls.temp.name) / "site"
        cls.count = SITE.generate(ROOT, cls.out)
        cls.pages = {p.removeprefix("docs/"): t for p, t in SITE.Site(ROOT, SITE.repository(ROOT)).files().items() if p.endswith(".md")}
        url = subprocess.run(["git", "-C", str(ROOT), "config", "--get", "remote.origin.url"], capture_output=True,
                             text=True).stdout.strip()
        url = ("https://" + url[4:].replace(":", "/", 1) if url.startswith("git@") else url).removesuffix(".git")
        url = re.sub(r"^ssh://(?:[^@/]+@)?([^:/]+)(?::\d+)?/", r"https://\1/", re.sub(r"^https://[^/@]+@", "https://", url))
        cls.repo = url if url.startswith("https://") else None
        cls.graph = scan(ROOT)
        cls.rows = {}
        for index in sorted(ROOT.glob("0[1-8]-*/00-index.md")):
            for m in re.finditer(r"^\| `(\d{2,3}-[^`]+\.(?:hpp|py))` \|", index.read_text(encoding="utf-8"), re.M):
                cls.rows.setdefault(f"{index.parent.name}/{m[1]}", None)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def page(self, t: str) -> str:
        return f"{fslug(t.split('/')[0])}/{pname(t)}.md"

    def test_repo_pages_match_inventory(self):
        self.assertEqual(SITE.repository(ROOT), self.repo)
        want = {self.page(t) for t in self.rows if (ROOT / t).is_file()}
        got = {p for p in self.pages if p != "index.md" and not p.endswith(("/index.md", "/notes.md"))}
        self.assertEqual(got, want)
        folders = {t.split("/")[0] for t in self.rows}
        self.assertEqual({p for p in self.pages if p.endswith("/index.md")}, {f"{fslug(f)}/index.md" for f in folders})
        self.assertEqual({p for p in self.pages if p.endswith("/notes.md")},
                         {f"{fslug(f)}/notes.md" for f in folders if (ROOT / f / "Docs/00-notes.md").is_file()})
        self.assertEqual(self.count, len(self.pages))
        for p, text in SITE.Site(ROOT, SITE.repository(ROOT)).files().items():
            self.assertEqual((self.out / p).read_text(encoding="utf-8"), text, p)
        self.assertEqual({p.relative_to(self.out / "docs").as_posix() for p in (self.out / "docs").rglob("*.md")}, set(self.pages))
        for f in folders:
            text = self.pages[f"{fslug(f)}/index.md"]
            if f[:2] <= "07" and any(h.startswith(f + "/") for h in self.graph):
                self.assertTrue("```mermaid\n" in text or "Every header of this folder includes only the template." in text, f)
            else:
                self.assertNotIn("## Include Chart", text, f)

    @staticmethod
    def overview(t):
        ev = ROOT / t.split("/")[0] / "Docs" / f"{pname(t)}.md"
        return ev.is_file() and "\n## Overview\n" in ev.read_text(encoding="utf-8")

    def test_repo_operations(self):
        """Each page's Operations bullets, joined by `;`, give back its row's Operations cell (no item lost or merged)."""
        for t, (cells, _) in SITE.PLAN.inventories(ROOT).items():
            if (ROOT / t).is_file():
                with self.subTest(target=t):
                    if self.overview(t):
                        self.assertNotIn("\n## Operations\n", self.pages[self.page(t)])
                        continue
                    block = readable(self.pages[self.page(t)]).split("\n## Operations\n\n", 1)[1].split("\n\n", 1)[0]
                    bullets = [l[2:] for l in block.split("\n")]
                    self.assertTrue(all(l.startswith("- ") for l in block.split("\n")) and all(bullets), block)
                    squash = lambda x: re.sub(r";+", ";", "".join(x.split())).strip(";")  # whitespace and empty items ignored
                    self.assertEqual(squash(";".join(bullets)), squash(cells[-2].replace("\\|", "|")))
                    depth = [0]
                    for c in cells[-2]:
                        depth.append(depth[-1] + (c in "([") - (c in ")]"))
                    if min(depth) == 0 and depth[-1] == 0:  # balanced cells: every top-level `;` starts a bullet
                        self.assertEqual(len(bullets), sum(1 for i, c in enumerate(cells[-2]) if c == ";" and depth[i] == 0
                                                           and cells[-2][i + 1:].split(";")[0].strip()) + 1)

    def test_repo_evidence_sections(self):
        for t in self.rows:
            ev = ROOT / t.split("/")[0] / "Docs" / f"{pname(t)}.md"
            if not (ROOT / t).is_file() or not ev.is_file():
                continue
            page, found = self.pages[self.page(t)], own_sections(ev.read_text(encoding="utf-8"))
            for title in (*SECTION_TITLES, *(["Overview"] if "Overview" in found else [])):
                with self.subTest(target=t, section=title):
                    if title in found and found[title][1] != f"## {title}":  # copied whole, from its heading line
                        text = found[title][1]
                        self.assertTrue(placement(text, [(0, text.count("\n") + 1)], page, f"{t} {title}: "))
                    else:
                        self.assertNotIn(title, h2(page))

    def test_repo_links_resolve(self):
        self.check_links(self.pages, self.repo, ROOT)

    def test_repo_heading_ids(self):
        for p, text in self.pages.items():
            self.assertEqual(written_ids(text), line_ids(text, True), p)

    def test_repo_copied_anchor_links(self):
        """Every anchored link of a copied document into an evidence document (or another copied document) lands on
        the page heading copied from the heading with that id (same text), or on the repository when not copied."""
        targets = [t for t in self.rows if (ROOT / t).is_file()]
        n = self.check_copied_links(self.pages, self.repo, ROOT, targets, sorted({t.split("/")[0] for t in self.rows}))
        self.assertGreater(n, 0)

    def test_repo_complexity_code_spans(self):
        """Regression (SUP08): each Complexity bullet renders as two code spans holding exactly the declaration and the
        comment, also when either contains a backtick (05-Mathematics/010-crt.hpp: "mod `mod`")."""
        for t in self.rows:
            if t.endswith(".hpp") and (ROOT / t).is_file():
                got = own_sections(readable(self.pages[self.page(t)])).get("Complexity")
                for line, (d, c) in zip(got[1].split("\n")[2:] if got else [], bounds((ROOT / t).read_text(encoding="utf-8"))):
                    with self.subTest(target=t, line=line):
                        self.assertEqual([x for _, _, x in code_pass(line)], [d.strip(), c.strip()])

    def test_repo_complexity(self):
        """Each header page lists every complexity line of its header, in order, under Complexity after Operations;
        modules and headers without one have no Complexity section."""
        n = 0
        for t in self.rows:
            if (ROOT / t).is_file():
                with self.subTest(target=t):
                    page = self.pages[self.page(t)]
                    want = bounds((ROOT / t).read_text(encoding="utf-8")) if t.endswith(".hpp") and not self.overview(t) else []
                    got = own_sections(readable(page)).get("Complexity")
                    for d, _ in want:  # none is cut inside its brackets by a brace, a `;` or the 11 lines read
                        plain = re.sub(r"operator\s*[<>=]+|->|<<|<=>|<=|>=", "", d)
                        self.assertTrue(plain.count("(") == plain.count(")") and plain.count("<") <= plain.count(">"), f"cut short: {d}")
                    if want:
                        self.assertEqual(got[1], "## Complexity\n\n" + "\n".join(f"- {span(d)}: {span(c)}" for d, c in want))
                        self.assertEqual(h2(page)[h2(page).index("Operations") + 1], "Complexity")
                        n += len(want)
                    else:
                        self.assertIsNone(got)
        self.assertGreater(n, 0)

    def test_repo_ids_python_markdown(self):
        """The headings Python-Markdown renders on each page are those with a written id, in order, no id twice."""
        self.need_venv()
        for (p, text), ids in zip(self.pages.items(), pm_ids(list(self.pages.values()))):
            self.assertEqual(len(ids), len(set(ids)), p)
            self.assertEqual(ids, list(written_ids(text).values()), p)

    def test_repo_as_on_github(self):
        """Every copied document shows on the site what it shows on GitHub."""
        self.need_venv()
        s = SITE.Site(ROOT, None)
        docs = {t: mathless((ROOT / t).read_text(encoding="utf-8")) for t in s.targets if t.endswith(".md") and (ROOT / t).is_file()}
        Renderer.check_github(self, docs)

    def test_repo_chart_links(self):
        """Every header of a folder's chart that has a page opens it."""
        n = 0
        for f in {t.split("/")[0] for t in self.rows}:
            text = self.pages[f"{fslug(f)}/index.md"]
            names = dict(re.findall(r'^    (n\d+)\["([^"]+)"\]$', text, re.M))
            clicks = dict(re.findall(r'^  click (n\d+) "([^"]+)"$', text, re.M))
            stems = {pname(t) for t in self.rows if (ROOT / t).is_file()}
            self.assertEqual({i for i, h in names.items() if Path(h).stem in stems}, set(clicks), f)
            for i, url in clicks.items():
                self.assertEqual(Path(url).stem, Path(names[i]).stem, f)
                self.assertIn(posixpath.normpath(f"{fslug(f)}/{url}").removesuffix("html") + "md", self.pages, f)
            n += len(clicks)
        self.assertGreater(n, 0)

    def test_repo_markdown_rules(self):
        for p, text in self.pages.items():
            self.assertEqual(md_violations(text), [], p)

    def test_repo_dependencies(self):
        graph = DEPS.headers(ROOT)
        users = {h: [] for h in self.graph}
        for h, ds in self.graph.items():
            for d in ds:
                if d in users and not re.search(r"/99[89]-", h):
                    users[d].append(h)
        for t in self.rows:
            if t not in self.graph:
                continue
            with self.subTest(target=t):
                dep = own_sections(readable(self.pages[self.page(t)]))["Dependencies"][1]
                self.assertEqual(re.findall(r"`([^`]+)`", re.search(r"^Includes: (.*)\.$", dep, re.M)[1]), self.graph[t])
                m = re.search(r"^Typing order \(each file after the files it includes\): (\d+) files, (\d+) lines\.$", dep, re.M)
                rows = [(int(a), b) for a, b in re.findall(r"^\| (\d+) \| [^`]*`([^`]+)`", dep, re.M)]
                order = [h for _, h in rows]
                self.assertEqual(order, DEPS.closure(graph, t))
                self.assertEqual([n for n, _ in rows], [count_lines(ROOT / h) for h in order])
                self.assertEqual((int(m[1]), int(m[2])), (len(order), sum(n for n, _ in rows)))
                pos = {h: i for i, h in enumerate(order)}
                for h in order:
                    for d in self.graph[h]:
                        self.assertLess(pos.get(d, len(order)), pos[h], f"{d} not before {h}")
                g, url = re.escape(f"`{GRAB}`"), re.escape(f"{self.repo}/blob/master/{quote(GRAB)}")
                self.assertRegex(dep, rf"(?m)^Extract only the declarations a name reaches with ({g}|\[{g}\]\({url}\))\.$")
                by = re.search(r"^Included by: (.*)\.$", dep, re.M)[1]
                self.assertEqual(sorted(re.findall(r"`([^`]+)`", by) if by != "no header" else []), sorted(users[t]))

    def test_repo_last_commit(self):
        rng = random.Random(SEED)
        for t in rng.sample(sorted(t for t in self.rows if (ROOT / t).is_file()), 12):
            want = git(ROOT, "log", "-1", "--format=%cs", "--", t).strip()
            facts = self.pages[self.page(t)].split("\n")[2]
            got = re.search(r" · last commit (\d{4}-\d\d-\d\d)", facts)
            self.assertEqual(got[1] if got else "", want, t)

    def test_repo_strict_build_and_ids(self):
        def check(name, exe):
            out = Path(tempfile.mkdtemp(prefix=f"{name}-", dir=self.base))
            shutil.copytree(self.out / "docs", out / "docs")
            shutil.copy(self.out / "mkdocs.yml", out)
            r = build(exe, out)
            self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-3000:])
            for p, text in self.pages.items():
                ids = built_ids(out / "html" / Path(p).with_suffix(".html"))
                self.assertEqual(len(ids), len(set(ids)), p)
                self.assertEqual(ids, list(written_ids(text).values()), p)
                if p.endswith("/index.md") and "```mermaid" in text:
                    self.assertIn('class="mermaid"', (out / "html" / Path(p).with_suffix(".html")).read_text(), p)
            self.assertTrue((out / "html" / SEARCH[name]).is_file())
        self.per_engine(check)


WORDS = ["alpha", "Beta", "γάμμα", "Größe", "naïve", "été", "中文", "x2", "C++", "a.b", "(p, q)", "1-2", "Σum",
         "ok:", "x/y", "it's", "DSU", "dsu"]
BOUNDS = ["// T: O(1)\nint f(int a) { return a; }\n", "// S: O(n), Q: O(1), M: O(n)\n// n in [0, 2^31).\nstruct S : B {\n};\n",
          "// T: O(n)\ntemplate <typename T>\nT g(T x,\n    T y = {}) {\n    return x;\n}\n"]
FIXED = ["contracts", "operations", "limits", "limits-and-handoffs", "sources", "tests", "source", "dependencies", "nope",
         "basic", "advanced", "esoteric", "include-chart", "overview", "dsu", "dsu-1", "section"]


class Tree:
    """A random fixture repository and the independent expectations for its site."""

    def __init__(self, rng: random.Random, root: Path):
        self.rng, self.root, self.files, self.links, self.copied, self.anchor_pool = rng, root, {}, [], {}, list(FIXED)
        self.seen = []
        self.folders = ["01-Core"] + sorted(rng.sample(["02-Data Structures", "03-Geometry", "05-Mathematics"],
                                                       rng.randint(1, 3))) + ["08-Python"] * (rng.random() < .6)
        self.rows, self.tables, self.exists, self.ops = {}, {}, set(), {}
        for f in self.folders:
            topics = rng.sample(TOPICS, rng.randint(1, 3))  # a topic's rows may have any tier
            names = ["01-template.hpp"] * (f == "01-Core")
            for i in range(rng.randint(1, 4)):
                num = i + 1 + (f == "01-Core")
                names.append(f"{num:02d}-m{i}.py" if f == "08-Python" else f"{num:02d}-h{i}.hpp")
            table = {t: [] for t in topics}
            for n in names:  # the template first, so that headers include only earlier ones (random include DAGs)
                t = f"{f}/{n}"
                table[topics[0] if n == "01-template.hpp" else rng.choice(topics)].append(t)
                if n == "01-template.hpp" or rng.random() < .8:
                    self.exists.add(t)
            self.tables[f] = {k: v for k, v in table.items() if v}
            for topic, ts in self.tables[f].items():
                for t in ts:
                    self.rows[t] = topic
        self.order = [t for t in self.rows if t in self.exists]
        self.pages = {t: f"{fslug(t.split('/')[0])}/{pname(t)}.md" for t in self.order}
        self.notes = {f for f in self.folders if rng.random() < .5}
        self.targets = dict(self.pages)
        for t, p in self.pages.items():
            f = t.split("/")[0]
            self.targets[f"{f}/Docs/{pname(t)}.md"] = self.targets[f"{ARTICLES}/{f}/{pname(t)}.md"] = p
        for f in self.folders:
            self.targets[f] = self.targets[f"{f}/00-index.md"] = self.targets[f"{ARTICLES}/{f}/00-index.md"] = f"{fslug(f)}/index.md"
            if f in self.notes:
                self.targets[f"{f}/Docs/00-notes.md"] = f"{fslug(f)}/notes.md"
        self.write_headers()
        self.write_docs()

    def write_headers(self):
        rng, done = self.rng, []
        for t in self.order:
            if t.endswith(".py"):
                self.files[t] = "def f():\n    return 1\n" + "x = '```'\n" * rng.randint(0, 2)
                continue
            deps = ([] if t == "01-Core/01-template.hpp" else ["01-Core/01-template.hpp"]) + rng.sample(done, min(len(done), rng.randint(0, 2)))
            rel = [os.path.relpath(d, os.path.dirname(t)) for d in dict.fromkeys(deps)]
            self.files[t] = T + inc(*rel) + "int x;\n" * rng.randint(0, 5) + "".join(rng.sample(BOUNDS, rng.randint(0, 2))) + (
                "// end" if rng.random() < .3 else "")
            done.append(t)
        for f in self.folders:
            own = [t for t in self.order if t.startswith(f + "/") and t.endswith(".hpp")]
            if own and rng.random() < .5:
                self.files[f"{f}/999-all.hpp"] = inc(*(t.split("/")[1] for t in own))
            for t in own:
                if rng.random() < .4:
                    self.files[f"96-Local Testing/{f}/{pname(t)}_tester.py"] = ""

    def heading(self) -> str:
        """A random heading; a third repeat an earlier one or a generated page heading, so the ids of a copied
        document and of the page differ (`x` becomes `x-1`)."""
        rng, r = self.rng, self.rng.random()
        if r < .2 and self.seen:
            text = rng.choice(self.seen)
        elif r < .33:
            text = rng.choice(["Operations", "Complexity", "Overview", "Tests", "Source", "Dependencies", "Include chart", "Basic"])
        else:
            parts = ["..."] if rng.random() < .08 else rng.choices(WORDS, k=rng.randint(1, 3))
            if rng.random() < .2:
                parts.append(f"`{rng.choice(WORDS)}`")
            if rng.random() < .1:
                parts.append("[lab](../nothere.md)")
            text = " ".join(parts)
        self.seen.append(text)
        self.anchor_pool.append(heading_id(text))
        return text

    def link(self, src: str, copied: bool, literal: bool = False) -> str:
        """A link with a unique label token, in copied text or an inventory cell."""
        rng, k = self.rng, len(self.links)
        label = f"T{k}T" if rng.random() < .8 else f"`T{k}T`"
        anchor = "#" + rng.choice(self.anchor_pool) if rng.random() < .5 else ""
        all_targets = list(self.rows) + [f"{f}/999-all.hpp" for f in self.folders]
        kind = rng.randrange(12)
        if kind == 0:
            url = "https://example.org/x.md" + anchor if rng.random() < .7 else "mailto:a@b.c"
        elif kind == 1:
            url = anchor or "#nope"
        else:
            if kind <= 3:
                path = rng.choice(all_targets)
            elif kind == 4:
                path = f"{rng.choice(all_targets).split('/')[0]}/Docs/{pname(rng.choice(list(self.rows)))}.md"
            elif kind == 5:
                path = rng.choice(self.folders) + rng.choice(["", "/00-index.md"])
            elif kind == 6:
                path = f"{rng.choice(self.folders)}/Docs/00-notes.md"
            elif kind == 7:
                t = rng.choice(list(self.rows))
                path = f"{ARTICLES}/{t.split('/')[0]}/" + (f"{pname(t)}.md" if rng.random() < .7 else "00-index.md")
            elif kind == 8:
                path = rng.choice(self.folders) + "/Docs/99-nothing.md"
            elif kind == 9:
                path = rng.choice([p for p in self.files if p.startswith("96-")] or ["96-Local Testing/none.py"])
            elif kind == 10:
                path = "../" * (src.count("/") + 1) + "outside.md"
            else:
                path = str(self.root / rng.choice(self.order))
            rel = path if path.startswith("/") or path.startswith("..") else os.path.relpath(path, os.path.dirname(src))
            form = rng.randrange(3)
            url = f"<{rel}{anchor}>" if form == 0 or (" " in rel and form == 1) else quote(rel) + anchor
        text = f"[{label}]({url})"
        self.links.append((label, src, url, literal, copied))
        return text

    def para(self, src: str, copied: bool) -> str:
        rng = self.rng
        out = ["Text " + rng.choice(WORDS)] + [self.link(src, copied) for _ in range(rng.randint(1, 3))]
        if rng.random() < .3:
            out.append("`" + self.link(src, copied, True) + "`")
        if rng.random() < .2:
            out.append("``a ` " + self.link(src, copied, True) + "``")
        return " ".join(out) + "."

    def block(self, src: str, copied: bool) -> str:
        rng, r = self.rng, self.rng.random()
        if r < .3:
            return f"{rng.choice(['###', '####'])} {self.heading()}"
        if r < .5:
            c, n = rng.choice("`~"), rng.randint(3, 5)
            inner = [f"## fake {rng.choice(WORDS)}", self.link(src, copied, True), "~~~" if c == "`" else "```"]
            if n > 3:
                inner.append(c * (n - 1))
            rng.shuffle(inner)
            return "\n".join([c * n + rng.choice(["", "text"]), *inner, c * n])
        return self.para(src, copied)

    def doc(self, src: str, title: str, sections: list[tuple[str, bool]], whole: bool = False) -> str:
        out = [f"# {title}", self.para(src, whole)]
        for name, copied in sections:
            out.append(f"## {name}")
            out += [self.block(src, copied) for _ in range(self.rng.randint(0, 4))]
        return "\n\n".join(out) + "\n"

    def write_docs(self):
        rng, self.orphans = self.rng, []
        for f in self.folders:
            src = f"{f}/00-index.md"
            out = [f"# {f} — inventory", "Scope: random " + self.link(src, True) + "."]
            core = f == "01-Core"
            for topic, ts in self.tables[f].items():
                out.append(f"## {topic}")
                head = [f"| {'Module' if f == '08-Python' else 'Header'} | {'Basic' if core else 'Tier'} | Operations | Status |",
                        "| --- | --- | --- | --- |"]
                tiers = sorted(rng.choice(TIERS) for _ in ts)  # Basic, Advanced, Esoteric within a topic
                tiers.sort(key=TIERS.index)
                for t, tier in zip(ts, tiers):
                    ops = [rng.choice(["Op: a, b", "f (x; y)", "g", "", "h (p; (q; r))", "r ([0, n); [l, r))", "s [a; b)"]) for _ in range(rng.randint(1, 4))]
                    self.ops[t] = [o for o in ops if o]
                    status = rng.choice(["verified", "partial", "planned", "existing-unverified"]) + (
                        "; " + self.link(src, True) if rng.random() < .3 else "")
                    head.append(f"| `{t.split('/')[1]}` | " + (rng.choice(["yes", "no"]) if core else tier) + " | "
                                + "; ".join(ops) + f" | {status} |")
                out.append("\n".join(head))
            self.files[src] = "\n\n".join(out) + "\n"
        for f in self.folders:
            if f in self.notes:
                src = f"{f}/Docs/00-notes.md"
                self.files[src] = self.doc(src, f"{f} notes", [("Rules", True), ("More", True)], True)
        names = ["Contracts", "Limits and Handoffs", "Sources", "Tests", "Moves"]
        for t in self.rows:
            if rng.random() < .7:
                src = f"{t.split('/')[0]}/Docs/{pname(t)}.md"
                secs = rng.sample(names, rng.randint(1, 5))
                self.files[src] = self.doc(src, f"{t.split('/')[1]} — evidence",
                                           [(s, t in self.exists and s in names[:3]) for s in secs])
        for t in self.order:
            if rng.random() < .5:
                src = f"{ARTICLES}/{t.split('/')[0]}/{pname(t)}.md"
                self.files[src] = self.doc(src, "Article", [("Article " + rng.choice(WORDS[:5]), True)], True).replace(
                    "\n\n## Article", "\n\nMath $x^2$.\n\n## Article", 1)
        for f in self.folders:
            if rng.random() < .3:  # its section may share an id with a topic heading or the include chart
                src = f"{ARTICLES}/{f}/00-index.md"
                self.files[src] = self.doc(src, "Folder guide", [(rng.choice(TOPICS + ["Include chart", "Guide"]), True)], True)
        for t in self.rows:
            if t not in self.exists and rng.random() < .1:
                self.orphans.append(f"{ARTICLES}/{t.split('/')[0]}/{pname(t)}.md")
        if rng.random() < .05:
            self.orphans.append(f"{ARTICLES}/{rng.choice(self.folders)}/77-ghost.md")
        self.files.update({o: "# Orphan\n" for o in self.orphans})
        self.files["../outside.md"] = "# outside\n"

    def expect(self, src: str, url: str, page: str, repo: str | None, ids: dict[str, set[str]],
               maps: dict[str, dict[str, str]]) -> str | None:
        """The rewritten URL: a site link when the target has a page and the anchor an id there (through the
        document's own id map for a copied document), else GitHub for an existing path, else None (label only)."""
        raw = url[1:-1] if url.startswith("<") else url
        if "://" in raw or raw.startswith("mailto:"):
            return url
        path, _, anchor = unquote(raw).partition("#")
        target = os.path.normpath(os.path.join(os.path.dirname(src), path)) if path else src
        local = "" if not anchor else maps[target].get(anchor) if target in maps else anchor if (
            target in self.targets and anchor in ids[self.targets[target]]) else None
        if target in self.targets and local is not None:
            return os.path.relpath(self.targets[target], os.path.dirname(page)) + (f"#{local}" if local else "")
        if repo and not target.startswith(("..", "/")) and (self.root / target).exists():
            kind = "tree" if (self.root / target).is_dir() else "blob"
            return f"{repo}/{kind}/master/{quote(target)}" + (f"#{anchor}" if anchor else "")
        return None


class Random(Base):
    def test_random_trees(self):
        rounds = {"quick": 5, "full": 20}.get(MODE, ROUNDS)
        builds = {0, rounds // 2, rounds - 1} if MODE == "stress" else set()
        pm_docs = []
        for r in range(rounds):
            rng = random.Random(SEED * 1_000_003 + r)
            root = self.base / f"r{r}" / "library"
            tree = Tree(rng, root)
            write(root, tree.files)
            repo = REPO if rng.random() < .6 else None
            ctx = f"seed={SEED} round={r} root={root}: "
            if tree.orphans:
                with self.assertRaises(SITE.SiteError, msg=ctx) as e:
                    SITE.Site(root, repo).files()
                self.assertEqual(str(e.exception), "Article or asset without an existing inventory header, module or folder: "
                                 + ", ".join(sorted(tree.orphans)), ctx)
                for o in tree.orphans:
                    (root / o).unlink()
            site = SITE.Site(root, repo)
            files = site.files()
            pages = {k[5:]: v for k, v in files.items() if k.endswith(".md")}
            self.assertEqual(site.pages, tree.pages, ctx)
            self.assertEqual(site.targets, tree.targets, ctx)
            self.assertEqual({p for p in pages if p != "index.md" and not p.endswith(("/index.md", "/notes.md"))},
                             set(tree.pages.values()), ctx)
            ids = {p: heading_ids(t) for p, t in pages.items()}
            for p, text in pages.items():
                self.assertEqual(written_ids(text), line_ids(text, True), ctx + p)
                self.assertEqual(site.anchors[p], ids[p], ctx + p)
                self.assertEqual(md_violations(text), [], ctx + p)
            self.check_links(pages, repo, root, ctx)
            lay, maps = layout(root, tree.order, tree.folders), {}
            for d, (p, ranges) in lay.items():
                text = (root / d).read_text(encoding="utf-8") if (root / d).is_file() else ""
                maps[d] = id_map(text, placement(text, ranges, pages[p], ctx + d + ": "), pages[p])
                self.assertEqual(site.ids[p].get(d), maps[d], ctx + d)
            for f in tree.folders:  # an inventory's own ids on its overview: the topic headings above the tables
                d, p = f"{f}/00-index.md", f"{fslug(f)}/index.md"
                doc, lines, pids = (root / d).read_text(encoding="utf-8").split("\n"), readable(pages[p]).split("\n"), written_ids(pages[p])
                maps[d] = {a: pids[at[0]] for k, a in line_ids("\n".join(doc)).items() if doc[k].startswith("## ") and (at := [
                    j for j in pids if lines[j] == doc[k] and lines[j + 2:j + 3] and lines[j + 2].startswith(("| Header |", "| Module |"))])}
                self.assertEqual(site.ids[p].get(d), maps[d], ctx + d)
            self.check_copied_links(pages, repo, root, tree.order, tree.folders, ctx)
            for label, src, url, literal, copied in tree.links:
                token = label.strip("`")
                where = [p for p, t in pages.items() if re.search(rf"(?<![0-9]){token}(?![0-9])", t)]
                self.assertEqual(len(where), int(copied), f"{ctx}{token} from {src} ({url}) on {where}")
                if not copied:
                    continue
                text, page = readable(pages[where[0]]), where[0]
                if literal:
                    self.assertIn(f"[{label}]({url})", text, ctx + token)
                    continue
                new = tree.expect(src, url, page, repo, ids, maps)
                if new:
                    self.assertIn(f"[{label}]({new})", text, f"{ctx}{src}: {url}")
                else:
                    self.assertIn(label, text, ctx + token)
                    self.assertNotIn(f"[{label}](", text, f"{ctx}{src}: {url} should keep only its label")
            graph = scan(root)
            for t in tree.order:
                page = pages[tree.pages[t]]
                text = readable(page)
                self.assertIn("## Operations\n\n" + "\n".join(f"- {o}" for o in tree.ops[t]), text, ctx + t)
                ev = root / t.split("/")[0] / "Docs" / f"{pname(t)}.md"
                found = own_sections(ev.read_text(encoding="utf-8")) if ev.is_file() else {}
                for title in SECTION_TITLES:
                    if title in found and found[title][1] != f"## {title}":
                        part = found[title][1]
                        self.assertTrue(placement(part, [(0, part.count("\n") + 1)], page, f"{ctx}{t} {title}: "))
                    else:
                        self.assertNotIn(f"\n## {title}\n", text, ctx + t)
                want = bounds(tree.files[t]) if t.endswith(".hpp") else []
                got = own_sections(text).get("Complexity")
                self.assertEqual(got[1] if got else None, "## Complexity\n\n" + "\n".join(f"- {span(d)}: {span(c)}" for d, c in want)
                                 if want else None, ctx + t)
                if t.endswith(".hpp"):
                    order = post_order(graph, t)
                    rows = re.findall(r"^\| (\d+) \| [^`]*`([^`]+)`", own_sections(text)["Dependencies"][1], re.M)
                    self.assertEqual(rows, [(str(count_lines(root / h)), h) for h in order], ctx + t)
            if len(pm_docs) < 400:
                pm_docs += list(pages.values())
            if r in builds:
                def check(name, exe):
                    out = Path(tempfile.mkdtemp(prefix=f"out-{name}-", dir=self.base / f"r{r}"))
                    SITE.generate(root, out)
                    b = build(exe, out)
                    self.assertEqual(b.returncode, 0, ctx + b.stdout[-2000:] + b.stderr[-3000:])
                    for p, text in read_docs(out).items():
                        self.assertEqual(built_ids(out / "html" / Path(p).with_suffix(".html")), list(written_ids(text).values()), ctx + p)
                self.per_engine(check)
            shutil.rmtree(self.base / f"r{r}")
        if venv_python():
            for d, got in zip(pm_docs, pm_ids(pm_docs)):
                self.assertEqual(got, list(written_ids(d).values()), f"seed={SEED} Python-Markdown ids: {d[:200]!r}")


class BuildRetry(unittest.TestCase):
    def outcome(self, output):
        done = subprocess.CompletedProcess([], 1, output, "")
        with patch.object(subprocess, "run", return_value=done) as run, patch.object(time, "sleep"):
            try:
                return build("zensical", Path("/nonexistent")), run.call_count
            except unittest.SkipTest:
                return "skip", run.call_count

    def test_persistent_network_failure_skips(self):
        self.assertEqual(self.outcome("Couldn't retrieve https://x/f.css: read timed out"), ("skip", 4))

    def test_dead_url_fails(self):
        result, calls = self.outcome("Couldn't retrieve https://x/f.css: 404")
        self.assertEqual((result.returncode, calls), (1, 4))

    def test_other_failure_is_not_retried(self):
        self.assertEqual(self.outcome("Aborted with a BuildError")[1], 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mode", choices=("quick", "full", "stress"), default=os.environ.get("CP_TEST_MODE", "full"))
    parser.add_argument("--seed", type=int, default=int(os.environ.get("CP_TEST_SEED", "42")))
    parser.add_argument("--rounds", type=int, default=200, help="random fixture trees in stress mode")
    args = parser.parse_args()
    MODE, SEED, ROUNDS = args.mode, args.seed, args.rounds
    suite = unittest.TestSuite()
    for case in (Units, Renderer, Fixture, Engines, Cli, Build, BuildRetry, Repository, Random):
        names = [n for n in unittest.defaultTestLoader.getTestCaseNames(case) if MODE != "quick" or n not in FULL_ONLY]
        suite.addTests(case(n) for n in names)
    found = ", ".join(f"{e}={x}" + (" (unusable)" if why else "") for e, x, why in engines()) or "none"
    print(f"site checks: mode={MODE} seed={SEED} rounds={ROUNDS if MODE == 'stress' else '-'} engines: {found} "
          f"tests={suite.countTestCases()}", flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    ok, tty = result.wasSuccessful(), sys.stdout.isatty()
    print((f"\033[{32 if ok else 31}m" if tty else "") + ("PASS" if ok else "FAIL") + ("\033[0m" if tty else ""), flush=True)
    raise SystemExit(not ok)
