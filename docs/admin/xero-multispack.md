---
title: Install with xero and multispack
viewpoint: admin
status: placeholder
---

# Install with xero and multispack

An area on the host, built and used inside a container that mounts the
external packages from a multispack volume.  Choose this to develop against
external packages that do not depend on the host.

1. [Build the external packages with multispack](externals-multispack.md).
2. Start a container that mounts the volume at `/cvmfs` and a host directory
   for the area.
3. Inside it, [build the xerosere packages with xero](xero-topic.md), with
   `XEROSERE_ENV_DIR=/cvmfs/xerosere.example.org/env/xerosere`.

*Placeholder for step 2: the command that starts the container, and which
image to start.  The `setup.sh` is [the same](xero-native.md#setupsh), used
inside the container.*
