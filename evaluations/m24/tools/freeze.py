"""Select locked SC001 material from fixed Git objects."""
import hashlib
from io import BytesIO
import json
from pathlib import Path
import stat
import subprocess

from PIL import Image
import yaml

from staging import SLOTS, CANVAS, MOTIONS
from skills_check import check_skill

ROOT = Path(__file__).resolve().parents[1]
LOCK = json.loads((ROOT / "freeze-lock.json").read_text())
V2 = "evaluations/m21/skills/mygal-storyboard-v2/"
REFERENCE = "evaluations/m21/SC001/v2/scene.yaml"
SOURCE = "story/fixtures/scripts/SC001.yaml"
SKILL = "mygal-storyboard-v2"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def checked(raw, expected, name):
    require(digest(raw) == expected, f"locked content differs: {name}")
    return raw


def immutable_file(path, limit=512_000):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size <= limit, "unsafe or oversized input")
    return path.read_bytes()


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def jail(path, *, new=False):
    require(not any(item.is_symlink() for item in (path, *path.parents)), "symlink in local artifact path")
    if new:
        path.mkdir(mode=0o700, parents=False)
    require(path.is_dir() and stat.S_IMODE(path.stat().st_mode) & 0o077 == 0, "use a private directory (0700)")
    return path.resolve()


def git_blob(repo, family, path):
    pin = LOCK[family]
    raw = subprocess.check_output(["git", "-C", str(repo), "show", f"{pin['commit']}:{path}"],
                                  stderr=subprocess.DEVNULL)
    return checked(raw, pin["files"][path], path)


def check_tools(repo):
    for path, sha in LOCK["m21"]["files"].items():
        checked((repo / path).read_bytes(), sha, path)


def check_sdk(sdk):
    require(sdk.name == "renpy.sh" and sdk.is_file(), "specify the fixed Ren'Py renpy.sh")
    for path, sha in LOCK["sdk"]["files"].items():
        checked((sdk.parent / path).read_bytes(), sha, path)
    return LOCK["sdk"]["version"]


def script_graph(raw, *, require_frozen_ids=True):
    story = yaml.safe_load(raw)
    require(story["scene_id"] == "SC001" and story["route_id"] == "ROUTE_COMMON"
            and story["use"] == "internal_test", "unexpected frozen fixture")
    by_label = {row["label"]: row for row in story["segments"]}
    lines = [line for segment in story["segments"] for line in segment["lines"]]
    if require_frozen_ids:
        require([line["line_id"] for line in lines] == [f"SC001_L{i:03}" for i in range(1, 48)],
                "47 line IDs changed")

    def visit(label, trail, choices):
        require(label in by_label and label not in trail, "unexpected frozen graph")
        segment = by_label[label]
        trail = [*trail, label]
        last = segment["lines"][-1]
        if last["type"] == "choice":
            for item in last["options"]:
                yield from visit(item["target"], trail, [*choices, item])
        elif "next" in segment:
            yield from visit(segment["next"], trail, choices)
        else:
            yield {"segments": trail, "choice": choices,
                   "line_ids": [line["line_id"] for part in trail for line in by_label[part]["lines"]]}

    routes = list(visit(story["start"], [], []))
    require(len(routes) == 2 and all(path["segments"][-1] == "sc001_end" for path in routes), "unexpected frozen routes")
    return {"scene": "SC001", "lines": [x["line_id"] for x in lines], "routes": routes, "target": "sc001_end"}


def runtime_export(repo, out):
    out.mkdir(mode=0o700)
    for name in LOCK["runtime"]["files"]:
        put(out / name, git_blob(repo, "runtime", name))
    return out


def model_files(repo, mode):
    require(mode in ("native", "read"), "unknown Skill mode")
    source = git_blob(repo, "runtime", SOURCE)
    require(source == git_blob(repo, "dsh", "evaluations/m21/inputs/SC001.yaml"), "the source pins disagree")
    capabilities = git_blob(repo, "runtime", "storyboard/schema/capabilities.yaml")
    require(capabilities == git_blob(repo, "dsh", "evaluations/m21/inputs/capabilities.yaml"), "capability tables differ")
    manifest = yaml.safe_load(git_blob(repo, "runtime", "assets/manifest.yaml"))
    licenses = yaml.safe_load(git_blob(repo, "runtime", "assets/licenses.yaml"))
    rights = {item["asset_id"]: item for item in licenses["licenses"]}
    descriptions = {}
    for line in git_blob(repo, "dsh", "evaluations/m21/inputs/assets.md").decode().splitlines():
        if not line.startswith("| "):
            continue
        fields = [field.strip() for field in line.strip("|").split("|")]
        if len(fields) == 5:
            descriptions[fields[0]] = fields[3].replace("同一画布/身体", "同一画布，整身 RGB 差异已知")
    assets = {}
    for row in manifest["assets"]:
        key, relative = row["asset_id"], row["relative_path"]
        binary = git_blob(repo, "runtime", relative)
        require(row["test_only"] and row["license_status"] == "approved" and rights[key]["status"] == "approved",
                "asset is not an approved internal fixture")
        checked(binary, row["sha256"], key)
        values = {k: row[k] for k in ("type", "relative_path", "character_id", "dimensions", "duration")
                  if k in row}
        values["description"] = descriptions[key]
        values["sha256"] = digest(binary)
        values["use"] = "internal_test"
        if row["type"] == "sprite":
            with Image.open(BytesIO(binary)) as image:
                rect = image.convert("RGBA").getchannel("A").getbbox()
                require(rect is not None, "empty sprite")
                values["size"], values["alpha_bbox"] = image.size, rect
        assets[key] = values
    root = ".agents/skills" if mode == "native" else "skill-source"
    skills = {name: git_blob(repo, "m21", V2 + name) for name in ("SKILL.md", "references/contract.md")}
    check_skill(repo / V2)
    files = {SOURCE: source, "storyboard/schema/capabilities.yaml": capabilities,
             "story/characters.md": git_blob(repo, "dsh", "evaluations/m21/inputs/characters.md"),
             "storyboard/schema/README.md": git_blob(repo, "dsh", "evaluations/m21/inputs/storyboard-schema.md"),
             "SC001-routes.json": json_bytes(script_graph(source)),
             "assets/registry.json": json_bytes(assets),
             "stage-geometry.json": json_bytes({"canvas": CANVAS, "slots": SLOTS, "bottom_anchor": 1,
                "background_layer": "m21_back", "actor_layer": "master", "motion_keypoints": MOTIONS}),
             **{f"{root}/{SKILL}/{path}": raw for path, raw in skills.items()}}
    task = checked((ROOT / "fixtures/task.md").read_bytes(), LOCK["brief"]["fixtures/task.md"], "task")
    if mode == "native":
        task = f"/{SKILL}\n\n".encode() + task
    else:
        task += b"\n" + b"\n".join(skills.values())
    files["task.md"] = task
    files["assets/stage.md"] = checked((ROOT / "fixtures/stage.md").read_bytes(), LOCK["brief"]["fixtures/stage.md"], "stage")
    return files


def input_lock(contents, mode):
    inventory = {name: digest(raw) for name, raw in contents.items()}
    return {"skill_mode": mode, "files": inventory, "sha256": digest(json_bytes(inventory))}


def prepare(repo, workspace, mode):
    check_tools(repo)
    contents = model_files(repo, mode)
    destination = jail(workspace, new=True)
    for name, raw in contents.items():
        put(destination / name, raw)
    lock = input_lock(contents, mode)
    put(destination / "input-lock.json", json_bytes(lock))
    return lock["sha256"]
