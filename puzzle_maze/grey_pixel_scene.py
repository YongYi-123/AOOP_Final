"""Grey Pixel artwork shared by the archive, pickup sequence and preview."""
import math

import pygame


INK = (12, 20, 30)
GRID = (31, 51, 61)
EDGE = (69, 118, 123)
SIGNAL = (130, 211, 195)
SILVER = (176, 190, 200)
LIGHT = (233, 240, 235)
GOLD = (243, 204, 131)

# Stair-stepped corners and a dark lower edge keep the pixel square readable
# both on the archive floor and enlarged in the recovery screen.
PIXEL = (
    ".HHHHH.",
    "HLSSSSH",
    "HSSSSSH",
    "HSSMSSH",
    "HSSSSSD",
    "DSSSSDD",
    ".DDDDD.",
)
PIXEL_COLORS = {
    "H": (98, 125, 138),
    "L": LIGHT,
    "S": SILVER,
    "M": (145, 162, 173),
    "D": (65, 81, 96),
}


def draw_pixel(surface, center, scale=1):
    x, y = (coordinate - len(PIXEL) * scale // 2 for coordinate in center)
    for row, cells in enumerate(PIXEL):
        for column, cell in enumerate(cells):
            if cell in PIXEL_COLORS:
                surface.fill(PIXEL_COLORS[cell], (x + column * scale, y + row * scale, scale, scale))


class GreyPixelReveal:
    duration = 5.8
    recovered_at = 2.2

    def __init__(self):
        self.time = 0.0

    def update(self, dt):
        self.time = min(self.duration, self.time + max(0, dt))
        return self.time >= self.duration

    def draw(self, renderer):
        surface = renderer.surface
        renderer.ui.clear()
        surface.fill(INK)
        time = self.time
        recovered = time >= self.recovered_at

        pygame.draw.rect(surface, EDGE, (10, 10, 300, 220), 1)
        surface.fill((19, 34, 46), (11, 11, 298, 32))
        surface.fill((16, 29, 41), (20, 48, 280, 92))
        for x in range(30, 300, 10):
            pygame.draw.line(surface, GRID, (x, 50), (x, 137))
        for y in range(53, 140, 8):
            pygame.draw.line(surface, GRID, (22, y), (297, y))

        center = (160, 94)
        progress = min(time / self.recovered_at, 1.0)
        span = round(39 - 11 * progress)
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            x, y = center[0] + dx * span, center[1] + dy * span
            pygame.draw.lines(surface, SIGNAL if recovered else EDGE, False,
                              [(x - dx * 8, y), (x, y), (x, y - dy * 8)])
        if not recovered:
            scan_y = 53 + round(progress * 80)
            pygame.draw.line(surface, (58, 100, 107), (22, scan_y), (297, scan_y))
        draw_pixel(surface, center, 2 + int(progress * 3))

        for index in range(8):
            angle = index * math.tau / 8 + time * 0.28
            distance = 37 + 3 * math.sin(time * 2 + index)
            x = round(center[0] + math.cos(angle) * distance)
            y = round(center[1] + math.sin(angle) * distance)
            surface.fill(EDGE if index % 2 else SIGNAL, (x, y, 2, 2))

        renderer.centered_text("SECRET ITEM 03 / 03" if recovered else "MAP BOUNDARY ANOMALY",
                               21, SIGNAL, max_width=270)
        if recovered:
            renderer.centered_text("GREY PIXEL", 147, GOLD, max_width=260)
            renderer.centered_text("ORIGINAL MAP RESTORED", 168, LIGHT, max_width=270)
            renderer.centered_text("EAST PASSAGE OPEN", 186, SIGNAL, max_width=270)
        else:
            renderer.centered_text("RESTORING MAP DATA...", 155, LIGHT, max_width=270)
            surface.fill(GRID, (98, 183, 124, 3))
            surface.fill(SIGNAL, (98, 183, round(progress * 124), 3))

        pygame.draw.line(surface, EDGE, (20, 205), (299, 205))
        renderer.centered_text("ENTER / SPACE: CONTINUE" if recovered else "ENTER / SPACE: SKIP",
                               213, LIGHT, max_width=274, small=True)
