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

- Every page is written for one point of view, named by `view` in its front
  matter: `design`, `admin`, `devel` or `user`.  Each view's guidelines say
  who that reader is.
- Write for a reader who is capable but new to this package.  Say what they
  need in order to act.  Leave out how we came to it; history belongs in the
  design view, and only where it explains a choice.
- A page that serves two views is two pages.

## Tone and brevity

- Plain, direct sentences in the present tense.  "The job writes one HDF5
  file", not "the job will be writing".
- State facts.  No sales language (*powerful*, *seamless*, *simply*), no
  apologies, no filler.
- Short pages.  A page answers one question, named by its title.  If the
  outline needs a third level of heading, split the page.
- Say a thing once, in the place it belongs, and link to it from elsewhere.
- Do not document what is not there.  Planned work is one line with a link to
  its issue, or nothing.

## Page layout

- A page is one Markdown file.  `index.md` is the entry page of a directory.
- Front matter comes first (see below), then one `#` title that matches
  `title`, then one short paragraph saying what the page covers and for whom.
- Headings are sentence case, with no numbering and no closing punctuation.
- Lists for parallel items, tables for items with the same attributes, prose
  for reasoning.

## Front matter

```yaml
---
title: The noise job
view: user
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
| `view` | The point of view.  Omit only on pages that are not for readers of one view (the top index, guidelines). |
| `status` | `placeholder`: outline only.  `draft`: content, not yet reviewed by a human.  `reviewed`: a human has read it against the code. |
| `tracks` | The code this page describes.  A page that describes code must name it. |

`tracks` is how the documentation stays true.  List the smallest set of
paths that, if changed, could make the page wrong.  `xdoc status` reports the
page as stale when they change.  Then read the diff, correct the text, and
run `xdoc stamp PAGE`.  Never stamp a page you have not compared with the
diff.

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

## Names and terms

- Package names are written as the repository is named, in code font on first
  use: `wire-cell-phlex`.
- Use one term for one thing.  New terms go in the glossary (to come) before
  they are used on a second page.

## Versions

- Do not write version numbers or commit hashes in prose.  The build shows
  what each page describes.
- "Currently", "now", "new" and "recently" go stale.  Say what is true.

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
