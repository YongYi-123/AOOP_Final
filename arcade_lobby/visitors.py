"""VISITORS: the people who come back once the arcade has been reopened (THE LOST SIGNAL's permanent post-game world).

Not a crowd simulation: each room gets a small, fixed cast (HOME 4, ARCADE FLOOR 6, PRIZE PLAZA 6), each person with a
short script of stops (a spot, a way of standing, how long they stay) joined by straight walks along lanes that are
clear of every cabinet, counter and doorway. Some of them leave through the room's doorway now and then and come back
a little later (the only "arrival and departure"). They are NOT solid and have no prompt zone of their own bigger than
their feet, so they can never block a machine, a shop, a secret or the player; E on one says a line or two.

They exist only while the story says the arcade is open (QuestManager.arcade_reopened), or while the reopening scene
brings them in by hand (begin_arrivals). Nothing here saves anything: a reload simply rebuilds the same cast.
The stops are checked by test_finale.py against the real collision of each room.
"""
import math
import random
from dataclasses import dataclass, field

import pygame

from finale_art import visitor_sheet
from gfx import soft_shadow
from settings import VIEW_W
from story_dialogue import Line

SPEED = 34.0                        # px per second (the player walks faster)
WALK_FRAME = 0.14


@dataclass(frozen=True)
class Stop:
    pos: tuple                      # feet
    facing: str = "down"
    pose: str = "idle"              # idle / cheer / wave / sit(not used) : a key of the sprite sheet's pose frames
    stay: tuple = (4.0, 9.0)        # seconds spent here


@dataclass(frozen=True)
class VisitorSpec:
    key: str
    look: int                       # index into finale_art.VISITOR_LOOKS
    stops: tuple                    # Stops, visited in order and looped
    lines: tuple                    # what E gets from them (plain strings)
    leaves_by: tuple = ()           # () or a route (points) to the doorway; the last point is outside the picture
    away: tuple = (12.0, 28.0)      # seconds spent away, when they leave
    leave_every: int = 3            # they leave after this many stops
    arrive_from: tuple = ()         # the route they come in by (defaults to leaves_by reversed)


# ------------------------------------------------------------------ the cast of each room
HOME_CAST = (
    VisitorSpec("home_a", 0, (Stop((100, 150), "right", "idle", (5, 9)), Stop((140, 176), "down", "idle", (4, 8)),
                              Stop((100, 176), "up", "idle", (4, 8))),
                ("This lounge is so cozy. I could stay all day.", "Wait, I mean... I could come back all day.")),
    VisitorSpec("home_b", 1, (Stop((300, 150), "left", "idle", (6, 10)), Stop((330, 176), "left", "wave", (3, 5))),
                ("Is that your cat over there? Adorable.", "The rain on the window is perfect.")),
    VisitorSpec("home_c", 2, (Stop((250, 172), "up", "idle", (5, 9)), Stop((190, 150), "down", "idle", (5, 9))),
                ("I'm just waiting for my friend. The couch looks tempting, though.",),
                leaves_by=((200, 268), (200, 296)), leave_every=2),
    VisitorSpec("home_d", 3, (Stop((60, 130), "right", "idle", (6, 10)), Stop((120, 130), "down", "idle", (4, 6))),
                ("I'll just wander a bit. Everything is new to me!",), leaves_by=((200, 268), (200, 296)), leave_every=1),
)
ARCADE_CAST = (
    VisitorSpec("arc_a", 4, (Stop((120, 140), "down", "cheer", (3, 5)), Stop((160, 140), "down", "idle", (3, 6))),
                ("NEW HIGH SCORE! Did you see that? Did you SEE that?", "Okay, okay. One more round, then I'll stop bragging.")),
    VisitorSpec("arc_b", 5, (Stop((250, 238), "up", "idle", (6, 11)), Stop((290, 238), "up", "cheer", (2, 3))),
                ("Shh! The final round is starting!", "Did you see that combo? Unreal.")),
    VisitorSpec("arc_c", 6, (Stop((70, 236), "right", "idle", (5, 9)), Stop((70, 254), "right", "idle", (3, 6))),
                ("I was SO close. That machine cheated. Definitely cheated.", "...Fine. One more try. For honor.")),
    VisitorSpec("arc_d", 7, (Stop((80, 130), "down", "idle", (3, 5)), Stop((200, 130), "up", "idle", (3, 5)),
                             Stop((300, 130), "down", "idle", (3, 5)), Stop((200, 130), "down", "idle", (3, 5))),
                ("Racing... or fighting... or the claw machine? Too many choices. I love it.",)),
    VisitorSpec("arc_e", 0, (Stop((180, 154), "right", "idle", (4, 7)), Stop((340, 154), "left", "idle", (3, 6))),
                ("Best afternoon in ages! I'll be back tomorrow.", "Save me a machine!"),
                leaves_by=((330, 140), (360, 224), (396, 224)), leave_every=2),
    VisitorSpec("arc_f", 1, (Stop((340, 126), "down", "idle", (5, 8)), Stop((260, 126), "down", "idle", (4, 7))),
                ("Time to head home. That was fun.",), leaves_by=((330, 140), (360, 224), (396, 224)), leave_every=1),
)
PLAZA_CAST = (
    VisitorSpec("plz_a", 2, (Stop((178, 160), "up", "idle", (6, 10)), Stop((210, 160), "up", "idle", (4, 7))),
                ("Look at that plush! I NEED it.", "These prizes are so cute.")),
    VisitorSpec("plz_b", 3, (Stop((300, 160), "up", "idle", (4, 7)), Stop((330, 160), "up", "cheer", (2, 3))),
                ("One more capsule... just one more.", "A rare one! Hehe!")),
    VisitorSpec("plz_c", 4, (Stop((92, 160), "up", "idle", (6, 10)),),
                ("Mochi gave me the look. The 'you again' look.", "She still sold me the keychain, though.")),
    VisitorSpec("plz_d", 5, (Stop((222, 236), "left", "idle", (5, 8)), Stop((240, 250), "left", "idle", (3, 5))),
                ("The claw machine hates me. I love it anyway.", "So close! Next time.")),
    VisitorSpec("plz_e", 6, (Stop((140, 160), "down", "idle", (3, 6)), Stop((250, 160), "down", "idle", (3, 6)),
                             Stop((350, 160), "down", "idle", (3, 6))),
                ("Where should I spend my Tickets first?",)),
    VisitorSpec("plz_f", 7, (Stop((60, 240), "right", "idle", (5, 8)), Stop((100, 262), "right", "idle", (3, 6))),
                ("Time to head back to the lounge.", "I'm taking this plush home. Don't tell my cat."),
                leaves_by=((40, 232), (4, 232)), leave_every=2),
)
CASTS = {"home": HOME_CAST, "arcade_floor": ARCADE_CAST, "prize_plaza": PLAZA_CAST}
CAST_SIZES = {room: len(cast) for room, cast in CASTS.items()}
ARRIVAL_ROUTE = ((200, 296), (200, 268))           # HOME's entrance: where the reopening's visitors come in


class Visitor:
    """One person. Duck-typed like a prop (the room sorts and draws it) but never solid and not a Station."""
    solid = False
    prompt_label = "TALK"
    is_visitor = True

    def __init__(self, spec, rng):
        self.spec = spec
        self.rng = rng
        self.sheet = visitor_sheet(spec.look)
        self.stop_index = 0
        self.stops_done = 0
        first = spec.stops[0]
        self.x, self.y = float(first.pos[0]), float(first.pos[1])
        self.facing, self.pose = first.facing, first.pose
        self.state = "stay"
        self.left = rng.uniform(*first.stay) * rng.uniform(0.2, 1.0)
        self.route = []
        self.time = rng.uniform(0, 5)
        self.visible = True
        self.away_left = 0.0
        self.scripted = False
        self.talking = False
        self.highlight = False
        self.footprint = pygame.Rect(0, 0, 8, 4)
        self.rect = pygame.Rect(0, 0, 14, 20)
        self.zone = pygame.Rect(0, 0, 0, 0)
        self.shadow = soft_shadow(12, 4, 85)
        self._sync()

    # ------------------------------------------------------------ geometry
    @property
    def sort_y(self):
        return self.y

    def _sync(self):
        self.footprint = pygame.Rect(int(self.x) - 4, int(self.y) - 2, 8, 4)
        self.rect = pygame.Rect(int(self.x) - 7, int(self.y) - 19, 14, 20)
        self.zone = self.footprint.inflate(18, 14) if self.visible else pygame.Rect(-100, -100, 0, 0)

    # ------------------------------------------------------------ life
    def update(self, dt):
        self.time += dt
        if not self.visible:
            self.away_left -= dt
            if self.away_left <= 0 and not self.scripted:
                self._come_back()
            return
        if self.route:
            self._walk(dt)
        elif self.state == "stay" and not self.talking and not self.scripted:
            self.left -= dt
            if self.left <= 0:
                self._next_stop()
        self._sync()

    def _walk(self, dt):
        tx, ty = self.route[0]
        dx, dy = tx - self.x, ty - self.y
        d = math.hypot(dx, dy)
        step = SPEED * dt
        if d <= step:
            self.x, self.y = float(tx), float(ty)
            self.route.pop(0)
            if not self.route:
                self._arrived()
            return
        self.x += dx / d * step
        self.y += dy / d * step
        self.facing = ("right" if dx > 0 else "left") if abs(dx) >= abs(dy) else ("down" if dy > 0 else "up")
        self.pose, self.state = "walk", "walk"

    def _arrived(self):
        if self.state == "leave":
            self.visible, self.away_left = False, self.rng.uniform(*self.spec.away)
            return
        stop = self.spec.stops[self.stop_index]
        self.facing, self.pose, self.state = stop.facing, stop.pose, "stay"
        self.left = self.rng.uniform(*stop.stay)

    def _next_stop(self):
        self.stops_done += 1
        if self.spec.leaves_by and self.stops_done % self.spec.leave_every == 0:
            self.state = "leave"
            self.route = [tuple(p) for p in self.spec.leaves_by]
            return
        self.stop_index = (self.stop_index + 1) % len(self.spec.stops)
        stop = self.spec.stops[self.stop_index]
        self.route = [tuple(stop.pos)] if len(self.spec.stops) > 1 else []
        if not self.route:
            self.left = self.rng.uniform(*stop.stay)

    def _come_back(self):
        """They return through the doorway they left by and walk to their first stop."""
        path = [tuple(p) for p in reversed(self.spec.arrive_from or self.spec.leaves_by)]
        self.x, self.y = float(path[0][0]), float(path[0][1])
        self.visible = True
        self.stop_index = 0
        self.route = path[1:] + [tuple(self.spec.stops[0].pos)]
        self.state = "walk"

    def walk_in(self, route, to):
        """The reopening scene brings them in through the entrance: `route` from outside, then to the point `to`."""
        self.visible = True
        self.scripted = True
        self.x, self.y = float(route[0][0]), float(route[0][1])
        self.route = [tuple(p) for p in route[1:]] + [tuple(to)]
        self.state = "walk"
        self.on_arrive = None

    def release(self):
        """The scene is over: they carry on with their own script from where they stand."""
        self.scripted = False
        self.state, self.left = "stay", self.rng.uniform(2.0, 5.0)

    @property
    def arrived(self):
        return not self.route and self.visible

    # ------------------------------------------------------------ talk (E)
    def activate(self):
        self.highlight = True

    def interact(self, scene):
        lines = [Line("VISITOR", self.spec.lines[(self.stops_done + self.stop_index) % len(self.spec.lines)], "normal")]
        self.talking = True
        self.facing = "down"
        scene.hub.story.open_dialogue(scene, scene.acting_player or scene.player, lines, on_done=self._done_talking)

    def _done_talking(self):
        self.talking = False

    # ------------------------------------------------------------ draw
    def frame(self):
        frames = self.sheet[self.facing].get(self.pose) or self.sheet[self.facing]["idle"]
        if self.pose == "walk":
            return frames[int(self.time / WALK_FRAME) % len(frames)]
        if self.pose in ("cheer", "wave"):
            return frames[int(self.time / 0.22) % len(frames)]
        idle = self.sheet[self.facing]["idle"]
        return idle[int(self.time / 0.4) % len(idle)]

    def draw_under(self, surf):
        if self.visible:
            surf.blit(self.shadow, (int(self.x) - 6, int(self.y) - 3))

    def draw(self, surf):
        if not self.visible:
            return
        img = self.frame()
        hop = 1 if self.pose == "cheer" and int(self.time * 5) % 2 else 0
        surf.blit(img, (int(self.x) - img.get_width() // 2, int(self.y) - img.get_height() + 1 - hop))

    def draw_glow(self, surf):
        pass


class VisitorCrowd:
    """A room's visitors. `active` follows the story (the arcade has been reopened) unless a scene forces it on."""

    def __init__(self, room):
        self.room = room
        self.force = False
        rng = random.Random(f"visitors-{room.room_id}")
        self.members = [Visitor(spec, rng) for spec in CASTS.get(room.room_id, ())]
        self._built_active = False

    @property
    def active(self):
        return self.force or self.room.hub.story.manager.arcade_reopened

    def things(self):
        return self.members if self.active else []

    def update(self, dt):
        if not self.active:
            return
        for v in self.members:
            v.update(dt)

    def talkers(self):
        return [v for v in self.things() if v.visible]

    def reset_positions(self):
        for v in self.members:
            spec = v.spec
            first = spec.stops[0]
            v.x, v.y = float(first.pos[0]), float(first.pos[1])
            v.route, v.state, v.visible, v.scripted = [], "stay", True, False


def make_crowd(room):
    return VisitorCrowd(room)


_ = (field, VIEW_W)
