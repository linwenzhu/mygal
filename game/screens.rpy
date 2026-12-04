screen say(who, what):
    style_prefix "s0"
    window:
        id "window"
        xalign 0.5
        yalign 0.974
        xsize 1600
        yminimum 224
        xpadding 86
        top_padding 28
        bottom_padding 62
        background Solid("#13232aef")
        vbox:
            spacing 9
            if who is not None:
                text who id "who" size 31 color "#e5ba79"
            else:
                null height 31
            text what id "what" size 38 xmaximum 1420

screen choice(items):
    style_prefix "s0"
    vbox:
        xalign 0.5
        yalign 0.46
        spacing 16
        for n, item in enumerate(items):
            textbutton item.caption:
                id ("route_option_%d" % n)
                action item.action
                xsize 680
                text_xalign 0.5

screen main_menu():
    tag menu
    style_prefix "s0"
    add "room night"
    add Solid("#0d19257a")
    frame:
        background Solid("#11262bea")
        xpos 112
        yalign 0.48
        xsize 562
        padding (58, 48)
        vbox:
            spacing 26
            text "闭馆前" size 88 color "#f7eddb"
            text "MyGal　/　S0 测试场景" size 24 color "#b8c6bb"
            null height 10
            textbutton "开始游戏" id "start_game" action Start()
            textbutton "读取存档" id "main_load" action ShowMenu("load")
            textbutton "设置" id "main_preferences" action ShowMenu("preferences")
            textbutton "退出" action Quit(confirm=False)

default quick_menu = True
screen quick_menu():
    zorder 100
    if quick_menu and not main_menu:
        hbox:
            style_prefix "quick"
            xalign 0.5
            yalign 0.96
            spacing 32
            textbutton "回滚" id "quick_rollback" action Rollback()
            textbutton "历史" id "quick_history" action ShowMenu("history")
            textbutton "快进" id "quick_skip" action Skip()
            textbutton "自动" id "quick_auto" action Preference("auto-forward", "toggle")
            textbutton "保存" id "quick_save" action ShowMenu("save")
            textbutton "读取" id "quick_load" action ShowMenu("load")
            textbutton "设置" id "quick_preferences" action ShowMenu("preferences")

style quick_button is default
style quick_button_text:
    size 23
    idle_color "#dacaac"
    hover_color "#ffffff"
    selected_color "#f0c987"
    insensitive_color "#7a8684"

init python:
    if "quick_menu" not in config.overlay_screens:
        config.overlay_screens.append("quick_menu")

screen menu_panel(title):
    key "game_menu" action Return()
    style_prefix "s0"
    add "room night"
    add Solid("#0d1925d8")
    frame:
        background Solid("#14262be8")
        xalign 0.5
        yalign 0.5
        xsize 1600
        ysize 870
        padding (65, 52)
        vbox:
            spacing 24
            hbox:
                spacing 28
                text title size 56 color "#e5ba79"
                textbutton "返回" id "menu_return" action Return()
                if not main_menu:
                    textbutton "标题画面" id "return_title" action MainMenu(confirm=False)
            transclude

screen save():
    tag menu
    use save_slots("保存", True)

screen load():
    tag menu
    use save_slots("读取", False)

screen save_slots(title, saving):
    style_prefix "s0"
    use menu_panel(title):
        grid 2 3:
            xspacing 30
            yspacing 12
            for slot in range(1, 7):
                button:
                    id ("file_save_%d" if saving else "file_load_%d") % slot
                    xysize (690, 145)
                    background Solid("#253d40")
                    hover_background Solid("#496b64")
                    padding (22, 12)
                    action (FileSave(slot) if saving else FileLoad(slot))
                    hbox:
                        spacing 20
                        if FileLoadable(slot):
                            add FileScreenshot(slot) xysize (208, 117)
                        vbox:
                            yalign 0.5
                            text ("存档 %d" % slot) size 29
                            text FileTime(slot, empty="空白", format="%Y-%m-%d %H:%M:%S") size 24
        hbox:
            spacing 20
            textbutton "上一页" action FilePagePrevious()
            textbutton "第 1 页" action FilePage(1)
            textbutton "下一页" action FilePageNext()

screen preferences():
    tag menu
    style_prefix "s0"
    use menu_panel("设置"):
        hbox:
            spacing 36
            textbutton "窗口" action Preference("display", "window")
            textbutton "全屏" action Preference("display", "fullscreen")
            textbutton "仅快进已读" action Preference("skip", "seen")
        grid 2 4:
            xspacing 68
            yspacing 30
            text "音乐音量"
            bar value Preference("music volume") id "music_volume"
            text "音效音量"
            bar value Preference("sound volume") id "sound_volume"
            text "文字速度"
            bar value Preference("text speed") id "text_speed"
            text "自动播放速度"
            bar value Preference("auto-forward time") id "auto_speed"

screen history():
    tag menu
    use menu_panel("对白历史"):
        viewport:
            id "history_view"
            yinitial 1.0
            ysize 635
            mousewheel True
            draggable True
            vbox:
                spacing 18
                for entry in _history_list:
                    if entry.who:
                        text entry.who size 24 color "#e5ba79"
                    text entry.what size 30 xmaximum 1340 substitute False

screen confirm(message, yes_action, no_action):
    modal True
    zorder 200
    style_prefix "s0"
    add Solid("#101d24bb")
    frame:
        xalign 0.5
        yalign 0.5
        padding (38, 34)
        background Solid("#14262b")
        vbox:
            spacing 20
            text message
            hbox:
                spacing 18
                textbutton "确认" action yes_action
                textbutton "取消" action no_action
    key "game_menu" action no_action

init 5 python:
    layout.DELETE_SAVE = "要删除此存档吗？"
    layout.OVERWRITE_SAVE = "要覆盖此存档吗？"
    layout.LOADING = "读取存档会丢失未保存的进度。要继续吗？"
    layout.QUIT = "要退出游戏吗？"
    layout.MAIN_MENU = "返回标题画面会丢失未保存的进度。要继续吗？"
