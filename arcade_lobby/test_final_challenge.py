"""Direct launch regression checks for the arcade and Trial 03 preview."""
import os
from pathlib import Path
import subprocess
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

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
