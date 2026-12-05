# Uses the generated production transforms and real internal art.
label m21_motion_lab:
    show m21_bg_test_room_day as m21_background onlayer m21_back
    show m21_spr_test_a_casual_neutral as m21_actor_chr_test_a at m21_enter_left(0.2) zorder 1
    $ renpy.pause(0.055, hard=True)
    $ m21_measure("entry-early", (0.2, 0.2), alpha=(0.0, 0.35), dx=(-100, -55))
    # Screenshot encoding can consume the remainder of a short animation.
    # Re-run the same entrance to get an independent middle sample.
    hide m21_actor_chr_test_a
    show m21_spr_test_a_casual_neutral as m21_actor_chr_test_a at m21_enter_left(0.2) zorder 1
    $ renpy.pause(0.20, hard=True)
    $ m21_measure("entry-middle", (0.2, 0.2), alpha=(0.25, 0.8), dx=(-75, -15))
    $ renpy.pause(0.32, hard=True)
    $ m21_measure("entry-end", (0.2, 0.2), alpha=(1.0, 1.0), zoom=(1.0, 1.0), dx=(0, 0))
    show m21_spr_test_a_casual_neutral as m21_actor_chr_test_a at m21_close_up(0.2) zorder 1
    $ renpy.pause(0.22, hard=True)
    $ m21_measure("zoom-middle", (0.2, 0.2), alpha=(1.0, 1.0), zoom=(1.06, 1.121), dx=(0, 0))
    $ renpy.pause(0.40, hard=True)
    $ m21_measure("zoom-end", (0.2, 0.2), zoom=(1.0, 1.0), dx=(0, 0))
    show m21_spr_test_a_casual_neutral as m21_actor_chr_test_a at m21_step_back(0.2) zorder 1
    $ renpy.pause(0.175, hard=True)
    $ m21_measure("step-middle", (0.2, 0.2), zoom=(0.879, 0.96), dx=(0, 0))
    $ renpy.pause(0.40, hard=True)
    $ m21_measure("step-end", (0.2, 0.2), zoom=(1.0, 1.0), dx=(0, 0))
    show m21_spr_test_a_casual_neutral as m21_actor_chr_test_a at m21_slow_zoom(0.2) zorder 1
    $ renpy.pause(1.5, hard=True)
    $ m21_measure("slow-middle", (0.2, 0.2), zoom=(1.02, 1.051), dx=(0, 0))
    $ renpy.pause(1.9, hard=True)
    $ m21_measure("slow-end", (0.2, 0.2), zoom=(1.0, 1.0), dx=(0, 0))
    show m21_spr_test_a_casual_neutral as m21_actor_chr_test_a at m21_slide(0.2, 0.5) zorder 1
    $ renpy.pause(0.20, hard=True)
    $ m21_measure("slide-middle", (0.23, 0.46), alpha=(1.0, 1.0), zoom=(1.0, 1.0), dx=(0, 0))
    $ renpy.pause(0.40, hard=True)
    $ m21_measure("slide-end", (0.5, 0.5), zoom=(1.0, 1.0), dx=(0, 0))
    show m21_spr_test_a_casual_neutral as m21_actor_chr_test_a at m21_fade_out(0.5) zorder 1
    $ renpy.pause(0.15, hard=True)
    $ m21_measure("exit-middle", (0.5, 0.5), alpha=(0.2, 0.8), zoom=(1.0, 1.0), dx=(0, 0))
    $ renpy.pause(0.24, hard=True)
    $ m21_measure("exit-end", (0.5, 0.5), alpha=(0.0, 0.0), zoom=(1.0, 1.0), dx=(0, 0))
    hide m21_actor_chr_test_a
    play m21_fx_sfx_test_tape SFX_TEST_TAPE
    play m21_fx_sfx_test_rain SFX_TEST_RAIN
    $ renpy.pause(0.08, hard=True)
    $ m21_sound_control()
    "动作控制样例已结束。"
    return

testsuite motion:
    before testcase:
        $ _test.timeout = 35.0

    testcase timeline:
        click id "start_game"
        advance until "动作控制样例已结束。"
        assert eval not renpy.showing("m21_actor_chr_test_a")
        advance until screen "main_menu"

testsuite auto_control:
    before testcase:
        $ _test.timeout = 20.0

    testcase advances:
        click id "start_game"
        advance until "控制样例，先观察入场。"
        $ preferences.afm_time = 0.15
        click id "quick_auto"
        assert eval preferences.afm_enable
        pause 1.2
        assert eval _last_say_what != "控制样例，先观察入场。"
        advance until screen "choice"
        click id "quick_auto"
        assert eval not preferences.afm_enable
        click id "route_option_0"
        advance until screen "main_menu"
