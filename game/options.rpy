define config.name = "MyGal · 闭馆前"
define config.version = "0.1.0-s0"
define config.save_directory = "MyGal-S0-macos-core"
define config.has_sound = True
define config.has_music = True
define config.has_voice = False
define config.has_sync = False
define config.window = "show"
define config.history_length = 150
define config.enter_transition = dissolve
define config.exit_transition = dissolve
define config.after_load_transition = dissolve
define config.end_game_transition = dissolve
define config.default_music_volume = 0.65
define config.default_sfx_volume = 0.8
default preferences.text_cps = 0
default preferences.afm_time = 11

define build.name = "MyGal-S0"
define build.directory_name = "MyGal-S0"
define build.executable_name = "MyGal"
init python:
    build.classify("game/cache/**", None)
    build.classify("game/saves/**", None)
    build.classify("game/**.rpy", None)
    build.classify("game/**.rpyc", "all")
    build.classify("game/**", "all")
    build.classify("**", None)
    build.documentation("game/fonts/OFL-Noto-Sans-SC.txt")
