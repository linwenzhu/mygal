#!/bin/sh
# Use the packaged launcher, a disposable DSH_HOME/CWD and no network adapters or Web listener.
set -eu
here=$(CDPATH="" cd -- "$(dirname -- "$0")" && pwd -P)
package=$(dirname -- "$here")
dsh=${1:?pass the absolute DSH 0.2.2-rc.5 launcher path}
case "$dsh" in /*) ;; *) exit 2 ;; esac
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
cd "$scratch"
scratch=$(pwd -P)
run_dsh() {
  env -i PATH="/usr/bin:/bin:/usr/sbin:/sbin" DSH_HOME="$scratch" DSH_TELEMETRY_DISABLED=1 npm_config_offline=true npm_config_ignore_scripts=true "$dsh" "$@"
}
profile=m22-router-test
test "$(run_dsh --version)" = 0.2.2-rc.5
mkdir -p profiles/"$profile" synthetic/case-a
# No shipped bundle runs here. Supply only local Host service modules below.
printf '%s\n' '{"name":"m22-codex-smoke","private":true,"dsh":{"profile":{"bundles":[]}}}' > "profiles/$profile/package.json"
printf '%s\n' '[]' > "profiles/$profile/cordis.yml"
printf '%s\n' '[]' > "profiles/$profile/cordis.patch.yml"
cp "$here/rc5-probe.mjs" ./rc5-probe.mjs

run_dsh plugin --profile "$profile" add "file:$package" --offline --ignore-scripts > install.log
installed="profiles/$profile/node_modules/mygal-m22-strict-router"
for file in index.mjs contract.mjs router.mjs; do
  cmp "$installed/lib/$file" "$package/lib/$file"
done
cmp "$installed/cordis.patch.yml" "$package/cordis.patch.yml"
echo 'PASS official offline file: install and identical packaged bytes'
cat > probe-overlay.yml <<OVERLAY
- insert:
    - id: typert
      name: '@deepseek-ai/dsh-typert-registry'
    - id: system-prompt
      name: '@deepseek-ai/dsh-system-prompt'
    - id: tools
      name: '@deepseek-ai/dsh-tools'
    - id: llm
      name: '@deepseek-ai/dsh-llm'
    - id: sessions
      name: '@deepseek-ai/dsh-session'
    - id: session-query
      name: '@deepseek-ai/dsh-session-query-sqlite'
      config: { path: ':memory:', openAt: never }
    - id: probe
      name: ./rc5-probe.mjs
      config: { enabled: true }
- id: mygal-m22-strict-router
  config:
    workspaceRoot: $scratch/synthetic
    parent: { provider: synthetic-parent, model: synthetic-parent-model }
    trialChild: { provider: synthetic-child, model: synthetic-child-model }
    children: [{ provider: synthetic-child, model: synthetic-child-model }]
OVERLAY
registry="$package/config/verify-registry.yml"
run_dsh --profile "$profile" --patch "$scratch/probe-overlay.yml" --patch "$registry" > enabled.log
test "$(grep -Fc '{"check":"mygal-m22-verify-registry","registered":true,"originalPresent":false}' enabled.log)" = 1
echo 'PASS isolation-only registry observer; original delegate absent'
grep -Fx 'PASS rc.5 tool registered; live policy authorized and changed; zero spawn or discovery' enabled.log
grep -Fx 'PASS rc.5 stream and prepared stream denied; two local metadata preparations precede denial; zero adapter streams' enabled.log

sed '/^- id: mygal-m22-strict-router/,$d' probe-overlay.yml > absent-overlay.yml
printf '%s\n' '- id: probe' '  config: { enabled: false }' >> absent-overlay.yml
printf '%s\n' '- id: mygal-m22-strict-router' '  disabled: true' > disable-overlay.yml
run_dsh --profile "$profile" --patch "$scratch/absent-overlay.yml" --patch "$scratch/disable-overlay.yml" > disabled.log
grep -Fx 'PASS rc.5 unregistered; synthetic stream restored' disabled.log
run_dsh plugin --profile "$profile" remove mygal-m22-strict-router > remove.log
test ! -e "$installed"
run_dsh --profile "$profile" --patch "$scratch/absent-overlay.yml" > removed.log
grep -Fx 'PASS rc.5 unregistered; synthetic stream restored' removed.log
echo 'PASS official uninstall and guarded tool absent after reboot'
