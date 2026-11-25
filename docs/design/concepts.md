---
title: Concepts and terms
view: design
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
| standard job | A task a user runs by name with `xsj`: a workflow with a common command line. |

## Wire-Cell in Phlex

| term | meaning |
|---|---|
| component | A Wire-Cell Toolkit object made by name and configured from data.  Defined by WCT. |
| Wire-Cell graph | Components joined into a data-flow graph.  Defined by WCT. |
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

## Geometry

| term | meaning |
|---|---|
| GDML | The XML description of detector geometry used by Geant4. |
| geometry product | The GDML document as a product of the job layer, given to algorithms that ask for it. |

## Documentation

| term | meaning |
|---|---|
| view | A reader's point of view, by which pages are organized: design, admin, devel, user, studies. |
| notebook | The record of a piece of work in the order it happened. |
| environment | What a shell must provide to run xerosere.  See [the environment](../admin/environment.md). |

## Known conflicts

Terms used with more than one meaning, or one thing under more than one
name.  Each is a bug.  The last column is the proposed resolution, and where
there is none, one is wanted.

| term | meanings in use | resolution |
|---|---|---|
| layer | A Phlex data layer.  A layer of packages in [the design](index.md). | Say "data layer" for the first, always. |
| module | A configured Phlex plugin.  A CMake `MODULE` library.  A Python module.  An art module, in what readers bring. | "Module" alone means the Phlex one.  Qualify the others. |
| source | A Phlex provider.  A Wire-Cell source component.  Source code.  A `xero` source. | Say "provider" for Phlex and "source component" for WCT. |
| job | The Phlex `job` data layer.  A standard job.  A Wire-Cell job configuration. | Wanted. |
| view | A documentation view.  A Spack view.  A wire-plane view (U, V, W). | Say "plane" for wires.  Wanted for the other two. |
| variant | A detector variant.  A Spack variant. | Say "detector variant" and "Spack variant". |
| stage | A Phlex product stage.  A step of a processing chain. | Say "step" for the second. |
| tap, converter | The module that converts products for output is called both. | "Tap" for the module, "converter" for the function inside it. (?) |
| island, executor | The Wire-Cell graph inside a Phlex algorithm, and the object that runs it. | "Island" in documentation.  "Executor" only as a class name. |
