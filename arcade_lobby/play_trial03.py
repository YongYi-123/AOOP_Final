"""Open The Final Lock with a disposable profile through the Legacy Terminal."""
import argparse

from final_challenge_scene import CHECKPOINTS, PROGRESS_VERSION, TRIAL_ID, FinalChallengeScene
from game import Game
from legacy_terminal import LegacyTerminalScene
from local_session import LocalSession
from player_profile import PlayerProfile
from quests import SECRET_ITEM_CLAW, SECRET_ITEM_DUNGEON, SECRET_ITEM_RETRO_RACER, trial_earnings
from vending_ui import VendingScene


def build_preview(vending=False, last_row=False):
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
        if last_row:
            manager.save_trial_progress(TRIAL_ID, {
                "version": PROGRESS_VERSION, "checkpoints": list(CHECKPOINTS),
            })
            room = FinalChallengeScene(game, game.session.primary)
            game.scenes.push(room, fade=False)
            room.move_rooms("corridor", (200, 39), "down")
    return game


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    route = parser.add_mutually_exclusive_group()
    route.add_argument("--last-row", action="store_true", help="jump to the final walk in THE LAST ROW")
    route.add_argument("--vending", action="store_true", help="start at VEND-O-MATIC and enter the hidden code")
    args = parser.parse_args()
    build_preview(vending=args.vending, last_row=args.last_row).run()


if __name__ == "__main__":
    main()
