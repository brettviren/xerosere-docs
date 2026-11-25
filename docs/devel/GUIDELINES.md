---
title: Guidelines for the devel viewpoint
status: draft
---

# Guidelines for the devel viewpoint

Added to the [general guidelines](../GUIDELINES.md) for pages with
`viewpoint: devel`.

## Reader

Someone who changes the code: fixes a bug, adds a component, adds a package.
They know C++, CMake and git.  They may not know Phlex, the Wire-Cell
Toolkit or Spack.

## What belongs

- How to get a working area for each way of installing (the admin viewpoint), and
  the ways of developing each allows.
- The edit, build, test, run cycle.
- Conventions the code follows, and how to add the usual things (a Phlex
  module, a WCT component, a job, a detector).
- How to test, and how to contribute a change.

## What does not

- Installation steps.  Link to the admin page and say only what differs.
- Reasons for the design.  Link to the design page.

## Structure

- [Development environments](environments.md) has one section for each
  way, each stating which install it builds on.
- [Choosing](comparison.md) compares them.  State trade-offs as facts a
  reader can check (build time, disk, what can be changed), not as advice.
- Task pages are titled by the task: "Add a Phlex module".
- Each environment gives its `setup.sh`.  Where developing uses the same
  environment as installing (a `xero` area is both), link to the install
  page's script.  A development `setup.sh` provides
  [the common environment](../admin/environment.md) and may add to it.

A package's developer page is `docs/devel.md` in that package.
