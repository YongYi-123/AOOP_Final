"""After-hours tournament floor, service corridor, and reconstructed memories."""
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
    for x, y in ((24, 150), (30, 161), (244, 183)):
        _shadow(surface, x, y + 8, 44)
        surface.blit(tournament.bench(44), (x, y))
    surface.blit(tournament.popcorn(), (69, 146))
    surface.blit(tournament.soda_cups(), (252, 183))
    _coats(surface)
    _panel(surface, pygame.Rect(302, 213, 75, 38), (38, 48, 71), (138, 123, 158))
    for x in (306, 340):
        pane = pygame.Rect(x, 216, 31, 28)
        pygame.draw.rect(surface, (68, 101, 129), pane, 1)
        pygame.draw.line(surface, (108, 120, 156), (x + 3, 226), (x + 18, 217))
    label(surface, "FOYER RECORDING", 339, 253, AMBER)
    for x, y, color in ((119, 117, AMBER), (250, 120, PINK), (151, 135, TEAL), (232, 157, PINK),
                        (210, 125, AMBER), (233, 109, TEAL), (278, 193, AMBER)):
        surface.fill(color, (x, y, 3, 2))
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
    surface.blit(tournament.soda_cups(), (269, 76))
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
    surface.blit(tournament.soda_cups(), (330, 188))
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


def _person(surface, x, y, color, time, moving=False, waving=False):
    step = int(time * 8) % 2 if moving else 0
    surface.fill((20, 20, 34), (x - 4, y - 2 + step, 3, 5))
    surface.fill((20, 20, 34), (x + 2, y - 1 - step, 3, 5))
    surface.fill(color, (x - 5, y - 10, 11, 9))
    surface.fill((226, 177, 143), (x - 3, y - 16, 7, 6))
    surface.fill((61, 42, 59), (x - 4, y - 17, 9, 3))
    if waving:
        pygame.draw.line(surface, (226, 177, 143), (x + 5, y - 7), (x + 10, y - 15 + step), 2)


def draw_memory(surface, service, elapsed):
    """Two views of the same eight seconds after the award photograph."""
    surface.fill((17, 20, 35))
    frame = pygame.Rect(14, 29, 372, 219)
    surface.fill((43, 44, 68), frame)
    pygame.draw.rect(surface, (104, 126, 153), frame, 1)
    surface.fill((80, 54, 80) if not service else (42, 63, 72), (15, 139, 370, 107))
    for y in range(153, 242, 16):
        pygame.draw.line(surface, (79, 76, 105), (16, y), (384, y))
    if service:
        _panel(surface, pygame.Rect(39, 65, 106, 65), (27, 37, 52), TEAL)
        label(surface, "ROSTER 000" if elapsed >= 3.2 else "ROSTER 016", 92, 78, AMBER)
        label(surface, "HOLD EXIT" if elapsed >= 3.85 else "DOOR MANUAL", 92, 100, PINK if elapsed >= 3.85 else TEAL)
        _panel(surface, pygame.Rect(156, 145, 43, 52), (53, 66, 81))
        pygame.draw.line(surface, AMBER, (179, 172), (179 + (10 if elapsed >= 6.8 else 0), 155), 3)
        if elapsed >= 5.25:
            _person(surface, _lerp(47, 157, (elapsed - 5.25) / 1.55), 198, AMBER, elapsed, elapsed < 6.8)
    else:
        for x, color in ((32, PINK), (67, TEAL), (102, AMBER)):
            surface.blit(tournament.cabinet(color, "continue", on=elapsed < 4.4, time=elapsed), (x, 99))
        surface.blit(tournament.trophy(), (116, 74))
        _person(surface, _lerp(143, 126, elapsed / 3), 197, PINK, elapsed, elapsed < 3)
    door = pygame.Rect(268, 73, 74, 122)
    _panel(surface, door, (91, 139, 164), TEAL)
    outside = door.inflate(-8, -8)
    close_height = _lerp(0, outside.height, (elapsed - 4.25) / 1.0)
    if close_height:
        surface.fill((89, 96, 127), (outside.x, outside.y, outside.w, close_height))
        for y in range(outside.y + 4, outside.y + close_height, 6):
            pygame.draw.line(surface, (56, 63, 93), (outside.x, y), (outside.right - 1, y))
    x = _lerp(188, 251, (elapsed - 1.6) / 2.45)
    reach = 0 if elapsed < 5.5 else (int(elapsed * 7) % 3 if elapsed < 6.4 else 1)
    _person(surface, x + reach, 194, (156, 191, 196), elapsed, 1.6 < elapsed < 4.05, 1.1 < elapsed < 2.0)
    if 1.0 <= elapsed < 1.2:
        flash = pygame.Surface(frame.size, pygame.SRCALPHA)
        flash.fill((255, 230, 193, round(145 * (1 - (elapsed - 1.0) / 0.2))))
        surface.blit(flash, frame)
    label(surface, "REC / SERVICE WALK" if service else "REC / EXIT FOYER", 200, 10, TEAL)
    caption = ("KEVIN REACHES FOR MANUAL RELEASE." if elapsed >= 6.7 else
               "I THOUGHT HE WAS WAITING FOR SOMEONE." if elapsed >= 6.4 and not service else
               "THE SHUTTER FALLS." if elapsed >= 4.25 else
               "GOOD NIGHT. SEE YOU TOMORROW." if elapsed >= 1.15 else "THE WINNER'S LAST PHOTO.")
    label(surface, caption, 200, 259)
    label(surface, "ESC SKIP", 200, 281, AMBER)
