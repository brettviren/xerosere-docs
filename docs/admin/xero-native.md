---
title: Install with xero and a native Spack
viewpoint: admin
status: placeholder
---

# Install with xero and a native Spack

*Placeholder.  Covers: installing `xero`, making an area, the Spack
environment that provides the external packages, building the `xerosere`
topic, checking the result.  On the host directly.*

## setup.sh

Save this as `setup.sh` and change the settings at its top to match your
area.

<!-- xdoc:snippet xerosere-docs:docs/admin/setup/xero.sh anchor=settings -->
```bash
export XERO_ROOT="${XERO_ROOT:-$HOME/xero}"     # the xero area
XERO_TOPIC="${XERO_TOPIC:-xerosere}"            # the topic built there
export XEROSERE_WORK="${XEROSERE_WORK:-$HOME/xerosere-work}"   # where walk-throughs write
```
<!-- xdoc:end -->

The rest of the file needs no change:

<!-- xdoc:snippet xerosere-docs:docs/admin/setup/xero.sh anchor=contract -->
```bash
eval "$(cd "$XERO_ROOT" && xero env -t "$XERO_TOPIC")" || return 1

# Names used by the documentation only; no xerosere package reads them
# (docs/admin/environment.md):
export XEROSERE_PREFIX="$XERO_INSTALL"          # where the xerosere packages are installed
mkdir -p "$XEROSERE_WORK"
```
<!-- xdoc:end -->

It provides [the environment](environment.md) every other page assumes.
