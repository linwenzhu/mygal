"""Verify known skill bytes and stage an explicit read/native sandbox."""
import json
from pathlib import Path
import subprocess

from freeze import checked, require

HERE = Path(__file__).resolve().parents[1]
LOCK = json.loads((HERE / "skill-lock.json").read_bytes())
GROUPS = {
    "review": ("mygal-avg", "story-review", "story-deslop"),
    "revision": ("mygal-avg", "story-short-write", "story-deslop"),
    "board": ("mygal-storyboard-v2",),
}


def skill_bytes(repo, oh, stage, mode):
    require(stage in GROUPS and mode in ("read", "native"), "invalid stage or Skill mode")
    all_files, markdown = {}, []
    root = ".agents/skills" if mode == "native" else "skill-source"
    for family, pin in LOCK["sources"].items():
        for relative, spec in pin["files"].items():
            target = spec["target"]
            group = target.split("/")[0]
            if group not in GROUPS[stage] and group != "project":
                continue
            checkout = oh if family == "oh-story" else repo
            require(checkout is not None, "provide the existing pinned Oh Story checkout")
            raw = subprocess.check_output(["git", "-C", str(checkout), "show", f"{pin['commit']}:{relative}"],
                                          stderr=subprocess.DEVNULL)
            checked(raw, spec["sha256"], relative)
            if relative == "docs/technical_design.md":
                section = raw.decode().split("\n## 剧本流程\n", 1)[1].split("\n## ", 1)[0].strip()
                raw = ("## 剧本流程\n\n" + section + "\n").encode()
            filename = target.removeprefix("project/") if group == "project" else f"{root}/{target}"
            all_files[filename] = raw
            markdown.append((filename, raw))
    if mode == "read":
        prompt = b"\n".join(("\n## " + name + "\n\n").encode() + body for name, body in markdown)
    elif stage == "review":
        prompt = b"/story-review solo\n\n"
    elif stage == "revision":
        prompt = b"/mygal-avg\n/story-short-write\n\n"
    else:
        prompt = b"/mygal-storyboard-v2\n\n"
    return all_files, prompt
