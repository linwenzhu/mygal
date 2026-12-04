# Temporary W11 Ren'Py switch test project. Test-only; not part of the game.

init python:
    import os

    def w11_shot(name):
        directory = os.path.join(config.basedir, "screenshots")
        if not os.path.isdir(directory):
            os.makedirs(directory)
        renpy.pause(0.20, hard=True)
        ok = renpy.screenshot(os.path.join(directory, name + ".png"))
        if not ok:
            raise Exception("screenshot failed: " + name)

define e = Character("测试角色", who_color="#ffcc66", what_color="#ffffff")

image c natural = "images/w11_c_natural.png"
image c smile = "images/w11_c_smile.png"
image c laugh = "images/w11_c_laugh.png"
image c angry = "images/w11_c_angry.png"
image c sad = "images/w11_c_sad.png"
image c surprised = "images/w11_c_surprised.png"

image a natural = "images/w11_a_natural.png"
image a smile = "images/w11_a_smile.png"
image a laugh = "images/w11_a_laugh.png"
image a angry = "images/w11_a_angry.png"
image a sad = "images/w11_a_sad.png"
image a surprised = "images/w11_a_surprised.png"

image b natural = "images/b_natural.png"
image b smile = "images/b_smile.png"
image b laugh = "images/b_laugh.png"
image b angry = "images/b_angry.png"
image b sad = "images/b_sad.png"
image b surprised = "images/b_surprised.png"

transform w11_stand:
    xalign 0.5
    yalign 1.0
    zoom 0.85

label start:
    scene black
    $ renpy.pause(0.2, hard=True)

    # --- C route: fixed base + masked inpaint, same 500x760 canvas/alpha ---
    show c natural at w11_stand
    $ w11_shot("c_01_natural")
    show c smile at w11_stand
    $ w11_shot("c_02_smile")
    show c laugh at w11_stand
    $ w11_shot("c_03_laugh")
    show c angry at w11_stand
    $ w11_shot("c_04_angry")
    show c sad at w11_stand
    $ w11_shot("c_05_sad")
    show c surprised at w11_stand
    $ w11_shot("c_06_surprised")

    # Chinese dialogue layout on top of the fixed sprite
    $ renpy.say(e, "中文对白布局检查：六种表情在同一固定站位与同一尺寸下连续切换，观察是否有跳动、遮挡或文字换行异常。", interact=False)
    $ w11_shot("c_07_dialogue_zh")
    $ renpy.pause(0.15, hard=True)

    # rapid loop to check stability / no jumping
    $ renpy.pause(0.2, hard=True)
    show c natural at w11_stand
    $ w11_shot("c_08_loop_natural")
    show c surprised at w11_stand
    $ w11_shot("c_09_loop_surprised")

    # --- A route: same-seed txt2img full redraw, same canvas/alpha ---
    show a natural at w11_stand
    $ w11_shot("a_01_natural")
    show a smile at w11_stand
    $ w11_shot("a_02_smile")
    show a laugh at w11_stand
    $ w11_shot("a_03_laugh")
    show a angry at w11_stand
    $ w11_shot("a_04_angry")
    show a sad at w11_stand
    $ w11_shot("a_05_sad")
    show a surprised at w11_stand
    $ w11_shot("a_06_surprised")

    $ renpy.say(e, "A 组对照：同种子重绘，身体与服装也会变化。", interact=False)
    $ w11_shot("a_07_dialogue_zh")
    $ renpy.pause(0.15, hard=True)

    # --- B route: real native VNCCS Emotion Studio sprites, same 500x760 canvas ---
    show b natural at w11_stand
    $ w11_shot("b_01_natural")
    show b smile at w11_stand
    $ w11_shot("b_02_smile")
    show b laugh at w11_stand
    $ w11_shot("b_03_laugh")
    show b angry at w11_stand
    $ w11_shot("b_04_angry")
    show b sad at w11_stand
    $ w11_shot("b_05_sad")
    show b surprised at w11_stand
    $ w11_shot("b_06_surprised")

    $ renpy.say(e, "B 组原生 VNCCS：固定底图与站位下连续切换六种表情，检查是否跳动、遮挡及中文对白布局。", interact=False)
    $ w11_shot("b_07_dialogue_zh")
    $ renpy.pause(0.15, hard=True)

    $ renpy.pause(0.2, hard=True)
    show b natural at w11_stand
    $ w11_shot("b_08_loop_natural")
    show b surprised at w11_stand
    $ w11_shot("b_09_loop_surprised")

    $ renpy.pause(0.2, hard=True)
    $ renpy.quit()
