"""Shared headless-capture helpers for the README media (see make_readme_media.py).

Everything runs on a throw-away profile in a temporary folder: arcade_lobby/saves and puzzle_maze/profiles are never opened.
"""
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOBBY = os.path.join(ROOT, "arcade_lobby")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
for p in (ROOT, LOBBY):
    if p not in sys.path:
        sys.path.insert(0, p)
os.chdir(LOBBY)

import pygame  # noqa: E402

from game import Game  # noqa: E402
from local_session import LocalSession  # noqa: E402
from profile_manager import ProfileManager  # noqa: E402

K = pygame
DT = 1 / 30
TUTORIAL = ["grand_tour", "meet_the_locals", "arcade_explorer", "earn_some_rewards"]


class Session:
    """A temporary profile and a running Game. Frames are recorded as raw RGB bytes from the game's own canvas."""

    def __init__(self, tokens=40, tickets=0):
        self.tmp = tempfile.mkdtemp(prefix="readme_media_")
        manager = ProfileManager(self.tmp)
        profile = manager.create_profile("Player")
        profile.add_tokens(tokens, "README MEDIA")
        profile.add_tickets(tickets) if tickets else None
        profile.set_story({"opening_done": True, "completed": list(TUTORIAL), "flags": {}})
        self.game = Game(profiles=manager)
        self.game.start_session(LocalSession(profile), from_menu=False)
        self.profile = profile
        self.held = set()
        self.rec = None
        self.every = 2
        self.n = 0
        self.step(30)
        self.clear_popups()

    def close(self):
        self.game.quit()
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ------------------------------------------------------------ input and time
    def _ev(self, t, key):
        return pygame.event.Event(t, key=key, mod=0, unicode="", scancode=0)

    def step(self, n=1, events=()):
        for i in range(n):
            self.game.step(list(events) if i == 0 else [], DT)
            self.n += 1
            if self.rec is not None and self.n % self.every == 0:
                self.rec.append(self.grab())

    def hold(self, *keys):
        keys = set(keys)
        ev = [self._ev(K.KEYUP, k) for k in self.held - keys] + [self._ev(K.KEYDOWN, k) for k in keys - self.held]
        self.held = keys
        return ev

    def frames(self, n, *keys):
        ev = self.hold(*keys)
        self.step(n, ev)

    def release(self):
        if self.held:
            self.step(1, self.hold())

    def tap(self, key, after=2):
        self.release()
        self.step(1, [self._ev(K.KEYDOWN, key)])
        self.step(1, [self._ev(K.KEYUP, key)])
        if after > 1:
            self.step(after - 1)

    def clear_popups(self):
        for _ in range(60):
            self.step(20)
            if getattr(self.scene, "modal", None) is not None:
                self.tap(K.K_e, 2)
            elif not self.game.hub.story.banner.busy and not self.game.hub.story.manager.notifications:
                break
        self.step(5)

    # ------------------------------------------------------------ the screen
    @property
    def scene(self):
        return self.game.scenes.current

    def view(self):
        """What is on screen: the 400x300 pixel canvas, or the window itself for the full-resolution scenes (Retro Racer),
        scaled to 400x300 so every clip has the same size."""
        if getattr(self.scene, "full_resolution", False):
            screen = self.game.screen
            return pygame.transform.smoothscale(screen, (400, 300)) if screen.get_size() != (400, 300) else screen
        return self.game.canvas

    def grab(self):
        surf = self.view()
        return surf.get_size(), pygame.image.tobytes(surf, "RGB")

    def shot(self, path):
        pygame.image.save(self.view(), path)

    def record(self, every=2):
        self.rec, self.every = [], every

    def stop(self):
        frames, self.rec = self.rec or [], None
        return frames

    # ------------------------------------------------------------ the hub
    def room(self, room_id):
        from room_testing import goto_room
        self.release()
        room = goto_room(self.game, room_id)
        self.step(20)
        return room

    def player(self):
        return self.game.hub.player

    def place(self, x, y):
        p = self.player()
        p.x, p.y = float(x), float(y)
        self.step(3)

    def walk_to(self, x, y, limit=400, speed_keys=True):
        """Hold the movement keys toward (x, y) like a player would (axis by axis, close enough to read as walking)."""
        p = self.player()
        for _ in range(limit):
            dx, dy = x - p.x, y - p.y
            if abs(dx) < 3 and abs(dy) < 3:
                break
            keys = []
            if abs(dx) >= 3:
                keys.append(K.K_d if dx > 0 else K.K_a)
            elif abs(dy) >= 3:
                keys.append(K.K_s if dy > 0 else K.K_w)
            self.frames(1, *keys)
        self.release()

    def machine(self, room, machine_id):
        for m in room.machines:
            if getattr(m, "id", None) == machine_id:
                return m
        raise KeyError(machine_id)

    def use_station(self, room, station):
        """Stand at a station (claw, capsule ...) and press E."""
        z = station.zone
        self.place(z.centerx, z.bottom - 3)
        self.step(4)
        self.tap(K.K_e, 20)
        for _ in range(3):
            if self.scene is room and (room.panel is not None or room.interaction is not None):
                self.tap(K.K_e, 20)
        self.step(30)
        return self.scene

    def use(self, room, machine_id=None, label=None, wait=300):
        """Stand at a machine / station and press E; confirm a PLAY prompt. Returns the new scene."""
        thing = self.machine(room, machine_id) if machine_id else next(t for t in room.interactables if label in repr(getattr(t, "label", t)))
        z = thing.zone
        self.place(z.centerx, z.bottom - 3)
        self.step(4)
        self.tap(K.K_e, 20)
        for _ in range(3):
            if self.scene is room and (room.panel is not None or room.interaction is not None):
                self.tap(K.K_e, 20)
        for _ in range(wait):
            if self.scene is not room and not self.game.scenes.transitioning:
                break
            self.step()
        self.step(10)
        return self.scene
