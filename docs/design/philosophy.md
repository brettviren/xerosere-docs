---
title: Philosophy
viewpoint: design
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

## A file gives back what was written

A file written by a job holds the data products together with the data layer
hierarchy they were made in.  Read by a later job, it reproduces that
hierarchy and those products as they were when the file was written.  Write
then read is a round trip.

Reason: a job can then be split at any point into two, and a later job needs
to know nothing of the earlier one beyond its products.

Files that something else wrote are a different case.  Raw DAQ data is
written by the DAQ in its own layout, so a provider written for that layout
reads it and builds the data layers from it.

Shows in: `phlex-arrow-hdf` for our own files, `dune-daq-phlex` for DAQ
files.

## The file format is not ours to choose

The file format is a technology behind an interface, not a decision of
xerosere.  The packages write HDF5 today because that is what they have.
DUNE plans to use RNTuple, written through the FORM library that Phlex
optionally provides.

So the packages keep the format in the thinnest layer they can: products
become Arrow tables first, and one small package per format puts tables in
files.  The open problem is the join between Arrow and RNTuple through FORM.

Reason: what is learned here must carry over when the format changes.

## A job does not know its detector

The configuration of a job is independent of any detector.  It takes the
detector as a parameter: one object that describes it.  That object follows
one schema, the same for every detector.

Reason: a job written once runs on every detector, and a detector described
once serves every job.  A difference between detectors has one place to
live, the detector object, and cannot hide in a job.

Configuration is Jsonnet and evaluates to plain data, so the detector object
can be inspected and checked against the schema apart from any job.

Shows in: `dune-config`, where job configurations are functions of a
detector object, and the job configurations in `xerosere-jobs`.

## Geometry is a data product

Detector geometry is read from GDML once and given to algorithms as a product
of the job layer.  It is not a global service.

Reason: algorithms state what they need as inputs, which is how Phlex
schedules and how results stay reproducible.

Shows in: the standard jobs, whose Wire-Cell islands take their wires and
drift planes as inputs made from GDML, and `phlex-gdml`, which provides the
GDML document.

## One system of units

Every number in a program is in one system of units, that of CLHEP.  A
literal is multiplied by its unit where it enters and divided by a unit where
it leaves.

Reason: arithmetic stays plain arithmetic, in C++, Python and Jsonnet alike,
and mistakes can only happen at the edges.

Shows in: [`hep-units`](xdoc:hep-units/docs/philosophy.md).

## One command for jobs

Every job runs through one command with the same options for the
same things: detector, input, output, logging.

Reason: a user who has run one job can run the next.
