#!/usr/bin/env bash
# The Vercel publish of the refresh workflow (SLICE-041). It is internal to the workflow, so it has no contract.
# Run it from the root of a checkout.
#
#   vercel-publish.sh prepare SITE_DIR OUT_DIR
#       Make OUT_DIR/.vercel/output/static a copy of SITE_DIR and add the hosting settings beside it.
#
#   vercel-publish.sh deploy OUT_DIR
#       Publish OUT_DIR/.vercel/output to Vercel with one pinned release of the Vercel tool.
#
# Not written yet: every subcommand exits 1.
set -euo pipefail

VERCEL_CLI="vercel@66.6.0"
PUBLISH_LIMIT_SECONDS=600

case "${1:-}" in
  prepare | deploy) exit 1 ;;
  *) exit 1 ;;
esac
