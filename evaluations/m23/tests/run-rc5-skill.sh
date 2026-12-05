#!/bin/sh
set -eu
here=$(CDPATH="" cd -- "$(dirname -- "$0")" && pwd -P)
dsh=${1:?absolute app dsh launcher}
bundle=${2:?absolute frozen native bundle}
case "$dsh:$bundle" in /*:/*) ;; *) exit 2 ;; esac
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
cd "$scratch"
scratch=$(pwd -P)
mkdir -m 700 -p fixture profiles/m23-skill-check local-agents local-dsh
cp -R "$bundle/W01/." fixture/
cp "$here/rc5-skill.mjs" ./fixture.mjs
printf '%s\n' '{"name":"m23-skill-check","private":true,"dsh":{"profile":{"bundles":[]}}}' > profiles/m23-skill-check/package.json
printf '%s\n' '[]' > profiles/m23-skill-check/cordis.yml
printf '%s\n' '[]' > profiles/m23-skill-check/cordis.patch.yml
cat > overlay.yml <<YAML
- insert:
    - { id: typert, name: '@deepseek-ai/dsh-typert-registry' }
    - { id: prompt, name: '@deepseek-ai/dsh-system-prompt' }
    - { id: tools, name: '@deepseek-ai/dsh-tools' }
    - { id: executor, name: '@deepseek-ai/dsh-tool-executor-native' }
    - { id: llm, name: '@deepseek-ai/dsh-llm' }
    - { id: sessions, name: '@deepseek-ai/dsh-session' }
    - { id: projections, name: '@deepseek-ai/dsh-session-projection' }
    - { id: agents, name: '@deepseek-ai/dsh-agent' }
    - { id: loop, name: '@deepseek-ai/dsh-agent-loop' }
    - { id: skills, name: '@deepseek-ai/dsh-skill' }
    - id: filesystem-skill
      name: '@deepseek-ai/dsh-skill-filesystem'
      config: { dshHome: "$scratch/local-dsh", agentsHome: "$scratch/local-agents", watch: false }
    - { id: tool-skill, name: '@deepseek-ai/dsh-tool-skill' }
    - id: query
      name: '@deepseek-ai/dsh-session-query-sqlite'
      config: { path: ':memory:', openAt: never }
    - { id: fixture, name: ./fixture.mjs }
YAML
run_dsh() {
  env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin DSH_HOME="$scratch" DSH_TELEMETRY_DISABLED=1 "$dsh" "$@"
}
test "$(run_dsh --version)" = 0.2.2-rc.5
run_dsh --profile m23-skill-check --patch "$scratch/overlay.yml" > result.log
grep '^PASS ' result.log
test "$(grep -c '^PASS ' result.log)" = 2
