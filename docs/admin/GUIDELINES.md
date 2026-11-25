---
title: Guidelines for the admin viewpoint
status: draft
---

# Guidelines for the admin viewpoint

Added to the [general guidelines](../GUIDELINES.md) for pages with
`viewpoint: admin`.

## Reader

Someone who installs the software for themselves or for others and keeps the
installation working.  They follow the page step by step, at a terminal, and
want to know after each step that it worked.

## What belongs

- One page for each way to install.  A page is complete: prerequisites,
  steps, a check that it worked, how to update, how to remove.
- What the installation contains and where.

## What does not

- How to set up a development area.  That is the devel viewpoint, which builds on
  these pages.
- Why the packaging is as it is.  Link to the design viewpoint.

## Structure of an install page

1. When to choose this way (two or three lines, with a link to the
   comparison on the [index](index.md)).
2. Prerequisites.
3. Steps: numbered, one command block each, with the expected result.
4. Check the installation.
5. Update.
6. Remove.
7. `setup.sh`: the nominal script for this way, shown from a file kept in
   `setup/` and tested.  It provides exactly
   [the environment](environment.md).
8. Problems: only ones that were seen, each with its cause.

## Factoring

An installation is two parts: the external packages, and the xerosere
packages built on them.  Each part has its own pages.  A way to install is a
short page that names its choice for each part and adds only what is its
own.  Steps that two ways share are written once.

## Tested steps

- Steps are kept as files in `setup/` (scripts, a `Containerfile`,
  configuration) and shown on pages as snippets.  The page and the test then
  use the same text.
- Every way to install runs the same `build-topic.sh`.  What differs between
  ways is a setting of that script, not a copy of it.
- The container image is the reference: instructions on other pages are
  tested in it.
- A page records what was run in its front matter, `tested:`, with the date
  and what was and was not covered.  A page whose steps were not run says so
  there and stays `draft`.
