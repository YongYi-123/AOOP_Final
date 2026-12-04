"""Trial 03 from the VEND-O-MATIC to the completion card."""
import os
from pathlib import Path
import subprocess
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from final_challenge_scene import FinalChallengeScene
from legacy_terminal import LegacyTerminalScene
from play_trial03 import build_preview
from player_profile import PlayerProfile


class FinalChallengeTests(unittest.TestCase):
    def test_lobby_entrypoints_work_without_pythonpath(self):
        root = Path(__file__).resolve().parents[1]
        env = dict(os.environ)
        env.pop("PYTHONPATH", None)
        for entrypoint in ("main.py", "play_trial03.py"):
            with self.subTest(entrypoint=entrypoint):
                result = subprocess.run(
                    [sys.executable, str(Path("arcade_lobby") / entrypoint), "--help"],
                    cwd=root, env=env, capture_output=True, text=True, timeout=10,
                )
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_vending_entry_checkpoints_completion_and_replay(self):
        game = build_preview(vending=True)
        self.addCleanup(game.quit)
        profile = game.profile
        wallet = profile.tokens, profile.tickets
        manager = game.hub.story.manager

        def tap(key):
            game.step([pygame.event.Event(pygame.KEYDOWN, key=key, mod=0),
                       pygame.event.Event(pygame.KEYUP, key=key)], 1 / 60)

        def wait_for(cls):
            for _ in range(360):
                if isinstance(game.scenes.current, cls) and not game.scenes.transitioning:
                    return game.scenes.current
                game.step([], 1 / 60)
            self.fail(f"Did not reach {cls.__name__}")

        def visit(scene, x, y):
            scene.avatar.x, scene.avatar.y = x, y
            tap(pygame.K_e)

        for key in (pygame.K_UP, pygame.K_UP, pygame.K_DOWN, pygame.K_DOWN, pygame.K_LEFT,
                    pygame.K_RIGHT, pygame.K_LEFT, pygame.K_RIGHT, pygame.K_b, pygame.K_a):
            tap(key)
        terminal = wait_for(LegacyTerminalScene)
        tap(pygame.K_e)  # skip the boot text
        tap(pygame.K_UP)  # wrap from Trial 01 to Trial 03
        tap(pygame.K_e)
        room = wait_for(FinalChallengeScene)

        visit(room, 329, 145)
        self.assertEqual(room.panel, "notice")
        tap(pygame.K_ESCAPE)
        visit(room, 72, 145)
        tap(pygame.K_e)
        self.assertTrue(room.mapped)
        tap(pygame.K_ESCAPE)
        tap(pygame.K_ESCAPE)
        tap(pygame.K_LEFT)
        tap(pygame.K_e)
        wait_for(LegacyTerminalScene)
        self.assertFalse(manager.trial_done("trial_03"))
        tap(pygame.K_e)
        room = wait_for(FinalChallengeScene)
        self.assertTrue(room.mapped)

        visit(room, 329, 145)
        tap(pygame.K_e)
        tap(pygame.K_RIGHT)
        tap(pygame.K_e)
        self.assertTrue(room.powered)
        tap(pygame.K_ESCAPE)
        visit(room, 200, 117)
        tap(pygame.K_e)
        self.assertIn("REJECTED", room.message)
        self.assertFalse(manager.trial_done("trial_03"))
        tap(pygame.K_DOWN)  # beacon
        tap(pygame.K_RIGHT)
        tap(pygame.K_UP)  # arch
        tap(pygame.K_RIGHT)
        tap(pygame.K_UP)
        tap(pygame.K_UP)  # coil
        tap(pygame.K_e)
        self.assertFalse(manager.trial_done("trial_03"))
        tap(pygame.K_LEFT)
        tap(pygame.K_e)
        self.assertTrue(manager.trial_done("trial_03"))
        self.assertTrue(manager.has_memory_fragment("trial_03"))
        self.assertTrue(manager.finale_unlocked)
        self.assertEqual((profile.tokens, profile.tickets), wallet)
        self.assertEqual(manager.trial_progress("trial_03"), {})
        self.assertEqual(PlayerProfile.from_dict(profile.to_dict()).story, profile.story)
        tap(pygame.K_e)  # skip the completion animation
        tap(pygame.K_e)  # back to terminal
        wait_for(LegacyTerminalScene)
        tap(pygame.K_e)
        self.assertFalse(wait_for(FinalChallengeScene).mapped)
