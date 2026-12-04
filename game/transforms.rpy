transform slot_left:
    xalign 0.20
    yalign 1.0

transform slot_right:
    xalign 0.80
    yalign 1.0

transform slot_center:
    xalign 0.50
    yalign 1.0

transform enter_left:
    xalign 0.20
    yalign 1.0
    xoffset -100
    alpha 0.0
    easeout 0.42 xoffset 0 alpha 1.0

transform enter_right:
    xalign 0.80
    yalign 1.0
    xoffset 100
    alpha 0.0
    easeout 0.42 xoffset 0 alpha 1.0

transform fade_in:
    alpha 0.0
    linear 0.32 alpha 1.0

transform fade_out:
    alpha 1.0
    on hide:
        linear 0.32 alpha 0.0

transform shake:
    xoffset 0
    linear 0.06 xoffset -8
    linear 0.06 xoffset 8
    linear 0.08 xoffset 0

transform bounce:
    yoffset 0
    easeout 0.13 yoffset -16
    easein 0.19 yoffset 0

transform move_center:
    yalign 1.0
    ease 0.5 xalign 0.50

transform close_up:
    yalign 1.0
    ease 0.52 zoom 1.12

transform step_back:
    yalign 1.0
    ease 0.42 zoom 0.88

transform slow_zoom:
    xalign 0.5
    yalign 0.5
    zoom 1.0
    linear 3.2 zoom 1.05
