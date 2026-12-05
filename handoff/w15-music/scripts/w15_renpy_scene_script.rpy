# W15 BGM audition project (independent temporary Ren'Py project; not the game).
# Interactive menu for the author + automatic in-engine playback test (autotest.flag or W15_AUTOTEST=1).

init python:
    import json
    import os

    TRACKS = [
        ("W15_BGM_DAILY", "日常轻松 60s", "audio/W15_BGM_DAILY.opus"),
        ("W15_BGM_ROMANCE", "浪漫暧昧 60s", "audio/W15_BGM_ROMANCE.opus"),
        ("W15_BGM_SAD", "悲伤抒情 60s", "audio/W15_BGM_SAD.opus"),
        ("W15_BGM_TENSION", "紧张悬疑 60s", "audio/W15_BGM_TENSION.opus"),
        ("W15_BGM_CLIMAX", "情感高潮 90s（自然结束）", "audio/W15_BGM_CLIMAX.opus"),
        ("W15_BGM_TITLE", "主菜单主题 90s", "audio/W15_BGM_TITLE.opus"),
    ]
    OLD = ("S0_DAILY_45S", "旧 S0 日常 45s（对照）", "audio/old_s0_daily.opus")

    if not hasattr(store, "w15_idx"):
        store.w15_idx = 0
        store.w15_label = "未播放"
        store.w15_log = os.path.join(config.basedir, "logs", "audition_log.jsonl")

    def w15_makedirs():
        for d in ("logs", "screenshots"):
            os.makedirs(os.path.join(config.basedir, d), exist_ok=True)

    def w15_log(event, **kw):
        import time
        try:
            path = os.path.join(config.basedir, "logs", "audition_log.jsonl")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            row = {"t": time.strftime("%Y-%m-%dT%H:%M:%S"), "event": event,
                   "playing": renpy.music.get_playing(channel="music"),
                   "sound_playing": renpy.music.get_playing(channel="sound"),
                   "idx": store.w15_idx, "label": store.w15_label}
            row.update(kw)
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        except Exception:
            try:
                with open(os.path.join(config.basedir, "logs_error.txt"), "a", encoding="utf-8") as f2:
                    f2.write(event + "\n")
            except Exception:
                pass

    def w15_shot(name):
        w15_makedirs()
        path = os.path.join(config.basedir, "screenshots", name + ".png")
        ok = renpy.screenshot(path)
        if not ok:
            raise Exception("screenshot failed: " + name)

    def w15_play(i):
        tid, label, path = TRACKS[i]
        renpy.music.play(path, channel="music", loop=True, fadein=1.0, if_changed=False)
        store.w15_idx = i
        store.w15_label = label
        w15_log("play", track=tid, file=path)
        renpy.restart_interaction()

    def w15_play_old():
        renpy.music.play(OLD[2], channel="music", loop=True, fadein=1.0, if_changed=False)
        store.w15_label = OLD[1]
        w15_log("play_old", file=OLD[2])
        renpy.restart_interaction()

    def w15_pause():
        renpy.music.set_pause(True, channel="music")
        w15_log("pause")
        renpy.restart_interaction()

    def w15_resume():
        renpy.music.set_pause(False, channel="music")
        w15_log("resume")
        renpy.restart_interaction()

    def w15_stop():
        renpy.music.stop(channel="music", fadeout=1.0)
        store.w15_label = "已停止"
        w15_log("stop")
        renpy.restart_interaction()

    def w15_replay():
        if store.w15_idx is not None:
            w15_play(store.w15_idx)

    def w15_switch_fade():
        renpy.music.stop(channel="music", fadeout=1.0)
        renpy.pause(1.0, hard=True)
        nxt = (store.w15_idx + 1) % len(TRACKS)
        renpy.music.play(TRACKS[nxt][2], channel="music", loop=True, fadein=1.0, if_changed=False)
        store.w15_idx = nxt
        store.w15_label = TRACKS[nxt][1]
        w15_log("switch_fade", to=TRACKS[nxt][0])
        renpy.restart_interaction()

    def w15_sfx_rain():
        renpy.music.play("audio/rain_sfx.ogg", channel="sound", loop=True, fadein=0.5)
        w15_log("sfx_rain_on")
        renpy.restart_interaction()

    def w15_sfx_stop():
        renpy.music.stop(channel="sound", fadeout=0.5)
        w15_log("sfx_rain_off")
        renpy.restart_interaction()

screen w15_audition():
    tag menu
    add "images/bg_room_day.webp"
    frame:
        xalign 0.5
        yalign 0.5
        xsize 760
        padding (28, 24)
        vbox:
            spacing 10
            text "W15 · GAL 配乐试听（测试场景）" size 30 color "#ffcc66"
            text "当前：[store.w15_label]" size 22
            null height 6
            for i, (tid, label, path) in enumerate(TRACKS):
                textbutton "[label]" action Function(w15_play, i)
            textbutton "[OLD[1]]" action Function(w15_play_old)
            null height 6
            hbox:
                spacing 12
                textbutton "暂停" action Function(w15_pause)
                textbutton "继续" action Function(w15_resume)
                textbutton "停止" action Function(w15_stop)
                textbutton "重播" action Function(w15_replay)
                textbutton "淡出/淡入切歌" action Function(w15_switch_fade)
            hbox:
                spacing 12
                textbutton "雨声音效开" action Function(w15_sfx_rain)
                textbutton "雨声音效关" action Function(w15_sfx_stop)
            textbutton "退出" action Quit(confirm=False)

label main_menu:
    jump start

label start:
    $ w15_makedirs()
    if os.environ.get("W15_AUTOTEST_END") == "1" or os.path.exists(os.path.join(config.basedir, "endtest.flag")):
        jump w15_endtest
    if os.environ.get("W15_AUTOTEST") == "1" or os.path.exists(os.path.join(config.basedir, "autotest.flag")):
        jump w15_autoplay
    $ w15_play(0)
    $ w15_log("interactive_start")
    show screen w15_audition
    $ renpy.pause()

label w15_autoplay:
    $ w15_log("autotest_start")
    show screen w15_audition
    $ renpy.pause(0.5, hard=True)
    $ w15_play(0)
    $ renpy.pause(2.0, hard=True)
    $ w15_log("autotest_play", track="W15_BGM_DAILY")
    $ w15_shot("w15_aud_daily")
    $ w15_play(1)
    $ renpy.pause(2.0, hard=True)
    $ w15_log("autotest_play", track="W15_BGM_ROMANCE")
    $ w15_shot("w15_aud_romance")
    $ w15_play(2)
    $ renpy.pause(2.0, hard=True)
    $ w15_log("autotest_play", track="W15_BGM_SAD")
    $ w15_shot("w15_aud_sad")
    $ w15_play(3)
    $ renpy.pause(2.0, hard=True)
    $ w15_log("autotest_play", track="W15_BGM_TENSION")
    $ w15_shot("w15_aud_tension")
    $ w15_play(4)
    $ renpy.pause(2.0, hard=True)
    $ w15_log("autotest_play", track="W15_BGM_CLIMAX")
    $ w15_shot("w15_aud_climax")
    $ w15_play(5)
    $ renpy.pause(2.0, hard=True)
    $ w15_log("autotest_play", track="W15_BGM_TITLE")
    $ w15_shot("w15_aud_title")
    $ w15_pause()
    $ renpy.pause(1.0, hard=True)
    $ w15_log("autotest_paused")
    $ w15_resume()
    $ renpy.pause(1.0, hard=True)
    $ w15_log("autotest_resumed")
    $ w15_stop()
    $ renpy.pause(1.0, hard=True)
    $ w15_log("autotest_stopped")
    $ w15_play(0)
    $ renpy.pause(1.0, hard=True)
    $ w15_replay()
    $ renpy.pause(1.0, hard=True)
    $ w15_log("autotest_replayed")
    $ w15_switch_fade()
    $ renpy.pause(1.5, hard=True)
    $ w15_log("autotest_switched")
    $ w15_sfx_rain()
    $ renpy.pause(2.0, hard=True)
    $ w15_log("autotest_sfx_rain")
    $ w15_shot("w15_aud_sfx_rain")
    $ w15_sfx_stop()
    $ renpy.pause(0.5, hard=True)
    $ w15_stop()
    $ w15_log("autotest_end")
    show screen w15_audition
    $ renpy.pause(0.6, hard=True)
    $ w15_shot("w15_aud_menu")
    $ renpy.quit()


label w15_endtest:
    $ w15_makedirs()
    $ renpy.music.play("audio/W15_BGM_CLIMAX.opus", channel="music", loop=False, fadein=0.5)
    $ w15_log("endtest_play")
    $ renpy.pause(92.0, hard=True)
    $ w15_log("endtest_after_92s")
    $ w15_shot("w15_aud_climax_end")
    $ renpy.quit()
