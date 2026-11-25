---
title: Concepts and terms
viewpoint: design
status: draft
---

# Concepts and terms

What the words in this documentation mean.  This is the one place a term is
defined.  Other pages link here.

A term that belongs to a package we do not own is given one line and a link
to that package's own definition.

*Draft.  Definitions marked (?) need the maintainer's check.*

## Phlex

Defined by Phlex.  See the
[Phlex documentation](https://framework-r-d.github.io/phlex/).

| term | meaning |
|---|---|
| data product | A value an algorithm makes or takes.  Identified by its creator, suffix, layer and stage. |
| data layer | A level in the hierarchy the data is organized by, such as `job`, `run`, `event`. |
| job layer | The outermost data layer.  It has one data cell, which lasts for the whole run of the program. |
| data cell | One member of a layer: one event, one run, the job. |
| algorithm | A function registered with Phlex.  Its kind says how it is called. |
| provider | An algorithm that brings a product in from outside the graph. |
| transform | An algorithm that makes products from products of the same cell. |
| fold | An algorithm that accumulates over many cells into one product of an enclosing cell. |
| observer | An algorithm that takes products and makes none. |
| output module | An algorithm given every product, to write them. |
| driver | What decides which cells exist and in what order they are met. |
| plugin | A shared library that registers algorithms. |
| module | A plugin as configured in a workflow, under a label.  One plugin may be configured several times. |
| creator | The part of a product's identity that names what made it: the module label, or for a provider the name it declares. |
| suffix | The part of a product's identity that tells apart the products of one creator. |
| stage | The part of a product's identity that names the processing pass.  `CURRENT` unless stated. (?) |
| product selector | How an algorithm names the product it wants: creator, layer, suffix. |

## Configuration

| term | meaning |
|---|---|
| workflow | The Jsonnet configuration of one Phlex graph: its driver, sources and modules. |
| top-level argument (TLA) | A named parameter of a Jsonnet file that is a function.  Jobs are varied through TLAs. |
| `phlexed` | The `phlex` command with Jsonnet TLAs. |
| detector | A detector by its canonical name: `pdhd`, `pdsp`, `pdvd`, `fdhd`, `fdvd`. |
| variant | A named alternative description of one detector, such as a reduced geometry. |
| job | A task a user runs by name with `xsj`: a workflow with a common command line.  In full, a *standard job*. |
| detector object | The data that describes one detector to a job, in a schema common to all detectors. |

## Wire-Cell in Phlex

| term | meaning |
|---|---|
| component | A Wire-Cell Toolkit object made by name and configured from data.  Defined by WCT. |
| Wire-Cell graph | Components joined into a data-flow graph.  Defined by WCT. |
| Wire-Cell configuration | The Jsonnet that defines the components and graph of one island. |
| island | A Wire-Cell graph run inside one Phlex algorithm.  Phlex sees one transform. |
| boundary | The components at the edge of an island that take Phlex products in and give them back. |
| shape | The types an island takes and gives, such as depo set to frame.  One plugin serves each shape. |
| service prefix | A string that keeps the named components of two islands apart in one process. |
| depo, depo set | An ionization deposit, and the deposits of one cell.  Defined by WCT. |
| frame | Waveforms from many channels over one readout window.  Defined by WCT. |
| anode | One readout unit of a detector with its wire or strip planes: an APA, a CRU.  Defined by WCT. |

## Data and files

| term | meaning |
|---|---|
| schema | The named, typed columns of an Arrow table, with a version. |
| table group | The Arrow form of one product: a type name and one or more tables. |
| tap | A module that converts chosen products to table groups so that they are written. |
| address | Where a product is in an output file.  Built from its cell, stage, creator and suffix. |
| round trip | Writing products to a file and reading them back with the same data layers and identities. |

## Geometry

| term | meaning |
|---|---|
| GDML | The XML description of detector geometry used by Geant4. |
| geometry product | The GDML document as a product of the job layer, given to algorithms that ask for it. |

## Documentation

| term | meaning |
|---|---|
| viewpoint | A kind of reader, by which pages are organized: design, admin, devel, user, studies. |
| notebook | The record of a piece of work in the order it happened. |
| environment | What a shell must provide to run xerosere.  See [the environment](../admin/environment.md). |

## Known conflicts

Terms used with more than one meaning, or one thing under more than one
name.  Each is a bug.  The resolution is usually an adjective.  It may be
dropped where the context leaves no doubt, and never on first use in a page.

| term | meanings in use | say |
|---|---|---|
| job | A task run with `xsj`.  The outermost Phlex data layer.  A Wire-Cell graph and its configuration. | "Job" alone is the first, in full "standard job".  The second is always "job layer".  The third is an "island" and its "Wire-Cell configuration": inside Phlex there is no Wire-Cell job. |
| view | A kind of reader of this documentation.  A directory in which Spack links installed packages.  A wire plane as one projection of the detector volume. | "Viewpoint" for the first.  "Spack view" or "view directory" for the second.  "Tomographic view" for the third. |
| layer | A Phlex data layer.  A layer of packages in [the design](index.md). | "Data layer" for the first, or its name: "job layer", "event layer".  "Package layer" for the second. |
| module | A configured Phlex plugin.  A CMake `MODULE` library.  A Python module.  An art module, in what readers bring. | "Module" alone means the Phlex one.  Qualify the others. |
| source | A Phlex provider.  A Wire-Cell source component.  Source code.  A `xero` source. | "Provider" for Phlex and "source component" for WCT. |
| variant | A detector variant.  A Spack variant. | "Detector variant" and "Spack variant". |
| stage | A Phlex product stage.  A step of a processing chain. | "Step" for the second. |
| tap, converter | The module that converts products for output is called both. | "Tap" for the module, "converter" for the function inside it. (?) |
| island, executor | The Wire-Cell graph inside a Phlex algorithm, and the object that runs it. | "Island" in documentation.  "Executor" only as a class name. |
