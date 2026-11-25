"""The documentation set: the manifest, the packages and the pages.

A *site* is the tree of pages built from this repository's ``docs/`` and from
the ``docs/`` (or README) of each package named in ``xdoc.toml``.  A page is
one Markdown file.  Every page has a *site path* (where it lands in the built
site) and a *source address* ``(package, path in the package's repository)``.
"""

from __future__ import annotations

import os
import re
import subprocess
import tomllib
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

import yaml

MAIN = "xerosere-docs"
GUIDE = "GUIDELINES.md"
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def git(cwd: Path, *args: str, check: bool = True) -> str:
    out = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)
    if check and out.returncode:
        raise RuntimeError(f"git {' '.join(args)} in {cwd}: {out.stderr.strip()}")
    return out.stdout.strip()


def split_front(text: str) -> tuple[dict, str]:
    """Return (front matter, body) of a Markdown text."""
    m = FRONT.match(text)
    if not m:
        return {}, text
    return (yaml.safe_load(m.group(1)) or {}), text[m.end():]


@dataclass
class Package:
    name: str
    cfg: dict
    root: Path | None  # the checked-out source, None if not found

    @property
    def kind(self) -> str:
        return self.cfg.get("kind", "xerosere")

    @property
    def url(self) -> str:
        return self.cfg.get("url", "")

    @property
    def docs(self) -> str:
        return self.cfg.get("docs", "docs")

    @cached_property
    def commit(self) -> str:
        return git(self.root, "rev-parse", "HEAD") if self.root else ""

    @cached_property
    def version(self) -> str:
        """The version label: the tag when on one, else ``tag-N-gHASH``, else
        the abbreviated commit (a repository with no tags yet)."""
        if not self.root:
            return "?"
        return git(self.root, "describe", "--tags", "--always", "--dirty=+")

    def blob_url(self, path: str) -> str:
        if not self.url:
            return ""
        kind = "tree" if self.root and (self.root / path).is_dir() else "blob"
        return f"{self.url}/{kind}/{self.commit or self.cfg.get('ref', 'main')}/{path}"


@dataclass
class Page:
    package: Package
    path: str   # relative to the package root
    site: str   # relative to the site root, still ``.md``

    @property
    def file(self) -> Path:
        return self.package.root / self.path

    @cached_property
    def _parsed(self) -> tuple[dict, str]:
        return split_front(self.file.read_text())

    @property
    def front(self) -> dict:
        return self._parsed[0]

    @property
    def body(self) -> str:
        return self._parsed[1]

    @property
    def is_guide(self) -> bool:
        return self.file.name == GUIDE

    @property
    def title(self) -> str:
        if t := self.front.get("title"):
            return str(t)
        m = re.search(r"^# +(.+)$", self.body, re.M)
        if m:
            return m.group(1).strip()
        return Path(self.site).stem

    @property
    def address(self) -> str:
        return f"{self.package.name}/{self.path}"


@dataclass
class Site:
    root: Path
    cfg: dict
    packages: dict[str, Package] = field(default_factory=dict)
    pages: list[Page] = field(default_factory=list)

    @classmethod
    def load(cls, root: Path | None = None) -> "Site":
        root = find_root(root or Path.cwd())
        cfg = tomllib.loads((root / "xdoc.toml").read_text())
        site = cls(root, cfg)
        site.packages[MAIN] = Package(MAIN, cfg.get("site", {}) | {"docs": "docs"}, root)
        for name, pcfg in cfg.get("package", {}).items():
            site.packages[name] = Package(name, pcfg, find_source(root, name, pcfg))
        site._collect()
        return site

    @property
    def viewpoints(self) -> list[str]:
        return list(self.cfg.get("viewpoints", {}))

    def _collect(self) -> None:
        for pkg in self.packages.values():
            if not pkg.root or pkg.kind == "external":
                continue  # an external package's pages are in docs/packages/NAME/
            base = "" if pkg.name == MAIN else f"packages/{pkg.name}/"
            droot = pkg.root / pkg.docs
            found = sorted(droot.rglob("*.md")) if droot.is_dir() else []
            rels = [f.relative_to(droot).as_posix() for f in found]
            for f, rel in zip(found, rels):
                self.pages.append(Page(pkg, f.relative_to(pkg.root).as_posix(), base + rel))
            # A package with no docs/index.md is entered through its README.
            if pkg.name != MAIN and "index.md" not in rels:
                for readme in ("README.md", f"{pkg.docs}/README.md"):
                    if (pkg.root / readme).is_file():
                        self.pages = [p for p in self.pages if p.address != f"{pkg.name}/{readme}"]
                        self.pages.append(Page(pkg, readme, base + "index.md"))
                        break

    def asset(self, pname: str, path: str) -> str | None:
        """The site path of a non-page file kept in a package's docs directory
        (a script, a figure, a configuration file), else None."""
        pkg = self.packages.get(pname)
        if pkg is None or pkg.root is None or pkg.kind == "external" or path.endswith(".md"):
            return None
        if not path.startswith(pkg.docs + "/") or not (pkg.root / path).is_file():
            return None
        base = "" if pkg.name == MAIN else f"packages/{pkg.name}/"
        return base + path[len(pkg.docs) + 1:]

    def by_address(self) -> dict[str, Page]:
        return {p.address: p for p in self.pages}

    def find(self, spec: str) -> Page | None:
        """A page by address ``package/path``, site path or file path."""
        for p in self.pages:
            if spec in (p.address, p.site) or Path(spec).resolve() == p.file.resolve():
                return p
        return None

    def guidelines(self, page_or_dir: Path) -> list[Path]:
        """The chain of GUIDELINES.md that govern a file, broadest first."""
        target = page_or_dir.resolve()
        chain: list[Path] = []

        def walk(top: Path, leaf: Path) -> None:
            dirs = [leaf if leaf.is_dir() else leaf.parent]
            while dirs[-1] != top and top in dirs[-1].parents:
                dirs.append(dirs[-1].parent)
            for d in reversed(dirs):
                if (d / GUIDE).is_file() and (d / GUIDE) not in chain:
                    chain.append(d / GUIDE)

        own = next((p for p in self.packages.values()
                    if p.root and (target == p.root.resolve() or p.root.resolve() in target.parents)), None)
        if own is None or own.name == MAIN:
            walk(self.root.resolve(), target)
            return chain
        # A file in another package: the top-level rules, the rules of its
        # viewpoint, the rules for per-package docs, then the package's own.
        chain.append(self.root / "docs" / GUIDE)
        viewpoint = split_front(target.read_text())[0].get("viewpoint") if target.is_file() else None
        for extra in ([self.root / "docs" / viewpoint / GUIDE] if viewpoint else []) + [self.root / "docs/packages" / GUIDE]:
            if extra.is_file():
                chain.append(extra)
        walk(own.root.resolve(), target)
        return chain


def find_root(start: Path) -> Path:
    if env := os.environ.get("XDOC_ROOT"):
        return Path(env)
    for d in [start.resolve(), *start.resolve().parents]:
        if (d / "xdoc.toml").is_file():
            return d
    raise SystemExit("xdoc: no xdoc.toml here or above (or set XDOC_ROOT)")


def find_source(root: Path, name: str, cfg: dict) -> Path | None:
    """Find a package's checked-out source.

    Order: each directory of XDOC_SOURCE_PATH (``DIR/NAME``), then the xero
    layout next to this repository (``branches/NAME/REF``), then a sibling
    directory, then the clone cache (filled by ``xdoc fetch``).
    """
    cands = [Path(d) / name for d in os.environ.get("XDOC_SOURCE_PATH", "").split(":") if d]
    real = root.resolve()
    cands += [real.parent.parent / name / cfg.get("ref", "main"), real.parent / name, cache_dir() / name]
    for c in cands:
        if (c / ".git").exists() or (c.is_dir() and any(c.iterdir()) and git(c, "rev-parse", "--git-dir", check=False)):
            return c.resolve()
    return None


def cache_dir() -> Path:
    return Path(os.environ.get("XDOC_CACHE", Path.home() / ".cache/xdoc/src"))
