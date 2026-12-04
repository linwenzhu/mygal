init python:
    import os

    def m20_capture(filename):
        directory = os.environ.get("MYGAL_EVIDENCE")
        if directory:
            os.makedirs(directory, exist_ok=True)
            renpy.screenshot(os.path.join(directory, filename))

testsuite m20:
    before testcase:
        $ _test.timeout = 20.0

    testcase save_stay:
        assert screen "main_menu"
        click id "start_game"
        advance until "嗯。只听这么多。"
        click id "quick_save"
        click id "file_save_1"
        assert eval renpy.can_load("1-1")
        keysym "K_ESCAPE" until not screen "save"
        advance until screen "choice"
        click id "route_option_0"
        advance until "好，你来按。"
        advance until "她跨过门槛，回身扶住门。"
        advance until screen "main_menu"

    testcase load_return:
        assert screen "main_menu"
        assert eval renpy.can_load("1-1")
        click id "main_load"
        assert screen "load"
        click id "file_load_1" until not screen "load"
        advance until screen "choice"
        click id "route_option_1"
        advance until "先收好吧。今天不急着听。"
        advance until "她跨过门槛，回身扶住门。"
        advance until screen "main_menu"

    testcase rollback_skip:
        click id "start_game"
        advance until screen "choice"
        click id "route_option_0"
        advance until "好，你来按。"
        click id "quick_rollback"
        pause 0.3
        assert screen "choice"
        click id "route_option_1"
        advance until "先收好吧。今天不急着听。"
        advance until "她跨过门槛，回身扶住门。"
        advance until screen "main_menu"

    testcase preferences:
        click id "main_preferences"
        assert screen "preferences"
        keysym "K_ESCAPE" until not screen "preferences"
        click id "start_game"
        advance until screen "choice"
        click id "quick_auto"
        assert eval preferences.afm_enable
        click id "quick_auto"
        assert eval not preferences.afm_enable
        click id "quick_skip"
        advance until screen "choice"
        click id "route_option_0"
        advance until "她跨过门槛，回身扶住门。"
        advance until screen "main_menu"
