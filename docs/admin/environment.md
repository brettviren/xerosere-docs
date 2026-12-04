---
title: The environment
viewpoint: admin
status: draft
tested: "2026-12-04: the check run in the reference container image, from its setup.sh"
---

# The environment

What a shell needs in order to run xerosere, and the one file that provides
it.  Every page that asks you to run something assumes this and nothing
more.

## One file: setup.sh

Each way to install gives you a `setup.sh`.  Source it in a new shell:

```sh
source setup.sh
```

All the details of your system are in that file.  If your system differs
from the one a `setup.sh` was written for, change the file.  The pages that
follow apply as written.

## What every setup.sh provides

| | meaning |
|---|---|
| `phlex`, `phlexed`, `xsj` | The commands, found on `PATH`. |
| `PHLEX_PLUGIN_PATH`, `WIRECELL_PATH`, `LD_LIBRARY_PATH` | Set so that Phlex finds its plugins and the Wire-Cell Toolkit its data and configuration. |
| `GDML_PATH` | Where the GDML files of the detectors are.  Jobs read their geometry from them. |
| `XEROSERE_PREFIX` | The directory the xerosere packages are installed in (`bin/`, `lib/`, `share/`). |
| `XEROSERE_WORK` | A directory you can write to.  Walk-throughs write under it. |
| `XEROSERE_DATA` | Where input data files are kept.  Optional: pages that need data say which. |

The `XEROSERE_*` variables exist only for this documentation.  They let a
page name a location without knowing your system.  No xerosere package reads
them, and nothing breaks if you never set them: they are a convention between
`setup.sh` and the pages, not an interface of the software.

*`XEROSERE_DATA` is not yet set by any `setup.sh`.*

## Check it

```sh
xsj list
```

lists the standard jobs.

## The setup.sh for each way to install

| way to install | setup.sh |
|---|---|
| [xero, native](xero-native.md) | [setup/xero.sh](setup/xero.sh) |
| [xero with multispack](xero-multispack.md) | the same, inside the container |
| [container](container.md) | [setup/container.sh](setup/container.sh), in the image as `/opt/xerosere/setup.sh` |
| [official DUNE builds](dune-official.md) | to come |
