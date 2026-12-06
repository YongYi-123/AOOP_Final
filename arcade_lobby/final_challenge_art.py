"""After-hours tournament floor, service corridor, and reconstructed memories."""
from functools import lru_cache

import pygame

import unbeaten_art as tournament
from gfx import soft_shadow
from final_lock_story import FOYER_FLASH, FOYER_LATCH, STAGE_CLEAR, STAGE_FLASH
from ui import draw_text

INK = (24, 21, 38)
EDGE = (128, 105, 141)
TEAL = (126, 229, 199)
AMBER = (255, 192, 106)
WHITE = (248, 227, 205)
PINK = (227, 116, 162)
START = (197, 243)
SERVICE_START = (56, 115)
HALL_RETURN = (348, 115)
PORTAL = pygame.Rect(171, 246, 58, 12)
SERVICE_DOOR = pygame.Rect(339, 34, 37, 58)
HALL_DOOR = pygame.Rect(36, 34, 37, 58)
HALL_STAGE = pygame.Rect(118, 69, 164, 32)
HALL_DESK = pygame.Rect(26, 100, 79, 19)
HALL_COATS = pygame.Rect(119, 181, 83, 27)
HALL_REVIEW = pygame.Rect(303, 154, 72, 19)
HALL_SEATS = tuple(pygame.Rect(x, y, 44, 12) for x, y in ((24, 150), (30, 161), (244, 183)))
HALL_SNACK_CART = pygame.Rect(74, 135, 34, 17)
FILM_DURATION = 15.5
SERVICE_BENCH = pygame.Rect(125, 87, 233, 28)
SERVICE_RACK = pygame.Rect(20, 156, 89, 31)
SERVICE_CRATE = pygame.Rect(318, 192, 60, 47)
CONSOLES = {"slot": pygame.Rect(239, 232, 30, 16)}


def label(surface, text, x, y, color=WHITE):
    draw_text(surface, text, (x, y), color, anchor="midtop")


def _panel(surface, rect, face, frame=EDGE):
    surface.fill((19, 17, 32), rect.move(2, 3))
    surface.fill(face, rect)
    pygame.draw.rect(surface, frame, rect, 1)


def _shadow(surface, x, y, width):
    surface.blit(soft_shadow(width, 8, 98), (x, y))


def _warm_pool(surface, x, y, width, height, color):
    light = pygame.Surface((width, height), pygame.SRCALPHA)
    for inset, alpha in ((0, 13), (7, 14), (14, 18)):
        ellipse = light.get_rect().inflate(-2 * inset, -inset)
        pygame.draw.ellipse(light, (*color, alpha), ellipse)
    surface.blit(light, (x - width // 2, y - height // 2))


def desk_bounds(front):
    return pygame.Rect(front.x, front.y - 8, front.w, front.h + 8)


def _desk(surface, solid, top, front, sign):
    x, y, w, h = solid
    _shadow(surface, x, y + h - 2, w)
    surface.blit(tournament.counter(w, h + 8, top, front, sign), (x, y - 8))


def _slip(surface, x, y, tint=WHITE):
    surface.fill((55, 36, 50), (x + 1, y + 2, 13, 9))
    surface.fill(tint, (x, y, 12, 8))
    for i in (2, 4, 6):
        surface.fill((131, 91, 90), (x + 2, y + i, 7 if i != 4 else 5, 1))


def _coats(surface):
    rect = HALL_COATS
    _shadow(surface, rect.x, rect.bottom - 2, rect.w)
    _panel(surface, rect, (80, 47, 54), (176, 115, 78))
    surface.fill((132, 83, 66), (rect.x + 2, rect.y + 2, rect.w - 4, 3))
    for x, color in ((134, (93, 158, 173)), (160, (184, 116, 147)), (187, (201, 141, 91))):
        y = rect.y
        pygame.draw.polygon(surface, (42, 29, 43), [(x-5, y+8), (x+6, y+8), (x+10, y+24), (x-9, y+24)])
        pygame.draw.polygon(surface, color, [(x-4, y+8), (x+4, y+8), (x+7, y+21), (x-7, y+21)])
        surface.fill((236, 184, 132), (x-2, y+4, 4, 2))
        surface.fill((105, 81, 100), (x-1, y+11, 2, 9))


def hall_surface():
    # Actual championship assets, arranged for the hours after the awards.
    surface = tournament.hall_shell().copy()
    for i, x in enumerate((23, 277, 313)):
        surface.blit(tournament.banner(((132, 57, 92), (62, 85, 137), (114, 51, 71))[i]), (x, 12))
    surface.blit(tournament.poster(), (64, 10))
    surface.blit(tournament.photo_board(), (97, 31))
    surface.blit(tournament.stage_screen(0, mode="off"), (128, 11))
    pygame.draw.rect(surface, (119, 86, 124), (129, 12, 142, 48), 1)
    label(surface, "LAST MATCH / ARCHIVED", 200, 23, (159, 113, 155))
    for x, w, color in ((150, 22, (145, 89, 135)), (178, 43, (102, 76, 122)),
                        (230, 17, (123, 98, 144))):
        surface.fill(color, (x, 44, w, 1))
    surface.blit(tournament.stage(), (118, 59))
    surface.blit(tournament.leaderboard(0), (283, 10))
    surface.blit(tournament.trophy(), (190, 63))
    surface.blit(tournament.trophy(), (213, 63))
    for x, color, on in ((128, PINK, False), (252, TEAL, True)):
        surface.blit(tournament.cabinet(color, "continue", on=on), (x, 57))
    for x in (49, 347):
        _warm_pool(surface, x, 105, 73, 81, (244, 147, 80))
    _desk(surface, HALL_DESK, (159, 108, 77), (96, 59, 71), "SCORE DESK")
    surface.blit(tournament.ledger_book(), (40, 91))
    _slip(surface, 83, 95)
    _desk(surface, HALL_REVIEW, (116, 100, 139), (77, 53, 92), "CAMERAS")
    surface.blit(tournament.terminal(), (315, 139))
    _slip(surface, 349, 149, (188, 221, 207))
    for seat in HALL_SEATS:
        _shadow(surface, seat.x, seat.y + 8, seat.w)
        surface.blit(tournament.bench(seat.w), seat.topleft)
    _panel(surface, HALL_SNACK_CART, (161, 62, 85), (247, 175, 111))
    for x in (78, 86, 94, 102):
        surface.fill((244, 177, 141), (x, 141, 3, 10))
    surface.blit(tournament.popcorn(), (78, 124))
    _slip(surface, 94, 135)
    label(surface, "LAST KERNEL", 92, 116, AMBER)
    surface.blit(tournament.soda_cups(), (252, 183))
    _coats(surface)
    surface.fill((238, 189, 134), (188, 196, 3, 6))
    surface.blit(tournament.photo_board(), (340, 8))
    _panel(surface, pygame.Rect(302, 213, 75, 38), (38, 48, 71), (138, 123, 158))
    for x in (306, 340):
        pane = pygame.Rect(x, 216, 31, 28)
        pygame.draw.rect(surface, (68, 101, 129), pane, 1)
        pygame.draw.line(surface, (108, 120, 156), (x + 3, 226), (x + 18, 217))
    label(surface, "FOYER RECORDING", 339, 253, AMBER)
    for x, y, color in ((119, 117, AMBER), (250, 120, PINK), (151, 135, TEAL), (232, 157, PINK),
                        (210, 125, AMBER), (233, 109, TEAL), (278, 193, AMBER)):
        surface.fill(color, (x, y, 3, 2))
    # Paper stars, a torn finish ribbon and the final drinks tray mark the end of the party.
    for x, y in ((123, 67), (260, 73), (295, 118), (214, 169), (266, 156)):
        pygame.draw.line(surface, AMBER, (x - 2, y), (x + 2, y))
        pygame.draw.line(surface, PINK, (x, y - 2), (x, y + 2))
    for i in range(9):
        surface.fill((223, 139, 159) if i % 2 else (244, 170, 121), (149 + i * 4, 104 + i % 3, 3, 1))
    label(surface, "AFTER THE LAST MATCH", 200, 111, AMBER)
    return surface


def draw_service_door(surface, rect, caption):
    shadow = rect.move(2, 2)
    surface.fill((25, 19, 37), shadow)
    surface.fill((132, 79, 63), rect)
    pygame.draw.rect(surface, (210, 153, 94), rect, 1)
    center = rect.inflate(-7, -7)
    surface.fill((39, 49, 62), center)
    surface.fill((76, 109, 120), (center.x + 3, center.y + 3, center.w - 6, 13))
    surface.fill((54, 70, 82), (center.x + 3, center.y + 20, center.w - 6, center.h - 22))
    surface.fill(TEAL, (center.right - 5, center.centery, 3, 2))
    label(surface, caption, rect.centerx, rect.y - 12, AMBER)


def service_surface():
    surface = pygame.Surface((400, 300))
    surface.fill((28, 27, 44))
    surface.fill((51, 50, 70), (11, 14, 378, 68))
    for x in range(14, 388, 24):
        surface.fill((62, 59, 78), (x, 19, 22, 60))
        surface.fill((85, 67, 85), (x, 20, 1, 59))
    surface.fill((113, 74, 74), (11, 77, 378, 5))
    for row, y in enumerate(range(82, 286, 12)):
        for column, x in enumerate(range(12 - row % 2 * 12, 388, 24)):
            left, right = max(x, 12), min(x + 23, 388)
            if right > left:
                tint = ((55, 65, 79), (61, 70, 85), (65, 74, 87))[(row + column * 2) % 3]
                surface.fill(tint, (left, y, right - left, 11))
                surface.fill((76, 82, 94), (left, y, right - left, 1))
    for x, tip, color in ((131, 150, (208, 137, 96)), (220, 254, (116, 175, 154)), (332, 290, (192, 118, 154))):
        pygame.draw.lines(surface, (36, 31, 51), False, [(x, 56), (x, 31), (tip, 31), (tip, 53)], 4)
        pygame.draw.lines(surface, color, False, [(x, 56), (x, 31), (tip, 31), (tip, 53)])
    for x, y in ((139, 110), (293, 105), (62, 166)):
        _warm_pool(surface, x, y, 103, 99, (228, 140, 75))
    for x in (128, 294):
        pygame.draw.polygon(surface, (171, 113, 82), [(x - 8, 46), (x + 8, 46),
                                                      (x + 12, 54), (x - 12, 54)])
        surface.fill(AMBER, (x - 9, 54, 18, 2))
    board = pygame.Rect(210, 52, 70, 25)
    _panel(surface, board, (78, 55, 65))
    for i in range(3):
        x = board.x + 10 + i * 21
        pygame.draw.line(surface, (203, 163, 128), (x, 57), (x, 69), 2)
        pygame.draw.circle(surface, (217, 185, 144), (x, 57), 2)
        surface.fill((110, 77, 88), (x - 2, 69, 5, 3))
    _desk(surface, SERVICE_BENCH, (166, 115, 78), (94, 65, 77), "EMERGENCY BENCH")
    surface.blit(pygame.transform.scale2x(tournament.terminal("green")), (153, 56))
    surface.blit(tournament.ledger_book(), (242, 83))
    cup = pygame.Rect(270, 80, 11, 9)
    surface.fill((174, 108, 137), cup)
    pygame.draw.rect(surface, (216, 180, 141), (cup.right, 81, 4, 5), 1)
    surface.fill((85, 52, 62), (cup.x, cup.y, cup.w, 2))
    _slip(surface, 285, 85, (236, 184, 131))
    for i, color in enumerate((TEAL, PINK, AMBER)):
        surface.fill(color, (315 + i * 8, 86, 4, 2))
        surface.fill((65, 55, 78), (315 + i * 8, 90, 4, 4))
    _desk(surface, SERVICE_RACK, (128, 82, 88), (82, 57, 79), "TOOLS")
    _slip(surface, 43, 150)
    _slip(surface, 71, 153, (189, 215, 205))
    for x, color in ((135, AMBER), (158, TEAL), (180, PINK)):
        pygame.draw.lines(surface, (45, 43, 59), False, [(x, 112), (x, 135), (x+26, 135), (x+26, 155)], 5)
        pygame.draw.lines(surface, color, False, [(x, 112), (x, 135), (x+26, 135), (x+26, 155)], 2)
    pygame.draw.lines(surface, (38, 45, 61), False, [(229, 115), (229, 160), (303, 160),
                                                     (303, 207), (234, 207), (234, 244)], 7)
    pygame.draw.lines(surface, (159, 111, 96), False, [(229, 115), (229, 160), (303, 160),
                                                       (303, 207), (234, 207), (234, 244)], 1)
    for x, y in ((229, 160), (303, 160), (303, 207), (234, 207)):
        surface.fill((102, 91, 107), (x - 3, y - 3, 7, 7))
        surface.fill(AMBER, (x + 1, y - 1, 2, 2))
    _panel(surface, pygame.Rect(318, 156, 48, 33), (67, 69, 79), AMBER)
    pygame.draw.circle(surface, INK, (335, 176), 7)
    pygame.draw.line(surface, (208, 136, 99), (337, 176), (353, 163), 3)
    pygame.draw.circle(surface, WHITE, (353, 163), 3)
    _desk(surface, SERVICE_CRATE, (127, 96, 86), (87, 68, 85), "SPARES")
    for x, tint in ((325, (121, 150, 151)), (342, (168, 117, 128)), (359, (150, 114, 92))):
        _panel(surface, pygame.Rect(x, 194, 13, 10), tint)
        surface.fill((209, 188, 154), (x + 4, 198, 5, 1))
    _slip(surface, 320, 211, (222, 178, 137))
    # Safety cables lead the eye to the real threshold.
    for x, y in ((262, 177), (264, 185), (267, 193)):
        surface.fill((148, 100, 110), (x, y, 2, 2))
    pygame.draw.circle(surface, (119, 83, 98), (66, 228), 18, 2)
    pygame.draw.circle(surface, (146, 97, 107), (66, 228), 13, 2)
    pygame.draw.lines(surface, (119, 83, 98), False, [(79, 226), (93, 232), (105, 230)], 2)
    surface.fill((46, 52, 76), (141, 245, 118, 41))
    for x in range(146, 254, 12):
        pygame.draw.line(surface, (103, 95, 82), (x, 253), (x - 9, 266), 2)
    _panel(surface, CONSOLES["slot"], (87, 63, 69), AMBER)
    draw_service_door(surface, HALL_DOOR, "HALL")
    label(surface, "SERVICE WALK   /   EXIT INTERLOCK", 236, 6, TEAL)
    return surface


def draw_portal(surface, raised, lit):
    for x in (164, 231):
        surface.fill((88, 61, 76), (x, 237, 6, 22))
        surface.fill(TEAL if lit else AMBER, (x + 2, 238, 2, 5))
    if not raised:
        surface.fill((107, 104, 130), PORTAL)
        for y in range(PORTAL.y + 2, PORTAL.bottom, 3):
            surface.fill((54, 52, 77), (PORTAL.x, y, PORTAL.width, 1))
    label(surface, "EXIT", 200, 236, TEAL if lit else AMBER)


CORRIDOR_CABINETS = (
    (pygame.Rect(55, 48, 34, 54), (138, 83, 83), False),
    (pygame.Rect(79, 116, 32, 51), (105, 121, 108), False),
    (pygame.Rect(312, 60, 33, 52), (86, 145, 153), True),
    (pygame.Rect(290, 131, 31, 49), (123, 91, 141), True),
    (pygame.Rect(107, 188, 28, 44), (142, 101, 65), True),
    (pygame.Rect(271, 186, 28, 44), (144, 80, 114), False),
)
CORRIDOR_TOOLS = pygame.Rect(48, 179, 28, 18)
CORRIDOR_PHOTO = pygame.Rect(135, 126, 33, 13)
# The two passages align with the service door and the illuminated exit.
CORRIDOR_SOLIDS = (
    pygame.Rect(0, 0, 45, 300), pygame.Rect(355, 0, 45, 300),
    pygame.Rect(45, 0, 126, 29), pygame.Rect(229, 0, 126, 29),
    pygame.Rect(45, 241, 126, 59), pygame.Rect(229, 241, 126, 59),
    *(rect for rect, _, _ in CORRIDOR_CABINETS),
    desk_bounds(CORRIDOR_TOOLS), desk_bounds(CORRIDOR_PHOTO),
)


def corridor_surface():
    surface = pygame.Surface((400, 300))
    surface.fill((30, 23, 38))
    surface.fill((51, 36, 50), (45, 21, 310, 265))
    pygame.draw.polygon(surface, (79, 52, 60), [(86, 22), (314, 22), (254, 286), (146, 286)])
    for y in (24, 49, 75, 104, 130, 155, 176, 195, 212, 228, 243, 257, 271, 284):
        width = 114 - (y - 22) * 60 // 264
        pygame.draw.line(surface, (107, 70, 73), (200 - width, y), (200 + width, y))
    for start, end in (((86, 22), (146, 286)), ((314, 22), (254, 286))):
        pygame.draw.line(surface, (156, 94, 74), start, end, 2)
    for y, left, right in ((49, 94, 306), (106, 107, 293), (162, 123, 277), (210, 135, 265)):
        for x in (left, right):
            _warm_pool(surface, x, y + 16, 100, 60, (255, 177, 83))
            surface.fill((128, 79, 69), (x - 1, y - 10, 2, 8))
            pygame.draw.polygon(surface, (183, 117, 72),
                                [(x - 5, y - 6), (x + 5, y - 6), (x + 8, y), (x - 8, y)])
            surface.fill((255, 222, 140), (x - 6, y, 12, 2))
    for rect, color, powered in CORRIDOR_CABINETS:
        sprite = tournament.cabinet(color, "attract", on=powered)
        _shadow(surface, rect.centerx, rect.bottom, rect.width)
        surface.blit(pygame.transform.scale(sprite, rect.size), rect)
        if not powered:
            surface.blit(tournament.out_of_order_sign(), (rect.x + 5, rect.y + 17))
    _desk(surface, CORRIDOR_TOOLS, (137, 88, 69), (79, 50, 66), "TOOLS")
    _desk(surface, CORRIDOR_PHOTO, (154, 110, 76), (98, 60, 69), "PHOTO")
    pygame.draw.rect(surface, WHITE, (142, 116, 14, 9))
    surface.fill((119, 86, 104), (144, 117, 10, 6))
    for offset, tint in enumerate((AMBER, TEAL, PINK)):
        pygame.draw.circle(surface, tint, (146 + 3 * offset, 120), 1)
    for x, color in ((51, AMBER), (59, TEAL), (67, PINK)):
        pygame.draw.line(surface, color, (x, 184), (x + 7, 190), 2)
        pygame.draw.circle(surface, WHITE, (x, 184), 2, 1)
    pygame.draw.circle(surface, (149, 98, 112), (321, 210), 13, 2)
    pygame.draw.circle(surface, (149, 98, 112), (321, 210), 9, 2)
    for y in (70, 104, 138, 172):
        pygame.draw.lines(surface, (237, 185, 124), False,
                          [(195, y), (200, y + 4), (205, y)], 1)
    _draw_corridor_exit(surface)
    label(surface, "SERVICE", 252, 25, WHITE)
    label(surface, "THE LAST ROW", 200, 8, AMBER)
    return surface


def _draw_corridor_exit(surface):
    _warm_pool(surface, 200, 263, 142, 51, (255, 204, 121))
    frame = pygame.Rect(163, 210, 74, 49)
    pygame.draw.rect(surface, (67, 42, 54), frame, border_radius=10)
    pygame.draw.rect(surface, (173, 110, 76), frame.inflate(-4, -4), 2, border_radius=8)
    opening = pygame.Rect(171, 219, 58, 39)
    pygame.draw.rect(surface, (255, 218, 153), opening, border_radius=5)
    pygame.draw.rect(surface, (255, 244, 199), opening.inflate(-12, 0), border_radius=4)
    pygame.draw.polygon(surface, (184, 126, 96), [(171, 254), (229, 254), (249, 286), (151, 286)])
    pygame.draw.polygon(surface, (237, 170, 107), [(180, 256), (220, 256), (235, 286), (165, 286)])
    label(surface, "EXIT", 200, 201, WHITE)


def draw_traces(surface, tick, shift):
    for i, (name, flash, event, local, color) in enumerate((
        ("STAGE RECORDER", STAGE_FLASH, STAGE_CLEAR, tick, PINK),
        ("FOYER CAMERA", FOYER_FLASH - shift, FOYER_LATCH - shift, tick + shift, TEAL),
    )):
        y = 99 + 52 * i
        label(surface, f"{name}   LOCAL TICK {local:+03}", 200, y - 15, color)
        pygame.draw.line(surface, EDGE, (64, y + 12), (336, y + 12))
        for j in range(13):
            x = 64 + 22 * j
            pygame.draw.line(surface, EDGE, (x, y + 10), (x, y + 15))
            if j in (flash, event):
                pygame.draw.circle(surface, AMBER if j == flash else color, (x, y + 12), 4)
        pygame.draw.line(surface, WHITE, (64 + tick * 22, y + 2), (64 + tick * 22, y + 20))
        caption = ("PHOTO FLASH" if tick == flash else
                   ("ROSTER CLEARED" if i == 0 else "SHUTTER LATCH") if tick == event else "...")
        label(surface, caption, 200, y + 23, AMBER if tick == flash else WHITE)


def _lerp(start, end, progress):
    progress = min(1.0, max(0.0, progress))
    return round(start + (end - start) * progress)


@lru_cache(maxsize=4)
def _cast(color):
    return tournament.person_sheet(tournament.person_look(f"memory-{color}", color, (68, 45, 64)))


def _person(surface, x, y, color, time, moving=False, waving=False):
    pose = "walk" if moving else "wave" if waving else "idle"
    row = _cast(color)["right" if moving else "down"][pose]
    frame = row[int(time * 8) % len(row)] if moving or waving else row[0]
    surface.blit(soft_shadow(14, 5, 85), (x - 7, y - 3))
    surface.blit(frame, frame.get_rect(midbottom=(x, y)))


@lru_cache(maxsize=2)
def _camera_set(service):
    surface = pygame.Surface((400, 300))
    surface.fill((15, 17, 29))
    frame = pygame.Rect(12, 26, 376, 212)
    surface.fill((43, 45, 67), frame)
    pygame.draw.rect(surface, (115, 128, 154), frame, 1)
    floor = (69, 53, 72) if not service else (45, 64, 74)
    surface.fill(floor, (13, 139, 374, 98))
    for y in range(153, 228, 14):
        pygame.draw.line(surface, (93, 76, 96) if not service else (59, 79, 85), (13, y), (386, y))
    for x in range(25, 385, 30):
        surface.fill((57, 57, 83), (x, 40, 3, 93))
    if service:
        pygame.draw.lines(surface, EDGE, False, [(45, 71), (45, 54), (151, 54), (151, 143)], 2)
        _desk(surface, pygame.Rect(145, 158, 74, 35), (118, 89, 83), (71, 64, 86), "MANUAL")
        surface.blit(tournament.ledger_book(), (176, 150))
    else:
        surface.blit(tournament.banner((152, 71, 105)), (23, 50))
        surface.blit(tournament.poster(), (125, 45))
        surface.blit(tournament.trophy(), (122, 105))
        surface.blit(tournament.bench(37), (142, 153))
        for x in (273, 337):
            pygame.draw.line(surface, (95, 116, 139), (x, 62), (x + 12, 48))
    for x, color in ((238, (244, 139, 97)), (325, (115, 171, 213))):
        _warm_pool(surface, x, 167, 108, 95, color)
    return surface


def draw_memory(surface, service, elapsed, paused=False):
    """Two angles on the same incident, with timed beats and readable captions."""
    surface.blit(_camera_set(service), (0, 0))
    if service:
        _panel(surface, pygame.Rect(39, 68, 110, 59), (24, 35, 49), TEAL)
        label(surface, "ROSTER 000" if elapsed >= 6.5 else "ROSTER 016", 94, 79, AMBER)
        hold = elapsed >= 7.2
        label(surface, "HOLD EXIT" if hold else "DOOR MANUAL", 94, 103, PINK if hold else TEAL)
        end_x = 153
        lever_tip = (207, 150) if elapsed >= 12.7 else (196, 139)
        pygame.draw.line(surface, AMBER, (196, 167), lever_tip, 3)
        pygame.draw.circle(surface, WHITE, lever_tip, 3)
        if elapsed >= 10.5:
            _person(surface, _lerp(35, end_x, (elapsed - 10.5) / 2.1), 203,
                    AMBER, elapsed, elapsed < 12.6)
    else:
        for x, color in ((27, PINK), (62, TEAL), (97, AMBER)):
            surface.blit(tournament.cabinet(color, "continue", on=elapsed < 7.5, time=elapsed), (x, 113))
    door = pygame.Rect(266, 72, 78, 120)
    _panel(surface, door, (81, 128, 152), TEAL)
    inside = door.inflate(-8, -8)
    surface.fill((48, 69, 96), inside)
    for i, width in enumerate((61, 29, 12)):
        y = inside.bottom - (i + 1) * 16
        surface.fill((87 - i * 9, 111 - i * 7, 135 - i * 4),
                     (inside.centerx - width // 2, y, width, 1))
    close_height = _lerp(0, inside.height, (elapsed - 8.1) / 1.55)
    if close_height:
        surface.fill((91, 95, 118), (inside.x, inside.y, inside.w, close_height))
        for y in range(inside.y + 4, inside.y + close_height, 6):
            pygame.draw.line(surface, (57, 61, 85), (inside.x, y), (inside.right - 1, y))
        surface.fill(PINK, (inside.x, inside.y + close_height - 1, inside.w, 1))
    x = _lerp(178, 250, (elapsed - 3.0) / 4.1)
    _person(surface, x, 200, (126, 166, 188), elapsed,
            3.0 < elapsed < 7.1, 2.15 < elapsed < 3.0)
    if 1.8 <= elapsed < 2.15:
        flash = pygame.Surface((374, 210), pygame.SRCALPHA)
        flash.fill((255, 230, 193, round(150 * (1 - (elapsed - 1.8) / 0.35))))
        surface.blit(flash, (13, 27))
    surface.fill(AMBER if int(elapsed * 2) % 2 == 0 else EDGE, (23, 35, 4, 4))
    label(surface, "REC / SERVICE WALK" if service else "REC / EXIT FOYER", 200, 9, TEAL)
    if elapsed >= 11.6:
        caption = "KEVIN: THERE HAS TO BE A MANUAL RELEASE." if service else "MIAO: I THOUGHT HE WAS WAITING FOR SOMEONE."
    elif elapsed >= 7.9:
        caption = "CORE: HOLD EXIT. KEEP THE PLAYERS INSIDE." if service else "THE SHUTTER FALLS. THE HANDLE WON'T MOVE."
    elif elapsed >= 3.8:
        caption = "CORE: ROSTER EMPTY. CHECKING OCCUPANCY." if service else "GOOD NIGHT. SEE YOU TOMORROW."
    elif elapsed >= 1.8:
        caption = "THE WINNER'S LAST PHOTO."
    else:
        caption = "THE TOURNAMENT HAS JUST ENDED."
    surface.fill((29, 24, 42), (13, 243, 374, 27))
    label(surface, caption, 200, 253)
    label(surface, "SPACE RESUME   ESC SKIP" if paused else "SPACE PAUSE   ESC SKIP", 200, 281, AMBER)
