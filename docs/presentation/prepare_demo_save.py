"""Prepare a profile for the live demo. NEW HELPER FOR THE PRESENTATION: it does not change any game code.

    python docs/presentation/prepare_demo_save.py live                 # active quest = TRY 3 MACHINES, 50 Tokens, 60 Tickets (shows quests updating)
    python docs/presentation/prepare_demo_save.py finale               # all 3 Secret Items + 3 Trials owned (THE LOST SIGNAL ready)
    python docs/presentation/prepare_demo_save.py finale --saves /tmp/demo_saves   # dry run in a throw-away folder

It creates ONE new profile (default name DEMO-LIVE / DEMO-FINALE) through the real ProfileManager and the story's own events
(exactly what arcade_lobby/verify_finale.py does for its setup). It refuses to overwrite an existing profile of that name.
Close the game first: a running game holds the save folder (SaveLock).  Then:  cd arcade_lobby && python main.py
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LOBBY = os.path.join(ROOT, "arcade_lobby")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")      # no window opens while preparing
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, LOBBY)
os.chdir(LOBBY)

import quests as Q  # noqa: E402
from game import Game  # noqa: E402
from local_session import LocalSession  # noqa: E402
from profile_manager import ProfileManager  # noqa: E402

DEFAULT_NAMES = {"live": "DEMO-LIVE", "finale": "DEMO-FINALE"}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=sorted(DEFAULT_NAMES))
    parser.add_argument("--saves", default=os.path.join(LOBBY, "saves"), help="save folder (default: the real arcade_lobby/saves)")
    parser.add_argument("--name", help="profile name (default: DEMO-LIVE / DEMO-FINALE)")
    args = parser.parse_args()

    manager = ProfileManager(args.saves)
    name = args.name or DEFAULT_NAMES[args.stage]
    try:
        profile = manager.create_profile(name)
    except Exception as exc:                       # duplicate name, bad name, unwritable folder ...
        sys.exit(f"cannot create profile {name!r} in {args.saves}: {exc}")

    tutorial = ["grand_tour", "meet_the_locals", "arcade_explorer", "earn_some_rewards"]
    if args.stage == "live":
        # the tour is told and two tutorial quests are done, so the active quest is "TRY 3 MACHINES" (it reacts at once)
        profile.set_story({"opening_done": True, "completed": tutorial[:2], "flags": {n: True for n in Q.TOUR_EVENTS}})
        profile.add_tokens(40, "DEMO")
        profile.add_tickets(60)                    # enough to buy something at the Prize Counter live (a sure result)
    else:
        profile.set_story({"opening_done": True, "completed": tutorial, "flags": {n: True for n in Q.TOUR_EVENTS}})
        profile.add_tokens(30, "DEMO")

    game = Game(profiles=manager)
    game.start_session(LocalSession(profile), from_menu=False)
    for _ in range(30):
        game.step([], 1 / 30)
    story = game.hub.story.manager
    if args.stage == "finale":
        story.handle("vending_secret")
        for chapter in Q.CHAPTERS:
            story.handle("secret_item_found", chapter.item)
            story.handle("secret_trial_done", chapter.trial)
        for _ in range(60):
            game.step([], 1 / 30)
    manager.save_profile(profile)
    stage_info = f"finale_stage={story.finale_stage}" if args.stage == "finale" else f"active quest={story.active.id if story.active else None}"
    print(f"created profile {name!r} in {args.saves}  ({stage_info}, tokens={profile.tokens})")


if __name__ == "__main__":
    main()
