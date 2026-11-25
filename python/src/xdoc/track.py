"""Keeping the text in step with the code.

A page names the code it describes in its front matter:

    tracks:
      - package: xerosere-jobs
        at: c78c5b9
        paths: [cfg/xsj/jobs/noise.jsonnet, src/noise_spectra.cpp]

``at`` is the commit of that package against which the text was last
checked.  The page is *stale* when any of ``paths`` differs between ``at``
and the package's current commit.  This needs no tags.  When tags exist, the
version label shown to readers (``git describe``) is the tag.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .model import FRONT, Page, Site, git


@dataclass
class Finding:
    page: Page
    package: str
    level: str      # stale | behind | unstamped | error
    detail: str
    at: str = ""
    paths: tuple[str, ...] = ()


def entries(page: Page) -> list[dict]:
    out = []
    for e in page.front.get("tracks") or []:
        e = dict(e)
        e.setdefault("package", page.package.name)
        e["paths"] = list(e.get("paths") or [])
        out.append(e)
    return out


ENTRY = re.compile(r"^## +(\d{4}-\d{2}-\d{2})\b", re.M)


def notebook_lag(page: Page) -> Finding | None:
    """A page made from a notebook that has entries newer than ``through``."""
    name = page.front.get("notebook")
    if not name:
        return None
    nb = page.file.parent / str(name)
    if not nb.is_file():
        return Finding(page, page.package.name, "error", f"notebook {name} not found")
    through = str(page.front.get("through") or "")
    newer = sorted(d for d in ENTRY.findall(nb.read_text()) if d > through)
    if newer:
        return Finding(page, page.package.name, "behind",
                       f"notebook {name} has {len(newer)} entries after {through or 'the start'} "
                       f"({newer[0]} .. {newer[-1]})")
    return None


def status(site: Site) -> list[Finding]:
    found: list[Finding] = []
    for page in site.pages:
        if lag := notebook_lag(page):
            found.append(lag)
        for e in entries(page):
            pkg = site.packages.get(e["package"])
            if pkg is None or pkg.root is None:
                found.append(Finding(page, e["package"], "error", "package unknown or source not found"))
                continue
            at = str(e.get("at") or "")
            if not at:
                found.append(Finding(page, pkg.name, "unstamped", "no 'at' commit; run xdoc stamp"))
                continue
            if not git(pkg.root, "rev-parse", "--verify", "-q", f"{at}^{{commit}}", check=False):
                found.append(Finding(page, pkg.name, "error", f"commit {at} not in the checkout"))
                continue
            changed = git(pkg.root, "diff", "--name-only", at, "HEAD", "--", *e["paths"]).split()
            if changed:
                found.append(Finding(page, pkg.name, "stale",
                                     f"{len(changed)} file(s) changed {at[:10]}..{pkg.commit[:10]}: "
                                     + ", ".join(changed[:6]) + (" ..." if len(changed) > 6 else ""),
                                     at, tuple(e["paths"])))
    return found


def stamp(site: Site, page: Page) -> int:
    """Set every ``at`` of a page to its package's current commit."""
    text = page.file.read_text()
    m = FRONT.match(text)
    if not m:
        return 0
    lines, pkg, n = m.group(1).split("\n"), page.package.name, 0
    # Line edits, not a YAML round trip: the front matter keeps its layout.
    in_tracks, pending = False, None
    for i, line in enumerate(lines):
        if re.match(r"^tracks:", line):
            in_tracks = True
            continue
        if in_tracks and re.match(r"^\S", line):
            in_tracks = False
        if not in_tracks:
            continue
        if re.match(r"^\s*-\s", line):
            pending = page.package.name
        if mm := re.match(r"^(\s*-?\s*)package:\s*(\S+)", line):
            pending = mm.group(2)
        if mm := re.match(r"^(\s*-?\s*)at:.*$", line):
            target = site.packages.get(pending or pkg)
            if target and target.root:
                new = f"{mm.group(1)}at: {target.commit[:10]}"
                n += new != line
                lines[i] = new
    page.file.write_text("---\n" + "\n".join(lines) + "\n---\n" + text[m.end():])
    return n
