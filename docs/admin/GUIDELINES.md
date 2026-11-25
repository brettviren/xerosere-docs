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

Every command on an install page must have been run as written.  Name the
host and date of the last run in the pull request, not on the page.
