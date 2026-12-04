---
title: Build the xerosere packages with xero
viewpoint: admin
status: draft
tested: "2026-12-04: build-topic.sh built all packages and the Python tools inside the container image, and set up all sources from the forge on a host. Not yet run from the forge to a finished build in one go."
---

# Build the xerosere packages with xero

How to build the xerosere packages from source once the external packages
exist.  These steps are the same for every way to install.  By the end you
have a `xero` area with the packages built and installed in it.

You need:

- the external packages as a Spack environment directory, one that holds a
  `view/`: from [Spack on the host](externals-spack.md) or from
  [multispack](externals-multispack.md);
- `git`, and [uv](https://docs.astral.sh/uv/).

## Install xero

```sh
uv tool install git+https://github.com/brettviren/xero
xero --help
```

## Run the build script

All the steps are in one script, [build-topic.sh](setup/build-topic.sh),
with the list of packages beside it in
[packages.txt](setup/packages.txt).  Get both, then:

```sh
XEROSERE_ENV_DIR=/path/to/the/spack/env bash build-topic.sh
```

The script can be run again after a failure.  Finished steps are skipped.

## Settings

<!-- xdoc:snippet xerosere-docs:docs/admin/setup/build-topic.sh anchor=settings -->
```bash
: "${XEROSERE_ENV_DIR:?set to the Spack environment directory (it holds view/)}"
XERO_ROOT="${XERO_ROOT:-$HOME/xero}"                    # the area to make
XERO_TOPIC="${XERO_TOPIC:-xerosere}"                    # the topic to make in it
XERO_ENV="${XERO_ENV:-gcc15}"                           # the name the area gives the environment
XEROSERE_GIT="${XEROSERE_GIT:-https://github.com}"      # where the package repositories are
# The compiler, if not the gcc and g++ of the environment's view.  An image made
# by "mspack image" names its compiler in MSPACK_GCC_PREFIX: that one comes
# with its own assembler and linker, which the code it compiles needs.
XEROSERE_CC="${XEROSERE_CC:-${MSPACK_GCC_PREFIX:+$MSPACK_GCC_PREFIX/bin/gcc}}"
XEROSERE_CXX="${XEROSERE_CXX:-${MSPACK_GCC_PREFIX:+$MSPACK_GCC_PREFIX/bin/g++}}"
XEROSERE_PACKAGES="$(realpath "${XEROSERE_PACKAGES:-$(dirname "$0")/packages.txt}")"
```
<!-- xdoc:end -->

| setting | meaning |
|---|---|
| `XEROSERE_ENV_DIR` | The Spack environment directory of the external packages.  The one setting with no default. |
| `XERO_ROOT` | The area to make. |
| `XERO_TOPIC`, `XERO_ENV` | The names of the topic and of the environment inside the area. |
| `XEROSERE_GIT` | Where the package repositories are: a forge, or a directory of mirrors. |
| `XEROSERE_PACKAGES` | The list of packages to build. |
| `XEROSERE_CC`, `XEROSERE_CXX` | The compilers, if not those of the environment's view.  Default: those of `MSPACK_GCC_PREFIX`, when set. |
| `XEROSERE_NO_BUILD` | Set it to stop after the sources are in place. |

## What the script does

It makes the area and links the external environment into it:

<!-- xdoc:snippet xerosere-docs:docs/admin/setup/build-topic.sh anchor=area -->
```bash
# The area, with the external environment linked in under the name $XERO_ENV.
mkdir -p "$XERO_ROOT/extern/envs"
ln -sfn "$XEROSERE_ENV_DIR" "$XERO_ROOT/extern/envs/$XERO_ENV"
xero init "$XERO_ROOT"
cd "$XERO_ROOT"

# How packages are built against that environment.
if ! grep -q "^\[envs\.$XERO_ENV\]" xero.toml; then
cat >> xero.toml <<EOF

[envs.$XERO_ENV]
profile = "view"
cxx_standard = "23"
build_type = "Release"
${XEROSERE_CC:+cc = \"$XEROSERE_CC\"}
${XEROSERE_CXX:+cxx = \"$XEROSERE_CXX\"}

[envs.$XERO_ENV.prepend]
PHLEX_PLUGIN_PATH = ["{install}/lib"]
EOF
fi
```
<!-- xdoc:end -->

It makes the topic and adds each package as a source.  Three are special:
`wire-cell-data` is data and is not built, `edep-sim` is built here in place
of the one in the external environment, and `dunecore` is a reference, there
only for its GDML files.

<!-- xdoc:snippet xerosere-docs:docs/admin/setup/build-topic.sh anchor=topic -->
```bash
# The topic and its sources.
test -f "topics/$XERO_TOPIC/topic.toml" || xero topic new -e "$XERO_ENV" "$XERO_TOPIC"
grep -v '^ *#' "$XEROSERE_PACKAGES" | while read -r name ref owner options; do
    test -n "$name" || continue
    test -d "repos/$name.git" || xero repo add "$name" "$XEROSERE_GIT/$owner/$name.git"
    test -e "topics/$XERO_TOPIC/source/$name" || test -e "topics/$XERO_TOPIC/refs/$name" || {
        kind=""; spack=""; refonly=""
        for o in $options; do
            case "$o" in kind=*) kind="${o#kind=}";; spack=*) spack="${o#spack=}";; ref-only) refonly=1;; esac
        done
        xero source add -t "$XERO_TOPIC" ${kind:+--kind "$kind"} ${refonly:+--ref-only} "$name" "$ref"
        test -z "$spack" || sed -i "/^\\[source\\.$name\\]/a spack = \"$spack\"" "topics/$XERO_TOPIC/topic.toml"
    }
done

# The xsj command is a Python package inside xerosere-jobs.
if test -d branches/xerosere-jobs/main/python && ! test -e "topics/$XERO_TOPIC/source/xsj"; then
    xero source add -t "$XERO_TOPIC" --mode dir --kind python \
        --path ../../branches/xerosere-jobs/main/python xsj
fi
```
<!-- xdoc:end -->

It adds the settings of the build:

<!-- xdoc:snippet xerosere-docs:docs/admin/setup/build-topic.sh anchor=wct -->
```bash
# Settings of the build, added once.
#  - The Wire-Cell Toolkit is built here from source.  It must use the same
#    Jsonnet library as Phlex, and it finds ROOT (and libtorch, if the
#    environment has it) in the environment.
#  - wire-cell-data goes on WIRECELL_PATH ahead of the environment's copy.
#  - The GDML files of dunecore go on GDML_PATH.
#  - The Python tools (xsj) run on the environment's Python and see its
#    packages, and get what xsj needs to read and plot output files.
if ! grep -q WITH_JSONNET_LIBS "topics/$XERO_TOPIC/topic.toml"; then
torch="$(ls -d "$view"/lib/python3*/site-packages/torch/share/cmake/Torch 2>/dev/null | head -1 || true)"
cat >> "topics/$XERO_TOPIC/topic.toml" <<EOF

[env.$XERO_ENV.cmake]
WITH_JSONNET_LIBS = "gojsonnet"
WITH_ROOTSYS = "yes"
WCT_WITH_TESTS = "OFF"
${torch:+WITH_LIBTORCH = \"yes\"}
${torch:+Torch_DIR = \"$torch\"}

[env.$XERO_ENV.prepend]
WIRECELL_PATH = ["{source}/wire-cell-data"]
GDML_PATH = ["{refs}/dunecore/dunecore/Geometry/gdml"]

[python]
mode = "layered"
requirements = ["h5py", "numpy", "matplotlib"]
EOF
fi
```
<!-- xdoc:end -->

And it builds everything, in dependency order:

<!-- xdoc:snippet xerosere-docs:docs/admin/setup/build-topic.sh anchor=build -->
```bash
test -z "${XEROSERE_NO_BUILD:-}" || exit 0      # stop here: sources only
xero build -t "$XERO_TOPIC"
```
<!-- xdoc:end -->

## Check

The packages are installed under the area:

```sh
ls $XERO_ROOT/topics/xerosere/envs/gcc15/install
```

Then make [the environment](environment.md) with the
[setup.sh for a xero area](xero-native.md#setupsh) and run `xsj list`.

## Update

Run the script again.  `xero` rebuilds what changed.

## Problems

- `xero source: No such command 'add'`: the installed `xero` is older than
  these steps need.
- `Error importing numpy: you should not try to import numpy from its source
  directory` from `xsj plot` or `import numpy`: the topic's Python is not
  the environment's, and finds packages made for another version.  The
  topic must have `mode = "layered"` under `[python]` in its `topic.toml`,
  as the script writes it.  Then run `xero build` again.
