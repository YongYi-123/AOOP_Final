"""Pixel-font save status and exit confirmation drawn over the current frame."""
import pygame

from font import get_font
from settings import VIEW_H, Col
from ui import dim_screen


def draw_save_status(surface, leaving=None):
    scale = max(1, surface.get_height() // VIEW_H)
    font = get_font()
    if leaving:
        dim_screen(surface, 140)
        lines = ["PROGRESS NOT SAVED", "F12 RETRY SAVE", "ENTER LEAVE WITHOUT SAVING"]
        if leaving != "settled":
            lines.append("ESC KEEP PLAYING")
        box = pygame.Rect(0, 0, 232 * scale, (24 + 12 * len(lines)) * scale)
        box.center = surface.get_rect().center
        y = box.top + 12 * scale
    else:
        lines = ["SAVE FAILED   F12 RETRY"]
        box = pygame.Rect(0, 0, 156 * scale, 15 * scale)
        box.midtop = (surface.get_width() // 2, 3 * scale)
        y = box.top + 4 * scale
    surface.fill((17, 11, 31), box)
    pygame.draw.rect(surface, Col.YELLOW, box, scale)
    for index, line in enumerate(lines):
        image = font.render_glow(line, Col.YELLOW if index == 0 else Col.TEXT,
                                 (61, 28, 51), scale=scale)
        surface.blit(image, image.get_rect(midtop=(box.centerx, y)))
        y += 12 * scale
