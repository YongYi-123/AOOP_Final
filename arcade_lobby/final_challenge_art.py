"""Pixel art for the Project NEON control chamber."""
import pygame

from settings import VIEW_H, VIEW_W
from ui import draw_text

INK = (12, 21, 32)
METAL = (53, 76, 86)
EDGE = (86, 123, 131)
TEAL = (139, 218, 197)
AMBER = (239, 183, 105)
WHITE = (218, 231, 224)
PROJECTOR = pygame.Rect(39, 84, 65, 40)
TERMINAL = pygame.Rect(161, 52, 78, 48)
POWER = pygame.Rect(296, 84, 65, 40)
DOOR = pygame.Rect(171, 263, 58, 28)
START = (200, 248)
FLOOR_ROUTE = ((112, 146), (157, 146), (157, 198), (284, 198))
PANEL_ROUTE = ((83, 111), (150, 111), (150, 164), (316, 164))


def room_surface():
    surface = pygame.Surface((VIEW_W, VIEW_H))
    surface.fill(INK)
    surface.fill((27, 41, 52), (13, 22, 374, 259))
    surface.fill((36, 51, 60), (13, 22, 374, 72))
    for y in range(96, 278, 16):
        pygame.draw.line(surface, (44, 61, 70), (14, y), (385, y))
        for x in range(29 + (y // 16 % 2) * 18, 385, 36):
            pygame.draw.line(surface, (44, 61, 70), (x, y), (x, y + 15))
    # A service trench runs down either side, outside the walking lane.
    for x in (16, 370):
        surface.fill((18, 31, 41), (x, 96, 14, 160))
        surface.fill(EDGE, (x + 2, 98, 1, 156))
        for y in range(102, 252, 10):
            surface.fill(METAL, (x + 4, y, 8, 2))
    # Buried conduits tie the three physical consoles into the back wall.
    for x, bend in ((71, 126), (329, 275)):
        pygame.draw.lines(surface, (16, 29, 39), False, [(x, 86), (x, 67), (bend, 67), (bend, 56), (200, 56)], 5)
        pygame.draw.lines(surface, EDGE, False, [(x, 86), (x, 67), (bend, 67), (bend, 56), (200, 56)])
    for x in (36, 307):
        bay = pygame.Rect(x, 34, 58, 23)
        surface.fill((23, 36, 45), bay)
        pygame.draw.rect(surface, METAL, bay, 1)
        for offset in (5, 12, 19, 26, 33, 40, 47):
            surface.fill((40, 59, 68), (x + offset, 39, 3, 13))
        surface.fill((110, 135, 115), (bay.right - 7, bay.top + 4, 3, 2))
    pygame.draw.rect(surface, METAL, (13, 22, 374, 259), 2)
    pygame.draw.line(surface, EDGE, (13, 91), (386, 91))
    for x in (19, 120, 251, 373):
        surface.fill((24, 34, 42), (x, 25, 8, 65))
        surface.fill(EDGE, (x + 1, 31, 2, 51))
        surface.fill((43, 68, 73), (x + 4, 35, 2, 42))
    draw_text(surface, "PROJECT NEON", (200, 8), TEAL, anchor="midtop")
    draw_text(surface, "CONTROL CHAMBER", (200, 28), WHITE, anchor="midtop")
    for rect, label in ((PROJECTOR, "MAP PROJECTOR"), (POWER, "POWER RELAY"), (TERMINAL, "RETURN CONTROL")):
        surface.fill(INK, rect.move(3, 5))
        surface.fill(METAL, rect)
        pygame.draw.rect(surface, EDGE, rect, 1)
        surface.fill(INK, rect.inflate(-10, -14).move(0, -2))
        for y in range(rect.top + 9, rect.bottom - 8, 4):
            surface.fill((29, 51, 59), (rect.left + 8, y, rect.width - 16, 1))
        draw_text(surface, label, (rect.centerx, rect.bottom - 7), WHITE, anchor="center")
    # Track marks toward the lower hatch frame the entry without revealing the map.
    for x in (157, 239):
        for y in range(234, 270, 7):
            pygame.draw.line(surface, (90, 87, 67), (x, y), (x + 4, y + 3))
    surface.fill(METAL, DOOR)
    pygame.draw.rect(surface, EDGE, DOOR, 1)
    surface.fill(INK, DOOR.inflate(-12, -6))
    draw_text(surface, "ARCADE", (200, 276), WHITE, anchor="center")
    return surface


def draw_status(surface, mapped, powered, opened):
    if mapped:
        pygame.draw.lines(surface, (25, 46, 53), False, FLOOR_ROUTE, 9)
        pygame.draw.lines(surface, TEAL if powered else EDGE, False, FLOOR_ROUTE, 2)
        for point in FLOOR_ROUTE[1:3]:
            pygame.draw.rect(surface, TEAL if powered else AMBER, pygame.Rect(0, 0, 8, 8).move(point[0] - 4, point[1] - 4), 1)
    for rect, active in ((PROJECTOR, mapped), (POWER, powered), (TERMINAL, opened), (DOOR, opened)):
        surface.fill(TEAL if active else AMBER, (rect.right - 9, rect.top + 4, 5, 2))
