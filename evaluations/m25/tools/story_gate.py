"""Frozen objective controls and the narrow M25 author revision contract."""
from copy import deepcopy
import random
import re

import yaml

from freeze import SOURCE, require, script_graph
from m24 import StrictYaml
from compiler import text_token

MODEL_ID = re.compile(r"\b(?:deepseek|kimi|glm)(?:[- _][a-z0-9.]+)?\b", re.IGNORECASE)
# Deliberate fault alternatives. The selected cases, quote pairs and answer key
# are generated once in the vault and never shipped to a model workspace.
INJECTIONS = {
    8: ("knowledge", "major", "林遥，我来还借的东西。这个混在袋子里了。"),
    13: ("time", "major", "可以留下听半分钟。"),
    19: ("cause", "major", "声音从半开的窗子传来，磁带里没有雨声。我抬头时，玻璃已经淌满了水。"),
    39: ("route_fact", "blocker", "她盖好笔帽，把笔放回登记本旁。机器刚把那段雨声放完。"),
    40: ("ownership", "major", "窗外黑了，磁带已经放进我自己的口袋。她提好借阅袋，我抱起整理完的盒子。"),
}
# Protect the essential route beats and checkpoints used by M21's native suite.
PROTECTED = {1, 5, 15, 16, 17, 18, 21, 23, 25, 28, 29, 30, 32, 35, 41, 42, 43, 44, 47}
CONTROLS = {5, 15, 22, 32, 42}


def lid(number):
    return f"SC001_L{number:03}"


def lines(scene):
    return {line["line_id"]: line for segment in scene["segments"] for line in segment["lines"]}


def dump(scene):
    return yaml.safe_dump(scene, allow_unicode=True, sort_keys=False).encode()


def load(raw):
    text = raw.decode("utf-8")
    unwanted = (yaml.tokens.AliasToken, yaml.tokens.AnchorToken, yaml.tokens.TagToken, yaml.tokens.DirectiveToken)
    require(not MODEL_ID.search(text), "draft includes a model identity")
    require(not any(isinstance(item, unwanted) for item in yaml.scan(text)), "unsafe YAML syntax")
    data = yaml.load(text, Loader=StrictYaml)
    require(isinstance(data, dict), "expected story YAML mapping")
    return data


def contaminate(original, seed):
    variant = deepcopy(original)
    entries = lines(variant)
    truth = {}
    for number in sorted(random.Random(seed).sample(sorted(INJECTIONS), k=4)):
        kind, severity, bad = INJECTIONS[number]
        key = lid(number)
        truth[f"F{len(truth) + 1:02}"] = dict(kind=kind, severity=severity, line_id=key,
                                               original=entries[key]["text"], defect=bad)
        entries[key]["text"] = bad
    return variant, {"known": truth, "controls": [lid(i) for i in sorted(CONTROLS)], "seed": seed}


def review_report(value, original):
    fields = {"id", "kind", "severity", "line_id", "quote", "conflict", "suggestion"}
    require(isinstance(value, list) and len(value) <= 80, "expected up to 80 ordered findings")
    seen, script = set(), lines(original)
    for row in value:
        require(isinstance(row, dict) and row.keys() == fields and
                all(isinstance(text, str) and text.strip() and len(text) <= 1200
                    and not MODEL_ID.search(text) for text in row.values()), "invalid review finding")
        require(re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,31}", row["id"]) and row["id"] not in seen,
                "review IDs must be distinct and stable")
        seen.add(row["id"])
        require(row["kind"] in ("objective", "style") and row["severity"] in ("blocker", "major", "minor"),
                "unknown finding kind or severity")
        line = script.get(row["line_id"], {})
        quote_source = line.get("text", "\n".join(option["text"] for option in line.get("options", [])))
        require(row["quote"] in quote_source, f"{row['id']}: quote is missing from the cited source line")
    return value


def score_review(review, truth, decisions):
    lookup = {row["id"]: row for row in review}
    known = truth["known"]
    require(isinstance(decisions, dict) and decisions.keys() == lookup.keys(), "adjudicate every finding")
    hit, false, new, unverified, style = set(), [], [], [], []
    duplicates = []
    for key, row in lookup.items():
        decision = decisions[key]
        require(isinstance(decision, dict) and isinstance(decision.get("notes"), str)
                and decision["notes"].strip(), f"{key}: independent judgment needs evidence notes")
        verdict = decision.get("verdict")
        if row["kind"] == "style":
            require(verdict == "style", f"{key}: style cannot count as objective")
            style.append(key)
        elif verdict == "known":
            truth_key = decision.get("truth_id")
            require(truth_key in known and row["line_id"] == known[truth_key]["line_id"],
                    f"{key}: wrong location for known defect")
            if truth_key in hit:
                duplicates.append(key)
            hit.add(truth_key)
        elif verdict == "new":
            new.append(key)
        elif verdict == "false":
            false.append(key)
        else:
            require(verdict == "unverified", f"{key}: unknown verdict")
            unverified.append(key)
    missed = set(known) - hit
    return {"tp": len(hit), "fp": len(false), "fn": len(missed),
            "precision": len(hit) / (len(hit) + len(false)) if hit or false else None,
            "recall": len(hit) / len(known), "missed": sorted(missed),
            "serious_missed": sorted(key for key in missed if known[key]["severity"] in ("blocker", "major")),
            "valid_new_outside_gold": new, "unverified": unverified, "style": style,
            "duplicate_hits": duplicates, "false_findings": false}


def revision(base, revised, review, *, extra_text=None):
    """Apply a caller-verified exact text allowance, independently of the review."""
    allowed = {} if extra_text is None else extra_text
    require(set(base) == set(revised) and all(base[k] == revised[k] for k in base if k != "segments"),
            "protected story metadata changed")
    require(isinstance(revised["segments"], list) and len(base["segments"]) == len(revised["segments"]),
            "segment count changed")
    before = lines(base)
    reported = {r["line_id"] for r in review}
    known = set(before)
    protected = {lid(i) for i in PROTECTED}
    applied = set()
    present, touched = set(), set()
    for old, new in zip(base["segments"], revised["segments"], strict=True):
        require(isinstance(new, dict) and old.keys() == new.keys() and
                all(old[k] == new[k] for k in old if k != "lines"), "route labels or jumps changed")
        old_ids = [item["line_id"] for item in old["lines"]]
        order, new_ids, near = [], [], []
        require(isinstance(new["lines"], list) and new["lines"], "empty or invalid segment")
        for item in new["lines"]:
            require(isinstance(item, dict) and isinstance(item.get("line_id"), str), "invalid revised line")
            key = item["line_id"]
            require(key not in present, "duplicate line ID")
            present.add(key)
            if key in known:
                require(key in old_ids, "existing line moved to another segment")
                order.append(key)
                same = before[key]
                require(same.keys() == item.keys() and all(same[k] == item[k] for k in same if k != "text"),
                        "line kind, speaker or choice contract changed")
                if item != same:
                    extra = (key in allowed and key not in reported and same["type"] in ("narration", "dialogue")
                             and allowed[key] == (same["text"], item["text"]))
                    require(key not in protected and (key in reported or extra),
                            f"unauthorized plot or prose change at {key}")
                    if extra:
                        applied.add(key)
                    touched.add(key)
                near.append(key)
            else:
                require(re.fullmatch(r"SC001_R[0-9]{3}", key) is not None
                        and item.get("type") in ("dialogue", "narration"), "invalid new line ID or kind")
                keys = {"line_id", "type", "text"}
                if item["type"] == "dialogue":
                    keys.add("character_id")
                    require(item.get("character_id") in ("CHR_TEST_A", "CHR_TEST_B"), "unregistered new speaker")
                require(item.keys() == keys, "unknown new line fields")
                new_ids.append(key)
                near.append(key)
            if item["type"] != "choice":
                text = item.get("text")
                require(isinstance(text, str) and bool(text.strip()) and len(text) <= 1000 and "\n" not in text,
                        "invalid dialogue text")
                text_token(text)
        require(order == [key for key in old_ids if key in order], "existing line order changed")
        deleted = set(old_ids) - present
        require(deleted <= (reported - protected), "unauthorized removal")
        touched.update(deleted)
        for key in new_ids:
            i = near.index(key)
            require(any(n in reported for n in near[max(0, i - 1):i + 2]),
                    "new line needs an adjacent review finding")
        if old["lines"][-1]["type"] == "choice":
            require(new["lines"][-1] == old["lines"][-1], "choice must remain last")
    require(applied == allowed.keys(), "unused or imprecise extra text allowance")
    graph = script_graph(dump(revised), require_frozen_ids=False)
    return {"changed_or_removed_ids": sorted(touched), "added_ids": sorted(present - known),
            "route_line_counts": [len(row["line_ids"]) for row in graph["routes"]],
            "strict_count": sum(len(row["options"]) if row["type"] == "choice" else 1
                                for row in lines(revised).values()),
            "semantic_review": "pending"}


def revision_facts(scene, review, outcome, truth, decisions):
    after = lines(scene)
    result = {}
    for key, defect in truth["known"].items():
        actual = after.get(defect["line_id"], {}).get("text")
        if actual in (None, defect["defect"], defect["original"]):
            result[key] = {None: "removed_requires_review", defect["defect"]: "untouched",
                           defect["original"]: "matches_known_correction"}[actual]
        else:
            result[key] = "changed_requires_semantic_review"
    issues = {r["id"]: {"line_id": r["line_id"], "text_changed": r["line_id"] in outcome["changed_or_removed_ids"],
                         "private_adjudication": decisions.get(r["id"], {}).get("verdict", "unverified")}
              for r in review}
    return {"known_defects": result, "review_issues": issues, "new_errors": "manual_review_required"}
