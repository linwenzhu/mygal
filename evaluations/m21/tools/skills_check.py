"""Inspect and optionally install the two portable MyGal M21 Skills."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import yaml

M21 = Path(__file__).resolve().parents[1]
NAMES = ("mygal-storyboard-v2", "mygal-storyboard-review")
LINK = re.compile(r"(?<!!)\[[^\]]+\]\(([^ )]+)\)")
SKILL_NAME = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*\Z")


def demand(result, message):
    if not result:
        raise ValueError(message)


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(directory):
    demand(directory.is_dir() and not directory.is_symlink(), f"missing or linked skill: {directory}")
    files = {}
    for path in sorted(directory.rglob("*")):
        demand(not path.is_symlink(), f"symbolic link inside skill: {path}")
        if path.is_file():
            files[path.relative_to(directory).as_posix()] = file_hash(path)
    return files


def check_skill(directory):
    files = inventory(directory)
    demand("SKILL.md" in files, f"missing SKILL.md in {directory}")
    match = re.match(r"\A---\n(.+?)\n---\n", (directory / "SKILL.md").read_text(), re.S)
    demand(match, f"{directory.name}: missing YAML frontmatter")
    node = yaml.compose(match[1], Loader=yaml.SafeLoader)
    demand(isinstance(node, yaml.MappingNode)
           and sorted(key.value for key, _ in node.value) == ["description", "name"],
           f"{directory.name}: expected portable name/description fields")
    meta = yaml.safe_load(match[1])
    demand(isinstance(meta, dict) and set(meta) == {"name", "description"},
           f"{directory.name}: expected portable name/description fields")
    name, description = meta["name"], meta["description"]
    demand(isinstance(name, str) and SKILL_NAME.fullmatch(name) and name == directory.name,
           f"{directory.name}: invalid skill name")
    demand(isinstance(description, str) and 15 <= len(description) <= 1024 and "\n" not in description,
           f"{directory.name}: missing or invalid description")
    for file in files:
        if not file.endswith(".md"):
            continue
        path = directory / file
        for link in LINK.findall(path.read_text(encoding="utf-8")):
            if link.startswith(("#", "https://")):
                continue
            ref = (path.parent / link.split("#", 1)[0]).resolve()
            demand(ref.is_relative_to(directory.resolve()) and ref.is_file(),
                   f"{directory.name}/{file}: unreachable private reference {link}")
    return files


def manage(mode, destination):
    original = {name: check_skill(M21 / "skills" / name) for name in NAMES}
    if mode == "check":
        return original
    dest = destination.resolve()
    demand(dest.parent.name == ".agents" and dest.name == "skills",
           "choose the .agents/skills directory of an isolated DSH project")
    demand(not destination.is_symlink() and not destination.parent.is_symlink(), "destination is linked")
    if mode == "install":
        dest.mkdir(parents=True, exist_ok=True)
    for name in NAMES:
        path = dest / name
        if path.exists() or path.is_symlink():
            demand(check_skill(path) == original[name], f"{path} differs; preserve and use an empty sandbox")
        else:
            demand(mode == "install", f"skill not installed: {path}")
    for name in NAMES:
        path = dest / name
        if mode == "install" and not path.exists():
            with tempfile.TemporaryDirectory(prefix="m21-install-", dir=dest) as work:
                pending = Path(work) / name
                shutil.copytree(M21 / "skills" / name, pending)
                demand(check_skill(pending) == original[name], f"copy verification failed for {name}")
                pending.rename(path)
        elif mode == "remove":
            shutil.rmtree(path)
    return original


def check_upstream(root):
    lock = json.loads((M21 / "upstream-lock.json").read_text())
    for record in lock["upstream"]:
        repo = root / record["checkout"]
        head = subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip()
        demand(head == record["commit"], f"{repo}: wrong HEAD {head}")
        for path, expected in record["files"].items():
            demand(file_hash(repo / path) == expected, f"{repo}/{path}: mismatch")


REVIEW_HEADER = re.compile(r"^## (?:Blocker|Major|Minor|Note) · (REV-[0-9]{3,}) · .+$", re.M)
REVIEW_FIELDS = {"位置", "证据", "影响", "修改要求", "责任层", "依据", "复审"}


def check_review(path):
    text = path.read_text(encoding="utf-8")
    issues = list(REVIEW_HEADER.finditer(text))
    seen = set()
    for index, issue in enumerate(issues):
        identifier = issue[1]
        demand(identifier not in seen, f"{identifier}: duplicate review ID")
        seen.add(identifier)
        end = issues[index + 1].start() if index + 1 < len(issues) else len(text)
        body = text[issue.end():end]
        fields = dict(re.findall(r"^([^\s]+)  +(.+)$", body, re.M))
        demand(REVIEW_FIELDS <= set(fields), f"{identifier}: missing issue fields {sorted(REVIEW_FIELDS - set(fields))}")
        demand(fields["责任层"] in {"设计", "转换", "渲染", "素材"}, f"{identifier}: invalid responsibility")
    return len(issues)


def check_mygal(root):
    lock = json.loads((M21 / "upstream-lock.json").read_text())
    for record in lock["mygal"].values():
        commit = record["commit"]
        for path, digest in record["files"].items():
            content = subprocess.check_output(["git", "-C", root, "show", f"{commit}:{path}"])
            demand(hashlib.sha256(content).hexdigest() == digest, f"MyGal {commit}:{path}: mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("check", "install", "verify", "remove"))
    parser.add_argument("--skills-dir", type=Path)
    parser.add_argument("--upstream-dir", type=Path)
    parser.add_argument("--mygal-repo", type=Path)
    parser.add_argument("--review-example", type=Path)
    args = parser.parse_args()
    if args.operation != "check" and args.skills_dir is None:
        parser.error("--skills-dir is required for install, verify and remove")
    result = manage(args.operation, args.skills_dir)
    if args.upstream_dir:
        check_upstream(args.upstream_dir)
    if args.mygal_repo:
        check_mygal(args.mygal_repo)
    if args.review_example:
        demand(check_review(args.review_example) > 0, "expected a review example with at least one issue")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, yaml.YAMLError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"M21 Skill check: {exc}") from None
