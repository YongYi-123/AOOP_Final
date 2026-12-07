"""Clips recorded from the real arcade lobby (no game code changed).  Run: python record_clips.py <name> ..."""
import shutil
import gamerec as G
from gamerec import *  # noqa: F401,F403
import pygame

K = pygame


def _cls(name):
    return lambda s: type(s).__name__ == name


def scene_transition():
    """HOME -> ARCADE FLOOR -> HOME -> PRIZE PLAZA through the real doorways (scanline wipe)."""
    g, tmp = make_game()
    seconds(1)
    rec.start(f"{OUT}/scene_transition.mp4")
    seconds(1.0)
    go_to_room("arcade_floor")
    seconds(0.8)
    go_to_room("prize_plaza")
    seconds(1.2)
    rec.stop()
    shutil.rmtree(tmp, ignore_errors=True)


def minigame_integration():
    """Three different cabinets, ONE entry flow: walk up -> [E] -> PLAY? -> confirm -> the game's own title screen."""
    g, tmp = make_game(tokens=60)
    rec.start(f"{OUT}/minigame_integration.mp4")
    for machine, cls in (("puzzle_drop", "CatMazeScene"), ("galaxy_defender", "GalaxyDefenderScene"),
                         ("cat_minesweeper", "CatTerritoryScene")):
        approach("arcade_floor", machine=machine)
        seconds(0.4)
        tap(K.K_e, after=25)                       # the PLAY? prompt
        seconds(0.9)
        tap(K.K_e, after=20)
        wait_for(lambda: _cls(cls)(scene()) and not G.game.scenes.transitioning, 15, cls)
        seconds(1.6)
        back_to_room()
        seconds(0.3)
    rec.stop()
    shutil.rmtree(tmp, ignore_errors=True)


def cat_territory():
    """Cat Territory solved with the repository's own TerritorySolver: cursor keys + E, like a player."""
    from cat_territory.solver import TerritorySolver
    g, tmp = make_game(tokens=60)
    sc = use("arcade_floor", machine="cat_minesweeper", until=_cls("CatTerritoryScene"), wait=15)
    rec.start(f"{OUT}/cat_territory.mp4")
    seconds(0.8)
    tap(K.K_e, after=20)                           # start the first board
    seconds(0.6)
    t = sc.territory
    b = t.board
    sol = TerritorySolver.solutions(b.regions, limit=1)[0]     # column of the cat in each row
    say("board", b.size, "solution", sol)
    for y, x in enumerate(sol):
        while t.cursor[0] != x or t.cursor[1] != y:
            cx, cy = t.cursor
            if cy != y:
                tap(K.K_DOWN if cy < y else K.K_UP, after=3)
            else:
                tap(K.K_RIGHT if cx < x else K.K_LEFT, after=3)
        seconds(0.15)
        tap(K.K_e, after=10)
    seconds(2.5)
    say("outcome", b.outcome, b.state)
    rec.stop()
    release()
    shutil.rmtree(tmp, ignore_errors=True)


def story_finale():
    """Non-spoiler story material: Miao Meow's talk, TRIAL 01's dark room and the power coming on, the Legacy Terminal's
    fourth row and the start of THE LOST SIGNAL (no ending, no puzzle answers).  Prerequisites for the finale are set up
    through the story's own events (state-based, like arcade_lobby/verify_finale.py); the rest is real game play."""
    import pygame
    import golden_age_testing as GT
    from golden_age_scene import GoldenAgeScene
    from legacy_terminal import LegacyTerminalScene
    g, tmp = make_game(stage="finale", tokens=45)
    prof = profile()
    prof.set_story({**prof.story, "flags": {**prof.story.get("flags", {}), "vending_secret": True},
                    "stats": {**prof.story.get("stats", {}), "secret_items": ["retro_racer_reverse_gear"]}})
    m = manager()
    rec.start(f"{OUT}/story_finale.mp4")
    # (1) an NPC: Miao Meow talks to the player
    seconds(0.5)
    brain = story().brain
    target = brain.room_id if brain.room_id in ("home", "arcade_floor", "prize_plaza") else "home"
    r = go_to_room(target)
    miao = getattr(r, "miao", None)
    for _ in range(6):
        if miao is not None and miao.present:
            break
        seconds(2)
        miao = getattr(room(), "miao", None)
    if miao is not None and miao.present:
        walk_to(miao.zone, limit=10, label="Miao Meow")
        frames(3)
        tap(K.K_e, after=20)
        for _ in range(3):
            if story().dialogue is not None:
                seconds(1.2)
                tap(K.K_e, after=3)
        seconds(1.0)
        while story().dialogue is not None:
            seconds(0.5)
            tap(K.K_e, after=3)
    # (2) TRIAL 01: the dark room, then the power comes on
    orig = G.game.step

    def stepper(events, dt):
        orig(events, dt)
        rec.grab()
    G.game.step = stepper
    G.game.scenes.push(GoldenAgeScene(G.game, G.game.session.primary), fade=False)
    d = GT.Driver(G.game)
    manager().handle("trial01_intro")
    d.seconds(2.0)
    d.talk_through()
    d.seconds(1.5)
    d.restore_power()
    d.seconds(1.5)
    G.game.scenes.pop()
    G.game.step = orig
    seconds(1.0)
    # (3) THE LOST SIGNAL: the terminal's fourth row, then the restoration starts
    for ch in Q.CHAPTERS:
        m.handle("secret_item_found", ch.item)
        m.handle("secret_trial_done", ch.trial)
    seconds(0.5)
    G.game.scenes.push(LegacyTerminalScene(G.game, G.game.session.primary), fade=False)
    seconds(5.0)
    term = scene()
    term.index = 3
    seconds(1.0)
    tap(K.K_e, after=40)
    seconds(5.0)                                   # RESTORE CORE interface (the archived message itself is NOT recorded: spoiler)
    rec.stop()
    say("scene at end:", type(scene()).__name__)
    shutil.rmtree(tmp, ignore_errors=True)
