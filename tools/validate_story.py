"""Check source scripts, unique IDs and the reachable route graph."""

from .project_data import cli, demand, index, read_registry, read_yaml

STATUSES = {"draft", "reviewing", "revision_required", "approved"}


def has_cycle(edges):
    visiting = set()
    finished = set()

    def visit(label):
        if label in visiting:
            return True
        if label in finished:
            return False
        visiting.add(label)
        if any(visit(target) for target in edges[label]):
            return True
        visiting.discard(label)
        finished.add(label)
        return False

    return any(visit(label) for label in edges)


def load_stories(root):
    characters = read_registry(root)
    paths = list((root / "story/fixtures/scripts").glob("*.yaml"))
    paths += list((root / "story/approved").rglob("*.yaml"))
    scenes = {}
    seen_ids = set()
    labels = set()
    for path in sorted(paths):
        story = read_yaml(path)
        scene_id = story.get("scene_id")
        demand(isinstance(scene_id, str) and scene_id == path.stem and scene_id not in scenes,
               f"{path}: invalid or duplicate scene ID")
        status = story.get("status")
        demand(isinstance(status, str) and status in STATUSES, f"{scene_id}: invalid story status")
        fixture = path.is_relative_to(root / "story/fixtures")
        if fixture:
            demand(story.get("use") == "internal_test" and status != "approved",
                   f"{scene_id}: fixture must be a non-approved internal test")
        else:
            demand(status == "approved" and isinstance(story.get("approved_by"), str)
                   and story["approved_by"].strip(), f"{scene_id}: author approval missing")
        demand(isinstance(story.get("route_id"), str) and story["route_id"], f"{scene_id}: missing route_id")
        segments = index(story.get("segments"), "label", scene_id)
        demand(bool(segments), f"{scene_id}: no segments")
        demand(not labels.intersection(segments), f"{scene_id}: duplicate segment label")
        labels.update(segments)
        edges = {}
        for label, segment in segments.items():
            lines = index(segment.get("lines"), "line_id", label)
            demand(bool(lines), f"{label}: empty segment")
            targets = []
            if "next" in segment:
                targets = [segment["next"]]
            for pos, (line_id, line) in enumerate(lines.items()):
                demand(line_id.startswith(scene_id + "_") and line_id not in seen_ids,
                       f"{label}: duplicate or invalid line ID {line_id}")
                seen_ids.add(line_id)
                kind = line.get("type")
                if kind == "choice":
                    demand(pos == len(lines) - 1 and not targets, f"{line_id}: choice must end the segment")
                    opts = index(line.get("options"), "option_id", line_id)
                    demand(len(opts) >= 2, f"{line_id}: expected at least 2 options")
                    for option_id, option in opts.items():
                        demand(option_id.startswith(line_id + "_") and option_id not in seen_ids,
                               f"{line_id}: duplicate or invalid option ID {option_id}")
                        seen_ids.add(option_id)
                        check_text(option, option_id)
                        targets.append(option.get("target"))
                else:
                    demand(kind in ("dialogue", "narration"), f"{line_id}: unknown line type")
                    check_text(line, line_id)
                    if kind == "dialogue":
                        speaker = line.get("character_id")
                        demand(isinstance(speaker, str) and speaker in characters, f"{line_id}: unknown character")
                        demand(fixture or not characters[speaker].get("test_only"),
                               f"{line_id}: official scene references a test character")
            for target in targets:
                demand(isinstance(target, str) and target in segments, f"{label}: invalid jump {target!r}")
            edges[label] = targets
        start = story.get("start")
        demand(isinstance(start, str) and start in segments, f"{scene_id}: invalid entry")
        reached = {start}
        frontier = [start]
        while frontier:
            new_nodes = set(edges[frontier.pop()]) - reached
            reached.update(new_nodes)
            frontier.extend(new_nodes)
        demand(reached == set(segments), f"{scene_id}: unreachable branches: {sorted(set(segments)-reached)}")
        can_end = {label for label, targets in edges.items() if not targets}
        while True:
            previous = len(can_end)
            can_end.update(label for label, targets in edges.items() if can_end.intersection(targets))
            if len(can_end) == previous:
                break
        demand(can_end == set(segments), f"{scene_id}: branch cannot reach ending")
        demand(not has_cycle(edges), f"{scene_id}: control-flow cycle detected")
        scenes[scene_id] = (path, story)
    demand(bool(scenes), "no script files found")
    return scenes


def check_text(item, identifier):
    value = item.get("text")
    demand(isinstance(value, str) and value == value.strip() and bool(value) and "\n" not in value,
           f"{identifier}: invalid text")


if __name__ == "__main__":
    cli(lambda root: len(load_stories(root)), "Story scenes")
