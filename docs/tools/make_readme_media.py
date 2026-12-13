"""Builds the animated GIFs and screenshots used by README.md from the real game (no downloaded art).

    PYTHONPATH=<folder with Pillow> python docs/tools/make_readme_media.py [name ...]      (no names: everything)

Names: miao mochi showcase racer maze volleyball territory starfall brawl dungeon claw stills
Needs Pillow (see docs/tools/requirements-media.txt), which the game itself does NOT need. Everything is rendered headlessly from
the game's own scenes and sprites on a temporary profile; arcade_lobby/saves and puzzle_maze/profiles are never touched.
Output: docs/assets/readme/
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from readme_capture import K, LOBBY, ROOT, Session, pygame  # noqa: E402

from PIL import Image  # noqa: E402

OUT = os.path.join(ROOT, "docs", "assets", "readme")
os.makedirs(OUT, exist_ok=True)
BG = (22, 14, 40)


# ------------------------------------------------------------------ GIF writing
def to_image(frame, scale=1):
    (w, h), data = frame
    im = Image.frombytes("RGB", (w, h), data)
    return im.resize((w * scale, h * scale), Image.NEAREST) if scale != 1 else im


def quantize_together(images, colors):
    """RGB(A) images -> palette images sharing ONE palette built from a sample of them (no flicker between frames)."""
    sample = images[:: max(1, len(images) // 12)]
    w, h = sample[0].size
    sheet = Image.new("RGB", (w, h * len(sample)))
    for i, im in enumerate(sample):
        sheet.paste(im.convert("RGB"), (0, i * h))
    palette = sheet.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    return [im.convert("RGB").quantize(palette=palette, dither=Image.Dither.NONE) for im in images]


def save_gif(images, path, fps, colors=96, segments=None):
    """Write PIL RGB(A) images as an optimised looping GIF with ONE shared palette (no flicker between frames).
    `segments` (frame counts that add up to len(images)) gives each run of frames its own palette instead: a montage of
    different scenes then keeps every scene's colours, and the palette only changes where the scene does."""
    out, start = [], 0
    for count in segments or [len(images)]:
        out += quantize_together(images[start:start + count], colors)
        start += count
    assert start == len(images), "segments must cover every frame"
    w, h = images[0].size
    out[0].save(path, save_all=True, append_images=out[1:], duration=int(1000 / fps), loop=0, optimize=True, disposal=1)
    print(f"  {os.path.basename(path)}: {len(images)} frames {w}x{h} {os.path.getsize(path) / 1024:.0f} KB", flush=True)


def save_transparent_gif(images, path, fps):
    """RGBA frames -> GIF with a transparent background (index 255), nearest-neighbour edges, one palette."""
    w, h = images[0].size
    rgb = []
    for im in images:
        solid = Image.new("RGB", im.size, (255, 0, 255))
        solid.paste(im, mask=im.split()[3].point(lambda a: 255 if a > 127 else 0))
        rgb.append(solid)
    sheet = Image.new("RGB", (w, h * len(rgb)))
    for i, im in enumerate(rgb):
        sheet.paste(im, (0, i * h))
    pal = sheet.quantize(colors=48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    # make the magenta key the transparent index
    key = (255, 0, 255)
    frames = []
    for im, src in zip(rgb, images):
        q = im.quantize(palette=pal, dither=Image.Dither.NONE)
        frames.append((q, src.split()[3].point(lambda a: 255 if a > 127 else 0)))
    pal_img = frames[0][0].getpalette()
    index = 255
    out = []
    for q, mask in frames:
        p = q.copy()
        p.putpalette(pal_img[:3 * 255] + [255, 0, 255])
        px = p.load()
        mpx = mask.load()
        for y in range(h):
            for x in range(w):
                if mpx[x, y] == 0:
                    px[x, y] = index
        out.append(p)
    out[0].save(path, save_all=True, append_images=out[1:], duration=int(1000 / fps), loop=0, transparency=index, disposal=2, optimize=False)
    print(f"  {os.path.basename(path)}: {len(images)} frames {w}x{h} {os.path.getsize(path) / 1024:.0f} KB", flush=True)


def surf_to_rgba(surf, scale):
    big = pygame.transform.scale(surf, (surf.get_width() * scale, surf.get_height() * scale))
    return Image.frombytes("RGBA", big.get_size(), pygame.image.tobytes(big, "RGBA"))


# ------------------------------------------------------------------ mascots (the game's own sprite functions)
def mascot_frames(make, sequence, scale=8, pad=2):
    """sequence: [(kwargs, hold_in_frames)]. Each frame is the real outlined sprite, centred on a transparent canvas."""
    frames = []
    for kwargs, hold in sequence:
        spr = make(**kwargs)
        spr = pygame.transform.flip(spr, True, False)                   # the sprites face left; the README mascot faces the title
        im = surf_to_rgba(spr, scale)
        canvas = Image.new("RGBA", (im.width + pad * scale * 2, im.height + pad * scale * 2), (0, 0, 0, 0))
        canvas.paste(im, (pad * scale, pad * scale), im)
        frames += [canvas] * hold
    return frames


def build_miao():
    from miao_meow import LEVELS, miao_frame
    seq = []
    for i in range(24):                                                    # a 24-step breathing / tail loop, then a blink
        seq.append((dict(pose="sit", eyes="open", tail=(i // 6) % 3 if i % 12 < 9 else 0, level=(LEVELS if 8 <= i < 16 else 1 + (i % 3))), 1))
    seq[10:13] = [(dict(pose="sit", eyes="closed", tail=1, level=LEVELS), 1)] * 3
    seq[18:20] = [(dict(pose="sit", eyes="happy", tail=2, ear=1, level=LEVELS), 1)] * 2
    return mascot_frames(miao_frame, seq, scale=8)


def build_mochi():
    from shopkeeper import mochi_frame
    seq = []
    for i in range(24):
        seq.append((dict(pose="sit", eyes="open", tail=(i // 6) % 2, gaze=(0, 1)), 1))
    seq[8:11] = [(dict(pose="sit", eyes="closed", tail=1), 1)] * 3
    seq[14:18] = [(dict(pose="sit", eyes="open", tail=0, paw="wave0"), 1), (dict(pose="sit", eyes="open", tail=0, paw="wave1"), 1)] * 2
    return mascot_frames(mochi_frame, seq, scale=8)


# ------------------------------------------------------------------ gameplay clips
def clip(frames, size=(400, 300), scale=1):
    return [to_image(f, 1).resize((size[0] * scale, size[1] * scale), Image.NEAREST) if scale != 1 else to_image(f) for f in frames]


def pick(frames, n):
    """n evenly spaced frames from a list."""
    if len(frames) <= n:
        return list(frames)
    return [frames[int(i * (len(frames) - 1) / (n - 1))] for i in range(n)]


def start_game(machine_id, tokens=60, wait_extra=60):
    s = Session(tokens=tokens)
    room = s.room("arcade_floor")
    s.use(room, machine_id)
    s.step(wait_extra)
    return s


def demo_racer():
    s = start_game("retro_racer", wait_extra=100)
    for _ in range(4):
        s.tap(K.K_RETURN, 45)
    s.step(150)                                                          # the start lights
    s.record(2)
    for i in range(170):
        steer = [K.K_RIGHT] if 40 < i % 110 < 62 else ([K.K_LEFT] if 95 < i % 110 < 106 else [])
        s.frames(1, K.K_UP, *steer)
    frames = s.stop()
    s.close()
    return frames


def demo_maze():
    s = start_game("puzzle_drop")
    s.tap(K.K_RETURN, 40)
    s.step(50)
    s.record(2)
    pattern = [K.K_LEFT, K.K_UP, K.K_RIGHT, K.K_DOWN, K.K_RIGHT, K.K_UP, K.K_LEFT, K.K_DOWN]
    for i in range(150):
        s.frames(1, pattern[(i // 14) % len(pattern)])
    frames = s.stop()
    s.close()
    return frames


def demo_volleyball():
    s = start_game("pixel_volleyball")
    s.tap(K.K_e, 40)
    s.record(2)
    for i in range(160):
        keys = [K.K_d if (i // 20) % 2 else K.K_a]
        if i % 30 < 6:
            keys.append(K.K_w)
        if i % 45 > 38:
            keys.append(K.K_SPACE)
        s.frames(1, *keys)
    frames = s.stop()
    s.close()
    return frames


def demo_starfall():
    s = start_game("galaxy_defender")
    s.tap(K.K_RETURN, 60)
    s.step(150)
    s.record(2)
    for i in range(160):
        s.frames(1, K.K_SPACE, K.K_a if (i // 30) % 2 == 0 else K.K_d)
    frames = s.stop()
    s.close()
    return frames


def demo_brawl():
    s = start_game("neon_brawl")
    for _ in range(4):
        s.tap(K.K_RETURN, 40)
    s.step(60)
    s.record(2)
    for i in range(170):
        keys = [K.K_d] if (i // 30) % 2 == 0 else [K.K_a]
        if i % 16 < 2:
            keys.append(K.K_j)
        elif i % 50 == 30:
            keys.append(K.K_k)
        s.frames(1, *keys)
    frames = s.stop()
    s.close()
    return frames


def demo_dungeon():
    s = start_game("puzzle_maze")
    for _ in range(3):
        s.tap(K.K_RETURN, 45)
    s.step(60)
    s.record(2)
    route = [K.K_d, K.K_d, K.K_s, K.K_d, K.K_a, K.K_w]
    for i in range(160):
        keys = [route[(i // 22) % len(route)]]
        if i % 40 < 3:
            keys.append(K.K_j)
        s.frames(1, *keys)
    frames = s.stop()
    s.close()
    return frames


def demo_claw():
    s = Session(tokens=40, tickets=0)
    room = s.room("prize_plaza")
    station = next(t for t in room.interactables if type(t).__name__ == "ClawStation")
    s.use_station(room, station)
    s.step(30)
    s.record(2)
    s.tap(K.K_e, 10)
    for i in range(40):
        s.frames(1, K.K_d)
    s.release()
    s.tap(K.K_e, 70)
    s.step(60)
    frames = s.stop()
    s.close()
    return frames


# ------------------------------------------------------------------ the arcade tour (spoiler-free: HOME, ARCADE FLOOR, PRIZE PLAZA)
def tour_home():
    s = Session(tokens=20)
    room = s.room("home")
    s.step(120)                                                          # the room's title card fades out
    s.record(2)
    s.place(290, 238)
    miao = room.miao
    for _ in range(6):                                                   # walk to Miao with the movement keys, press E
        s.walk_to(miao.zone.centerx, miao.zone.bottom - 2, limit=140)
        if s.player().nearby is miao:
            break
    s.tap(K.K_e, 90)                                                     # her first greeting only (never her quest hint)
    frames = s.stop()
    s.close()
    return frames


def tour_floor():
    s = Session(tokens=20)
    room = s.room("arcade_floor")
    s.step(120)
    s.record(2)
    s.place(300, 236)
    s.walk_to(54, 236, limit=300)
    racer = s.machine(room, "retro_racer")
    s.walk_to(54, racer.zone.bottom - 3, limit=200)
    s.step(36)
    frames = s.stop()
    s.close()
    return frames


def tour_plaza():
    s = Session(tokens=40)
    room = s.room("prize_plaza")
    s.step(120)
    s.record(2)
    s.place(300, 236)
    station = next(t for t in room.interactables if type(t).__name__ == "ClawStation")
    s.walk_to(station.zone.centerx, 236, limit=200)
    s.walk_to(station.zone.centerx, station.zone.bottom - 3, limit=100)
    s.step(30)
    frames = s.stop()
    s.close()
    return frames


def demo_territory():
    s = start_game("cat_minesweeper")
    s.tap(K.K_e, 40)
    s.record(3)
    for key in (K.K_RIGHT, K.K_RIGHT, K.K_DOWN, K.K_e, K.K_RIGHT, K.K_DOWN, K.K_DOWN, K.K_c, K.K_RIGHT, K.K_e):
        s.tap(key, 14)
    frames = s.stop()
    s.close()
    return frames


def room_still(room_id, x, y):
    s = Session(tokens=55)
    room = s.room(room_id)
    s.place(x, y)
    s.step(170)                                                          # the room's title card has faded out
    frame = s.grab()
    s.close()
    return frame


def save_still(frame, name):
    im = to_image(frame).quantize(colors=160, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    path = os.path.join(OUT, name + ".png")
    im.save(path, optimize=True)
    print(f"  {name}.png {os.path.getsize(path) / 1024:.0f} KB", flush=True)


def crossfade(a, b, n=4):
    return [Image.blend(a[-1], b[0], (i + 1) / (n + 1)) for i in range(n)]


def build_showcase():
    """The montage's frames, and its segments for save_gif: each scene, then each crossfade frame on its own."""
    clips = [clip(tour_home()), clip(tour_floor()), clip(demo_maze()[10:60]), clip(tour_plaza()[-70:]), clip(demo_claw()[:70])]
    print("  clip lengths:", [len(c) for c in clips], flush=True)
    frames, segments = [], []
    for this, nxt in zip(clips, clips[1:] + clips[:1]):                  # the last fades back to the start: a seamless loop
        fade = crossfade(this, nxt)
        frames += this + fade
        segments += [len(this)] + [1] * len(fade)
    return frames, segments


STILL_AT = {"territory": 0.95}
GAMES = {"racer": demo_racer, "maze": demo_maze, "volleyball": demo_volleyball, "starfall": demo_starfall, "brawl": demo_brawl,
         "dungeon": demo_dungeon, "claw": demo_claw, "territory": demo_territory}


def main(names):
    todo = names or ["miao", "mochi"] + list(GAMES) + ["stills", "showcase"]
    for name in todo:
        print(name, flush=True)
        if name == "miao":
            save_transparent_gif(build_miao(), os.path.join(OUT, "miao_meow.gif"), 10)
        elif name == "mochi":
            save_transparent_gif(build_mochi(), os.path.join(OUT, "mochi.gif"), 10)
        elif name == "showcase":
            frames, segments = build_showcase()      # one palette per scene: a single shared one tinted the scenes
            save_gif([im.resize((800, 600), Image.NEAREST) for im in frames], os.path.join(OUT, "arcade_showcase.gif"), 15,
                     colors=256, segments=segments)
        elif name == "stills":
            save_still(room_still("home", 200, 238), "room_home")
            save_still(room_still("arcade_floor", 232, 236), "room_arcade_floor")
            save_still(room_still("prize_plaza", 300, 236), "room_prize_plaza")
        elif name in GAMES:
            frames = GAMES[name]()
            if name == "territory":                                      # (the only game shown as a still)
                save_still(frames[int(len(frames) * STILL_AT[name])], f"game_{name}")
            else:
                save_gif([to_image(f) for f in frames], os.path.join(OUT, f"game_{name}.gif"), 15, colors=64)


if __name__ == "__main__":
    main(sys.argv[1:])
