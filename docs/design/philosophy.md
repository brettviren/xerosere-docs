---
title: Philosophy
view: design
status: draft
---

# Philosophy

The principles the xerosere packages share.  Each is stated with its reason
and where it shows.  When a choice in a package is unclear, these decide it.

*Draft.  These were drawn from the packages as they are.  Some principles
are not yet visible in the code, and the maintainer will add and correct.*

## Phlex is the workflow

A job is a Phlex graph, and what happens in a job happens in that graph.
Steps that once lived in shell scripts or a workflow manager around the
framework (loop over inputs, run, collect, fit, summarize) become Phlex
algorithms: providers, transforms, folds.

Reason: one description of the job, one scheduler, one place for data
products, and results that can be traced to the cells they came from.

Shows in: the standard jobs, where a result over all events is a fold and not
a second program.

## Use what exists

The Wire-Cell Toolkit, edep-sim, Geant4 and HepMC3 are used as they are.  An
adapter package gives each a Phlex face.  It does not reimplement or fork.

Reason: the physics in them is validated, and is the larger part of the
work.  Where an upstream package lacks something we need, we add it upstream.

Shows in: `wire-cell-phlex`, which runs Wire-Cell graphs unchanged inside
Phlex algorithms, and `edep-sim-phlex`, which runs edep-sim as a service.

## No dependence on art

Nothing depends on art or LArSoft, and nothing reads or writes art ROOT
files.  Ported algorithms adapt to the data products here.

Reason: the purpose is to learn what DUNE processing looks like in Phlex.  A
bridge to art would bring its data model along.

## Small packages, one purpose each

A package does one thing and depends on as little as it can.  Three kinds are
kept apart:

- a *library* knows a format or a model and no framework;
- an *adapter* joins one library to Phlex;
- an *experiment* package holds what is specific to DUNE.

Reason: a library with no framework can be tested alone, used from other
programs, and outlive the framework.  A choice of technology stays in one
package.

Shows in: `arrow-hdf` knows Arrow and HDF5 and not Phlex.
`phlex-arrow-common` knows Phlex and Arrow and no file format.
`phlex-arrow-hdf` is the thin join.  `gdml-objects`, `phlex-gdml` and
`dune-geo-phlex` split GDML, Phlex and DUNE meaning in the same way.

## Arrow at the boundaries

Data that leaves the code that made it, to a file or to another tool, is
Apache Arrow tables with a stated schema.  Inside a package, data stays in
the package's own types.

Reason: Arrow is a common, typed, columnar form with readers in every
language we use.  A schema is a contract that can be versioned.  Converting
only at boundaries keeps the cost where the benefit is.

Shows in: `wire-cell-arrow` and `edep-arrow`, which own the schemas, and the
taps that convert products on their way to output.

## One output file, one address scheme

A job writes one HDF5 file.  Every product in it is found by the same kind of
address, built from the Phlex identity of the product.

Reason: a reader who knows the scheme can find anything in any job's output,
and tools can be written once.

## Configuration is data

Configuration is Jsonnet that evaluates to plain data.  What describes a
detector is separate from what describes a job.  A job is a function of a
few named parameters, and the detector is one of them.

Reason: the same job runs on any detector, a detector is described once, and
a job can be run and varied without editing files.

Shows in: `dune-config`, and the job configurations in `xerosere-jobs`.

## Geometry is a data product

Detector geometry is read from GDML once and given to algorithms as a product
of the job layer.  It is not a global service.

Reason: algorithms state what they need as inputs, which is how Phlex
schedules and how results stay reproducible.

## One system of units

Every number in a program is in one system of units, that of CLHEP.  A
literal is multiplied by its unit where it enters and divided by a unit where
it leaves.

Reason: arithmetic stays plain arithmetic, in C++, Python and Jsonnet alike,
and mistakes can only happen at the edges.

Shows in: [`hep-units`](xdoc:hep-units/docs/philosophy.md).

## C++ for processing, Python at the edges

Processing is C++, in Phlex algorithms.  Python starts jobs and draws
results.

Reason: processing must be part of the graph to be scheduled, traced and
written with everything else.

## One command for jobs

Every standard job runs through one command with the same options for the
same things: detector, input, output, logging.

Reason: a user who has run one job can run the next.
