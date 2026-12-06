"""Reconstruct the last match and prove the arcade door is safe to use."""
import pygame

import final_challenge_art as art
from final_lock_story import (
    CAUSES, EVIDENCE, FOYER_FLASH, OPERATORS, OPTIONAL_NOTES, ROUTES, STAGE_FLASH,
)
from golden_age_scene import Companion, Spot
from golden_age_ui import CompletePanel, ConfirmPanel, nav
from local_session import GameEvent
from scene_base import BaseScene
from story_dialogue import Line, StoryDialogue
from ui import draw_text, wrap_text

TRIAL_ID = "trial_03"
TITLE = "THE FINAL LOCK"
PROGRESS_VERSION = 2
CUE_POINTS = ((1.8, "confirm"), (6.5, "glitch"), (8.1, "vend_drop"))
CHECKPOINTS = ("foyer_seen", "aligned", "service_seen", "deduced", "isolated", "released", "guarded", "consented")


class FinalChallengeScene(BaseScene):
    music_id = "golden_age"

    def __init__(self, game, owner):
        super().__init__(game)
        self.owner = owner
        self.hub = game.hub
        self.manager = self.hub.story.manager
        self.avatar = owner.avatar
        self.controls = owner.controls
        saved = self.manager.trial_progress(TRIAL_ID)
        if self.manager.trial_done(TRIAL_ID) or saved.get("version") != PROGRESS_VERSION:
            saved = {}
        self.clues = set(saved.get("evidence", ())) & EVIDENCE.keys()
        self.progress = set(saved.get("checkpoints", ())) & set(CHECKPOINTS)
        self.outside = False
        self.verified = False
        self.finished = False
        self.time = 0.0
        self.film = None
        self.elapsed = 0.0
        self.film_paused = False
        self.panel = None
        self.dialogue = None
        self.message = ""
        self.resume = None
        self.cursor = self.page = self.tick = self.offset = 0
        self.verdict = [1, 0]
        self.route = [0, 0, 0]
        self.room = "hall"
        self.room_backdrops = {"hall": art.hall_surface(), "service": art.service_surface(),
                               "corridor": art.corridor_surface()}
        self.room_fade = 0.0
        self.fade_overlay = pygame.Surface((400, 300))
        self.fade_overlay.fill(art.INK)
        self.companions = {"hall": Companion((240, 204)), "service": Companion((283, 222)),
                           "corridor": Companion((244, 224))}
        self.room_stations = {
            "corridor": [
                self.spot("last_row_photo", "LOOK AT OPENING NIGHT PHOTO", (169, 118, 23, 24),
                          lambda: self.read_optional("last_row_photo")),
            ],
            "hall": [
                self.spot("snack", "READ POPCORN RECEIPT", (64, 151, 36, 25), lambda: self.read_optional("snack")),
                self.spot("coat", "CHECK THE COAT POCKET", (132, 208, 66, 21), lambda: self.read_optional("coat")),
                self.spot("score", "READ SCOREKEEPER SLIP", (32, 118, 64, 23), lambda: self.inspect("score")),
                self.spot("camera", "READ CAMERA SERVICE NOTE", (345, 174, 33, 26), lambda: self.inspect("camera")),
                self.spot("foyer", "SCAN FOYER WITH GREY PIXEL", (303, 252, 73, 24), self.foyer),
                self.spot("sync", "COMPARE CAMERA RECORDS", (300, 174, 40, 26), self.sync),
                self.spot("miao", "TALK TO MIAO", (226, 190, 29, 29), self.miao),
            ],
            "service": [
                self.spot("mug", "READ KEVIN'S MUG LABEL", (263, 115, 33, 24), lambda: self.read_optional("mug")),
                self.spot("spares", "READ SPARE PARTS TAG", (283, 197, 35, 27), lambda: self.read_optional("spares")),
                self.spot("hall_door", "BACK TO TOURNAMENT HALL", (32, 94, 49, 27), self.enter_hall),
                self.spot("wiring", "READ WIRING DIAGRAM", (21, 188, 44, 21), lambda: self.inspect("wiring")),
                self.spot("motor", "READ MOTOR TAG", (67, 188, 43, 21), lambda: self.inspect("motor")),
                self.spot("relay", "TEST SAFETY CIRCUIT", (141, 115, 119, 32), self.relay),
                self.spot("lever", "USE MANUAL RELEASE", (314, 143, 54, 18), self.lever),
                self.spot("slot", "GUARDIAN SLOT", (238, 226, 38, 26), self.slot),
                self.spot("miao", "TALK TO MIAO", (278, 207, 30, 29), self.miao),
            ],
        }
        self.service_door = Spot("service_door", "ENTER SERVICE WALK", art.SERVICE_DOOR,
                                 (335, 92, 45, 26), self.enter_service)
        bounds = [
            pygame.Rect(0, 0, 12, 300), pygame.Rect(388, 0, 12, 300),
            pygame.Rect(12, 0, 376, 68), pygame.Rect(12, 286, 376, 14),
        ]
        self.room_solids = {
            "corridor": art.CORRIDOR_SOLIDS,
            "hall": bounds + [art.HALL_STAGE, art.desk_bounds(art.HALL_DESK),
                              art.desk_bounds(art.HALL_REVIEW), art.HALL_COATS,
                              art.SERVICE_DOOR, pygame.Rect(302, 213, 75, 38),
                              *art.HALL_SEATS, art.HALL_SNACK_CART],
            "service": bounds + [art.desk_bounds(art.SERVICE_BENCH), art.desk_bounds(art.SERVICE_RACK),
                                 art.desk_bounds(art.SERVICE_CRATE), art.HALL_DOOR,
                                 pygame.Rect(318, 161, 48, 28),
                                 pygame.Rect(12, 252, 159, 34), pygame.Rect(229, 252, 159, 34)],
        }

    @property
    def stations(self):
        stations = self.room_stations[self.room]
        if self.room == "hall" and "deduced" in self.progress:
            return [*stations, self.service_door]
        return stations

    def enter_service(self):
        if "deduced" not in self.progress:
            return
        self.move_rooms("service", art.SERVICE_START, "down")

    def enter_hall(self):
        self.move_rooms("hall", art.HALL_RETURN, "down")
        self.outside = False

    def move_rooms(self, room, position, facing):
        self.stop()
        self.room = room
        self.avatar.x, self.avatar.y = position
        self.avatar.facing = facing
        self.avatar.stop()
        self.avatar.prompt.alpha = 0
        self.room_fade = 0.20
        self.game.audio.play("circuit_click")

    def spot(self, key, prompt, area, action):
        zone = pygame.Rect(area)
        return Spot(key, prompt, art.CONSOLES.get(key, zone), zone, action)

    @property
    def nearby(self):
        return next((s for s in self.stations if s.zone.colliderect(self.avatar.feet)), None)

    def on_enter(self):
        self.saved_position = self.avatar.x, self.avatar.y, self.avatar.facing
        self.saved_mix = dict(self.hub.ambience.mix)
        self.hub.ambience.set_mix({})
        self.avatar.x, self.avatar.y = art.START
        self.avatar.facing = "up"
        self.stop()
        if not self.progress and not self.clues:
            self.say(("MIAO MEOW", "The tournament's over. Someone left their coat."),
                     ("MIAO MEOW", "I was standing by that door when the last photo was taken."))

    def on_exit(self):
        self.avatar.x, self.avatar.y, self.avatar.facing = self.saved_position
        self.stop()
        self.avatar.nearby = self.avatar.nearby_cat = None
        self.avatar.activating = None
        self.avatar.prompt.alpha = 0.0
        self.hub.ambience.set_mix(self.saved_mix)

    def stop(self):
        self.avatar.held.clear()
        self.avatar.stop()

    def save(self):
        if not self.manager.trial_done(TRIAL_ID):
            self.manager.save_trial_progress(TRIAL_ID, {
                "version": PROGRESS_VERSION, "evidence": sorted(self.clues),
                "checkpoints": sorted(self.progress),
            })

    def remember(self, key):
        self.clues.add(key)
        self.save()

    def mark(self, key):
        self.progress.add(key)
        self.save()

    def say(self, *lines):
        self.stop()
        self.dialogue = StoryDialogue([Line(speaker, line, "normal") for speaker, line in lines],
                                      top=True, play_sound=self.game.audio.play)

    def open(self, panel, message=""):
        self.stop()
        self.panel, self.message, self.cursor = panel, message, 0
        self.resume = None

    def close_panel(self):
        """ESC: close the panel. The evidence notes opened from a puzzle (TAB) return to that puzzle, as in Trial 02."""
        resume, self.resume = self.resume, None
        if self.panel == "notes" and resume:
            self.panel, self.cursor = resume
            self.message = ""
        else:
            self.panel = None

    def inspect(self, key):
        self.remember(key)
        self.open(("clue", key))

    def read_optional(self, key):
        self.open(("optional", key))

    def miao(self):
        self.remember("miao")
        self.say(*(("MIAO MEOW", line) for line in EVIDENCE["miao"][1]))

    def start_film(self, service):
        self.open(None)
        self.film = service
        self.elapsed = 0.0
        self.film_paused = False

    def end_film(self):
        service = self.film
        self.film = None
        if service:
            self.mark("service_seen")
            self.remember("trace")
            self.open("verdict")
        else:
            self.mark("foyer_seen")
            self.say(("MIAO MEOW", "Did you see the flash in the glass? The stage camera would have seen it too."))

    def foyer(self):
        self.start_film(False)

    def sync(self):
        if "aligned" in self.progress:
            self.start_film(True)
        else:
            self.open("sync")

    def relay(self):
        if "deduced" in self.progress:
            self.open("route")
        else:
            self.open("notice", "IDENTIFY WHAT TRIGGERED THE LOCK BEFORE CHANGING DOOR CONTROL.")

    def lever(self):
        if "isolated" not in self.progress:
            self.open("notice", "TEST THE ISOLATED SAFETY CIRCUIT FIRST.")
        elif "released" not in self.progress:
            self.open("lever")
        else:
            self.open("notice", "MANUAL RELEASE ENGAGED. INSTALL THE GUARDIAN AT THE FOYER.")

    def slot(self):
        if self.finished:
            self.open("notice", "EXIT CONTROL BELONGS TO THE PLAYER.")
        elif "consented" in self.progress:
            self.open("notice", "THE LAST ROW IS OPEN. FOLLOW THE LIGHTS.")
        elif self.verified:
            self.open("choice")
        elif "guarded" in self.progress:
            self.open("notice", "WALK OUT THROUGH THE GATE, THEN COME BACK IN.")
        elif "released" in self.progress:
            self.open("slot")
        else:
            self.open("notice", "THE SHUTTER HAS TO BE RELEASED FROM THE SERVICE WALK.")

    def verify_sync(self):
        if "foyer_seen" not in self.progress:
            self.message = "MISSING FOYER RECORDING. SCAN THE GLASS AT THE BOTTOM RIGHT."
        elif "camera" not in self.clues:
            self.message = "MISSING CAMERA NOTE. READ THE SLIP ON THE RIGHT OF THE CAMERA DESK."
        elif (self.tick, self.tick + self.offset) != (STAGE_FLASH, FOYER_FLASH):
            self.message = "FIND A MOMENT THAT BOTH CAMERAS RECORDED."
        else:
            self.mark("aligned")
            self.start_film(True)

    def verify_verdict(self):
        if not {"score", "miao", "trace"} <= self.clues:
            self.message = "COMPARE THE SCORE SLIP, MIAO'S ACCOUNT AND THE SERVICE TRACE."
        elif self.verdict != [0, 1]:
            self.message = "WHO ISSUED HOLD EXIT? WHAT DID THEY THINK HAD HAPPENED?"
        else:
            self.mark("deduced")
            self.open(None)
            self.say(("MIAO MEOW", "They reset the tournament, but the people were still inside."),
                     ("CORE", "Roster empty. I thought I could keep everyone if I held the door."),
                     ("SYSTEM", "Incident reconstructed. Service door released on the right wall."))

    def verify_route(self):
        if not {"wiring", "motor"} <= self.clues:
            self.message = "READ THE WIRING DIAGRAM AND MOTOR TAG IN THE SERVICE WALK."
            return
        supply, control, motor = self.route
        supply_failure = (
            "HOUSE POWER REBOOTS CORE.",
            "",
            "SCORE BUS WENT DEAD WHEN THE BRACKET RESET.",
        )[supply]
        outcomes = supply_failure or (
            "EXIT LIGHTS ON. CORE STILL HOLDS THE RELAY." if control == 0 else
            "EXIT LIGHTS ON. THE MOTOR PULLS THE LATCH TIGHTER." if motor == 0 else ""
        )
        if outcomes:
            self.message = outcomes
        else:
            self.mark("isolated")
            self.open("notice", "EXIT LIGHTS ON. CORE ISOLATED. USE THE REVERSE GEAR AT THE LEVER.")
            self.game.audio.play("circuit_connect")

    def finish(self):
        first = not self.manager.trial_done(TRIAL_ID)
        if first:
            self.game.session.dispatch(GameEvent("secret_trial_done", self.owner.player_id, key=TRIAL_ID))
        self.manager.save_trial_progress(TRIAL_ID, {})
        self.finished = True
        self.open(CompletePanel(first, number=3, title=TITLE))

    def handle_event(self, event):
        if event.type == pygame.WINDOWFOCUSLOST:
            self.stop()
        if event.type == pygame.KEYUP and event.key in self.avatar.held:
            self.avatar.held.remove(event.key)
        if event.type != pygame.KEYDOWN:
            return
        if self.film is not None:
            if event.key == pygame.K_ESCAPE:
                self.end_film()
            elif event.key == pygame.K_SPACE and not getattr(event, "repeat", False):
                self.film_paused = not self.film_paused
            return
        if self.dialogue:
            self.dialogue.handle_event(event)
            if self.dialogue.closed:
                self.dialogue = None
            return
        if self.panel is not None:
            self.handle_panel(event)
        elif event.key == pygame.K_ESCAPE:
            self.open(ConfirmPanel("LEAVE THE FINAL LOCK?", ["FINISHED STEPS ARE KEPT."], yes="RETURN", no="STAY"))
        elif event.key == pygame.K_TAB:
            self.page = 0
            self.open("notes")
        elif event.key in self.controls.move:
            if event.key not in self.avatar.held:
                self.avatar.held.append(event.key)
        elif self.controls.action_for(event.key) == "interact" and not getattr(event, "repeat", False):
            if self.nearby:
                self.nearby.act()

    def handle_panel(self, event):
        if getattr(event, "repeat", False):
            return
        if isinstance(self.panel, (ConfirmPanel, CompletePanel)):
            self.panel.handle_event(event)
            if self.panel.closed:
                result = self.panel.result
                self.panel = None
                if result in ("yes", "return"):
                    self.game.scenes.pop()
            return
        action = nav(event)
        if action == "back":
            self.close_panel()
        elif event.key == pygame.K_TAB and self.panel != "notes":
            resume = (self.panel, self.cursor) if self.panel in ("sync", "verdict", "route") else None
            self.page = 0
            self.open("notes")
            self.resume = resume            # ESC from the notes goes back to the puzzle they were opened from
        elif self.panel == "notes" and action in ("left", "right"):
            self.page = (self.page + (-1 if action == "left" else 1)) % max(len(self.clues), 1)
        elif self.panel == "sync":
            self.handle_sync(action)
        elif self.panel == "route":
            self.handle_options(action, self.route, tuple(options for _, options in ROUTES), self.verify_route)
        elif self.panel == "verdict":
            self.handle_options(action, self.verdict, (CAUSES, OPERATORS), self.verify_verdict)
        elif self.panel == "lever" and action == "ok":
            self.mark("released")
            self.open(None)
            self.game.audio.play("vend_drop")
        elif self.panel == "slot" and action == "ok":
            self.mark("guarded")
            self.open(None)
            self.say(("MIAO MEOW", "I'll stay here. Go outside, then come back if you want to."))
        elif self.panel == "choice":
            self.handle_choice(action)
        elif self.panel == "consent" and action == "ok":
            self.mark("consented")
            self.open(None)
            self.say(("MIAO MEOW", "Come on. There is one more light Kevin always left on."))
        elif self.panel == "farewell" and action == "ok":
            self.finish()

    def handle_sync(self, action):
        if action in ("left", "right"):
            self.tick = max(0, min(12, self.tick + (1 if action == "right" else -1)))
            self.message = ""
        elif action in ("up", "down"):
            self.offset = max(-6, min(6, self.offset + (1 if action == "up" else -1)))
            self.message = ""
        elif action == "ok":
            self.verify_sync()

    def handle_options(self, action, values, options, verify):
        if action in ("left", "right"):
            self.cursor = (self.cursor + (1 if action == "right" else -1)) % len(values)
        elif action in ("up", "down"):
            i = self.cursor
            values[i] = (values[i] + (1 if action == "up" else -1)) % len(options[i])
            self.message = ""
        elif action == "ok":
            verify()

    def handle_choice(self, action):
        if action in ("up", "down", "left", "right"):
            self.cursor = 1 - self.cursor
        elif action == "ok":
            if self.cursor == 0:
                self.say(("CORE", "Would you have come back if the door had stayed closed?"),
                         ("MIAO MEOW", "We can choose again. The door is still open."))
            else:
                self.open("consent")
                self.say(("CORE", "You left. Then you came back. No one had to call you."),
                         ("PLAYER", "We can say goodbye and still want to see each other again."),
                         ("CORE", "Then let the next goodbye open the door, too."))

    def update(self, dt):
        self.time += dt
        self.room_fade = max(0.0, self.room_fade - dt)
        if self.film is not None:
            if self.film_paused:
                return
            previous = self.elapsed
            self.elapsed += dt
            for when, sound in CUE_POINTS:
                if previous < when <= self.elapsed:
                    self.game.audio.play(sound)
            if self.elapsed >= art.FILM_DURATION:
                self.end_film()
            return
        modal = self.panel is not None or self.dialogue is not None
        in_service = self.room == "service"
        solids = self.room_solids[self.room]
        if in_service and "guarded" not in self.progress:
            solids = [*solids, art.PORTAL]
        previous_y = self.avatar.y
        self.avatar.update(dt, (0, 0) if modal else self.controls.direction(self.avatar.held), solids)
        if not modal:
            self.update_exit_walk(previous_y)
            modal = self.panel is not None or self.dialogue is not None
        if self.dialogue:
            self.dialogue.update(dt)
        if isinstance(self.panel, CompletePanel):
            self.panel.update(dt)
        station = None if modal else self.nearby
        point = (int(self.avatar.x), int(self.avatar.y) - 22) if station else None
        self.avatar.prompt.update(dt, point, station.prompt if station else None)

    def update_exit_walk(self, previous_y):
        if self.room == "service" and "guarded" in self.progress and self.avatar.y >= 272:
            self.move_rooms("corridor", (200, 39), "down")
        elif self.room == "corridor":
            if previous_y < 251 <= self.avatar.y and not self.finished:
                if "consented" in self.progress:
                    self.open("farewell")
                    self.say(("MIAO MEOW", "Kevin used to leave this light on for the last player."),
                             ("MIAO MEOW", "I think we can leave it on for the next one, too."))
                elif not self.outside:
                    self.outside = True
                    self.say(("CORE", "Exit confirmed. You can come back whenever you like."))
            elif self.avatar.y <= 23:
                self.move_rooms("service", (200, 243), "up")
                if self.outside and not self.verified and "consented" not in self.progress:
                    self.verified = True
                    self.open("choice")
                    self.say(("CORE", "Entry confirmed. Same player."),
                             ("MIAO MEOW", "See? They came back on their own."))

    def draw(self, surface):
        if self.film is not None:
            art.draw_memory(surface, self.film, self.elapsed, self.film_paused)
            return
        surface.blit(self.room_backdrops[self.room], (0, 0))
        if self.room == "hall":
            if "deduced" in self.progress:
                art.draw_service_door(surface, art.SERVICE_DOOR, "SERVICE")
        elif self.room == "service":
            art.draw_portal(surface, "guarded" in self.progress, "isolated" in self.progress)
            if "guarded" in self.progress:
                art.label(surface, "THE LAST ROW", 200, 267, art.AMBER)
        if self.room != "corridor" or "consented" in self.progress:
            companion = self.companions[self.room]
            cat = companion.image(1)
            surface.blit(cat, cat.get_rect(midbottom=(round(companion.x), round(companion.y))))
        self.avatar.draw(surface)
        if self.dialogue:
            self.dialogue.draw(surface)
        elif isinstance(self.panel, (ConfirmPanel, CompletePanel)):
            self.panel.draw(surface)
        elif self.panel:
            self.draw_panel(surface)
        else:
            if self.nearby:
                self.avatar.prompt.draw(surface, self.time, [self.nearby.rect], below_first=True)
            footer = "E INTERACT    TAB EVIDENCE    ESC LEAVE"
            if self.room == "corridor":
                footer = ("WALK TO THE LIGHT" if "consented" in self.progress or not self.outside
                          else "WALK BACK TO THE SERVICE ROOM")
            art.label(surface, footer, 200, 289)
        if self.room_fade:
            self.fade_overlay.set_alpha(round(130 * self.room_fade / 0.20))
            surface.blit(self.fade_overlay, (0, 0))

    def draw_panel(self, surface):
        pygame.draw.rect(surface, art.INK, (24, 35, 352, 227))
        pygame.draw.rect(surface, art.EDGE, (24, 35, 352, 227), 2)
        panel = self.panel
        footer = "TAB EVIDENCE    ESC BACK"
        lines = ()
        if panel == "notes":
            keys = [key for key in EVIDENCE if key in self.clues]
            title = "EVIDENCE"
            if keys:
                title, lines = EVIDENCE[keys[self.page]]
                title = f"{self.page + 1}/{len(keys)}  {title}"
            else:
                lines = ("INSPECT THE STAGE, FOYER OR SERVICE WALK.",)
            footer = "LEFT/RIGHT PAGE    ESC BACK"
        elif isinstance(panel, tuple):
            if panel[0] == "optional":
                title, lines = OPTIONAL_NOTES[panel[1]]
                footer = "ESC BACK"
            else:
                title, lines = EVIDENCE[panel[1]]
        elif panel == "farewell":
            title = "THE LAST ROW"
            lines = ("THE DOOR WILL BE HERE WHENEVER YOU COME BACK.",)
            footer = "E RETURN TO THE ARCADE"
        elif panel == "sync":
            title = f"SYNCHRONIZE CAMERAS    OFFSET {self.offset:+}"
            art.draw_traces(surface, self.tick, self.offset)
            footer = "L/R SCRUB     UP/DOWN SHIFT     E SYNC     TAB NOTES"
        elif panel in ("verdict", "route", "choice"):
            if panel == "verdict":
                title = "RECONSTRUCT THE LOCKDOWN"
                rows = (f"TRIGGER: {CAUSES[self.verdict[0]]}", f"ISSUED BY: {OPERATORS[self.verdict[1]]}")
            elif panel == "route":
                title = "SERVICE WALK - SAFETY CIRCUIT"
                rows = tuple(f"{name}: {opts[self.route[i]]}" for i, (name, opts) in enumerate(ROUTES))
            else:
                title = "THE FINAL LOCK - PLAYER CONSENT"
                rows = ("CONTINUE FOREVER", "ALLOW AN ENDING")
            for i, row in enumerate(rows):
                active = i == self.cursor
                pygame.draw.rect(surface, art.TEAL if active else art.EDGE, (53, 84 + i * 34, 293, 25), 1)
                draw_text(surface, ("> " if active else "  ") + row, (65, 92 + i * 34),
                          art.TEAL if active else art.WHITE)
            footer = ("ARROWS SELECT    E CONFIRM" if panel == "choice" else
                      "L/R SELECT    UP/DOWN CHANGE    E TEST    TAB NOTES")
        else:
            title, lines, footer = {
                "notice": ("PROJECT NEON", (self.message,), footer),
                "lever": ("MANUAL RELEASE", ("THE BATTERY HOLDS THE LIGHTS. THE CORE IS ISOLATED.",
                                            "FIT THE REVERSE GEAR AND PULL THE LEVER."), "E PULL LEVER    ESC BACK"),
                "slot": ("GOLDEN CAT GUARDIAN", ("THE GUARDIAN CAN OBSERVE WITHOUT CONTROLLING THE DOOR.",),
                         "E INSERT GOLDEN CAT CORE    ESC BACK"),
                "consent": ("HUMAN CONSENT VERIFIED", ("GOODBYE IS A CHOICE. THE LAST ROW IS WAITING.",), "E ACCEPT PROTOCOL"),
            }[panel]
        art.label(surface, title, 200, 52, art.AMBER)
        y = 92
        for line in lines:
            for row in wrap_text(line, 287):
                draw_text(surface, row, (56, y), art.WHITE)
                y += 14
            y += 10
        if self.message and panel != "notice":
            for i, row in enumerate(wrap_text(self.message, 298)):
                draw_text(surface, row, (52, 205 + i * 11), art.AMBER)
        art.label(surface, footer, 200, 243, art.TEAL)
