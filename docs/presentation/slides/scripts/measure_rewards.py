"""Measure, on the real game with bots and throw-away saves, how fast each minigame can pay Tickets (Live Demo planning).
Nothing is recorded; no game code is changed.   python measure_rewards.py [volley|maze|galaxy|brawl] ..."""
import sys
import time
import gamerec as G
from gamerec import *  # noqa: F401,F403
import clips_games as CG
import pygame
from pixel_volleyball.model import MatchState

K = pygame


def volley_bot(sc):
    v = sc.volley
    match = v.match
    if match.state is MatchState.FINISHED:
        if v.ticket_playing:
            step(hold(()))
            return None
        return "over"
    if match.state is not MatchState.PLAYING:
        step(hold(()))
        return None
    me, ball = match.players[0], match.ball
    keys = set()
    x, y, vx, vy = ball.x, ball.y, ball.vx, ball.vy
    for _ in range(240):
        vy += 430 * (1 / 120)
        x += vx / 120
        y += vy / 120
        if x < 26 or x > 374:
            vx = -vx
        if y >= me.y - 10 and vy > 0:
            break
    target = (min(x, 186) - 5) if x < 200 else 90
    if abs(ball.x - me.x) < 26 and 0 < me.y - ball.y < 70 and ball.vy > 0:
        keys.add(K.K_w)
    if target < me.x - 3:
        keys.add(K.K_a)
    elif target > me.x + 3:
        keys.add(K.K_d)
    step(hold(keys))
    return None


def run(machine, cls, start_key, bot, limit, leave):
    g, tmp = make_game(tokens=45, tickets=60)
    t0, k0 = profile().tokens, profile().tickets
    sc = use("arcade_floor", machine=machine, until=lambda s: type(s).__name__ == cls, wait=15)
    seconds(1.0)
    tap(start_key, after=10)
    n, over = 0, False
    for n in range(int(limit / DT)):
        if bot(sc) == "over":
            over = True
            break
    play_s = n * DT
    release()
    seconds(1.0)
    leave(sc)
    wait_for(lambda: room() is not None and not G.game.scenes.transitioning, 15, "lobby")
    seconds(2.0)
    say(f"{machine}: played {play_s:.1f}s over={over}  tokens {t0}->{profile().tokens}  tickets {k0}->{profile().tickets}"
        f"  tracker={manager().hud_text()!r}")


def menu_leave(sc):
    tap(K.K_ESCAPE, after=10)
    tap(K.K_DOWN, after=5)
    tap(K.K_DOWN, after=5)
    tap(K.K_RETURN, after=30)


def esc_leave(sc):
    tap(K.K_ESCAPE, after=30)


def brawl_bot_factory():
    clock = [0.0]

    def bot(sc):
        b = sc.brawl
        c = b.campaign
        clock[0] += DT
        if b.screen != "playing" or c is None:
            if int(clock[0] * 60) % 30 == 0:
                step([ev(K.KEYDOWN, K.K_RETURN), ev(K.KEYUP, K.K_RETURN)])
            else:
                step(hold(()))
            return None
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
            else:
                if (dx > 0) != (p.facing > 0):
                    keys.add(K.K_RIGHT if dx > 0 else K.K_LEFT)
        else:
            keys.add(K.K_RIGHT)
        evs = hold(keys)
        if en and int(clock[0] * 60) % 12 == 0:
            evs += [ev(K.KEYDOWN, K.K_j), ev(K.KEYUP, K.K_j)]
        step(evs)
        if c.state in ("victory", "defeat", "over"):
            return "over"
        return None
    return bot


def brawl_leave(sc):
    tap(K.K_ESCAPE, after=20)
    for _ in range(40):
        if room() is not None:
            return
        tap(K.K_DOWN, after=4)
        tap(K.K_RETURN, after=20)


if __name__ == "__main__":
    for what in sys.argv[1:]:
        t = time.time()
        if what == "volley":
            run("pixel_volleyball", "PixelVolleyballScene", K.K_e, volley_bot, 400, esc_leave)
        elif what.startswith("maze"):
            secs = float(what[4:] or 45)
            run("puzzle_drop", "CatMazeScene", K.K_RETURN, lambda sc: CG.maze_bot(sc), secs, menu_leave)
        elif what.startswith("galaxy"):
            secs = float(what[6:] or 90)
            run("galaxy_defender", "GalaxyDefenderScene", K.K_RETURN, lambda sc: CG.galaxy_bot(sc), secs, menu_leave)
        elif what.startswith("brawl"):
            secs = float(what[5:] or 45)
            run("neon_brawl", "NeonBrawlScene", K.K_RETURN, brawl_bot_factory(), secs, brawl_leave)
        print(f"   ({time.time() - t:.0f}s wall)", flush=True)
