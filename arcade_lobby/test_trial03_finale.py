"""Follow the production Trial 03 and finale routes in one disposable save."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

# The helpers set SDL dummy drivers before pygame starts.
from test_finale import clear_popups, finish_chapters, make_profile, play_through, pump, tap
from test_final_lock import TrialDriver, VENDING_CODE

import pygame

import quests as Q
from finale_scene import ChoiceScene, EndingScene, LostSignalScene, ReopeningScene
from finale_terminal import LostSignalTerminal
from game import Game
from legacy_terminal import LegacyTerminalScene
from player_profile import ProfileStore
from room_testing import goto_room
from vending_machine import VendingMachine
from vending_ui import VendingScene


class TrialToFinaleTests(TrialDriver, unittest.TestCase):
    def open_vending(self, game, arcade):
        vending = next(station for station in arcade.interactables if isinstance(station, VendingMachine))
        game.hub.player.x, game.hub.player.y = vending.zone.center
        pump(game, 2)
        tap(game, pygame.K_e)
        return self.wait_for_scene(game, VendingScene)

    def open_lost_signal(self, game, arcade):
        self.open_vending(game, arcade)
        for key in VENDING_CODE:
            tap(game, key, 0)
        terminal = self.wait_for_scene(game, LegacyTerminalScene)
        self.assertEqual(terminal.row_count, 4)
        if terminal.booting:
            tap(game, pygame.K_e)
        tap(game, pygame.K_UP)
        tap(game, pygame.K_e)
        return self.wait_for_scene(game, LostSignalTerminal)

    def test_trial_three_unlocks_finale_and_both_survive_reload(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "profile.json"
            profile = make_profile()
            tokens, tickets = Q.trial_earnings("trial_03")
            profile.add_tokens(tokens)
            profile.add_tickets(tickets)
            self.assertTrue(ProfileStore(path).save(profile))
            game = Game(save_path=path)
            self.addCleanup(game.quit)
            manager = game.hub.story.manager
            finish_chapters(manager, trials=(1, 2))
            clear_popups(game)
            arcade = goto_room(game, "arcade_floor")
            self.open_vending(game, arcade)
            self.assertFalse(manager.finale_unlocked)
            wallet = game.profile.tokens, game.profile.tickets
            terminal = self.solve_trial_from_vending(game)
            self.assertEqual(terminal.row_count, 4)
            self.assertTrue(manager.has_secret_item(Q.SECRET_ITEM_DUNGEON))
            self.assertTrue(manager.has_memory_fragment("trial_03"))
            self.assertEqual(manager.trial_progress("trial_03"), {})
            self.assertEqual(ProfileStore(path).load().story, game.profile.story)

            tap(game, pygame.K_ESCAPE, 25)
            self.assertIs(game.scenes.current, arcade)
            clear_popups(game)
            self.assertEqual(self.open_lost_signal(game, arcade).stage, 1)
            tap(game, pygame.K_e)
            self.wait_for_scene(game, LostSignalScene)
            play_through(game, ("LostSignalScene",))
            for _ in range(500):
                if manager.finale_stage == 4:
                    break
                if game.hub.story.dialogue is not None or getattr(game.scenes.current, "modal", None):
                    tap(game, pygame.K_e)
                else:
                    pump(game, 3)
            self.assertEqual(manager.finale_stage, 4)
            home = game.hub.room("home")
            self.assertTrue(home.finale_mochi.present)
            game.hub.player.x, game.hub.player.y = 200, 285
            pump(game, 5)
            tap(game, pygame.K_e, 30)
            self.assertIsInstance(game.scenes.current, ChoiceScene)
            tap(game, pygame.K_e, 10)
            self.assertIsInstance(game.scenes.current, ReopeningScene)
            play_through(game, ("ReopeningScene",))
            self.assertIsInstance(game.scenes.current, EndingScene)
            play_through(game, ("EndingScene",))
            pump(game, 60)
            self.assertIs(game.scenes.current, home)
            self.assertEqual((game.profile.tokens, game.profile.tickets), wallet)
            game.quit()

            reopened = Game(save_path=path)
            self.addCleanup(reopened.quit)
            story = reopened.hub.story.manager
            self.assertTrue(story.trial_done("trial_03"))
            self.assertTrue(story.has_memory_fragment("trial_03"))
            self.assertTrue(story.arcade_reopened)
            self.assertTrue(story.finale_flag(Q.FINALE_CREDITS_SEEN))
            self.assertTrue(reopened.hub.room("home").entrance.sign_open)
            self.assertIsNotNone(reopened.hub.room("home").cats.get("mochi"))
            for name, count in (("home", 4), ("arcade_floor", 6), ("prize_plaza", 6)):
                room = goto_room(reopened, name)
                self.assertEqual(len(room.crowd.things()), count)
            arcade = goto_room(reopened, "arcade_floor")
            clear_popups(reopened)
            self.assertEqual(self.open_lost_signal(reopened, arcade).stage, 5)
            before_replay = reopened.profile.to_dict()
            tap(reopened, pygame.K_e)
            self.wait_for_scene(reopened, LostSignalScene)
            play_through(reopened, ("LostSignalScene",))
            self.wait_for_scene(reopened, LostSignalTerminal)
            self.assertEqual(reopened.profile.to_dict(), before_replay)
            self.assertEqual((reopened.profile.tokens, reopened.profile.tickets), wallet)
