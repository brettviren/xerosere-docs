"""The xdoc command line."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import click

from . import build as _build
from . import directives, links, track
from .model import GUIDE, MAIN, Site, cache_dir, git

STATUSES = ("placeholder", "draft", "reviewed")
# Paths that are valid only where the text was written.
LOCAL = re.compile(r"(/home/[a-z_][\w.-]*|/Users/[\w.-]+|/nfs/[\w./-]*|/data/\d[\w./-]*|/scratch/[\w./-]+)")


def local_paths(text: str) -> list[tuple[int, str]]:
    return [(n, m.group(1)) for n, line in enumerate(text.split("\n"), 1) for m in LOCAL.finditer(line)]


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
@click.option("-C", "--root", type=click.Path(path_type=Path), help="The xerosere-docs directory (default: found from here, or XDOC_ROOT).")
@click.pass_context
def main(ctx, root):
    """Build and maintain the xerosere documentation."""
    ctx.obj = lambda: Site.load(root)


@main.command()
@click.pass_obj
def packages(load):
    """List the packages, where their source was found and their version."""
    site = load()
    for p in site.packages.values():
        n = sum(1 for pg in site.pages if pg.package is p)
        click.echo(f"{p.name:28} {p.kind:9} {p.version:18} {n:3} pages  {p.root or '(source not found)'}")


@main.command()
@click.option("-v", "--viewpoint", help="Only pages of this viewpoint.")
@click.pass_obj
def pages(load, viewpoint):
    """List every page: site path, status, viewpoint, source address."""
    site = load()
    for p in _build.order(site):
        if viewpoint and p.front.get("viewpoint") != viewpoint:
            continue
        click.echo(f"{p.site:60} {str(p.front.get('status', '-')):12} {str(p.front.get('viewpoint', '-')):7} {p.address}")


@main.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option("-l", "--list", "names", is_flag=True, help="Print only the file names.")
@click.pass_obj
def guidelines(load, path, names):
    """Print the guidelines that govern PATH, broadest first.

    Give this output to whoever (human or LLM) writes or edits PATH.
    """
    site = load()
    for g in site.guidelines(path):
        if names:
            click.echo(g)
        else:
            click.echo(f"\n<!-- ===== {g} ===== -->\n\n{g.read_text().rstrip()}\n")


@main.command()
@click.option("--diff", is_flag=True, help="Show the code changes behind each stale page.")
@click.pass_obj
def status(load, diff):
    """Report pages whose tracked code has changed since they were checked."""
    site = load()
    found = track.status(site)
    for f in found:
        click.echo(f"{f.level:9} {f.page.address}  [{f.package}] {f.detail}")
        if diff and f.level == "stale":
            pkg = site.packages[f.package]
            click.echo(git(pkg.root, "diff", f.at, "HEAD", "--", *f.paths))
    tracked = sum(1 for p in site.pages if track.entries(p))
    click.echo(f"{tracked} of {len(site.pages)} pages track code; "
               f"{sum(f.level == 'stale' for f in found)} stale, "
               f"{sum(f.level == 'behind' for f in found)} behind their notebook, "
               f"{sum(f.level == 'unstamped' for f in found)} unstamped, "
               f"{sum(f.level == 'error' for f in found)} errors")


@main.command()
@click.argument("pages", nargs=-1, required=True)
@click.pass_obj
def stamp(load, pages):
    """Record that PAGES agree with the current code.

    Sets each ``tracks`` entry's ``at`` to its package's current commit.  Do
    this only after reading the diff (xdoc status --diff) and updating the
    text.
    """
    site = load()
    for spec in pages:
        page = site.find(spec)
        if page is None:
            raise click.ClickException(f"no such page: {spec}")
        click.echo(f"{page.address}: {track.stamp(site, page)} entries updated")


@main.command()
@click.pass_obj
def sync(load):
    """Regenerate the generated regions (snippets, indexes) in the source."""
    site = load()
    bad = 0
    for page in site.pages:
        text = page.file.read_text()
        new, changed, errors = directives.expand(site, page, text)
        for e in errors:
            click.echo(f"error     {e}")
        bad += len(errors)
        if new != text:
            page.file.write_text(new)
            for c in changed:
                click.echo(f"updated   {c}")
    sys.exit(1 if bad else 0)


@main.command()
@click.pass_obj
def check(load):
    """Check front matter, links, generated regions and staleness.

    Exits non-zero on errors.  Stale and unstamped pages are warnings.
    """
    site = load()
    errors, warnings = [], []
    for page in site.pages:
        own = page.package.name == MAIN or page.front
        notebook = page.front.get("kind") == "notebook"
        if own:
            errors += [f"{page.address}:{n}: local path '{hit}' (use the environment's variables)"
                       for n, hit in local_paths(page.file.read_text())]
        if own and not page.is_guide:
            if "title" not in page.front:
                errors.append(f"{page.address}: front matter has no title")
            if not notebook and page.front.get("status") not in STATUSES:
                errors.append(f"{page.address}: status must be one of {', '.join(STATUSES)}")
            if (v := page.front.get("viewpoint")) and v not in site.viewpoints:
                errors.append(f"{page.address}: unknown viewpoint '{v}'")
        # A page not yet under these conventions (no front matter) only warns.
        (errors if own else warnings).extend(links.check(site, page))
        _, changed, errs = directives.expand(site, page, page.file.read_text())
        errors += errs
        warnings += [f"{c}: generated text is out of date (xdoc sync)" for c in changed]
    for script in sorted((site.root / "docs").rglob("*.sh")):
        errors += [f"{script.relative_to(site.root)}:{n}: local path '{hit}'"
                   for n, hit in local_paths(script.read_text())]
    for f in track.status(site):
        (errors if f.level == "error" else warnings).append(f"{f.page.address}: [{f.package}] {f.level}: {f.detail}")
    for name, p in site.packages.items():
        if p.root is None:
            warnings.append(f"package {name}: source not found (XDOC_SOURCE_PATH, or xdoc fetch)")
    for w in warnings:
        click.echo(f"warning   {w}")
    for e in errors:
        click.echo(f"error     {e}")
    click.echo(f"{len(site.pages)} pages, {len(errors)} errors, {len(warnings)} warnings")
    sys.exit(1 if errors else 0)


@main.command()
@click.argument("names", nargs=-1)
@click.pass_obj
def fetch(load, names):
    """Clone the packages whose source was not found into the cache."""
    site = load()
    for name, p in site.packages.items():
        if p.root is not None or (names and name not in names):
            continue
        if not p.url:
            click.echo(f"{name}: no url in xdoc.toml")
            continue
        dest = cache_dir() / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        click.echo(f"{name}: cloning {p.url} to {dest}")
        subprocess.run(["git", "clone", "--branch", p.cfg.get("ref", "main"), p.url, str(dest)], check=False)


@main.command()
@click.pass_obj
def lock(load):
    """Write xdoc.lock: the commit of each package these docs describe."""
    site = load()
    rows = ["# Written by xdoc lock.  The package commits this version of the docs describes.\n"]
    for name, p in site.packages.items():
        if name == MAIN or p.root is None:
            continue
        rows.append(f'[package.{name}]\ncommit = "{p.commit}"\nversion = "{p.version}"\n')
    (site.root / "xdoc.lock").write_text("\n".join(rows))
    click.echo(f"wrote {site.root / 'xdoc.lock'} ({len(rows) - 1} packages)")


@main.command()
@click.argument("target", type=click.Choice(["html", "pdf"]))
@click.option("-o", "--output", type=click.Path(path_type=Path), help="Output directory (default: build/TARGET).")
@click.option("--keep-tex", is_flag=True, help="pdf: also write the LaTeX.")
@click.pass_obj
def build(load, target, output, keep_tex):
    """Build the HTML site or the PDF."""
    site = load()
    out = output or site.root / "build" / target
    if target == "html":
        click.echo(f"{_build.build_html(site, out)} pages -> {out}/index.html")
    else:
        click.echo(f"-> {_build.build_pdf(site, out, keep_tex)}")
