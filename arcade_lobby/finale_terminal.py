"""THE LOST SIGNAL, the Legacy Terminal's final page: the restoration interface.

Reached from the terminal's fourth row (legacy_terminal.py shows it once all three Secret Items and Secret Trials are done).
What it shows depends only on the saved finale stage (QuestManager.finale_stage):

    stage 1   SECRET ARTIFACTS 3/3, MEMORY FRAGMENTS 3/3, HUMAN CONSENT VERIFIED, SYSTEM INTEGRITY UNSTABLE,
              ORIGINAL DIRECTIVE RECOVERABLE, [ RESTORE CORE ], ONE ARCHIVED MESSAGE DETECTED.   -> the restoration (parts A + B)
    stage 2   CORE is back, SYSTEM INTEGRITY STABLE, [ PLAY ARCHIVED MESSAGE ]                   -> part B
    stage 3+  the same page, restored: replay the message or the restoration; once the arcade is open CORE greets the
              player (WELCOME BACK, PLAYER ...). Replays change nothing that was saved.

No Tokens, Tickets, passwords or puzzles stand in the way: the page only needs what the story already holds.
"""
import math

import pygame

import finale_art as FA
import finale_script as FS
from font import get_font
from gfx import scale_color
from legacy_terminal import GREEN, SOFT_MAGENTA, YELLOW, _backdrop, _crt
from menu_kit import MenuScene
from settings import VIEW_H, VIEW_W, Col
from story_dialogue import solid_panel
from ui import draw_text

CYAN = Col.CYAN
UNSTABLE = (255, 150, 110)


class LostSignalTerminal(MenuScene):
    title = "THE LOST SIGNAL"
    accent = CYAN
    music_duck = 0.3

    def __init__(self, game, owner):
        super().__init__(game, owner)
        self.manager = game.hub.story.manager
        self.index = 0
        self.confirm_label = owner.controls.label("interact") or "ENTER"
        self.hints = ("UP/DOWN", "SELECT", "BACK")

    # ------------------------------------------------------------ what can be chosen
    @property
    def stage(self):
        return self.manager.finale_stage

    def options(self):
        """[(label, action)] for this stage."""
        stage = self.stage
        if stage == 1:
            return [(f"[ {FS.RESTORE_BUTTON} ]", "restore")]
        if stage == 2:
            return [("[ PLAY ARCHIVED MESSAGE ]", "message")]
        return [("[ PLAY ARCHIVED MESSAGE ]", "replay_message"), ("[ REPLAY CORE RESTORATION ]", "replay_restore"),
                ("[ BACK ]", "back")]

    def on_action(self, action):
        opts = self.options()
        if action == "back":
            self.play("cancel")
            self.close()
        elif action in ("up", "left"):
            self.index = (self.index - 1) % len(opts)
            self.play("vend_select")
        elif action in ("down", "right"):
            self.index = (self.index + 1) % len(opts)
            self.play("vend_select")
        elif action == "interact":
            self.choose(opts[self.index][1])

    def choose(self, what):
        from finale_scene import LostSignalScene
        scenes = self.game.scenes
        if what == "restore":
            scenes.push(LostSignalScene(self.game, self.owner, mode="full"))
        elif what == "message":
            scenes.push(LostSignalScene(self.game, self.owner, mode="message"))
        elif what == "replay_message":
            scenes.push(LostSignalScene(self.game, self.owner, mode="message", first=False))
        elif what == "replay_restore":
            scenes.push(LostSignalScene(self.game, self.owner, mode="restore", first=False))
        elif what == "back":
            self.close()

    # ------------------------------------------------------------ drawing
    def draw(self, surf):
        surf.blit(_backdrop(), (0, 0))
        t = self.time
        stage = self.stage
        restored = stage >= 2
        title_color = scale_color(Col.YELLOW, 0.8 + 0.2 * math.sin(t * 2))
        draw_text(surf, FS.TERMINAL_OPTION, (VIEW_W // 2, 14), title_color, 2, "midtop", glow=scale_color(Col.YELLOW, 0.3))
        surf.fill(scale_color(CYAN, 0.5), (16, 34, VIEW_W - 32, 1))
        self._emblem(surf, t, restored)
        self._rows(surf, t, restored)
        self._notes(surf, t, restored)
        self._buttons(surf, t)
        draw_text(surf, f"[{self.confirm_label}] SELECT      [ESC] BACK", (VIEW_W // 2, VIEW_H - 26),
                  scale_color(CYAN, 0.9), anchor="midtop")
        surf.blit(_crt(), (0, 0))

    def _rows(self, surf, t, restored):
        rows = list(FS.RESTORE_ROWS)
        if restored:
            rows[3] = ("SYSTEM INTEGRITY", "STABLE")
        font = get_font()
        x, y = 22, 48
        for i, (label, value) in enumerate(rows):
            appear = min(1.0, max(0.0, (t - 0.25 * i) / 0.4))
            if appear <= 0:
                continue
            color = GREEN if value in ("3/3", "VERIFIED", "STABLE") else UNSTABLE
            if value == "UNSTABLE" and int(t * 3) % 5 == 0:
                color = Col.YELLOW
            c = tuple(int(v * appear) for v in Col.TEXT)
            draw_text(surf, label, (x, y), c)
            lw = font.size(label)[0]
            dots = "." * max(2, (190 - lw - font.size(value)[0]) // 3)
            draw_text(surf, dots, (x + lw + 4, y), scale_color(Col.TEXT_MUTED, 0.7 * appear))
            draw_text(surf, value, (x + 196, y), tuple(int(v * appear) for v in color), anchor="topright")
            y += 14

    def _notes(self, surf, t, restored):
        y = 112
        if not restored:
            draw_text(surf, FS.RESTORE_NOTES[0], (22, y), scale_color(CYAN, 0.9 + 0.1 * math.sin(t * 2)))
        else:
            draw_text(surf, "ORIGINAL DIRECTIVE RESTORED", (22, y), GREEN)
        y += 14
        if self.stage <= 2:
            note = FS.RESTORE_NOTES[1]
            draw_text(surf, note, (22, y), scale_color(YELLOW, 0.8 + 0.2 * math.sin(t * 3.0)))
        elif self.stage >= 5:
            draw_text(surf, "THE ARCADE IS OPEN.", (22, y), GREEN)
        else:
            draw_text(surf, "THE DOORS ARE WAITING.", (22, y), GREEN)
        if self.stage >= 5:                                       # CORE, afterwards
            panel = pygame.Rect(16, 138, VIEW_W - 32, 38)
            surf.blit(solid_panel(panel.w, panel.h, scale_color(FA.CYAN, 0.6), None, 235), panel.topleft)
            lines = FS.CORE_POSTGAME_TEXT
            shown = int(t * 34)
            y2 = panel.y + 6
            for line in lines:
                part = line[:max(0, shown)]
                shown -= len(line) + 6
                if part:
                    draw_text(surf, part, (panel.x + 8, y2), FA.CYAN)
                y2 += 10

    def _buttons(self, surf, t):
        opts = self.options()
        base = 188 if self.stage < 5 else 184
        for i, (label, _what) in enumerate(opts):
            y = base + i * 14
            selected = i == self.index
            w = get_font().size(label, 1)[0] + 24
            box = pygame.Rect((VIEW_W - w) // 2, y - 3, w, 13)
            if selected:
                pulse = 0.6 + 0.4 * abs(math.sin(t * 3.0))
                pygame.draw.rect(surf, tuple(int(c * 0.25) for c in GREEN), box)
                pygame.draw.rect(surf, scale_color(GREEN, pulse), box, 1)
                draw_text(surf, label, (VIEW_W // 2, y), scale_color(Col.TEXT, 1.0), anchor="midtop")
            else:
                draw_text(surf, label, (VIEW_W // 2, y), scale_color(Col.TEXT_MUTED, 0.9), anchor="midtop")

    def _emblem(self, surf, t, restored):
        """Six lights (three secret artifacts, three memories) drawing in around CORE's mark: everything coming together."""
        cx, cy = 318, 82
        k = min(1.0, t / 3.2)
        radius = 52 - 24 * (k * k * (3 - 2 * k))
        mood = "warm" if restored else ("alert" if int(t * 2) % 7 == 0 else "calm")
        FA.core_eye(surf, (cx, cy), t, mood, 0.9)
        for i in range(6):
            a = t * (0.9 if i % 2 else -0.9) * 0.6 + i * math.tau / 6
            x, y = cx + math.cos(a) * radius, cy + math.sin(a) * radius * 0.78
            col = (CYAN, FA.MAGENTA)[i % 2] if i < 6 else Col.YELLOW
            pygame.draw.circle(surf, scale_color(col, 0.35), (int(x), int(y)), 5)
            pygame.draw.circle(surf, col, (int(x), int(y)), 3)
            surf.fill((255, 255, 255), (int(x), int(y), 1, 1))
        if not restored and int(t * 7) % 9 == 0:                     # the signal is unstable: a flicker
            surf.fill((255, 140, 100), (cx - 30, cy + int(math.sin(t * 40) * 24), 60, 1))
