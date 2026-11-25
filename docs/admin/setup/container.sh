# setup.sh inside the xerosere container image.
# Source it from bash:  source /opt/xerosere/setup.sh
export XERO_ROOT=/opt/xerosere/area
export XEROSERE_WORK="${XEROSERE_WORK:-/work}"    # bind a host directory here
source /opt/xerosere/setup/xero.sh
