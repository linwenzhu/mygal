init python:
    import os

    def s0_capture(filename):
        directory = os.environ.get("MYGAL_EVIDENCE")
        if directory:
            os.makedirs(directory, exist_ok=True)
            renpy.screenshot(os.path.join(directory, filename))

testsuite s0:
    before testcase:
        $ _test.timeout = 12.0

    testcase save_and_stay:
        assert screen "main_menu"
        click id "start_game"
        advance until "等一下。那盒是我的。"
        assert eval renpy.showing("lin neutral")
        assert eval renpy.showing("zhou uneasy")
        assert eval renpy.showing("room day")
        assert eval renpy.music.get_playing(channel="music") == BGM_TEST_DAILY
        advance until "嗯。只听这么多。"
        click id "quick_save"
        click id "file_save_1"
        assert eval renpy.can_load("1-1")
        pause 0.4
        $ s0_capture("04-save.png")
        keysym "K_ESCAPE" until not screen "save"
        advance until screen "choice"
        $ s0_capture("02-choice.png")
        click id "route_option_0"
        advance until "是雨啊。"
        assert eval s0_route == "stay"
        pause 0.35
        assert eval renpy.music.get_playing(channel="sound") == SFX_TEST_RAIN
        advance until "周宁。"
        assert eval renpy.showing("room night")
        advance until "好。下次见。"
        assert eval renpy.showing("zhou smile")
        advance until "她跨过门槛，回身扶住门。"
        assert eval s0_finished
        advance until screen "main_menu"

    testcase reload_and_return:
        assert screen "main_menu"
        $ s0_capture("01-title.png")
        assert eval renpy.can_load("1-1")
        click id "main_load"
        assert screen "load"
        pause 0.3
        click id "file_load_1" until not screen "load"
        advance until screen "choice"
        assert eval s0_route is None
        click id "route_option_1"
        advance until "先收好吧。今天不急着听。"
        assert eval s0_route == "return"
        advance until "磁带已经回到她手里"
        $ s0_capture("03-zh-dialogue.png")
        assert eval renpy.showing("room night")
        click id "quick_history"
        assert screen "history"
        pause 0.25
        keysym "K_ESCAPE" until not screen "history"
        advance until "她跨过门槛，回身扶住门。"
        assert eval s0_finished
        advance until screen "main_menu"

    testcase rollback_reselect:
        click id "start_game"
        advance until screen "choice"
        click id "route_option_0"
        advance until "是雨啊。"
        assert eval s0_route == "stay"
        click id "quick_rollback" until screen "choice"
        assert eval s0_route is None
        click id "route_option_1"
        advance until "先收好吧。今天不急着听。"
        assert eval s0_route == "return"
        assert eval renpy.showing("room day")
        assert eval renpy.music.get_playing(channel="sound") != SFX_TEST_RAIN
        advance until "她跨过门槛，回身扶住门。"
        assert eval s0_finished
        advance until screen "main_menu"

    testcase preferences_and_skip:
        click id "main_preferences"
        assert screen "preferences"
        keysym "K_ESCAPE" until not screen "preferences"
        click id "start_game"
        advance until "等一下。那盒是我的。"
        click id "quick_auto"
        assert eval preferences.afm_enable
        click id "quick_auto"
        assert eval not preferences.afm_enable
        click id "quick_skip"
        advance until screen "choice"
        assert eval s0_route is None
        click id "route_option_0"
        advance until "她跨过门槛，回身扶住门。"
        assert eval s0_finished
        advance until screen "main_menu"

    testcase atl_registry:
        run Jump("s0_test_atl")
        advance until "“引号里的‘中文’也清晰……”"
        assert eval renpy.showing("room day")
        advance until "演出注册表测试完成。"
        assert eval renpy.showing("room day")

label s0_test_atl:
    scene room day at slow_zoom
    show lin neutral at enter_left
    show zhou neutral at enter_right
    pause 0.5
    show lin neutral at slot_left, shake
    show zhou neutral at slot_right, bounce
    pause 0.45
    show lin smile at move_center
    show zhou smile at slot_right, fade_in
    pause 0.55
    show lin smile at slot_center, close_up
    show zhou smile at slot_right, fade_out
    pause 0.55
    show lin neutral at slot_center, step_back
    hide zhou
    pause 0.45
    "“引号里的‘中文’也清晰……”"
    "演出注册表测试完成。"
    return
