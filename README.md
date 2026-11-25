# xerosere-docs

The documentation of the xerosere ecosystem: Phlex, the Wire-Cell Toolkit and
the DUNE packages built around them.

This repository holds

- the general documentation, organized by the reader's point of viewpoint
  (`docs/design`, `docs/admin`, `docs/devel`, `docs/user`, `docs/studies`);
- pages for packages we use but do not own (`docs/packages/phlex`, ...);
- the guidelines every page follows (`docs/GUIDELINES.md` and the
  `GUIDELINES.md` below it);
- `xdoc`, the tool that checks the pages against the code and builds them
  (`python/`), and the visual style (`style/`).

Each xerosere package keeps its own pages in its `docs/` directory.  The
build collects them, so the result is one site (and one PDF).  `xdoc.toml`
lists the packages.

The pages are Markdown and read correctly as they are, here or on GitHub.

## Use

```
uv pip install -e python            # provides xdoc; needs pandoc (and LaTeX for PDF)
export XDOC_SOURCE_PATH=/path/to/topics/xerosere/source

xdoc packages                       # the packages, their source and version
xdoc check                          # front matter, links, snippets, staleness
xdoc status --diff                  # pages whose code has changed, with the changes
xdoc sync                           # refresh code snippets and generated lists
xdoc stamp PAGE                     # record that PAGE agrees with the current code
xdoc guidelines PATH                # the guidelines that govern PATH
xdoc build html                     # build/html/index.html
xdoc build pdf                      # build/pdf/xerosere.pdf
```

`XDOC_SOURCE_PATH` is a colon-separated list of directories that hold package
sources as `DIR/PACKAGE`.  In a xero area, a topic's `source/` directory is
one.  Without it, `xdoc` looks beside this repository, and `xdoc fetch`
clones what is still missing.

With CMake: `cmake --build BUILD --target html` (also `pdf`, `check`).

## Writing

Before writing or editing a page, read its guidelines:
`xdoc guidelines docs/user/index.md`.  How the system works, including how
pages track code versions, is in
[docs/design/documentation-system.md](docs/design/documentation-system.md).
