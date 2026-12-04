"""After-hours tournament floor, service corridor, and reconstructed memories."""
import pygame

import unbeaten_art as tournament
from final_lock_story import FOYER_FLASH, FOYER_LATCH, STAGE_CLEAR, STAGE_FLASH
from ui import draw_text

INK = (24, 21, 38)
EDGE = (128, 105, 141)
TEAL = (126, 229, 199)
AMBER = (255, 192, 106)
WHITE = (248, 227, 205)
PINK = (227, 116, 162)
START = (196, 207)
PORTAL = pygame.Rect(171, 246, 58, 12)
STAGE = pygame.Rect(17, 36, 159, 75)
BENCH = pygame.Rect(270, 38, 109, 58)
DIVIDER = pygame.Rect(236, 27, 9, 133)
COAT_RACK = pygame.Rect(28, 210, 92, 27)
CONSOLES = {
    "stage": pygame.Rect(136, 51, 32, 38),
    "sync": pygame.Rect(275, 53, 44, 31),
    "relay": pygame.Rect(332, 54, 38, 32),
    "lever": pygame.Rect(328, 111, 29, 20),
    "slot": pygame.Rect(236, 233, 30, 13),
}


def label(surface, text, x, y, color=WHITE):
    draw_text(surface, text, (x, y), color, anchor="midtop")


def _panel(surface, rect, face, frame=EDGE):
    surface.fill((19, 17, 32), rect.move(2, 3))
    surface.fill(face, rect)
    pygame.draw.rect(surface, frame, rect, 1)


def room_surface():
    surface = pygame.Surface((400, 300))
    surface.fill(INK)
    for area, colors in (
        (pygame.Rect(12, 26, 224, 161), ((85, 44, 70), (98, 54, 77))),
        (pygame.Rect(245, 26, 143, 161), ((47, 65, 72), (58, 77, 82))),
        (pygame.Rect(12, 188, 376, 98), ((95, 70, 70), (108, 80, 75))),
    ):
        surface.fill(colors[0], area)
        previous = surface.get_clip()
        surface.set_clip(area)
        for y in range(area.top, area.bottom, 12):
            for x in range(area.left - 14 * (y // 12 % 2), area.right, 28):
                surface.fill(colors[1], (x, y, 27, 11))
        surface.set_clip(previous)
        pygame.draw.rect(surface, EDGE, area, 1)
    surface.fill((58, 46, 68), DIVIDER)
    surface.fill((147, 107, 130), (236, 28, 2, 132))
    _panel(surface, STAGE, (77, 35, 61), PINK)
    surface.fill((125, 54, 85), (18, 102, 157, 8))
    for i, x in enumerate(range(22, 173, 9)):
        surface.fill((AMBER, PINK, TEAL)[i % 3], (x, 105, 3, 2))
    for x, color in zip((27, 59, 91), (PINK, TEAL, AMBER)):
        surface.blit(tournament.cabinet(color, "continue", time=0.5), (x, 56))
    surface.blit(tournament.trophy(), (116, 51))
    label(surface, "ROSTER: 000", 147, 83, AMBER)
    for x, y, color in ((32, 132, AMBER), (49, 148, PINK), (96, 133, TEAL),
                        (163, 151, PINK), (180, 119, AMBER), (116, 144, PINK)):
        surface.fill(color, (x, y, 3, 2))
    surface.blit(tournament.bench(43), (17, 159))
    surface.blit(tournament.bench(43), (130, 159))
    _panel(surface, BENCH, (69, 78, 76), TEAL)
    for name in ("sync", "relay", "lever"):
        rect = CONSOLES[name]
        _panel(surface, rect, (32, 43, 59))
        surface.fill(TEAL if name == "sync" else AMBER, (rect.x + 5, rect.y + 5, 4, 2))
    for x, y, color in ((288, 92, (229, 145, 91)), (349, 87, (111, 191, 161))):
        pygame.draw.lines(surface, color, False, [(x, y), (x, 103), (x - 31, 103), (x - 31, 154)], 2)
    _panel(surface, pygame.Rect(267, 121, 32, 32), (69, 82, 96))
    for y in range(127, 149, 5):
        surface.fill((38, 49, 67), (272, y, 22, 2))
    _panel(surface, COAT_RACK, (97, 66, 57), AMBER)
    for x, color in ((44, (93, 150, 170)), (75, (169, 107, 137)), (102, (188, 128, 89))):
        pygame.draw.polygon(surface, color, [(x - 5, 216), (x + 5, 216), (x + 9, 231), (x - 9, 231)])
        surface.fill(WHITE, (x - 1, 214, 2, 2))
    for x, y in ((69, 119), (152, 119), (263, 114), (373, 110)):
        surface.fill((245, 204, 147), (x - 6, y, 12, 7))
        surface.fill((116, 75, 86), (x - 4, y + 2, 7, 1))
    surface.fill((53, 55, 79), (146, 245, 109, 39))
    surface.fill((80, 101, 118), (171, 254, 58, 29))
    for x in range(176, 228, 10):
        pygame.draw.line(surface, (109, 123, 139), (x, 259), (x - 7, 280))
    _panel(surface, CONSOLES["slot"], (87, 63, 69), AMBER)
    for x, text, color in ((119, "TOURNAMENT FLOOR", PINK), (315, "SERVICE WALK", TEAL)):
        label(surface, text, x, 10, color)
    # Camera, service handle and lost property also make the stations legible in the room.
    camera = pygame.Rect(125, 204, 17, 10)
    _panel(surface, camera, (77, 76, 103), (188, 148, 161))
    pygame.draw.circle(surface, TEAL, (camera.right - 4, camera.centery), 2)
    pygame.draw.line(surface, AMBER, (340, 124), (347, 115), 2)
    pygame.draw.circle(surface, WHITE, (347, 115), 2)
    surface.blit(tournament.popcorn(), (79, 153))
    label(surface, "EXIT FOYER", 300, 192, AMBER)
    label(surface, "COAT CHECK", 73, 239)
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
