"""Run Retro Racer as a module or directly from its script."""
if not __package__:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from retro_racer.game import Game


if __name__ == "__main__":
    Game().run()
