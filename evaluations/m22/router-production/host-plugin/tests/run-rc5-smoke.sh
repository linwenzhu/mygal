#!/bin/sh
set -eu
here=$(CDPATH="" cd -- "$(dirname -- "$0")" && pwd -P)
pkg=$(dirname -- "$here")
dsh=${1:?pass the absolute official DSH rc.5 launcher}
case "$dsh" in /*) ;; *) exit 2 ;; esac
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
cd "$scratch"
scratch=$(pwd -P)
run_dsh() {
  env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin DSH_HOME="$scratch" DSH_TELEMETRY_DISABLED=1 npm_config_offline=true npm_config_ignore_scripts=true "$dsh" "$@"
}
profile=m22-r3-smoke
test "$(run_dsh --version)" = 0.2.2-rc.5
mkdir -p "profiles/$profile" workspace
printf '%s\n' '{"name":"m22-r3-smoke","private":true,"dsh":{"profile":{"bundles":[]}}}' > "profiles/$profile/package.json"
printf '%s\n' '[]' > "profiles/$profile/cordis.yml"
printf '%s\n' '[]' > "profiles/$profile/cordis.patch.yml"
cp "$here/rc5-smoke.mjs" fixture.mjs
run_dsh plugin --profile "$profile" add "file:$pkg" --offline --ignore-scripts > install.log
installed="profiles/$profile/node_modules/mygal-desktop-model-router"
for path in lib/index.mjs lib/session.mjs lib/activation.mjs lib/router.mjs lib/contract.mjs cordis.patch.yml; do
  cmp "$installed/$path" "$pkg/$path"
done
echo 'PASS official rc.5 file install and identical bundle bytes'
# The Desktop launcher permits plugin operations against its reserved profile.
# This desktop-named profile belongs to the new scratch DSH_HOME, not the user's Mac profile.
mkdir -p profiles/desktop
cp "profiles/$profile/cordis.yml" profiles/desktop/cordis.yml
cp "profiles/$profile/cordis.patch.yml" profiles/desktop/cordis.patch.yml
printf '%s\n' '{"name":"m22-r3-empty-desktop","private":true,"dsh":{"profile":{"bundles":[]}}}' > profiles/desktop/package.json
run_dsh plugin --profile desktop add "file:$pkg" --offline --ignore-scripts > desktop-install.log
cmp profiles/desktop/node_modules/mygal-desktop-model-router/lib/index.mjs "$pkg/lib/index.mjs"
run_dsh plugin --profile desktop remove mygal-desktop-model-router > desktop-remove.log
test ! -e profiles/desktop/node_modules/mygal-desktop-model-router
echo 'PASS official Desktop add/remove against disposable desktop profile'
cat > services.yml <<'YAML'
- insert:
    - { id: typert, name: '@deepseek-ai/dsh-typert-registry' }
    - { id: system-prompt, name: '@deepseek-ai/dsh-system-prompt' }
    - { id: tools, name: '@deepseek-ai/dsh-tools' }
    - { id: executor, name: '@deepseek-ai/dsh-tool-executor-native' }
    - { id: llm, name: '@deepseek-ai/dsh-llm' }
    - { id: sessions, name: '@deepseek-ai/dsh-session' }
    - { id: projection, name: '@deepseek-ai/dsh-session-projection' }
    - { id: agents, name: '@deepseek-ai/dsh-agent' }
    - { id: agent-loop, name: '@deepseek-ai/dsh-agent-loop' }
    - { id: subagents, name: '@deepseek-ai/dsh-subagent' }
    - { id: spawn, name: '@deepseek-ai/dsh-subagent-spawn-in-process' }
    - id: session-query
      name: '@deepseek-ai/dsh-session-query-sqlite'
      config: { path: ':memory:', openAt: never }
    - { id: fixture, name: ./fixture.mjs, config: { enabled: false } }
YAML
printf '%s\n' '- id: fixture' '  config: { enabled: true }' > fixture-enabled.yml
run_dsh --profile "$profile" --patch "$scratch/services.yml" > default.log
grep -Fx 'PASS rc.5 ordinary inference unchanged and delegation unavailable' default.log
run_dsh --profile "$profile" --patch "$scratch/services.yml" --patch "$scratch/fixture-enabled.yml" \
  --patch "$pkg/config/desktop-enable.yml" > enabled.log
grep '^PASS rc.5 ' enabled.log
test "$(grep -c '^PASS rc.5 ' enabled.log)" = 5
run_dsh --profile "$profile" --patch "$scratch/services.yml" --patch "$pkg/config/desktop-enable.yml" \
  --patch "$pkg/config/desktop-disable.yml" > disabled.log
grep -Fx 'PASS rc.5 ordinary inference unchanged and delegation unavailable' disabled.log
run_dsh plugin --profile "$profile" remove mygal-desktop-model-router > remove.log
test ! -e "$installed"
run_dsh --profile "$profile" --patch "$scratch/services.yml" > removed.log
grep -Fx 'PASS rc.5 ordinary inference unchanged and delegation unavailable' removed.log
echo 'PASS official uninstall and ordinary inference restored'
