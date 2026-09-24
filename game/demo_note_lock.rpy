define demo_note_keys = {
    "1": "audio/C5.mp3",
    "2": "audio/C#5.mp3",
    "3": "audio/D5.mp3",
    "4": "audio/D#5.mp3",
    "5": "audio/E5.mp3",
    "6": "audio/F5.mp3",
    "7": "audio/F#5.mp3",
    "8": "audio/G5.mp3",
    "9": "audio/G#5.mp3",
    "0": "audio/A5.mp3",
    "-": "audio/A#5.mp3",
    "=": "audio/B5.mp3",
}

define demo_note_sequence = ["1", "1", "8", "8", "0", "0", "8"]

define demo_note_travel = 4.0
define demo_note_gap = 1.8
define demo_note_window = 0.5
define demo_note_start_delay = 1.2
define demo_note_spawn_x = 2160
define demo_note_hit_x = 960

default demo_note_progress = 0
default demo_note_solved = False
default demo_note_miss = False
default demo_note_t0 = None
default demo_note_time_override = None


init python:
    import time

    def _note_peek():
        try:
            for e in pygame.event.copy_event_queue():
                if getattr(e, 'test', False) or e.type == pygame.KEYDOWN:
                    with open('/tmp/opencode/note_debug.txt', 'a') as _df:
                        _df.write('QUEUE type=%s key=%s uni=%r test=%s\n' % (e.type, getattr(e, 'key', None), getattr(e, 'unicode', None), getattr(e, 'test', False)))
        except Exception:
            pass

    config.periodic_callbacks.append(_note_peek)

    def demo_note_label(path):
        name = path.rsplit("/", 1)[-1]
        return name.rsplit(".", 1)[0]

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
        global demo_note_progress, demo_note_solved, demo_note_miss, demo_note_t0, demo_note_time_override
        demo_note_progress = 0
        demo_note_solved = len(demo_note_sequence) == 0
        demo_note_miss = False
        demo_note_t0 = None
        demo_note_time_override = None
        renpy.restart_interaction()

    def demo_note_fail():
        global demo_note_progress, demo_note_miss, demo_note_t0
        demo_note_progress = 0
        demo_note_miss = True
        demo_note_t0 = time.time()
        renpy.restart_interaction()

    def demo_note_press(k):
        global demo_note_progress, demo_note_solved, demo_note_miss
        try:
            with open('/tmp/opencode/note_debug.txt', 'a') as _df:
                _df.write('press %s t0=%s prog=%d solved=%s over=%s\n' % (k, demo_note_t0, demo_note_progress, demo_note_solved, demo_note_time_override))
        except Exception:
            pass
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
        if k == demo_note_sequence[i]:
            if demo_note_in_window(i):
                demo_note_progress += 1
                demo_note_miss = False
                if demo_note_progress >= len(demo_note_sequence):
                    demo_note_solved = True
                renpy.restart_interaction()
        else:
            demo_note_fail()

    def demo_note_tick():
        global demo_note_t0
        try:
            with open('/tmp/opencode/note_debug.txt', 'a') as _df:
                _df.write('tick t0=%s prog=%d solved=%s trans=%s pause=%s supp=%s\n' % (demo_note_t0, demo_note_progress, demo_note_solved, renpy.display.interface.ongoing_transition, renpy.display.interface.trans_pause, renpy.display.interface.suppress_underlay))
        except Exception:
            pass
        try:
            import renpy.test.testkey as _tk
            _od = _tk.queue_keysym
            def _qk(node, name):
                try:
                    with open('/tmp/opencode/note_debug.txt', 'a') as _df:
                        _df.write('QUEUE_KEYSYM %s\n' % name)
                except Exception:
                    pass
                return _od(node, name)
            _tk.queue_keysym = _qk
        except Exception:
            pass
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
    for k in demo_note_keys:
        key k action Function(demo_note_press, k)

    timer 0.03 repeat True action Function(demo_note_tick)

    text _("МУЗЫКАЛЬНЫЙ ЗАМОК"):
        xalign 0.5
        yalign 0.05
        size 54
        color "#ffd54a"
        outlines [(2, "#000000", 0, 0)]

    text _("Ноты плывут справа налево. Нажмите клавишу ноты, когда она пересекает золотую полосу. Неверная нота или промах по времени — мелодия начнётся заново."):
        xalign 0.5
        yalign 0.13
        size 27
        color "#ffffff"
        outlines [(2, "#000000", 0, 0)]

    hbox:
        xalign 0.5
        yalign 0.23
        spacing 16
        for i in range(len(demo_note_sequence)):
            if i < demo_note_progress:
                text "●":
                    size 40
                    color "#ffd54a"
                    outlines [(2, "#000000", 0, 0)]
            else:
                text "○":
                    size 40
                    color "#9e9e9e"
                    outlines [(2, "#000000", 0, 0)]

    if demo_note_solved:
        text _("Замок щёлкнул — дверь открыта!"):
            xalign 0.5
            yalign 0.33
            size 40
            color "#69f0ae"
            outlines [(2, "#000000", 0, 0)]
    elif demo_note_miss:
        text _("Промах! Мелодия начнётся заново."):
            xalign 0.5
            yalign 0.33
            size 32
            color "#ff8a80"
            outlines [(2, "#000000", 0, 0)]
    else:
        text _("Поймайте каждую ноту в золотой полосе."):
            xalign 0.5
            yalign 0.33
            size 32
            color "#ffffff"
            outlines [(2, "#000000", 0, 0)]

    if not demo_note_solved:
        $ _t = demo_note_now()
        $ _wpx = int(demo_note_window * demo_note_speed())
        add Solid("#ffd54a2e"):
            xpos (demo_note_hit_x - _wpx)
            ypos 420
            xsize (_wpx * 2)
            ysize 240
        add Solid("#ffd54a"):
            xpos (demo_note_hit_x - 3)
            ypos 420
            xsize 6
            ysize 240
        for i in range(demo_note_progress, len(demo_note_sequence)):
            $ _x = demo_note_x(i, _t)
            if _x <= demo_note_spawn_x and _x >= -120:
                $ _k = demo_note_sequence[i]
                $ _col = "#ffd54a" if demo_note_in_window(i) else "#ffffff"
                vbox:
                    xpos int(_x)
                    xanchor 0.5
                    ypos 470
                    spacing 4
                    text demo_note_label(demo_note_keys[_k]):
                        xalign 0.5
                        size 46
                        color _col
                        outlines [(2, "#000000", 0, 0)]
                    text _k:
                        xalign 0.5
                        size 26
                        color "#b0bec5"
                        outlines [(2, "#000000", 0, 0)]

    hbox:
        xalign 0.5
        yalign 0.86
        spacing 18
        for k, path in demo_note_keys.items():
            vbox:
                xsize 70
                spacing 8
                text k:
                    xalign 0.5
                    size 38
                    color "#ffffff"
                    outlines [(2, "#000000", 0, 0)]
                text demo_note_label(path):
                    xalign 0.5
                    size 22
                    color "#b0bec5"
                    outlines [(2, "#000000", 0, 0)]

    if demo_note_solved:
        textbutton _("Продолжить"):
            xalign 0.5
            yalign 0.95
            action Return()


label demo_note_lock:
    scene bg wide_panorama at pan_hold(600)
    with dissolve

    $ demo_note_reset()

    n "Дверь дальше по коридору заперта, а рядом с ней — панель с двенадцатью клавишами."
    n "Панель ожила: по светящейся дорожке справа поплыли ноты."
    n "Нажимайте клавишу ноты ровно в тот момент, когда она пересекает золотую полосу. Соберите всю мелодию без промахов."
    call screen demo_note_lock

    n "Последняя нота ещё дрожит в воздухе, а замок уже поддался."
    return
