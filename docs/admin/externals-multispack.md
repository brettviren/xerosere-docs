---
title: Build the external packages with multispack
viewpoint: admin
status: draft
tested: "2026-11-25: each mspack command checked with --dry-run under this configuration. Not yet run for real. The environment file is not yet provided."
---

# Build the external packages with multispack

How to build the external packages in containers with
[multispack](https://github.com/brettviren/multispack), so that the result
does not depend on the host.  By the end you have a Spack environment in a
podman volume, at a fixed path, and optionally an image that holds it.

You need: Linux on x86_64, podman, git, [uv](https://docs.astral.sh/uv/),
network access, and disk and time to be measured.

*Draft.  The steps are those multispack documents.  They have not yet been
run from start to finish as written here.*

## Install multispack

```sh
git clone https://github.com/brettviren/multispack.git
uv tool install -e multispack/mspack
export MULTISPACK_ROOT=$PWD/multispack
```

## Configure

Save [multispack.conf](setup/multispack.conf) in a new directory and work
there.  It names the install path and keeps this build apart from others.

<!-- xdoc:snippet xerosere-docs:docs/admin/setup/multispack.conf from="^CVMFS_HOST" to="^IMG_PREFIX" -->
```
CVMFS_HOST=xerosere.example.org

# The oldest C library the binaries will run on, and the distribution that
# provides it for the build.
BASE_DISTRO=alma8
TARGET=x86_64_v3

# Volumes and images of this build, apart from any other multispack build.
VOL_CVMFS=xerosere-cvmfs
VOL_CACHE=xerosere-cache
VOL_WORK=xerosere-work
IMG_PREFIX=localhost/xerosere
```
<!-- xdoc:end -->

Every command below is given the configuration:

```sh
mspack --conf $PWD/multispack.conf COMMAND
```

## Build

| step | command | what it makes |
|---|---|---|
| 1 | `mspack ... volumes` | Three podman volumes: the install tree, caches, work space. |
| 2 | `mspack ... images` | The builder image and the base images. |
| 3 | `mspack ... bootstrap` | Spack, in the install tree. |
| 4 | `mspack ... compiler` | The compiler, built in two stages from the distribution's. |
| 5 | `mspack ... makenv -n xerosere externals/spack.yaml` | The external packages, as the environment `xerosere`. |

Each step can be run again and continues where it stopped.  Records go to
`meta/` in the current directory.

`spack.yaml` is the list of external packages:
[setup/externals/spack.yaml](setup/externals/spack.yaml).  Save it as
`externals/spack.yaml`.  Its recipe repositories are pinned by commit.

<!-- xdoc:snippet xerosere-docs:docs/admin/setup/externals/spack.yaml from="^  - group: apps" to="^    - ninja" -->
```yaml
- group: apps
  needs: [main]
  specs:
  - root +arrow cxxstd=23 %gcc@15
  - phlex@0.4.3 +form cxxstd=23 %gcc@15
  - wire-cell-data@0.2.0
  - wire-cell-toolkit@master +hdf +root ~torch ~cuda cxxstd=23 %gcc@15
  - hepmc3 +rootio
  - edepsim@4.3.0 cxxstd=23 %gcc@15
  - cmake@3.31
  - ninja
```
<!-- xdoc:end -->

It leaves out `py-torch` and the GPU packages for now, so the Wire-Cell
Toolkit is built without torch.

## What you have

The environment directory is
`/cvmfs/xerosere.example.org/env/xerosere` inside the volume
`xerosere-cvmfs`.  It holds `view/`.  This is the `XEROSERE_ENV_DIR` that
[the build of the xerosere packages](xero-topic.md) asks for, as seen from a
container that mounts the volume at `/cvmfs`.

## Make an image of it

```sh
mspack --conf $PWD/multispack.conf image --env xerosere --tag localhost/xerosere/externals:1
```

The image holds the environment at the same path, with the compiler and
Spack.  [The container](container.md) is built on it.
