#!/bin/sh
set -eu
here=$(CDPATH="" cd -- "$(dirname -- "$0")" && pwd -P)
render="$here/../config/render-patch.rb"
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
cd "$scratch"
printf '%s\n' '# preserve this' '[]' > empty.yml
/usr/bin/ruby "$render" enable empty.yml > enabled.yml
/usr/bin/ruby "$render" enable enabled.yml > enabled-again.yml
cmp enabled.yml enabled-again.yml
/usr/bin/ruby "$render" disable enabled.yml > disabled.yml
grep -q 'enabled: false' disabled.yml
/usr/bin/ruby "$render" remove disabled.yml > clean.yml
cmp clean.yml empty.yml
echo 'PASS enable, idempotence, disable and exact empty patch recovery'
printf '%s\n' '- id: other' "  config: { flag: !!js 'false' }" > user.yml
/usr/bin/ruby "$render" enable user.yml > merged.yml
/usr/bin/ruby "$render" remove merged.yml > clean.yml
cmp clean.yml user.yml
echo 'PASS unrelated !!js row preserved byte-for-byte'
cat "$here/../config/desktop-enable.yml" > unmanaged.yml
if /usr/bin/ruby "$render" enable unmanaged.yml > refused.yml 2> /dev/null; then exit 1; fi
test ! -s refused.yml
echo 'PASS independently configured row is refused rather than overwritten'
