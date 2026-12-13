"""THE LOST SIGNAL: a headless run of the whole finale with REAL KEY EVENTS, on an isolated temporary profile, with screenshots.

    cd arcade_lobby && python3 verify_finale.py [output folder]       (default: ../review_screenshots/finale, which is git-ignored)

Honest labelling:
  * STATE-BASED SETUP: the six prerequisites (3 Secret Items, 3 Secret Trials, hence 3 Memory Fragments) are granted through the
    story's own events, because replaying three trials is not what this checks.
  * REAL INPUT from there on: the Legacy Terminal, RESTORE CORE, every dialogue line, skipping prompts, the HOME talk, walking to
    the entrance, OPEN THE DOORS, the title card and credits, a save, and a reload from disk are all driven by key events.
  * It is NOT manual playtesting: no human watched it, no real audio was heard (dummy audio driver), and the F5 key was never used.
Nothing touches arcade_lobby/saves or puzzle_maze/profiles: the profile lives in a temporary directory that is removed afterwards.
"""
import os
import shutil
import sys
import tempfile

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.getcwd())

import pygame  # noqa: E402

import quests as Q  # noqa: E402
from game import Game  # noqa: E402
from legacy_terminal import LegacyTerminalScene  # noqa: E402
from local_session import LocalSession  # noqa: E402
from profile_manager import ProfileManager  # noqa: E402

OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.getcwd()), "review_screenshots", "finale"))
os.makedirs(OUT, exist_ok=True)
DT = 1 / 30
results = []
shots = []


def check(name, ok):
    results.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name, flush=True)


class Run:
    def __init__(self, game):
        self.g = game

    def step(self, n=1):
        for _ in range(n):
            self.g.step([], DT)

    def key(self, k, after=1):
        self.g.step([pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)], DT)
        self.g.step([pygame.event.Event(pygame.KEYUP, key=k, mod=0)], DT)
        self.step(after)

    def hold(self, k, frames):
        self.g.step([pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)], DT)
        self.step(frames)
        self.g.step([pygame.event.Event(pygame.KEYUP, key=k, mod=0)], DT)

    def shot(self, name):
        path = os.path.join(OUT, name + ".png")
        pygame.image.save(self.g.canvas, path)
        shots.append(name)

    @property
    def now(self):
        return self.g.scenes.current

    def name(self):
        return type(self.now).__name__

    def settle(self):
        """Claim the daily bonus and let banners pass, as a player would."""
        for _ in range(60):
            self.step(20)
            room = self.now
            if getattr(room, "modal", None) is not None:
                self.key(pygame.K_e, 0)
            elif not self.g.hub.story.banner.busy and not self.g.hub.story.manager.notifications:
                break
        self.step(5)

    def talk(self, limit=6000, marks=None):
        """Press E through the dialogue of the current cinematic (or the story's) until it ends. marks: {n: shot name}."""
        n = 0
        while n < limit:
            sc = self.now
            d = getattr(sc, "dialogue", None) or self.g.hub.story.dialogue
            if getattr(sc, "finished", False) and d is None:
                break
            if marks and n in marks:
                self.shot(marks[n])
            if d is not None and d.done_typing and n % 12 == 0:
                self.key(pygame.K_e, 0)
            elif d is not None and not d.done_typing and n % 28 == 0:
                self.key(pygame.K_e, 0)
            else:
                self.step()
            n += 1
        return n


def main():
    root = tempfile.mkdtemp(prefix="finale_verify_")
    try:
        run(root)
    finally:
        shutil.rmtree(root, ignore_errors=True)
    failed = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed; {len(shots)} screenshots in {OUT}")
    sys.exit(1 if failed else 0)


def run(root):
    manager = ProfileManager(root)
    profile = manager.create_profile("Verifier")
    profile.set_story({"opening_done": True, "completed": ["grand_tour", "meet_the_locals", "arcade_explorer", "earn_some_rewards"],
                       "flags": {"vending_secret": True}})
    g = Game(profiles=manager)
    g.start_session(LocalSession(profile), from_menu=False)
    r = Run(g)
    r.step(30)
    m = g.hub.story.manager

    # ---- STATE-BASED SETUP (labelled): the six prerequisites, through the story's own events -------------------------------
    for ch in Q.CHAPTERS:
        m.handle("secret_item_found", ch.item)
        m.handle("secret_trial_done", ch.trial)
    r.settle()
    check("setup: the finale is unlocked and CORE waits (stage 1)", m.finale_stage == 1)
    wallet = (profile.tokens, profile.tickets)

    # ---- the terminal -----------------------------------------------------------------------------------------------------
    g.scenes.push(LegacyTerminalScene(g, g.session.primary), fade=False)
    r.step(180)
    term = r.now
    term.index = 3
    r.step(5)
    r.shot("01_terminal_option")
    check("terminal shows THE LOST SIGNAL as a fourth, ready row", term.row_count == 4 and term.finale_status()[0] == "READY")
    r.key(pygame.K_e, 40)
    check("RESTORE CORE interface opens", r.name() == "LostSignalTerminal")
    r.step(200)
    r.shot("02_restore_core_interface")
    r.key(pygame.K_e, 40)
    check("RESTORE CORE starts the restoration", r.name() == "LostSignalScene")

    # ---- the cinematic, with real E presses -------------------------------------------------------------------------------
    scene = r.now
    seen = {}
    t0 = {}
    stages = []
    n = 0
    while r.name() == "LostSignalScene" and n < 90000:
        sc = r.now
        sec = sc.section_name
        if m.finale_stage not in stages:
            stages.append(m.finale_stage)
        t0.setdefault(sec, sc.t)
        d = sc.dialogue
        want = {"connect": ("03_core_connection", 6.0), "fragment_01": ("04_fragment_01", 9.0), "fragment_02": ("05_fragment_02", 9.0),
                "fragment_03": ("06_fragment_03", 9.0), "understand": ("07_core_restored", 4.0),
                "recording": ("08_kevin_recording", 12.0), "miao": ("09_miao_flashbacks", 14.0),
                "farewell": ("10_miao_remembering", 6.0)}.get(sec)
        if want and want[0] not in seen and sc.t - t0[sec] >= want[1] and sc.fade_a < 0.15 and not sc.skip_prompt:
            seen[want[0]] = True
            r.shot(want[0])
            if sec == "miao":
                r.step(150)
                r.shot("09b_miao_flashbacks_later")
        if d is not None and d.done_typing and n % 14 == 0:
            r.key(pygame.K_e, 0)
        elif d is not None and not d.done_typing and n % 30 == 0:
            r.key(pygame.K_e, 0)
        else:
            r.step()
        n += 1
    check("every scene of the restoration was reached", len(seen) >= 8)
    check("milestones saved in order (1 -> 2 -> 3)", stages == [1, 2, 3])
    r.step(120)
    check("the restoration ends in HOME", r.name() == "HomeRoomScene" and g.scenes.current.room_id == "home")
    check("no Tokens or Tickets were paid by the finale", (profile.tokens, profile.tickets) == wallet)

    # ---- HOME -------------------------------------------------------------------------------------------------------------
    story = g.hub.story
    for i in range(2400):
        if story.dialogue is not None:
            break
        if i % 60 == 59 and getattr(r.now, "modal", None) is not None and not isinstance(r.now.modal, type(None)) \
                and "Daily" in type(r.now.modal).__name__:
            r.key(pygame.K_e, 0)                      # (claims the daily-bonus popup if one is up)
        else:
            r.step()
    check("Mochi and Miao start the HOME conversation by themselves", story.dialogue is not None)
    r.step(30)
    r.shot("11_mochi_home_talk")
    r.talk(limit=5000)
    r.step(30)
    check("OPEN THE DOORS is the objective (stage 4)", m.finale_stage == 4 and m.hud_text() == "OPEN THE DOORS")
    check("the arcade is not reopened by itself", not m.arcade_reopened)
    r.shot("12_open_the_doors_objective")

    # ---- the entrance, walked to with the movement keys ---------------------------------------------------------------------
    home = g.scenes.current
    r.hold(pygame.K_s, 45)
    r.step(20)
    r.shot("13_entrance_before_opening")
    check("the player reaches the door's prompt on their own", g.hub.player.nearby is home.entrance)
    r.key(pygame.K_e, 30)
    check("E asks whether to open the doors", r.name() == "ChoiceScene")
    r.key(pygame.K_ESCAPE, 20)
    check("NOT YET leaves everything as it was", r.name() == "HomeRoomScene" and not m.arcade_reopened)
    r.step(30)
    r.key(pygame.K_e, 30)
    r.key(pygame.K_e, 5)
    check("OPEN THE DOORS starts the grand reopening", r.name() == "ReopeningScene")

    # ---- the reopening ----------------------------------------------------------------------------------------------------
    n = 0
    taken = set()
    rt0 = 0.0
    while r.name() == "ReopeningScene" and n < 40000:
        sc = r.now
        rt0 = rt0 or sc.t
        marks = {"entrance_opening": (6.0, "14_entrance_opening"), "first_visitor": (14.0, "15_first_visitor")}
        for key, (when, name) in marks.items():
            if name not in taken and sc.t - rt0 >= when and sc.fade_a < 0.2:
                taken.add(name)
                r.shot(name)
        d = sc.dialogue
        if d is not None and d.done_typing and n % 14 == 0:
            r.key(pygame.K_e, 0)
        elif d is not None and not d.done_typing and n % 30 == 0:
            r.key(pygame.K_e, 0)
        else:
            r.step()
        n += 1
    check("the reopening completes the main quest", m.arcade_reopened and m.active is None)

    # ---- title card + credits -----------------------------------------------------------------------------------------------
    n = 0
    got_card = got_credits = False
    card_t = credits_t = 0.0
    while r.name() == "EndingScene" and n < 40000:
        sc = r.now
        if sc.section_name != "credits":
            card_t = card_t or sc.t
            if not got_card and sc.t - card_t >= 5.0:
                got_card = True
                r.shot("16_title_card")
        else:
            credits_t = credits_t or sc.t
            if not got_credits and sc.t - credits_t >= 16.0:
                got_credits = True
                r.shot("17_credits")
        r.step()
        n += 1
    r.step(90)
    check("credits end back in the reopened HOME, not the main menu", r.name() == "HomeRoomScene")
    check("title card and credits were shown", got_card and got_credits)
    r.shot("18_reopened_home")
    for rid, name in (("arcade_floor", "19_reopened_arcade_floor"), ("prize_plaza", "20_reopened_prize_plaza")):
        room = g.hub.room(rid)
        g.scenes.replace(room, fade=False)
        r.step(150)
        r.shot(name)
        check(f"{rid}: visitors are present after the reopening", len(room.crowd.things()) > 0)
    g.scenes.replace(g.hub.room("home"), fade=False)
    r.step(10)

    # ---- CORE afterwards --------------------------------------------------------------------------------------------------
    g.scenes.push(LegacyTerminalScene(g, g.session.primary), fade=False)
    r.step(150)
    r.now.index = 3
    r.step(3)
    r.key(pygame.K_e, 40)
    r.step(240)
    r.shot("21_restored_core_dialogue")

    # ---- a save, a reload from DISK, and the reopened arcade ----------------------------------------------------------------
    g.quit()
    manager2 = ProfileManager(root)
    again = manager2.load_profile(profile.profile_id)
    g2 = Game(profiles=manager2)
    g2.start_session(LocalSession(again), from_menu=False)
    r2 = Run(g2)
    r2.step(60)
    r2.settle()
    m2 = g2.hub.story.manager
    check("after a reload from disk the arcade is still reopened", m2.arcade_reopened and m2.finale_stage == 5)
    check("the reloaded HOME has its doors open and its visitors", g2.scenes.current.room_id == "home"
          and g2.scenes.current.entrance.open_amount == 1.0 and len(g2.scenes.current.crowd.things()) == 4)
    r2.shot("22_reopened_after_save_load")
    g2.quit()


if __name__ == "__main__":
    main()
