# Engine-only probes for Ren'Py 8.6.2. Keep these out of playtest-only builds.
init python:
    import json
    import os

    def m21_capture(key):
        directory = os.environ.get("MYGAL_EVIDENCE")
        if directory:
            os.makedirs(directory, exist_ok=True)
            renpy.screenshot(os.path.join(directory, key + ".png"))

    def m21_properties(displayable):
        placement = displayable.get_placement()
        x, y = placement[:2]
        props = {
            "x": getattr(x, "relative", x),
            "y": getattr(y, "relative", y),
            "alpha": 1.0,
            "zoom": 1.0,
            "xoffset": float(placement[4]),
            "yoffset": float(placement[5]),
        }
        while hasattr(displayable, "state"):
            props["alpha"] *= displayable.state.alpha
            props["zoom"] *= displayable.state.zoom
            displayable = displayable.child
        props["image"] = displayable.name[0]
        return props

    def m21_at(key, expected):
        stage = renpy.game.context().scene_lists
        actors = {}
        for row in stage.layers["master"]:
            if row.tag and row.tag.startswith("m21_actor_"):
                actors[row.tag.removeprefix("m21_actor_")] = m21_properties(row.displayable)
                actors[row.tag.removeprefix("m21_actor_")]["z"] = row.zorder
        background = stage.get_displayable_by_tag("m21_back", "m21_background")
        actual_background = m21_properties(background)["image"] if background is not None else None
        music = renpy.music.get_playing(channel="music")
        expected_actors, expected_background, expected_music = expected
        # Audio startup can be scheduled for the interaction's next frame.
        # Geometry and image identity are asserted immediately. Log live audio.
        same = actors.keys() == expected_actors.keys() and actual_background == expected_background
        for cid, pose in actors.items():
            if cid not in expected_actors:
                continue
            image, position, zorder = expected_actors[cid]
            same = (same and pose["image"] == image and pose["z"] == zorder
                    and pose["x"] is not None and abs(pose["x"] - position) < .002
                    and pose["y"] is not None and abs(pose["y"] - 1.) < .002
                    and abs(pose["alpha"] - 1.) < .002 and abs(pose["zoom"] - 1.) < .002
                    and abs(pose["xoffset"]) < .002 and abs(pose["yoffset"]) < .002)
        m21_capture(key)
        result = {"id": key, "actors": actors, "background": actual_background, "music": music,
                  "expected_music": expected_music, "pass": same}
        print("M21_STAGE " + json.dumps(result, ensure_ascii=False), flush=True)
        return same

    def m21_native_control():
        return os.environ.get("MYGAL_MOTION_CONTROL") == "1"

    def m21_measure(key, x, *, alpha=None, zoom=None, dx=None):
        stage = renpy.game.context().scene_lists
        actor = stage.get_displayable_by_tag("master", "m21_actor_chr_test_a")
        value = m21_properties(actor)
        print("M21_MOTION " + json.dumps({"id": key, **value}, ensure_ascii=False), flush=True)
        m21_capture(key)
        assert (x[0] <= value["x"] <= x[1] and value["y"] == 1.), (key, value)
        for property_, limit in (("alpha", alpha), ("zoom", zoom), ("xoffset", dx)):
            if limit is not None:
                assert limit[0] <= value[property_] <= limit[1], (key, property_, value)

    def m21_sound_control():
        paths = [renpy.music.get_playing(channel=channel) for channel in
                 ("m21_fx_sfx_test_rain", "m21_fx_sfx_test_tape")]
        print("M21_SOUND " + json.dumps(paths), flush=True)
        assert paths[0] and paths[1] and paths[0] != paths[1], paths
