"""Links between pages, packages and source files.

In the source a link is one of

- a relative path, as Markdown on a forge resolves it;
- ``xdoc:PACKAGE/PATH[#FRAGMENT]``, a file in another package's repository
  (``PATH`` relative to that repository's top);
- an absolute URL.

When built, a link whose target is a page becomes a link to that page.  Any
other file in a known package becomes a link to that file on the forge at
the commit being documented.
"""

from __future__ import annotations

import os
import posixpath
import re

from .model import Page, Site

LINK = re.compile(r"(?<!\\)(\]\()([^)\s]+)((?:\s+\"[^\"]*\")?\))")
IMAGE = re.compile(r"\.(svg|png|jpe?g|gif)$", re.I)
FENCE = re.compile(r"^(```+|~~~+)")


def resolve(site: Site, page: Page, target: str) -> tuple[str, str | None, str | None]:
    """Return (kind, package, path): kind is url, anchor, file or bad."""
    if target.startswith("#"):
        return "anchor", None, None
    if target.startswith("xdoc:"):
        pname, _, path = target[5:].partition("/")
        return ("file", pname, path) if pname in site.packages else ("bad", pname, path)
    if re.match(r"^[a-z][a-z0-9+.-]*:", target):
        return "url", None, None
    path = posixpath.normpath(posixpath.join(posixpath.dirname(page.path), target))
    return ("bad", page.package.name, path) if path.startswith("..") else ("file", page.package.name, path)


def each_link(body: str):
    """Yield (line number, match) for links outside code blocks."""
    fence = None
    for n, line in enumerate(body.split("\n")):
        if m := FENCE.match(line):
            fence = None if fence and line.startswith(fence) else (fence or m.group(1))
            continue
        if fence or line.startswith("    "):
            continue  # fenced or indented code
        for m in LINK.finditer(re.sub(r"`[^`]*`", lambda c: " " * len(c.group(0)), line)):
            yield n, m


def check(site: Site, page: Page) -> list[str]:
    errors, pages = [], site.by_address()
    for n, m in each_link(page.body):
        target, _, _frag = m.group(2).partition("#")
        kind, pname, path = resolve(site, page, m.group(2) if not target else target)
        if kind in ("url", "anchor"):
            continue
        pkg = site.packages.get(pname) if pname else None
        if kind == "bad" or pkg is None:
            errors.append(f"{page.address}: link '{m.group(2)}': unknown package or path outside the repository")
        elif pkg.root is None:
            continue  # source not available: cannot tell
        elif f"{pname}/{path}" not in pages and not (pkg.root / path).exists():
            errors.append(f"{page.address}: link '{m.group(2)}': no such file {pname}/{path}")
    return errors


def rewrite(site: Site, page: Page, body: str, ext: str = ".html") -> str:
    """Rewrite links for a built site rooted at the site paths."""
    pages = site.by_address()
    out, lines = [], body.split("\n")
    hits: dict[int, list[re.Match]] = {}
    for n, m in each_link(body):
        hits.setdefault(n, []).append(m)
    for n, line in enumerate(lines):
        for m in reversed(hits.get(n, [])):
            target, sep, frag = m.group(2).partition("#")
            kind, pname, path = resolve(site, page, target or "#")
            if kind != "file" or IMAGE.search(target):
                continue  # figures stay relative: the build copies or embeds them
            if dest := pages.get(f"{pname}/{path}"):
                new = os.path.relpath(dest.site, posixpath.dirname(page.site) or ".")
                new = re.sub(r"\.md$", ext, new) + sep + frag
            elif asset := site.asset(pname, path):
                new = os.path.relpath(asset, posixpath.dirname(page.site) or ".")
            else:
                new = site.packages[pname].blob_url(path) or m.group(2)
            line = line[:m.start(2)] + new + line[m.end(2):]
        out.append(line)
    return "\n".join(out)
