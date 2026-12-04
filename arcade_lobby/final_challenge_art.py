"""Pixel art for the Project NEON control chamber."""
import math

import pygame

from settings import VIEW_H, VIEW_W
from ui import draw_text

INK = (35, 24, 39)
METAL = (106, 64, 77)
EDGE = (185, 126, 120)
TEAL = (145, 231, 200)
AMBER = (255, 191, 105)
WHITE = (255, 237, 212)
PROJECTOR = pygame.Rect(39, 84, 65, 40)
TERMINAL = pygame.Rect(161, 52, 78, 48)
POWER = pygame.Rect(296, 84, 65, 40)
DOOR = pygame.Rect(171, 263, 58, 22)
START = (200, 248)
FLOOR_ROUTE = ((112, 146), (157, 146), (157, 198), (284, 198))
PANEL_ROUTE = ((83, 111), (150, 111), (150, 164), (316, 164))

WOOD = (132, 82, 74)
WOOD_LIGHT = (192, 123, 92)
WALL = (74, 51, 70)
PANEL = (91, 63, 82)
FLOOR = ((112, 70, 67), (124, 78, 70), (137, 85, 72))
FOLIAGE = ((90, 149, 107), (125, 176, 113), (155, 192, 123))


def _lamp(surface, x):
    surface.fill((54, 34, 53), (x - 1, 23, 3, 12))
    pygame.draw.polygon(surface, (188, 116, 82), ((x - 7, 34), (x + 7, 34), (x + 12, 43), (x - 12, 43)))
    surface.fill(AMBER, (x - 10, 42, 20, 3))
    surface.fill(WHITE, (x - 5, 44, 10, 2))


def _plant(surface, x, y, pot):
    pygame.draw.ellipse(surface, (85, 54, 58), (x - 10, y + 5, 21, 5))
    pygame.draw.polygon(surface, pot, ((x - 8, y - 3), (x + 8, y - 3), (x + 5, y + 8), (x - 5, y + 8)))
    surface.fill((234, 166, 129), (x - 8, y - 4, 16, 2))
    for index, (dx, dy) in enumerate(((-10, -14), (8, -20), (-4, -24), (10, -12), (0, -16))):
        pygame.draw.line(surface, (70, 105, 76), (x, y - 4), (x + dx, y + dy), 2)
        pygame.draw.ellipse(surface, FOLIAGE[index % len(FOLIAGE)], (x + dx - 4, y + dy - 3, 9, 6))


def _rug(surface):
    rug = pygame.Rect(91, 133, 218, 92)
    surface.fill((89, 51, 68), rug.move(2, 3))
    surface.fill((117, 62, 87), rug)
    pygame.draw.rect(surface, (206, 143, 133), rug, 1)
    pygame.draw.rect(surface, (167, 99, 112), rug.inflate(-10, -10), 1)
    for y in range(142, 219, 12):
        for x in (107, 294):
            pygame.draw.polygon(surface, (163, 101, 117), ((x, y - 3), (x + 4, y), (x, y + 3), (x - 4, y)))
    for x in range(rug.left + 4, rug.right, 5):
        surface.fill((222, 166, 136), (x, rug.bottom, 1, 3))


def _console(surface, rect, label, accent):
    surface.fill((62, 39, 49), rect.move(3, 5))
    surface.fill(WOOD, rect)
    surface.fill(WOOD_LIGHT, (rect.x, rect.y, rect.w, 3))
    surface.fill((94, 55, 57), (rect.x + 1, rect.bottom - 13, rect.w - 2, 12))
    screen = pygame.Rect(rect.x + 7, rect.y + 6, rect.w - 14, rect.h - 20)
    surface.fill(accent, screen.inflate(4, 4))
    surface.fill((35, 33, 49), screen)
    for y in range(screen.top + 2, screen.bottom, 4):
        surface.fill((56, 51, 67), (screen.x + 2, y, screen.w - 4, 1))
    draw_text(surface, label, (rect.centerx, rect.bottom - 7), WHITE, anchor="center")


def room_surface():
    surface = pygame.Surface((VIEW_W, VIEW_H))
    surface.fill(INK)
    surface.fill(WALL, (13, 22, 374, 70))
    for x in range(14, 387, 26):
        surface.fill(PANEL, (x, 26, 23, 63))
        surface.fill((109, 74, 87), (x, 27, 1, 62))
    for row, y in enumerate(range(92, 281, 14)):
        for col, x in enumerate(range(-18 if row % 2 else 0, 388, 34)):
            left, right = max(x, 13), min(x + 33, 387)
            if left >= right:
                continue
            surface.fill(FLOOR[(row + col * 2) % len(FLOOR)], (left, y, right - left, min(13, 281 - y)))
            surface.fill((161, 101, 78), (left, y, right - left, 1))
    surface.fill(WOOD, (13, 88, 374, 5))
    surface.fill(WOOD_LIGHT, (13, 88, 374, 1))
    pygame.draw.rect(surface, WOOD, (13, 22, 374, 259), 2)

    # A string of lights frames the workstations on both sides of the main CRT.
    for start, end in ((22, 157), (243, 378)):
        points = [(x, 31 + round(9 * (1 - ((2 * (x - start) / (end - start)) - 1) ** 2)))
                  for x in range(start, end + 1, 5)]
        pygame.draw.lines(surface, (161, 107, 111), False, points)
        for index, (x, y) in enumerate(points[::4]):
            color = (AMBER, (232, 143, 165), TEAL)[index % 3]
            surface.fill(color, (x, y, 2, 3))
    glow = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    for x in (71, 329):
        for radius, opacity in ((41, 12), (31, 17), (21, 20)):
            light = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(light, (255, 173, 100, opacity), (radius, radius), radius)
            glow.blit(light, (x - radius, 51 - radius))
    surface.blit(glow, (0, 0))
    _lamp(surface, 71)
    _lamp(surface, 329)

    for x in (103, 246):
        surface.fill((56, 47, 72), (x, 49, 50, 27))
        pygame.draw.rect(surface, WOOD_LIGHT, (x, 49, 50, 27), 2)
        pygame.draw.circle(surface, (243, 197, 115), (x + 37, 58), 3)
        pygame.draw.polygon(surface, (111, 132, 135), ((x + 3, 73), (x + 15, 58), (x + 29, 73)))
        pygame.draw.polygon(surface, (142, 154, 137), ((x + 17, 73), (x + 30, 63), (x + 44, 73)))

    # The workroom doubles as a small screening room.
    for x in (153, 239):
        surface.fill((45, 38, 66), (x, 47, 8, 39))
        for offset in (1, 4, 7):
            surface.fill((120, 80, 119), (x + offset, 48, 1, 35))
    _rug(surface)
    screen = pygame.Rect(126, 148, 148, 65)
    surface.fill((86, 54, 77), screen)
    pygame.draw.rect(surface, (161, 104, 126), screen, 1)
    for x, y in (screen.topleft, screen.topright, screen.bottomleft, screen.bottomright):
        pygame.draw.line(surface, (219, 152, 132), (x - 3, y), (x + 3, y))
    pygame.draw.circle(surface, (133, 87, 113), screen.center, 15, 1)
    pygame.draw.circle(surface, (133, 87, 113), screen.center, 7, 1)
    _plant(surface, 25, 149, (186, 112, 125))
    _plant(surface, 372, 147, (180, 116, 82))
    _plant(surface, 26, 244, (112, 143, 147))
    _plant(surface, 373, 241, (183, 106, 116))

    draw_text(surface, "PROJECT NEON", (200, 8), AMBER, anchor="midtop")
    draw_text(surface, "CONTROL CHAMBER", (200, 29), WHITE, anchor="midtop")
    _console(surface, PROJECTOR, "MEMORY PROJECTOR", (143, 109, 151))
    _console(surface, TERMINAL, "SECURITY TERMINAL", (118, 159, 142))
    _console(surface, POWER, "POWER RELAY", (187, 135, 95))
    surface.fill(WOOD_LIGHT, DOOR)
    surface.fill((81, 46, 56), DOOR.inflate(-4, -4))
    draw_text(surface, "ARCADE", (200, 274), WHITE, anchor="center")
    return surface


def draw_status(surface, mapped, powered, opened):
    if mapped:
        pygame.draw.lines(surface, (52, 43, 65), False, FLOOR_ROUTE, 7)
        pygame.draw.lines(surface, TEAL if powered else (171, 169, 192), False, FLOOR_ROUTE, 2)
        for x, y in FLOOR_ROUTE[1:3]:
            pygame.draw.rect(surface, TEAL if powered else AMBER, (x - 4, y - 4, 8, 8), 1)
    for rect, active in ((PROJECTOR, mapped), (POWER, powered), (TERMINAL, opened), (DOOR, opened)):
        surface.fill(TEAL if active else AMBER, (rect.right - 9, rect.top + 4, 5, 2))


def draw_evidence(surface, key, x, y, collected):
    shadow = pygame.Rect(x - 10, y - 5, 21, 13)
    surface.fill(INK, shadow.move(1, 2))
    color = TEAL if collected else AMBER
    if key in ("opening", "crowd"):
        cover = (104, 111, 164) if key == "opening" else (76, 135, 121)
        surface.fill(cover, shadow)
        pygame.draw.rect(surface, color, shadow, 1)
        for dx in (-6, 0, 6):
            surface.fill(WHITE, (x + dx, y - 1, 2, 4))
    else:
        surface.fill((198, 154, 111) if key == "wiring" else (126, 139, 156), shadow)
        pygame.draw.rect(surface, color, shadow, 1)
        for dy in (-2, 1, 4):
            pygame.draw.line(surface, INK, (x - 6, y + dy), (x + 5, y + dy))


def draw_relay_board(surface, fields, positions, cursor, time):
    centers = (88, 200, 312)
    pygame.draw.line(surface, METAL, (58, 131), (343, 131), 6)
    pygame.draw.line(surface, (208, 126, 95), (58, 131), (343, 131))
    for i, (name, options) in enumerate(fields):
        x = centers[i]
        selected = i == cursor
        light = TEAL if selected else EDGE
        board = pygame.Rect(x - 46, 88, 92, 99)
        surface.fill((47, 39, 59), board)
        pygame.draw.rect(surface, light, board, 2 if selected else 1)
        draw_text(surface, name, (x, 95), WHITE, anchor="midtop")
        pygame.draw.circle(surface, (74, 57, 73), (x, 132), 20)
        pygame.draw.circle(surface, light, (x, 132), 20, 1)
        angle = (positions[i] - 1) * math.pi / 3
        end = (x + round(14 * math.sin(angle)), 132 - round(14 * math.cos(angle)))
        pygame.draw.line(surface, WHITE, (x, 132), end, 3)
        pygame.draw.circle(surface, AMBER if selected and int(time * 3) % 2 else light, (x, 132), 3)
        draw_text(surface, options[positions[i]], (x, 163), AMBER if selected else WHITE, anchor="midtop")


def draw_record_strip(surface, events, placed, selected):
    for i, name in enumerate(events):
        x = 68 + i * 66
        card = pygame.Rect(x - 31, 89, 62, 36)
        color = TEAL if i == selected else EDGE
        surface.fill((48, 40, 60) if i not in placed else INK, card)
        pygame.draw.rect(surface, color, card, 2 if i == selected else 1)
        draw_text(surface, name, (x, 107), WHITE if i not in placed else EDGE, anchor="center")
    pygame.draw.line(surface, METAL, (70, 157), (330, 157), 3)
    for i in range(3):
        x = 92 + i * 108
        pygame.draw.circle(surface, AMBER, (x, 157), 8)
        draw_text(surface, str(i + 1), (x, 157), INK, anchor="center")
        label = events[placed[i]] if i < len(placed) else "EMPTY SLOT"
        draw_text(surface, label, (x, 174), TEAL if i < len(placed) else EDGE, anchor="midtop")


def draw_memory_replay(surface, beat, elapsed):
    """Animate the recovered CCTV even while the dialogue waits for input."""
    frame = pygame.Rect(36, 82, 328, 153)
    surface.fill((24, 32, 50), frame)
    pygame.draw.rect(surface, (98, 139, 158), frame, 2)
    timestamp, caption = (("18:42", "TOURNAMENT START"), ("22:07", "LAST MATCH ENDS"),
                          ("22:11", "EXIT SEALED"))[beat]
    pygame.draw.circle(surface, (244, 113, 112) if elapsed % 0.9 < 0.65 else EDGE, (49, 98), 2)
    draw_text(surface, f"REC   {timestamp}", (58, 94), AMBER)
    draw_text(surface, caption, (200, 218), WHITE, anchor="midtop")
    surface.fill((37, 48, 66), (45, 193, 309, 15))
    for i, x in enumerate((68, 110, 152)):
        lit = beat == 0 or (beat == 1 and elapsed < 0.7 + 0.28 * i)
        surface.fill((58, 69, 101), (x, 129, 29, 62))
        surface.fill((22, 30, 47), (x + 5, 135, 19, 19))
        if lit:
            color = (TEAL, AMBER, (211, 139, 207))[i]
            pygame.draw.rect(surface, color, (x + 6, 136, 17, 17), 1)
            surface.fill(color, (x + 7 + int(elapsed * 18 + i * 3) % 12, 142, 3, 3))
        surface.fill(METAL, (x + 4, 159, 21, 4))
    door = pygame.Rect(282, 123, 55, 72)
    pygame.draw.rect(surface, (104, 149, 165), door, 2)
    inner = door.inflate(-4, -4)
    surface.fill((66, 90, 110), inner)
    if beat == 2:
        shut = round(inner.height * min(elapsed / 1.35, 1.0))
        surface.fill((80, 89, 116), (inner.x, inner.y, inner.w, shut))
        if shut:
            surface.fill((218, 124, 101), (inner.x, inner.y + shut - 2, inner.w, 2))
    else:
        surface.fill(TEAL, (inner.centerx - 5, inner.y + 5, 10, 2))
    for i in range(4 if beat == 0 else 3 if beat == 1 else 1):
        progress = max(0, min(1, (elapsed - i * 0.24) / 2.0))
        start = (186 + i * 18) if beat == 0 else (184 + i * 18) if beat == 1 else 245
        end = (88 + i * 36) if beat == 0 else 313 if beat == 1 else 271
        if beat == 1 and progress == 1:
            continue
        x = round(start + (end - start) * progress)
        y = 182 + i % 2 * 9 - (int(elapsed * 9) % 2 if progress < 1 else 0)
        coat = ((141, 179, 193), (198, 133, 166), (205, 172, 122), (135, 160, 182))[i]
        surface.fill((220, 198, 181), (x - 2, y - 8, 5, 4))
        surface.fill(coat, (x - 3, y - 4, 7, 6))
        surface.fill((19, 27, 43), (x - 3, y + 2, 2, 3))
        surface.fill((19, 27, 43), (x + 2, y + 2, 2, 3))
    scan_y = 111 + int(elapsed * 43) % 95
    pygame.draw.line(surface, (65, 77, 100), (46, scan_y), (354, scan_y))
