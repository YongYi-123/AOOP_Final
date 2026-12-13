"""Run the final-night investigation from VEND-O-MATIC to the street and back."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

import final_challenge_art as art
from final_challenge_scene import FinalChallengeScene
from game import Game
from legacy_terminal import LegacyTerminalScene
from play_trial03 import build_preview
from player_profile import PlayerProfile, ProfileStore


VENDING_CODE = (pygame.K_UP, pygame.K_UP, pygame.K_DOWN, pygame.K_DOWN, pygame.K_LEFT,
                pygame.K_RIGHT, pygame.K_LEFT, pygame.K_RIGHT, pygame.K_b, pygame.K_a)


class TrialDriver:
    """Shared Trial 03 gameplay assertions for both test suites."""

    def wait_for_scene(self, game, cls):
        for _ in range(360):
            if isinstance(game.scenes.current, cls) and not game.scenes.transitioning:
                return game.scenes.current
            game.step([], 1 / 60)
        self.fail(f"Did not reach {cls.__name__}")

    def solve_trial_from_vending(self, game):
        manager = game.hub.story.manager
        before = game.profile.tokens, game.profile.tickets
        def tap(key, count=1):
            for _ in range(count):
                game.step([pygame.event.Event(pygame.KEYDOWN, key=key, mod=0),
                           pygame.event.Event(pygame.KEYUP, key=key)], 1 / 60)

        def read_dialogue(room):
            for _ in range(20):
                if room.dialogue is None:
                    return
                tap(pygame.K_e)
            self.fail("Dialogue did not finish")

        def visit(room, name):
            spot = next(station for station in room.stations if station.key == name)
            room.avatar.x, room.avatar.y = spot.zone.center
            tap(pygame.K_e)

        def walk(key, condition):
            game.step([pygame.event.Event(pygame.KEYDOWN, key=key, mod=0)], 1 / 60)
            for _ in range(300):
                if condition():
                    break
                game.step([], 1 / 60)
            game.step([pygame.event.Event(pygame.KEYUP, key=key)], 1 / 60)
            self.assertTrue(condition())

        for key in VENDING_CODE:
            tap(key)
        self.wait_for_scene(game, LegacyTerminalScene)
        tap(pygame.K_e)
        tap(pygame.K_UP)
        tap(pygame.K_e)
        room = self.wait_for_scene(game, FinalChallengeScene)
        read_dialogue(room)
        self.assertEqual(room.room, "hall")
        self.assertNotIn("service_door", {station.key for station in room.stations})
        self.assertNotIn("relay", {station.key for station in room.stations})
        room.enter_service()
        self.assertEqual(room.room, "hall")
        visit(room, "snack")
        self.assertEqual(room.panel, ("optional", "snack"))
        self.assertFalse(room.clues)
        tap(pygame.K_ESCAPE)
        visit(room, "sync")
        tap(pygame.K_e)
        self.assertIn("MISSING FOYER RECORDING", room.message)
        tap(pygame.K_ESCAPE)
        for name in ("score", "camera"):
            visit(room, name)
            tap(pygame.K_ESCAPE)
        visit(room, "miao")
        read_dialogue(room)
        visit(room, "foyer")
        self.assertIs(room.film, False)
        early_frame = pygame.image.tobytes(game.canvas, "RGB")
        for _ in range(80):
            game.step([], 1 / 60)
        self.assertNotEqual(early_frame, pygame.image.tobytes(game.canvas, "RGB"))
        tap(pygame.K_SPACE)
        paused_at = room.elapsed
        for _ in range(30):
            game.step([], 1 / 60)
        self.assertEqual(room.elapsed, paused_at)
        tap(pygame.K_SPACE)
        game.step([], 1 / 60)
        self.assertGreater(room.elapsed, paused_at)
        tap(pygame.K_ESCAPE)
        read_dialogue(room)
        visit(room, "sync")
        tap(pygame.K_e)
        self.assertIn("BOTH CAMERAS", room.message)
        tap(pygame.K_RIGHT, 2)
        tap(pygame.K_UP, 3)
        tap(pygame.K_e)
        self.assertIs(room.film, True)
        for _ in range(round(art.FILM_DURATION * 60) + 5):
            game.step([], 1 / 60)
        self.assertIsNone(room.film)
        self.assertEqual(room.panel, "verdict")
        tap(pygame.K_e)
        self.assertIn("WHO ISSUED", room.message)
        tap(pygame.K_DOWN)
        tap(pygame.K_RIGHT)
        tap(pygame.K_UP)
        tap(pygame.K_e)
        read_dialogue(room)
        self.assertIn("deduced", room.progress)

        tap(pygame.K_ESCAPE)
        tap(pygame.K_RIGHT)
        tap(pygame.K_e)
        self.wait_for_scene(game, LegacyTerminalScene)
        tap(pygame.K_e)
        room = self.wait_for_scene(game, FinalChallengeScene)
        self.assertIn("deduced", room.progress)
        self.assertIn("service_door", {station.key for station in room.stations})
        room.avatar.x, room.avatar.y = 353, 142
        walk(pygame.K_UP, lambda: room.nearby is room.service_door)
        tap(pygame.K_e)
        self.assertEqual(room.room, "service")
        self.assertNotIn("sync", {station.key for station in room.stations})
        visit(room, "hall_door")
        self.assertEqual(room.room, "hall")
        visit(room, "service_door")
        for name in ("wiring", "motor"):
            visit(room, name)
            tap(pygame.K_ESCAPE)
        visit(room, "relay")
        tap(pygame.K_e)
        self.assertIn("HOUSE POWER", room.message)
        tap(pygame.K_UP)
        tap(pygame.K_e)
        self.assertIn("CORE STILL", room.message)
        tap(pygame.K_RIGHT)
        tap(pygame.K_UP)
        tap(pygame.K_e)
        self.assertIn("TIGHTER", room.message)
        tap(pygame.K_RIGHT)
        tap(pygame.K_UP)
        tap(pygame.K_e)
        self.assertIn("isolated", room.progress)
        tap(pygame.K_ESCAPE)
        visit(room, "lever")
        tap(pygame.K_e)
        room.avatar.x, room.avatar.y = 200, 228
        game.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN, mod=0)], 1 / 60)
        for _ in range(80):
            game.step([], 1 / 60)
        game.step([pygame.event.Event(pygame.KEYUP, key=pygame.K_DOWN)], 1 / 60)
        self.assertEqual(room.room, "service")
        self.assertLess(room.avatar.y, 272)
        visit(room, "slot")
        tap(pygame.K_e)
        read_dialogue(room)
        self.assertFalse(room.verified)
        room.avatar.x, room.avatar.y = 200, 236
        walk(pygame.K_DOWN, lambda: room.outside)
        self.assertEqual(room.room, "service")
        self.assertFalse(room.verified)
        walk(pygame.K_UP, lambda: room.verified)
        read_dialogue(room)
        tap(pygame.K_e)
        read_dialogue(room)
        self.assertFalse(manager.trial_done("trial_03"))
        tap(pygame.K_DOWN)
        tap(pygame.K_e)
        read_dialogue(room)
        tap(pygame.K_e)
        read_dialogue(room)
        self.assertIn("consented", room.progress)
        self.assertFalse(manager.trial_done("trial_03"))
        tap(pygame.K_ESCAPE)
        tap(pygame.K_RIGHT)
        tap(pygame.K_e)
        self.wait_for_scene(game, LegacyTerminalScene)
        tap(pygame.K_e)
        room = self.wait_for_scene(game, FinalChallengeScene)
        self.assertIn("consented", room.progress)
        visit(room, "service_door")
        room.avatar.x, room.avatar.y = 200, 236
        walk(pygame.K_DOWN, lambda: room.room == "corridor")
        self.assertEqual({station.key for station in room.stations}, {"last_row_photo"})
        walk(pygame.K_UP, lambda: room.room == "service")
        self.assertIn("consented", room.progress)
        walk(pygame.K_DOWN, lambda: room.room == "corridor")
        walk(pygame.K_DOWN, lambda: room.avatar.y >= 128)
        walk(pygame.K_LEFT, lambda: room.nearby is not None)
        self.assertEqual(room.nearby.key, "last_row_photo")
        tap(pygame.K_e)
        self.assertEqual(room.panel, ("optional", "last_row_photo"))
        self.assertNotIn("last_row_photo", room.clues)
        tap(pygame.K_ESCAPE)
        walk(pygame.K_RIGHT, lambda: room.avatar.x >= 200)
        walk(pygame.K_DOWN, lambda: room.panel == "farewell")
        read_dialogue(room)
        self.assertFalse(manager.trial_done("trial_03"))
        tap(pygame.K_e)
        self.assertTrue(manager.trial_done("trial_03"))
        self.assertTrue(manager.has_memory_fragment("trial_03"))
        self.assertTrue(manager.finale_unlocked)
        self.assertEqual((game.profile.tokens, game.profile.tickets), before)
        self.assertEqual(manager.trial_progress("trial_03"), {})
        self.assertEqual(PlayerProfile.from_dict(game.profile.to_dict()).story, game.profile.story)
        tap(pygame.K_e, 2)
        return self.wait_for_scene(game, LegacyTerminalScene)


class FinalLockTests(TrialDriver, unittest.TestCase):
    def test_vending_to_final_protocol(self):
        game = build_preview(vending=True)
        self.addCleanup(game.quit)
        self.solve_trial_from_vending(game)
        game.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e, mod=0),
                   pygame.event.Event(pygame.KEYUP, key=pygame.K_e)], 1 / 60)
        self.assertFalse(self.wait_for_scene(game, FinalChallengeScene).progress)

    def test_evidence_notes_return_to_the_puzzle_they_were_opened_from(self):
        game = build_preview()
        self.addCleanup(game.quit)
        game.scenes.current.select()
        for _ in range(60):
            game.step([], 1 / 60)
        room = game.scenes.current
        room.dialogue = None

        def tap(key):
            game.step([pygame.event.Event(pygame.KEYDOWN, key=key, mod=0),
                       pygame.event.Event(pygame.KEYUP, key=key)], 1 / 60)

        room.mark("foyer_seen")
        room.remember("camera")
        room.open("sync")
        tap(pygame.K_RIGHT)
        tap(pygame.K_UP)
        tap(pygame.K_TAB)
        self.assertEqual(room.panel, "notes")
        tap(pygame.K_ESCAPE)
        self.assertEqual(room.panel, "sync")
        self.assertEqual((room.tick, room.offset), (1, 1))
        tap(pygame.K_ESCAPE)
        self.assertIsNone(room.panel)
        room.open("notes")                  # notes opened from the world still close to the world
        tap(pygame.K_ESCAPE)
        self.assertIsNone(room.panel)

    def test_farewell_can_be_cancelled_and_reentered_without_skipping_dialogue(self):
        game = build_preview(last_row=True)
        self.addCleanup(game.quit)
        room = game.scenes.current
        room.avatar.x, room.avatar.y = 200, 247
        room.avatar.held[:] = [pygame.K_DOWN]
        for _ in range(10):
            room.update(1 / 60)
        dialogue = room.dialogue
        self.assertIsNotNone(dialogue)
        repeat = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e, mod=0, repeat=True)
        for _ in range(8):
            room.handle_event(repeat)
        self.assertIs(room.dialogue, dialogue)
        self.assertEqual(dialogue.index, 0)
        for _ in range(8):
            if room.dialogue is None:
                break
            room.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e, mod=0))
        self.assertEqual(room.panel, "farewell")
        room.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, mod=0))
        room.update(1 / 60)
        self.assertIsNone(room.panel)
        self.assertFalse(room.manager.trial_done("trial_03"))
        room.avatar.held[:] = [pygame.K_UP]
        for _ in range(12):
            room.update(1 / 60)
        self.assertLess(room.avatar.y, 251)
        room.avatar.held[:] = [pygame.K_DOWN]
        for _ in range(25):
            room.update(1 / 60)
        self.assertEqual(room.panel, "farewell")

    def test_version_two_guardian_checkpoint_reloads_before_corridor_unlock(self):
        fixture = build_preview()
        self.addCleanup(fixture.quit)
        manager = fixture.hub.story.manager
        manager.save_trial_progress("trial_03", {
            "version": 2,
            "checkpoints": ["foyer_seen", "aligned", "service_seen", "deduced", "isolated", "released", "guarded"],
            "evidence": ["miao", "wiring"],
        })
        with TemporaryDirectory() as folder:
            path = Path(folder) / "old-profile.json"
            self.assertTrue(ProfileStore(path).save(fixture.profile))
            game = Game(save_path=path)
            try:
                room = FinalChallengeScene(game, game.session.primary)
                game.scenes.push(room, fade=False)
                room.enter_service()
                self.assertIn("guarded", room.progress)
                self.assertIn("wiring", room.clues)
                room.avatar.x, room.avatar.y = 200, 275
                room.update(1 / 60)
                self.assertEqual(room.room, "service")
                self.assertTrue(room.outside)
                self.assertFalse(room.manager.trial_done("trial_03"))
            finally:
                game.quit()

    def test_corridor_cabinets_and_tables_block_the_player(self):
        game = build_preview(last_row=True)
        self.addCleanup(game.quit)
        room = game.scenes.current
        self.assertEqual(room.room, "corridor")
        fixtures = [rect for rect, _, _ in art.CORRIDOR_CABINETS]
        fixtures += [art.desk_bounds(art.CORRIDOR_TOOLS), art.desk_bounds(art.CORRIDOR_PHOTO)]
        for fixture in fixtures:
            with self.subTest(rect=fixture):
                left_side = fixture.centerx < 200
                edge = fixture.right if left_side else fixture.left
                clearance = room.avatar.FEET_W // 2 + 2
                room.avatar.x = edge + clearance if left_side else edge - clearance
                room.avatar.y = fixture.centery + room.avatar.FEET_H // 2
                room.avatar.held[:] = [pygame.K_LEFT if left_side else pygame.K_RIGHT]
                self.assertEqual(room.avatar.feet.collidelist(art.CORRIDOR_SOLIDS), -1)
                for _ in range(35):
                    room.update(1 / 60)
                    self.assertFalse(room.avatar.feet.colliderect(fixture))
                touch = room.avatar.feet.left if left_side else room.avatar.feet.right
                self.assertLessEqual(abs(touch - edge), 1)

    def test_walk_cannot_cross_furniture_from_either_side(self):
        game = build_preview()
        self.addCleanup(game.quit)
        game.scenes.current.select()
        for _ in range(60):
            game.step([], 1 / 60)
        room = game.scenes.current
        self.assertIsInstance(room, FinalChallengeScene)
        room.dialogue = None

        def check(rect, direction, key, start):
            room.avatar.x, room.avatar.y = start
            room.avatar.held[:] = [key]
            for _ in range(60):
                room.update(1 / 60)
                self.assertFalse(room.avatar.feet.colliderect(rect))
            if direction == "up":
                self.assertAlmostEqual(room.avatar.feet.top, rect.bottom)
            else:
                self.assertAlmostEqual(room.avatar.feet.bottom, rect.top)
            room.avatar.held.clear()

        for desk in (art.HALL_REVIEW, art.HALL_DESK):
            rect = art.desk_bounds(desk)
            check(rect, "up", pygame.K_UP, (rect.centerx, rect.bottom + 25))
            check(rect, "down", pygame.K_DOWN, (rect.centerx, rect.top - 10))
        room.mark("deduced")
        room.enter_service()
        for desk in (art.SERVICE_BENCH, art.SERVICE_RACK, art.SERVICE_CRATE):
            rect = art.desk_bounds(desk)
            check(rect, "up", pygame.K_UP, (rect.centerx, rect.bottom + 12))
