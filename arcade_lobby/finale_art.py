"""Pixel art for THE LOST SIGNAL. Everything is drawn from code (like the rest of the game), cached, and built from the
game's own pieces: the Trial 01 bedroom (golden_age_art), the Trial 02 tournament hall and its people (unbeaten_art), the
Trial 03 shutdown film (final_challenge_art), the player sprite sheet (player.py), Miao Meow (miao_meow.py) and Mochi
(shopkeeper.py). Nothing in those modules is changed; this file only reads them.

New art made for the finale: Kevin (a bust for his recording, a small walking sprite, a face for the dialogue box), CORE's
terminal screens, the CRT "recording" look, the five Kevin-and-Miao memories, the HOME entrance (shutter, sign, light) and
the visitors' sprites.

Kevin's colours are the ones the Dungeon Maze workshop photograph already gives him (puzzle_maze/memory_photo.py:
sage hoodie, dark green-grey hair, warm skin), so he is the same person.

Composition note: the "zoomed" pictures (Kevin's recording, Miao's memories) are composed on a 200x150 canvas with the
game's own sprites at 1:1 and shown at 2:1, so every pixel in them is the same chunky size.
"""
import math
import random

import pygame

import golden_age_art as GA
import unbeaten_art as UA
from gfx import outlined, scale_color, soft_shadow
from miao_meow import miao_frame
from player import PlayerLook, player_sheet
from settings import VIEW_H, VIEW_W
from shopkeeper import mochi_frame
from ui import draw_text

SIZE = (VIEW_W, VIEW_H)
HALF = (VIEW_W // 2, VIEW_H // 2)
INK = (20, 14, 30)
WARM = (255, 214, 150)
GOLD = (255, 214, 90)
CYAN = (120, 230, 255)
MAGENTA = (230, 110, 200)

_cache = {}


def cached(fn):
    def inner(*a):
        key = (fn.__name__, a)
        if key not in _cache:
            _cache[key] = fn(*a)
        return _cache[key]
    inner.__name__, inner.__doc__ = fn.__name__, fn.__doc__
    return inner


def R(s, color, x, y, w=1, h=1):
    s.fill(color, (x, y, w, h))


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def zoom2(canvas):
    return pygame.transform.scale(canvas, SIZE)


# ------------------------------------------------------------------ Kevin
KEVIN_LOOK = PlayerLook("Kevin", shirt=(139, 164, 156), shirt_dark=(87, 116, 116), beanie=(55, 64, 61), beanie_dark=(38, 46, 44),
                        pom=(55, 64, 61), skin=(231, 193, 147), blush=(196, 148, 118), eye=(41, 49, 49), hair=(55, 64, 61),
                        outline=(39, 48, 49), accent=(127, 171, 162), hair_style="short", eyes="dot")
HOODIE, HOODIE_DK, HOODIE_HI = (139, 164, 156), (96, 124, 120), (170, 194, 184)
SKIN, SKIN_DK, BLUSH = (231, 193, 147), (200, 156, 112), (226, 150, 132)
HAIR, HAIR_HI = (55, 64, 61), (86, 98, 92)
EDGE = (39, 48, 49)


def kevin_sheet():
    return player_sheet(KEVIN_LOOK)


@cached
def kevin_face_sprite(mood="normal"):
    """A 16x16 head-and-shoulders crop of his walking sprite for the dialogue box's framed portrait."""
    frame = kevin_sheet()["down"]["idle"][7 if mood == "gentle" else 0]
    out = pygame.Surface((16, 16), pygame.SRCALPHA)
    out.blit(frame, (1, 0))
    return out


@cached
def visitor_face_sprite():
    out = pygame.Surface((16, 16), pygame.SRCALPHA)
    out.blit(visitor_sheet(0)["down"]["idle"][0], (1, 0))
    return out


def _glasses(s, x, y):
    for gx in (x, x + 13):
        pygame.draw.rect(s, EDGE, (gx, y, 11, 9), 1)
    R(s, EDGE, x + 11, y + 3, 2, 1)


@cached
def kevin_bust(eyes="open", mouth="neutral", arm=0, brow=0, gaze=0):
    """Kevin at his desk, seen from the camera: 64x96 with a 1px outline (the hoodie runs off the bottom of the picture).
    eyes: open / closed (a blink) / happy (a smile line); mouth: neutral / smile / open / laugh / tiny;
    arm: 0 down, 1 right hand scratching his hair; brow: 0 flat, 1 raised, -1 worried; gaze: -1 left, 0 camera, 1 right."""
    s = pygame.Surface((64, 96), pygame.SRCALPHA)
    # shoulders and hoodie
    pygame.draw.polygon(s, HOODIE, [(2, 96), (6, 54), (20, 48), (44, 48), (58, 54), (62, 96)])
    pygame.draw.polygon(s, HOODIE_DK, [(2, 96), (6, 54), (12, 52), (10, 96)])
    pygame.draw.polygon(s, HOODIE_DK, [(62, 96), (58, 54), (52, 52), (54, 96)])
    R(s, HOODIE_HI, 20, 49, 24, 1)
    pygame.draw.polygon(s, HOODIE_DK, [(20, 48), (44, 48), (38, 58), (32, 62), (26, 58)])    # the hood's collar
    R(s, (222, 226, 214), 29, 57, 1, 14)
    R(s, (222, 226, 214), 34, 57, 1, 12)                                                      # drawstrings
    R(s, HOODIE_DK, 24, 80, 16, 1)
    pygame.draw.arc(s, (38, 40, 52), (16, 44, 32, 22), math.pi, math.tau, 2)                 # headphones round his neck
    R(s, (38, 40, 52), 15, 52, 3, 7)
    R(s, (38, 40, 52), 46, 52, 3, 7)
    R(s, (92, 210, 190), 15, 55, 3, 1)
    R(s, (92, 210, 190), 46, 55, 3, 1)
    # neck, head
    R(s, SKIN_DK, 27, 40, 10, 10)
    pygame.draw.ellipse(s, SKIN, (16, 8, 32, 36))
    R(s, SKIN_DK, 16, 26, 2, 6)
    R(s, SKIN_DK, 46, 26, 2, 6)                                                               # ears
    # hair: a messy dark cap with a few strands that stick up
    pygame.draw.ellipse(s, HAIR, (14, 3, 36, 22))
    R(s, SKIN, 20, 18, 24, 7)
    for x, h in ((17, 5), (23, 7), (30, 6), (37, 7), (43, 5)):
        R(s, HAIR, x, 4 - h // 2, 4, h)
    R(s, HAIR_HI, 22, 6, 8, 1)
    R(s, HAIR_HI, 33, 7, 6, 1)
    R(s, HAIR, 14, 16, 4, 10)
    R(s, HAIR, 46, 16, 4, 10)
    R(s, HAIR, 24, 18, 5, 4)
    R(s, HAIR, 36, 19, 5, 3)                                                                  # a fringe
    # brows, eyes, glasses
    by = 24 - (1 if brow > 0 else 0)
    R(s, HAIR, 21, by - (1 if brow < 0 else 0), 8, 2)
    R(s, HAIR, 35, by + (1 if brow < 0 else 0) - (1 if brow > 0 else 0), 8, 2)
    ex = {-1: -1, 0: 0, 1: 1}[gaze]
    for cx in (25, 39):
        if eyes == "open":
            R(s, (255, 255, 255), cx - 3, 29, 7, 5)
            R(s, (41, 49, 49), cx - 1 + ex, 29, 3, 5)
            R(s, (255, 255, 255), cx + ex, 30, 1, 1)
        elif eyes == "closed":
            R(s, (41, 49, 49), cx - 3, 32, 7, 1)
        else:                                                                                  # happy: an upturned arc
            R(s, (41, 49, 49), cx - 3, 32, 2, 1)
            R(s, (41, 49, 49), cx - 1, 31, 3, 1)
            R(s, (41, 49, 49), cx + 2, 32, 2, 1)
    _glasses(s, 20, 27)
    R(s, (255, 255, 255, 90), 21, 28, 3, 1)
    # cheeks, nose, mouth
    R(s, BLUSH, 21, 37, 4, 2)
    R(s, BLUSH, 40, 37, 4, 2)
    R(s, SKIN_DK, 31, 34, 2, 3)
    my = 40
    if mouth == "smile":
        R(s, EDGE, 27, my, 1, 1); R(s, EDGE, 28, my + 1, 8, 1); R(s, EDGE, 36, my, 1, 1)
        R(s, (255, 255, 255), 29, my + 1, 6, 1)
    elif mouth == "open":
        R(s, EDGE, 28, my, 8, 5)
        R(s, (160, 70, 80), 29, my + 2, 6, 2)
    elif mouth == "laugh":
        R(s, EDGE, 26, my - 1, 12, 6)
        R(s, (255, 255, 255), 27, my, 10, 2)
        R(s, (170, 70, 84), 28, my + 3, 8, 2)
    elif mouth == "tiny":
        R(s, EDGE, 30, my + 1, 4, 3)
    else:
        R(s, EDGE, 28, my + 1, 8, 1)
    if arm:                                                                                    # one hand up in his hair
        pygame.draw.polygon(s, HOODIE, [(52, 72), (60, 60), (60, 38), (54, 14), (46, 12), (50, 40), (46, 58)])
        pygame.draw.polygon(s, HOODIE_DK, [(52, 72), (60, 60), (60, 50), (53, 58)])
        pygame.draw.circle(s, SKIN, (48, 11), 5)
        for fx in (44, 46, 48, 50):
            R(s, SKIN_DK, fx, 6, 1, 3)
    return outlined(s, EDGE)


@cached
def desk_backdrop():
    """Kevin's room as his webcam sees it: wallpaper, bookshelf, window, posters, his desk with the old computer, the Miao
    plushie and a noodle cup. 200x150 (shown at 2:1)."""
    w, h = HALF
    s = GA.room_shell().subsurface((100, 8, w, h)).copy()
    for sprite, pos in ((GA.bookshelf(), (4, 14)), (GA.window(), (74, 4)), (GA.poster("arcade"), (136, 10)),
                        (GA.poster("quest"), (166, 12)), (GA.wall_clock(), (56, 2))):
        GA.put(s, sprite, *pos)
    for x in (24, 66, 108, 150, 186):                                                             # fairy lights
        s.blit(GA.bulb(True), (x - 2, 1 + (x // 5) % 3))
    GA.put(s, GA.desk(), 40, 100)
    GA.put(s, GA.crt("on"), 136, 70)
    GA.put(s, GA.small_lamp(True), 60, 78)
    GA.put(s, GA.noodle_cup(), 58, 94)
    GA.put(s, GA.plushie(), 4, 84)                                                                # (the Miao plushie from Trial 01)
    GA.put(s, GA.coffee_mug(), 116, 100)
    GA.put(s, GA.cookie_jar(), 160, 94)
    GA.put(s, GA.homework(), 150, 124)
    GA.put(s, GA.textbook(), 12, 120)
    return s


def _warm_light(canvas, cx, cy, r, color, k=1.0):
    img = GA.tinted_light(r, color, k, 1.0)
    canvas.blit(img, img.get_rect(center=(cx, cy)), special_flags=pygame.BLEND_RGB_ADD)


def kevin_recording(t, state):
    """One frame of Kevin's recording (400x300). `state` carries the face: eyes, mouth, arm, brow, gaze, bob (px), lean (px),
    plus `miao` (bool: show Miao's plushie glow) and `dim` (0..1 a quiet moment's extra darkness)."""
    canvas = desk_backdrop().copy()
    shade = pygame.Surface(HALF)
    shade.fill((196, 178, 160))
    canvas.blit(shade, (0, 0), special_flags=pygame.BLEND_RGB_MULT)                               # a lamp-lit evening
    _warm_light(canvas, 66, 78, 54, (150, 100, 50))
    _warm_light(canvas, 152, 80, 40, (30, 80, 70), 0.9)                                           # the CRT's glass
    bust = kevin_bust(state.get("eyes", "open"), state.get("mouth", "neutral"), state.get("arm", 0), state.get("brow", 0),
                      state.get("gaze", 0))
    bob = state.get("bob", 0)
    sway = state.get("lean", 0)
    canvas.blit(bust, (68 + sway, HALF[1] - bust.get_height() + 4 + bob))
    out = zoom2(canvas)
    return out


@cached
def _scan_overlay():
    s = pygame.Surface(SIZE, pygame.SRCALPHA)
    for y in range(0, VIEW_H, 2):
        s.fill((0, 0, 0, 52), (0, y, VIEW_W, 1))
    for i in range(14):
        a = int(110 * (1 - i / 13) ** 2)
        pygame.draw.rect(s, (0, 0, 0, a), (i, i, VIEW_W - 2 * i, VIEW_H - 2 * i), 1)
    return s


def crt_overlay(surf, t, label="ARCHIVED RECORDING", rec=True, noise=1.0):
    """Scanlines, a rolling bar, a little analog noise and the REC mark. Subtle: the picture stays readable."""
    surf.blit(_scan_overlay(), (0, 0))
    rng = random.Random(int(t * 14))
    for _ in range(int(46 * noise)):
        x, y = rng.randrange(VIEW_W), rng.randrange(VIEW_H)
        v = rng.randrange(120, 230)
        surf.fill((v, v, v), (x, y, rng.choice((1, 1, 2, 3)), 1)) if rng.random() < 0.35 else None
    roll = (t * 36) % (VIEW_H + 80) - 40
    band = pygame.Surface((VIEW_W, 16), pygame.SRCALPHA)
    band.fill((255, 240, 220, 12))
    surf.blit(band, (0, int(roll)))
    if rng.random() < 0.05:                                                                       # an occasional tracking glitch
        y = rng.randrange(20, VIEW_H - 60)
        surf.blit(surf.subsurface((0, y, VIEW_W, 3)).copy(), (rng.choice((-3, 3)), y))
    if rec:
        if int(t * 1.6) % 2 == 0:
            pygame.draw.circle(surf, (230, 60, 60), (22, 18), 4)
        draw_text(surf, "REC", (30, 15), (240, 230, 220))
    draw_text(surf, label, (VIEW_W - 14, 15), (230, 220, 200), anchor="topright")


# ------------------------------------------------------------------ people (visitors, the crowd, staff)
VISITOR_LOOKS = (
    ("a", (232, 120, 150), (60, 40, 70), "short"), ("b", (110, 170, 230), (150, 100, 60), "short"),
    ("c", (250, 200, 90), (30, 24, 40), "short"), ("d", (140, 210, 150), (200, 120, 70), "short"),
    ("e", (180, 140, 240), (86, 56, 40), "short"), ("f", (240, 150, 100), (40, 40, 60), "short"),
    ("g", (120, 210, 220), (210, 180, 90), "short"), ("h", (230, 100, 100), (70, 50, 40), "short"),
)


@cached
def visitor_sheet(i):
    key, shirt, hair, style = VISITOR_LOOKS[i % len(VISITOR_LOOKS)]
    return UA.person_sheet(UA.person_look(f"visitor-{key}", shirt, hair, hair_style=style))


def mochi(eyes="open"):
    return mochi_frame("sit", eyes)


# ------------------------------------------------------------------ the five memories of Kevin and Miao
def _grade(canvas, tint=(255, 226, 190), vignette=True):
    """Warm, a little faded: the look of something remembered."""
    canvas.blit(canvas.copy(), (0, 0))
    shade = pygame.Surface(canvas.get_size())
    shade.fill(tint)
    canvas.blit(shade, (0, 0), special_flags=pygame.BLEND_RGB_MULT)


def _person_frame(look_sheet, facing="down", pose="idle", index=0):
    frames = look_sheet[facing][pose]
    return frames[index % len(frames)]


def _blit_feet(canvas, img, x, y):
    canvas.blit(soft_shadow(img.get_width(), 4, 90), (x - img.get_width() // 2, y - 3))
    canvas.blit(img, (x - img.get_width() // 2, y - img.get_height()))


def _miao(eyes="open", pose="sit", level=3, flip=False):
    f = miao_frame(pose, eyes, level=level)
    return pygame.transform.flip(f, flip, False)


def _sparkles(canvas, cx, cy, t, n=6, r=10, color=(255, 232, 150)):
    for i in range(n):
        a = i / n * math.tau + t * 2
        d = r * (0.5 + 0.5 * math.sin(t * 3 + i))
        x, y = int(cx + math.cos(a) * d), int(cy + math.sin(a) * d * 0.7)
        R(canvas, color, x, y, 1, 1)
        if (int(t * 6) + i) % 3 == 0:
            R(canvas, (255, 255, 255), x - 1, y, 3, 1)
            R(canvas, (255, 255, 255), x, y - 1, 1, 3)


@cached
def _workshop_wall():
    w, h = HALF
    s = GA.room_shell().subsurface((100, 8, w, h)).copy()
    return s


def memory_late_nights(t):
    """Kevin codes late at his desk; Miao sleeps on the keyboard."""
    c = desk_backdrop().copy()
    dark = pygame.Surface(HALF)
    dark.fill((110, 110, 150))
    c.blit(dark, (0, 0), special_flags=pygame.BLEND_RGB_MULT)                                      # it is night
    _warm_light(c, 66, 78, 48, (170, 110, 50))
    _warm_light(c, 150, 86, 44, (40, 120, 100), 0.9 + 0.1 * math.sin(t * 5))
    GA.put(c, GA.keyboard(), 100, 108)
    kev = _person_frame(kevin_sheet(), "up", "idle", int(t * 6))
    _blit_feet(c, kev, 118, 138)
    z = int(t * 1.5) % 3
    cat = _miao("closed")
    c.blit(cat, (100, 99 + (1 if int(t * 2) % 2 else 0)))                                          # asleep on the keyboard
    for i in range(z + 1):
        draw_text(c, "z", (124 + i * 5, 90 - i * 6), (230, 230, 255))
    for i in range(5):                                                                              # lines of code climb the CRT
        R(c, (90, 255, 190), 142, 76 + (i * 3 + int(t * 8)) % 14, 6 + (i * 5) % 11, 1)
    out = zoom2(c)
    return out


def memory_crown(t):
    """Kevin holds out a tiny golden crown; Miao looks up; it settles on her head with a sparkle."""
    c = desk_backdrop().copy()
    shade = pygame.Surface(HALF)
    shade.fill((225, 200, 170))
    c.blit(shade, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    _warm_light(c, 100, 120, 70, (170, 120, 60))
    k = ease((t - 1.0) / 2.0)
    kev = _person_frame(kevin_sheet(), "down", "idle", int(t * 4))
    _blit_feet(c, kev, 84, 148)
    cat = _miao("open" if t < 3.5 else "happy", "sit")
    cat_pos = (108, 132)
    if t < 3.0:                                                                                     # her crown is hidden until he gives it
        hidden = cat.copy()
        for x in range(1, 9):
            for y in range(0, 5):
                px = hidden.get_at((x, y))
                if px[3] and px[0] > 200 and px[1] > 150 and px[2] < 140:
                    hidden.set_at((x, y), (0, 0, 0, 0))
        cat = hidden
    c.blit(soft_shadow(20, 4, 90), (cat_pos[0], cat_pos[1] + 14))
    c.blit(cat, cat_pos)
    # the crown travels from his hand to her head
    sx, sy, ex, ey = 92, 130, cat_pos[0] + 6, cat_pos[1] + 2
    cx, cy = lerp(sx, ex, k), lerp(sy, ey, k) - 8 * math.sin(k * math.pi)
    if t < 3.0:
        pygame.draw.polygon(c, GOLD, [(int(cx) - 3, int(cy) + 2), (int(cx) - 3, int(cy) - 1), (int(cx) - 1, int(cy)),
                                      (int(cx), int(cy) - 2), (int(cx) + 1, int(cy)), (int(cx) + 3, int(cy) - 1),
                                      (int(cx) + 3, int(cy) + 2)])
    if 2.8 < t < 4.6:
        _sparkles(c, cat_pos[0] + 6, cat_pos[1] + 2, t, 8, 12)
    return zoom2(c)


def memory_opening_night(t):
    """The first visitors walk in. Kevin and Miao stand by the door with a bedsheet banner overhead."""
    base = UA.hall_shell().subsurface((100, 30, 200, 150)).copy()
    shade = pygame.Surface(HALF)
    shade.fill((240, 215, 185))
    base.blit(shade, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    base.blit(UA.banner((190, 70, 100)), (20, 0))
    base.blit(UA.banner((70, 140, 190)), (150, 0))
    pygame.draw.rect(base, (236, 228, 214), (50, 8, 100, 14))                                      # the bedsheet banner
    pygame.draw.rect(base, (120, 100, 90), (50, 8, 100, 14), 1)
    draw_text(base, "OPENING NIGHT", (100, 11), (190, 60, 70), anchor="midtop")
    base.blit(UA.cabinet((255, 130, 200), "title", on=True, time=t), (20, 72))
    base.blit(UA.cabinet((120, 200, 255), "title", on=True, time=t), (160, 72))
    for i, x0 in enumerate((-20, -50, -80)):                                                       # visitors stream in from the left
        x = x0 + (t * 22 + i * 4) % 190
        sheet = visitor_sheet(i + 2)
        frames = sheet["right"]["walk"]
        _blit_feet(base, frames[int(t * 7 + i) % 4], int(x), 132 + i * 4)
    _blit_feet(base, _person_frame(kevin_sheet(), "left", "wave", int(t * 4)), 100, 124)
    base.blit(soft_shadow(20, 4, 90), (78, 126))
    base.blit(_miao("happy", "sit", flip=True), (78, 110))
    for i in range(3):
        _sparkles(base, 30 + i * 70, 40 + i * 8, t + i, 3, 6)
    return zoom2(base)


def memory_after_closing(t):
    """After the doors are locked: Kevin and Miao sit side by side at a cabinet, its glow on their faces."""
    base = UA.hall_shell().subsurface((100, 30, 200, 150)).copy()
    dark = pygame.Surface(HALF)
    dark.fill((90, 90, 140))
    base.blit(dark, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    for i, x in enumerate((12, 150)):
        base.blit(UA.cabinet((200, 120, 255) if i == 0 else (255, 160, 100), "title", on=True, time=t), (x, 50))
    cab = UA.cabinet((100, 230, 255), "title", on=True, time=t)
    base.blit(cab, (88, 40))
    glow = GA.tinted_light(46, (60, 150, 200), 0.8 + 0.2 * math.sin(t * 6), 1.0)
    base.blit(glow, glow.get_rect(center=(100, 76)), special_flags=pygame.BLEND_RGB_ADD)
    _blit_feet(base, _person_frame(kevin_sheet(), "up", "idle", int(t * 6)), 90, 112)
    base.blit(soft_shadow(20, 4, 90), (104, 104))
    cat = _miao("open", "sit")
    base.blit(pygame.transform.flip(cat, True, False), (106, 94))
    for i in range(8):                                                                              # string lights, dimmed
        base.blit(GA.bulb(i % 2 == int(t) % 2), (14 + i * 26, 2))
    if int(t * 2) % 4 == 3:
        draw_text(base, "!", (100, 60), (255, 240, 160), anchor="midtop")
    return zoom2(base)


def memory_goodbye(t):
    """The door at the end of the hall glows. Kevin turns, waves and walks into the light; Miao watches from the floor."""
    base = UA.hall_shell().subsurface((0, 100, 200, 150)).copy()
    dark = pygame.Surface(HALF)
    dark.fill((130, 120, 150))
    base.blit(dark, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    door = pygame.Rect(150, 34, 34, 72)
    k = ease((t - 0.5) / 2.0)
    pygame.draw.rect(base, (60, 46, 52), door.inflate(6, 6))
    inner = door.copy()
    for yy in range(inner.h):                                                                       # warm light, brighter low down
        f = yy / inner.h
        R(base, (255, int(206 + 30 * k - 24 * f), int(130 + 70 * k - 30 * f)), inner.x, inner.y + yy, inner.w, 1)
    for i in range(0, 34, 6):
        R(base, (255, 232, 180), inner.x + i, inner.y, 1, inner.h)
    glow = GA.tinted_light(70, (255, 210, 130), 0.6 + 0.4 * k, 0.9)
    base.blit(glow, glow.get_rect(center=(inner.centerx - 20, inner.centery)), special_flags=pygame.BLEND_RGB_ADD)
    walk = ease((t - 3.0) / 3.0)
    kx = lerp(96, 160, walk)
    if t < 3.0:
        frame = _person_frame(kevin_sheet(), "left" if t < 1.6 else "right", "wave" if 1.0 < t < 3.0 else "idle", int(t * 4))
    else:
        frame = _person_frame(kevin_sheet(), "right", "walk", int(t * 7))
    if walk < 0.97:
        _blit_feet(base, frame, int(kx), 120 - int(walk * 6))
    base.blit(soft_shadow(20, 4, 90), (50, 124))
    base.blit(_miao("open", "sit"), (52, 110))
    for i in range(10):                                                                             # light drifting in the doorway
        x = door.x + 4 + (i * 7 + t * 8) % 26
        y = door.bottom - ((t * 12 + i * 9) % 70)
        R(base, (255, 255, 235), int(x), int(y), 1, 1)
    return zoom2(base)


FLASHBACKS = (memory_late_nights, memory_crown, memory_opening_night, memory_after_closing, memory_goodbye)


# ------------------------------------------------------------------ the three Memory Fragments (the trials' own art)
def fragment_dream(t):
    """Trial 01's bedroom in lamplight: Kevin at the desk with his old computer, game ideas rising like bubbles."""
    room = GA.room_shell().copy()
    GA.put(room, GA.rug(), 138, 148)
    for sprite, pos in ((GA.window(), (172, 10)), (GA.corkboard(), (296, 14)), (GA.poster("quest"), (36, 14)),
                        (GA.poster("arcade"), (64, 18)), (GA.poster("pilot"), (246, 14)), (GA.wall_clock(), (140, 6)),
                        (GA.trophy_shelf(), (340, 30)), (GA.bookshelf(), (122, 20)), (GA.homework(), (216, 196)),
                        (GA.textbook(), (258, 230)), (GA.bed(), (26, 54)), (GA.plushie(), (44, 62)),
                        (GA.desk(), (226, 72)), (GA.keyboard(), (272, 84)), (GA.crt("on"), (270, 48)),
                        (GA.small_lamp(True), (314, 58)), (GA.small_lamp(True), (93, 70)), (GA.cabinet(), (350, 58)),
                        (GA.low_table(), (146, 166)), (GA.noodle_cup(), (152, 159)), (GA.game_boxes(), (28, 244)),
                        (GA.plant(), (352, 186))):
        GA.put(room, sprite, *pos)
    GA.draw_string_lights(room)
    for bx, by in GA.string_light_positions():
        room.blit(GA.bulb(True), (bx - 2, by - 3))
    lay = pygame.Surface(SIZE)
    lay.fill((236, 214, 190))
    room.blit(lay, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    _warm_light(room, 321, 70, 56, (200, 140, 70))
    _warm_light(room, 100, 78, 44, (190, 130, 60))
    _warm_light(room, 288, 66, 32, (60, 180, 140), 0.9)
    kev = _person_frame(kevin_sheet(), "up", "idle", int(t * 5))
    _blit_feet(room, kev, 290, 108)
    icons = (("(O)", (255, 120, 170)), ("*", GOLD), ("<3", (255, 150, 190)), ("[#]", (120, 230, 255)))
    for i, (txt, col) in enumerate(icons):                                                           # ideas float up from the screen
        k = ((t * 0.22 + i * 0.25) % 1.0)
        x = 282 + math.sin(t * 1.5 + i * 2) * 12 + i * 6 - 12
        y = 50 - k * 38
        a = int(255 * min(1.0, k * 4, (1 - k) * 2.2))
        img = pygame.Surface((26, 10), pygame.SRCALPHA)
        draw_text(img, txt, (13, 1), col, anchor="midtop")
        img.set_alpha(a)
        room.blit(img, (int(x) - 13, int(y)))
    return room


def fragment_joy(t):
    """Trial 02's Tournament Hall on a night of cheering: a crowd, confetti, the stage lit - and some visitors heading home."""
    room = UA.hall_shell().copy()
    room.blit(UA.poster(), UA.POSTER.topleft)
    room.blit(UA.trophy_shelf(), UA.TROPHY_SHELF.topleft)
    room.blit(UA.leaderboard(t), UA.LEADERBOARD.topleft)
    room.blit(UA.stage(), (118, 60))
    room.blit(UA.stage_screen(t, "title"), UA.SCREEN.topleft)
    room.blit(UA.trophy(), UA.TROPHY)
    UA.stage_bulbs(room, t, True)
    UA.string_lights(room, t, True)
    for i, (x, y) in enumerate(((60, 150), (96, 172), (132, 196), (268, 196), (304, 172), (340, 150),
                                (74, 222), (112, 238), (288, 238), (326, 222), (180, 214), (222, 226),
                                (168, 150), (232, 156))):
        sheet = visitor_sheet(i)
        cheering = (int(t * 2) + i) % 3 != 0
        frames = sheet["down"]["cheer" if cheering else "idle"]
        frame = frames[int(t * 6 + i) % len(frames)]
        hop = 2 if cheering and (int(t * 6) + i) % 2 else 0
        _blit_feet(room, frame, x, y - hop)
    for i in range(3):                                                                               # a few head for the door with prizes
        x = 30 + ((t * 18 + i * 60) % 120)
        _blit_feet(room, visitor_sheet(i + 3)["left"]["walk"][int(t * 7) % 4], int(150 - (x - 30)), 258 - i * 6)
    rng = random.Random(7)
    colors = UA.confetti_colors()
    for i in range(46):
        x = rng.randrange(20, 380)
        y = (rng.randrange(0, 280) + t * rng.randrange(18, 40)) % 290
        R(room, colors[i % len(colors)], x + int(math.sin(t * 2 + i) * 3), int(y), 2, 2)
    lay = pygame.Surface(SIZE)
    lay.fill((255, 232, 214))
    room.blit(lay, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    return room


def fragment_choice(t, finale_text=True):
    """Trial 03: the actual shutdown recording (the foyer and service cameras), then the consent terminal."""
    import final_challenge_art as FC
    canvas = pygame.Surface(SIZE)
    if t < 6.0:
        FC.draw_memory(canvas, False, 1.2 + t * 1.6)
    elif t < 11.0:
        FC.draw_memory(canvas, True, 7.0 + (t - 6.0) * 1.4)
    else:
        canvas.fill((18, 16, 30))
    canvas.fill((24, 20, 38), (0, 262, VIEW_W, VIEW_H - 262))                                         # (the old "SPACE PAUSE" hint is covered)
    if t >= 11.0:
        k = ease((t - 11.0) / 0.8)
        panel = pygame.Rect(70, 70, 260, 110)
        pygame.draw.rect(canvas, (14, 20, 36), panel)
        pygame.draw.rect(canvas, scale_color(CYAN, 0.8), panel, 1)
        pygame.draw.rect(canvas, scale_color(MAGENTA, 0.5), panel.inflate(-6, -6), 1)
        draw_text(canvas, "FINAL AUTHORIZATION", (panel.centerx, panel.y + 12), CYAN, 1, "midtop")
        pressed = t > 12.6
        for i, label in enumerate(("KEEP THE GAME GOING", "ALLOW AN ENDING")):
            box = pygame.Rect(panel.x + 20, panel.y + 34 + i * 26, 220, 20)
            chosen = pressed and i == 1
            pygame.draw.rect(canvas, (40, 120, 90) if chosen else (24, 30, 52), box)
            pygame.draw.rect(canvas, (110, 255, 170) if chosen else (90, 100, 140), box, 1)
            draw_text(canvas, label, box.center, (240, 250, 240) if chosen else (150, 160, 190), anchor="center")
        if t > 13.4:
            draw_text(canvas, "HUMAN CONSENT VERIFIED", (panel.centerx, panel.bottom - 12), (110, 255, 170), 1, "midtop",
                      glow=(30, 90, 60))
        if k < 1:
            veil = pygame.Surface(SIZE, pygame.SRCALPHA)
            veil.fill((0, 0, 0, int(255 * (1 - k))))
            canvas.blit(veil, (0, 0))
    return canvas


FRAGMENT_PAINTERS = {"trial_01": fragment_dream, "trial_02": fragment_joy, "trial_03": fragment_choice}
FRAGMENT_LENGTH = {"trial_01": 9.0, "trial_02": 9.0, "trial_03": 14.5}


def memory_grade(surf, t, strength=1.0):
    """The look of something being restored: a faded edge, a slow shimmer, a bar of data sliding down."""
    surf.blit(_scan_overlay(), (0, 0))
    band = pygame.Surface((VIEW_W, 10), pygame.SRCALPHA)
    band.fill((140, 220, 255, int(24 * strength)))
    surf.blit(band, (0, int((t * 52) % (VIEW_H + 40)) - 20))


# ------------------------------------------------------------------ CORE's terminal and the arcade around it
CAB_COLORS = ((255, 90, 170), (90, 220, 255), (255, 214, 90), (150, 120, 255), (120, 255, 170), (255, 150, 90))


def power_levels(power):
    """Which of the eight background cabinets are still lit when the arcade is at `power` (1 full .. 0 dark)."""
    return [max(0.0, min(1.0, power * 9.0 - i)) for i in range(8)]


def arcade_dim(surf, t, power, warm=0.0):
    """The present-day arcade behind the terminal: a row of cabinets and neon that go dark, one by one, as `power` falls.
    `warm` (0..1) brings a warm light back."""
    surf.fill((6, 8, 24))
    for y in range(0, VIEW_H, 3):
        k = y / VIEW_H
        surf.fill((int(10 + 24 * k + 40 * warm * k), int(8 + 10 * k + 22 * warm * k), int(26 + 28 * k)), (0, y, VIEW_W, 3))
    levels = power_levels(power)
    for i in range(8):
        x = 6 + i * 49
        lvl = max(levels[i], warm)
        col = CAB_COLORS[i % len(CAB_COLORS)]
        body = pygame.Rect(x, 160, 42, 70)
        pygame.draw.rect(surf, (16, 12, 30), body)
        pygame.draw.rect(surf, scale_color(col, 0.15 + 0.6 * lvl), body, 1)
        screen = body.inflate(-10, -38).move(0, -8)
        flick = 1.0 if lvl >= 1 else (0.5 + 0.5 * math.sin(t * 30 + i))
        pygame.draw.rect(surf, scale_color(col, (0.1 + 0.75 * lvl) * flick), screen)
        for r in range(3):
            R(surf, scale_color(col, 0.2 + 0.4 * lvl), body.x + 6, body.y + 46 + r * 6, 30, 2)
        if lvl > 0.2:
            glow = GA.tinted_light(34, scale_color(col, 0.5), lvl * 0.5, 1.2)
            surf.blit(glow, glow.get_rect(center=screen.center), special_flags=pygame.BLEND_RGB_ADD)
    for i in range(14):                                                                              # neon along the ceiling
        lvl = max(0.0, min(1.0, power * 1.2 - i * 0.04)) if warm < 0.5 else 1.0
        col = scale_color(CAB_COLORS[i % 6], 0.1 + 0.7 * lvl)
        R(surf, col, 12 + i * 28, 4, 20, 2)
    if warm > 0:
        lay = pygame.Surface(SIZE, pygame.SRCALPHA)
        lay.fill((255, 190, 110, int(34 * warm)))
        surf.blit(lay, (0, 0))


def core_eye(surf, center, t, mood="calm", scale=1.0):
    """CORE's mark: a ring that breathes, a slow orbiting dot and a small bright centre."""
    cx, cy = center
    pulse = 0.5 + 0.5 * math.sin(t * (6.0 if mood == "alert" else 2.0))
    col = {"calm": CYAN, "alert": (255, 190, 120), "warm": (255, 220, 140), "dim": (70, 110, 130)}[mood]
    r = int((20 + 3 * pulse) * scale)
    glow = GA.tinted_light(int(r * 2.2), scale_color(col, 0.45), 0.5 + 0.4 * pulse, 1.0)
    surf.blit(glow, glow.get_rect(center=center), special_flags=pygame.BLEND_RGB_ADD)
    pygame.draw.circle(surf, scale_color(col, 0.9), center, r, 1)
    pygame.draw.circle(surf, scale_color(col, 0.55), center, int(r * 0.66), 1)
    a = t * (3.0 if mood == "alert" else 1.1)
    pygame.draw.circle(surf, (255, 255, 255), (int(cx + math.cos(a) * r), int(cy + math.sin(a) * r)), 2)
    pygame.draw.circle(surf, col, center, max(2, int(4 * scale)))
    surf.fill((255, 255, 255), (cx - 1, cy - 1, 2, 2))


@cached
def terminal_frame():
    """The terminal's bezel: a dark glass screen in a neon-edged case (the screen area is TERMINAL_SCREEN)."""
    s = pygame.Surface(SIZE, pygame.SRCALPHA)
    pygame.draw.rect(s, (20, 18, 40), (22, 12, 356, 142), border_radius=6)
    pygame.draw.rect(s, scale_color(CYAN, 0.7), (22, 12, 356, 142), 1, border_radius=6)
    pygame.draw.rect(s, scale_color(MAGENTA, 0.4), (25, 15, 350, 136), 1, border_radius=5)
    for x, y in ((30, 20), (368, 20), (30, 144), (368, 144)):
        R(s, GOLD, x, y, 2, 2)
    s.fill((4, 6, 16), TERMINAL_SCREEN)
    pygame.draw.rect(s, scale_color(CYAN, 0.35), TERMINAL_SCREEN, 1)
    return s


TERMINAL_SCREEN = pygame.Rect(34, 24, 332, 118)


def draw_terminal(surf, t, power=1.0, warm=0.0):
    arcade_dim(surf, t, power, warm)
    shade = pygame.Surface(SIZE, pygame.SRCALPHA)
    shade.fill((0, 0, 0, 40))
    surf.blit(shade, (0, 0))
    surf.blit(terminal_frame(), (0, 0))


# ------------------------------------------------------------------ the HOME entrance
ENTRANCE = pygame.Rect(162, 262, 76, 38)          # the shutter in the bottom wall of HOME (sprite area)
ENTRANCE_FOOT = pygame.Rect(166, 290, 68, 8)


@cached
def _door_frame():
    s = pygame.Surface((76, 38), pygame.SRCALPHA)
    pygame.draw.rect(s, (40, 30, 66), (0, 4, 76, 34))
    pygame.draw.rect(s, (92, 70, 140), (0, 4, 76, 34), 1)
    R(s, (24, 18, 44), 4, 8, 68, 30)
    for x in (4, 71):
        R(s, (150, 120, 200), x, 8, 1, 30)
    R(s, GOLD, 4, 6, 68, 1)
    return s


def entrance_sprite(open_amount, sign_open, t=0.0, lit=0.0):
    """The main entrance seen from inside HOME: a roll-up shutter that rises, the street light behind it, and a sign.
    open_amount 0 (shut) .. 1 (fully up); sign_open True shows OPEN (warm), False CLOSED (cold red)."""
    s = _door_frame().copy()
    inner = pygame.Rect(5, 9, 66, 28)
    k = ease(open_amount)
    if k > 0:                                                                                        # the warm street behind it
        for y in range(inner.h):
            f = y / inner.h
            R(s, (int(255 - 40 * f), int(206 - 36 * f), int(140 - 30 * f)), inner.x, inner.y + y, inner.w, 1)
        for i, x in enumerate((14, 30, 52)):
            R(s, (255, 244, 214), inner.x + x - 4, inner.y + 3 + i % 2, 6, 1)                        # a lamp post's glow
    shutter_h = int(inner.h * (1 - k))
    if shutter_h > 0:
        R(s, (104, 98, 128), inner.x, inner.y, inner.w, shutter_h)
        for y in range(inner.y + 2, inner.y + shutter_h, 4):
            R(s, (70, 64, 96), inner.x, y, inner.w, 1)
        R(s, (190, 180, 220), inner.x, inner.y + shutter_h - 1, inner.w, 1)
        R(s, (255, 120, 140) if not sign_open else (255, 214, 120), inner.centerx - 3, inner.y + shutter_h - 4, 6, 2)
    # the sign, hanging at the top
    col = (255, 214, 120) if sign_open else (240, 80, 100)
    word = "OPEN" if sign_open else "CLOSED"
    flick = 1.0 if sign_open else (0.75 + 0.25 * math.sin(t * 3))
    plate = pygame.Rect(0, 0, 36, 11)
    plate.midtop = (38, 0)
    pygame.draw.rect(s, (22, 14, 34), plate)
    pygame.draw.rect(s, scale_color(col, 0.8 * flick), plate, 1)
    draw_text(s, word, plate.center, scale_color(col, flick), anchor="center")
    return s
