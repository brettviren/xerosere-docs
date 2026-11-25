---
title: The documentation system
viewpoint: design
status: draft
---

# The documentation system

How the xerosere documentation is organized, kept in step with the code and
built.  For people who write pages or maintain the tooling.

## Purpose

One body of documentation for about thirty packages, most of them small.  A
reader should not need to know which package holds an answer.  A writer,
usually an LLM, should produce pages that agree in point of viewpoint, tone,
layout and linking wherever they are kept.  The text must stay true as the
code changes.

## Parts

| part | where | role |
|---|---|---|
| general pages | `xerosere-docs/docs/VIEW/` | what spans packages, one tree for each viewpoint |
| package pages | `PACKAGE/docs/` | what belongs to one package |
| pages for packages we do not own | `xerosere-docs/docs/packages/NAME/` | what we add to their own documentation |
| guidelines | `GUIDELINES.md` at any level | the rules for the subtree below |
| manifest | `xerosere-docs/xdoc.toml` | the viewpoints and the packages |
| tool | `xerosere-docs/python/` (`xdoc`) | check, synchronize, build |
| style | `xerosere-docs/style/` | HTML template, stylesheet, LaTeX preamble |

The build mounts each package's `docs/` at `packages/NAME/` in the site.  A
package without `docs/index.md` is entered through its `README.md`, so every
package appears in the site before it adopts these conventions.

## Viewpoints

A viewpoint is a reader's point of viewpoint: `design`, `admin`, `devel`, `user`,
`studies`.  A
page belongs to one viewpoint, set in its front matter.  The general pages of a
viewpoint are a directory here.  A package's page for a viewpoint stays in the
package, and the viewpoint's index lists it through a generated region:

    <!-- xdoc:index viewpoint=user -->
    - [xerosere-jobs: Using the standard jobs](xdoc:xerosere-jobs/docs/user.md)
    <!-- xdoc:end -->

Adding a viewpoint is: a `[viewpoints.NAME]` entry in `xdoc.toml`, a directory with
`index.md` and `GUIDELINES.md`.

## Guidelines

Rules are layered like the tree.  The general rules are in
[docs/GUIDELINES.md](../GUIDELINES.md).  Each viewpoint directory, the packages
directory and any package or subdirectory may add its own `GUIDELINES.md`.
For a page in a package the chain is: general, its viewpoint, package pages, then
the package's own.  `xdoc guidelines PATH` prints the chain, ready to give to
an LLM.

## Versions

### What a page describes

A page that describes code names it in `tracks`: a package, the paths in it
that matter, and `at`, the commit against which the text was last checked.

`xdoc status` compares, for every entry, `at` with the commit of the source
it finds, restricted to those paths.  A difference makes the page stale.
`xdoc status --diff` prints the changes, which is what a writer (or an LLM)
needs to correct the page.  `xdoc stamp PAGE` then sets `at` to the current
commit.

This works on commits, so it needs no tags.

### What a reader sees

The version label of a package is `git describe --tags --always`: the
abbreviated commit while the package has no tags, the tag when it is on one,
and `TAG-N-gCOMMIT` in between.  Nothing changes in the pages or the tool
when a package makes its first release.

Each built page shows the label of the package that holds it and the commit
each `tracks` entry was checked against, and says so when it is stale.

### What a release of the documentation is

`xdoc lock` writes `xdoc.lock`: the commit and label of every package the
documentation was checked against.  A tag of `xerosere-docs` with its lock
file is the documentation of that set of package versions.

The published site keeps one directory for each documentation version and
`latest`, so a reader can open the documentation that matches their
installation.  *To do: the publishing step, and tying a documentation
version to a release of the Spack recipes.*

### New code

*To do: `xdoc outdated` compares each package's lock entry with the forge:
new commits on its branch while there are no tags, new tags once there are.*

## Code in pages

A snippet is a generated region: the directive names a source file and how to
select from it, and `xdoc sync` writes the code between the markers.

    <!-- xdoc:snippet xerosere-jobs:src/noise_spectra.cpp anchor=fold-step -->
    ...
    <!-- xdoc:end -->

- `anchor=NAME` selects the lines between comments holding `xdoc:begin NAME`
  and `xdoc:end NAME` in the source.
- `from=REGEX` selects the one line that matches, and with `to=REGEX`
  everything through the next line matching that.  `from` must match exactly
  once, so a selection that has become ambiguous is an error, not a wrong
  snippet.

Neither uses line numbers.  The code is kept in the page, so the page reads
correctly unbuilt and a change in the source shows as a difference that
`xdoc check` reports.  Highlighting comes from the fence's language, on the
forge and in the build.

*To do: select a function or class by name (`symbol=`), using a parser.*

## Environment and local paths

Pages that run things assume one [environment](../admin/environment.md),
provided by a `setup.sh` for each way to install or develop.  The nominal
scripts are files under `docs/admin/setup/`, shown on pages as snippets, so
that they can be run and tested.  `xdoc check` reports, in pages and in those
scripts, paths that are valid only where they were written.

*To do: run each nominal `setup.sh` in a test.*

## Notebooks

Work is recorded in the order it happens in a notebook (`kind: notebook`,
dated `##` entries).  The pages a reader is sent to are rewritten from it.
Such a page names its notebook and the date of the last entry it takes in
(`notebook:`, `through:`), and `xdoc status` reports it as *behind* when the
notebook has later entries.  The rules are in the
[general guidelines](../GUIDELINES.md) and those of the
[studies viewpoint](../studies/GUIDELINES.md).

*To do: a command that gives a model what it needs to rewrite the pages: the
guidelines, the entries after `through`, the pages.*

## Links

Relative links work as on a forge.  `xdoc:PACKAGE/PATH` names a file in
another package.  The build turns a link to a page into a link within the
site, and a link to any other file into a link to the forge at the commit
documented.  `xdoc check` reports links to files that do not exist.

*To do: check `#fragment` targets, and external URLs.*

## Build

`xdoc build html` converts each page with pandoc, adds the navigation and a
footer, and writes a static site.  `xdoc build pdf` joins the pages in
reading order and makes one PDF through LaTeX.  CMake targets `html`, `pdf`
and `check` call the same commands.

Sources are found through `XDOC_SOURCE_PATH`, then beside the repository,
then in a cache filled by `xdoc fetch`.

*To do: publish to the `gh-pages` branch, figures (SVG to PDF for LaTeX),
mathematics, search.*

## Decisions

### Markdown is the source format

Accepted by the maintainer, 2026-11-25.

The choice was between Markdown, Org, and both.  What decided it:

1. **The mechanisms that matter must be built in either format.**  Tracking
   pages against commits, detecting stale pages, stamping, and aggregating
   pages across repositories exist in neither.  Org's `#+INCLUDE` selects by
   search only in Org files.  For a source file it accepts only line numbers
   (tested with Org 9.7: `#+INCLUDE: "a.cpp::fold_step" src cpp` includes
   the whole file).  Robust snippets need custom code in Org too, in Emacs
   Lisp.  So Org's head start is smaller than it looks, and the remaining
   tool is the same size in Python for either format.
2. **The pages already exist in Markdown.**  About 70 Markdown files across
   27 packages, and no Org files.  Every package's `README.md` must stay
   Markdown for the forge.
3. **Reading unbuilt.**  GitHub renders both, but Org only partly: no
   `#+INCLUDE`, no macros, limited link types.  The more of Org's power a
   page uses, the worse it reads unbuilt.  Markdown with HTML comments for
   directives reads the same unbuilt and built.
4. **A reproducible build.**  Pandoc is one program with built-in
   highlighting for HTML and LaTeX.  Org export depends on the Emacs
   version, the Org version it ships, and extra packages for highlighting
   (`htmlize`, absent on the development host) whose colors depend on the
   batch session's faces.
5. **Writers.**  LLMs write correct Markdown more reliably than correct Org,
   and mix Markdown habits into Org.  A checker catches this, at a cost.

For Org: richer links, property drawers for metadata on a section, export to
LaTeX with fine control, Babel for executed examples, and the maintainer's
fluency.  Metadata here is on a page, not a section, so pages stay small.
Executed examples are a real loss, to be recovered by a tested-command
mechanism if needed.

Both formats together would double the directive and link syntax and the
checker, and make "consistent" harder.  Not proposed.  The decision can be
reversed while the pages are few: pandoc converts Markdown to Org, and the
tool's tracking and snippet logic does not depend on the format.

### Generated text is kept in the source

Snippets and viewpoint indexes are written into the page by `xdoc sync` and
checked by `xdoc check`.  The alternative, expanding them only at build
time, leaves holes in the page as read on the forge and hides code drift
until someone builds.

### Front matter in YAML

Read by the tool, shown as a table on the forge, ignored by nothing we use.

## Limits

- Staleness is by file, not by function.  A change anywhere in a tracked
  file marks the page.  Keep `paths` narrow.
- A stamp is a claim by its author.  The tool cannot check that the text was
  read against the diff.
