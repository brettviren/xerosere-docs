"""Build the site: HTML pages, or one PDF, with pandoc."""

from __future__ import annotations

import html
import os
import posixpath
import re
import shutil
import subprocess
from datetime import date
from pathlib import Path

from . import directives, links, track
from .model import MAIN, Page, Site

PANDOC_FROM = "gfm"


def pandoc(*args: str, text: str | None = None) -> str:
    out = subprocess.run(["pandoc", *args], input=text, capture_output=True, text=True)
    if out.returncode:
        raise RuntimeError(f"pandoc {' '.join(args)}: {out.stderr.strip()}")
    return out.stdout


def highlight_css(style: str) -> str:
    """The CSS pandoc's highlighter needs, which it gives only via a template."""
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".html") as t:
        t.write("$highlighting-css$\n")
        t.flush()
        return pandoc("-f", "gfm", "-t", "html", f"--template={t.name}", f"--highlight-style={style}",
                      text="```c\nint x;\n```\n")


def prepared(site: Site, page: Page, ext: str) -> str:
    """A page's Markdown ready for pandoc: regions fresh, links rewritten."""
    body, _, errors = directives.expand(site, page, page.body)
    for e in errors:
        print(f"xdoc: warning: {e}")
    return links.rewrite(site, page, body, ext)


# ---- navigation ----

def order(site: Site) -> list[Page]:
    """Pages in reading order: viewpoints as listed in xdoc.toml, then packages."""
    tops = site.viewpoints + ["packages"]

    def key(p: Page):
        parts = p.site.split("/")
        top = tops.index(parts[0]) if parts[0] in tops else (-1 if len(parts) == 1 else len(tops))
        ranks = []
        for i, part in enumerate(parts[1:] if len(parts) > 1 else parts):
            last = i == len(parts) - (2 if len(parts) > 1 else 1)
            ranks.append((0 if part == "index.md" else 2 if part == "GUIDELINES.md" else 1, part) if last
                         else (1, part + "/"))
        return (top, ranks)

    return sorted(site.pages, key=key)


def nav_html(site: Site, pages: list[Page], here: Page) -> str:
    """A tree of links.  A directory is open when the current page is in it."""
    tree: dict = {}
    for p in pages:
        node = tree
        for part in p.site.split("/")[:-1]:
            node = node.setdefault(part + "/", {})
        node[p.site.split("/")[-1]] = p

    def rel(p: Page) -> str:
        return re.sub(r"\.md$", ".html", os.path.relpath(p.site, posixpath.dirname(here.site) or "."))

    def render(node: dict, prefix: str) -> str:
        out = ["<ul>"]
        for name, val in node.items():
            if isinstance(val, Page):
                if name == "index.md" and prefix:
                    continue
                label = "Guidelines" if val.is_guide else val.title
                cls = ' class="here"' if val is here else ""
                out.append(f'<li><a{cls} href="{rel(val)}">{html.escape(label)}</a></li>')
            else:
                idx = val.get("index.md")
                label = html.escape(idx.title if idx else name.rstrip("/"))
                head = f'<a{" class=here" if idx is here else ""} href="{rel(idx)}">{label}</a>' if idx else label
                is_open = here.site.startswith(prefix + name)
                inner = render(val, prefix + name) if is_open else ""
                out.append(f'<li class="dir{" open" if is_open else ""}">{head}{inner}</li>')
        out.append("</ul>")
        return "".join(out)

    return render(tree, "")


def footer_html(site: Site, page: Page, stale: set[str]) -> str:
    bits = [f"Source: <code>{html.escape(page.address)}</code> at <code>{html.escape(page.package.version)}</code>"]
    if page.front.get("kind") == "notebook":
        bits.append('<span class="status placeholder">notebook: a record of work, not a presentation</span>')
    if st := page.front.get("status"):
        bits.append(f'Status: <span class="status {html.escape(str(st))}">{html.escape(str(st))}</span>')
    if t := page.front.get("tested"):
        bits.append(f"Tested: {html.escape(str(t))}")
    for e in track.entries(page):
        pkg = site.packages.get(e["package"])
        if pkg and pkg.root:
            bits.append(f"Describes <code>{html.escape(pkg.name)}</code> as of "
                        f"<code>{html.escape(str(e.get('at') or 'unstamped'))}</code>")
    if page.address in stale:
        bits.append('<span class="status stale">the code has changed since this page was checked</span>')
    return " · ".join(bits)


def build_html(site: Site, out: Path) -> int:
    style = site.root / "style"
    template = (style / "page.html").read_text()
    out.mkdir(parents=True, exist_ok=True)
    css = (style / "xdoc.css").read_text()
    css += "\n/* pandoc highlighting */\n" + highlight_css("tango")
    dark = highlight_css("breezedark")
    css += "\n@media (prefers-color-scheme: dark) {\n" + dark + "\n}\n"
    (out / "xdoc.css").write_text(css)
    pages = order(site)
    stale = {f.page.address for f in track.status(site) if f.level == "stale"}
    version = site.packages[MAIN].version
    for page in pages:
        dest = (out / page.site).with_suffix(".html")
        dest.parent.mkdir(parents=True, exist_ok=True)
        body = pandoc("-f", PANDOC_FROM, "-t", "html", "--highlight-style=tango", text=prepared(site, page, ".html"))
        up = "../" * page.site.count("/")
        dest.write_text(template.format(
            title=html.escape(page.title), site=html.escape(site.cfg.get("site", {}).get("title", "Docs")),
            root=up, nav=nav_html(site, pages, page), body=body, footer=footer_html(site, page, stale),
            version=html.escape(version), date=date.today().isoformat()))
        # images and other files next to the page
        for m in re.finditer(r'<img[^>]+src="([^":]+)"', body):
            src = page.file.parent / m.group(1)
            if src.is_file():
                (dest.parent / m.group(1)).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest.parent / m.group(1))
    # Files kept beside the pages (scripts, figures, configuration) keep their place.
    for pkg in site.packages.values():
        droot = pkg.root / pkg.docs if pkg.root and pkg.kind != "external" else None
        if droot is None or not droot.is_dir():
            continue
        for f in droot.rglob("*"):
            rel = f.relative_to(pkg.root).as_posix()
            if f.is_file() and (dest_rel := site.asset(pkg.name, rel)):
                (out / dest_rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, out / dest_rel)
    return len(pages)


def build_pdf(site: Site, out: Path, keep_tex: bool = False) -> Path:
    """One PDF of every page in reading order, through LaTeX."""
    out.mkdir(parents=True, exist_ok=True)
    parts = []
    for page in order(site):
        if page.is_guide:
            continue
        body = prepared(site, page, ".html")
        # Figures: local ones by absolute path, remote ones as links.
        body = re.sub(r"!\[([^\]]*)\]\((https?://[^)\s]+)\)", r"[\1](\2)", body)
        body = re.sub(r"(!\[[^\]]*\]\()(?![a-z]+:)([^)\s]+)",
                      lambda m: m.group(1) + str((page.file.parent / m.group(2)).resolve()), body)
        if not re.search(r"^# ", body, re.M):
            body = f"# {page.title}\n\n{body}"
        # Headings below the title become sections of the page's chapter.
        parts.append(body.rstrip() + "\n")
    md = out / "xerosere.md"
    md.write_text("\n\n".join(parts))
    title = site.cfg.get("site", {}).get("title", "Docs")
    pdf = out / "xerosere.pdf"
    args = ["-f", PANDOC_FROM, str(md), "--toc", "--top-level-division=chapter", "-V", "documentclass=report",
            "-V", "geometry=margin=25mm", "-V", "colorlinks=true", "--highlight-style=tango",
            "-M", f"title={title}", "-M", f"subtitle=Version {site.packages[MAIN].version}",
            "-M", f"date={date.today().isoformat()}", f"--resource-path={site.root / 'docs'}"]
    header = site.root / "style" / "preamble.tex"
    if header.is_file():
        args += ["-H", str(header)]
    # lualatex needs a writable font cache; the default may not be (containers, sandboxes).
    os.environ.setdefault("TEXMFVAR", str(Path.home() / ".cache/xdoc/texmf-var"))
    Path(os.environ["TEXMFVAR"]).mkdir(parents=True, exist_ok=True)
    if keep_tex:
        pandoc(*args, "-s", "-o", str(out / "xerosere.tex"))
    pandoc(*args, "--pdf-engine=lualatex", "-o", str(pdf))
    return pdf
