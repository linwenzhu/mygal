#!/bin/sh
set -eu
here=$(CDPATH="" cd -- "$(dirname -- "$0")" && pwd -P)
source="$here/../../router-strict"
cmp "$source/contract.mjs" "$here/lib/contract.mjs"
cmp "$source/router.mjs" "$here/lib/router.mjs"
