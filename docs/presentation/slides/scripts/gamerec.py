"""Headless recording harness for the real Neon Corner Arcade game (NO game code is modified).

The game is driven only through Game.step() with real key events (same approach as arcade_lobby/verify_main_story.py,
whose walking bot and minigame bots are re-used here in simplified form); every Nth frame of the real display surface is
written to an H.264 MP4.  Saves go to a throw-away folder; the real arcade_lobby/saves is never opened.
"""
import collections
import os
import shutil
import sys
import tempfile

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
LOBBY = os.path.join(ROOT, "arcade_lobby")
sys.path.insert(0, LOBBY)
os.chdir(LOBBY)

import numpy as np  # noqa: E402
import pygame  # noqa: E402
import imageio  # noqa: E402

import quests as Q  # noqa: E402
from game import Game  # noqa: E402
from local_session import LocalSession  # noqa: E402
from profile_manager import ProfileManager  # noqa: E402
from room_scene import BaseRoomScene  # noqa: E402

K = pygame
DT = 1 / 60
OUT = os.path.join(ROOT, "docs", "presentation", "slides", "media")
SEG = os.path.join(OUT, "_segments")
os.makedirs(SEG, exist_ok=True)

game = None
held = set()


# ------------------------------------------------------------------ recorder
class Recorder:
    """Records every 2nd game frame (30 fps).  scale: integer nearest-neighbour upscale (pixel art stays sharp)."""

    def __init__(self):
        self.writer = None
        self.n = 0
        self.on = False
        self.frames_written = 0
        self.size = None

    def start(self, path, scale=2):
        self.stop()
        self.path, self.scale, self.n = path, scale, 0
        self.writer = imageio.get_writer(path, fps=30, codec="libx264", quality=None, macro_block_size=2,
                                         ffmpeg_params=["-crf", "22", "-preset", "medium", "-pix_fmt", "yuv420p",
                                                        "-movflags", "+faststart"])
        self.on = True
        self.frames_written = 0

    def pause(self):
        self.on = False

    def resume(self):
        if self.writer:
            self.on = True

    def grab(self, surface=None):
        if not self.on or self.writer is None:
            return
        self.n += 1
        if self.n % 2:
            return
        surf = surface if surface is not None else game.screen
        arr = pygame.surfarray.array3d(surf).swapaxes(0, 1)
        if self.scale > 1:
            arr = arr.repeat(self.scale, 0).repeat(self.scale, 1)
        self.size = (arr.shape[1], arr.shape[0])
        self.writer.append_data(np.ascontiguousarray(arr))
        self.frames_written += 1

    def stop(self):
        if self.writer:
            self.writer.close()
            self.writer = None
            self.on = False
            print(f"  wrote {self.path}  {self.frames_written} frames = {self.frames_written / 30:.1f}s  size={self.size}",
                  flush=True)


rec = Recorder()


def say(*a):
    print("  ", *a, flush=True)


# ------------------------------------------------------------------ session
def make_game(stage="live", tokens=50, tickets=60, debug=True):
    """A throw-away profile (like docs/presentation/prepare_demo_save.py) and a running Game on it."""
    global game
    pygame.init()
    tmp = tempfile.mkdtemp(prefix="rec_saves_")
    manager = ProfileManager(os.path.join(tmp, "saves"))
    profile = manager.create_profile("DEMO-LIVE")
    tutorial = ["grand_tour", "meet_the_locals", "arcade_explorer", "earn_some_rewards"]
    if stage == "live":
        profile.set_story({"opening_done": True, "completed": tutorial[:2], "flags": {n: True for n in Q.TOUR_EVENTS}})
    else:
        profile.set_story({"opening_done": True, "completed": tutorial, "flags": {n: True for n in Q.TOUR_EVENTS}})
    profile.add_tokens(tokens - profile.tokens, "DEMO") if tokens > profile.tokens else None
    profile.add_tickets(tickets)
    game = Game(profiles=manager, debug=debug)
    game.start_session(LocalSession(profile), from_menu=False)
    for _ in range(30):
        game.step([], DT)
    held.clear()
    settle(10)
    return game, tmp


# ------------------------------------------------------------------ frames and keys
def ev(t, k, u=""):
    return pygame.event.Event(t, key=k, mod=0, unicode=u, scancode=0)


def step(events=()):
    game.step(list(events), DT)
    rec.grab()


def frames(n, events=()):
    for i in range(n):
        step(events if i == 0 else ())


def seconds(s):
    frames(int(round(s / DT)))


def hold(keys):
    keys = set(keys)
    events = [ev(K.KEYUP, k) for k in held - keys] + [ev(K.KEYDOWN, k) for k in keys - held]
    held.clear()
    held.update(keys)
    return events


def release():
    if held:
        step(hold(()))


def tap(k, u="", after=1):
    release()
    step([ev(K.KEYDOWN, k, u)])
    step([ev(K.KEYUP, k)])
    if after > 1:
        frames(after - 1)


def scene():
    return game.scenes.current


def room():
    s = scene()
    return s if isinstance(s, BaseRoomScene) else None


def story():
    return game.hub.story


def manager():
    return game.hub.story.manager


def profile():
    return game.session.primary.profile


def wait_for(cond, limit=20.0, what=""):
    for _ in range(int(limit / DT)):
        if cond():
            return True
        step()
    say(f"(timed out waiting for {what})")
    return False


def read_dialogue(limit=80):
    n = 0
    while story().dialogue is not None and n < limit:
        seconds(0.9)
        if story().dialogue is None:
            break
        tap(K.K_e, after=3)
        n += 1
    return n


def settle(max_s=12.0):
    for _ in range(int(max_s / DT)):
        r = room()
        if story().dialogue is not None:
            read_dialogue()
            continue
        if r is not None and r.popup is not None:
            seconds(0.6)
            tap(K.K_e, after=20)
            if r.popup is not None:
                tap(K.K_ESCAPE, after=20)
            continue
        if game.scenes.transitioning or (r is not None and (story().locked or r.leaving)):
            step()
            continue
        if r is not None:
            return r
        step()
    return room()


DIRS = {(0, -4): K.K_w, (0, 4): K.K_s, (-4, 0): K.K_a, (4, 0): K.K_d}


def plan(r, goal_rect, start):
    p = r.players[0]
    solids = r.solids + r.cats.blockers(p) + story().blockers(r, p)
    fw, fh = p.FEET_W, p.FEET_H

    def free(x, y):
        feet = pygame.Rect(x - fw // 2 - 1, y - fh - 1, fw + 2, fh + 2)
        if feet.left < 0 or feet.right > 400 or feet.top < 0 or feet.bottom > 300:
            return False
        return not any(feet.colliderect(s) for s in solids)

    def goal(x, y):
        return pygame.Rect(x - fw // 2, y - fh, fw, fh).colliderect(goal_rect)

    sx, sy = start
    prev = {(sx, sy): None}
    q = collections.deque([(sx, sy)])
    end = None
    while q:
        node = q.popleft()
        if goal(*node):
            end = node
            break
        for d in DIRS:
            n = (node[0] + d[0], node[1] + d[1])
            if n in prev or not free(*n):
                continue
            prev[n] = node
            q.append(n)
    if end is None:
        return None
    path = []
    while end is not None:
        path.append(end)
        end = prev[end]
    return path[::-1]


def walk_to(goal_rect, limit=40.0, label=""):
    frames_left = int(limit / DT)
    stuck, last = 0, None
    start_room = settle()
    while frames_left > 0:
        r = settle()
        if r is None or r is not start_room:
            release()
            return r is not None
        p = r.players[0]
        if p.feet.colliderect(goal_rect):
            release()
            return True
        path = plan(r, goal_rect, (int(p.x), int(p.y)))
        if not path or len(path) < 2:
            step(hold([K.K_s if p.y < 200 else K.K_w]))
            frames(4)
            frames_left -= 5
            continue
        for node in path[1:8]:
            for _ in range(30):
                frames_left -= 1
                if story().dialogue is not None or room() is not r or r.popup is not None:
                    break
                dx, dy = node[0] - p.x, node[1] - p.y
                if abs(dx) < 1.5 and abs(dy) < 1.5:
                    break
                k = (K.K_d if dx > 0 else K.K_a) if abs(dx) >= abs(dy) else (K.K_s if dy > 0 else K.K_w)
                step(hold([k]))
                if p.feet.colliderect(goal_rect):
                    break
            if p.feet.colliderect(goal_rect) or room() is not r:
                break
        pos = (int(p.x), int(p.y))
        stuck = stuck + 1 if pos == last else 0
        last = pos
        if stuck > 6:
            step(hold([K.K_s]))
            frames(10)
            stuck = 0
    release()
    say(f"(walk to {label} gave up)")
    return False


def through_door(target_room):
    r = settle()
    door = next(e for e in r.exits if e.target == target_room)
    walk_to(door.trigger, label=f"door to {target_room}")
    wait_for(lambda: room() is not None and room().room_id == target_room and not game.scenes.transitioning, 10,
             f"room {target_room}")
    frames(10)
    return settle()


def go_to_room(target):
    r = settle()
    if r.room_id == target:
        return r
    if r.room_id != "home":
        r = through_door("home")
    if target != "home":
        r = through_door(target)
    return r


def find(r, label=None, machine=None, kind=None):
    for m in r.interactables:
        if machine is not None and getattr(m, "id", None) == machine:
            return m
        if label is not None and getattr(m, "prompt_label", None) == label:
            return m
        if kind is not None and type(m).__name__ == kind:
            return m
    raise LookupError((label, machine, kind))


def approach(target_room, label=None, machine=None, kind=None):
    """Walk to a machine/station until its [E] prompt is live (does NOT press E)."""
    r = go_to_room(target_room)
    thing = find(r, label, machine, kind)
    z = thing.zone
    middle = pygame.Rect(z.centerx - 4, z.y, 8, z.h)
    for attempt in range(4):
        walk_to(middle if attempt < 2 else z, label=label or machine or kind)
        frames(3)
        r = room()
        if r is not None and r.players[0].nearby is thing:
            return thing
        settle()
    raise RuntimeError(f"could not reach {label or machine or kind}")


def use(target_room, label=None, machine=None, kind=None, until=None, wait=8.0):
    approach(target_room, label, machine, kind)
    tap(K.K_e, after=20)
    for _ in range(3):
        rr = room()
        if rr is not None and scene() is rr and (rr.panel is not None or rr.interaction is not None):
            tap(K.K_e, after=20)
    if until is None or wait_for(lambda: until(scene()) and not game.scenes.transitioning, wait, "screen"):
        frames(5)
        return scene()
    raise RuntimeError("use failed")


def back_to_room(limit=10):
    for _ in range(limit):
        if room() is not None and not game.scenes.transitioning:
            return settle()
        release()
        tap(K.K_ESCAPE, after=30)
    wait_for(lambda: room() is not None, 10, "room")
    return settle()
