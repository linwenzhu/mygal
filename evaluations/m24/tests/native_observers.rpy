# M24 test copy only. No visual overlay and no author-facing tool output.
screen m24_clock(probe, delay):
    timer delay action Function(m24_sample, probe)

init 20 python:
    import json
    import os
    import sys

    m24_base_at = m21_at

    def m24_state():
        scene = renpy.game.context().scene_lists
        actors = {}
        for row in scene.layers["master"]:
            if row.tag and row.tag.startswith("m21_actor_"):
                actors[row.tag] = m21_properties(row.displayable)
        bg = scene.get_displayable_by_tag("m21_back", "m21_background")
        sound = {channel: renpy.music.get_playing(channel=channel) for channel in
                 ("music", "m21_fx_sfx_test_tape", "m21_fx_sfx_test_rain")}
        return dict(actors=actors, bg=m21_properties(bg)["image"] if bg is not None else None,
                    sound=sound)

    def m24_sample(probe):
        sequence = next((arg for arg in sys.argv if arg.startswith("m21.v1_")), "test")
        frame = sequence.replace(".", "-") + "-" + probe
        m21_capture(frame)
        transition_active = renpy.get_ongoing_transition() is not None
        print("M24_MID " + json.dumps(dict(id=probe, frame=frame, transition_active=transition_active,
                                            **m24_state())), flush=True)

    def m21_at(key, expected):
        passed = m24_base_at(key, expected)
        print("M24_STATE " + json.dumps(dict(id=key, **m24_state())), flush=True)
        return passed
