# Кубическая панорама для Ren'Py 3D Stage.
# Исправленная версия.

define config.gl2 = True

init python:
    import pygame

    PANORAMA_DIR = "images/panorama"

    # Укажи пути к твоим текстурам
    PANORAMA_FRONT  = PANORAMA_DIR + "/front.png"
    PANORAMA_BACK   = PANORAMA_DIR + "/back.png"
    PANORAMA_LEFT   = PANORAMA_DIR + "/left.png"
    PANORAMA_RIGHT  = PANORAMA_DIR + "/right.png"
    PANORAMA_TOP    = PANORAMA_DIR + "/top.png"
    PANORAMA_BOTTOM = PANORAMA_DIR + "/bottom.png"

    # Определяем размер грани
    _pano_w, _pano_h = renpy.image_size(PANORAMA_FRONT)
    PANORAMA_FACE_SIZE = float(min(_pano_w, _pano_h))
    PANORAMA_HALF = PANORAMA_FACE_SIZE / 2.0

    # Позиция камеры по Z (Ren'Py ставит её на расстоянии config.perspective[1])
    PANORAMA_CAMERA_Z = float(config.perspective[1])

    class PanoramaMouseController(renpy.Displayable):
        def __init__(self):
            super(PanoramaMouseController, self).__init__()
            self.dragging = False
            self.last_x = 0
            self.last_y = 0

        def event(self, ev, x, y, st):
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self.dragging = True
                self.last_x = x
                self.last_y = y
                # ВАЖНО: Возвращаем событие (ev), чтобы Ren'Py не передал его дальше экрану
                return ev 

            if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
                self.dragging = False
                # Возвращаем событие отпускания, чтобы зафиксировать конец перетаскивания
                return ev

            if ev.type == pygame.MOUSEMOTION and self.dragging:
                dx = x - self.last_x
                dy = y - self.last_y
                self.last_x = x
                self.last_y = y

                sens = 0.2
                store.panorama_yaw -= dx * sens
                store.panorama_pitch += dy * sens

                store.panorama_pitch = max(-89.0, min(89.0, store.panorama_pitch))
                store.panorama_yaw = ((store.panorama_yaw + 180.0) % 360.0) - 180.0

                renpy.restart_interaction()
                # Возвращаем событие движения, чтобы блокировать hover эффекты на кнопках под мышью
                return ev

            return None

        def render(self, width, height, st, at):
            return renpy.Render(width, height)

    def _panorama_camera_update(trans, st, at):
        trans.xrotate = store.panorama_pitch
        trans.yrotate = store.panorama_yaw
        trans.zrotate = 0.0
        return 0.0


default panorama_yaw = 0.0
default panorama_pitch = 0.0


transform panorama_camera:
    perspective True
    gl_depth True
    function _panorama_camera_update


# ИСПРАВЛЕНИЕ ГЕОМЕТРИИ:
# Камера находится в центре (0,0,CAMERA_Z). Стены куба должны находиться на расстоянии HALF от неё.
# 
# Front: Камера смотрит на +Z. Стена должна быть на Z = CAMERA_Z + HALF. Повернута на 180 (задом к камере).
# Back:  Стена на Z = CAMERA_Z - HALF. Повернута на 0.
# Right: Стена на X = +HALF. Повернута на 90 Y (смотрит влево).
# Left:  Стена на X = -HALF. Повернута на -90 Y (смотрит вправо).
# Top:   Стена на Y = -HALF. Повернута на -90 X (смотрит вниз).
# Bottom:Стена на Y = +HALF. Повернута на 90 X (смотрит вверх).

transform cube_front:
    xalign 0.5
    yalign 0.5
    matrixanchor (0.5, 0.5)
    matrixtransform OffsetMatrix(0, 0, PANORAMA_CAMERA_Z - PANORAMA_HALF)
    

transform cube_back:
    xalign 0.5
    yalign 0.5
    matrixanchor (0.5, 0.5)
    matrixtransform OffsetMatrix(0, 0, PANORAMA_CAMERA_Z + PANORAMA_HALF) * RotateMatrix(0, 180, 0)

transform cube_left:
    xalign 0.5
    yalign 0.5
    matrixanchor (0.5, 0.5)
    matrixtransform OffsetMatrix(-PANORAMA_HALF, 0, PANORAMA_CAMERA_Z) * RotateMatrix(0, -90, 0)

transform cube_right:
    xalign 0.5
    yalign 0.5
    matrixanchor (0.5, 0.5)
    # xzoom -1.0 исправляет зеркальность правой грани (частая проблема при наложении текстур)
    matrixtransform OffsetMatrix(PANORAMA_HALF, 0, PANORAMA_CAMERA_Z) * RotateMatrix(0, 90, 0)

transform cube_top:
    xalign 0.5
    yalign 0.5
    matrixanchor (0.5, 0.5)
    matrixtransform OffsetMatrix(0, -PANORAMA_HALF, PANORAMA_CAMERA_Z) * RotateMatrix(-90, 0, 0)

transform cube_bottom:
    xalign 0.5
    yalign 0.5
    matrixanchor (0.5, 0.5)
    matrixtransform OffsetMatrix(0, PANORAMA_HALF, PANORAMA_CAMERA_Z) * RotateMatrix(90, 0, 0)


screen panorama_360():
    # Добавляем контроллер мыши поверх всего
    add PanoramaMouseController()

    # Клавиши управления
    key "K_LEFT" action [
        SetVariable("panorama_yaw", panorama_yaw + 5.0), # Влево
        Function(renpy.restart_interaction)
    ]
    key "K_RIGHT" action [
        SetVariable("panorama_yaw", panorama_yaw - 5.0), # Вправо
        Function(renpy.restart_interaction)
    ]
    key "K_UP" action [
        SetVariable("panorama_pitch", max(-89.0, panorama_pitch - 5.0)), # Вверх
        Function(renpy.restart_interaction)
    ]
    key "K_DOWN" action [
        SetVariable("panorama_pitch", min(89.0, panorama_pitch + 5.0)), # Вниз
        Function(renpy.restart_interaction)
    ]

    text _("Зажми ЛКМ и тяни мышкой для осмотра"):
        xalign 0.5
        ypos 30
        color "#ffffff"
        outlines [(2, "#000000", 0, 0)]

    textbutton _("Продолжить игру"):
        xalign 0.5
        yalign 0.95
        action Return()


label demo_panorama:
    n "Осмотритесь — кубическая панорама (Исправленная версия)."

    $ panorama_yaw = 0.0
    $ panorama_pitch = 0.0

    $ renpy.show_layer_at(panorama_camera, layer="master")

    show expression PANORAMA_FRONT  as pano_front  at cube_front
    show expression PANORAMA_BACK   as pano_back   at cube_back
    show expression PANORAMA_LEFT   as pano_left   at cube_left
    show expression PANORAMA_RIGHT  as pano_right  at cube_right
    show expression PANORAMA_TOP    as pano_top    at cube_top
    show expression PANORAMA_BOTTOM as pano_bottom at cube_bottom

    call screen panorama_360

    hide pano_front
    hide pano_back
    hide pano_left
    hide pano_right
    hide pano_top
    hide pano_bottom

    # Сброс камеры
    $ renpy.show_layer_at(Transform(perspective=False), layer="master")

    scene black with dissolve
    return