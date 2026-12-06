"""ARCADE FLOOR: the main gameplay room, left of HOME.

Rows of cabinets under strong cyan / magenta light, with each machine's
high score on a little LED plate above it. The machines come from
arcade_layout.py (data-driven), so adding a game never touches this file.
Tokens are spent here; the payment flow lives in BaseRoomScene.
"""
import pygame

from arcade_layout import ArcadeLayout
from broken_cabinet import SLOT as BROKEN_SLOT, BrokenCatCade
from backdrop import (AmbientAnimator, BackgroundRenderer, DustMotes,
                      LightingOverlay, NeonLight, Scanlines, StringLights, neon_tube)
from font import get_font
from gfx import scale_color, shade
from lofi_props import make_stool
from machine import IdleCabinet
from stations import Seat
from vending_machine import VendingMachine
from room_art import FloorStrips, HubBackdrop
from room_scene import BaseRoomScene, RoomExit
from settings import FLOOR_TOP, Col, VIEW_H, VIEW_W

SIGN_POS = (308, 8)             # clear of the high-score plate above the fifth cabinet


def _poster(size, border, fill, title, accent):
    s = pygame.Surface(size)
    s.fill(border)
    s.fill(fill, (1, 1, size[0] - 2, size[1] - 2))
    font = get_font()
    s.blit(font.render(title, accent), ((size[0] - font.size(title)[0]) // 2, 4))
    s.fill(scale_color(accent, 0.5), (3, 13, size[0] - 6, 1))
    s.fill(accent, (size[0] // 2 - 4, 17, 8, 6))              # a chunky pixel mascot
    s.fill(fill, (size[0] // 2 - 2, 19, 1, 2))
    s.fill(fill, (size[0] // 2 + 1, 19, 1, 2))
    return s


class ArcadeBackdropArt(HubBackdrop):
    """Posters on the free wall space and the neon ARCADE sign's mount."""

    def paint_room(self, surf):
        surf.blit(_poster((26, 30), (255, 70, 200), (28, 16, 60), "GO!", (255, 214, 90)), (212, 8))
        surf.blit(_poster((26, 30), (80, 240, 255), (16, 20, 60), "1UP", (90, 255, 150)), (262, 8))
        for x in (308, 330, 352, 374):                         # chase-light bulbs under the sign
            surf.fill((120, 60, 110), (x, 25, 2, 1))


class HighScorePlates:
    """A small LED plate above each machine: best score of the profile here (LOCAL BEST),
    with whose score it is (name over score). Re-rendered only when it changes.
    With nobody having scored, it shows dashes and no name."""
    W, H = 52, 18

    def __init__(self, machines, profile):
        """profile: the playing PlayerProfile (a one-item list is accepted too)."""
        self.machines = machines
        self.profiles = list(profile) if isinstance(profile, (list, tuple)) else [profile]
        self._cache = {}

    def best(self, game_id):
        """(score, owner display name) of the best score among the profiles present."""
        top = max(self.profiles, key=lambda p: p.high_score(game_id))
        score = top.high_score(game_id)
        return score, (top.display_name or "PLAYER").upper() if score else ""

    def _plate(self, machine, score, owner):
        key = (machine.game_id, score, owner)
        plate = self._cache.get(key)
        if plate is None:
            plate = pygame.Surface((self.W, self.H))
            plate.fill((8, 4, 18))
            pygame.draw.rect(plate, scale_color(machine.neon, 0.8), plate.get_rect(), 1)
            font = get_font()
            name = font.render(owner[:8] if owner else "LOCAL", scale_color(machine.accent, 0.7))
            text = f"{score:05d}" if score else "-----"
            digits = font.render(text, shade(machine.accent, 0.2) if score else
                                 scale_color(machine.accent, 0.45))
            plate.blit(name, ((self.W - name.get_width()) // 2, 2))
            plate.blit(digits, ((self.W - digits.get_width()) // 2, 10))
            self._cache[key] = plate
        return plate

    def draw(self, surf):
        clearance = max((m.art["pad"] for m in self.machines), default=0)    # cat ears, the racer's wing
        for m in self.machines:
            plate = self._plate(m, *self.best(m.game_id))
            surf.blit(plate, (m.rect.centerx - plate.get_width() // 2,
                              m.rect.y - self.H - 4 - clearance))        # one row of plates above every top


class ArcadeFloorScene(BaseRoomScene):
    room_id = "arcade_floor"
    ambience_mix = {"machine_hum": 0.2, "arcade_buzz": 0.14}
    exits = (RoomExit("right", "home", "left"),)
    cat_spots = {
        "pixel": ((120, 124), (250, 124), (324, 196), (330, 244)),   # curious: patrols the corridor
        "dash": ((165, 240), (250, 226), (206, 166)),                # playful: hops around the stools
        "pepper": ((352, 124), (336, 152)),                          # grumpy: guards the vending corner
    }
    action_hint = "PLAY"
    music_id = "lobby"
    hint_rows = (
        [("MOVE: WASD", Col.TEXT)],
        [("E/ENTER :", Col.TEXT), ("PLAY", Col.YELLOW)],
        [("I :", Col.TEXT), ("BAG", Col.YELLOW), ("  T :", Col.TEXT), ("WAVE", Col.YELLOW)],
        [("F2 :", Col.YELLOW), ("CABINET HELP", Col.TEXT)],
    )

    def __init__(self, game, hub):
        self.layout = ArcadeLayout.from_settings()
        super().__init__(game, hub)
        self.plates = HighScorePlates(self.machines, self.session.profiles)

    # ------------------------------------------------------------ building
    def build_machines(self):
        return self.layout.build_machines()

    def build_props(self):
        stool = make_stool()
        vend = VendingMachine((332, 32), (333, FLOOR_TOP, 30, 26))
        stools = [Seat(stool, (x, 184), (x + 1, 192, 12, 5)) for x in (123, 207, 291)]
        # the SOON cabinet of one free island slot is the BROKEN CAT-CADE (same spot, same footprint)
        idle = [IdleCabinet(pos) for name, pos in self.layout.free_slots().items() if name != BROKEN_SLOT]
        broken = BrokenCatCade(self.layout.slots[BROKEN_SLOT])
        return idle + [broken, vend, self.make_miao()] + stools

    def build_renderer(self):
        style = self.style
        backdrop = ArcadeBackdropArt((VIEW_W, VIEW_H), self.theme, {"right": ("HOME", (190, 150, 255))},
                                     style)
        animator = AmbientAnimator()
        font = get_font()
        sign = neon_tube(font.render("ARCADE", (255, 255, 255), 2), (200, 252, 255), (60, 200, 235))
        animator.add(NeonLight(sign, SIGN_POS, Col.CYAN, spread=8, strength=style.strength(0.55), speed=0.9,
                               depth=0.2, flicker=(9.0, ((7.2, 7.3, 0.4), (7.5, 7.65, 0.5)))), "overlay")
        animator.add(FloorStrips([
            (pygame.Rect(30, 118, 340, 1), Col.CYAN),
            (pygame.Rect(30, 123, 340, 1), Col.MAGENTA),
            (pygame.Rect(24, 270, 352, 1), Col.MAGENTA),
        ], gain=style.palette.glow), "wall")
        animator.add(StringLights(20, VIEW_W - 20, 2, span=60, sag=3,
                                  colors=((255, 70, 200), (80, 240, 255), (255, 214, 90))), "overlay")
        animator.add(DustMotes((30, 70, 340, 200), count=12), "overlay")
        animator.add(Scanlines((VIEW_W, VIEW_H), alpha=style.scanline_alpha(22)), "overlay")
        pools = [((m.rect.centerx, m.rect.bottom + 14), 36,
                  style.light(scale_color(m.neon, 0.16)), 0.5) for m in self.machines]
        pools += [((200, 170), 150, style.light((10, 6, 30)), 0.7),
                  ((340, 120), 40, style.light((6, 24, 30)), 0.6)]
        lighting = LightingOverlay((VIEW_W, VIEW_H), edge=self.theme.light_edge,
                                   center=self.theme.light_center, pools=pools)
        return BackgroundRenderer(backdrop, animator, lighting)

    # ------------------------------------------------------------ drawing
    def draw_under_sprites(self, surf):
        self.plates.draw(surf)
