---
title: The environment
view: admin
status: draft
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
| `XEROSERE_PREFIX` | The directory the xerosere packages are installed in (`bin/`, `lib/`, `share/`). |
| `XEROSERE_WORK` | A directory you can write to.  Walk-throughs write under it. |
| `XEROSERE_DATA` | Where input data files are kept.  Optional: pages that need data say which. |
| `PHLEX_PLUGIN_PATH`, `WIRECELL_PATH`, `LD_LIBRARY_PATH` | Set so that Phlex finds its plugins and the Wire-Cell Toolkit its data and configuration. |

*Draft: this list is a first proposal and is the place to settle the
convention.  `XEROSERE_DATA` is not yet set by any `setup.sh`.*

## Check it

```sh
xsj list
```

lists the standard jobs.

## The setup.sh for each way to install

| way to install | setup.sh |
|---|---|
| [xero, native](xero-native.md) | [setup/xero.sh](setup/xero.sh) |
| [xero with multispack](xero-multispack.md) | the same |
| [container](container.md) | to come |
| [official DUNE builds](dune-official.md) | to come |
