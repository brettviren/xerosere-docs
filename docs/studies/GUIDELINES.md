---
title: Guidelines for the studies viewpoint
status: draft
---

# Guidelines for the studies viewpoint

Added to the [general guidelines](../GUIDELINES.md) for pages with
`viewpoint: studies`.

A study is an extended analysis done with Phlex and the xerosere packages:
a question, the work that answers it, and what was found.  It reads like a
[user](../user/index.md) page for a job, but it follows one line of inquiry
further and may never become a standard job.

## Reader

Someone who wants to learn from the study, repeat it, or take it further.
They have an environment and have run a standard job.

## What belongs

- The question and why it matters.
- How to repeat the work: commands, configuration, inputs.
- The results, with the figures and numbers that carry them.
- What was concluded, how sure we are, and what is open.

## What does not

- Installation, building, or how to get an environment.  Link to
  [the environment](../admin/environment.md).
- Explanations of concepts.  Name them and link to
  [Concepts and terms](../design/concepts.md).
- How a standard job works or what its options are.  Link to its page.
- Anything valid only where the study was done: paths, hosts, accounts.

## Layout of a study

A study is a directory, `studies/NAME/`:

| file | what it is |
|---|---|
| `index.md` | The study as presented: question, summary of findings, links to its pages. |
| other pages | One step or one topic each, in the order that teaches. |
| `notebook.md` | The record of the work in the order it happened (`kind: notebook`). |
| `setup.sh` | What the study adds to the common environment, if anything. |
| `figures/` | Figures and what makes them. |

A study that belongs to one package may live in that package's `docs/`, with
`viewpoint: studies` in its front matter.

## The notebook and the pages

Work goes into `notebook.md` first, as dated entries (`## 2026-11-25 What
was done`).  It is not polished and not reordered.

At points where the picture has changed, the pages are rewritten from the
notebook, for a reader who was not there.  Rewriting is not appending:
dead ends leave, the order changes, corrections replace what they correct.
The page records the last notebook entry it takes in (`through:`).

An LLM asked to bring the pages up to date is given these guidelines, the
notebook entries after `through`, and the pages.

## Structure of a study page

1. What the reader can do or will know at the end: one or two lines.
2. Where the page sits in the study, when the study has several steps.
3. Prerequisites, by link: the environment, earlier pages, input data.
4. The steps.  Each has the command and the expected result.
5. Findings: what the results show.  State caveats here, plainly.
6. Next: a link to the following page.

## The environment of a study

A study starts from [the common environment](../admin/environment.md).  If it
needs more (extra data, a patched package, extra Python modules), it provides
`setup.sh` in its directory.  That script is sourced after the reader's own,
uses only the common settings, and is the only place the study's extra needs
appear.  Input data is named by what it is and where it is published, and
reached through `$XEROSERE_DATA`.
