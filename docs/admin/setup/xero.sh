# setup.sh: the xerosere environment from a xero area.
# Source it from bash:  source setup.sh
#
# Adapt the three settings below to your area.  Nothing after them is
# specific to a site.

# xdoc:begin settings
export XERO_ROOT="${XERO_ROOT:-$HOME/xero}"     # the xero area
XERO_TOPIC="${XERO_TOPIC:-xerosere}"            # the topic built there
export XEROSERE_WORK="${XEROSERE_WORK:-$HOME/xerosere-work}"   # where walk-throughs write
# xdoc:end settings

# xdoc:begin contract
eval "$(cd "$XERO_ROOT" && xero env -t "$XERO_TOPIC")" || return 1

# Names used by the documentation only; no xerosere package reads them
# (docs/admin/environment.md):
export XEROSERE_PREFIX="$XERO_INSTALL"          # where the xerosere packages are installed
mkdir -p "$XEROSERE_WORK"
# xdoc:end contract
