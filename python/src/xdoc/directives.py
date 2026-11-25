"""Generated regions in the Markdown source.

A region is written as

    <!-- xdoc:NAME ARGS -->
    ...generated text...
    <!-- xdoc:end -->

The generated text is kept in the source, so the file reads correctly as it
is (on a forge, in an editor).  ``xdoc sync`` regenerates it and ``xdoc
check`` reports a region whose text no longer matches what would be made.

Directives:

``snippet PACKAGE:PATH [anchor=NAME | from=REGEX [to=REGEX]] [lang=L]``
    Source text from a file in a package, as a fenced code block.

``index viewpoint=VIEW [kind=KIND]``
    A list of links to every package page with that ``viewpoint`` in its front
    matter.
"""

from __future__ import annotations

import re
import shlex
import textwrap
from pathlib import Path

from .model import MAIN, Page, Site

REGION = re.compile(r"^<!-- xdoc:(?!end)(\w+)(.*?) -->\n(.*?)^<!-- xdoc:end -->\n", re.S | re.M)
LANGS = {".cpp": "cpp", ".hpp": "cpp", ".h": "cpp", ".cxx": "cpp", ".py": "python", ".jsonnet": "jsonnet",
         ".libsonnet": "jsonnet", ".sh": "bash", ".toml": "toml", ".json": "json", ".cmake": "cmake",
         ".yaml": "yaml", ".yml": "yaml", ".fcl": "text", ".md": "markdown", ".org": "org"}


class DirectiveError(Exception):
    pass


def parse_args(text: str) -> tuple[list[str], dict[str, str]]:
    pos, kw = [], {}
    for tok in shlex.split(text):
        if re.match(r"^\w+=", tok):
            k, v = tok.split("=", 1)
            kw[k] = v
        else:
            pos.append(tok)
    return pos, kw


def select(lines: list[str], kw: dict[str, str], where: str) -> list[str]:
    """Pick lines by a named anchor or by regular expressions.

    Neither depends on line numbers, so edits elsewhere in the file do not
    move the selection.
    """
    if name := kw.get("anchor"):
        begin = [i for i, l in enumerate(lines) if re.search(rf"xdoc:begin\s+{re.escape(name)}\b", l)]
        end = [i for i, l in enumerate(lines) if re.search(rf"xdoc:end\s+{re.escape(name)}\b", l)]
        if len(begin) != 1 or len(end) != 1 or end[0] < begin[0]:
            raise DirectiveError(f"{where}: anchor '{name}' needs exactly one xdoc:begin/xdoc:end pair")
        return lines[begin[0] + 1:end[0]]
    if pat := kw.get("from"):
        hits = [i for i, l in enumerate(lines) if re.search(pat, l)]
        if len(hits) != 1:
            raise DirectiveError(f"{where}: from=/{pat}/ matches {len(hits)} lines, need exactly 1")
        start = hits[0]
        if "to" not in kw:
            return lines[start:start + 1]
        for j in range(start + 1, len(lines)):
            if re.search(kw["to"], lines[j]):
                return lines[start:j + 1]
        raise DirectiveError(f"{where}: to=/{kw['to']}/ not found after the from line")
    return lines


def snippet(site: Site, page: Page, pos: list[str], kw: dict[str, str]) -> str:
    if not pos or ":" not in pos[0]:
        raise DirectiveError(f"{page.address}: snippet needs PACKAGE:PATH")
    pname, path = pos[0].split(":", 1)
    pkg = site.packages.get(pname)
    if pkg is None or pkg.root is None:
        raise DirectiveError(f"{page.address}: snippet: package '{pname}' unknown or source not found")
    src = pkg.root / path
    if not src.is_file():
        raise DirectiveError(f"{page.address}: snippet: no file {pname}:{path}")
    lines = select(src.read_text().splitlines(), kw, f"{page.address}: snippet {pos[0]}")
    code = textwrap.dedent("\n".join(lines)).strip("\n")
    fence = "````" if "```" in code else "```"
    return f"{fence}{kw.get('lang', LANGS.get(Path(path).suffix, ''))}\n{code}\n{fence}\n"


def index(site: Site, page: Page, pos: list[str], kw: dict[str, str]) -> str:
    viewpoint = kw.get("viewpoint")
    rows = []
    for p in sorted(site.pages, key=lambda p: (p.package.name, p.site)):
        if p.package.name == MAIN or p.is_guide or p.front.get("viewpoint") != viewpoint:
            continue
        if "kind" in kw and p.package.kind != kw["kind"]:
            continue
        rows.append(f"- [{p.package.name}: {p.title}](xdoc:{p.address})\n")
    return "".join(rows) or "*(nothing yet)*\n"


HANDLERS = {"snippet": snippet, "index": index}


def expand(site: Site, page: Page, text: str) -> tuple[str, list[str], list[str]]:
    """Regenerate every region.  Return (text, changed regions, errors)."""
    changed: list[str] = []
    errors: list[str] = []

    def one(m: re.Match) -> str:
        name, args, old = m.group(1), m.group(2), m.group(3)
        label = f"{page.address}: {name}{args}"
        if name not in HANDLERS:
            errors.append(f"{label}: unknown directive")
            return m.group(0)
        try:
            new = HANDLERS[name](site, page, *parse_args(args))
        except (DirectiveError, ValueError) as err:
            errors.append(str(err))
            return m.group(0)
        if new != old:
            changed.append(label)
        return f"<!-- xdoc:{name}{args} -->\n{new}<!-- xdoc:end -->\n"

    return REGION.sub(one, text), changed, errors
