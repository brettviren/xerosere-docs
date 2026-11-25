---
title: Documentation guidelines
status: draft
---

# Documentation guidelines

These rules apply to every page of the xerosere documentation, in this
repository and in each package's `docs/`.  A `GUIDELINES.md` further down the
tree adds rules for its subtree.  Where two disagree, the nearer one wins.
`xdoc guidelines PATH` prints the ones that govern a file.

The rules are few on purpose.  They grow as pages are written: when a
question comes up twice, its answer becomes a rule here.

## Reader

- Every page is written for one point of viewpoint, named by `viewpoint` in its front
  matter: `design`, `admin`, `devel`, `user` or `studies`.  Each viewpoint's
  guidelines say who that reader is.
- Write for a reader who is capable but new to this package.  Say what they
  need in order to act.  Leave out how we came to it; history belongs in the
  design viewpoint, and only where it explains a choice.
- A page that serves two viewpoints is two pages.

## Say it once

The documentation is factored, not monolithic.  A document that stands alone
must carry everything with it.  Ours need not, and must not.

- Every fact has one home, in the viewpoint it belongs to.  Other pages link to
  it.
- A page that needs something from another viewpoint links to it and does not
  restate it.  A study does not give installation steps.  A job page does not
  explain what a fold is.
- When the same explanation appears on a second page, move it to its home and
  link from both.  When the home does not exist yet, make it, even as a
  placeholder.
- A link replaces the text.  Do not summarize what the target says and then
  link to it.

## Tone and brevity

- Plain, direct sentences in the present tense.  "The job writes one HDF5
  file", not "the job will be writing".
- State facts.  No sales language (*powerful*, *seamless*, *simply*), no
  apologies, no filler.
- Short pages.  A page answers one question, named by its title.  If the
  outline needs a third level of heading, split the page.
- Do not document what is not there.  Planned work is one line with a link to
  its issue, or nothing.

## Page layout

- A page is one Markdown file.  `index.md` is the entry page of a directory.
- Front matter comes first (see below), then one `#` title that matches
  `title`, then one short paragraph saying what the page covers and for whom.
- Headings are sentence case, with no numbering and no closing punctuation.
- Lists for parallel items, tables for items with the same attributes, prose
  for reasoning.
- A page that walks through a task opens with what the reader can do at its
  end, shows the expected result of each step, and closes with a link to the
  next page.

## Front matter

```yaml
---
title: The noise job
viewpoint: user
status: placeholder
tracks:
  - package: xerosere-jobs
    at: c78c5b9f82
    paths: [cfg/xsj/jobs/noise.jsonnet, src/noise_spectra.cpp]
---
```

| field | meaning |
|---|---|
| `title` | The page title. |
| `viewpoint` | The point of viewpoint.  Omit only on pages that are not for readers of one viewpoint (the top index, guidelines). |
| `status` | `placeholder`: outline only.  `draft`: content, not yet reviewed by a human.  `reviewed`: a human has read it against the code. |
| `tracks` | The code this page describes.  A page that describes code must name it. |
| `tested` | On a page of steps: when they were last run as written, and what was and was not covered. |
| `kind` | `notebook` for a notebook.  Omit otherwise. |
| `notebook`, `through` | On a page made from a notebook: the notebook file, and the date of its last entry taken in. |

`tracks` is how the documentation stays true.  List the smallest set of
paths that, if changed, could make the page wrong.  `xdoc status` reports the
page as stale when they change.  Then read the diff, correct the text, and
run `xdoc stamp PAGE`.  Never stamp a page you have not compared with the
diff.

## Environment

A page that walks the reader through a task needs software on the `PATH`,
libraries, data, somewhere to write.  All of that enters at one point, a
`setup.sh` that the reader sources, and nowhere else.  A reader on another
system adapts `setup.sh` and the rest of the page applies unchanged.

- Each way to install ([admin](admin/index.md)) and each way to develop
  ([devel](devel/index.md)) provides a nominal `setup.sh`.  All of them
  provide the same settings, listed in
  [the environment](admin/environment.md).
- A walk-through starts from "an environment" by linking there.  It does not
  say which one, and does not show how to make it.
- After that point a page uses only what the environment provides: commands
  by name, and locations through its variables (`$XEROSERE_WORK/noise`).
- A page that needs more, as studies often do, adds it in its own setup
  script.  That script starts from the common settings and uses only them.
- A setting that pages keep adding for themselves belongs in the common
  environment.  Propose it there.

No page, script or example may contain a path or host that happens to be
valid where it was written: a home directory, a site's data disk, a machine
name.  That is a bug, also in the nominal `setup.sh` files.  Where a concrete
value is needed, define a convention with a default the reader can override:

```sh
export XERO_ROOT="${XERO_ROOT:-$HOME/xero}"
```

`xdoc check` reports paths that look local.

## Links

- Within a repository: a relative path, `[the output file](output.md)`.
- To a file in another package: `[the fold](xdoc:xerosere-jobs/src/noise_spectra.cpp)`.
  The path is relative to the top of that package's repository.  A page
  target becomes a link to the page, and any other file a link to the source
  at the documented commit.
- To the world: the full URL.
- Link text says what the target is.  Never "here" or a bare URL.
- Link to the documentation of packages we do not own (Phlex, WCT, edep-sim).
  Do not restate it.

## Code

- Inline code for names the reader types or sees: commands, options, files,
  identifiers.
- Give every fenced block a language.
- Code copied from a source file is a snippet, never a paste:

  ````markdown
  <!-- xdoc:snippet xerosere-jobs:src/noise_spectra.cpp anchor=fold-step -->
  ```cpp
  ...filled in by xdoc sync...
  ```
  <!-- xdoc:end -->
  ````

  Select by `anchor=NAME` (the source carries `xdoc:begin NAME` and
  `xdoc:end NAME` in comments) or by `from=REGEX to=REGEX`.  Never by line
  number.  Prefer anchors in our own packages and regular expressions in
  packages we do not own.
- Show a snippet only when the reader needs the exact text.  Keep it under
  about 30 lines.
- Commands are shown as the reader types them, without a prompt.  Output is a
  separate block.

## Figures

- Vector figures are SVG.  Bitmaps are PNG.  Photographs are JPEG.
- A figure lives beside the page that uses it, in `figures/`.
- Keep the source that makes a figure (script, diagram text) beside the
  figure.
- Every figure has alt text that says what it shows.
- A figure must read on both a light and a dark background.

## Concepts and terms

- Concepts are explained in the design viewpoint.  Terms are defined in one place,
  [Concepts and terms](design/concepts.md).
- A page that depends on a few concepts may name them near its top, one line
  each, each linking to its definition.  It does not define them.
- One term for one thing, and one thing for one term, across all pages and
  packages.  A term used with two meanings, or one concept under two names,
  is a bug: record it in the list of
  [known conflicts](design/concepts.md#known-conflicts) and resolve it.
- A new term enters [Concepts and terms](design/concepts.md) before it is
  used on a second page.
- Package names are written as the repository is named, in code font on first
  use: `wire-cell-phlex`.

## Versions

- Do not write version numbers or commit hashes in prose.  The build shows
  what each page describes.
- "Currently", "now", "new" and "recently" go stale.  Say what is true.

## Order of work and order of reading

Content is found in one order and best read in another, most of all in
studies.  The two are kept apart.

- A *notebook* (`notebook.md`, front matter `kind: notebook`) is the record
  of the work in the order it happened: dated entries, newest last, never
  rewritten.  The rules on tone, brevity and layout do not bind a notebook.
  The rules on environment and local paths do.
- The *pages* beside it are the presentation, written for the reader in the
  order that teaches.  They are rewritten from the notebook from time to
  time, not appended to.
- A page made from a notebook says so in its front matter (`notebook:` and
  `through:`, the date of the last entry it takes in).  `xdoc status`
  reports pages whose notebook has newer entries.
- Readers are sent to pages.  A notebook is linked only as the record behind
  a page.

## Markdown

- GitHub-flavored Markdown, with only the constructs GitHub renders: the page
  must read correctly unbuilt.
- No raw HTML except the `<!-- xdoc:... -->` comments.
- Wrap prose at about 78 columns.

## Writing with an LLM

- Give the model the output of `xdoc guidelines PATH`, the code named in
  `tracks`, and the page.  Do not let it write from memory of the code.
- A page written by a model is `draft` until a human has read it against the
  code.
- A model that finds a rule missing proposes it for the nearest
  `GUIDELINES.md`.  It does not improvise on the page.
