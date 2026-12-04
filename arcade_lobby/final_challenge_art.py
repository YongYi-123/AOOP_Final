"""Pixel art for the Project NEON control chamber."""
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

    _rug(surface)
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


def draw_memory_replay(surface, beat):
    """A cold security recording over the room's warm present-day palette."""
    frame = pygame.Rect(44, 82, 312, 152)
    surface.fill((26, 37, 52), frame)
    pygame.draw.rect(surface, (98, 139, 158), frame, 2)
    now = (("18:42", "TOURNAMENT START"), ("22:07", "LAST MATCH ENDS"),
           ("22:11", "EXIT SEALED"))[beat]
    draw_text(surface, "REC   " + now[0], (56, 94), AMBER)
    draw_text(surface, now[1], (200, 216), WHITE, anchor="midtop")
    for x in (69, 110, 151):
        pygame.draw.rect(surface, (57, 76, 100), (x, 129, 30, 59))
        pygame.draw.rect(surface, TEAL if beat < 2 else (75, 92, 110), (x + 5, 135, 20, 16), 1)
    door = pygame.Rect(265, 128, 62, 69)
    pygame.draw.rect(surface, (100, 155, 161), door, 2)
    if beat == 2:
        surface.fill((72, 87, 110), door.inflate(-4, -4))
        pygame.draw.line(surface, AMBER, door.midtop, door.midbottom)
    for i in range((5, 3, 1)[beat]):
        x = (195 if beat == 0 else 226) + i * 9
        pygame.draw.circle(surface, (152, 174, 189), (x, 167 + i % 2 * 8), 3)
        surface.fill((123, 143, 169), (x - 2, 170 + i % 2 * 8, 5, 9))
