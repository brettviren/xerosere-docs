#!/bin/bash
# build-topic.sh: make a xero area and build the xerosere packages in it.
#
# The same script serves every way to install.  What differs between them
# is where the external packages come from, and that is one setting:
# XEROSERE_ENV_DIR, a Spack environment directory holding a view/.
#
#   XEROSERE_ENV_DIR=/path/to/env bash build-topic.sh
#
# Run it again after a failure: finished steps are skipped.

set -euo pipefail

# xdoc:begin settings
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
# xdoc:end settings

test -d "$XEROSERE_ENV_DIR/view" || { echo "no view/ in $XEROSERE_ENV_DIR" >&2; exit 1; }
view="$XEROSERE_ENV_DIR/view"

# xdoc:begin area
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
# xdoc:end area

# xdoc:begin topic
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
# xdoc:end topic

# xdoc:begin wct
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
# xdoc:end wct

# xdoc:begin build
test -z "${XEROSERE_NO_BUILD:-}" || exit 0      # stop here: sources only
xero build -t "$XERO_TOPIC"
# xdoc:end build
