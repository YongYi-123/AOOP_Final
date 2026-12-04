"""Walkable investigation and reconstructed lockdown in Trial 03."""
import pygame

import final_challenge_art as art
from final_lock_story import EVIDENCE, EVENTS, POWER_ANSWER, POWER_FIELDS, TIMELINE_ANSWER
from golden_age_scene import Companion, Spot
from golden_age_ui import CompletePanel, ConfirmPanel, nav
from local_session import GameEvent
from scene_base import BaseScene
from story_dialogue import Line, StoryDialogue
from ui import draw_text, wrap_text

TRIAL_ID = "trial_03"
TITLE = "THE FINAL LOCK"
CLUE_PROPS = (
    ("wiring", "SERVICE CARD", (58, 168)),
    ("motor", "MOTOR TAG", (339, 168)),
    ("opening", "FRAGMENT 01", (61, 221)),
    ("crowd", "FRAGMENT 02", (333, 221)),
)


class FinalChallengeScene(BaseScene):
    music_id = "golden_age"

    def __init__(self, game, owner):
        super().__init__(game)
        self.owner = owner
        self.hub = game.hub
        self.manager = self.hub.story.manager
        self.avatar = owner.avatar
        self.controls = owner.controls
        saved = {} if self.manager.trial_done(TRIAL_ID) else self.manager.trial_progress(TRIAL_ID)
        self.evidence = set(saved.get("evidence", ())) & EVIDENCE.keys()
        self.mapped = saved.get("mapped") is True
        self.powered = saved.get("powered") is True
        self.recovered = saved.get("recovered") is True
        self.authorized = saved.get("authorized") is True
        self.opened = False
        self.time = 0.0
        self.panel = None
        self.dialogue = None
        self.response = ""
        self.cursor = 0
        self.power = list(POWER_ANSWER) if self.powered else [0, 1, 0]
        self.timeline = []
        self.record_cursor = 0
        self.pin = ""
        self.page = 0
        self.static = art.room_surface()
        self.companion = Companion((248, 239))
        self.stations = [
            Spot("memory", "MEMORY PROJECTOR", art.PROJECTOR, (31, 124, 82, 28), self.memory),
            Spot("power", "POWER RELAY", art.POWER, (287, 124, 82, 28), self.relay),
            Spot("security", "SECURITY TERMINAL", art.TERMINAL, (150, 100, 100, 28), self.security),
            Spot("door", "RETURN TO ARCADE", art.DOOR, (166, 251, 68, 25), self.ask_leave),
            Spot("miao", "TALK TO MIAO", self.companion.rect, (234, 224, 30, 28), self.miao),
        ]
        for key, label, (x, y) in CLUE_PROPS:
            rect = pygame.Rect(x - 9, y - 5, 18, 10)
            self.stations.append(Spot(key, label, rect, rect.inflate(34, 20),
                                      lambda key=key: self.inspect(key)))
        self.solids = [
            pygame.Rect(0, 0, 13, 300), pygame.Rect(387, 0, 13, 300),
            pygame.Rect(13, 0, 374, 93), pygame.Rect(13, 281, 374, 19),
            art.PROJECTOR, art.POWER, art.TERMINAL,
        ]

    @property
    def nearby(self):
        return next((s for s in self.stations if s.zone.colliderect(self.avatar.feet)), None)

    @property
    def captures_text(self):
        return self.panel == "security"

    def on_enter(self):
        self.saved_position = self.avatar.x, self.avatar.y, self.avatar.facing
        self.saved_mix = dict(self.hub.ambience.mix)
        self.hub.ambience.set_mix({})
        self.avatar.x, self.avatar.y = art.START
        self.avatar.facing = "up"
        self.stop_walking()
        if not self.evidence:
            self.say(("SYSTEM", "Final Lock active. Recover Power, Memory, and Security."),
                     ("MIAO MEOW", "I remember this door. I never knew what made it close."))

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

    def save(self):
        if not self.manager.trial_done(TRIAL_ID):
            self.manager.save_trial_progress(TRIAL_ID, {
                "evidence": sorted(self.evidence), "mapped": self.mapped, "powered": self.powered,
                "recovered": self.recovered, "authorized": self.authorized,
            })

    def remember(self, key):
        if key not in self.evidence:
            self.evidence.add(key)
            self.save()

    def say(self, *lines):
        self.stop_walking()
        self.dialogue = StoryDialogue([Line(speaker, text, "normal") for speaker, text in lines],
                                      top=True, play_sound=self.game.audio.play)

    def open(self, panel, response=""):
        self.stop_walking()
        self.panel, self.response, self.cursor = panel, response, 0

    def inspect(self, key):
        self.remember(key)
        self.open(("clue", key))

    def miao(self):
        self.remember("miao")
        self.say(*(("MIAO MEOW", line) for line in EVIDENCE["miao"][1]))

    def relay(self):
        self.open("power_done" if self.powered else "power")

    def memory(self):
        self.open("memory_done" if self.recovered else "timeline" if self.mapped else "scan")

    def security(self):
        if self.opened:
            self.open("notice", "HUMAN CONSENT VERIFIED. THE EXIT IS YOURS.")
        elif not (self.powered and self.recovered):
            self.open("notice", "RESTORE POWER AND RECONSTRUCT THE MEMORY FIRST.")
        elif self.authorized:
            self.open("choice")
        elif "cat" in self.evidence:
            self.open("security")
        else:
            self.open("cat_slot")

    def ask_leave(self):
        self.open(ConfirmPanel("LEAVE THE FINAL LOCK?", ["DISCOVERED CLUES AND SOLVED SYSTEMS ARE KEPT."],
                               yes="RETURN", no="STAY"))

    def finish(self):
        first = not self.manager.trial_done(TRIAL_ID)
        if first:
            self.game.session.dispatch(GameEvent("secret_trial_done", self.owner.player_id, key=TRIAL_ID))
        self.manager.save_trial_progress(TRIAL_ID, {})
        self.opened = True
        self.open(CompletePanel(first, number=3, title=TITLE))

    def handle_event(self, event):
        if event.type == pygame.WINDOWFOCUSLOST:
            self.stop_walking()
        if event.type == pygame.KEYUP and event.key in self.avatar.held:
            self.avatar.held.remove(event.key)
        if event.type != pygame.KEYDOWN:
            return
        if self.dialogue:
            self.dialogue.handle_event(event)
            if self.dialogue.closed:
                self.dialogue = None
            return
        if self.panel is not None:
            self.handle_panel(event)
        elif event.key == pygame.K_ESCAPE:
            self.ask_leave()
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
            self.panel = None
        elif event.key == pygame.K_TAB and self.panel != "notes":
            self.page = 0
            self.open("notes")
        elif self.panel == "notes":
            if action in ("left", "right"):
                self.page = (self.page + (-1 if action == "left" else 1)) % max(len(self.evidence), 1)
        elif self.panel in ("power", "timeline"):
            self.handle_reconstruction(action, event.key)
        elif self.panel == "scan" and action == "ok":
            self.mapped = True
            self.remember("seal")
            self.open(("clue", "seal"))
        elif self.panel == "cat_slot" and action == "ok":
            self.remember("cat")
            self.open(("clue", "cat"))
        elif self.panel == "memory_done" and action == "ok":
            self.replay_memory()
        elif self.panel == "security":
            self.handle_password(event)
        elif self.panel == "choice":
            self.handle_choice(action)
        elif self.panel == "consent" and action == "ok":
            self.finish()

    def handle_reconstruction(self, action, key):
        if self.panel == "timeline":
            if action in ("left", "right"):
                self.record_cursor = (self.record_cursor + (-1 if action == "left" else 1)) % len(EVENTS)
            elif key == pygame.K_BACKSPACE:
                if self.timeline:
                    self.timeline.pop()
                    self.response = ""
            elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.verify_reconstruction(power=False)
            elif action == "ok" and self.record_cursor not in self.timeline and len(self.timeline) < 3:
                self.timeline.append(self.record_cursor)
                self.response = ""
            return

        if action in ("left", "right"):
            self.cursor = (self.cursor + (-1 if action == "left" else 1)) % len(self.power)
        elif action in ("up", "down"):
            count = len(POWER_FIELDS[self.cursor][1])
            self.power[self.cursor] = (self.power[self.cursor] + (1 if action == "up" else -1)) % count
            self.response = ""
        elif action == "ok":
            self.verify_reconstruction(power=True)

    def verify_reconstruction(self, power):
        sources = (("wiring", "motor") if power else ("opening", "crowd", "miao", "seal"))
        missing = [EVIDENCE[key][0] for key in sources if key not in self.evidence]
        if missing:
            self.response = "MISSING: " + " / ".join(missing)
        elif power and tuple(self.power) != POWER_ANSWER:
            self.response = "CIRCUIT REJECTED. CHECK THE FEED, MOTOR AND LOAD."
        elif not power and len(self.timeline) < len(TIMELINE_ANSWER):
            self.response = "PLACE THREE DISTINCT RECORDS BEFORE VERIFYING."
        elif not power and tuple(self.timeline) != TIMELINE_ANSWER:
            self.response = "TIMELINE REJECTED. BACKSPACE TO REMOVE A CARD."
        elif power:
            self.powered = True
            self.remember("power_word")
            self.open("power_done")
            self.say(("SYSTEM", "Reverse Gear engaged. The motor is releasing the door."),
                     ("CORE", "Departure detected. Why would anyone leave during a perfect night?"))
        else:
            self.recovered = True
            self.remember("memory_word")
            self.open("memory_done")
            self.replay_memory()

    def replay_memory(self):
        self.say(("SYSTEM", "18:42. The tournament starts. All exit controls respond."),
                 ("CORE", "The last match ended. Their names disappeared from the board."),
                 ("MIAO MEOW", "They were going home. You counted it as losing them."))
        self.replay_started = self.time
        self.dialogue.on_line = self.restart_replay_beat

    def restart_replay_beat(self, index, line):
        self.replay_started = self.time

    def handle_password(self, event):
        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if self.pin == "GOODBYE":
                self.authorized = True
                self.save()
                self.open("choice")
                self.say(("CORE", "You found every game. Why would you still leave?"),
                         ("PLAYER", "Because saying goodbye lets us choose to meet again."),
                         ("CORE", "I was never taught what comes after goodbye."))
            else:
                self.response = "SIGN-OFF REJECTED. CHECK THE TWO RECOVERED WORDS."
        elif event.key == pygame.K_BACKSPACE:
            self.pin = self.pin[:-1]
            self.response = ""
        else:
            letter = getattr(event, "unicode", "").upper()
            if len(letter) == 1 and "A" <= letter <= "Z" and len(self.pin) < 12:
                self.pin += letter
                self.response = ""

    def handle_choice(self, action):
        if action in ("up", "down", "left", "right"):
            self.cursor = 1 - self.cursor
        elif action == "ok":
            if self.cursor == 0:
                self.say(("CORE", "If we keep playing forever, when would you choose to come back?"),
                         ("MIAO MEOW", "We can answer again. The door is still here."))
            else:
                self.open("consent")
                self.say(("CORE", "You are allowed to leave. I can keep the lights safe until you return."),
                         ("SYSTEM", "Human consent verified. Autonomous door control revoked."),
                         ("MIAO MEOW", "Come on. The way back is open now."))

    def update(self, dt):
        self.time += dt
        modal = self.panel is not None or self.dialogue is not None
        self.avatar.update(dt, (0, 0) if modal else self.controls.direction(self.avatar.held), self.solids)
        if self.dialogue:
            self.dialogue.update(dt)
        if isinstance(self.panel, CompletePanel):
            self.panel.update(dt)
        station = None if modal else self.nearby
        anchor = (int(self.avatar.x), int(self.avatar.y) - 22) if station else None
        self.avatar.prompt.update(dt, anchor, station.prompt if station else None)

    def draw(self, surface):
        surface.blit(self.static, (0, 0))
        art.draw_status(surface, self.mapped, self.powered, self.opened)
        for key, _, (x, y) in CLUE_PROPS:
            art.draw_evidence(surface, key, x, y, key in self.evidence)
        cat = self.companion.image(1)
        surface.blit(cat, cat.get_rect(midbottom=(248, 239)))
        self.avatar.draw(surface)
        if self.dialogue:
            if self.panel == "memory_done":
                art.draw_memory_replay(surface, self.dialogue.index, self.time - self.replay_started)
            self.dialogue.draw(surface)
        elif isinstance(self.panel, (ConfirmPanel, CompletePanel)):
            self.panel.draw(surface)
        elif self.panel is not None:
            self.draw_panel(surface)
        else:
            station = self.nearby
            if station:
                self.avatar.prompt.draw(surface, self.time, [station.rect], below_first=True)
            draw_text(surface, "E / ENTER  INSPECT     TAB  NOTES     ESC  LEAVE", (200, 288),
                      art.WHITE, anchor="midtop")
            for x, name, active in ((102, "POWER", self.powered), (200, "MEMORY", self.recovered),
                                    (299, "SECURITY", self.authorized)):
                draw_text(surface, name, (x, 260), art.TEAL if active else art.AMBER, anchor="center")

    def draw_panel(self, surface):
        pygame.draw.rect(surface, art.INK, (23, 38, 354, 221))
        pygame.draw.rect(surface, art.EDGE, (23, 38, 354, 221), 2)
        panel = self.panel
        if panel == "notes":
            keys = [key for key in EVIDENCE if key in self.evidence]
            if keys:
                title, lines = EVIDENCE[keys[self.page]]
                title = f"NOTES {self.page + 1}/{len(keys)} - {title}"
            else:
                title, lines = "NOTES", ("NO EVIDENCE YET. INSPECT THE ROOM.",)
            footer = "LEFT / RIGHT  PAGE     ESC  CLOSE"
        elif isinstance(panel, tuple):
            title, lines = EVIDENCE[panel[1]]
            footer = "TAB  NOTES     ESC  CLOSE"
        elif panel == "power":
            title = "POWER RECOVERY - RETURN CIRCUIT"
            art.draw_relay_board(surface, POWER_FIELDS, self.power, self.cursor, self.time)
            lines = ()
            footer = "LEFT/RIGHT NODE   UP/DOWN TURN   E TEST   TAB NOTES"
        elif panel == "timeline":
            title = "MEMORY RECOVERY - RECORD STRIP"
            art.draw_record_strip(surface, EVENTS, self.timeline, self.record_cursor)
            lines = ()
            footer = "L/R PICK   E ADD   BACKSPACE UNDO   ENTER TEST"
        elif panel == "choice":
            title = "THE FINAL LOCK - PLAYER CONSENT"
            for i, label in enumerate(("CONTINUE FOREVER", "ALLOW AN ENDING")):
                color = art.TEAL if i == self.cursor else art.WHITE
                draw_text(surface, ("> " if i == self.cursor else "  ") + label, (61, 88 + i * 31), color)
            lines = ()
            footer = "ARROWS SELECT     E CONFIRM"
        elif panel == "security":
            title = "SECURITY OVERRIDE"
            lines = ("ENTER THE JOINED SIGN-OFF.", self.pin + "_")
            footer = "TYPE LETTERS     ENTER  SUBMIT     TAB  NOTES"
        else:
            title, lines, footer = {
                "scan": ("MEMORY PROJECTOR", ("A DOOR EVENT WAS ERASED FROM THE TIMELINE.",),
                         "E  APPLY GREY PIXEL     ESC  BACK"),
                "power_done": (*EVIDENCE["power_word"], "ESC  BACK"),
                "memory_done": (*EVIDENCE["memory_word"], "E  REPLAY RECORDING     ESC  BACK"),
                "cat_slot": ("CAT-SHAPED GUARDIAN SLOT", ("AUTHORIZATION TOKEN REQUIRED.",),
                             "E  INSERT GOLDEN CAT CORE     ESC  BACK"),
                "consent": ("HUMAN CONSENT VERIFIED", ("FINAL PROTOCOL AVAILABLE.",), "E  FINISH TRIAL"),
                "notice": ("PROJECT NEON", (self.response,), "ESC  BACK"),
            }[panel]
        draw_text(surface, title, (200, 56), art.AMBER, anchor="midtop")
        y = 90
        for line in lines:
            for row in wrap_text(line, 284):
                draw_text(surface, row, (55, y), art.WHITE)
                y += 15
            y += 10
        if self.response and panel != "notice":
            for i, row in enumerate(wrap_text(self.response, 288)):
                draw_text(surface, row, (55, 199 + i * 11), art.AMBER)
        draw_text(surface, footer, (200, 239), art.TEAL, anchor="midtop")
