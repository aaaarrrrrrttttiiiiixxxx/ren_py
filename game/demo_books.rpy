define BOOKS = {
    'sapiens': {
        'title': 'Sapiens: A Brief History of Humankind',
        'author': 'Юваль Ной Харари',
        'year': 2011,
        'pages': 517,
        'genre': 'Нон-фикшн',
        'genre_rank': 1,
        'people': 99,
    },
    'musketeers': {
        'title': 'The Three Musketeers',
        'author': 'Александр Дюма',
        'year': 1844,
        'pages': 1161,
        'genre': 'Историко-приключенческий роман',
        'genre_rank': 2,
        'people': 3,
    },
    'legend': {
        'title': 'I Am Legend',
        'author': 'Ричард Мэтисон',
        'year': 1954,
        'pages': 160,
        'genre': 'Научная фантастика',
        'genre_rank': 4,
        'people': 1,
    },
    'pigs': {
        'title': 'Five Little Pigs',
        'author': 'Агата Кристи',
        'year': 1942,
        'pages': 384,
        'genre': 'Детектив',
        'genre_rank': 3,
        'people': 5,
    },
    'alive': {
        'title': 'No One Gets Out Alive',
        'author': 'Адам Нэвилл',
        'year': 2014,
        'pages': 672,
        'genre': 'Мистика, ужасы',
        'genre_rank': 5,
        'people': 0,
    },
}

define BOOK_KEYS = ['sapiens', 'musketeers', 'legend', 'pigs', 'alive']

define BOOKSHELF_KEYS = {
    '1': 30, '2': 31, '3': 32, '4': 33, '5': 34,
    'q': 20, 'w': 26, 'e': 8, 'r': 21, 't': 23, 'x': 27,
}

define BOOKCASE_XPOS = 1302
define BOOKCASE_YPOS = 2
define BOOKCASE_ZOOM = 0.78
define BOOKSHELF_SLOT_X0 = 1333
define BOOKSHELF_SLOT_W = 57
define BOOKSHELF_TOP_Y = 61
define BOOKSHELF_BOTTOM_Y = 242
define SHELF_BOOK_ZOOM = 0.42
define FLOOR_BOOK_ZOOM = 0.75
define BOOKSHELF_FLOOR_PAD = 28
define BOOKSHELF_FLOOR = {
    'sapiens': (190, 895),
    'musketeers': (415, 950),
    'legend': (635, 880),
    'pigs': (860, 935),
    'alive': (1080, 900),
}
define BOOKSHELF_SHADOW_OFFSET = {'sapiens': 43, 'musketeers': 60, 'legend': 36, 'pigs': 37, 'alive': 67}

default bookshelf_slots = [None, None, None, None, None]
default bookshelf_selected = None
default bookshelf_done = False
default bookshelf_bonus = None


init python:
    import pygame

    BOOK_RULES = [
        {'stat': 'organization', 'label': 'по алфавиту', 'order': sorted(BOOK_KEYS, key=lambda k: BOOKS[k]['title'].lower())},
        {'stat': 'intellect', 'label': 'по году выхода', 'order': sorted(BOOK_KEYS, key=lambda k: BOOKS[k]['year'])},
        {'stat': 'strength', 'label': 'по количеству страниц', 'order': sorted(BOOK_KEYS, key=lambda k: BOOKS[k]['pages'])},
        {'stat': 'mysticism', 'label': 'по жанру', 'order': sorted(BOOK_KEYS, key=lambda k: BOOKS[k]['genre_rank'])},
        {'stat': 'empathy', 'label': 'по количеству людей в названии', 'order': sorted(BOOK_KEYS, key=lambda k: BOOKS[k]['people'])},
    ]
    BOOK_RULE_BY_STAT = {r['stat']: r for r in BOOK_RULES}

    class bookshelf_key(renpy.Displayable):

        def __init__(self, key, scancode, action):
            super(bookshelf_key, self).__init__()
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

    def bookshelf_key_press(k):
        if k in ('1', '2', '3', '4', '5'):
            bookshelf_select(BOOK_KEYS[int(k) - 1])
        elif k in ('q', 'w', 'e', 'r', 't'):
            bookshelf_place('qwert'.index(k))
        elif k == 'x':
            bookshelf_deselect()

    def bookshelf_reset():
        global bookshelf_slots, bookshelf_selected, bookshelf_done, bookshelf_bonus
        bookshelf_slots = [None, None, None, None, None]
        bookshelf_selected = None
        bookshelf_done = False
        bookshelf_bonus = None
        renpy.restart_interaction()

    def bookshelf_select(bid):
        global bookshelf_selected
        if bookshelf_done or bid is None or bid in bookshelf_slots:
            return
        bookshelf_selected = None if bookshelf_selected == bid else bid
        renpy.restart_interaction()

    def bookshelf_deselect():
        global bookshelf_selected
        if bookshelf_selected is None:
            return
        bookshelf_selected = None
        renpy.restart_interaction()

    def bookshelf_slot_click(i):
        if bookshelf_done:
            return
        if bookshelf_selected is not None:
            bookshelf_place(i)
        else:
            bookshelf_take_back(i)

    def bookshelf_place(i):
        global bookshelf_slots, bookshelf_selected
        if bookshelf_done or bookshelf_selected is None or not 0 <= i < 5:
            return
        bookshelf_slots[i] = bookshelf_selected
        bookshelf_selected = None
        if all(b is not None for b in bookshelf_slots):
            bookshelf_finish()
        renpy.restart_interaction()

    def bookshelf_take_back(i):
        global bookshelf_slots
        if bookshelf_done or not 0 <= i < 5 or bookshelf_slots[i] is None:
            return
        bookshelf_slots[i] = None
        renpy.restart_interaction()

    def bookshelf_evaluate():
        global bookshelf_bonus
        bookshelf_bonus = None
        for rule in BOOK_RULES:
            if bookshelf_slots == rule['order']:
                bookshelf_bonus = rule['stat']
                return

    def bookshelf_finish():
        global bookshelf_done
        if bookshelf_done:
            return
        bookshelf_evaluate()
        bookshelf_done = True
        if bookshelf_bonus:
            stat_add('leon', bookshelf_bonus, 1)

    def bookshelf_sel_is(i):
        return bookshelf_selected == BOOK_KEYS[i]

    def bookshelf_slot_is(i, j):
        return bookshelf_slots[i] == BOOK_KEYS[j]

    def bookshelf_on_floor(i):
        return BOOK_KEYS[i] not in bookshelf_slots

    def bookshelf_selfcheck():
        global bookshelf_slots, bookshelf_selected, bookshelf_done, bookshelf_bonus
        ok = sorted(BOOK_KEYS) == sorted(BOOKS.keys())
        ok = ok and len(BOOK_RULES) == 5
        stats = set()
        for rule in BOOK_RULES:
            ok = ok and sorted(rule['order']) == sorted(BOOK_KEYS)
            ok = ok and rule['stat'] in STAT_ORDER
            stats.add(rule['stat'])
        ok = ok and len(stats) == 5
        for k in BOOK_KEYS:
            for suffix in ('', '_floor', '_glow', '_cover'):
                ok = ok and renpy.loadable('images/minigame/book_%s%s.png' % (k, suffix))
        ok = ok and renpy.loadable('images/minigame/bookcase.png')
        ok = ok and renpy.loadable('images/minigame/book_shadow.png')
        ok = ok and renpy.loadable('images/bg/locations/library_minigame.png')
        ok = ok and renpy.has_label('demo_books')
        saved_slots = list(bookshelf_slots)
        saved_selected = bookshelf_selected
        saved_done = bookshelf_done
        saved_bonus = bookshelf_bonus
        org_before = stat_get('leon', 'organization')
        for rule in BOOK_RULES:
            bookshelf_reset()
            bookshelf_slots[:] = list(rule['order'])
            bookshelf_evaluate()
            ok = ok and bookshelf_bonus == rule['stat']
        bookshelf_reset()
        bookshelf_slots[:] = [BOOK_KEYS[i] for i in (4, 0, 1, 2, 3)]
        bookshelf_evaluate()
        ok = ok and bookshelf_bonus is None
        bookshelf_reset()
        bookshelf_slots[:] = list(BOOK_RULES[0]['order'])
        bookshelf_selected = BOOK_KEYS[0]
        bookshelf_finish()
        ok = ok and bookshelf_done and bookshelf_bonus == 'organization'
        ok = ok and stat_get('leon', 'organization') == org_before + 1
        bookshelf_finish()
        ok = ok and stat_get('leon', 'organization') == org_before + 1
        bookshelf_reset()
        bookshelf_slots[:] = saved_slots
        bookshelf_selected = saved_selected
        bookshelf_done = saved_done
        bookshelf_bonus = saved_bonus
        char_stats['leon']['organization'] = org_before
        return ok


init 10 python:
    BOOK_SHADOW_ZOOM = {}
    for _bk in BOOK_KEYS:
        _bw = renpy.image_size('images/minigame/book_%s_floor.png' % _bk)[0]
        BOOK_SHADOW_ZOOM[_bk] = _bw * FLOOR_BOOK_ZOOM * 0.9 / 260.0
    del _bk
    del _bw


style book_desc_frame:
    background Frame("#1a1a2ee8", 18, 18, 18, 18)
    padding (26, 22, 26, 22)

style book_desc_title:
    color "#ffd977"
    size 28
    bold True
    xmaximum 480

style book_desc_line:
    color "#e8e8f2"
    size 24

style book_desc_hint:
    color "#a8a8f0"
    size 22

style book_done_frame:
    background Frame("#1a1a2ef2", 18, 18, 18, 18)
    padding (46, 38, 46, 38)

style book_done_title:
    color "#ffd977"
    size 38
    bold True
    xalign 0.5

style book_done_line:
    color "#e8e8f2"
    size 27
    xalign 0.5

style book_done_stat:
    color "#7fe08a"
    size 32
    bold True

style book_done_button:
    background Frame("#ffd97726", 12, 12, 12, 12)
    hover_background Frame("#ffd97759", 12, 12, 12, 12)
    padding (42, 12, 42, 12)

style book_done_button_text:
    color "#ffd977"
    hover_color "#ffffff"
    size 30


screen bookshelf_game():
    modal True
    zorder 60

    for _k in BOOKSHELF_KEYS:
        add bookshelf_key(_k, BOOKSHELF_KEYS[_k], Function(bookshelf_key_press, _k))

    add "images/minigame/bookcase.png":
        xpos BOOKCASE_XPOS
        ypos BOOKCASE_YPOS
        zoom BOOKCASE_ZOOM

    for i in range(5):
        add Solid("#ffd97788"):
            xpos int(BOOKSHELF_SLOT_X0 + (i + 0.5) * BOOKSHELF_SLOT_W - 1)
            ypos BOOKSHELF_BOTTOM_Y - 16
            xsize 3
            ysize 16

    for i in range(5):
        $ _bid = bookshelf_slots[i]
        if _bid:
            add "images/minigame/book_%s.png" % _bid:
                xanchor 0.5
                xpos int(BOOKSHELF_SLOT_X0 + (i + 0.5) * BOOKSHELF_SLOT_W)
                ypos BOOKSHELF_BOTTOM_Y
                yanchor 1.0
                zoom SHELF_BOOK_ZOOM
        button:
            xpos int(BOOKSHELF_SLOT_X0 + i * BOOKSHELF_SLOT_W)
            ypos BOOKSHELF_TOP_Y
            xsize BOOKSHELF_SLOT_W
            ysize BOOKSHELF_BOTTOM_Y - BOOKSHELF_TOP_Y
            background None
            hover_background Frame("#ffd54a2e", 8, 8, 8, 8)
            if _bid or bookshelf_selected:
                action Function(bookshelf_slot_click, i)
            else:
                action None

    for _bid in BOOK_KEYS:
        if _bid not in bookshelf_slots:
            $ _fx, _fy = BOOKSHELF_FLOOR[_bid]
            $ _sel = (bookshelf_selected == _bid)
            add Transform("images/minigame/book_shadow.png", xzoom=BOOK_SHADOW_ZOOM[_bid], yzoom=BOOK_SHADOW_ZOOM[_bid]):
                xanchor 0.5
                xpos int(_fx + BOOKSHELF_SHADOW_OFFSET[_bid] * FLOOR_BOOK_ZOOM)
                ypos _fy + BOOKSHELF_FLOOR_PAD - 20
                yanchor 0.5
            imagebutton:
                idle Transform(("images/minigame/book_%s_glow.png" % _bid) if _sel else ("images/minigame/book_%s_floor.png" % _bid), zoom=FLOOR_BOOK_ZOOM)
                hover Transform("images/minigame/book_%s_glow.png" % _bid, zoom=FLOOR_BOOK_ZOOM)
                xpos _fx
                xanchor 0.5
                ypos _fy + BOOKSHELF_FLOOR_PAD
                yanchor 1.0
                action Function(bookshelf_select, _bid)

    if not bookshelf_done:
        text _("РАССТАВЬТЕ КНИГИ"):
            xalign 0.5
            yalign 0.015
            size 44
            color "#ffd977"
            outlines [(2, "#000000cc", 0, 0)]

        text _("Клик по книге — описание,\nклик по полке — поставить на место"):
            xalign 0.5
            yalign 0.062
            size 22
            color "#f0e6c8"
            outlines [(2, "#000000b8", 0, 0)]
            text_align 0.5

        $ _placed = sum(1 for b in bookshelf_slots if b)
        text _("На полке: %d / 5") % _placed:
            xalign 0.5
            yalign 0.135
            size 26
            color "#ffffff"
            outlines [(2, "#000000b8", 0, 0)]

    if not bookshelf_done:
        if bookshelf_selected:
            frame:
                style "book_desc_frame"
                pos (56, 44)
                hbox:
                    spacing 24
                    add Transform("images/minigame/book_%s_cover.png" % bookshelf_selected, zoom=0.55):
                        yalign 0.5
                    vbox:
                        spacing 8
                        yalign 0.5
                        text BOOKS[bookshelf_selected]['title'] style "book_desc_title"
                        text BOOKS[bookshelf_selected]['author'] style "book_desc_line"
                        text _("Год: %d") % BOOKS[bookshelf_selected]['year'] style "book_desc_line"
                        text _("Страниц: %d") % BOOKS[bookshelf_selected]['pages'] style "book_desc_line"
                        text _("Жанр: %s") % BOOKS[bookshelf_selected]['genre'] style "book_desc_line"
                        null height 4
                        text _("Теперь выберите место на полке.") style "book_desc_hint"
        else:
            frame:
                style "book_desc_frame"
                pos (56, 44)
                text _("Выберите книгу на полу.") style "book_desc_hint"

    if bookshelf_done:
        add Solid("#000000a8")
        frame:
            style "book_done_frame"
            align (0.5, 0.5)
            vbox:
                spacing 14
                text _("Все книги на полке!") style "book_done_title"
                if bookshelf_bonus:
                    text _("Книги выстроены %s.") % BOOK_RULE_BY_STAT[bookshelf_bonus]['label'] style "book_done_line"
                    hbox:
                        xalign 0.5
                        spacing 12
                        add Transform(STAT_ICONS[bookshelf_bonus], xzoom=0.1, yzoom=0.1) yalign 0.5
                        text _("+1 %s") % STAT_LABELS[bookshelf_bonus] style "book_done_stat" yalign 0.5
                else:
                    text _("Книги стоят без особого порядка.") style "book_done_line"
                null height 6
                textbutton _("Продолжить"):
                    style "book_done_button"
                    xalign 0.5
                    action Return()


label demo_books:
    scene bg library_minigame with dissolve

    $ bookshelf_reset()

    n "Вечерний свет льётся сквозь высокие окна старой библиотеки."
    n "На полу брошены пять книг — их так никто и не вернул на место."
    n "Кликните по книге, чтобы рассмотреть её, а затем по свободному месту на верхней полке шкафа."

    $ quick_menu = False
    hide screen group_panel

    call screen bookshelf_game

    $ quick_menu = True
    show screen group_panel

    if bookshelf_bonus:
        n "Книги встали в безупречную последовательность — даже строгий библиотекарь кивнул бы с одобрением."
    else:
        n "Книги хотя бы больше не валяются под ногами. Хоть какой-то порядок."

    return
