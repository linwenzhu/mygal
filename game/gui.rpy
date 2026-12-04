init -2 python:
    gui.init(1920, 1080)
    config.check_conflicting_properties = True

define gui.text_font = "fonts/MyGalSans-Regular.ttf"
define gui.name_text_font = gui.text_font
define gui.interface_text_font = gui.text_font

style default:
    font gui.text_font
    size 34
    color "#f7eddb"
    language "unicode"

style s0_button:
    xminimum 260
    xpadding 24
    ypadding 13
    background Solid("#14262be8")
    hover_background Solid("#496b64")
    selected_background Solid("#496b64")

style s0_button_text:
    color "#f7eddb"
    hover_color "#ffffff"
    size 29

style bar:
    xsize 530
    ysize 10
    left_bar Solid("#bfa273")
    right_bar Solid("#526364")
    thumb Solid("#e4c891")
