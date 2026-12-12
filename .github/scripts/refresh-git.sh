#!/usr/bin/env bash
# The git work of the refresh workflow (SLICE-004). It is internal to the workflow, so it has no contract.
# Run it from the root of a checkout whose `origin` is the project's repository.
#
#   refresh-git.sh load-state
#       Write the engine's working memory, state/items.json, from the `data` branch of origin.
#       When origin has no `data` branch, or the branch has no such file, do nothing and exit 0: the
#       engine starts empty (ADR-0003).
#
#   refresh-git.sh save-state
#       Save state/items.json as a one-file commit on origin's `data` branch (FR-04). The commit is made
#       with git plumbing only, so the checked-out branch, the index and the working tree are never
#       touched and nothing is added to the project's main history (INV-03). Exits non-zero, changing
#       nothing, when state/items.json does not exist.
#
#   refresh-git.sh keepalive <default-branch>
#       Keep the schedule switched on (FR-05). Quiet days are the whole days from the committer time of
#       HEAD to now (REFRESH_NOW in Unix seconds when set, else the clock). At 45 or more, write one line
#       (the UTC time) to .github/heartbeat, commit only that file and push HEAD to origin's
#       <default-branch>; below 45 change nothing. Prints one line saying which happened.
#
# The sign-in (SLICE-032). When the step gives REFRESH_GIT_TOKEN (the job's own token), every fetch and
# push sends one `Authorization: Basic` header made from `x-access-token:<token>`, set through the
# GIT_CONFIG_COUNT environment settings so the token is never on a command line or in the output. When
# the checkout already holds a sign-in for origin (an http.extraheader setting, with or without a URL in its key, or a user in the
# address of origin) the script refuses, before any request, instead of sending a second one. With no
# token it adds no sign-in of its own. The settings also set core.hooksPath=/dev/null for every
# subcommand, so no hook planted in the checkout runs.
set -euo pipefail

STATE_FILE="state/items.json"
HEARTBEAT_FILE=".github/heartbeat"
QUIET_DAYS_LIMIT=45
BOT_NAME="github-actions[bot]"
BOT_EMAIL="41898282+github-actions[bot]@users.noreply.github.com"

die() {
  echo "refresh-git.sh: $*" >&2
  exit 1
}

# Succeeds when origin has a `data` branch, fails when it has none, and stops the script when origin
# cannot be asked (ls-remote exits 2 for "no matching ref" and something else for a real failure).
data_branch_exists() {
  local status=0
  git ls-remote --exit-code --heads origin data >/dev/null || status=$?
  case "$status" in
    0) return 0 ;;
    2) return 1 ;;
    *) die "cannot read the branches of origin" ;;
  esac
}

load_state() {
  if data_branch_exists; then
    git fetch --quiet --depth 1 origin data
    if git cat-file -e "FETCH_HEAD:${STATE_FILE}" 2>/dev/null; then
      mkdir -p "$(dirname "${STATE_FILE}")"
      git show "FETCH_HEAD:${STATE_FILE}" >"${STATE_FILE}"
    fi
  fi
}

save_state() {
  [ -f "${STATE_FILE}" ] || die "there is no ${STATE_FILE} to save"
  local parent_args=()
  if data_branch_exists; then
    git fetch --quiet --depth 1 origin data
    parent_args=(-p "$(git rev-parse FETCH_HEAD)")
  fi
  local blob inner tree commit
  blob="$(git hash-object -w --no-filters "${STATE_FILE}")"
  inner="$(printf '100644 blob %s\t%s\n' "${blob}" "$(basename "${STATE_FILE}")" | git mktree)"
  tree="$(printf '040000 tree %s\t%s\n' "${inner}" "$(dirname "${STATE_FILE}")" | git mktree)"
  commit="$(
    GIT_AUTHOR_NAME="${BOT_NAME}" GIT_AUTHOR_EMAIL="${BOT_EMAIL}" \
      GIT_COMMITTER_NAME="${BOT_NAME}" GIT_COMMITTER_EMAIL="${BOT_EMAIL}" \
      git commit-tree "${tree}" ${parent_args[@]+"${parent_args[@]}"} -m "Save the refresh working memory"
  )"
  git push --quiet origin "${commit}:refs/heads/data"
}

keepalive() {
  local branch="${1:-}"
  [ -n "${branch}" ] || die "keepalive needs the default branch name"
  local now last quiet_days
  now="${REFRESH_NOW:-$(date +%s)}"
  last="$(git log -1 --format=%ct HEAD)"
  quiet_days=$(((now - last) / 86400))
  if [ "${quiet_days}" -lt "${QUIET_DAYS_LIMIT}" ]; then
    echo "keepalive not needed: ${quiet_days} quiet days"
    return 0
  fi
  mkdir -p "$(dirname "${HEARTBEAT_FILE}")"
  date -u -d "@${now}" +%Y-%m-%dT%H:%M:%SZ >"${HEARTBEAT_FILE}"
  git add -- "${HEARTBEAT_FILE}"
  GIT_AUTHOR_NAME="${BOT_NAME}" GIT_AUTHOR_EMAIL="${BOT_EMAIL}" \
    GIT_COMMITTER_NAME="${BOT_NAME}" GIT_COMMITTER_EMAIL="${BOT_EMAIL}" \
    git commit --quiet --only -m "Keep the refresh schedule switched on" -- "${HEARTBEAT_FILE}"
  git push --quiet origin "HEAD:refs/heads/${branch}"
  echo "keepalive needed: ${quiet_days} quiet days"
}

# Adds settings to git through the environment, after any already set, so the checkout's own
# configuration cannot override them: hooks are always switched off, and the sign-in is added only
# when the step gave a token.
configure_git() {
  local count="${GIT_CONFIG_COUNT:-0}"
  [[ "${count}" =~ ^[0-9]+$ ]] || die "GIT_CONFIG_COUNT must be a number"
  export "GIT_CONFIG_KEY_${count}=core.hooksPath" "GIT_CONFIG_VALUE_${count}=/dev/null"
  count=$((count + 1))
  if [ -n "${REFRESH_GIT_TOKEN:-}" ]; then
    local origin_url=""
    # git lowercases the section and the name of a setting when it lists them, so this matches
    # `http.extraheader` and `http.<url>.extraheader` in any letter case.
    if git config --get-regexp '^http\.(.*\.)?extraheader$' >/dev/null 2>&1; then
      die "the checkout already holds a sign-in for origin; refusing to send a second one"
    fi
    origin_url="$(git remote get-url origin 2>/dev/null || true)"
    if [[ "${origin_url}" =~ ^[A-Za-z][A-Za-z0-9+.-]*://[^/]*@ ]]; then
      die "the checkout already holds a sign-in for origin; refusing to send a second one"
    fi
    local credentials
    credentials="$(printf 'x-access-token:%s' "${REFRESH_GIT_TOKEN}" | base64 | tr -d '\n')"
    export "GIT_CONFIG_KEY_${count}=http.extraHeader" "GIT_CONFIG_VALUE_${count}=Authorization: Basic ${credentials}"
    count=$((count + 1))
  fi
  unset REFRESH_GIT_TOKEN
  export GIT_CONFIG_COUNT="${count}"
}

configure_git

case "${1:-}" in
  load-state) load_state ;;
  save-state) save_state ;;
  keepalive) keepalive "${2:-}" ;;
  *) die "unknown subcommand '${1:-}'; use load-state, save-state or keepalive" ;;
esac
