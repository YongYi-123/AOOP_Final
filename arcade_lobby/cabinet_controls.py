"""Shared keyboard reference for the arcade's embedded games."""
from dataclasses import dataclass

import pygame

from scene_base import BaseScene
from settings import BACK_KEYS, CONFIRM_KEYS, Col, VIEW_W
from ui import draw_text, neon_panel, wrap_text


CONTROL_GUIDE_KEY = pygame.K_F2


@dataclass(frozen=True)
class CabinetGuide:
    confirm: str
    pause: str
    return_to_arcade: str
    restart: str
    actions: str

    def rows(self) -> tuple[tuple[str, str], ...]:
        return (
            ("CONFIRM", self.confirm),
            ("PAUSE", self.pause),
            ("RETURN TO ARCADE", self.return_to_arcade),
            ("RESTART", self.restart),
            ("PLAY", self.actions),
        )


# Rows are confirm, pause, return, restart, and the cabinet's own actions.
GUIDES = {
    "retro_racer": CabinetGuide(
        "E / ENTER", "I / P / ESC during a race", "Pause, then Q",
        "E / ENTER after the result, or BACKSPACE to mode select",
        "W / UP accelerate, S / DOWN brake, A/D or arrows steer. SPACE uses an item."),
    "puzzle_drop": CabinetGuide(
        "E / ENTER", "I / P / ESC while playing", "Choose RETURN TO LOBBY",
        "Choose RESTART from pause or PLAY AGAIN after the result",
        "WASD / arrows move. F toggles reduced effects."),
    "pixel_volleyball": CabinetGuide(
        "E / ENTER", "I / P", "ESC", "BACKSPACE or E / ENTER after the result",
        "A/D or arrows move, W / UP jumps, SPACE smashes."),
    "cat_minesweeper": CabinetGuide(
        "E / ENTER places a cat", "I / P", "ESC", "BACKSPACE",
        "WASD / arrows move. SPACE marks, U undoes, C clears marks. Click or double-click on the board."),
    "galaxy_defender": CabinetGuide(
        "E / ENTER", "I / P / ESC while playing", "Choose RETURN TO LOBBY",
        "Choose RESTART from pause or RETRY after the result",
        "A/D or arrows move, SPACE fires. F toggles reduced effects."),
    "puzzle_maze": CabinetGuide(
        "E / ENTER in menus; E interacts", "ESC / I", "Choose RETURN TO ARCADE",
        "R resets the room; choose NEW EXPEDITION for a fresh run",
        "WASD / arrows move, J attacks, B places a bomb, TAB opens the map."),
    "neon_brawl": CabinetGuide(
        "ENTER / SPACE", "ESC during combat", "Choose END RUN / RETURN from pause, or ESC on the title",
        "Return to the arcade and reopen the cabinet",
        "WASD / arrows move. J light, K heavy, L jump, U special, I dodge, E pickup."),
    "chance": CabinetGuide(
        "E / ENTER starts a round", "F2 opens this guide", "ESC",
        "E / ENTER after settlement starts a paid round",
        "Follow the cabinet's prompts for the current round."),
    "neon21": CabinetGuide(
        "E / ENTER deals or advances", "F2 opens this guide",
        "ESC; confirm by pressing again during a hand",
        "E / ENTER after settlement opens the next wager",
        "LEFT/RIGHT adjust wager or hit/stand. UP doubles during play."),
    "coin_pusher": CabinetGuide(
        "E / ENTER drops a coin", "I / P", "ESC", "Return to the cabinet for another visit",
        "A/D or arrows aim. Each drop uses a token."),
    "pinball": CabinetGuide(
        "E / ENTER starts or launches", "I / P", "ESC; press again to confirm during play",
        "Start again from the result screen",
        "A/D or arrows control flippers. Hold and release SPACE to launch."),
    "claw": CabinetGuide(
        "E / ENTER starts or drops", "F2 opens this guide", "ESC", "Start again after the result",
        "A/D or arrows move the claw."),
    "capsule": CabinetGuide(
        "E / ENTER pulls a capsule", "F2 opens this guide", "ESC", "Pull again after the reveal",
        "UP/DOWN scroll the prize list."),
}


class CabinetControlsScene(BaseScene):
    """A single help card that pauses the covered cabinet via the scene stack."""

    def __init__(self, game, cabinet, guide: CabinetGuide):
        super().__init__(game)
        self.cabinet = cabinet
        self.guide = guide

    def handle_event(self, event):
        if event.type in (pygame.KEYUP, pygame.WINDOWFOCUSLOST):
            self.cabinet.handle_event(event)
        elif event.type == pygame.KEYDOWN and not getattr(event, "repeat", False):
            if event.key in (*BACK_KEYS, *CONFIRM_KEYS, CONTROL_GUIDE_KEY):
                self.game.scenes.pop(fade=False)

    def draw(self, surface):
        surface.fill(Col.OUTLINE)
        surface.blit(neon_panel(368, 268, Col.CYAN, Col.MAGENTA), (16, 16))
        draw_text(surface, "CABINET CONTROLS", (VIEW_W // 2, 34), Col.YELLOW, 2, "midtop")
        y = 61
        for label, value in self.guide.rows():
            draw_text(surface, label, (36, y), Col.CYAN)
            y += 11
            for line in wrap_text(value.upper(), 328):
                draw_text(surface, line, (36, y), Col.TEXT)
                y += 10
            y += 9
        draw_text(surface, "F2 / ESC / ENTER  BACK TO CABINET", (VIEW_W // 2, 259), Col.TEXT_MUTED,
                  anchor="midtop")
