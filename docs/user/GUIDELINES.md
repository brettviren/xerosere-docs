---
title: Guidelines for the user viewpoint
status: draft
---

# Guidelines for the user viewpoint

Added to the [general guidelines](../GUIDELINES.md) for pages with
`viewpoint: user`.

## Reader

Someone with a working installation who wants results: run a job, change
what it does through its configuration, and read its output.  They may never
read the code.  They know the physics and the shell.

## What belongs

- For each job: what it is for, how to run it, its options, what it writes
  and how to read it, how to change its configuration.
- For each package: what a user of jobs meets of it (configuration
  parameters, file formats, command-line tools).
- Common ground once: the command line shared by all jobs, the output file
  layout, configuration.

## What does not

- How the job is built from Phlex modules, beyond what is needed to
  configure it.  That is the design viewpoint.
- Building anything.

## Environment

A user page starts from [the environment](../admin/environment.md) and uses
only what it provides.

## Structure of a job page

1. What the job is for: one paragraph.
2. Run it: the shortest command that works, and what it produces.
3. Options: a table, only those specific to the job.  Link to the common
   ones.
4. Output: what is in the file and how to read it.
5. Change it: the configuration parameters, and how to go further.
6. Check the result: what a correct output looks like.

Job pages live in `xerosere-jobs` (`docs/jobs/JOB.md`).  A package's user
page is `docs/user.md` in that package.

Every command on a user page must have been run as written.
