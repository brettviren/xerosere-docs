---
title: Design
viewpoint: design
status: draft
---

# Design

How the xerosere ecosystem is put together and why.  Read this to decide
whether a package is the right place for something, or before changing one.

Xerosere is a set of small packages for running DUNE simulation and
reconstruction in [Phlex](../packages/phlex/index.md).  Phlex provides the
workflow.  The Wire-Cell Toolkit and edep-sim provide physics that already
exists.  Apache Arrow carries the data, and files are HDF5 for now.  The xerosere packages are
what joins these, plus the configuration and the jobs.

- [Philosophy](philosophy.md): the principles the packages share.
- [Concepts and terms](concepts.md): what the words mean.
- [The documentation system](documentation-system.md): how these pages are
  kept.

## The packages by layer

Dependencies point down this table: a package depends only on packages in
its own layer or a lower one.

| layer | what is in it | packages |
|---|---|---|
| jobs | Tasks a user runs, each joining many packages. | [`xerosere-jobs`](xdoc:xerosere-jobs/docs/index.md) |
| experiment | What is specific to DUNE: detectors, their configuration, their geometry. | [`dune-config`](xdoc:dune-config/README.md), [`dune-geo-phlex`](xdoc:dune-geo-phlex/README.md) |
| Phlex adapters | One existing capability each, made into Phlex algorithms. | [`wire-cell-phlex`](xdoc:wire-cell-phlex/README.md), `wire-cell-phlex-arrow`, [`edep-sim-phlex`](xdoc:edep-sim-phlex/README.md), [`edep-phlex`](xdoc:edep-phlex/README.md), [`hepmc-phlex`](xdoc:hepmc-phlex/README.md), [`dune-daq-phlex`](xdoc:dune-daq-phlex/README.md), [`phlex-gdml`](xdoc:phlex-gdml/README.md), [`phlex-arrow-hdf`](xdoc:phlex-arrow-hdf/README.md), [`phlex-ntuple`](xdoc:phlex-ntuple/README.md) |
| Phlex support | What any Phlex package may use. | [`phlexed`](xdoc:phlexed/README.md), [`phlex-config`](xdoc:phlex-config/README.md), [`phlex-arrow-common`](xdoc:phlex-arrow-common/README.md) |
| libraries | No framework.  Usable from any program. | [`arrow-hdf`](xdoc:arrow-hdf/README.md), [`arrow-ntuple`](xdoc:arrow-ntuple/README.md), [`wire-cell-arrow`](xdoc:wire-cell-arrow/README.md), [`edep-arrow`](xdoc:edep-arrow/README.md), [`gdml-objects`](xdoc:gdml-objects/README.md), [`dune-daq-types`](xdoc:dune-daq-types/README.md), [`dune-daq-codec`](xdoc:dune-daq-codec/README.md), [`dune-daq-hdf`](xdoc:dune-daq-hdf/README.md), [`hep-units`](xdoc:hep-units/README.md), [`boost-config`](xdoc:boost-config/README.md), [`hep-config`](xdoc:hep-config/README.md) |
| not ours | Used, not owned. | [Phlex](../packages/phlex/index.md), [Wire-Cell Toolkit](../packages/wire-cell-toolkit/index.md), [edep-sim](../packages/edep-sim/index.md), Apache Arrow, HDF5, Geant4, HepMC3 |

`dune-daq-arrow-frame-hdf` stands outside the layers: a program without
Phlex that joins the DAQ, Wire-Cell and Arrow libraries to check them end to
end.

*To do: a figure of the dependencies, made from the packages' CMake files so
that it cannot drift.*

## How data moves through a job

1. A driver walks the data layers and names each
   [data cell](concepts.md#phlex).
2. Providers bring data in: a generator, a DAQ file, a GDML file.
3. Transforms do the work.  Where the work exists in the Wire-Cell Toolkit, a
   transform runs a [Wire-Cell island](concepts.md#wire-cell-in-phlex).
4. Folds make results that span many cells, such as a spectrum over all
   events.
5. Taps turn the products worth keeping into Arrow tables.
6. One output module writes them to a file.

## Design pages of the packages

<!-- xdoc:index viewpoint=design -->
- [xerosere-jobs: Design of xerosere-jobs](xdoc:xerosere-jobs/docs/design.md)
<!-- xdoc:end -->
