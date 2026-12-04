"""Open The Final Lock with a disposable profile through the Legacy Terminal."""
import argparse

from game import Game
from legacy_terminal import LegacyTerminalScene
from local_session import LocalSession
from player_profile import PlayerProfile
from quests import SECRET_ITEM_CLAW, SECRET_ITEM_DUNGEON, SECRET_ITEM_RETRO_RACER, trial_earnings
from vending_ui import VendingScene


def build_preview(vending=False):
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
    if vending:
        game.scenes.push(VendingScene(game, game.session.primary), fade=False)
    else:
        terminal = LegacyTerminalScene(game, game.session.primary)
        terminal.index = 2
        terminal.time = terminal.boot_time
        game.scenes.push(terminal, fade=False)
    return game


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vending", action="store_true", help="start at VEND-O-MATIC and enter the hidden code")
    build_preview(parser.parse_args().vending).run()


if __name__ == "__main__":
    main()
