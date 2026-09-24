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

default demo_note_progress = 0
default demo_note_solved = False
default demo_note_miss = False


init python:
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

    def demo_note_reset():
        global demo_note_progress, demo_note_solved, demo_note_miss
        demo_note_progress = 0
        demo_note_solved = len(demo_note_sequence) == 0
        demo_note_miss = False
        renpy.restart_interaction()

    def demo_note_done(count):
        return demo_note_progress >= count

    def demo_note_press(k):
        global demo_note_progress, demo_note_solved, demo_note_miss
        path = demo_note_keys.get(k)
        if path:
            demo_note_play(path)
        if demo_note_solved:
            renpy.restart_interaction()
            return
        if demo_note_progress < len(demo_note_sequence) and k == demo_note_sequence[demo_note_progress]:
            demo_note_progress += 1
            demo_note_miss = False
            if demo_note_progress >= len(demo_note_sequence):
                demo_note_solved = True
        else:
            demo_note_progress = 0
            demo_note_miss = True
        renpy.restart_interaction()


screen demo_note_lock():
    for k in demo_note_keys:
        key k action Function(demo_note_press, k)

    text _("МУЗЫКАЛЬНЫЙ ЗАМОК"):
        xalign 0.5
        yalign 0.06
        size 54
        color "#ffd54a"
        outlines [(2, "#000000", 0, 0)]

    text _("Клавиши 1–0, «-» и «=» играют ноты. Повторите верную мелодию — и дверь откроется."):
        xalign 0.5
        yalign 0.14
        size 30
        color "#ffffff"
        outlines [(2, "#000000", 0, 0)]

    hbox:
        xalign 0.5
        yalign 0.40
        spacing 16
        for i in range(len(demo_note_sequence)):
            if i < demo_note_progress:
                text "●":
                    size 44
                    color "#ffd54a"
                    outlines [(2, "#000000", 0, 0)]
            else:
                text "○":
                    size 44
                    color "#9e9e9e"
                    outlines [(2, "#000000", 0, 0)]

    if demo_note_solved:
        text _("Замок щёлкнул — дверь открыта!"):
            xalign 0.5
            yalign 0.54
            size 40
            color "#69f0ae"
            outlines [(2, "#000000", 0, 0)]
    elif demo_note_miss:
        text _("Не та нота — мелодия сброшена, начните заново."):
            xalign 0.5
            yalign 0.54
            size 34
            color "#ff8a80"
            outlines [(2, "#000000", 0, 0)]
    else:
        text _("Подбирайте ноты: каждая верная нота зажигает огонёк."):
            xalign 0.5
            yalign 0.54
            size 34
            color "#ffffff"
            outlines [(2, "#000000", 0, 0)]

    hbox:
        xalign 0.5
        yalign 0.80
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
    n "Каждая клавиша издаёт свою ноту. Похоже, дверь откроет только правильная мелодия."
    call screen demo_note_lock

    n "Последняя нота ещё дрожит в воздухе, а замок уже поддался."
    return
