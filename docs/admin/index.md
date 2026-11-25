---
title: Install and administer
viewpoint: admin
status: draft
---

# Install and administer

The ways to install xerosere and how to choose among them.

An installation has two parts, and each way to install is a choice for
both.

| part | what it is | choices |
|---|---|---|
| the external packages | Phlex, ROOT, Geant4, Arrow, the compiler and everything else we use and do not own, as one Spack environment. | [Spack on the host](externals-spack.md), or [multispack](externals-multispack.md) in containers |
| the xerosere packages | Our packages, built from source against that environment. | [`xero`](xero-topic.md), the same steps every time |

## The ways to install

| way | external packages | xerosere packages | you get |
|---|---|---|---|
| [xero, native](xero-native.md) | Spack on the host | `xero` on the host | An area on the host that is also a development area. |
| [xero with multispack](xero-multispack.md) | multispack, in a volume | `xero` in a container that mounts the volume | An area on the host, built and used inside a container. |
| [container](container.md) | multispack, in an image | `xero` while building the image | One image with everything.  Nothing to build to use it. |
| [official DUNE builds](dune-official.md) | | | To come. |

After any of them, [the environment](environment.md) is the same.

*To do: compare the ways by what they need (network, disk, time,
privileges).*

## Installing single packages

<!-- xdoc:index viewpoint=admin -->
*(nothing yet)*
<!-- xdoc:end -->
