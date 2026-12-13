"""THE LOST SIGNAL inside the arcade itself: the HOME entrance, Mochi's waiting at it, the conversation that follows the
recording, and the road home.

    EntranceDoor      HOME's main entrance (a roll-up shutter in the bottom wall). Shut with a CLOSED sign until the
                      story reaches stage 4 (QuestManager.finale_stage); then E on it asks OPEN THE DOORS?; once the
                      arcade is open it stays open (the sign says OPEN) and E offers STEP OUTSIDE (leave for the title
                      screen; the profile and the open arcade are kept).
    FinaleMochi       Mochi, waiting at the entrance in stages 3 and 4 (the shopkeeper at her counter and the sleeping
                      HOME cat of the same name are hidden meanwhile: there is only one Mochi).
    FinaleDirector    part C: the first time the player is in HOME at stage 3, Miao is at the entrance, Mochi beside her,
                      and they talk; its end saves FINALE_HOME_TALK, and the objective becomes OPEN THE DOORS.
    go_home           after the recording the whole stack closes and the player stands in HOME.
"""
import math

import pygame

import finale_art as FA
import finale_script as FS
from gfx import radial_glow
from miao_meow import HOME as MIAO_HOME, SPOTS
from quests import FINALE_HOME_TALK
from room import Prop
from settings import VIEW_H, VIEW_W
from stations import Station

MIAO_SPOT = (160, 238)               # Miao Meow's place at the entrance (her "entrance" spot)
MOCHI_SPOT = (240, 240)
SPOTS[MIAO_HOME]["entrance"] = MIAO_SPOT
ENTRANCE_STAGES = (3, 4)             # the stages in which Mochi waits at the entrance
_light = {}


def warm_floor_light():
    """A big soft warm pool spreading from the entrance up into the room (additive, built once)."""
    img = _light.get("floor")
    if img is None:
        img = pygame.Surface((VIEW_W, VIEW_H))
        glow = radial_glow(150, (46, 28, 8), bands=10, squash=0.9)
        img.blit(glow, glow.get_rect(center=(200, 270)), special_flags=pygame.BLEND_RGB_ADD)
        _light["floor"] = img
    return img


class EntranceDoor(Station):
    prompt_label = "OPEN ARCADE"

    def __init__(self, room):
        self.room = room
        sprite = FA.entrance_sprite(0.0, False)
        super().__init__(sprite, FA.ENTRANCE.topleft, FA.ENTRANCE_FOOT, (255, 214, 120), (255, 214, 120), 0.0, outline=False)
        self.open_amount, self._target, self._rate = 0.0, 0.0, 0.0
        self.sign_open = False
        self.scripted = False                # True while a cinematic drives the door
        self.zone_live = self.zone.copy()
        self._cache = {}
        self.sync()

    @property
    def sort_y(self):
        """Drawn behind everything that stands on the floor in front of it: visitors walk in over the open doorway."""
        return FA.ENTRANCE.y

    # ------------------------------------------------------------ state (the story's, plus the cinematic's own tweening)
    @property
    def stage(self):
        return self.room.hub.story.manager.finale_stage

    def sync(self):
        """At rest the door follows the story: shut with CLOSED until the arcade is reopened, then open with OPEN."""
        if not self.scripted:
            reopened = self.room.hub.story.manager.arcade_reopened
            self.open_amount, self.sign_open = (1.0, True) if reopened else (0.0, False)
        live = self.stage >= 4 and not self.scripted
        self.zone = self.zone_live if live else pygame.Rect(-100, -100, 0, 0)
        self.prompt_label = "OPEN ARCADE" if self.stage == 4 else "STEP OUTSIDE"

    def set_state(self, amount, sign_open):
        self.open_amount, self.sign_open, self._rate = float(amount), bool(sign_open), 0.0
        self.scripted = True

    def open_to(self, amount, seconds):
        self._target = float(amount)
        self._rate = (self._target - self.open_amount) / max(0.01, seconds)
        self.scripted = True

    def set_sign(self, is_open):
        self.sign_open = bool(is_open)

    def release(self):
        self.scripted, self._rate = False, 0.0
        self.sync()

    def update(self, dt):
        super().update(dt)
        if self._rate:
            self.open_amount += self._rate * dt
            if (self._rate > 0 and self.open_amount >= self._target) or (self._rate < 0 and self.open_amount <= self._target):
                self.open_amount, self._rate = self._target, 0.0
        self.sync()

    # ------------------------------------------------------------ the player presses E
    def interact(self, scene):
        from finale_scene import ChoiceScene, ReopeningScene
        game = scene.game
        stage = self.stage
        if stage == 4:
            def pick(i):
                if i == 0:
                    game.scenes.push(ReopeningScene(game, scene), fade=False)
            game.scenes.push(ChoiceScene(game, FS.OPEN_QUESTION, FS.OPEN_CHOICES, pick), fade=False)
        elif stage >= 5:
            def pick(i):
                if i == 1:
                    game.return_to_title()
            game.scenes.push(ChoiceScene(game, FS.EXIT_QUESTION, FS.EXIT_CHOICES, pick, note=FS.EXIT_NOTE), fade=False)

    # ------------------------------------------------------------ drawing
    def draw(self, surf):
        key = (int(self.open_amount * 30), self.sign_open, int(self.time * 6) % 12 if not self.sign_open else 0)
        img = self._cache.get(key)
        if img is None:
            img = self._cache[key] = FA.entrance_sprite(self.open_amount, self.sign_open, self.time)
            if len(self._cache) > 160:
                self._cache.clear()
        surf.blit(img, self.pos)
        if self.highlight and self.zone.w:
            pygame.draw.rect(surf, (255, 214, 120), FA.ENTRANCE, 1)

    def draw_light(self, surf):
        """Over the room: warm light spilling in through the open door (stronger while it rises)."""
        k = max(0.0, min(1.0, self.open_amount))
        if self.room.hub.story.manager.arcade_reopened or k > 0:
            glow = warm_floor_light()
            level = 0.25 + 0.75 * k if not self.room.hub.story.manager.arcade_reopened else max(0.35, k)
            if level < 0.999:
                tmp = glow.copy()
                tmp.fill((int(255 * level),) * 3, special_flags=pygame.BLEND_RGB_MULT)
                glow = tmp
            surf.blit(glow, (0, 0), special_flags=pygame.BLEND_RGB_ADD)


class FinaleMochi(Prop):
    """Mochi waiting at the entrance (stages 3 and 4, and while the doors open). Not solid; not a Station (the dialogue
    is the story's, started by the director, not by pressing E on her)."""
    solid = False

    def __init__(self, room, pos=MOCHI_SPOT):
        self.room = room
        self.x, self.y = pos
        frame = FA.mochi()
        super().__init__(frame, (pos[0] - frame.get_width() // 2, pos[1] - frame.get_height() + 1), (pos[0] - 5, pos[1] - 3, 10, 4))
        self.time = 0.0
        self.force = False

    @property
    def present(self):
        return self.force or self.room.hub.story.manager.finale_stage in ENTRANCE_STAGES

    @property
    def sort_y(self):
        return self.y

    def update(self, dt):
        self.time += dt

    def draw_under(self, surf):
        if self.present:
            super().draw_under(surf)

    def draw(self, surf):
        if not self.present:
            return
        t = self.time
        eyes = "sleepy" if (t % 5.0) < 0.25 else "open"
        frame = FA.mochi(eyes) if eyes != "open" else self.sprite
        flip = pygame.transform.flip(frame, True, False)               # she faces Miao, to the left
        surf.blit(flip, (int(self.x) - frame.get_width() // 2, int(self.y) - frame.get_height() + 1))


class FinaleDirector:
    """Part C. Owned by the StoryDirector; `update` is called every frame with the room on screen."""
    WAIT = 1.4                                         # seconds the player has been standing in HOME before they talk

    def __init__(self, story):
        self.story = story
        self.wait = 0.0
        self.playing = False

    @property
    def manager(self):
        return self.story.manager

    def anchor(self):
        """Miao's waiting place: the entrance, in stages 3 and 4 (None otherwise)."""
        if self.manager.opening_done and self.manager.finale_stage in ENTRANCE_STAGES:
            return (MIAO_HOME, "entrance")
        return None

    def ready(self, room):
        story = self.story
        scenes = room.game.scenes
        return (room.room_id == MIAO_HOME and scenes.current is room and not scenes.transitioning
                and story.dialogue is None and story.log is None and story.cutscene is None
                and room.modal is None and room.arrival_grace <= 0 and room.active_play is None
                and not story.banner.busy and not self.manager.notifications
                and not any(p.activating for p in room.players)
                and story.guide.playing is None and story.guide.leading is None)

    def update(self, dt, room):
        if self.manager.finale_stage != 3 or self.playing:
            self.wait = 0.0
            return
        if not self.ready(room):
            self.wait = min(self.wait, self.WAIT * 0.5)
            return
        self.wait += dt
        if self.wait >= self.WAIT:
            self.wait = 0.0
            self.start(room)

    def start(self, room):
        story = self.story
        brain = story.brain
        player = room.player
        self.playing = True
        brain.place(MIAO_HOME, MIAO_SPOT, "right")
        brain.notify("talk", player)

        def done():
            self.playing = False
            brain.end_talk()
            self.manager.handle(FINALE_HOME_TALK)

        story.open_dialogue(room, player, FS.HOME_TALK, on_done=done)


def go_home(game):
    """The finale's recording is over: every scene closes and the player stands in HOME (the story goes on there)."""
    hub = game.hub
    home = hub.room("home")
    game.scenes.reset(home)
