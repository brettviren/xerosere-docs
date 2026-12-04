---
title: Build a container
viewpoint: admin
status: draft
tested: "2026-12-04: image built with this Containerfile on the externals image; every command of the user pages of xerosere-jobs run in it (32 commands, plots included). The package repositories came from local copies added to the build, not from the forge; a build from the forge is still to be run."
---

# Build a container

How to build one container image that holds everything: the external
packages and the xerosere packages, ready to run.  By the end you can start
a shell in the image and run a job.

The image is made in two layers, each by a procedure of its own:

| layer | made by | page |
|---|---|---|
| the external packages | multispack | [Build the external packages with multispack](externals-multispack.md) |
| the xerosere packages | `xero`, during `podman build` | this page, using [the common build script](xero-topic.md) |

You need: what the first page needs, and its last step done: the image
`localhost/xerosere/externals:1`.

## Build the image

Get these files into one directory:
[Containerfile](setup/Containerfile),
[build-topic.sh](setup/build-topic.sh),
[packages.txt](setup/packages.txt),
[xero.sh](setup/xero.sh) and [container.sh](setup/container.sh).  Then:

```sh
podman build -t localhost/xerosere/xerosere:1 -f Containerfile .
```

The build installs `uv` and `xero` in the image, runs the common build
script against the external environment, and installs the `setup.sh`.  It
fetches the sources in one step and builds in the next, then removes the
build tree: the image is for running jobs.  The image is about 26 GB, of
which the external packages are 22.5 GB.

Where the pieces come from can be changed with `--build-arg`:

| argument | meaning |
|---|---|
| `EXTERNALS` | The image of external packages to build on. |
| `XERO_SOURCE` | What `uv tool install` is given for `xero`. |
| `XEROSERE_GIT` | Where the package repositories are. |
| `XEROSERE_ENV_DIR` | The environment directory inside the externals image. |

## Run it

```sh
mkdir -p $HOME/xerosere-work
podman run --rm -it -v $HOME/xerosere-work:/work localhost/xerosere/xerosere:1 bash
```

`/work` is the one directory that outlives the container.  Inside:

```sh
source /opt/xerosere/setup.sh
xsj list
cd $XEROSERE_WORK
xsj noise
```

The files the job writes are in `$HOME/xerosere-work` on the host.

## setup.sh

Inside the image, `/opt/xerosere/setup.sh` provides
[the environment](environment.md):

<!-- xdoc:snippet xerosere-docs:docs/admin/setup/container.sh from="^export XERO_ROOT" to="^source" -->
```bash
export XERO_ROOT=/opt/xerosere/area
export XEROSERE_WORK="${XEROSERE_WORK:-/work}"    # bind a host directory here
source /opt/xerosere/setup/xero.sh
```
<!-- xdoc:end -->

It sets where things are in the image and then uses
[the setup.sh of any xero area](xero-native.md#setupsh).

## Problems

- "no space left on device" while the build saves a step, naming a file under
  `/var/tmp`: podman stages each layer there, whatever `TMPDIR` says (seen
  with podman 4.3).  The largest layer of this build needs about 3 GB free in
  `/var/tmp`.
- `unknown pseudo-op: .base64` while compiling: the build is using the gcc of
  the environment's view, which takes the system's assembler.  The build
  script uses the compiler named by `MSPACK_GCC_PREFIX` when the image sets
  it.
- `does not contain a GCC installation` while making a ROOT dictionary: the
  externals image was made without `--compilers all`.

## Update

Build the image again.  Layers whose inputs did not change are reused.

## Remove

```sh
podman rmi localhost/xerosere/xerosere:1
```
