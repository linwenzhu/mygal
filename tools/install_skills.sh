#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$root/.local" "$root/.agents/skills"

checkout() {
  local origin="$1" pin="$2" target="$3"
  if [ ! -d "$target/.git" ]; then
    git init -q "$target"
    git -C "$target" remote add origin "$origin"
  fi
  if [ "$(git -C "$target" remote get-url origin)" != "$origin" ]; then
    printf 'Unexpected origin in %s\n' "$target" >&2
    return 1
  fi
  if [ "$(git -C "$target" rev-parse HEAD 2>/dev/null || :)" != "$pin" ]; then
    git -C "$target" fetch --depth=1 origin "$pin"
    git -C "$target" checkout --detach "$pin"
  fi
  test -z "$(git -C "$target" status --porcelain --untracked-files=no)"
}

checkout https://github.com/zenstory-ai/oh-story-claudecode.git \
  545d022adfe00484d98d415747db7210c8a787aa "$root/.local/oh-story"
checkout https://github.com/little-KaoKao/renpy-agent.git \
  9664c1af2d9e2920dcf1d00134e37417770984be "$root/.local/renpy-agent"

for name in story story-setup story-short-write story-long-write story-review story-deslop; do
  destination="$root/.agents/skills/$name"
  if [ ! -e "$destination" ] && [ ! -L "$destination" ]; then
    ln -s "../../.local/oh-story/skills/$name" "$destination"
  fi
  test -f "$destination/SKILL.md"
  diff -qr "$root/.local/oh-story/skills/$name" "$destination"
done

destination="$root/.agents/skills/renpy-storyboard"
source="$root/.local/renpy-agent/resources/renpy-storyboard"
if [ ! -e "$destination" ] && [ ! -L "$destination" ]; then
  cp -R "$source" "$destination"
fi
diff -qr "$source" "$destination"
printf 'Pinned project Skills are present in %s\n' "$root/.agents/skills"
