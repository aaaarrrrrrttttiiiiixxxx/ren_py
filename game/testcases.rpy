## Happy-path smoke tests for Storeroom Evil.
## Run with:  renpy <project> test <suite::testcase>
## e.g.       renpy . test smoke::start_to_menu


testsuite global:
    before testsuite:
        if not screen "main_menu":
            run MainMenu(confirm=False)

    teardown:
        exit


testsuite smoke:

    setup:
        $ _test.timeout = 90.0
        $ _cb = renpy.test.testexecution.add_reached_label
        $ if _cb not in renpy.config.label_callbacks: renpy.config.label_callbacks.append(_cb)

    testcase start_to_menu:
        description "Start → book minigame → note lock → panorama demos → first menu → document reader"
        click "Начать" raw until screen "say"
        advance until screen "bookshelf_game"
        move pos (BOOKSHELF_FLOOR["pigs"][0], BOOKSHELF_FLOOR["pigs"][1] - 40) until eval bookshelf_hover_is(3)
        assert eval bookshelf_hover_is(3)
        move pos (960, 600) until eval bookshelf_hover_none()
        click pos (BOOKSHELF_FLOOR["pigs"][0], BOOKSHELF_FLOOR["pigs"][1] - 40) until eval bookshelf_slot_is(0, 3)
        keysym "K_3" until eval bookshelf_slot_is(1, 2)
        move pos (BOOKSHELF_SLOT_X0 + BOOKSHELF_SLOT_W // 2, (BOOKSHELF_TOP_Y + BOOKSHELF_BOTTOM_Y) // 2) until eval bookshelf_hover_is(3)
        assert eval bookshelf_hover_is(3)
        click pos (BOOKSHELF_SLOT_X0 + BOOKSHELF_SLOT_W // 2, (BOOKSHELF_TOP_Y + BOOKSHELF_BOTTOM_Y) // 2) until eval bookshelf_slot_is(1, 3)
        click pos (BOOKSHELF_SLOT_X0 + BOOKSHELF_SLOT_W // 2, (BOOKSHELF_TOP_Y + BOOKSHELF_BOTTOM_Y) // 2) until eval bookshelf_slot_is(0, 3)
        keysym "K_5" until eval bookshelf_slot_is(2, 4)
        keysym "K_1" until eval bookshelf_slot_is(3, 0)
        keysym "K_2" until eval bookshelf_slot_is(4, 1)
        $ _ok = bookshelf_done and bookshelf_bonus == "organization"
        assert eval _ok
        $ _ok = stat_get("leon", "organization") == 2
        assert eval _ok
        click "Продолжить" raw until not screen "bookshelf_game"
        advance until screen "demo_note_lock"
        $ demo_note_time_override = 0.0
        keysym "K_q" until eval demo_note_miss
        $ _ok = demo_note_miss and demo_note_progress == 0 and not demo_note_solved
        assert eval _ok
        $ demo_note_time_override = demo_note_hit_time(0)
        keysym "K_q" until eval demo_note_done(1)
        $ demo_note_time_override = demo_note_hit_time(1)
        keysym "K_3" until eval demo_note_done(2)
        $ demo_note_time_override = demo_note_hit_time(2)
        keysym "K_t" until eval demo_note_done(3)
        $ demo_note_time_override = demo_note_hit_time(3)
        keysym "K_q" until eval demo_note_done(4)
        $ demo_note_time_override = demo_note_hit_time(4)
        keysym "K_r" until eval demo_note_done(5)
        $ demo_note_time_override = demo_note_hit_time(5)
        keysym "K_w" until eval demo_note_done(6)
        $ demo_note_time_override = demo_note_hit_time(6)
        keysym "K_q" until eval demo_note_done(7)
        $ demo_note_time_override = demo_note_hit_time(7)
        keysym "K_t" until eval demo_note_done(8)
        $ demo_note_time_override = demo_note_hit_time(8)
        keysym "K_6" until eval demo_note_done(9)
        $ demo_note_time_override = demo_note_hit_time(9)
        keysym "K_7" until eval demo_note_done(10)
        $ demo_note_time_override = demo_note_hit_time(10)
        keysym "K_r" until eval demo_note_done(11)
        $ demo_note_time_override = demo_note_hit_time(11)
        keysym "K_w" until eval demo_note_done(12)
        $ demo_note_time_override = demo_note_hit_time(12)
        keysym "K_r" until eval demo_note_done(13)
        $ demo_note_time_override = demo_note_hit_time(13)
        keysym "K_q" until eval demo_note_done(14)
        $ demo_note_time_override = demo_note_hit_time(14)
        keysym "K_w" until eval demo_note_solved
        $ _ok = demo_note_solved and demo_note_progress == len(demo_note_sequence)
        assert eval _ok
        $ demo_note_time_override = None
        click "Продолжить" raw until not screen "demo_note_lock"
        advance until screen "panorama_explore"
        click "Продолжить" raw until not screen "panorama_explore"
        advance until screen "keyboard_panorama_360"
        click "Продолжить" raw until not screen "keyboard_panorama_360"
        advance until screen "choice"
        click "Дебют Гроба" raw until screen "document_reader"
        assert screen "document_reader"


testsuite integrity:
    description "Static integrity checks (labels, items, routing)"

    setup:
        $ _test.timeout = 15.0

    testcase routing_labels_exist:
        description "All chapter labels wired in script.rpy are defined"
        $ expected = [
            "prologue_1", "prologue_2", "prologue_3", "prologue_4",
            "chapter_1_1", "chapter_1_2", "chapter_1_3", "chapter_1_4",
            "chapter_2_1", "chapter_2_2", "chapter_2_3", "chapter_2_4",
            "chapter_3_1", "chapter_3_2", "chapter_3_3", "chapter_3_4",
            "chapter_4_1", "chapter_explore_floor2", "chapter_4_2", "chapter_4_3",
            "demo_end",
        ]
        $ missing = [l for l in expected if not renpy.has_label(l)]
        $ _ok = not missing
        assert eval _ok

    testcase sublabels_exist:
        description "Key event/logic sublabels referenced via call exist"
        $ subs = [
            "ch2_4_mask_assault", "ch2_4_rip_mask", "ch2_4_save_dialog", "ch2_4_death_dialog",
            "parry", "acquire_item",
        ]
        $ missing = [l for l in subs if not renpy.has_label(l)]
        $ _ok = not missing
        assert eval _ok

    testcase items_registry_valid:
        description "Every ITEMS entry has the required name/img keys"
        $ bad = [k for k, v in ITEMS.items() if "name" not in v or "img" not in v]
        $ _ok = not bad
        assert eval _ok

    testcase companions_and_masks_defined:
        description "Companions and core state helpers are defined in store"
        $ _ok = bool(companion_chars) and callable(stat_add) and callable(set_companion) and callable(break_mask) and callable(leon_take_wound)
        assert eval _ok

    testcase location_backgrounds_registered:
        description "Every location bg tag resolves to a cover-scaled image"
        $ _tags = [
            "school_board_office", "street", "gym", "locker_room", "wardrobe",
            "corridor", "assembly_hall", "theater_room", "storage_room",
            "biology", "laboratory", "chemistry_laboratory", "women_toilet",
            "men_toilet", "guard_post", "archive", "generator_room", "medbay",
            "robotics", "math", "teachers_lounge", "cafeteria", "reception",
            "psychologist", "physics", "chemistry", "library", "reading_room",
            "geography", "journalism", "informatics", "rest_room",
            "social_studies", "history", "janitor", "principal_office",
        ]
        $ _imgs = renpy.display.image.images
        $ _missing = [t for t in _tags if ("bg", t) not in _imgs]
        $ _bad = [t for t in _tags if ("bg", t) in _imgs and not isinstance(_imgs[("bg", t)], Transform)]
        $ _ok = (not _missing) and (not _bad)
        assert eval _ok

    testcase enemy_sprites_registered:
        description "All enemy and character sprite images are registered"
        $ _tags = [
            ("leader", "astral"), ("zombie", "guard"), ("skeleton", "warrior"),
            ("ash", "legionnaire"), ("rat", "sprite"), ("newt", "swarm"),
            ("snake", "swarm"),
        ]
        $ _imgs = renpy.display.image.images
        $ _missing = [t for t in _tags if t not in _imgs]
        $ _ok = not _missing
        assert eval _ok

    testcase girl_sprites_resolvable:
        description "Every c_show emotion resolves to a registered image for every girl"
        $ _emos = ['smile', 'frown', 'closed_smile', 'closed_frown', 'opensmile', 'worried', 'neutral', 'happy', 'sad', 'angry', 'confident']
        $ _girls = ['alice', 'mari', 'shinna', 'helena', 'sylvia']
        $ _bad = [(g, e) for g in _girls for e in _emos if renpy.can_show(girl_sprite_name(g, e)) is None]
        $ _masks = [(g, mk) for g in ['alice', 'mari', 'shinna'] for mk in ['genro', 'dokuto', 'burai'] if renpy.can_show(g + " mask " + mk) is None]
        $ _ok = (not _bad) and (not _masks)
        assert eval _ok

    testcase article_read_cross_chapter_blocked:
        description "Prologue and ch2 article ids share read state"
        $ mark_article_read('sport')
        $ mark_article_read('ch2_chess')
        $ _ok = (is_article_read('sport') and is_article_read('ch2_sport') and is_article_read('chess') and is_article_read('ch2_chess') and not is_article_read('joker') and not is_article_read('ch2_valet') and not is_article_read('notes') and not is_article_read('music'))
        $ read_articles.clear()
        assert eval _ok

    testcase books_game_logic:
        description "Book minigame: registry, sequences, evaluation, stat award"
        $ _ok = bookshelf_selfcheck()
        assert eval _ok

    testcase note_lock_logic:
        description "Note lock: hit window advances, wrong key or missed note resets, full melody unlocks"
        $ demo_note_reset()
        $ demo_note_time_override = 0.0
        $ demo_note_press("q")
        $ _ok = demo_note_miss and demo_note_progress == 0 and not demo_note_solved
        $ demo_note_reset()
        $ demo_note_time_override = demo_note_hit_time(0)
        $ demo_note_press("q")
        $ _ok = _ok and demo_note_progress == 1 and not demo_note_miss
        $ demo_note_time_override = demo_note_hit_time(1) - demo_note_window - 0.01
        $ demo_note_press("3")
        $ _ok = _ok and demo_note_progress == 0 and demo_note_miss and not demo_note_solved
        $ demo_note_time_override = demo_note_hit_time(0)
        $ demo_note_press("5")
        $ _ok = _ok and demo_note_progress == 0 and demo_note_miss and not demo_note_solved
        $ demo_note_time_override = demo_note_hit_time(0)
        $ demo_note_press("q")
        $ demo_note_time_override = demo_note_hit_time(1)
        $ demo_note_press("3")
        $ demo_note_time_override = demo_note_hit_time(2)
        $ demo_note_press("t")
        $ demo_note_time_override = demo_note_hit_time(3)
        $ demo_note_press("q")
        $ demo_note_time_override = demo_note_hit_time(4)
        $ demo_note_press("r")
        $ demo_note_time_override = demo_note_hit_time(5)
        $ demo_note_press("w")
        $ demo_note_time_override = demo_note_hit_time(6)
        $ demo_note_press("q")
        $ demo_note_time_override = demo_note_hit_time(7)
        $ demo_note_press("t")
        $ demo_note_time_override = demo_note_hit_time(8)
        $ demo_note_press("6")
        $ demo_note_time_override = demo_note_hit_time(9)
        $ demo_note_press("7")
        $ demo_note_time_override = demo_note_hit_time(10)
        $ demo_note_press("r")
        $ demo_note_time_override = demo_note_hit_time(11)
        $ demo_note_press("w")
        $ demo_note_time_override = demo_note_hit_time(12)
        $ demo_note_press("r")
        $ demo_note_time_override = demo_note_hit_time(13)
        $ demo_note_press("q")
        $ demo_note_time_override = demo_note_hit_time(14)
        $ demo_note_press("w")
        $ _ok = _ok and demo_note_solved and demo_note_progress == len(demo_note_sequence) and not demo_note_miss
        $ demo_note_press("5")
        $ _ok = _ok and demo_note_solved and demo_note_progress == len(demo_note_sequence)
        $ demo_note_reset()
        $ demo_note_time_override = demo_note_hit_time(0) + demo_note_window + 0.01
        $ demo_note_tick()
        $ _ok = _ok and demo_note_miss and demo_note_progress == 0 and not demo_note_solved
        $ demo_note_time_override = None
        $ demo_note_reset()
        assert eval _ok


testsuite playthrough:
    description "Headless playthrough of every chapter across all companions and all menu/random branches — no two girl sprites on the same slot"
    setup:
        $ _test.timeout = 300.0

    testcase _selftest_overlap_detected:
        $ chapter_test_run("_overlap_self_test", companions=['mari'])
        $ _r = _last_chapter_run
        $ _has_viol = bool(_r['violations'])
        assert eval _has_viol

    testcase _selftest_enemy_overlap_detected:
        $ chapter_test_run("_enemy_overlap_self_test", companions=['mari'])
        $ _r = _last_chapter_run
        $ _has_viol = bool(_r['violations'])
        assert eval _has_viol

    testcase _selftest_missing_image_detected:
        $ chapter_test_run("_missing_image_self_test", companions=['mari'])
        $ _r = _last_chapter_run
        $ _has_viol = bool(_r['violations'])
        assert eval _has_viol

    testcase prologue_1:
        $ chapter_test_run("prologue_1")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase prologue_2:
        $ chapter_test_run("prologue_2")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase prologue_3:
        $ chapter_test_run("prologue_3")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase prologue_4:
        $ chapter_test_run("prologue_4")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase chapter_1_1:
        $ chapter_test_run("chapter_1_1")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase chapter_1_2:
        $ chapter_test_run("chapter_1_2")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase chapter_1_3:
        $ chapter_test_run("chapter_1_3")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase chapter_1_4:
        $ chapter_test_run("chapter_1_4")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase chapter_2_1:
        $ chapter_test_run("chapter_2_1")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase chapter_2_2:
        $ chapter_test_run("chapter_2_2")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase chapter_2_3:
        $ chapter_test_run("chapter_2_3")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase chapter_2_4:
        $ chapter_test_run("chapter_2_4")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase chapter_3_1:
        $ chapter_test_run("chapter_3_1")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase chapter_3_2:
        $ chapter_test_run("chapter_3_2")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase chapter_3_3:
        $ chapter_test_run("chapter_3_3")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase chapter_3_4:
        $ chapter_test_run("chapter_3_4")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase chapter_4_1:
        $ chapter_test_run("chapter_4_1")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase chapter_4_2:
        $ chapter_test_run("chapter_4_2")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase chapter_4_3:
        $ chapter_test_run("chapter_4_3")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok

    testcase chapter_explore_floor2:
        $ chapter_test_run("chapter_explore_floor2")
        $ _r = _last_chapter_run
        $ _ok = (not _r['errors']) and (not _r['violations'])
        assert eval _ok
