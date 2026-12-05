#!/bin/sh
set -eu
here=$(CDPATH="" cd -- "$(dirname -- "$0")" && pwd -P)
strict=$(CDPATH="" cd -- "$here/../.." && pwd -P)
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
scratch=$(CDPATH="" cd -- "$scratch" && pwd -P)
mkdir -p "$scratch/physical/case-a"
ln -s physical "$scratch/alias"
sh "$here/../build.sh" --check
MODEL_ROUTER_TEST_ROOT="$scratch" node --permission \
  --allow-fs-read="$strict" --allow-fs-read="$scratch" --allow-fs-write="$scratch" \
  --test-reporter=tap "$here/plugin.test.mjs"
