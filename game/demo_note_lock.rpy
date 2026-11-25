define demo_note_keys = {
    "q": "audio/C5.mp3",
    "2": "audio/C#5.mp3",
    "w": "audio/D5.mp3",
    "3": "audio/D#5.mp3",
    "e": "audio/E5.mp3",
    "r": "audio/F5.mp3",
    "5": "audio/F#5.mp3",
    "t": "audio/G5.mp3",
    "6": "audio/G#5.mp3",
    "y": "audio/A5.mp3",
    "7": "audio/A#5.mp3",
    "u": "audio/B5.mp3",
}

define demo_note_scan = {
    "q": 20,
    "2": 31,
    "w": 26,
    "3": 32,
    "e": 8,
    "r": 21,
    "5": 34,
    "t": 23,
    "6": 35,
    "y": 28,
    "7": 36,
    "u": 24,
}

define demo_note_travel = 4.0
define demo_note_gap = 0.5
define demo_note_window = 0.5
define demo_note_start_delay = 1.2
define demo_note_spawn_x = 2160
define demo_note_hit_x = 960

define demo_note_line_ypos = 294
define demo_note_line_ysize = 297
define demo_note_flash_dur = 0.35

define demo_piano_ypos = 800
define demo_piano_white_keys = [
    (139, "q"), (419, "w"), (693, "e"), (951, "r"),
    (1227, "t"), (1510, "y"), (1780, "u"),
]
define demo_piano_black_keys = [
    (273, "2"), (564, "3"), (1081, "5"), (1373, "6"), (1648, "7"),
]

default demo_note_progress = 0
default demo_note_solved = False
default demo_note_miss = False
default demo_note_t0 = None
default demo_note_time_override = None
default demo_note_flash = None


init python:
    import time
    import pygame

    class demo_note_key(renpy.Displayable):

        def __init__(self, key, scancode, action):
            super(demo_note_key, self).__init__()
            self.key = key
            self.scancode = scancode
            self.action = action

        def event(self, ev, x, y, st):
            if ev.type != pygame.KEYDOWN or ev.repeat:
                return None
            if getattr(ev, "test", False):
                matched = (ev.key == getattr(pygame, "K_" + self.key, None)) or (ev.unicode == self.key)
            else:
                matched = (ev.scancode == self.scancode)
            if matched:
                self.action()
                raise renpy.IgnoreEvent()
            return None

        def render(self, width, height, st, at):
            return renpy.Render(0, 0)

    def demo_note_file_ok(path):
        try:
            f = renpy.file(path)
            try:
                return len(f.read(1)) > 0
            finally:
                f.close()
        except Exception:
            return False

    def demo_note_play(path):
        if demo_note_file_ok(path):
            renpy.sound.play(path)

    def demo_note_now():
        if demo_note_time_override is not None:
            return demo_note_time_override
        if demo_note_t0 is None:
            return 0.0
        return time.time() - demo_note_t0

    def demo_note_hit_time(i):
        return demo_note_start_delay + demo_note_travel + i * demo_note_gap

    def demo_note_speed():
        return (demo_note_spawn_x - demo_note_hit_x) / float(demo_note_travel)

    def demo_note_x(i, t):
        frac = (demo_note_hit_time(i) - t) / float(demo_note_travel)
        return demo_note_hit_x + (demo_note_spawn_x - demo_note_hit_x) * frac

    def demo_note_in_window(i):
        return abs(demo_note_now() - demo_note_hit_time(i)) <= demo_note_window

    def demo_note_done(count):
        return demo_note_progress >= count

    def demo_note_reset():
        global demo_note_progress, demo_note_solved, demo_note_miss, demo_note_t0, demo_note_time_override, demo_note_flash
        demo_note_progress = 0
        demo_note_solved = len(demo_note_sequence) == 0
        demo_note_miss = False
        demo_note_t0 = None
        demo_note_time_override = None
        demo_note_flash = None
        renpy.restart_interaction()

    def demo_note_fail():
        global demo_note_progress, demo_note_miss, demo_note_t0, demo_note_flash
        demo_note_progress = 0
        demo_note_miss = True
        demo_note_flash = None
        demo_note_t0 = time.time()
        renpy.restart_interaction()

    def demo_note_press(k):
        global demo_note_progress, demo_note_solved, demo_note_miss, demo_note_flash
        path = demo_note_keys.get(k)
        if path:
            demo_note_play(path)
        if demo_note_solved:
            return
        if demo_note_t0 is None and demo_note_time_override is None:
            return
        i = demo_note_progress
        if i >= len(demo_note_sequence):
            return
        if k == demo_note_sequence[i] and demo_note_in_window(i):
            demo_note_flash = dict(demo_note_meta[i])
            demo_note_flash["t0"] = demo_note_now()
            demo_note_progress += 1
            demo_note_miss = False
            if demo_note_progress >= len(demo_note_sequence):
                demo_note_solved = True
            renpy.restart_interaction()
        else:
            demo_note_fail()

    def demo_note_tick():
        global demo_note_t0
        if demo_note_solved:
            return
        if demo_note_time_override is None and demo_note_t0 is None:
            demo_note_t0 = time.time()
            renpy.restart_interaction()
            return
        i = demo_note_progress
        if i >= len(demo_note_sequence):
            return
        if demo_note_now() > demo_note_hit_time(i) + demo_note_window:
            demo_note_fail()
            return


screen demo_note_lock():
    for _k in demo_note_scan:
        add demo_note_key(_k, demo_note_scan[_k], Function(demo_note_press, _k))

    timer 0.03 repeat True action Function(demo_note_tick)

    add "images/piano/staff_bg.png"

    add Solid("#ffd54a"):
        xpos (demo_note_hit_x - 3)
        ypos demo_note_line_ypos
        xsize 6
        ysize demo_note_line_ysize

    text _("МУЗЫКАЛЬНЫЙ ЗАМОК"):
        xalign 0.5
        yalign 0.03
        size 54
        color "#ffd54a"
        outlines [(2, "#000000", 0, 0)]

    vbox:
        xpos 640
        xanchor 0.5
        yalign 0.085
        spacing 6
        text _("Нажимайте клавишу пианино, когда головка ноты пересекает золотую линию."):
            xalign 0.5
            size 24
            color "#222222"
        text _("Диез — чёрная клавиша. Промах или неверная нота — мелодия начнётся заново."):
            xalign 0.5
            size 24
            color "#222222"

    if not demo_note_solved:
        $ _t = demo_note_now()
        for i in range(demo_note_progress, len(demo_note_sequence)):
            $ _x = demo_note_x(i, _t)
            if _x <= demo_note_spawn_x and _x >= -400:
                $ _m = demo_note_meta[i]
                add _m["img"]:
                    xpos int(_x - _m["hx"])
                    ypos _m["ypos"]

    if demo_note_flash is not None:
        $ _ft = demo_note_now() - demo_note_flash["t0"]
        if _ft >= 0.0 and _ft < demo_note_flash_dur:
            $ _m = demo_note_flash
            $ _f = _ft / demo_note_flash_dur
            add _m["img"]:
                xpos demo_note_hit_x
                xanchor _m["ax"]
                ypos _m["hy"]
                yanchor _m["ay"]
                zoom (1.0 + 0.8 * _f)
                alpha (1.0 - _f)

    if demo_note_solved:
        text _("Замок щёлкнул — мелодия сыграна, дверь открыта!"):
            xalign 0.5
            yalign 0.66
            size 36
            color "#1b8a3d"
    elif demo_note_miss:
        text _("Промах! Мелодия начнётся заново."):
            xalign 0.5
            yalign 0.66
            size 30
            color "#c62828"
    else:
        text _("Поймайте каждую ноту в золотой линии."):
            xalign 0.5
            yalign 0.66
            size 30
            color "#222222"

    hbox:
        xalign 0.5
        yalign 0.71
        spacing 12
        for i in range(len(demo_note_sequence)):
            if i < demo_note_progress:
                text "●":
                    size 32
                    color "#ffd54a"
                    outlines [(2, "#000000", 0, 0)]
            else:
                text "○":
                    size 32
                    color "#9e9e9e"
                    outlines [(2, "#000000", 0, 0)]

    add "images/piano/piano_wide.png":
        xpos 0
        ypos demo_piano_ypos

    if demo_note_solved:
        textbutton _("Продолжить"):
            xalign 0.5
            yalign 0.92
            action Return()
    else:
        for _cx, _k in demo_piano_white_keys:
            text _k:
                xpos _cx
                ypos 1030
                xanchor 0.5
                yanchor 0.5
                size 34
                color "#1a1a1a"
        for _cx, _k in demo_piano_black_keys:
            text _k:
                xpos _cx
                ypos 858
                xanchor 0.5
                yanchor 0.5
                size 28
                color "#ffffff"


label demo_note_lock:
    scene bg wide_panorama at pan_hold(600)
    with dissolve

    $ demo_note_reset()

    n "Дверь дальше по коридору заперта, а рядом с ней — старое пианино."
    n "Едва вы касаетесь клавиш, над ними оживает нотный стан, и по нему плывут ноты."
    n "Нажимайте клавишу пианино, когда головка ноты пересекает золотую линию. Диез — чёрная клавиша. Соберите всю мелодию без промахов."

    $ quick_menu = False
    hide screen group_panel

    call screen demo_note_lock

    $ quick_menu = True
    show screen group_panel

    n "Последняя нота ещё дрожит в воздухе, а замок уже поддался."
    return
