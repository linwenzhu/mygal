#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
: "${RENPY_SDK:?Set RENPY_SDK to the absolute path of the RenPy SDK}"
sandbox="$(mktemp -d "${TMPDIR:-/tmp}/mygal-qa.XXXXXXXX")"
trap 'rm -rf -- "$sandbox"' EXIT
project="$sandbox/project"
mkdir -p "$project"
tar -C "$root" --exclude=game/saves --exclude=game/cache --exclude='*.rpyc' -cf - game |
  tar -C "$project" -xf -
export RENPY_PATH_TO_SAVES="$sandbox/saves"

"$RENPY_SDK/renpy.sh" "$project" lint --error-code
"$RENPY_SDK/renpy.sh" "$project" test s0.save_and_stay
"$RENPY_SDK/renpy.sh" "$project" test s0.reload_and_return
"$RENPY_SDK/renpy.sh" "$project" test s0.rollback_reselect s0.preferences_and_skip s0.atl_registry
