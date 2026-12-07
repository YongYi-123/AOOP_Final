"""V0.2 clips, recorded from the real game (bots + real key events, throw-away profiles; NO game code changed).

    python clips_v02.py demo_v02 enemy_polymorphism trial02_bout

demo_v02            the V0.2 live-demo route, real time (also the backup video): HOME -> ARCADE -> NEON BRAWL (pay, play,
                    quit) -> GAME COMPLETE +N TICKETS -> PRIZE PLAZA (buy a Free Play Coupon) -> BAG shows the coupon
enemy_polymorphism  PUZZLE MAZE: the same sword attack on a Slime, a Guardian and an Armored Beetle. Captions are drawn
                    by this script from the real game state read after each hit (HP before/after, the 'shield' cue).
trial02_bout        TRIAL 02 (THE UNBEATEN RECORD): a tournament bout - NEON BRAWL's fight engine, subclassed.
"""
import collections
import os
import shutil
import sys

import gamerec as G
from gamerec import *  # noqa: F401,F403
import pygame

K = pygame
V2 = os.path.join(OUT, "v02")
os.makedirs(V2, exist_ok=True)
CJK = "/mnt/c/Windows/Fonts/msjhbd.ttc"


def _cls(name):
    return lambda s: type(s).__name__ == name


def mark(label):
    say(f"[{rec.frames_written / 30:6.1f}s] {label}")


# ------------------------------------------------------------------------------------------------ live demo route
def brawl_frame(sc, clock):
    """One frame of a simple NEON BRAWL player: walk to the nearest enemy, face it, tap J (light attack)."""
    c = sc.brawl.campaign
    p = c.player
    en = [e for e in c.enemies if e.alive]
    keys = set()
    if en:
        o = min(en, key=lambda e: abs(e.x - p.x) + abs(e.y - p.y))
        dx, dy = o.x - p.x, o.y - p.y
        if abs(dy) > 6:
            keys.add(K.K_DOWN if dy > 0 else K.K_UP)
        if abs(dx) > 34:
            keys.add(K.K_RIGHT if dx > 0 else K.K_LEFT)
        elif (dx > 0) != (p.facing > 0):
            keys.add(K.K_RIGHT if dx > 0 else K.K_LEFT)
    else:
        keys.add(K.K_RIGHT)
    evs = hold(keys)
    if en and int(clock * 60) % 12 == 0:
        evs += [ev(K.KEYDOWN, K.K_j), ev(K.KEYUP, K.K_j)]
    step(evs)


def demo_v02(play_seconds=25.0, out=None):
    from shop_ui import ShopScene
    g, tmp = make_game(tokens=45, tickets=60)
    log = {}
    out = out or os.path.join(V2, "backup_demo_v02.mp4")
    rec.start(out)
    log["start"] = (profile().tokens, profile().tickets, manager().hud_text())
    say("start", log["start"])
    seconds(2.0)
    mark("D1 HOME -> ARCADE FLOOR")
    go_to_room("arcade_floor")
    seconds(1.0)
    mark("D2 NEON BRAWL: pay one token")
    approach("arcade_floor", machine="neon_brawl")
    seconds(0.8)
    tap(K.K_e, after=25)                                 # PLAY (1 TOKEN)?
    seconds(1.0)
    before = profile().tokens
    tap(K.K_e, after=30)                                 # confirm: PlaySession created, token spent
    log["pay"] = (before, profile().tokens)
    say("   tokens", log["pay"])
    wait_for(lambda: _cls("NeonBrawlScene")(scene()) and not G.game.scenes.transitioning, 20, "brawl")
    sc = scene()
    mark("D3 NEON BRAWL: title / select / controls / fight")
    for want in ("intro", "title", "select", "tutorial"):
        seconds(0.9)
        if sc.brawl.screen == want or (want == "intro" and sc.brawl.screen == "intro"):
            tap(K.K_RETURN, after=12)
    wait_for(lambda: sc.brawl.screen == "playing", 10, "playing")
    t = 0.0
    screens = []
    while t < play_seconds:
        scr = sc.brawl.screen
        if not screens or screens[-1] != scr:
            screens.append(scr)
        if scr == "playing":
            brawl_frame(sc, t)
        elif scr in ("checkpoint", "stage_clear"):
            seconds(1.2)
            tap(K.K_RETURN, after=10)
        else:
            step(hold(()))
        t += DT
    say("   brawl screens", screens)
    release()
    c = sc.brawl.campaign
    log["fight"] = dict(seconds=round(t, 1), score=c.score, stage=c.stage, tickets=c.tickets, hp=c.player.health)
    say("   fight", log["fight"])
    tap(K.K_ESCAPE, after=20)                            # PAUSED: RESUME / CONTROLS / QUIT
    tap(K.K_DOWN, after=8)
    tap(K.K_DOWN, after=8)
    tap(K.K_RETURN, after=30)
    wait_for(lambda: room() is not None and not G.game.scenes.transitioning, 15, "lobby")
    mark("D4 GAME COMPLETE: tickets, HUD, quest tracker")
    seconds(4.0)
    log["settled"] = (profile().tokens, profile().tickets, manager().hud_text())
    say("   after settle", log["settled"])
    settle(6)
    mark("D5 PRIZE PLAZA: buy a Free Play Coupon")
    go_to_room("prize_plaza")
    seconds(0.6)
    use("prize_plaza", label="PRIZE COUNTER", until=lambda s: isinstance(s, ShopScene), wait=10)
    seconds(2.0)
    tb = profile().tickets
    coupons_before = profile().inventory.get_quantity("free_play_coupon") if hasattr(profile(), "inventory") else None
    tap(K.K_e, after=25)
    seconds(0.6)
    tap(K.K_e, after=40)
    seconds(2.0)
    log["buy"] = (tb, profile().tickets)
    say("   tickets", log["buy"])
    tap(K.K_ESCAPE, after=30)
    settle(6)
    mark("D6 BAG: the coupon is in the inventory")
    seconds(0.5)
    tap(K.K_i, "i", after=20)
    seconds(3.0)
    r = room()
    log["bag_open"] = r is not None and getattr(r, "inventory_ui", None) is not None
    say("   bag open", log["bag_open"], "scene", type(scene()).__name__)
    tap(K.K_ESCAPE, after=20)
    seconds(1.5)
    mark("end")
    rec.stop()
    shutil.rmtree(tmp, ignore_errors=True)
    say("LOG", log)
    return log


# ------------------------------------------------------------------------------------------------ PUZZLE MAZE
class Keys:
    def __init__(self, down=()):
        self.down = set(down)

    def __getitem__(self, k):
        return k in self.down


def enemy_polymorphism():
    from puzzle_maze.game import Game as MazeGame, GameScene
    pygame.init()
    big = pygame.font.Font(CJK, 46)
    small = pygame.font.Font(CJK, 36)
    g = MazeGame(headless=True, persistent=False)
    g.start(onboarding=False)
    s = g.session
    DTm = 1 / 60
    caption = {"lines": [], "t": 0.0}
    log = []

    def frame(keys=()):
        g.update(DTm, Keys(keys))
        g.draw(DTm)
        surf = g.screen.copy()
        if caption["t"] > 0 and caption["lines"]:
            caption["t"] -= DTm
            h = 24 + 56 * len(caption["lines"])
            band = pygame.Surface((surf.get_width(), h), pygame.SRCALPHA)
            band.fill((8, 6, 24, 215))
            surf.blit(band, (0, surf.get_height() - h - 70))
            for i, (txt, col) in enumerate(caption["lines"]):
                f = big if i == 0 else small
                surf.blit(f.render(txt, True, col), (24, surf.get_height() - h - 62 + i * 56))
        rec.grab(surf)

    def say_cap(lines, secs=2.4):
        caption["lines"], caption["t"] = lines, secs

    def path_dir(goal):
        p = s.player
        start = (p.x, p.y)
        prev = {start: None}
        q = collections.deque([start])
        while q:
            n = q.popleft()
            if n == goal:
                break
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                m = (n[0] + d[0], n[1] + d[1])
                if m in prev or (m != goal and not s.can_enter(*m)):
                    continue
                prev[m] = n
                q.append(m)
        if goal not in prev or goal == start:
            return None
        n = goal
        while prev[n] != start:
            n = prev[n]
        return (n[0] - start[0], n[1] - start[1])

    KEYMAP = {(1, 0): K.K_d, (-1, 0): K.K_a, (0, 1): K.K_s, (0, -1): K.K_w}
    NAMES = {"slime": "Slime", "bat": "Bat", "guardian": "Guardian", "armored_beetle": "ArmoredBeetle"}

    def hit_once(kind, max_secs=8.0, want=None):
        """Walk next to the first live enemy of `kind`, face it, press J once. Returns (before, after, shield)."""
        for i in range(int(max_secs / DTm)):
            e = next((x for x in s.combat.enemies if x.kind == kind and x.hp > 0 and not x.dormant), None)
            if e is None:
                return None
            p = s.player
            if p.hp <= 1:
                p.hp = p.max_hp                         # (recording aid: keep the player alive; logged)
                log.append("hp refill")
            dist = abs(e.x - p.x) + abs(e.y - p.y)
            if dist == 1 and p.attack_cooldown <= 0 and (want is None or want(e)):
                p.facing = (e.x - p.x, e.y - p.y)
                hp0 = e.hp
                g.event(pygame.event.Event(K.KEYDOWN, key=K.K_j, mod=0, unicode="j", scancode=0))
                shield = "shield" in s.combat.events
                hp1 = e.hp
                g.event(pygame.event.Event(K.KEYUP, key=K.K_j, mod=0))
                frame()
                return e, hp0, hp1, shield
            d = path_dir((e.x, e.y)) if dist > 1 else None
            frame([KEYMAP[d]] if d else ())
        return None

    def show(kind, res, extra=""):
        if res is None:
            log.append(f"{kind}: no hit")
            return
        e, hp0, hp1, shield = res
        name = NAMES.get(kind, kind)
        if shield:
            lines = [(f"{name}  →  SHIELD", (255, 216, 74)),
                     (f"receive_damage(sword): HP {hp0} → {hp1}  正面被擋下{extra}", (237, 235, 255))]
        else:
            lines = [(f"{name}  →  HIT", (92, 255, 157)),
                     (f"receive_damage(sword): HP {hp0} → {hp1}{extra}", (237, 235, 255))]
        say_cap(lines)
        log.append((kind, hp0, hp1, "shield" if shield else "hit"))
        for _ in range(int(2.2 / DTm)):
            frame()

    def enter(rid):
        s.enter(rid, tuple(s.rooms.data.get("spawn", (2, 7))))
        g.visual = [s.player.x, s.player.y]
        g.scene = GameScene.PLAY
        g.fade = 0
        g.toast_time = 0

    enter("r3")
    rec.start(os.path.join(V2, "enemy_polymorphism.mp4"), scale=1)
    say_cap([("同一個 attack()，不同的敵人物件", (25, 240, 255)), ("Puzzle Maze · 真實遊戲畫面", (156, 151, 201))], 2.0)
    for _ in range(int(2.0 / DTm)):
        frame()
    show("slime", hit_once("slime"))
    enter("r9")
    for _ in range(20):
        frame()
    show("guardian", hit_once("guardian", 10))
    res = hit_once("armored_beetle", 10)
    show("armored_beetle", res)
    if res is not None and not res[3]:
        log.append("beetle was not shielded on the first hit")
    for _ in range(20):
        frame()
    rec.stop()
    say("LOG", log)


# ------------------------------------------------------------------------------------------------ TRIAL 02
def trial02_bout(seconds_=14.0):
    sys.path.insert(0, LOBBY)
    import unbeaten_record as T
    import unbeaten_testing as UT
    from player_profile import PlayerProfile
    from local_session import LocalSession
    from unbeaten_scene import TournamentHallScene
    from game import Game
    pygame.init()
    profile = PlayerProfile(profile_id="rec-trial02", display_name="DEMO")
    profile.set_story({"opening_done": True, "completed": ["grand_tour", "meet_the_locals", "arcade_explorer",
                                                          "earn_some_rewards"], "flags": {"vending_secret": True}})
    game = Game(session=LocalSession(profile))
    G.game = game
    m = game.hub.story.manager
    m.handle("vending_secret")
    m.handle("secret_item_found", Q.SECRET_ITEM_RETRO_RACER)
    m.handle("secret_trial_done", "trial_01")
    m.handle("secret_item_found", Q.SECRET_ITEM_CLAW)
    m.handle(T.INTRO_FLAG)
    m.save_trial_progress(T.TRIAL_ID, {"registered": True, "rounds": 0, "bracket": False, "trophies": False,
                                       "key": False})
    game.scenes.push(TournamentHallScene(game, game.session.primary), fade=False)
    d = UT.HallDriver(game)
    real_frames = d.frames

    def frames(n, events=()):
        for i in range(n):
            real_frames(1, events if i == 0 else ())
            rec.grab(game.screen)
    d.frames = frames
    d.seconds(1.0)
    rec.start(os.path.join(V2, "trial02_bout.mp4"))
    d.seconds(1.0)
    bout_scene = d.start_round()
    say("bout scene", type(bout_scene).__name__, "brawl", type(bout_scene.brawl).__name__,
        "bases", [b.__name__ for b in type(bout_scene.brawl).__mro__[:3]])
    result = d.fight(limit=seconds_)
    say("result after", seconds_, "s:", result, "opponent", type(bout_scene.bout.opponent).__name__ if bout_scene.bout else None)
    d.seconds(0.5)
    rec.stop()


if __name__ == "__main__":
    for name in sys.argv[1:]:
        print("== recording", name, flush=True)
        globals()[name]()
