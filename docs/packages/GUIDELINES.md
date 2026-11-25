---
title: Guidelines for package pages
status: draft
---

# Guidelines for package pages

Added to the [general guidelines](../GUIDELINES.md) for the pages of one
package: those in a package's own `docs/`, and those here for packages we do
not own.

## A package we own

- Its pages are in its repository, under `docs/`.
- `docs/index.md` says in a paragraph what the package is, then links to its
  pages.  It is short: the viewpoints carry the content.
- One page for each viewpoint the package has something to say to: `design.md`,
  `user.md`, `devel.md`, `admin.md`.  Leave out a viewpoint rather than write an
  empty page.  When a viewpoint needs several pages, use a directory:
  `docs/user/index.md`.
- Each page sets `viewpoint` in its front matter.  That is what lists it in the
  viewpoint's index in `xerosere-docs`.
- `README.md` stays short and for the forge: what the package is, how to
  build it, a link to the docs.  Do not repeat the docs in it.
- A package may have its own `docs/GUIDELINES.md` for rules particular to it.
- The package's `tracks` entries may leave out `package`: it defaults to the
  package the page is in.

## A package we do not own

- Its pages are here, in `docs/packages/NAME/`.
- They add to the package's own documentation and link to it.  They do not
  restate it.  Say what a xerosere reader needs that the upstream
  documentation does not give: how we use the package, which version, what
  we learned.
- Snippets from such a package select by regular expression, since we cannot
  add anchors to its source.
- If a page would serve the upstream project better than us, offer it
  upstream.
