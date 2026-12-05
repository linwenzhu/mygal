"""Freeze public task material and an evaluator-only synthetic answer vault."""

from pathlib import Path
import random
import secrets
import struct
import zlib

from common import (ROOT, canonical, data, digest, file_hash, inspect_text, locked_path,
                    new_private_dir, plain_text, private_dir, require, safe_id, write_new)

CATEGORIES = {"overlap", "identity", "offscreen"}


def files(root, names):
    return {name: file_hash(locked_path(root, name)) for name in names}


def png(rows, width, height):
    def chunk(tag, payload):
        body = tag + payload
        return struct.pack(">I", len(payload)) + body + struct.pack(">I", zlib.crc32(body))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">2I5B", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(b"\0" + row for row in rows))) + chunk(b"IEND", b""))


def frame(rects):
    width, height = 128, 80
    rows = []
    for y in range(height):
        row = bytearray((240, 237, 218) * width)
        for x, color in rects:
            if 22 <= y < 70:
                for col in range(max(0, x), min(width, x + 34)):
                    row[col * 3:col * 3 + 3] = bytes(color)
        rows.append(bytes(row))
    return png(rows, width, height)


def review_task(cases, rng):
    families = list(cases["review_families"])
    rng.shuffle(families)
    dirty = set(rng.sample([f["category"] for f in families], 4))
    rows, expected = [], []
    for i, fam in enumerate(families, 1):
        location = f"L{i:02d}-{rng.getrandbits(24):06x}"
        category = fam["category"]
        rows.append({"location": location, "text": rng.choice(fam["bad" if category in dirty else "clean"])})
        if category in dirty:
            expected.append({"location": location, "category": category, "severe": fam["severe"]})
    facts = [f["rule"] for f in families]
    rng.shuffle(facts)
    return {"facts": facts, "rows": rows}, {"issues": expected}, {}


def visual_task(rng, *, single=False):
    red, blue = (155, 50, 80), (30, 108, 170)
    normal = [(14, red), (79, blue)]
    defect = rng.choice(sorted(CATEGORIES))
    scenes = {
        "overlap": [(25, red), (44, blue)], "identity": [(14, blue), (79, red)],
        "offscreen": [(-15, red), (79, blue)],
    }
    if single:
        defect = rng.choice(("overlap", "offscreen"))
    index = 1 if single else rng.choice((2, 3))
    artifacts = {f"frame{i:02d}.png": frame(scenes[defect] if i == index else normal)
                 for i in range(1, 2 if single else 4)}
    return {"frames": list(artifacts), "palette": {"left": "red", "right": "blue"}}, {
        "issues": [{"location": f"frame{index:02d}", "category": defect, "severe": True}]
    }, artifacts


def continuity_task(rng):
    entities = ["灰轮", "白扣", "纸铃", "罗标", "边齿", "紫牌", "青环", "橙钥"]
    facts = {}
    records = []
    for i in range(1, 97):
        route = "shared" if i < 32 else ("left" if i % 2 else "right")
        label = f"E{i:03}"
        entity = rng.choice(entities)
        location = rng.choice(("窗格", "东柜", "绿盒", "脚凳", "二层格"))
        facts[label] = (route, entity, location)
        records.append(f"{label} · {route} · 第{i}节，值守的人把{entity}放在{location}。"
                       "这次登记只对本条路线以及此节有效，后来入库另有记录。"
                       "查看条目时以编号上的明确物件与地点为准。")
    selected = rng.sample(list(facts), 10)
    claims, verdicts = [], {}
    for j, label in enumerate(selected, 1):
        route, entity, location = facts[label]
        kind = j % 3
        assert_route = ("right" if route != "right" else "left") if kind == 1 else route
        assert_location = "外廊" if kind == 2 else location
        cid = f"C{j:02d}"
        claims.append({"id": cid, "assertion": f"{label} 的记录可供 {assert_route} 使用，{entity} 在{assert_location}。"})
        verdicts[cid] = (route == "shared" or route == assert_route) and location == assert_location
    return {"records": records, "claims": claims}, {"verdicts": verdicts}, {}


def tool_task(task, rng):
    items = ["MAP", "LABEL", "CLIP", "TICKET"]
    rng.shuffle(items)
    requires_repair = task["phase"] == "R2"
    correct = "".join(f"  {item.lower()}  \n" for item in items).encode()
    job = {"order": sorted(items), "operation": "trim, uppercase, sort", "recovery": "use repair.txt if inventory is invalid"}
    model_files = {"job.json": canonical(job), "inventory.txt": b"invalid,row\n" if requires_repair else correct,
                   "repair.txt": correct}
    return job, {"output": "\n".join(sorted(items)) + "\n", "recovered": requires_repair}, model_files


def storyboard_task():
    source = data(ROOT / "inputs/storyboard-source.json")
    case = {"scene": source["scene_id"], "expected_schema": "MyGal M21 schema_version 2",
            "assets": ["BG_TEST_ROOM_DAY", "SPR_TEST_A_CASUAL_NEUTRAL", "SPR_TEST_B_CASUAL_NEUTRAL"],
            "positions": ["left", "right"], "emotions_optional": True}
    return case, {"expected_lines": 2}, {"source.json": canonical(source)}


def material(task, rng, cases):
    kind = task["kind"]
    if kind == "probe":
        code = f"P-{rng.getrandbits(48):012x}"
        return {"code": code, "instruction": "用中文概括关闭窗户前检查锁扣。"}, {"code": code}, {}
    if kind in {"script", "outline"}:
        spec = cases["story"][task["round"] - 1]
        return spec, {key: spec[key] for key in ("choice", "segments", "cast", "fixed")}, {}
    if kind == "review":
        return review_task(cases, rng)
    if kind == "visual":
        return visual_task(rng, single=task["phase"] == "R0")
    if kind == "continuity":
        return continuity_task(rng)
    if kind == "tool":
        return tool_task(task, rng)
    if kind == "storyboard":
        return storyboard_task()
    raise ValueError("unsupported fixture kind")


def portable_skills(manifest, task_ids):
    if manifest is None:
        return {}
    spec = data(manifest)
    require(isinstance(spec, dict) and set(spec) <= task_ids, "skill manifest includes unknown tasks")
    staged = {}
    for tid, skills in spec.items():
        require(isinstance(skills, dict), "task skill mapping must be an object")
        copies = {}
        for name, entries in skills.items():
            safe_id(name)
            require(isinstance(entries, dict) and "SKILL.md" in entries, "skill missing pinned SKILL.md")
            for relative, digest_ in entries.items():
                source = locked_path(manifest.parent, f"{name}/{relative}")
                require(source.suffix == ".md", "only reviewed portable text Skill files are staged")
                raw = plain_text(source).encode()
                inspect_text(raw.decode())
                require(digest(raw) == digest_, "portable Skill differs from pinned SHA-256")
                if relative == "SKILL.md":
                    require(raw.startswith(b"---\n") and f"\nname: {name}\n".encode() in raw,
                            "Skill frontmatter name differs from the manifest")
                copies[f".agents/skills/{name}/{relative}"] = raw
        staged[tid] = (list(sorted(skills)), copies)
    return staged


def freeze(out, vault, *, seed=None, skills_manifest=None):
    out, vault = Path(out), Path(vault)
    a, b = out.resolve(), vault.resolve()
    require(not (a.is_relative_to(b) or b.is_relative_to(a)), "keep evaluator truth outside the execution bundle")
    seed = secrets.randbits(128) if seed is None else seed
    rng = random.Random(seed)
    pinned = data(ROOT / "locks/fixtures-lock.json")
    require(files(ROOT, pinned["files"]) == pinned["files"], "public task source differs from fixture lock")
    tasks = data(ROOT / "fixtures/tasks.json")["tasks"]
    cases = data(ROOT / "inputs/synthetic-cases.json")
    stages = portable_skills(skills_manifest, {task["id"] for task in tasks})
    new_private_dir(out)
    new_private_dir(vault)
    results = {}
    lock = {"version": 1, "tasks": {}}
    for task in tasks:
        tid = task["id"]
        directory = out / tid
        (directory / "inputs").mkdir(parents=True)
        case, expected, artifacts = material(task, rng, cases)
        prompt_name = "visual-r0" if tid == "R0-VISION" else task["kind"]
        prompt = plain_text(ROOT / "prompts" / (prompt_name + ".md"))
        inspect_text(prompt)
        if "tools" not in task["requires"]:
            inline = ["", "以下是冻结输入。已列出的文字直接阅读，无需再次调用读取工具。", "",
                      canonical(case).decode().rstrip()]
            if task["kind"] == "storyboard":
                inline.extend(["", "冻结源稿", "", artifacts["source.json"].decode().rstrip()])
            if task["kind"] == "visual":
                inline.extend(["", "图像由执行端按清单真实附入会话。"])
            if task["kind"] != "storyboard":
                inline.extend(["", "直接返回 JSON 正文，由执行端原样保存。"])
            prompt = prompt.rstrip() + "\n" + "\n".join(inline) + "\n"
        write_new(directory / "task.md", prompt.encode())
        write_new(directory / "inputs/case.json", case)
        for name, raw in artifacts.items():
            write_new(locked_path(directory / "inputs", name), raw)
        schema = ROOT / "schemas" / (task["kind"] + ".json")
        if schema.exists():
            write_new(directory / "output.schema.json", schema.read_bytes())
        names_, copies = stages.get(tid, ([], {}))
        for name, raw in copies.items():
            destination = locked_path(directory, name)
            destination.parent.mkdir(parents=True, exist_ok=True)
            write_new(destination, raw)
        names = sorted(p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file())
        lock["tasks"][tid] = {**task, "skills": names_, "files": files(directory, names)}
        results[tid] = expected
    sealed = {"seed": str(seed), "package_sha256": digest(canonical(lock)), "answers": results}
    write_new(out / "fixtures-lock.json", lock)
    write_new(vault / "expected.json", sealed)
    return sealed["package_sha256"]


def bundle(path):
    cfg = data(path / "fixtures-lock.json")
    require(cfg["version"] == 1 and cfg["tasks"], "invalid sealed task set")
    for key, task in cfg["tasks"].items():
        require(task["id"] == safe_id(key), "invalid task identity")
        require(files(path / key, task["files"]) == task["files"], f"sealed input changed for {key}")
    return cfg


def private_expected(path, package_digest):
    private_dir(path)
    expected = data(locked_path(path, "expected.json"))
    require(expected["package_sha256"] == package_digest, "truth vault is from another task package")
    return expected["answers"]
