# Third-party: MATH, DISPLAY and INFO adapt patterns of pymdown-extensions (MIT); see THIRD-PARTY.md.
"""GitHub's Markdown rewritten so that Python-Markdown shows the same page: blocks and inline text are read by the rules
of GitHub Flavored Markdown (https://github.github.com/gfm) and written in one
unambiguous form: lists indented by four, blocks apart, code fenced, links inline, emphasis as tags, literal characters
as entities, each heading with its id. `$...$`, `\\(...\\)`, display math and `!!!`/`???` boxes are read as the site shows them."""

from __future__ import annotations

import bisect
import functools
import html
import itertools
import re
import string
import unicodedata
from html.entities import html5
from urllib.parse import quote

FENCE = re.compile(r"(`{3,})([^`]*)$|(~{3,})(.*)$")
INFO = re.compile(  # what superfences takes after a fence
    r"""[\w#.+-]*(?:[ \t]*\{[^\n]*\}|(?:[ \t]+(?:hl_lines|linenums|title)=(?:"[^"]*"|'[^']*'))*)[ \t]*$""")
HEADING = re.compile(r"(#{1,6})(?=[ \t]|$)(.*)$")
RULE = re.compile(r"([-*_])(?:[ \t]*\1){2,}[ \t]*$")
UNDERLINE = re.compile(r"(?:(=+)|-+)[ \t]*$")
QUOTE = re.compile(r" {0,3}>")
ITEM = re.compile(r"(?:([*+-])|(\d{1,9})([.)]))(?=[ \t]|$)")
BOX = re.compile(r'((?:!!! ?|\?\?\?\+? ?)[\w-]+(?: +[\w-]+)*|\?\?\?\+?(?= +"))(?: +"(.*)")?$')  # an admonition or details block, its title
TASK = re.compile(r"\s*(?:[*+-]|\d+[.)])\s+\[[ xX]\]\s")
SEPARATOR = re.compile(r"\|?[ \t]*:?-+:?[ \t]*(?:\|[ \t]*:?-+:?[ \t]*)*\|?[ \t]*$")
DISPLAY = re.compile(r"(?sm)(?:\$\$(?:\\.|[^\\])+?\$\$|"
                     r"\\\[(?:\\[^\]]|[^\\])+?\\\]|\\begin\{([a-z]+\*?)\}(?:\\.|[^\\])+?\\end\{\1\})[ \t]*$")
MATH = re.compile(r"\$\$(?=[^$\s])((?:\\.|[^\\$`])+?)\$\$|\$(?![\s$])((?:\\.|[^\\$`])+?)(?<!\s)\$|\\\((?:\\[^)]|[^\\`])+?\\\)", re.S)
NAMES = ("address article aside base basefont blockquote body caption center col colgroup dd details dialog dir div dl dt fieldset "
         "figcaption figure footer form frame frameset h1 h2 h3 h4 h5 h6 head header hr html iframe legend li link main menu menuitem "
         "nav noframes ol optgroup option p param section source summary table tbody td tfoot th thead title tr track ul").split()
HTML = re.compile(rf"</?(?:{'|'.join(NAMES)})(?=[ \t>]|/>|$)", re.I)  # opens a block that a blank line ends
MARGIN = re.compile(rf"</?(?:{'|'.join(NAMES)}|pre|script|style|textarea|canvas|group|hgroup|map|math|noscript|object|output|progress|video)"
                    r"(?=[\s/>]|$)", re.I)  # what the renderer takes for a block at the start of a line
VOID = set("area base basefont br col embed frame hr img input link meta param source track wbr".split())  # tags without an end
RAW = [(re.compile(a, re.I), re.compile(b, re.I)) for a, b in (  # what opens a block that only its end closes
    (r"<(?:pre|script|style|textarea)(?=[\s>]|$)", r"</(?:pre|script|style|textarea)>"), ("<!--", "-->"), (r"<\?", r"\?>"),
    (r"<!\[CDATA\[", r"\]\]>"), ("<!(?-i:[A-Z])", ">"))]
TEXT = re.compile(r"</?(?:title|textarea|style|xmp|iframe|noembed|noframes|script|plaintext)\b", re.I)  # tags GitHub shows as text
HIDDEN = re.compile(r"<!--(?:-?>|.*?-->)|<\?.*?\?>|<!\[CDATA\[.*?\]\]>|<![a-z]+\s[^>]*>", re.I | re.S)  # markup a browser does not show
TAG = re.compile(r"""<(?:/(?=[a-z\d-]+\s*>))?([a-z][a-z\d-]*)"""
                 r"""(?:\s+[a-z_:][\w.:-]*(?:\s*=\s*(?:[^\s"'=<>`]+|'[^']*'|"[^"]*"))?)*\s*/?>""", re.I)
PIECE = re.compile(rf"(?P<hidden>{HIDDEN.pattern}|<![a-z][^>]*>?|<(?:!--|\?|!\[CDATA\[).*)|(?P<tag>{TAG.pattern})|(?P<odd></?[a-z][^>]*(?:>|\Z))|[^<]+|<", re.I | re.S)
AUTOLINK = re.compile(r"<([a-z][a-z\d.+-]{1,31}:[^\s<>]*|[\w.!#$%&'*+/=?^`{|}~-]+@[a-z\d](?:[a-z\d-]{0,61}[a-z\d])?(?:\.[a-z\d](?:[a-z\d-]{0,61}[a-z\d])?)*)>", re.I | re.A)
START = re.compile(r"[\\`$<&{|]|(?<![a-z])(?:https?|ftp)://|(?<![^\s*_~(])(?-i:www\.)", re.I)  # what `inline` reads from left to right
SITE = re.compile(r"(?:\w+://(?=[^\W_])|(?=[\w-]+\.))((?:\\?[a-z\d_.-])*)", re.I)  # the host of a bare address
MAIL = re.compile(r"(?<![\w.+-])(?<!(?<![a-zA-Z\d])xmpp:)(?<!(?<![a-zA-Z\d])mailto:)(?:[\w.+-]*(?<![a-zA-Z\d])(?:mailto|(xmpp)):)*[\w.+-]+@(?(1)(?=[\w/-]*\.[a-zA-Z\d])(?:[\w/-]|\.(?=[a-zA-Z\d]))+(?![\w/-]|\.[a-zA-Z\d])"
                  r"|(?=[\w-]*\.[a-zA-Z\d])(?:[\w-]|\.(?=[a-zA-Z\d]))+(?![\w-]|\.[a-zA-Z\d]))(?!@)(?<=[a-zA-Z])", re.A)
PRE = re.compile(r"<pre(?=[\s>]).*?(?:</pre\s*>|\Z)", re.I | re.S)
ATTRIBUTE = re.compile(r"""(\s)([\w:.-]+)\s*=\s*("[^"]*"|'[^']*'|[^\s"'=<>`]+)""")
POINTY = re.compile(r"<(?:\\[^\n]|[^<>\\\n])*>")
STEP = re.compile(rf"(?:\\[{re.escape(string.punctuation)}]|[^() \t-\r])+|[()]")  # of a link's URL, up to a parenthesis or one
TITLE = r"""(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\((?:\\.|[^()\\])*\))"""
OPEN = re.compile(r"\([ \t-\r]*")
TITLED = re.compile(rf"(?:\s+({TITLE}))?\s*\)", re.S)  # what follows the URL of `[label](url "title")`
TITLES = re.compile(rf"\s+({TITLE})", re.S)
DEFINED = re.compile(rf"(\s+{TITLE})?[ \t]*(?:\n|$)", re.S)  # and that of a definition
LABEL = re.compile(r"\[((?:\\.|[^\[\]\\]){0,1000})\]", re.S)
DEFINITION = re.compile(r" *\[(?!\s*\])((?:\\.|[^\[\]\\]){1,1000})\]:\s*", re.S)
INERT = "<b></b>"  # shows nothing; before a tag at the margin, the renderer reads the tag as inline text, and what follows as Markdown
ENTITY = re.compile(r"&(?:#\d{1,7}|#[xX][\da-fA-F]{1,6}|(\w+));")


def literal(text: str) -> str:
    """Characters as entities, which no rule of the renderer reads as markup."""
    return "".join(f"&#{ord(c)};" for c in text)


def shown(text: str) -> str:
    """Text with every character that could be markup as an entity."""
    return re.sub(r"[^\w\s;,()/%-]|_", lambda m: literal(m[0]), text)


def plain(text: str) -> str:
    """A link's URL or title without its escapes and entities."""
    return re.sub(rf"\\([{re.escape(string.punctuation)}])|{ENTITY.pattern}", lambda m: m[1] or entity(m[0]), text)


def entity(text: str) -> str:
    """The character of an entity; a browser also reads old names without `;`, GitHub does not (`&region=`)."""
    m = ENTITY.fullmatch(text)
    return html.unescape(text) if not m[1] or m[1] + ";" in html5 else text


def guarded(value: str) -> str:
    """An attribute's value without the characters that the renderer reads before it reads the tag."""
    return re.sub(r"[\\`\[\]!$<>|{}]", lambda m: literal(m[0]), value)


def target(text: str, at: int) -> int | None:
    """Where the link's URL at `at` ends: `<...>`, or up to a blank or a `)` it did not open, 32 parentheses deep."""
    if text[at:at + 1] == "<":
        m = POINTY.match(text, at)
        return m and m.end()
    depth = 0
    while m := STEP.match(text, at):
        depth += (m[0] == "(") - (m[0] == ")")
        if depth > 32:
            return None
        if depth < 0:
            break
        at = m.end()
    return at


def brief(label: str) -> bool:
    """Whether a link's label has at most the 1000 bytes GitHub reads."""
    return len(label.encode()) <= 1000


def key(label: str) -> str:
    return " ".join(label.split()).casefold()


def after(line: str, k: int, at: int) -> str:
    """`line` from its character `k` on, the tabs it then starts with as spaces up to the next of the stops every four
    columns; the line starts in column `at`."""
    rest, at = line[k:], (at + k) % 4
    pad = rest[:len(rest) - len(rest.lstrip(" \t"))]
    return (" " * at + pad).expandtabs(4)[at:] + rest[len(pad):]


class Box:
    """An open quote (`>`), list item (its marker) or box (``)."""

    def __init__(self, mark: str, width: int = 0):
        self.mark, self.width = mark, width  # width: the indentation of its lines
        self.fresh = mark not in (">", "")  # whether its marker is still to be written
        self.several = False  # whether it holds blocks a blank line parts
        self.bare = True  # whether it holds no other container yet

    def kind(self) -> str:
        """Neighbours of one kind belong to one list."""
        return self.mark[-1] if self.mark else ""


class Reader:
    """Reads a document line by line, writing each block once it ends: `out` the lines, `heads` (source line, text) of
    each heading, `refs` the link definitions. `inline` writes a text, `ids` the headings' ids by source line."""

    def __init__(self, inline=lambda text, cell=False: text, ids: dict[int, str] | None = None, raw=lambda text: text):
        self.inline, self.ids, self.raw = inline, ids or {}, raw
        self.out, self.heads, self.refs = [], [], {}
        self.stack, self.shown, self.gap = [], [], False  # open containers; those of the last block; blank line since
        self.run = None  # the containers of the last block if it was raw HTML without a block element
        self.leaf, self.rows, self.info = "", [], None  # the open block: its kind, its lines and what ends or opens it

    def read(self, text: str) -> Reader:
        self.lines = text.split("\n")
        for n, line in enumerate(self.lines):
            self.line(n, after(line, 0, 0))
        self.close(0)
        return self

    def line(self, n: int, rest: str) -> None:
        depth, at, short = 0, 0, False  # at: the column of `rest`; short: a blank line indented less than the last item

        def quoted(k: int) -> tuple[str, int]:
            """What follows a `>` that ends at `k`, and its column."""
            text = after(rest, k, at)
            return text.removeprefix(" "), at + k + text.startswith(" ")
        for c in self.stack:  # the containers this line stays in
            if c.mark == ">":
                if not (m := QUOTE.match(rest)):
                    break
                rest, at = quoted(m.end())
            elif not rest.strip(" \t"):
                rest, at, short = rest[c.width:], at + c.width, len(rest) < c.width
            elif rest.startswith(" " * c.width):
                rest, at = rest[c.width:], at + c.width
            else:
                break
            depth += 1
        whole = depth == len(self.stack)
        if whole and self.leaf in ("fence", "code", "html", "math") and self.inside(rest):
            return
        if self.leaf in ("fence", "code", "html"):
            self.end()
        opened = False
        while body := rest.strip(" \t"):
            col = len(rest) - len(rest.lstrip(" "))
            same = self.leaf in ("text", "math") and whole and not opened  # a paragraph this line could continue
            if col >= 4:
                break
            if m := QUOTE.match(rest):
                box, (rest, at) = Box(">"), quoted(m.end())
            elif RULE.match(body) and not (same and UNDERLINE.match(body)):
                break
            elif (m := ITEM.match(body)) and not (same and (m.end() == len(body) or m[2] and int(m[2]) != 1 or UNDERLINE.match(body))):
                text = after(rest, col + m.end(), at)
                pad = len(text) - len(text.lstrip(" "))
                pad = pad if text.strip(" \t") and pad < 5 else 1
                box, rest = Box(m[1] or f"{int(m[2])}{m[3]}", col + m.end() + pad), text[pad:]
                at += box.width
            else:
                break
            if not opened:
                self.close(depth)
            if self.stack:
                self.stack[-1].bare = False
            self.stack.append(box)
            opened = True
        if not body:
            if not opened:
                self.close(depth - (whole and short and not self.leaf and self.stack[-1].fresh and self.stack[-1].bare))  # an item empty so far ends
                self.gap = True
            return
        start = self.starts(rest, whole and not opened, n)
        if not whole and not opened:
            if self.leaf == "text" and not start:  # a lazy line of the paragraph
                self.rows.append((n, rest.lstrip(" \t")))
                return
            self.close(depth)
        self.begin(n, rest, body, start)

    def inside(self, rest: str) -> bool:
        """Whether the open fence, code, raw HTML or formula takes the line."""
        if self.leaf == "fence":
            mark, col = self.info[0], self.info[1]
            if re.match(rf" {{0,3}}{re.escape(mark[0])}{{{len(mark)},}}[ \t]*$", rest):
                self.end()
            else:
                self.rows.append(rest[min(col, len(rest) - len(rest.lstrip(" "))):])
            return True
        if self.leaf == "code":
            if rest.strip(" \t") and not rest.startswith("    "):
                return False
            self.rows.append(rest[4:])
            return True
        if self.leaf == "html":
            if self.info is None and not rest.strip(" \t"):
                return False
            self.rows.append(rest)
            if self.info and self.info.search(rest):
                self.end()
            return True
        if not rest.strip(" \t"):
            return False
        self.rows.append((self.rows[-1][0] + 1, rest))
        if DISPLAY.match("\n".join(r.lstrip() for _, r in self.rows)):
            self.end()
        return True

    def starts(self, rest: str, same: bool, n: int | None = None) -> str:
        """The kind of block the line opens, "" for text; `same`: a paragraph open here stands in the same container;
        `n`: the line's number, without which it opens no formula."""
        body, text = rest.strip(" \t"), self.leaf == "text"
        if rest.startswith("    "):
            return "" if text else "code"
        if text and same and UNDERLINE.match(body):
            return "underline"
        if RULE.match(body):
            return "rule"
        if HEADING.match(body):
            return "heading"
        if FENCE.match(body):
            return "fence"
        if HTML.match(body) or any(a.match(body) for a, _ in RAW):
            return "html"
        if not (text and same) and (m := TAG.match(body)) and m[1] and m.end() == len(body):  # any other tag alone on its line
            return "html"
        if n is not None and body.startswith(("$$", "\\[", "\\begin{")) and DISPLAY.match(
                "\n".join([body, *itertools.takewhile(lambda l: l.strip(" \t>"), self.lines[n + 1:])])):
            return "math"
        if text and same and not self.info and SEPARATOR.match(body) and self.rows[-1][1].rstrip(" \t") != "|" and len(cells(body)) == len(cells(self.rows[-1][1])):
            return "table"
        return "box" if not text and BOX.match(body.expandtabs(4)) else ""

    def begin(self, n: int, rest: str, body: str, start: str) -> None:
        if self.leaf == "table" and not start and body != "|":
            self.rows.append(body)
            return
        if start == "underline":
            self.define()
            if self.rows:
                self.heading(self.rows[0][0], 1 if body[0] == "=" else 2, "\n".join(r for _, r in self.rows).rstrip(" \t"))
                self.leaf, self.rows = "", []
                return
            start = ""
        if start == "table":
            head = self.rows.pop()[1]
            self.rows = [(k, r.replace("\\|", "|")) for k, r in self.rows]  # as GitHub writes the text just above a table
            self.end()
            self.leaf, self.rows, self.info = "table", [head], cells(body)
            return
        if not start:
            if self.leaf != "text":
                self.end()
                self.leaf, self.info = "text", None
            elif SEPARATOR.match(body):
                self.info = True  # GitHub looks for a table once in a paragraph
            self.rows.append((n, rest.lstrip(" \t")))
            return
        before = self.rows if start == "math" and self.leaf == "text" else []
        if not before:
            self.end()
        if start == "rule":
            self.write(["---"])
        elif start == "heading":
            m = HEADING.match(body)
            text = m[2].strip(" \t")
            bare = text.rstrip("#")  # without the closing run, which a blank parts from the text
            self.heading(n, len(m[1]), text if bare and bare[-1] not in " \t" else bare.rstrip(" \t"))
        elif start == "box":
            m = BOX.match(body.expandtabs(4))
            self.write([m[1] + (f' "{self.inline(m[2])}"' if m[2] is not None else "")])
            self.stack.append(Box("", 4))
        else:
            self.leaf, self.rows, self.info = start, [], None
            if start == "fence":
                m = FENCE.match(body)
                self.info = m[1] or m[3], len(rest) - len(rest.lstrip(" ")), (m[2] or m[4] or "").strip()
            elif start == "math":
                self.rows, self.info = [(n, rest)], before
                if DISPLAY.match(body):
                    self.end()
            else:
                self.rows = [rest[4:] if start == "code" else rest]
                self.info = next((b for a, b in RAW if a.match(body)), None) if start == "html" else None
                if self.info and self.info.search(body):
                    self.end()

    def heading(self, n: int, level: int, text: str) -> None:
        self.heads.append((n, text))
        text = " ".join(self.inline(text).split("\n")).strip(" \t\n") or "<!-- -->"
        text = literal(text[0]) + text[1:] if text[0].isspace() else text
        text = text[:-1] + literal("#") if text[-1] == "#" else text
        self.write(["#" * level + f" {text}" + (f" {{#{self.ids[n]}}}" if n in self.ids else "")], True)

    def define(self) -> None:
        """Take the link definitions off the front of the paragraph; the first of an id counts."""
        text, at = "\n".join(r for _, r in self.rows), 0
        while (m := DEFINITION.match(text, at)) and brief(m[1]) and (stop := target(text, m.end())) and stop > m.end() and (rest := DEFINED.match(text, stop)):
            title = TITLES.match(text, stop)  # GitHub keeps one with text after it, which it shows too
            self.refs.setdefault(key(m[1]), (text[m.end():stop], title[1] if title else ""))
            at = rest.end()
        self.rows = self.rows[text.count("\n", 0, at) + (at == len(text) and not text.endswith("\n", 0, at)):] if at else self.rows

    def end(self) -> None:
        """Write the open block."""
        leaf, rows, self.leaf, self.rows = self.leaf, self.rows, "", []
        if leaf == "math":
            self.leaf, self.rows, self.info = "text" if self.info else "", self.info, None
            text = "\n".join(r.lstrip() for _, r in rows)
            if DISPLAY.match(text):
                self.end()
                self.write(text.rstrip().split("\n"))
                return
            for n, r in rows:  # no formula
                self.begin(n, r, r.strip(" \t"), self.starts(r, True))
            self.end()
        elif leaf == "text":
            self.rows = rows
            self.define()
            rows, self.rows = self.rows, []
            text = "\n".join(r for _, r in rows).rstrip(" \t\n")
            if rows:  # a task's box, which GitHub reads only where the item's marker starts the line
                m = self.stack and self.stack[-1].fresh and TASK.match(self.lines[rows[0][0]]) and re.match(r"\[([ xX])\](?:\s+|$)", text)
                rows = [INERT + r if MARGIN.match(r) else unblock(r) for r in self.inline(text[m.end():] if m else text).split("\n") if r.strip(" \t")] or ["" if m else "<!-- -->"]
                rows[0] = (f'<input type="checkbox" disabled{"" if m[1] == " " else " checked"}> ' if m else "") + rows[0]
                rows[0] = rows[0].rstrip(" ")
                self.write(rows, True)
        elif leaf in ("fence", "code"):
            info = self.info[2] if leaf == "fence" else ""
            while leaf == "code" and not rows[-1].strip(" \t"):
                rows.pop()
            mark = "`" * max([3] + [len(m) + 1 for r in rows for m in re.findall("`{3,}", r)])
            word = info.split()[0] if info else ""
            info = info if INFO.match(info) and "`" not in info else word if INFO.match(word) else ""
            self.write([mark + info, *(r.expandtabs(4) for r in rows), mark])
        elif leaf == "html":
            text = "\n".join(rows)
            if self.info and RAW[0][0].match(text.lstrip()) and not TEXT.match(text.lstrip()) and not self.info.search(text):
                text += "</pre>"
            text = PRE.sub(lambda m: m[0].replace("\n", "&#10;"), self.markup(text))  # one line, so that its text stays as it is
            rows = [unblock(r) for r in (r.strip(" \t") for r in text.split("\n")) if r]
            alone = not rows or not any(MARGIN.match(m[0]) and m.end() == len(rows[-1]) for m in TAG.finditer(rows[-1]))
            if self.run == self.stack and not (rows and MARGIN.match(rows[0])):  # images or links with only a blank line between share a line
                self.out[-1] += " " * bool(rows) + " ".join(rows)
                self.run = self.stack[:] if alone else None
                return
            if loose(rows):
                rows = [INERT + " ".join(rows)]
            self.write(rows or ["<!-- -->"], not rows)
            self.run = self.stack[:] if rows and alone else None
        elif leaf == "table":
            n = len(self.info)
            lines = [cells(r) for r in rows]
            line = lambda row: "| " + " | ".join(row) + " |"
            rows = [line([self.inline(c, True) for c in (r + [""] * n)[:n]]) for r in lines]
            if len(rows) == 1:  # the renderer would add an empty row
                align = [("center" if c[-1] == ":" else "left") if c[0] == ":" else "right" if c[-1] == ":" else "" for c in self.info]
                heads = [f'<th align="{a}">{self.inline(c)}</th>' for a, c in zip(align, lines[0])]
                self.write([INERT + f"<table><thead><tr>{''.join(heads)}</tr></thead></table>".replace(' align=""', "")])
                return
            self.write([rows[0], line([re.sub("-+", "---", c) for c in self.info]), *rows[1:]])

    def markup(self, text: str) -> str:
        """Raw HTML with every character that no tag holds as text for the renderer, without what a browser hides."""
        return "".join("" if m["hidden"] or m["odd"] else self.raw(m[0]) if m["tag"] and not TEXT.match(m[0]) else shown(html.unescape(m[0])).replace("\xa0", "&#160;")
                       for m in PIECE.finditer(text))

    def close(self, depth: int) -> None:
        """End the open block and the containers past the first `depth`."""
        self.end()
        if any(c.fresh for c in self.stack[depth:]):  # an empty item
            self.write(["<!-- -->"], True)
        del self.stack[depth:]

    def write(self, rows: list[str], simple: bool = False) -> None:
        """Write a block in the open containers; only a `simple` one, text, may stand on an item's first line."""
        self.run = None
        fresh = [k for k, c in enumerate(self.stack) if c.fresh]
        for k in fresh[:-1] if simple and fresh and self.stack[-1].fresh else fresh:
            self.put(self.stack[:k + 1], ["<!-- -->"])
        self.put(self.stack, rows)

    def put(self, stack: list[Box], rows: list[str]) -> None:
        same = next((k for k, (a, b) in enumerate(zip(stack, self.shown)) if a is not b), min(len(stack), len(self.shown)))
        new = stack[same] if same < len(stack) else None
        old = self.shown[same] if same < len(self.shown) else None
        if new and old and new.mark and old.mark and (new.kind() != old.kind() or new.mark == ">"):
            self.put(stack[:same], ["<!-- -->"])  # parts two lists or quotes
            old = None
        tight = new and new.fresh and not self.gap and (
            not old.several if old and old.mark else
            not old and same and stack[same - 1].width and stack[same - 1].mark and not stack[same - 1].several)
        prefix = lambda stack: "".join("> " if c.mark == ">" else "    " for c in stack)
        blank = lambda stack: prefix(stack[:max((k + 1 for k, c in enumerate(stack) if c.mark == ">"), default=0)]).rstrip()
        if self.out and not tight:
            self.out.append(blank(stack[:same]))
            for c in stack[:same]:
                c.several = True
        first = prefix(stack[:-1]) + stack[-1].mark.replace(")", ".") + " " if stack and stack[-1].fresh else prefix(stack)
        self.out += [first + rows[0]] + [prefix(stack) + r if r.strip(" \t") else blank(stack) for r in rows[1:]]
        for c in stack:
            c.fresh = False
        self.shown, self.gap = stack[:], False


def loose(rows: list[str]) -> bool:
    """Whether the renderer would misread raw HTML at the margin: an element that a later block closes, which holds
    Markdown after its blank line, or text on the line where an element ends."""
    tags = []  # the open ones the renderer takes for blocks
    for row in rows:
        for m in TAG.finditer(row):
            name = m[1].lower()
            if not tags and m.start() and MARGIN.match(m[0]):
                return True
            if m[0][1] == "/":
                del tags[max((k for k, t in enumerate(tags) if t == name), default=len(tags)):]
            elif name not in VOID and MARGIN.match(f"<{name}>"):
                tags.append(name)
            if not tags and MARGIN.match(m[0]) and row[m.end():]:
                return True
    return bool(tags)


def unblock(line: str) -> str:
    """A line of a paragraph, its start written so that it opens no block."""
    if line[:1] in tuple("#>+=-") or line[:1].isspace() or line.startswith(("!!!", "???")):
        return literal(line[0]) + line[1:]
    return re.sub(r"^(\d+)([.)])(?=[ \t]|$)", lambda m: m[1] + literal(m[2]), line)


def cells(row: str) -> list[str]:
    """The cells of a table row, split at every pipe that no backslash escapes, `\\|` read as a pipe."""
    out = re.split(r"(?<!\\)\|", row.strip(" \t"))
    out = out[len(out) > 1 and not out[0].strip():]
    out = out[:-1] if len(out) > 1 and not out[-1].strip() else out
    return [c.replace("\\|", "|").strip(" \t") for c in out]


def links(text: str, mask: str, refs: dict[str, tuple[str, str]]) -> list[tuple[int, int, int, str, str, bool]]:
    """(label start, label end, end, URL, title, whether an image) of each link of `text`, whose `mask` hides code, tags,
    formulas and escapes: `[label](url "title")`, `[label][id]`, `[id][]` and `[id]`. No link holds another."""
    out, openers, at = [], [], 0  # openers: [label start, whether an image, whether it may open a link]
    while m := re.compile(r"[\[\]]").search(mask, at):
        i, at = m.start(), m.end()
        if m[0] == "[":
            openers.append([at, i > 0 and mask[i - 1] == "!", True])
            continue
        if not openers:
            continue
        begin, image, active = openers.pop()
        if not active:
            continue
        if (found := OPEN.match(text, at)) and (stop := target(text, found.end())) and (rest := TITLED.match(text, stop)):
            url, title, stop = text[found.end():stop], rest[1] or "", rest.end()
        else:
            label = LABEL.match(text, at)
            label = label if label and brief(label[1]) else None
            ref = refs.get(key(label[1] if label and label[1].strip() else text[begin:i]))
            if not ref:
                continue
            (url, title), stop = ref, label.end() if label else at
        out.append((begin, i, stop, plain(url[1:-1] if url.startswith("<") else url), plain(title[1:-1]), image))
        at = stop
        if not image:
            for o in openers:
                o[2] = o[1]
    return out


def emphasis(text: str, mask: list[str], scope: list[int]) -> list[tuple[int, int, str]]:
    """(start, end, tag) of each delimiter of `*`, `_` and `~` that opens or closes emphasis; `scope` numbers the link
    label each position stands in, which no pair crosses."""
    out, by = [], {}
    kind = lambda c: 0 if not c or c.isspace() else 1 if c in string.punctuation or unicodedata.category(c)[0] == "P" else 2
    for m in re.finditer(r"\*+|_+|~+", "".join(mask)):
        before, after = text[max(0, m.start() - 99):m.start()], text[m.end():m.end() + 99]
        if m[0][0] != "~":  # GitHub looks past the tildes beside a run
            before, after = before.rstrip("~"), after.lstrip("~")
        a, b = kind(before[-1:]), kind(after[:1])
        left, right = b and (b == 2 or a < 2), a and (a == 2 or b < 2)
        under = m[0][0] == "_"
        opens, closes = left and (not under or not right or a == 1), right and (not under or not left or b == 1)
        if m[0][0] != "~" or len(m[0]) < 3:
            by.setdefault(scope[m.start()], []).append([m.start(), m.end(), m[0][0], len(m[0]), opens, closes])
    for runs in by.values():
        before = []  # the runs that may still open
        for run in runs:
            while run[5] and run[0] < run[1]:
                k = next((k for k in range(len(before) - 1, -1, -1) if before[k][2] == run[2] and (
                    not ((before[k][5] or run[4]) and (before[k][3] + run[3]) % 3 == 0 and (before[k][3] % 3 or run[3] % 3)))), None)
                if k is None:
                    break
                opener = before[k]
                if run[2] == "~" and opener[3] != run[3]:  # neither run counts then
                    del before[k:]
                    run[4] = False
                    break
                size = run[3] if run[2] == "~" else 2 if min(opener[1] - opener[0], run[1] - run[0]) > 1 else 1
                tag = "del" if run[2] == "~" else ("em", "strong")[size - 1]
                out += [(opener[1] - size, opener[1], f"<{tag}>"), (run[0], run[0] + size, f"</{tag}>")]
                opener[1], run[0] = opener[1] - size, run[0] + size
                del before[k + (opener[0] < opener[1]):]
            if run[4] and run[0] < run[1]:
                before.append(run)
    return out


def code(span: str, ticks: int) -> tuple[str, str]:
    """A code span for the renderer, which would strip it and misread `&#` or a block's mark after a line break, and its
    text."""
    text = span[ticks:-ticks].replace("\n", " ")
    text = text[1:-1] if text[0] == text[-1] == " " and text.strip() else text
    return (span if text == text.strip() and not re.search(r"&#|\n(?:[^\w`(]|\d+[.)])", span) else f"<code>{literal(text)}</code>"), text


def inline(text: str, refs: dict[str, tuple[str, str]], link=lambda url, image: url, cell: bool = False, tag=None) -> tuple[str, str]:
    """Inline text for the renderer, and its plain text. `link` gives the URL to write for one read, or None to keep
    the label alone; `tag` does so for one in a raw HTML tag, `link` by default."""
    mask, edits, i, depth, last = list(text), [], 0, 0, 0  # edits: (start, end, markup, plain text); depth: open brackets
    flat = re.search(r"<pre[\s>]", text, re.I)  # written on one line, which keeps its line breaks
    autos, chars = set(), {}  # where autolinks start; where an escape or entity starts -> its end and character

    def edit(end: int, markup: str, show: str) -> int:
        edits.append((i, end, markup, show))
        mask[i:end] = "\0" * (end - i)
        return end
    while m := START.search(text, i):
        i, c = m.start(), m[0]
        for b in re.findall(r"[\[\]]", "".join(mask[last:i])):
            depth = depth + 1 if b == "[" else max(0, depth - 1)
        last = i
        if len(c) > 1:
            url = re.match(r"[^ \t-\r<]*", text[i:])[0]
            short = i + len(url) == len(text) and (url[-1] in "_." or "://" not in c)  # GitHub leaves the text's last character out
            site = None if depth else SITE.match(url[:-1] if short else url)
            if not site or "_" in "".join(site[1].split(".")[-2:]):
                i += len(c)
                continue
            while url[-1] in "?!.,:;*_~'\"" or url[-1] == ")" and url.count(")") > url.count("("):
                url = re.sub(r"(?:&[a-zA-Z]+;|.)$", "", url)
            i = edit(i + len(url), f"[{shown(url)}]({'' if '://' in c else 'http://'}{escaped(url)})", url)
        elif c in "\\$" and (m := MATH.match(text, i)):
            show = f"${m[1]}$" if m[1] else m[0]
            i = edit(m.end(), show.replace("|", "&#124;") if cell else show, show)
        elif c == "\\" and text[i + 1:i + 2] in tuple(string.punctuation):
            chars[i] = i + 2, text[i + 1]
            i = edit(i + 2, literal(text[i + 1]), text[i + 1])
        elif c == "\\" and text[i + 1:i + 2] == "\n":
            i = edit(i + 2, "<br>\n", " ")
        elif c == "`":
            run = re.compile("`+").match(text, i)
            close = next((r for r in re.compile("`+").finditer(text, run.end()) if len(r[0]) == len(run[0])), None)
            i = edit(close.end(), *code(text[i:close.end()].replace("\n", " " if flat else "\n"), len(run[0]))) if close else edit(run.end(), literal(run[0]), run[0])
        elif c == "<" and (m := AUTOLINK.match(text, i)):
            show = ENTITY.sub(lambda m: entity(m[0]), m[1])
            to = ("" if ":" in show else "mailto:") + escaped(show)
            autos.add(i)
            i = edit(m.end(), f"[{shown(show)}]({to})", show)
        elif c == "<" and (m := HIDDEN.match(text, i)):
            i = edit(m.end(), INERT, "")  # parts what stands beside it, as the comment does
        elif c == "<" and (m := TAG.match(text, i)) and not TEXT.match(m[0]):
            i = edit(m.end(), retarget(m[0], tag or link), "")
        elif c == "&" and (m := ENTITY.match(text, i)) and (not m[1] or m[1] + ";" in html5):
            chars[i] = m.end(), html.unescape(m[0])
            i = edit(m.end(), m[0], html.unescape(m[0]))
        else:
            i = edit(i + 1, literal(c), c)
    scope, images = [0] * len(text), []
    found = links(text, "".join(mask), refs)
    for k, (a, b, end, url, title, image) in enumerate(sorted(found), 1):
        to = link(url, image)
        edits = [(*e[:2], shown(e[3]), e[3]) if e[0] in autos and a <= e[0] < b and not image else e for e in edits if not b <= e[0] < end]
        mask[b:end] = "\0" * (end - b)
        scope[a:b] = [k] * (b - a)
        title = f' "{shown(title)}"' if title else ""
        mask[a - 1 - image:a] = "\0" * (1 + image)
        if image:
            images.append((a, b, end, f"]({escaped(to)}{title})" if to else ""))
        else:
            edits += [(a - 1, a, "[" * (to is not None), ""), (b, end, f"]({escaped(to)}{title})" if to is not None else "", "")]
    edits += [(*m.span(), "<br>\n" if m[0][-3:-1] == "  " else "\n", " ") for m in re.finditer(r"(?<![ \t])[ \t]+\n", "".join(mask))]
    for a, b, tag in emphasis(text, mask, scope):
        edits.append((a, b, tag, ""))
        mask[a:b] = "\0" * (b - a)
    seen, at, k = [], [], 0  # the text without the backslashes and entities that write its characters; where each stands
    while k < len(text):
        end, show = chars.get(k, (k + 1, mask[k]))
        seen.append(show)
        at += [(k, end)] * len(show)
        k = end
    seen, k = "".join(seen), 0
    while m := MAIL.search(seen[k:]):  # what follows an address may be another at once
        start, end, k = at[k + m.start()][0], at[k + m.end() - 1][1], k + m.end()
        if not any(a - 1 <= start < stop for a, _, stop, *_ in found):
            edits = [e for e in edits if not start <= e[0] < end]
            edits.append((start, end, f"[{shown(m[0])}]({'' if ':' in m[0] else 'mailto:'}{m[0]})", m[0]))
            mask[start:end] = "\0" * (end - start)
    edits += [(k, k + 1, literal(c), c) for k, c in enumerate(mask) if c in "*_~[]"]
    edits, alt = sorted(edits, key=lambda e: e[:2]), {}  # alt: where an image starts -> its end and its label's text

    def pieces(a: int, b: int, inside: bool):
        """(literal text, markup, plain text) of `text[a:b]`; an image's plain text counts only `inside` another."""
        k = bisect.bisect_left(edits, (a,))
        while k < len(edits) and edits[k][0] < b:
            start, end, new, seen = edits[k]
            if start >= a:
                if inside:  # as GitHub writes an image's alternative text
                    seen = alt[start][1] if start in alt else seen or text[start:end] * (text[start] == "<")
                yield text[a:start], new, seen
                a = end
            k = bisect.bisect_left(edits, (a,), k + 1)
        yield text[a:b], "", ""
    for a, b, end, target in reversed(sorted(images)):  # the innermost first
        label = "".join(t + seen for t, _, seen in pieces(a, b, True)).replace("\n", " ")
        alt[a - 2] = end, label
        edits.insert(bisect.bisect_left(edits, (a - 2,)), (a - 2, end, f"![{shown(label)}{target}" if target else shown(label), ""))
    out = list(pieces(0, len(text), False))
    markup = "".join((t[:-1] + literal("!") if new[:1] == "[" and t[-1:] == "!" else t) + new for t, new, _ in out)
    return markup.replace("\n", "&#10;" if flat else "\n"), "".join(t + seen for t, _, seen in out)


def escaped(url: str) -> str:
    """A URL as a link's target, without a character that ends it or that another rule reads."""
    return re.sub(r"[\s()<>`$|\\\"'\[\]]", lambda m: quote(m[0]), url).replace("&", "&amp;")


def retarget(tag: str, link) -> str:
    """A raw HTML tag on one line, with the URLs of its `href` and `src` replaced."""
    def new(m: re.Match) -> str:
        value = ENTITY.sub(lambda m: entity(m[0]), m[3].strip("\"'"))
        name = m[2].lower()
        if name not in ("href", "src"):
            return f"{m[1]}{m[2]}={guarded(m[3])}"
        to = link(value, name == "src")
        if to is None:  # without a target, a link shows its text alone
            return "" if name == "href" else f"{m[1]}{m[2]}={guarded(m[3])}"
        return f'{m[1]}{m[2]}="{guarded(html.escape(to))}"'
    return ATTRIBUTE.sub(new, re.sub(r"\s*\n\s*", " ", tag))


@functools.lru_cache(maxsize=4096)
def outline(markdown: str) -> tuple[list[tuple[int, str]], dict[str, tuple[str, str]]]:
    """The headings of a document as (line, text) and its link definitions, id -> URL and title."""
    reader = Reader().read(markdown)
    return sorted(reader.heads), reader.refs


def slug(title: str, refs: dict[str, tuple[str, str]] = {}) -> str:
    """Heading id as GitHub forms it: the text without its markup, lowercased, all but letters, marks, digits, connectors,
    hyphens and spaces removed, spaces as hyphens; without the underscores at a word's edge (`tidy`);
    `section` when nothing stays."""
    text = inline(title, refs)[1].replace("\n", " ").lower()
    return tidy("".join("-" if c == " " else c for c in text if c in "- " or unicodedata.category(c)[0] in "LM"
                        or unicodedata.category(c) in ("Nd", "Nl", "Pc"))) or "section"


def tidy(anchor: str) -> str:
    """An id without the underscores at a word's edge, which could open or close emphasis where it is written."""
    return re.sub(r"(?<![^-])_+|_+(?![^-])", "", anchor)


def numbered(slugs: list[str]) -> list[str]:
    """The slugs of a page's headings made unique as on GitHub: `x`, `x-1`, `x-2`."""
    ids, count = {}, {}
    for s in slugs:
        k, i = count.get(s, 0), s
        while i in ids:
            k += 1
            i = f"{s}-{k}"
        ids[i], count[s] = None, k
    return list(ids)


def heading_ids(markdown: str) -> dict[int, str]:
    """Line index -> id of each heading of a document."""
    heads, refs = outline(markdown)
    return dict(zip([n for n, _ in heads], numbered([slug(t, refs) for _, t in heads])))


def rewrite(markdown: str, ids: dict[int, str], refs: dict[str, tuple[str, str]], link=lambda url, image: url, tag=None) -> str:
    """The document for the renderer: headings with their `ids`, links with the URLs `link` gives, those in raw HTML tags
    with the URLs `tag` gives (`link` by default)."""
    refs = {**outline(markdown)[1], **refs}
    reader = Reader(lambda text, cell=False: inline(text, refs, link, cell, tag)[0], ids, lambda text: retarget(text, tag or link))
    return "\n".join(reader.read(markdown).out)
