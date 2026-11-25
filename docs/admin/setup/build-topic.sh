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
XEROSERE_PACKAGES="${XEROSERE_PACKAGES:-$(dirname "$0")/packages.txt}"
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

[envs.$XERO_ENV.prepend]
PHLEX_PLUGIN_PATH = ["{install}/lib"]
EOF
fi
# xdoc:end area

# xdoc:begin topic
# The topic and its sources.
test -f "topics/$XERO_TOPIC/topic.toml" || xero topic new -e "$XERO_ENV" "$XERO_TOPIC"
grep -v '^ *#' "$XEROSERE_PACKAGES" | while read -r name ref owner; do
    test -n "$name" || continue
    test -d "repos/$name.git" || xero repo add "$name" "$XEROSERE_GIT/$owner/$name.git"
    test -e "topics/$XERO_TOPIC/source/$name" || xero source add -t "$XERO_TOPIC" "$name" "$ref"
done
# xdoc:end topic

# xdoc:begin wct
# The Wire-Cell Toolkit is built here from source.  It must use the same
# Jsonnet library as Phlex, and it finds ROOT and libtorch in the environment.
if test -e "topics/$XERO_TOPIC/source/wire-cell-toolkit" && ! grep -q WITH_JSONNET_LIBS "topics/$XERO_TOPIC/topic.toml"; then
torch="$(ls -d "$view"/lib/python3*/site-packages/torch/share/cmake/Torch 2>/dev/null | head -1)"
cat >> "topics/$XERO_TOPIC/topic.toml" <<EOF

[env.$XERO_ENV.cmake]
WITH_JSONNET_LIBS = "gojsonnet"
WITH_ROOTSYS = "yes"
WCT_WITH_TESTS = "OFF"
${torch:+WITH_LIBTORCH = \"yes\"}
${torch:+Torch_DIR = \"$torch\"}
EOF
fi
# xdoc:end wct

# xdoc:begin build
xero build -t "$XERO_TOPIC"
# xdoc:end build
