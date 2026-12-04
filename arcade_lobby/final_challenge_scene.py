"""Trial 03: recover a route, power it, and release the exit interlock."""
import pygame

import final_challenge_art as art
from golden_age_scene import Companion, Spot
from golden_age_ui import CompletePanel, ConfirmPanel, nav
from local_session import GameEvent
from quests import SECRET_ITEM_DUNGEON
from scene_base import BaseScene
from story_dialogue import Line, StoryDialogue
from ui import draw_text

TRIAL_ID = "trial_03"
TITLE = "THE FINAL CHALLENGE"
SYMBOLS = ("", "ARCH", "COIL", "BEACON")
RETURN_CODE = ("BEACON", "ARCH", "COIL")
ARMS = ((0, -16), (16, 0), (0, 16), (-16, 0))
TARGET_ROTATIONS = (2, 0)  # south-west and north-east
START_ROTATIONS = (1, 3)


class FinalChallengeScene(BaseScene):
    music_id = "golden_age"

    def __init__(self, game, owner):
        super().__init__(game)
        self.owner = owner
        self.hub = game.hub
        self.manager = self.hub.story.manager
        self.avatar = owner.avatar
        self.controls = owner.controls
        progress = {} if self.manager.trial_done(TRIAL_ID) else self.manager.trial_progress(TRIAL_ID)
        self.mapped = progress.get("mapped") is True
        self.rotations = list(TARGET_ROTATIONS if self.mapped and progress.get("powered") is True else START_ROTATIONS)
        self.code = [""] * len(RETURN_CODE)
        self.opened = False
        self.cursor = 0
        self.time = 0.0
        self.scan_until = 0.0
        self.panel = None
        self.dialogue = None
        self.message = ""
        self.static = art.room_surface()
        self.companion = Companion((248, 239))
        self.stations = (
            Spot("projector", "MAP PROJECTOR", art.PROJECTOR, (32, 124, 79, 30), self.show_projector),
            Spot("relay", "POWER RELAY", art.POWER, (289, 124, 79, 30), self.show_relay),
            Spot("terminal", "RETURN CONTROL", art.TERMINAL, (154, 100, 92, 30), self.show_terminal),
            Spot("door", "RETURN TO ARCADE", art.DOOR, (165, 250, 70, 25), self.ask_leave),
            Spot("miao", "TALK", self.companion.rect, (234, 222, 29, 30), self.talk_to_miao),
        )
        self.solids = [
            pygame.Rect(0, 0, 13, 300), pygame.Rect(387, 0, 13, 300),
            pygame.Rect(13, 0, 374, 93), pygame.Rect(13, 281, 374, 19),
            art.PROJECTOR, art.POWER, art.TERMINAL,
        ]

    @property
    def powered(self):
        return tuple(self.rotations) == TARGET_ROTATIONS

    @property
    def nearby(self):
        return next((station for station in self.stations if station.zone.colliderect(self.avatar.feet)), None)

    def on_enter(self):
        self.saved_position = self.avatar.x, self.avatar.y, self.avatar.facing
        self.saved_mix = dict(self.hub.ambience.mix)
        self.hub.ambience.set_mix({})
        self.avatar.x, self.avatar.y = art.START
        self.avatar.facing = "up"
        self.stop_walking()

    def on_exit(self):
        self.avatar.x, self.avatar.y, self.avatar.facing = self.saved_position
        self.stop_walking()
        self.avatar.nearby = self.avatar.nearby_cat = None
        self.avatar.activating = None
        self.avatar.prompt.alpha = 0.0
        self.hub.ambience.set_mix(self.saved_mix)

    def stop_walking(self):
        self.avatar.held.clear()
        self.avatar.stop()

    def save_progress(self):
        if not self.manager.trial_done(TRIAL_ID):
            self.manager.save_trial_progress(TRIAL_ID, {"mapped": self.mapped, "powered": self.powered})

    def open_panel(self, panel, message=""):
        self.stop_walking()
        self.panel, self.message, self.cursor = panel, message, 0

    def show_projector(self):
        self.open_panel("projector")

    def show_relay(self):
        self.open_panel("relay" if self.mapped else "notice", "RESTORE THE MAP AT THE PROJECTOR FIRST.")

    def show_terminal(self):
        if self.opened:
            self.open_panel("notice", "RETURN PATH OPEN. EXIT CONTROL RESTORED.")
        elif self.powered:
            self.open_panel("terminal")
        else:
            self.open_panel("notice", "RESTORE POWER AT THE RELAY FIRST.")

    def talk_to_miao(self):
        self.stop_walking()
        hint = ("He always left a way back. Try the Grey Pixel in that projector." if not self.mapped else
                "The floor shows the turns. Can you match them at the relay?" if not self.powered else
                "The numbers on the recovered map tell you which symbol goes first.")
        self.dialogue = StoryDialogue([Line("MIAO MEOW", hint, "gentle")], context=self, top=True)

    def ask_leave(self):
        self.open_panel(ConfirmPanel("RETURN TO ARCADE?", ["MAP AND POWER CHECKPOINTS ARE KEPT."], yes="RETURN", no="STAY"))

    def finish(self):
        first = not self.manager.trial_done(TRIAL_ID)
        if first:
            self.game.session.dispatch(GameEvent("secret_trial_done", self.owner.player_id, key=TRIAL_ID))
        self.manager.save_trial_progress(TRIAL_ID, {})
        self.opened = True
        self.game.audio.play("trial_complete")
        self.open_panel(CompletePanel(first, number=3, title=TITLE))

    def handle_event(self, event):
        if event.type == pygame.WINDOWFOCUSLOST:
            self.stop_walking()
        if event.type == pygame.KEYUP and event.key in self.avatar.held:
            self.avatar.held.remove(event.key)
        if event.type != pygame.KEYDOWN:
            return
        if self.dialogue is not None:
            if event.key == pygame.K_ESCAPE:
                self.dialogue = None
                return
            self.dialogue.handle_event(event)
            if self.dialogue.closed:
                self.dialogue = None
            return
        if self.panel is not None:
            self.handle_panel(event)
            return
        if event.key == pygame.K_ESCAPE:
            self.ask_leave()
        elif event.key == pygame.K_TAB:
            self.open_panel("notes")
        elif event.key in self.controls.move:
            if event.key not in self.avatar.held:
                self.avatar.held.append(event.key)
        elif self.controls.action_for(event.key) == "interact" and not getattr(event, "repeat", False):
            station = self.nearby
            if station:
                station.act()

    def handle_panel(self, event):
        if getattr(event, "repeat", False):
            return
        if isinstance(self.panel, (ConfirmPanel, CompletePanel)):
            self.panel.handle_event(event)
            if self.panel.closed:
                panel = self.panel
                self.panel = None
                if isinstance(panel, ConfirmPanel) and panel.title == "OPEN RETURN PATH?":
                    if panel.result == "yes":
                        self.finish()
                    else:
                        self.open_panel("terminal")
                elif panel.result in ("yes", "return"):
                    self.game.scenes.pop()
            return
        action = nav(event)
        if action == "back" or (event.key == pygame.K_TAB and self.panel == "notes"):
            self.panel = None
        elif event.key == pygame.K_TAB and self.panel == "terminal":
            self.open_panel("notes")
        elif self.panel == "projector" and action == "ok" and not self.mapped:
            if self.manager.has_secret_item(SECRET_ITEM_DUNGEON):
                self.mapped = True
                self.scan_until = self.time + 0.6
                self.save_progress()
                self.game.audio.play("confirm")
        elif self.panel == "relay" and not self.powered:
            if action in ("left", "right"):
                self.cursor = 1 - self.cursor
            elif action == "ok":
                self.rotations[self.cursor] = (self.rotations[self.cursor] + 1) % len(ARMS)
                self.game.audio.play("circuit_connect" if self.powered else "circuit_click")
                if self.powered:
                    self.save_progress()
        elif self.panel == "terminal":
            if action in ("left", "right"):
                self.cursor = (self.cursor + (1 if action == "right" else -1)) % len(RETURN_CODE)
            elif action in ("up", "down"):
                index = SYMBOLS.index(self.code[self.cursor])
                self.code[self.cursor] = SYMBOLS[(index + (1 if action == "up" else -1)) % len(SYMBOLS)]
                self.message = ""
            elif action == "ok":
                if tuple(self.code) == RETURN_CODE:
                    self.open_panel(ConfirmPanel("OPEN RETURN PATH?", ["EXIT CONTROL IS READY."],
                                                 yes="OPEN", no="BACK"))
                else:
                    self.message = "ORDER REJECTED. CHECK THE RECOVERED MAP."

    def update(self, dt):
        self.time += dt
        modal = self.panel is not None or self.dialogue is not None
        self.avatar.update(dt, (0, 0) if modal else self.controls.direction(self.avatar.held), self.solids)
        if self.dialogue:
            self.dialogue.update(dt)
        if isinstance(self.panel, CompletePanel):
            self.panel.update(dt)
        station = None if modal else self.nearby
        self.avatar.prompt.update(
            dt, (self.avatar.x, self.avatar.y - 22) if station else None, station.prompt if station else None,
        )

    def draw(self, surface):
        surface.blit(self.static, (0, 0))
        art.draw_status(surface, self.mapped, self.powered, self.opened)
        if self.mapped:
            # The scene registry makes sibling packages available during lobby startup.
            from puzzle_maze.grey_pixel_scene import draw_pixel

            draw_pixel(surface, (art.PROJECTOR.centerx, art.PROJECTOR.top + 16))
        cat = self.companion.image(1)
        surface.blit(cat, cat.get_rect(midbottom=(round(self.companion.x), round(self.companion.y))))
        self.avatar.draw(surface)
        if self.panel is None and self.dialogue is None:
            station = self.nearby
            if station:
                self.avatar.prompt.draw(surface, self.time, [station.rect], below_first=True)
            draw_text(surface, "E / ENTER  INTERACT     TAB  NOTES     ESC  LEAVE", (200, 289), art.WHITE, anchor="midtop")
        elif self.dialogue is not None:
            self.dialogue.draw(surface)
        elif isinstance(self.panel, (ConfirmPanel, CompletePanel)):
            self.panel.draw(surface)
        else:
            self.draw_panel(surface)

    def draw_panel(self, surface):
        panel = pygame.Rect(38, 46, 324, 202)
        surface.fill(art.INK, panel)
        pygame.draw.rect(surface, art.EDGE, panel, 1)
        draw_text(surface, {"projector": "MAP PROJECTOR", "notes": "RECOVERED NOTES", "relay": "POWER RELAY",
                            "terminal": "RETURN CONTROL", "notice": "SYSTEM"}[self.panel],
                  (200, 62), art.TEAL, anchor="midtop")
        if self.panel in ("notes", "projector"):
            self.draw_map(surface)
            hint = "E / ENTER  APPLY GREY PIXEL    ESC  BACK" if self.panel == "projector" and not self.mapped else "ESC  BACK"
        elif self.panel == "relay":
            self.draw_relay(surface)
            hint = "ESC  BACK" if self.powered else "LEFT / RIGHT  SELECT    E  ROTATE    ESC  BACK"
        elif self.panel == "terminal":
            for i, symbol in enumerate(self.code):
                rect = pygame.Rect(73 + i * 86, 112, 82, 40)
                pygame.draw.rect(surface, art.TEAL if i == self.cursor else art.EDGE, rect, 1)
                draw_text(surface, symbol or "---", rect.center, art.WHITE, anchor="center")
            draw_text(surface, self.message or "ENTER THE SYMBOLS IN MAP ORDER.", (200, 176), art.AMBER, anchor="midtop")
            hint = "ARROWS  CHANGE    E  SUBMIT    TAB  NOTES"
        else:
            draw_text(surface, self.message, (200, 128), art.WHITE, anchor="midtop")
            hint = "ESC  BACK"
        draw_text(surface, hint, (200, 226), art.WHITE, anchor="midtop")

    def draw_map(self, surface):
        if not self.mapped:
            draw_text(surface, "NO MAP DATA", (200, 130), art.AMBER, anchor="center")
            return
        pygame.draw.lines(surface, art.TEAL, False, art.PANEL_ROUTE, 2)
        for i, symbol in enumerate(RETURN_CODE, 1):
            draw_text(surface, f"{i}  {symbol}", (56 + i * 72, 191), art.WHITE, anchor="midtop")
        if self.time < self.scan_until:
            x = 70 + round(254 * (1 - (self.scan_until - self.time) / 0.6))
            pygame.draw.line(surface, art.WHITE, (x, 102), (x, 173))

    def draw_relay(self, surface):
        points = art.PANEL_ROUTE
        pygame.draw.lines(surface, art.METAL, False, points, 4)
        first_connected = self.rotations[0] == TARGET_ROTATIONS[0]
        pygame.draw.line(surface, art.TEAL, points[0], (points[1][0] - 16, points[1][1]), 2)
        if first_connected:
            pygame.draw.line(surface, art.TEAL, (points[1][0], points[1][1] + 16), (points[2][0], points[2][1] - 16), 2)
        if self.powered:
            pygame.draw.line(surface, art.TEAL, (points[2][0] + 16, points[2][1]), points[3], 2)
        for i, (x, y) in enumerate(points[1:3]):
            pygame.draw.rect(surface, art.INK, (x - 16, y - 16, 33, 33))
            powered = first_connected if i == 0 else self.powered
            for arm in (ARMS[self.rotations[i]], ARMS[(self.rotations[i] + 1) % len(ARMS)]):
                pygame.draw.line(surface, art.TEAL if powered else art.AMBER, (x, y), (x + arm[0], y + arm[1]), 3)
            pygame.draw.rect(surface, art.WHITE if i == self.cursor and not self.powered else art.EDGE,
                             (x - 17, y - 17, 35, 35), 1)
        draw_text(surface, "EXIT CIRCUIT POWERED" if self.powered else "FOLLOW THE TURNS IN THE RECOVERED MAP",
                  (200, 196), art.TEAL if self.powered else art.AMBER, anchor="midtop")
