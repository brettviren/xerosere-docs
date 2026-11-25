---
title: Guidelines for the design viewpoint
status: draft
---

# Guidelines for the design viewpoint

Added to the [general guidelines](../GUIDELINES.md) for pages with
`viewpoint: design`.

## Reader

Someone deciding whether to use or extend a package, or about to change it,
who wants to know how it is put together and why.  They read once, in order.

## What belongs

- What the thing is for, its parts, and how the parts connect.
- The choices that shaped it, each with the alternatives and the reason.
- Limits: what it does not do.

## What does not

- How to install, build or run.  Link to the admin, devel or user page.
- API reference.  That is generated from the code.

## Structure of a design page

1. Purpose: one paragraph.
2. Overview: the parts and their connections, with a diagram where there are
   more than three parts.
3. One section for each part or concern.
4. Decisions: a list, each with its reason.
5. Limits and open questions.

A package's design page is `docs/design.md` in that package (or
`docs/design/index.md` when it needs several pages).
