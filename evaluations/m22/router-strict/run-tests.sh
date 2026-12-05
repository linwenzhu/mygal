#!/bin/sh
set -eu
here=$(CDPATH="" cd -- "$(dirname -- "$0")" && pwd -P)
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
scratch=$(CDPATH="" cd -- "$scratch" && pwd -P)
mkdir -p "$scratch/symlink-cases/real"
ln -s real "$scratch/symlink-cases/link"
MODEL_ROUTER_TEST_ROOT="$scratch" node --permission \
  --allow-fs-read="$here" --allow-fs-read="$scratch" --allow-fs-write="$scratch" \
  --test-reporter=tap "$here/tests/strict.test.mjs"
