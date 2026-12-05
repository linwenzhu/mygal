#!/bin/sh
set -eu
here=$(CDPATH="" cd -- "$(dirname -- "$0")" && pwd -P)
root=$(dirname -- "$here")
if [ "${1:-}" = --check ]; then
  cmp "$here/src/index.mjs" "$here/lib/index.mjs"
  cmp "$root/contract.mjs" "$here/lib/contract.mjs"
  cmp "$root/router.mjs" "$here/lib/router.mjs"
else
  mkdir -p "$here/lib"
  cp "$here/src/index.mjs" "$here/lib/index.mjs"
  cp "$root/contract.mjs" "$root/router.mjs" "$here/lib/"
fi
