#!/bin/sh
set -eu
here=$(CDPATH="" cd -- "$(dirname -- "$0")" && pwd -P)
pkg=$(dirname -- "$here")
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
scratch=$(CDPATH="" cd -- "$scratch" && pwd -P)
sh "$pkg/check.sh"
MYGAL_TEST_ROOT="$scratch" node --permission --allow-fs-read="$pkg" \
  --allow-fs-read="$scratch" --allow-fs-write="$scratch" --test-reporter=tap "$here/router.test.mjs"
