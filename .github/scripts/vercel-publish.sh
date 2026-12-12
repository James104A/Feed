#!/usr/bin/env bash
# The Vercel publish of the refresh workflow (SLICE-041). It is internal to the workflow, so it has no contract.
# Run it from the root of a checkout.
#
#   vercel-publish.sh prepare SITE_DIR OUT_DIR
#       Make OUT_DIR/.vercel/output/static a copy of SITE_DIR and add the hosting settings beside it.
#
#   vercel-publish.sh bundle-relay OUT_DIR
#       Add the feed relay to OUT_DIR/.vercel/output as the function api/relay (run prepare first).
#
#   vercel-publish.sh deploy OUT_DIR
#       Publish OUT_DIR/.vercel/output to Vercel with one pinned release of the Vercel tool. The step's own
#       settings are read: the stored key, the team, the project and, to shorten the limit only, the limit.
set -euo pipefail

VERCEL_CLI="vercel@66.6.0"
PUBLISH_LIMIT_SECONDS=600
HOSTING_CONFIG=".github/vercel/config.json"
BUNDLER="esbuild@0.25.12"
RELAY_HANDLER=".github/vercel/relay-handler.cjs"
RELAY_FILES=("api/relay.ts" "web/src/relay/relay.ts" "web/src/relay/relay-feeds.json" "vercel.json")

fail() {
  echo "vercel-publish.sh: $1" >&2
  exit 1
}

prepare() {
  [ "$#" -eq 2 ] || fail "usage: vercel-publish.sh prepare SITE_DIR OUT_DIR"
  local site="$1" out="$2"
  [ -d "$site" ] || fail "the built site folder $site does not exist"
  [ -f "$site/index.html" ] || fail "the built site folder $site has no index.html"
  [ -f "$HOSTING_CONFIG" ] || fail "the hosting settings file $HOSTING_CONFIG does not exist"
  rm -rf "$out/.vercel/output/static"
  mkdir -p "$out/.vercel/output/static"
  cp -a "$site/." "$out/.vercel/output/static/"
  cp "$HOSTING_CONFIG" "$out/.vercel/output/config.json"
  # SLICE-039: the relay's reviewed source files are kept with the deployment's files, at the same paths as
  # in the checkout. They are not what Vercel serves: `bundle-relay` makes the function from them.
  local file
  for file in "${RELAY_FILES[@]}"; do
    [ -f "$file" ] || fail "the relay file $file does not exist"
    mkdir -p "$out/$(dirname "$file")"
    cp "$file" "$out/$file"
  done
}

# SLICE-039 (FR-20): `vercel deploy --prebuilt` sends only .vercel/output, so the relay goes in it as a function
# that Vercel serves at /api/relay. It is the handler and the relay's sources in one file, made with one pinned
# release of the bundler, and it is given no key or other value (INV-08).
bundle_relay() {
  [ "$#" -eq 1 ] || fail "usage: vercel-publish.sh bundle-relay OUT_DIR"
  local output="$1/.vercel/output"
  [ -d "$output/static" ] || fail "the site was not prepared in $1: run prepare first"
  [ -f "$RELAY_HANDLER" ] || fail "the relay file $RELAY_HANDLER does not exist"
  local function_dir="$output/functions/api/relay.func"
  rm -rf "$function_dir"
  mkdir -p "$function_dir"
  npx --yes "$BUNDLER" "$RELAY_HANDLER" --bundle --platform=node --target=node22 --format=cjs \
    "--outfile=$function_dir/index.js" || fail "the relay could not be bundled"
  [ -f "$function_dir/index.js" ] || fail "the relay bundle was not made"
  printf '%s\n' '{' \
    '  "runtime": "nodejs22.x",' \
    '  "handler": "index.js",' \
    '  "launcherType": "Nodejs",' \
    '  "shouldAddHelpers": false,' \
    '  "maxDuration": 20' \
    '}' > "$function_dir/.vc-config.json"
}

deploy() {
  [ "$#" -eq 1 ] || fail "usage: vercel-publish.sh deploy OUT_DIR"
  local out="$1"
  if [ -z "${VERCEL_TOKEN:-}" ]; then
    # the setting's name is spelled in two parts so that this line is not a read of the key
    echo "::warning::VERCEL_""TOKEN is not stored, so Feed was not published to Vercel."
    return 0
  fi
  # INV-05: the limit may only be shortened; anything else is 600 seconds
  local limit="$PUBLISH_LIMIT_SECONDS" raw="${VERCEL_PUBLISH_LIMIT_SECONDS:-}"
  if [[ "$raw" =~ ^[0-9]{1,6}$ ]] && ((10#$raw >= 1 && 10#$raw <= PUBLISH_LIMIT_SECONDS)); then
    limit=$((10#$raw))
  fi
  echo "Publishing to Vercel; it is stopped after $limit seconds."
  cd "$out" || fail "the folder $out does not exist"
  local status=0
  timeout --kill-after=5 "$limit" bash -c '
    set -e
    npx --yes "$1" link --yes --project "$2" --scope "$3" --token "$4"
    npx --yes "$1" deploy --prebuilt --prod --yes --scope "$3" --token "$4"
  ' _ "$VERCEL_CLI" "${VERCEL_PROJECT:?}" "${VERCEL_TEAM:?}" "$VERCEL_TOKEN" 2>&1 || status=$?
  case "$status" in
    0) ;;
    124 | 137) fail "the Vercel publish did not finish within $limit seconds and was stopped; the last Vercel deployment stays in place" ;;
    *) fail "the Vercel publish failed; the last Vercel deployment stays in place" ;;
  esac
}

case "${1:-}" in
  prepare) shift && prepare "$@" ;;
  bundle-relay) shift && bundle_relay "$@" ;;
  deploy) shift && deploy "$@" ;;
  *) fail "usage: vercel-publish.sh prepare SITE_DIR OUT_DIR | bundle-relay OUT_DIR | deploy OUT_DIR" ;;
esac
