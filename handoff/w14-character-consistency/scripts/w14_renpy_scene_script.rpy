# Temporary W14 Ren'Py single-scene display. Test-only; not part of the game.

init python:
    import os

    def w14_shot(name):
        directory = os.path.join(config.basedir, "screenshots")
        if not os.path.isdir(directory):
            os.makedirs(directory)
        renpy.pause(0.2, hard=True)
        ok = renpy.screenshot(os.path.join(directory, name + ".png"))
        if not ok:
            raise Exception("screenshot failed: " + name)

define e = Character("测试角色", who_color="#ffcc66", what_color="#ffffff")

image bg room = "images/bg_room_day.webp"
image w14 neutral = "images/W14_B_NEUTRAL_500x760.png"
image w14 smile = "images/W14_B_SMILE_500x760.png"
image w14 angry = "images/W14_B_ANGRY_500x760.png"
image w14 pose = "images/W14_B_POSE_HIP_500x760_aligned.png"

transform w14_stand:
    xalign 0.5
    yalign 1.0
    zoom 0.90

label start:
    scene bg room
    $ renpy.pause(0.3, hard=True)
    $ w14_shot("w14_00_bg")
    show w14 neutral at w14_stand
    $ w14_shot("w14_01_neutral")
    $ renpy.say(e, "同一套衣服、同一个站位，先看基准的中性立绘。", interact=False)
    $ w14_shot("w14_02_neutral_dialogue")
    $ renpy.pause(0.15, hard=True)

    show w14 smile at w14_stand
    $ w14_shot("w14_03_smile")
    $ renpy.say(e, "换成微笑，衣服和身体应该完全不动。", interact=False)
    $ w14_shot("w14_04_smile_dialogue")
    $ renpy.pause(0.15, hard=True)

    show w14 angry at w14_stand
    $ w14_shot("w14_05_angry")
    $ renpy.pause(0.15, hard=True)

    show w14 neutral at w14_stand
    $ w14_shot("w14_06_back_neutral")
    $ renpy.pause(0.15, hard=True)

    show w14 pose at w14_stand
    $ w14_shot("w14_07_pose")
    $ renpy.say(e, "换一个姿势，底部和水平站位保持对齐。", interact=False)
    $ w14_shot("w14_08_pose_dialogue")
    $ renpy.pause(0.15, hard=True)

    show w14 neutral at w14_stand
    $ w14_shot("w14_09_back_neutral")
    $ renpy.pause(0.2, hard=True)
    $ renpy.quit()
