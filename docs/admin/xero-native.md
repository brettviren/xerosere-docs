---
title: Install with xero and a native Spack
viewpoint: admin
status: placeholder
---

# Install with xero and a native Spack

An area on the host, with the external packages built by Spack on the host.
Choose this to work directly on a machine you control.

1. [Build the external packages with Spack on the host](externals-spack.md).
2. [Build the xerosere packages with xero](xero-topic.md), with
   `XEROSERE_ENV_DIR` set to the environment directory under the area's
   `extern/envs/`.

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
