"""Chapter 02 -> Trial 02 -> Chapter 03 -> Trial 03 acceptance run, on the THROW-AWAY profile verify_main_story.py builds.

    python3 verify_endgame.py          (headless: SDL dummy video/audio; ~15-25 minutes)

Step 1 runs verify_main_story.main() unchanged (new profile -> opening -> tour -> Konami -> Chapter 01 -> Trial 01 ->
Chapter 02 -> Golden Cat). It leaves its temporary save folder in place; this script reloads that profile through the
real title/profile screens and keeps going with real key events (one frame at a time):

  * Trial 02: unbeaten_testing.HallDriver plays every puzzle and the three NEON BRAWL fights with a keyboard bot.
  * Chapter 03: the Dungeon Maze is a 28-room campaign that cannot be walked by a bot. The Maze cabinet is entered
    through the real arcade, but the Grey Pixel itself is granted with DIRECT STATE SETUP
    (maze.session.grey_pixel = True, then the lobby adapter's own sync_story() raises the real
    secret_item_found event). This is the only injected step and it is logged as such.
  * Trial 03: Trial3Driver walks the two rooms along the scene's own collision boxes and presses real keys.
  * Earnings top-ups use real rounds of Cat Maze (verify_main_story.one_round).
Screenshots: review_screenshots/endgame/.
"""
import json
import os
import shutil
import sys

import verify_main_story as V

import pygame

K = pygame
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "review_screenshots", "endgame")
os.makedirs(OUT, exist_ok=True)
for _f in os.listdir(OUT):
    os.remove(os.path.join(OUT, _f))
V.OUT = OUT

import final_challenge_art as art  # noqa: E402
import quests as Q  # noqa: E402
from cat_maze_scene import CatMazeScene  # noqa: E402
from collection_ui import CollectionScene  # noqa: E402
from final_challenge_scene import FinalChallengeScene  # noqa: E402
from game import Game  # noqa: E402
from golden_age_testing import Driver, key_down, key_up  # noqa: E402
from legacy_terminal import LegacyTerminalScene  # noqa: E402
from profile_manager import ProfileManager  # noqa: E402
from unbeaten_scene import TournamentHallScene  # noqa: E402
from unbeaten_testing import HallDriver  # noqa: E402
from vending_ui import VendingScene  # noqa: E402

say, check, tap, frames, seconds = V.say, V.check, V.tap, V.frames, V.seconds
scene, manager, profile, shot = V.scene, V.manager, V.profile, V.shot


def konami():
    for k in (K.K_UP, K.K_UP, K.K_DOWN, K.K_DOWN, K.K_LEFT, K.K_RIGHT, K.K_LEFT, K.K_RIGHT, K.K_b, K.K_a):
        tap(k, after=4)


def reload_profile(pid):
    """Quit and come back through the real title screen -> profile select."""
    V.game.quit()
    V.game = Game(profiles=ProfileManager(V.SAVES), debug=True)
    frames(30)
    tap(K.K_RETURN, after=60)
    sel = scene()
    sel.selected = next(i for i, info in enumerate(sel.infos) if info.profile_id == pid)
    tap(K.K_RETURN, after=60)
    V.wait_for(lambda: V.game.hub is not None, 10, "hub")
    V.settle(20)


def open_terminal(index):
    """Real route: walk to the VEND-O-MATIC, press E, Konami code, terminal, highlight trial `index`."""
    V.use("arcade_floor", kind="VendingMachine", until=lambda s: isinstance(s, VendingScene))
    seconds(1)
    konami()
    V.wait_for(lambda: isinstance(scene(), LegacyTerminalScene), 15, "legacy terminal")
    seconds(8)
    term = scene()
    term.index = index
    seconds(0.3)
    return term


class Trial3Driver(Driver):
    """Walks Trial 03's two rooms with the arrow keys along the scene's own collision boxes."""

    @property
    def room(self):
        s = self.scene
        assert isinstance(s, FinalChallengeScene), s
        return s

    def _solids(self, s):
        solids = list(s.room_solids[s.room])
        if s.room == "service" and "guarded" not in s.progress:
            solids.append(art.PORTAL)
        return solids

    def _spot(self, s, x, y):
        feet = pygame.Rect(int(x) - s.avatar.FEET_W // 2, int(y) - s.avatar.FEET_H, s.avatar.FEET_W, s.avatar.FEET_H)
        return next((st for st in s.stations if st.zone.colliderect(feet)), None)

    def route(self, s, goal):
        from collections import deque
        start = (s.avatar.x, s.avatar.y)
        seen = {start: None}
        todo = deque([start])
        solids = self._solids(s)
        while todo:
            cur = todo.popleft()
            hit = self._spot(s, *cur)
            if hit is not None and hit.key == goal and all(
                    getattr(self._spot(s, cur[0] + dx, cur[1] + dy), "key", None) == goal
                    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2))):
                path = []
                while seen[cur] is not None:
                    prev = seen[cur]
                    path.append((cur[0] - prev[0], cur[1] - prev[1]))
                    cur = prev
                return path[::-1]
            for dx, dy in ((4, 0), (-4, 0), (0, 4), (0, -4)):
                nxt = (cur[0] + dx, cur[1] + dy)
                feet = pygame.Rect(int(nxt[0]) - 5, int(nxt[1]) - 5, 10, 5).inflate(4, 4)
                if nxt not in seen and 0 <= nxt[0] < 400 and 0 <= nxt[1] < 300 and feet.collidelist(solids) == -1:
                    seen[nxt] = cur
                    todo.append(nxt)
        return None

    def walk_to(self, key, limit=1500):
        for attempt in range(4):             # (Miao Meow moves; try again if the target shifted)
            try:
                return super().walk_to(key, limit)
            except AssertionError:
                if attempt == 3:
                    raise
                self.frames(15)

    def read(self, limit=30):
        n = 0
        while self.room.dialogue is not None and n < limit:
            self.seconds(1.2)
            if self.room.dialogue is None:
                break
            self.tap(K.K_e)
            n += 1
        self.frames(8)

    def visit(self, key, read=True):
        self.use(key)
        if read:
            self.read()

    def watch_film(self, name):
        self.room.film_paused = False
        n = 0
        while self.room.film is not None and n < 40 * 60:
            self.frames(1)
            n += 1
            if n == 300:
                shot(name)


def play_trial3(d, T):
    sc = d.room
    shot("t3_01_entry_hall")
    d.read()
    shot("t3_02_hall_after_intro")
    # optional jokes: nothing may count as evidence
    d.visit("snack", read=False)
    shot("t3_03_optional_receipt")
    d.tap(K.K_ESCAPE)
    d.visit("coat", read=False)
    d.tap(K.K_ESCAPE)
    check("T3 optional notes are not evidence", not d.room.clues)
    # sync before the foyer scan: must refuse
    d.visit("sync", read=False)
    d.tap(K.K_e)
    check("T3 sync refuses before foyer scan", "MISSING FOYER" in d.room.message)
    shot("t3_04_sync_refused")
    d.tap(K.K_ESCAPE)
    d.visit("score", read=False)
    shot("t3_05_scorekeeper_slip")
    d.tap(K.K_ESCAPE)
    d.visit("camera", read=False)
    shot("t3_06_camera_note")
    d.tap(K.K_ESCAPE)
    d.use("foyer")
    d.watch_film("t3_07_foyer_recording")
    d.read()
    check("T3 foyer scan recorded", "foyer_seen" in d.room.progress)
    d.visit("sync", read=False)
    d.tap(K.K_e)
    shot("t3_08_sync_panel_unaligned")
    d.tap(K.K_RIGHT)
    d.tap(K.K_RIGHT)
    d.tap(K.K_UP, after=2)
    d.tap(K.K_UP, after=2)
    d.tap(K.K_UP, after=2)
    shot("t3_09_sync_panel_aligned")
    d.tap(K.K_e)
    d.watch_film("t3_10_service_recording")
    d.frames(5)
    check("T3 service film ends in the verdict panel", d.room.panel == "verdict")
    shot("t3_11_verdict_panel")
    d.tap(K.K_e)
    check("T3 verdict with defaults is refused (Miao's account missing)", "COMPARE" in d.room.message)
    shot("t3_12_verdict_missing_miao")
    d.tap(K.K_ESCAPE)
    d.visit("miao")
    shot("t3_13_miao_memory")
    d.visit("sync", read=False)           # the film plays again (aligned); reach the verdict again
    d.watch_film("t3_14_service_recording_replay")
    d.tap(K.K_DOWN)
    d.tap(K.K_RIGHT)
    d.tap(K.K_UP)
    shot("t3_15_verdict_correct")
    d.tap(K.K_e)
    d.read()
    check("T3 incident deduced", "deduced" in d.room.progress)
    shot("t3_16_service_door_open")
    d.use("service_door")
    d.frames(30)
    check("T3 service walk entered", d.room.room == "service")
    shot("t3_17_service_room")
    d.visit("mug", read=False)
    d.tap(K.K_ESCAPE)
    d.visit("spares", read=False)
    d.tap(K.K_ESCAPE)
    d.visit("relay", read=False)
    shot("t3_18_relay_before_clues")
    d.tap(K.K_ESCAPE)
    d.visit("wiring", read=False)
    shot("t3_19_wiring_diagram")
    d.tap(K.K_ESCAPE)
    d.visit("motor", read=False)
    shot("t3_20_motor_tag")
    d.tap(K.K_ESCAPE)
    d.visit("lever", read=False)
    check("T3 lever refuses before circuit", "ISOLATED SAFETY" in d.room.message)
    d.tap(K.K_ESCAPE)
    d.visit("relay", read=False)
    shot("t3_21_route_default")
    d.tap(K.K_e)
    shot("t3_22_route_house_power_fails")
    d.tap(K.K_UP)
    d.tap(K.K_e)
    shot("t3_23_route_core_holds")
    d.tap(K.K_RIGHT)
    d.tap(K.K_UP)
    d.tap(K.K_e)
    shot("t3_24_route_motor_tightens")
    d.tap(K.K_RIGHT)
    d.tap(K.K_UP)
    d.tap(K.K_e)
    check("T3 circuit isolated", "isolated" in d.room.progress)
    shot("t3_25_circuit_isolated")
    d.tap(K.K_ESCAPE)
    d.visit("slot", read=False)
    check("T3 slot refuses before release", "RELEASED FROM THE SERVICE WALK" in d.room.message)
    d.tap(K.K_ESCAPE)
    d.visit("lever", read=False)
    shot("t3_26_manual_release_panel")
    d.tap(K.K_e)
    d.frames(10)
    check("T3 shutter released", "released" in d.room.progress)
    d.visit("slot", read=False)
    shot("t3_27_guardian_slot")
    d.tap(K.K_e)
    d.read()
    check("T3 guardian installed", "guarded" in d.room.progress)
    shot("t3_28_guardian_installed")
    # walk out of the gate and back in: first only far enough to prove nothing completes by standing at the slot
    av = d.room.avatar
    d.frames(1, [key_down(K.K_LEFT)])
    n = 0
    while av.x > 200 and n < 400:
        d.frames(1)
        n += 1
    d.frames(1, [key_up(K.K_LEFT)])
    d.frames(1, [key_down(K.K_DOWN)])
    n = 0
    while av.y < 274 and n < 600:
        d.frames(1)
        n += 1
    d.frames(1, [key_up(K.K_DOWN)])
    check("T3 player is outside the gate", d.room.outside)
    shot("t3_29_outside_the_gate")
    d.frames(1, [key_down(K.K_UP)])
    n = 0
    while not d.room.verified and n < 600:
        d.frames(1)
        n += 1
    d.frames(1, [key_up(K.K_UP)])
    check("T3 re-entry verified", d.room.verified)
    d.seconds(1)
    shot("t3_30_reentry_dialogue")
    d.read()
    shot("t3_31_player_choice")
    d.tap(K.K_e)                           # CONTINUE FOREVER
    d.read()
    check("T3 'continue forever' does not finish the trial", not manager().trial_done("trial_03"))
    shot("t3_32_continue_forever_reply")
    d.tap(K.K_DOWN)
    d.tap(K.K_e)                           # ALLOW AN ENDING
    d.seconds(1)
    shot("t3_33_consent_dialogue")
    d.read()
    shot("t3_34_consent_panel")
    d.tap(K.K_e)                           # ACCEPT PROTOCOL: the Last Row opens (the trial is not complete yet)
    d.seconds(1)
    d.read()
    check("T3 consent opens the Last Row without completing the trial",
          "consented" in d.room.progress and not manager().trial_done("trial_03"))

    def walk(key, done, limit=900):
        d.frames(1, [key_down(key)])
        n = 0
        while not done() and n < limit:
            d.frames(1)
            n += 1
        d.frames(1, [key_up(key)])
        return done()

    walk(K.K_DOWN, lambda: d.room.room == "corridor")
    d.frames(10)
    shot("t3_35a_last_row_corridor")
    check("T3 farewell reached at the end of the Last Row", walk(K.K_DOWN, lambda: d.room.panel == "farewell"))
    d.read()
    shot("t3_35b_farewell_panel")
    d.tap(K.K_e)                           # leave the light on: the trial completes here
    d.seconds(1.5)
    shot("t3_35_trial3_complete_lines")
    d.tap(K.K_e)                           # E during the black skips to the card
    d.seconds(0.5)
    shot("t3_36_trial3_complete_card")
    return d


def main():
    ok = V.main()
    say("")
    say("=== ENDGAME CONTINUATION (real keys; Dungeon Maze Grey Pixel is DIRECT SETUP) ===")
    pid = next(iter(os.listdir(V.SAVES))) if False else None
    V.game = Game(profiles=ProfileManager(V.SAVES), debug=True)
    frames(30)
    tap(K.K_RETURN, after=60)
    sel = scene()
    pid = sel.infos[0].profile_id
    sel.selected = 0
    tap(K.K_RETURN, after=60)
    V.wait_for(lambda: V.game.hub is not None, 10, "hub")
    V.settle(20)
    m = manager()
    check("E0 continuation profile has Chapter 02 item and Trial 01", m.has_secret_item(Q.SECRET_ITEM_CLAW) and m.trial_done("trial_01"))
    have_k, have_t = Q.lifetime_earnings(profile())
    say(f"  lifetime earned so far: {have_k} tokens / {have_t} tickets; wallet {profile().tokens}/{profile().tickets}")

    # ------------------------------------------------------------ Trial 02
    need_k, need_t = Q.trial_earnings("trial_02")
    while Q.lifetime_earnings(profile())[1] < need_t or Q.lifetime_earnings(profile())[0] < need_k:
        say("  topping up lifetime earnings with a real Cat Maze round")
        V.need_tokens(2)
        V.one_round("puzzle_drop", CatMazeScene, K.K_RETURN, V.maze_bot, limit_s=400, careless=True)
        V.settle(10)
    term = open_terminal(1)
    shot("e1_terminal_trial02_available")
    check("T2 available by lifetime earnings", term.status().code == "available")
    tap(K.K_e, after=60)
    V.wait_for(lambda: isinstance(scene(), TournamentHallScene), 10, "tournament hall")
    d = HallDriver(V.game, shot=shot)
    d.frames(30)
    d.talk_through()
    shot("e2_trial02_hall_opening")
    d.read_documents()
    d.register()
    shot("e3_trial02_registered")
    d.win_round(real=True)
    shot("e4_trial02_round1_won")
    d.fix_bracket()
    shot("e5_trial02_bracket_fixed")
    d.win_round(real=True)
    d.get_stage_key()
    shot("e6_trial02_key_taken")
    d.insert_key()
    d.win_round(real=True)
    shot("e7_trial02_final_won")
    d.watch_ending()
    shot("e8_trial02_complete_card")
    check("T2 completed by real play", manager().trial_done("trial_02") and manager().has_memory_fragment("trial_02"))
    d.tap(K.K_e, after=20)
    d.frames(60)
    V.wait_for(lambda: isinstance(scene(), LegacyTerminalScene), 10, "terminal after trial 02")
    seconds(2)
    shot("e9_terminal_after_trial02")
    check("Chapter 03 opened by Trial 02 + Secret Item 02", manager().chapter_unlocked(3) and manager().active.id == "ch3_secret_item")
    V.back_to_room()
    V.settle(20)

    # ------------------------------------------------------------ Chapter 03: Secret Item 03 (direct setup)
    V.tap(K.K_q, after=20)
    shot("e10_quest_log_chapter3")
    V.tap(K.K_ESCAPE, after=20)
    from puzzle_maze.lobby_scene import PuzzleMazeScene
    maze = V.use("arcade_floor", machine="puzzle_maze", until=lambda s: isinstance(s, PuzzleMazeScene), wait=15)
    seconds(3)
    shot("e11_dungeon_maze_cabinet_entered")
    say("  DIRECT SETUP: maze.session.grey_pixel = True (the Dungeon Maze campaign is not bot-playable)")
    maze.maze.session.grey_pixel = True
    maze.maze.session.lore.add("kevin_photo")
    seconds(1)
    check("S3 Grey Pixel recorded through the real event bus", manager().has_secret_item(Q.SECRET_ITEM_DUNGEON))
    check("S3 Kevin's developer room recorded as a quiet easter-egg flag only",
          manager().egg_found("kevin_developer_room") and not manager().trial_done("trial_03"))
    V.leave_game() if False else None
    for _ in range(4):
        if V.room() is not None:
            break
        tap(K.K_ESCAPE, after=30)
        tap(K.K_ESCAPE, after=30)
        if isinstance(scene(), PuzzleMazeScene):
            tap(K.K_DOWN, after=5)
            tap(K.K_DOWN, after=5)
            tap(K.K_RETURN, after=30)
    maze_scene_left = V.wait_for(lambda: V.room() is not None and not V.game.scenes.transitioning, 20, "room")
    V.settle(10)

    # ------------------------------------------------------------ Trial 03 entry gating
    need_k, need_t = Q.trial_earnings("trial_03")
    have_k, have_t = Q.lifetime_earnings(profile())
    say(f"  lifetime earned: {have_k} tokens / {have_t} tickets; Trial 03 needs {need_k} / {need_t}")
    term = open_terminal(2)
    shot("e12_terminal_trial03_before_earnings")
    expected = "available" if have_k >= need_k and have_t >= need_t else "locked"
    check(f"T3 gate follows lifetime earnings ({expected})", term.status().code == expected)
    V.back_to_room()
    V.settle(10)
    while Q.lifetime_earnings(profile())[1] < need_t or Q.lifetime_earnings(profile())[0] < need_k:
        say("  topping up lifetime earnings with a real Cat Maze round")
        V.need_tokens(2)
        V.one_round("puzzle_drop", CatMazeScene, K.K_RETURN, V.maze_bot, limit_s=400, careless=True)
        V.settle(10)
    # spend the wallet empty: access must survive spending
    wallet = (profile().tokens, profile().tickets)
    profile().spend_tokens(profile().tokens, "TEST SPEND")
    profile().spend_tickets(profile().tickets)
    say(f"  wallet before spending {wallet}, after ({profile().tokens}, {profile().tickets})")
    term = open_terminal(2)
    shot("e13_terminal_trial03_available_wallet_empty")
    check("T3 stays available with an empty wallet", term.status().code == "available")
    before = (profile().tokens, profile().tickets)
    tap(K.K_e, after=60)
    V.wait_for(lambda: isinstance(scene(), FinalChallengeScene), 10, "Trial 03")
    t3 = Trial3Driver(V.game, shot=shot)
    t3.frames(20)
    play_trial3(t3, None)
    check("T3 completed through real input", manager().trial_done("trial_03"))
    check("T3 Memory Fragment 03 unsealed", manager().has_memory_fragment("trial_03"))
    check("T3 wallet untouched by the trial", (profile().tokens, profile().tickets) == before)
    check("T3 finale unlocked: 3 items + 3 trials", manager().finale_unlocked and manager().secret_items == 3 and manager().secret_trials == 3)
    say("  quest state after Trial 03:", manager().active.id if manager().active else None, "fragments", manager().memory_fragments)
    t3.tap(K.K_e, after=30)
    t3.frames(60)
    V.wait_for(lambda: isinstance(scene(), LegacyTerminalScene), 10, "terminal after trial 03")
    seconds(2)
    shot("e14_terminal_final_state")
    tap(K.K_UP, after=5)
    tap(K.K_UP, after=5)
    shot("e15_terminal_trial01_complete_state")
    tap(K.K_DOWN, after=5)
    shot("e16_terminal_trial02_complete_state")
    tap(K.K_DOWN, after=5)
    shot("e17_terminal_trial03_complete_state")
    # replay: complete trial is entered again, nothing more is earned
    stats_before = json.loads(json.dumps(manager().state))
    tap(K.K_e, after=60)
    V.wait_for(lambda: isinstance(scene(), FinalChallengeScene), 10, "Trial 03 replay")
    check("T3 replay starts from the beginning", not scene().progress and not scene().clues)
    shot("e18_trial03_replay_start")
    for _ in range(6):
        if scene().dialogue is None:
            break
        seconds(1.2)
        tap(K.K_e, after=10)
    tap(K.K_ESCAPE, after=10)
    shot("e18b_trial03_replay_leave_confirm")
    tap(K.K_RIGHT, after=5)
    tap(K.K_e, after=30)                      # RETURN in the confirm panel
    V.wait_for(lambda: isinstance(scene(), LegacyTerminalScene), 10, "terminal after replay")
    check("T3 replay changes no story state", manager().state == stats_before)
    # duplicates
    m = manager()
    fr = dict(m.state["flags"])
    for key in Q.SECRET_ITEMS:
        m.handle("secret_item_found", key.key)
    for t in ("trial_01", "trial_02", "trial_03"):
        m.handle("secret_trial_done", t)
    check("duplicate item/trial events change nothing", m.state["flags"] == fr and m.secret_items == 3 and m.secret_trials == 3
          and len(m.state["stats"]["secret_items"]) == 3 and len(m.state["stats"]["secret_trials"]) == 3)
    V.back_to_room()
    V.settle(10)

    # ------------------------------------------------------------ final UI states
    V.tap(K.K_q, after=20)
    shot("e19_quest_log_overview_final")
    V.tap(K.K_RIGHT, after=10)
    shot("e20_quest_log_page2")
    V.tap(K.K_RIGHT, after=10)
    shot("e21_quest_log_page3")
    V.tap(K.K_ESCAPE, after=20)
    shot("e22_hud_final_objective")
    V.tap(K.K_i, after=20)
    shot("e23_inventory")
    V.tap(K.K_ESCAPE, after=20)
    V.use("home", label="COLLECTION", until=lambda s: isinstance(s, CollectionScene))
    shot("e24_collection")
    V.back_to_room()
    V.settle(10)
    V.talk_to_miao()
    shot("e25_miao_final_chat")
    V.settle(10)
    before_p = json.loads(json.dumps(profile().to_dict()))
    reload_profile(profile().profile_id)
    m2 = manager()
    check("reload keeps all six items/trials and three fragments",
          m2.secret_items == 3 and m2.secret_trials == 3 and m2.memory_fragments == 3 and m2.finale_unlocked)
    check("reload keeps inventory", profile().to_dict()["inventory"] == before_p["inventory"])
    shot("e26_after_reload")
    V.game.quit()
    failed = [n for n, ok_ in V.CHECKS if not ok_]
    say(f"{len(V.CHECKS) - len(failed)}/{len(V.CHECKS)} checks passed (including verify_main_story's)")
    for n in failed:
        say("FAILED:", n)
    return ok and not failed


if __name__ == "__main__":
    ok = False
    try:
        ok = main()
    finally:
        keep = os.environ.get("KEEP_TMP")
        if not keep:
            shutil.rmtree(V.TMP, ignore_errors=True)
        say("temporary save folder", "kept" if keep else "removed")
    sys.exit(0 if ok else 1)
