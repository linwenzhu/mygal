"""Generate per-path Ren'Py test cases from the frozen source and stage trace."""


from compiler import image_name, quote
from staging import SLOTS


def all_paths(compiler):
    def visit(label, route, steps):
        segment = compiler.segments[label]
        tail = segment["lines"][-1]
        if tail["type"] == "choice":
            for index, option in enumerate(tail["options"]):
                yield from visit(option["target"], [*route, f"{option['option_id']}:{option['target']}"],
                                 [*steps, (tail["line_id"], index)])
        elif "next" in segment:
            yield from visit(segment["next"], route, steps)
        else:
            yield route, dict(steps)
    yield from visit(compiler.source["start"], ["entry"], [])


def expectation(stage, compiler):
    actors = {
        cid.lower(): (image_name(actor["asset_id"]), SLOTS[actor["slot"]], actor["zorder"])
        for cid, actor in stage["characters"].items() if actor["visible"]
    }
    return (actors, image_name(stage["background"]),
            compiler.game_path(stage["music"]) if stage["music"] else None)


def replay_script(compilers, blind):
    rows = ["testsuite m21:", "    before testcase:", "        $ _test.timeout = 90.0", ""]
    baseline = compilers[0].source["scene_id"] == "SC001"
    for slot, compiler in enumerate(compilers, 1):
        paths = list(all_paths(compiler))
        for path_index, (route, choices) in enumerate(paths, 1):
            rows.append(f"    testcase v{slot}_path{path_index}:")
            rows.append('        click id "start_game"')
            if blind:
                rows.append(f'        click id "route_option_{slot - 1}"')
            steps = [row for row in compiler.trace if route[:len(row["route"])] == row["route"]
                     and row["event"]["type"] in {"dialogue", "narration", "choice"}]
            for step in steps:
                line_id = step["line_id"]
                line = compiler.lines[line_id]
                if line["type"] == "choice":
                    rows.append('        advance until screen "choice"')
                else:
                    rows.append(f'        advance until {quote(line["text"])}')
                stage = expectation(step["stage"], compiler)
                key = f"v{slot}-p{path_index}-{line_id}"
                rows.append(f"        assert eval m21_at({key!r}, {stage!r})")
                if line["type"] == "choice":
                    rows.append(f'        click id "route_option_{choices[line_id]}"')
                else:
                    # The next utterance may have the same speaker and image.
                    # Explicitly leave the current interaction.
                    rows.append("        click")
            rows.extend(['        advance until screen "main_menu"', ""])
        if baseline:
            rows.extend(sc001_controls(slot, blind, compiler))
    return "\n".join(rows) + "\n"


def sc001_controls(slot, blind, compiler):
    def start():
        return ['        click id "start_game"'] + (
            [f'        click id "route_option_{slot - 1}"'] if blind else []
        )

    checkpoint = compiler.lines["SC001_L015"]["text"]
    checkpoint_stage = next(row["stage"] for row in compiler.trace
                            if row["event"].get("line_id") == "SC001_L015")
    menu_stage = next(row["stage"] for row in compiler.trace if row["event"]["type"] == "choice")
    return_stage = next(row["stage"] for row in compiler.trace if row["event"].get("line_id") == "SC001_L029")
    return_line = compiler.lines["SC001_L029"]["text"]
    return [
        f"    testcase v{slot}_save:",
        *start(),
        f'        advance until {quote(checkpoint)}',
        f"        assert eval m21_at('v{slot}-before-save', {expectation(checkpoint_stage, compiler)!r})",
        '        click id "quick_save"',
        '        click id "file_save_1"',
        '        assert eval renpy.can_load("1-1")',
        '        keysym "K_ESCAPE" until not screen "save"',
        '        advance until screen "choice"',
        '        click id "route_option_0"',
        '        advance until screen "main_menu"',
        "",
        f"    testcase v{slot}_load:",
        '        assert eval renpy.can_load("1-1")',
        '        click id "main_load"',
        '        click id "file_load_1" until not screen "load"',
        '        advance until screen "choice"',
        f"        assert eval m21_at('v{slot}-loaded-menu', {expectation(menu_stage, compiler)!r})",
        '        click id "route_option_1"',
        f'        advance until {quote(return_line)}',
        f"        assert eval m21_at('v{slot}-loaded-return', {expectation(return_stage, compiler)!r})",
        '        advance until screen "main_menu"',
        "",
        f"    testcase v{slot}_preferences_rollback:",
        *start(),
        '        advance until screen "choice"',
        '        click id "quick_auto"',
        '        assert eval preferences.afm_enable',
        '        click id "quick_auto"',
        '        assert eval not preferences.afm_enable',
        '        $ preferences.skip_unseen = True',
        '        click id "quick_skip"',
        '        advance until screen "choice"',
        '        click id "route_option_0"',
        f'        advance until {quote(compiler.lines["SC001_L017"]["text"])}',
        '        click id "quick_rollback"',
        '        pause 0.3',
        '        assert screen "choice"',
        f"        assert eval m21_at('v{slot}-rollback-menu', {expectation(menu_stage, compiler)!r})",
        '        click id "route_option_1"',
        f'        advance until {quote(return_line)}',
        f"        assert eval m21_at('v{slot}-rollback-return', {expectation(return_stage, compiler)!r})",
        '        advance until screen "main_menu"',
        "",
    ]
