"""Clips from the minigames themselves (real games driven by bots; no game code changed)."""
import collections
import shutil
import gamerec as G
from gamerec import *  # noqa: F401,F403
import pygame

K = pygame
os_env = None


def _cls(name):
    return lambda s: type(s).__name__ == name


# ---------------------------------------------------------------------------------------------- PUZZLE MAZE
class Keys:
    def __init__(self, down=()):
        self.down = set(down)

    def __getitem__(self, k):
        return k in self.down


def puzzle_maze(rooms=(("r3", 5.0), ("r9", 12.0))):
    """The real Puzzle Maze (stand-alone game object, 960x720), a scripted player fights a room's monsters.
    Left to right: Slime / Bat (room 3), then Guardian + Armored Beetle (room 9)."""
    from puzzle_maze.game import Game as MazeGame, GameScene
    pygame.init()
    g = MazeGame(headless=True, persistent=False)
    g.start(onboarding=False)
    s = g.session
    DTm = 1 / 60
    t = [0]

    def frame(keys=()):
        g.update(DTm, Keys(keys))
        g.draw(DTm)
        rec.grab(g.screen)
        t[0] += 1

    def nearest_enemy():
        en = [e for e in s.combat.enemies if getattr(e, "alive", True)]
        if not en:
            return None
        p = s.player
        return min(en, key=lambda e: abs(e.x - p.x) + abs(e.y - p.y))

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
    first = True
    for rid, secs in rooms:
        s.enter(rid, tuple(s.rooms.data.get("spawn", (2, 7))))
        g.visual = [s.player.x, s.player.y]
        g.scene = GameScene.PLAY
        g.fade = 0
        g.toast_time = 0
        if first:
            rec.start(f"{OUT}/puzzle_maze.mp4", scale=1)
            first = False
        for _ in range(30):
            frame()
        n = int(secs / DTm)
        for i in range(n):
            e = nearest_enemy()
            if e is None:
                frame()
                if i > 90:
                    break
                continue
            p = s.player
            dist = abs(e.x - p.x) + abs(e.y - p.y)
            if dist == 1:
                p.facing = (e.x - p.x, e.y - p.y)
                if i % 20 == 0:
                    g.event(pygame.event.Event(K.KEYDOWN, key=K.K_j, mod=0, unicode="j", scancode=0))
                frame()
            else:
                d = path_dir((e.x, e.y))
                frame([KEYMAP[d]] if d else ())
            if s.player.hp <= 0:
                s.player.hp = s.player.max_hp
        for _ in range(20):
            frame()
        say(room_done := rid, "enemies left:", [type(e).__name__ for e in s.combat.enemies if getattr(e, 'alive', True)], "hp", s.player.hp)
    rec.stop()


# ---------------------------------------------------------------------------------------------- bots (from verify_main_story)
MAZE_DIRS = {(0, -1): K.K_UP, (0, 1): K.K_DOWN, (-1, 0): K.K_LEFT, (1, 0): K.K_RIGHT}


def maze_step_towards(run, goal_fn, avoid):
    view = run._cat_maze()
    start = run.cat.nearest_tile()
    prev = {start: None}
    q = collections.deque([start])
    found = None
    while q:
        t = q.popleft()
        if goal_fn(t):
            found = t
            break
        for d in MAZE_DIRS:
            n = (t[0] + d[0], t[1] + d[1])
            if n in prev or not view.is_open(n) or n in view.restricted or (n in avoid and n != start):
                continue
            prev[n] = t
            q.append(n)
    if found is None or found == start:
        return None
    while prev[found] != start:
        found = prev[found]
    return (found[0] - start[0], found[1] - start[1])


def maze_bot(sc, careless=False):
    from neon_cat_maze.game import Screen as MS
    g = sc.cat_maze
    run = g.run
    if g.screen is MS.OVER:
        return "over"
    if g.screen is not MS.PLAYING:
        step(hold(()))
        return None
    danger = set()
    if not careless:
        for r in run.robots:
            if r.hostile and not r.fright:
                rt = r.nearest_tile()
                for dx in range(-2, 3):
                    for dy in range(-2, 3):
                        if abs(dx) + abs(dy) <= 2:
                            danger.add((rt[0] + dx, rt[1] + dy))
    goal = lambda t: t in run.fish
    d = maze_step_towards(run, goal, danger) or maze_step_towards(run, goal, set())
    step(hold([MAZE_DIRS[d]] if d else ()))
    return None


def galaxy_bot(sc, dodge=False):
    from galaxy_defender.game import Screen as GS
    g = sc.galaxy
    run = g.run
    if g.screen is GS.OVER:
        return "over"
    if g.screen is not GS.PLAYING:
        step(hold(()))
        return None
    keys = {K.K_SPACE}
    threats = [b for b in run.enemy_bolts if 180 < b.y < 272 and abs(b.x - run.x) < 14] if dodge else []
    if threats:
        target = run.x + (30 if threats[0].x < run.x else -30)
    elif run.boss:
        target = run.boss.x
    elif run.enemies:
        target = max(run.enemies, key=lambda e: (e.y, -abs(e.x - run.x))).x
    else:
        target = 200
    if target < run.x - 2:
        keys.add(K.K_a)
    elif target > run.x + 2:
        keys.add(K.K_d)
    step(hold(keys))
    return None


def bfs_demo(play_seconds=14):
    """NEON CAT MAZE: the cat collects fish while robots chase it (their pursuit uses neon_cat_maze/pathing.py BFS fields)."""
    g, tmp = make_game(tokens=60)
    sc = use("arcade_floor", machine="puzzle_drop", until=_cls("CatMazeScene"), wait=15)
    seconds(1.0)
    tap(K.K_RETURN, after=10)
    rec.start(f"{OUT}/bfs_demo.mp4")
    seconds(1.0)
    n = int(play_seconds / DT)
    for i in range(n):
        if maze_bot(sc, careless=True) == "over":
            break
    release()
    seconds(0.5)
    say("robots:", [(type(r).__name__, r.nearest_tile(), r.hostile) for r in sc.cat_maze.run.robots][:5])
    rec.stop()
    shutil.rmtree(tmp, ignore_errors=True)


def reward_flow():
    """Insert a token -> play -> settle -> Ticket notice, HUD and quest tracker react (CAT TERRITORY, solved with the repo's solver)."""
    from cat_territory.solver import TerritorySolver
    g, tmp = make_game(tokens=45, tickets=60)
    approach("arcade_floor", machine="cat_minesweeper")
    say("before: tokens", profile().tokens, "tickets", profile().tickets)
    rec.start(f"{OUT}/reward_flow.mp4")
    seconds(0.6)
    tap(K.K_e, after=25)                      # PLAY (COST 1 TOKEN)?
    seconds(0.9)
    tap(K.K_e, after=30)                      # confirm: the token is taken (HUD counts down)
    wait_for(lambda: _cls("CatTerritoryScene")(scene()) and not G.game.scenes.transitioning, 15, "territory")
    sc = scene()
    seconds(0.8)
    tap(K.K_e, after=15)
    t = sc.territory
    sol = TerritorySolver.solutions(t.board.regions, limit=1)[0]
    for y, x in enumerate(sol):
        while t.cursor[0] != x or t.cursor[1] != y:
            cx, cy = t.cursor
            if cy != y:
                tap(K.K_DOWN if cy < y else K.K_UP, after=2)
            else:
                tap(K.K_RIGHT if cx < x else K.K_LEFT, after=2)
        tap(K.K_e, after=6)
    seconds(1.5)
    tap(K.K_ESCAPE, after=10)                 # leave: the room settles the play session exactly once
    wait_for(lambda: room() is not None and not G.game.scenes.transitioning, 10, "lobby")
    seconds(3.0)                              # GAME COMPLETE +N TICKETS, HUD and quest tracker updated
    say("after: tokens", profile().tokens, "tickets", profile().tickets, "outcome", t.board.outcome)
    rec.stop()
    shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------------------------------------- RETRO RACER
def racer_keys(r):
    """Autopilot for a normal race: floor it, steer with the road's curve (the real car physics does the rest)."""
    p, road = r.player, r.road
    steer = max(-1, min(1, (0 - p.x) * 3 + road.segment_at(p.front_z).curve * 0.6))
    keys = set()
    if p.speed_percent < 0.8:
        keys.add(K.K_UP)
    if steer < -0.25:
        keys.add(K.K_LEFT)
    elif steer > 0.25:
        keys.add(K.K_RIGHT)
    return keys


def racer_enter_and_drive(drive_seconds, record_load=False):
    """Pay at the cabinet is done by the caller.  Waits for the game, ENTERs through the menus, drives."""
    sc = scene()
    wait_for(lambda: sc.racer is not None and sc.racer.state.name == "TITLE", 60, "racer title")
    r = sc.racer
    return sc, r


def retro_racer():
    g, tmp = make_game(tokens=45)
    approach("arcade_floor", machine="retro_racer")
    seconds(0.4)
    tap(K.K_e, after=25)
    seconds(0.8)
    rec.start(f"{OUT}/retro_racer.mp4")
    tap(K.K_e, after=30)                      # confirm payment (HUD: token taken)
    seconds(0.5)
    rec.pause()                               # (the game loads for ~1 s: skipped)
    wait_for(lambda: _cls("RetroRacerScene")(scene()) and not G.game.scenes.transitioning, 30, "racer")
    sc = scene()
    wait_for(lambda: sc.racer is not None and sc.racer.state.name == "TITLE", 60, "racer title")
    rec.resume()
    r = sc.racer
    seconds(1.0)
    for _ in range(40):
        if r.state.name in ("COUNTDOWN", "PLAYING"):
            break
        tap(K.K_RETURN, after=22)
    wait_for(lambda: r.state.name == "PLAYING", 20, "race")
    for i in range(int(14 / DT)):
        step(hold(racer_keys(r)))
    release()
    rec.stop()
    shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------------------------------------- BACKUP DEMO (D1-D6)
def backup_demo():
    """The planned live demo (docs/presentation/DEMO_SCRIPT.md D1-D6) played by the bots in real time, for use if the
    live game cannot be started: lobby -> Retro Racer (pay, play, leave) -> tracker -> Cat Maze title -> Prize Plaza shop."""
    from shop_ui import ShopScene
    g, tmp = make_game(tokens=45, tickets=60)
    say("start: tokens", profile().tokens, "tickets", profile().tickets)
    rec.start(f"{OUT}/backup_demo.mp4")
    mark = lambda label: say(f"[{rec.frames_written / 30:6.1f}s] {label}")
    seconds(4.0)
    mark("D1 walk to the arcade floor")
    go_to_room("arcade_floor")
    seconds(4.0)
    mark("D2 Retro Racer: pay")
    approach("arcade_floor", machine="retro_racer")
    seconds(1.5)
    tap(K.K_e, after=25)
    seconds(1.6)
    say("   tokens before paying", profile().tokens)
    tap(K.K_e, after=30)
    seconds(1.2)
    say("   tokens after paying", profile().tokens)
    mark("D3 load + play")
    wait_for(lambda: _cls("RetroRacerScene")(scene()) and not G.game.scenes.transitioning, 30, "racer")
    sc = scene()
    wait_for(lambda: sc.racer is not None and sc.racer.state.name == "TITLE", 60, "racer title")
    r = sc.racer
    seconds(1.0)
    for _ in range(40):
        if r.state.name in ("COUNTDOWN", "PLAYING"):
            break
        tap(K.K_RETURN, after=26)
    wait_for(lambda: r.state.name == "PLAYING", 20, "race")
    for i in range(int(30 / DT)):
        step(hold(racer_keys(r)))
    release()
    tap(K.K_ESCAPE, after=40)                 # pause menu
    seconds(1.0)
    tap(K.K_q, after=40)                      # quit to the lobby
    wait_for(lambda: room() is not None and not G.game.scenes.transitioning, 15, "lobby")
    settle(6)
    mark("D4 tracker")
    seconds(9.0)
    say("   games played", profile().total_games_played if hasattr(profile(), 'total_games_played') else '?')
    mark("D5 Cat Maze title")
    approach("arcade_floor", machine="puzzle_drop")
    seconds(1.0)
    tap(K.K_e, after=25)
    seconds(1.2)
    tap(K.K_e, after=30)
    wait_for(lambda: _cls("CatMazeScene")(scene()) and not G.game.scenes.transitioning, 15, "cat maze")
    seconds(7.0)
    tap(K.K_ESCAPE, after=30)                 # ESC at the title screen leaves the game
    wait_for(lambda: room() is not None and not G.game.scenes.transitioning, 15, "lobby")
    settle(6)
    seconds(9.0)
    mark("D6 Prize Plaza shop")
    go_to_room("prize_plaza")
    seconds(1.5)
    use("prize_plaza", label="PRIZE COUNTER", until=lambda s: isinstance(s, ShopScene), wait=10)
    seconds(5.0)
    say("   tickets before buying", profile().tickets)
    tap(K.K_e, after=25)
    seconds(0.8)
    tap(K.K_e, after=40)                      # confirm: Free Play Coupon for 12 tickets
    seconds(5.0)
    say("   tickets after buying", profile().tickets)
    for _ in range(3):
        tap(K.K_RIGHT, after=10)
    for _ in range(3):
        tap(K.K_DOWN, after=10)
    seconds(1.5)
    tap(K.K_e, after=25)
    seconds(0.8)
    tap(K.K_e, after=40)                      # the 50-ticket item: cannot afford, nothing changes
    seconds(6.0)
    say("   tickets after the unaffordable try", profile().tickets)
    tap(K.K_ESCAPE, after=30)
    seconds(4.0)
    mark("end")
    rec.stop()
    shutil.rmtree(tmp, ignore_errors=True)
