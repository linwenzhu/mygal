#!/bin/sh
set -eu
here=$(CDPATH="" cd -- "$(dirname -- "$0")" && pwd -P)
router_source=$(CDPATH="" cd -- "${1:?pass the local pinned checkout}" && pwd -P)
module_dir=$(CDPATH="" cd -- "${2:?pass a local node-semver module directory}" && pwd -P)
expected=f97a824f8ad4c5d507762a6a46874cb32a5778a8
head=$(git -C "$router_source" rev-parse HEAD)
test "$head" = "$expected"
test -z "$(git -C "$router_source" status --porcelain --untracked-files=no)"
MODEL_ROUTER_SOURCE="$router_source" MODEL_ROUTER_SEMVER="$module_dir" MODEL_ROUTER_VERIFIED_HEAD="$head" \
  node --permission --allow-fs-read="$here" --allow-fs-read="$router_source" --allow-fs-read="$module_dir" \
    --test-reporter=tap "$here/router.test.mjs"
