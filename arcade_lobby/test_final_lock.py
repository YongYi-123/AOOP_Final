"""Exercise evidence gates, checkpoint resume, and human consent through game input."""
import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from final_challenge_scene import FinalChallengeScene
from legacy_terminal import LegacyTerminalScene
from play_trial03 import build_preview
from player_profile import PlayerProfile


class FinalLockTests(unittest.TestCase):
    def test_vending_to_final_protocol(self):
        game = build_preview(vending=True)
        self.addCleanup(game.quit)
        manager = game.hub.story.manager
        before = game.profile.tokens, game.profile.tickets

        def tap(key, unicode=""):
            game.step([pygame.event.Event(pygame.KEYDOWN, key=key, mod=0, unicode=unicode),
                       pygame.event.Event(pygame.KEYUP, key=key)], 1 / 60)

        def wait_for(cls):
            for _ in range(360):
                if isinstance(game.scenes.current, cls) and not game.scenes.transitioning:
                    return game.scenes.current
                game.step([], 1 / 60)
            self.fail(f"Did not reach {cls.__name__}")

        def read_dialogue(room):
            for _ in range(20):
                if room.dialogue is None:
                    return
                tap(pygame.K_e)
            self.fail("Dialogue never finished")

        def visit(room, name):
            spot = next(station for station in room.stations if station.key == name)
            room.avatar.x, room.avatar.y = spot.zone.center
            tap(pygame.K_e)

        for key in (pygame.K_UP, pygame.K_UP, pygame.K_DOWN, pygame.K_DOWN, pygame.K_LEFT,
                    pygame.K_RIGHT, pygame.K_LEFT, pygame.K_RIGHT, pygame.K_b, pygame.K_a):
            tap(key)
        wait_for(LegacyTerminalScene)
        tap(pygame.K_e)
        tap(pygame.K_UP)
        tap(pygame.K_e)
        room = wait_for(FinalChallengeScene)
        read_dialogue(room)
        visit(room, "power")
        for key in (pygame.K_UP, pygame.K_RIGHT, pygame.K_DOWN, pygame.K_RIGHT, pygame.K_DOWN, pygame.K_e):
            tap(key)
        self.assertIn("MAINTENANCE CARD", room.response)
        self.assertFalse(room.powered)
        tap(pygame.K_ESCAPE)
        for name in ("wiring", "motor", "opening", "crowd"):
            visit(room, name)
            tap(pygame.K_ESCAPE)
        visit(room, "miao")
        read_dialogue(room)
        visit(room, "power")
        tap(pygame.K_e)
        read_dialogue(room)
        self.assertTrue(room.powered)
        tap(pygame.K_ESCAPE)

        visit(room, "memory")
        tap(pygame.K_e)
        tap(pygame.K_ESCAPE)
        tap(pygame.K_ESCAPE)
        tap(pygame.K_RIGHT)
        tap(pygame.K_e)
        wait_for(LegacyTerminalScene)
        self.assertFalse(manager.trial_done("trial_03"))
        tap(pygame.K_e)
        room = wait_for(FinalChallengeScene)
        self.assertTrue(room.powered)
        self.assertIn("seal", room.evidence)
        visit(room, "memory")
        tap(pygame.K_RETURN)
        self.assertIn("THREE DISTINCT", room.response)
        tap(pygame.K_e)  # Boot.
        tap(pygame.K_e)  # Already placed: duplicates do not enter the strip.
        self.assertEqual(len(room.timeline), 1)
        tap(pygame.K_LEFT)
        tap(pygame.K_e)  # Put Lockdown second and Anomaly third.
        tap(pygame.K_LEFT)
        tap(pygame.K_LEFT)
        tap(pygame.K_e)
        tap(pygame.K_RETURN)
        self.assertIn("TIMELINE REJECTED", room.response)
        tap(pygame.K_BACKSPACE)
        tap(pygame.K_BACKSPACE)
        tap(pygame.K_e)  # Anomaly.
        tap(pygame.K_RIGHT)
        tap(pygame.K_RIGHT)
        tap(pygame.K_e)  # Lockdown.
        tap(pygame.K_RETURN)
        self.assertTrue(room.recovered)
        read_dialogue(room)
        tap(pygame.K_e)  # The projector can replay a recovered memory.
        self.assertIsNotNone(room.dialogue)
        read_dialogue(room)
        tap(pygame.K_ESCAPE)

        visit(room, "security")
        tap(pygame.K_e)
        tap(pygame.K_ESCAPE)
        visit(room, "security")
        tap(pygame.K_RETURN)
        self.assertIn("SIGN-OFF REJECTED", room.response)
        for char in "goodbye":
            tap(ord(char), char)
        tap(pygame.K_RETURN)
        read_dialogue(room)
        tap(pygame.K_e)  # Continue forever loops back and preserves the checkpoints.
        read_dialogue(room)
        self.assertFalse(manager.trial_done("trial_03"))
        self.assertTrue(room.authorized)
        tap(pygame.K_DOWN)
        tap(pygame.K_e)
        read_dialogue(room)
        self.assertFalse(manager.trial_done("trial_03"))
        tap(pygame.K_e)
        self.assertTrue(manager.trial_done("trial_03"))
        self.assertTrue(manager.has_memory_fragment("trial_03"))
        self.assertTrue(manager.finale_unlocked)
        self.assertEqual((game.profile.tokens, game.profile.tickets), before)
        self.assertEqual(manager.trial_progress("trial_03"), {})
        self.assertEqual(PlayerProfile.from_dict(game.profile.to_dict()).story, game.profile.story)
        tap(pygame.K_e)
        tap(pygame.K_e)
        wait_for(LegacyTerminalScene)
        tap(pygame.K_e)
        self.assertFalse(wait_for(FinalChallengeScene).evidence)
