"""Test Trial 03 through the Legacy Terminal with a disposable profile."""
import argparse

from game import Game
from legacy_terminal import LegacyTerminalScene
from local_session import LocalSession
from player_profile import PlayerProfile
from quests import SECRET_ITEM_CLAW, SECRET_ITEM_DUNGEON, SECRET_ITEM_RETRO_RACER, trial_earnings


def build_preview():
    profile = PlayerProfile(profile_id="trial03-test", display_name="TESTER")
    profile.set_story({
        "opening_done": True,
        "completed": ["grand_tour", "meet_the_locals", "arcade_explorer", "earn_some_rewards"],
        "flags": {"vending_secret": True},
    })
    game = Game(session=LocalSession(profile))
    manager = game.hub.story.manager
    for item, trial in ((SECRET_ITEM_RETRO_RACER, "trial_01"), (SECRET_ITEM_CLAW, "trial_02")):
        manager.handle("secret_item_found", item)
        manager.handle("secret_trial_done", trial)
    manager.handle("secret_item_found", SECRET_ITEM_DUNGEON)
    tokens, tickets = trial_earnings("trial_03")
    profile.add_tokens(tokens)
    profile.add_tickets(tickets)
    terminal = LegacyTerminalScene(game, game.session.primary)
    terminal.index = 2
    terminal.time = terminal.boot_time
    game.scenes.push(terminal, fade=False)
    return game


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    build_preview().run()


if __name__ == "__main__":
    main()
