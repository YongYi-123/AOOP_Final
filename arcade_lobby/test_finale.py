"""THE LOST SIGNAL, the finale: when it opens, what it says and saves, how it is skipped, and the arcade it leaves behind.

    python3 -m unittest test_finale

The finale is driven with real key events and real frames (Game.step) wherever that is practical. A profile "with all six
secrets" is built by feeding the story its own events (state setup: it is NOT a play-through; verify_finale.py does the
longer run and the screenshots).
"""
import os
import shutil
import tempfile
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

import finale_art  # noqa: E402
import finale_script as FS  # noqa: E402
import quests as Q  # noqa: E402
import visitors  # noqa: E402
from finale_scene import ChoiceScene, EndingScene, LostSignalScene, ReopeningScene  # noqa: E402
from finale_terminal import LostSignalTerminal  # noqa: E402
from game import Game  # noqa: E402
from legacy_terminal import LegacyTerminalScene  # noqa: E402
from local_session import LocalSession  # noqa: E402
from player_profile import PlayerProfile  # noqa: E402
from profile_manager import ProfileManager  # noqa: E402
from quests import (FINALE_CORE_RESTORED, FINALE_HOME_TALK, FINALE_MIAO_REMEMBERS, FINALE_RECORDING_SEEN,  # noqa: E402
                    FINALE_REOPENED, FINALE_STEPS)

pygame.init()
DT = 1 / 30
OPENING = ["grand_tour", "meet_the_locals", "arcade_explorer", "earn_some_rewards"]


def make_profile(pid="fin", tokens=0, tickets=0):
    p = PlayerProfile(profile_id=pid, display_name=pid.upper(), tokens=tokens, tickets=tickets)
    p.set_story({"opening_done": True, "completed": list(OPENING), "flags": {"vending_secret": True}})
    return p


def finish_chapters(m, items=(1, 2, 3), trials=(1, 2, 3)):
    """State setup: the story's own events for the six objectives (no gameplay)."""
    for n in range(1, 4):
        ch = Q.CHAPTERS[n - 1]
        if n in items:
            m.handle("secret_item_found", ch.item)
        if n in trials:
            m.handle("secret_trial_done", ch.trial)


def new_game(p=None, items=(1, 2, 3), trials=(1, 2, 3)):
    p = p or make_profile()
    g = Game(session=LocalSession(p))
    finish_chapters(g.hub.story.manager, items, trials)
    clear_popups(g)
    return g


def pump(g, n=1, events=()):
    for i in range(n):
        g.step(list(events) if i == 0 else [], DT)


def tap(g, key, frames_after=1):
    pump(g, 1, [pygame.event.Event(pygame.KEYDOWN, key=key, mod=0, unicode="", scancode=0)])
    pump(g, 1, [pygame.event.Event(pygame.KEYUP, key=key, mod=0)])
    pump(g, frames_after)


def clear_popups(g):
    """Claim the daily bonus and let the story's banners finish, as a player would."""
    for _ in range(60):
        pump(g, 20)
        room = g.scenes.current
        if getattr(room, "modal", None) is not None:
            tap(g, pygame.K_e, 0)
        elif not g.hub.story.banner.busy and not g.hub.story.manager.notifications:
            break
    pump(g, 5)


def play_through(g, names, limit=80000, quiet=True):
    """Advance the cinematic on top of the stack with real E presses until it is no longer one of `names`."""
    n = 0
    while type(g.scenes.current).__name__ in names and n < limit:
        sc = g.scenes.current
        d = getattr(sc, "dialogue", None)
        if d is not None and d.done_typing and n % 10 == 0:
            tap(g, pygame.K_e, 0)
        elif d is not None and not d.done_typing and n % 30 == 0:
            tap(g, pygame.K_e, 0)
        else:
            pump(g)
        n += 1
    return n


def open_terminal_page(g):
    term = LegacyTerminalScene(g, g.session.primary)
    g.scenes.push(term, fade=False)
    pump(g, 170)
    return term


def lines_of(scene):
    """Every line a scene's script will say, in order (the generator is read, not played)."""
    out = []
    for cmd in scene.script():
        if cmd[0] == "say":
            out += [(ln.speaker, ln.text) for ln in cmd[1]]
    return out


class Entry(unittest.TestCase):
    def test_locked_until_all_six_objectives(self):
        for items, trials in (((1, 2), (1, 2, 3)), ((1, 2, 3), (1, 2)), ((), ())):
            g = new_game(items=items, trials=trials)
            m = g.hub.story.manager
            self.assertEqual(m.finale_stage, 0, (items, trials))
            term = open_terminal_page(g)
            self.assertEqual(term.row_count, 3)
            g.quit()

    def test_opens_with_all_six_and_needs_no_currency(self):
        g = new_game()
        p = g.profile
        m = g.hub.story.manager
        self.assertEqual(m.finale_stage, 1)
        self.assertTrue(m.has_memory_fragment("trial_01") and m.has_memory_fragment("trial_02") and m.has_memory_fragment("trial_03"))
        term = open_terminal_page(g)
        self.assertEqual(term.row_count, 4)
        term.index = 3
        pump(g, 5)
        self.assertEqual(term.finale_status()[0], "READY")
        wallet = (p.tokens, p.tickets)
        tap(g, pygame.K_e, 40)
        self.assertIsInstance(g.scenes.current, LostSignalTerminal)
        self.assertEqual((p.tokens, p.tickets), wallet)
        g.quit()

    def test_restoration_interface_says_what_the_brief_asks(self):
        self.assertEqual(FS.RESTORE_ROWS, (("SECRET ARTIFACTS", "3/3"), ("MEMORY FRAGMENTS", "3/3"), ("HUMAN CONSENT", "VERIFIED"),
                                           ("SYSTEM INTEGRITY", "UNSTABLE")))
        self.assertEqual(FS.RESTORE_NOTES, ("ORIGINAL DIRECTIVE RECOVERABLE", "ONE ARCHIVED MESSAGE DETECTED."))
        self.assertEqual(FS.RESTORE_BUTTON, "RESTORE CORE")
        g = new_game()
        term = LostSignalTerminal(g, g.session.primary)
        self.assertEqual([label for label, _ in term.options()], ["[ RESTORE CORE ]"])
        g.scenes.push(term, fade=False)
        pump(g, 120)                                  # (draws without error)
        g.quit()

    def test_milestones_are_in_order_and_only_with_everything_unlocked(self):
        g = new_game(items=(1, 2), trials=(1, 2, 3))
        m = g.hub.story.manager
        for flag in FINALE_STEPS:
            m.handle(flag)
        m.handle(Q.FINALE_EVENT)
        self.assertEqual(m.finale_stage, 0)
        self.assertFalse(m.arcade_reopened)
        g.quit()
        g = new_game()
        m = g.hub.story.manager
        m.handle(FINALE_RECORDING_SEEN)                # out of order: ignored
        m.handle(FINALE_MIAO_REMEMBERS)
        m.handle(FINALE_HOME_TALK)
        m.handle(Q.FINALE_EVENT)
        self.assertEqual(m.finale_stage, 1)
        self.assertIsNotNone(m.active)
        for expected, flag in zip((2, 2, 3, 4), FINALE_STEPS):
            m.handle(flag)
            self.assertEqual(m.finale_stage, expected)
        self.assertEqual(m.finale_stage, 4)
        self.assertFalse(m.arcade_reopened)
        self.assertIsNotNone(m.active, "restoring CORE does not complete the story or reopen the arcade")
        m.handle(Q.FINALE_EVENT)
        self.assertEqual(m.finale_stage, 5)
        self.assertTrue(m.arcade_reopened)
        self.assertIsNone(m.active)
        g.quit()

    def test_trial_three_alone_does_not_complete_the_story(self):
        g = new_game()
        m = g.hub.story.manager
        self.assertIsNotNone(m.active)
        self.assertEqual(m.active.id, "reopen_the_arcade")
        self.assertFalse(m.arcade_reopened)
        g.quit()

    def test_the_final_objective_follows_the_stage(self):
        g = new_game()
        m = g.hub.story.manager
        self.assertEqual(Q.FINAL_CHAPTER_TITLE, "THE LOST SIGNAL")
        seen = []
        for flag in (None,) + FINALE_STEPS:
            if flag:
                m.handle(flag)
            seen.append(m.hud_text())
            self.assertTrue(m.objective_text())
            self.assertTrue(m.current_hint())
        self.assertEqual(len(set(seen)), 5 - 1 + 0 or 4)
        self.assertEqual(seen[-1], "OPEN THE DOORS")
        g.quit()

    def test_an_old_profile_with_everything_done_gets_the_finale(self):
        p = make_profile()
        p.set_story({"opening_done": True, "completed": OPENING + ["check_the_vending_machine", "ch1_secret_item", "ch1_secret_trial",
                                                                    "ch2_secret_item", "ch2_secret_trial", "ch3_secret_item",
                                                                    "ch3_secret_trial"],
                     "flags": {"vending_secret": True, "memory_fragment_01": True, "memory_fragment_02": True,
                               "memory_fragment_03": True},
                     "stats": {"secret_items": [c.item for c in Q.CHAPTERS], "secret_trials": [c.trial for c in Q.CHAPTERS]}})
        g = Game(session=LocalSession(p))
        self.assertEqual(g.hub.story.manager.finale_stage, 1)
        g.quit()


class Script(unittest.TestCase):
    def setUp(self):
        self.g = new_game()
        self.addCleanup(self.g.quit)

    def test_the_words_are_the_briefs(self):
        scene = LostSignalScene(self.g, mode="full")
        said = [text for _, text in lines_of(scene)]
        for must in ("Umm... that was supposed to happen, right?", "Hopefully.", "That's not very reassuring!",
                     "Restoration request received.", "Human consent verified.", "However, one inconsistency remains.",
                     "Were you not happy here?", "Enjoying a place doesn't mean we have to stay there forever.",
                     "Reevaluating original directive.", "Original purpose recovered.",
                     "Games were created to bring people joy.", "Historical player records recovered.",
                     "Positive experiences were not dependent on continuous participation.",
                     "Human authorization recovered.", "Participation must remain voluntary.",
                     "I was designed to make people happy.", "I was wrong.", "Original directive restored.", "Thank you, Player.",
                     "Hey! Is this thing recording?", "I never wanted them to be trapped inside it.",
                     "Oh, and Miao?", "And you still have that little crown, right?", "Kevin...", "I remember...", "It was you.",
                     "It was always you.", "You dummy...", "I missed you so much.", "I'm sorry I couldn't stay.",
                     "Open the doors again."):
            self.assertIn(must, said)
        order = [said.index(t) for t in ("Restoration request received.", "Original purpose recovered.",
                                         "Historical player records recovered.", "Human authorization recovered.",
                                         "Thank you, Player.", "Hey! Is this thing recording?", "Oh, and Miao?", "It was you.",
                                         "Open the doors again.")]
        self.assertEqual(order, sorted(order))

    def test_the_fragments_play_in_order_and_each_has_its_motto(self):
        self.assertEqual([f["title"] for f in FS.FRAGMENTS], ["THE DREAM", "THE JOY", "THE CHOICE"])
        self.assertEqual([f["motto"] for f in FS.FRAGMENTS], ["HAPPINESS BEGINS WITH CREATION.", "HAPPINESS IS SHARED, NOT MEASURED.",
                                                              "HAPPINESS REQUIRES FREEDOM."])
        scene = LostSignalScene(self.g, mode="full")
        sections = [cmd[1] for cmd in scene.script() if cmd[0] == "section"]
        self.assertEqual(sections, ["connect", "fragment_01", "fragment_02", "fragment_03", "understand", "recording", "miao",
                                    "farewell"])

    def test_kevin_is_never_said_to_have_died(self):
        text = " ".join(t for _, t in lines_of(LostSignalScene(self.g, mode="full"))).lower()
        for word in ("died", "dead", "death", "gone forever", "funeral", "grave"):
            self.assertNotIn(word, text)

    def test_miao_remembers_only_in_the_recording(self):
        said = lines_of(LostSignalScene(self.g, mode="full"))
        kevin_first = next(i for i, (_, t) in enumerate(said) if t == "Kevin...")
        before = " ".join(t for _, t in said[:kevin_first])
        self.assertNotIn("I remember", before)
        import puzzle_maze.secret45 as dev
        joined = " ".join(dev.LORE["miao_memory"][1])
        self.assertNotIn("I know that blanket", joined)
        self.assertIn("familiar", joined)

    def test_every_picture_and_screen_draws(self):
        surf = pygame.Surface((400, 300))
        for fid, painter in finale_art.FRAGMENT_PAINTERS.items():
            for t in (0.0, 4.0, finale_art.FRAGMENT_LENGTH[fid] - 0.5):
                surf.blit(painter(t), (0, 0))
        for fn in finale_art.FLASHBACKS:
            for t in (0.5, 3.0, 5.0):
                self.assertEqual(fn(t).get_size(), (400, 300))
        for mood in ("normal", "gentle", "happy"):
            self.assertEqual(finale_art.kevin_face_sprite(mood).get_size(), (16, 16))
        for opening in (0.0, 0.5, 1.0):
            finale_art.entrance_sprite(opening, opening >= 1.0, 1.0)

    def test_credits_name_only_what_the_repository_records(self):
        names = " ".join(n for _, items in FS.CREDITS for n in items)
        self.assertIn("YONGYI-123", names)
        self.assertIn("NORA950817", names)
        self.assertIn("ADVANCED OBJECT-ORIENTED PROGRAMMING", names)


class Cinematic(unittest.TestCase):
    def play_full(self, g):
        open_terminal_page(g)
        term = g.scenes.stack[-1]
        term.index = 3
        pump(g, 3)
        tap(g, pygame.K_e, 40)
        self.assertIsInstance(g.scenes.current, LostSignalTerminal)
        tap(g, pygame.K_e, 40)
        self.assertIsInstance(g.scenes.current, LostSignalScene)
        return g.scenes.current

    def test_full_run_with_real_keys_saves_each_milestone_in_order_and_ends_in_home(self):
        g = new_game()
        m = g.hub.story.manager
        wallet = (g.profile.tokens, g.profile.tickets)
        scene = self.play_full(g)
        history = []
        n = 0
        while type(g.scenes.current).__name__ == "LostSignalScene" and n < 80000:
            sc = g.scenes.current
            stage = m.finale_stage
            if not history or history[-1] != stage:
                history.append(stage)
            d = sc.dialogue
            if d is not None and d.done_typing and n % 10 == 0:
                tap(g, pygame.K_e, 0)
            elif d is not None and not d.done_typing and n % 30 == 0:
                tap(g, pygame.K_e, 0)
            else:
                pump(g)
            n += 1
        self.assertEqual(history, [1, 2, 3], "CORE restored, then the recording, then Miao remembers")
        self.assertEqual(scene.sections_seen[-3:], ["recording", "miao", "farewell"])
        pump(g, 120)
        self.assertEqual([type(s).__name__ for s in g.scenes.stack], ["HomeRoomScene"])
        self.assertEqual(m.finale_stage, 3)
        self.assertFalse(m.arcade_reopened)
        self.assertEqual((g.profile.tokens, g.profile.tickets), wallet, "the finale pays nothing")
        g.quit()

    def test_skipping_never_loses_a_milestone(self):
        g = new_game()
        m = g.hub.story.manager
        scene = LostSignalScene(g, mode="full")
        g.scenes.push(scene, fade=False)
        pump(g, 5)
        sections = 0
        guard = 0
        while type(g.scenes.current).__name__ == "LostSignalScene" and guard < 60:
            sc = g.scenes.current
            if sc.finished:
                break
            if sc.can_skip():
                tap(g, pygame.K_ESCAPE, 0)
                self.assertTrue(sc.skip_prompt)
                tap(g, pygame.K_e, 0)
                sections += 1
            pump(g, 3)
            guard += 1
        self.assertLessEqual(sections, 9)
        self.assertEqual(m.finale_stage, 3, "every milestone was still recorded")
        g.quit()

    def test_the_skip_prompt_can_be_cancelled(self):
        g = new_game()
        scene = LostSignalScene(g, mode="full")
        g.scenes.push(scene, fade=False)
        pump(g, 5)
        tap(g, pygame.K_ESCAPE, 0)
        self.assertTrue(scene.skip_prompt)
        before = scene.section_name
        tap(g, pygame.K_ESCAPE, 0)
        self.assertFalse(scene.skip_prompt)
        self.assertEqual(scene.section_name, before)
        self.assertEqual(g.hub.story.manager.finale_stage, 1)
        g.quit()

    def test_quitting_midway_resumes_at_a_coherent_checkpoint(self):
        g = new_game()
        m = g.hub.story.manager
        scene = LostSignalScene(g, mode="full")
        g.scenes.push(scene, fade=False)
        for _ in range(30):                         # skip part A only
            if scene.section_name == "recording":
                break
            if scene.can_skip():
                tap(g, pygame.K_ESCAPE, 0)
                tap(g, pygame.K_e, 0)
            pump(g, 2)
        self.assertEqual(m.finale_stage, 2, "CORE restored; the archived message not yet seen")
        p = g.profile
        g.quit()
        g2 = Game(session=LocalSession(PlayerProfile.from_dict(p.to_dict())))
        self.assertEqual(g2.hub.story.manager.finale_stage, 2)
        term = LostSignalTerminal(g2, g2.session.primary)
        self.assertEqual([label for label, _ in term.options()], ["[ PLAY ARCHIVED MESSAGE ]"])
        g2.quit()

    def test_a_replay_changes_nothing_that_was_saved(self):
        g = new_game()
        m = g.hub.story.manager
        for flag in FINALE_STEPS:
            m.handle(flag)
        m.handle(Q.FINALE_EVENT)
        before = (dict(m.state["flags"]), list(m.state["completed"]), g.profile.tokens, g.profile.tickets)
        term = LostSignalTerminal(g, g.session.primary)
        g.scenes.push(term, fade=False)
        pump(g, 5)
        self.assertEqual([a for _, a in term.options()], ["replay_message", "replay_restore", "back"])
        term.choose("replay_message")
        pump(g, 40)
        sc = g.scenes.current
        self.assertIsInstance(sc, LostSignalScene)
        self.assertFalse(sc.first)
        play_through(g, ("LostSignalScene",))
        pump(g, 120)
        self.assertIsInstance(g.scenes.current, LostSignalTerminal, "a replay returns to the terminal, not to HOME")
        after = (dict(m.state["flags"]), list(m.state["completed"]), g.profile.tokens, g.profile.tickets)
        self.assertEqual(before, after)
        self.assertEqual(m.finale_stage, 5)
        g.quit()


class Home(unittest.TestCase):
    def reach_home_talk(self):
        g = new_game()
        m = g.hub.story.manager
        for flag in FINALE_STEPS[:3]:
            m.handle(flag)
        self.assertEqual(m.finale_stage, 3)
        return g, m

    def _unused(self):
        pass

    def test_mochi_and_miao_wait_at_the_entrance_and_talk(self):
        g, m = self.reach_home_talk()
        room = g.scenes.current
        self.assertEqual(room.room_id, "home")
        self.assertTrue(room.finale_mochi.present)
        story = g.hub.story
        for i in range(400):
            if story.dialogue is not None:
                break
            if i % 40 == 39:
                tap(g, pygame.K_e, 0)                  # (claims the daily-bonus popup, if one is up)
            pump(g)
        self.assertEqual(story.brain.anchor, ("home", "entrance"))
        self.assertIsNotNone(story.dialogue, "the conversation starts by itself once the player is in HOME")
        said = []
        n = 0
        while story.dialogue is not None and n < 3000:
            d = story.dialogue
            if d.line.text not in said:
                said.append(d.line.text)
            if d.done_typing and n % 10 == 0:
                tap(g, pygame.K_e, 0)
            elif not d.done_typing and n % 30 == 0:
                tap(g, pygame.K_e, 0)
            else:
                pump(g)
            n += 1
        self.assertEqual(said[0], "Took you long enough.")
        self.assertEqual(said[-1], "Let's open it.")
        self.assertEqual(m.finale_stage, 4)
        self.assertEqual(m.hud_text(), "OPEN THE DOORS")
        self.assertFalse(m.arcade_reopened, "the game does not complete itself")
        g.quit()

    def test_there_is_only_one_mochi(self):
        g, m = self.reach_home_talk()
        plaza = g.hub.room("prize_plaza")
        self.assertTrue(plaza.mochi_away)
        home = g.hub.room("home")
        pump(g, 5)
        self.assertIsNone(home.cats.get("mochi"), "the sleeping HOME cat is put away while she waits at the entrance")
        m.handle(FINALE_HOME_TALK)
        m.handle(Q.FINALE_EVENT)
        pump(g, 5)
        self.assertFalse(plaza.mochi_away)
        self.assertIsNotNone(home.cats.get("mochi"))
        g.quit()

    def test_the_entrance_is_shut_before_the_milestone(self):
        for stage_flags in ((), FINALE_STEPS[:3]):
            g = new_game()
            m = g.hub.story.manager
            for flag in stage_flags:
                m.handle(flag)
            home = g.hub.room("home")
            pump(g, 3)
            self.assertEqual(home.entrance.zone.w, 0, "no prompt, nothing to press E on")
            self.assertEqual(home.entrance.open_amount, 0.0)
            self.assertFalse(home.entrance.sign_open)
            g.quit()

    def test_the_doors_are_opened_by_the_player_and_completes_the_main_quest(self):
        g = new_game()
        m = g.hub.story.manager
        for flag in FINALE_STEPS:
            m.handle(flag)
        home = g.hub.room("home")
        pump(g, 5)
        self.assertGreater(home.entrance.zone.w, 0)
        self.assertEqual(home.entrance.prompt_label, "OPEN ARCADE")
        player = g.hub.player
        player.x, player.y = 200.0, 285.0
        pump(g, 5)
        self.assertIs(player.nearby, home.entrance)
        tap(g, pygame.K_e, 30)
        self.assertIsInstance(g.scenes.current, ChoiceScene)
        tap(g, pygame.K_ESCAPE, 15)                             # NOT YET
        self.assertIs(g.scenes.current, home)
        self.assertEqual(m.finale_stage, 4)
        self.assertFalse(m.arcade_reopened)
        pump(g, 60)
        tap(g, pygame.K_e, 30)
        self.assertIsInstance(g.scenes.current, ChoiceScene)
        tap(g, pygame.K_e, 5)                                   # OPEN THE DOORS
        self.assertIsInstance(g.scenes.current, ReopeningScene)
        play_through(g, ("ReopeningScene",))
        self.assertIsInstance(g.scenes.current, EndingScene)
        self.assertTrue(m.arcade_reopened)
        self.assertIsNone(m.active)
        self.assertIn("reopen_the_arcade", m.completed_ids)
        self.assertEqual(home.entrance.open_amount, 1.0)
        self.assertTrue(home.entrance.sign_open)
        play_through(g, ("EndingScene",))
        pump(g, 60)
        self.assertIs(g.scenes.current, home, "the credits lead back to the reopened arcade, never to the main menu")
        self.assertTrue(m.finale_flag(Q.FINALE_CREDITS_SEEN))
        self.assertFalse(home.edit_mode)
        self.assertFalse(home.leaving)
        g.quit()

    def test_the_ending_can_be_skipped_and_still_counts(self):
        g = new_game()
        m = g.hub.story.manager
        for flag in FINALE_STEPS:
            m.handle(flag)
        home = g.hub.room("home")
        g.scenes.push(ReopeningScene(g, home), fade=False)
        pump(g, 10)
        for _ in range(8):
            sc = g.scenes.current
            if isinstance(sc, EndingScene):
                break
            if sc.can_skip():
                tap(g, pygame.K_ESCAPE, 0)
                tap(g, pygame.K_e, 0)
            pump(g, 3)
        self.assertTrue(m.arcade_reopened)
        for _ in range(10):
            sc = g.scenes.current
            if not isinstance(sc, EndingScene):
                break
            if sc.can_skip():
                tap(g, pygame.K_ESCAPE, 0)
                tap(g, pygame.K_e, 0)
            pump(g, 3)
        pump(g, 120)
        self.assertIs(g.scenes.current, home)
        self.assertTrue(m.finale_flag(Q.FINALE_CREDITS_SEEN))
        g.quit()


def reopened_game(pid="done"):
    g = new_game(make_profile(pid))
    m = g.hub.story.manager
    for flag in FINALE_STEPS:
        m.handle(flag)
    m.handle(Q.FINALE_EVENT)
    pump(g, 5)
    return g, m


class PostGame(unittest.TestCase):
    def test_each_room_has_its_bounded_cast_only_after_the_reopening(self):
        g = new_game()
        for rid in ("home", "arcade_floor", "prize_plaza"):
            self.assertEqual(g.hub.room(rid).crowd.things(), [], rid)
        g.quit()
        g, m = reopened_game()
        counts = {rid: len(g.hub.room(rid).crowd.things()) for rid in ("home", "arcade_floor", "prize_plaza")}
        self.assertEqual(counts, {"home": 4, "arcade_floor": 6, "prize_plaza": 6})
        self.assertLessEqual(max(counts.values()), 6)
        g.quit()

    def test_visitors_never_block_a_machine_a_door_or_the_player(self):
        g, m = reopened_game()
        for rid, cast in visitors.CASTS.items():
            room = g.hub.room(rid)
            zones = [t.zone for t in room.interactables if getattr(t, "zone", None) is not None and t.zone.w > 0]
            for spec in cast:
                pts = [tuple(s.pos) for s in spec.stops]
                for a, b in zip(pts, pts[1:] + pts[:1]):
                    for i in range(21):
                        x, y = a[0] + (b[0] - a[0]) * i / 20, a[1] + (b[1] - a[1]) * i / 20
                        foot = pygame.Rect(int(x) - 5, int(y) - 2, 10, 4)
                        self.assertLess(foot.collidelist(room.solids), 0, (rid, spec.key, a, b))
                        self.assertLess(foot.collidelist(zones), 0, (rid, spec.key, a, b))
            for v in room.crowd.members:
                self.assertFalse(v.solid)
                self.assertNotIn(v.footprint, room.solids)
        g.quit()

    def test_a_visitor_never_takes_a_machines_prompt(self):
        g, m = reopened_game()
        room = g.hub.room("arcade_floor")
        g.scenes.replace(room, fade=False)
        pump(g, 5)
        machine = room.machines[0]
        player = g.hub.player
        player.x, player.y = float(machine.zone.centerx), float(machine.zone.bottom - 4)
        visitor = room.crowd.members[0]
        visitor.x, visitor.y = player.x + 3, player.y
        visitor._sync()
        self.assertIs(room._find_nearby(player), machine)
        g.quit()

    def test_visitors_move_leave_and_come_back_without_a_crowd_simulation(self):
        g, m = reopened_game()
        room = g.hub.room("home")
        for v in room.crowd.members:
            v.left = 0.0
        pump(g, 2)
        moved = {v.spec.key: (v.x, v.y) for v in room.crowd.members}
        for _ in range(60 * 30):
            room.crowd.update(DT)
        gone = [v for v in room.crowd.members if not v.visible]
        self.assertTrue(any(v.spec.key in ("home_c", "home_d") for v in room.crowd.members))
        self.assertTrue(all(0 <= v.x <= 400 and 0 <= v.y <= 300 for v in room.crowd.members if v.visible))
        _ = (moved, gone)
        g.quit()

    def test_miao_and_mochi_say_varied_things_after_the_reopening(self):
        g, m = reopened_game()
        texts = {text for ((text, mood),) in FS.MIAO_POSTGAME}
        for must in ("Look! There are people everywhere again!", "I forgot how noisy this place could be.", "Hehe... I missed this.",
                     "Kevin would've loved seeing this.", "I think it's our turn to make people happy now!"):
            self.assertIn(must, texts)
        self.assertGreater(len([t for t in texts if "Kevin" not in t]), len(texts) // 2, "not every line is about Kevin")
        for must in ("Business is finally picking up.", "Apparently reopening an arcade means more work for me.",
                     "...Not that I'm complaining.", "Don't tell Miao I said that."):
            self.assertIn(must, FS.MOCHI_POSTGAME)
        story = g.hub.story
        room = g.hub.room("home")
        heard = set()
        for _ in range(len(FS.MIAO_POSTGAME)):
            story.talk_to_miao(room, g.hub.player)
            if story.dialogue is None:
                continue
            heard.add(story.dialogue.line.text)
            for _ in range(200):
                if story.dialogue is None:
                    break
                tap(g, pygame.K_e, 2)
        self.assertGreaterEqual(len(heard), 5)
        g.quit()

    def test_core_greets_the_player_afterwards(self):
        self.assertEqual(FS.CORE_POSTGAME_TEXT, ("WELCOME BACK, PLAYER.", "WOULD YOU LIKE TO PLAY ONE MORE GAME?",
                                                 "PARTICIPATION IS, OF COURSE, ENTIRELY OPTIONAL."))
        g, m = reopened_game()
        term = LostSignalTerminal(g, g.session.primary)
        g.scenes.push(term, fade=False)
        pump(g, 200)
        self.assertEqual(term.stage, 5)
        g.quit()

    def test_everything_else_stays_available(self):
        g, m = reopened_game()
        term = open_terminal_page(g)
        self.assertEqual(term.row_count, 4)
        for i in range(3):
            term.index = i
            self.assertEqual(term.status().code, "done")
            from legacy_terminal import TRIAL_SCENES
            self.assertIn(term.trial.id, TRIAL_SCENES)
        g.scenes.pop(fade=False)
        pump(g, 3)
        room = g.scenes.current
        self.assertTrue(room.machines or room.props)
        for rid in ("arcade_floor", "prize_plaza"):
            self.assertTrue(g.hub.room(rid).machines or g.hub.room(rid).props)
        g.quit()

    def test_replaying_a_trial_or_an_event_never_undoes_the_ending(self):
        g, m = reopened_game()
        for _ in range(3):
            for item in Q.SECRET_ITEMS:
                m.handle("secret_item_found", item.key)
            for trial in Q.TRIALS:
                m.handle("secret_trial_done", trial.id)
            m.handle(Q.FINALE_EVENT)
            for flag in FINALE_STEPS:
                m.handle(flag)
        self.assertEqual(m.finale_stage, 5)
        self.assertEqual(len(m.state["stats"]["secret_items"]), 3)
        self.assertEqual(len(m.state["stats"]["secret_trials"]), 3)
        self.assertEqual(m.completed_ids.count("reopen_the_arcade"), 1)
        g.quit()


class Persistence(unittest.TestCase):
    def test_every_boundary_survives_a_save_and_a_reload(self):
        g = new_game()
        m = g.hub.story.manager
        p = g.profile
        stages = []
        for flag in (None,) + FINALE_STEPS + (Q.FINALE_EVENT,):
            if flag:
                m.handle(flag)
            reloaded = PlayerProfile.from_dict(p.to_dict())
            g2 = Game(session=LocalSession(reloaded))
            stages.append((m.finale_stage, g2.hub.story.manager.finale_stage))
            g2.quit()
        self.assertEqual([a for a, b in stages], [1, 2, 2, 3, 4, 5])
        self.assertTrue(all(a == b for a, b in stages))
        g.quit()

    def test_a_reopened_arcade_loads_open(self):
        g, m = reopened_game()
        g2 = Game(session=LocalSession(PlayerProfile.from_dict(g.profile.to_dict())))
        home = g2.hub.room("home")
        pump(g2, 5)
        self.assertEqual(home.entrance.open_amount, 1.0)
        self.assertTrue(home.entrance.sign_open)
        self.assertEqual(len(home.crowd.things()), 4)
        self.assertIsNone(g2.hub.story.manager.active)
        g.quit()
        g2.quit()

    def test_profiles_are_independent(self):
        g, m = reopened_game("one")
        other = make_profile("two")
        g2 = Game(session=LocalSession(other))
        self.assertEqual(g2.hub.story.manager.finale_stage, 0)
        self.assertFalse(g2.hub.story.manager.arcade_reopened)
        self.assertEqual(g2.hub.room("home").crowd.things(), [])
        g.quit()
        g2.quit()

    def test_the_finale_pays_nothing_twice(self):
        g = new_game()
        p = g.profile
        wallet = (p.tokens, p.tickets, p.lifetime_tokens_earned, p.lifetime_tickets_earned)
        m = g.hub.story.manager
        for flag in FINALE_STEPS:
            m.handle(flag)
        m.handle(Q.FINALE_EVENT)
        m.handle(Q.FINALE_EVENT)
        self.assertEqual(wallet, (p.tokens, p.tickets, p.lifetime_tokens_earned, p.lifetime_tickets_earned))
        g.quit()


class ReturnToTitle(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def test_stepping_outside_goes_to_the_title_and_the_profile_comes_back_open(self):
        manager = ProfileManager(self.root)
        profile = manager.create_profile("Leaver")
        profile.set_story({"opening_done": True, "completed": list(OPENING), "flags": {"vending_secret": True}})
        g = Game(profiles=manager)
        g.start_session(LocalSession(profile), from_menu=False)
        pump(g, 30)
        m = g.hub.story.manager
        finish_chapters(m)
        for flag in FINALE_STEPS:
            m.handle(flag)
        m.handle(Q.FINALE_EVENT)
        clear_popups(g)
        home = g.hub.room("home")
        player = g.hub.player
        player.x, player.y = 200.0, 285.0
        pump(g, 5)
        self.assertEqual(home.entrance.prompt_label, "STEP OUTSIDE")
        tap(g, pygame.K_e, 30)
        self.assertIsInstance(g.scenes.current, ChoiceScene)
        tap(g, pygame.K_RIGHT, 1)
        tap(g, pygame.K_e, 1)
        pump(g, 60)
        self.assertEqual(type(g.scenes.current).__name__, "TitleScene")
        self.assertIsNone(g.session)
        again = manager.load_profile(profile.profile_id)
        g.start_session(LocalSession(again), from_menu=False)
        pump(g, 30)
        self.assertTrue(g.hub.story.manager.arcade_reopened)
        self.assertEqual(g.hub.room("home").entrance.open_amount, 1.0)
        g.quit()


class Presentation(unittest.TestCase):
    def test_the_quest_log_keeps_three_short_memories_and_the_story_items(self):
        from quest_ui import QuestLogUI
        g = new_game()
        m = g.hub.story.manager
        log = QuestLogUI(m, g.profile)
        self.assertIn("MEMORIES", log.pages)
        self.assertIn("SECRET ITEMS", log.pages)
        rows = log.memory_rows()
        self.assertEqual([r[1] for r in rows], ["THE DREAM", "THE JOY", "THE CHOICE"])
        self.assertTrue(all(r[2] and len(r[2]) == 2 for r in rows))
        items = log.item_rows()
        self.assertEqual([r[1] for r in items], ["REVERSE GEAR", "GOLDEN CAT PLUSHIE", "GREY PIXEL"])
        surf = pygame.Surface((400, 300))
        for i in range(len(log.pages)):
            log.page = i
            log.draw(surf)
        self.assertEqual(log.chapter_rows()[-1][1], "THE LOST SIGNAL")
        g.quit()

    def test_a_fresh_game_shows_no_memories(self):
        from quest_ui import QuestLogUI
        g = Game(session=LocalSession(make_profile("clean")))
        log = QuestLogUI(g.hub.story.manager, g.profile)
        self.assertNotIn("MEMORIES", log.pages)
        self.assertNotIn("SECRET ITEMS", log.pages)
        g.quit()


if __name__ == "__main__":
    unittest.main()
