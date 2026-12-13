"""STATE-BASED (not gameplay) checks of the chapter / trial / earnings / duplicate rules. Throw-away in-memory profiles only,
events injected directly through QuestManager.handle. Run from arcade_lobby/ :  python3 verify_progression.py"""
import os
import sys
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.getcwd())

import quests as Q
from game import Game
from legacy_terminal import LegacyTerminalScene, TRIAL_SCENES
from local_session import LocalSession
from player_profile import PlayerProfile

results = []


def check(name, ok):
    results.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name, flush=True)


def fresh(**kw):
    p = PlayerProfile(profile_id="prog", display_name="T", **kw)
    p.set_story({"opening_done": True,
                 "completed": ["grand_tour", "meet_the_locals", "arcade_explorer", "earn_some_rewards"],
                 "flags": {"vending_secret": True}})
    g = Game(session=LocalSession(p))
    return g, p, g.hub.story.manager


def status(m, p, tid):
    return Q.trial_status(m, p, Q.TRIALS_BY_ID[tid])


g, p, m = fresh()
# --- sequential structure
check("Ch01 open after the vending secret, Ch02/Ch03 closed", m.chapter_unlocked(1) and not m.chapter_unlocked(2) and not m.chapter_unlocked(3))
check("Trial 01 locked until Reverse Gear (item)", status(m, p, "trial_01").lock == Q.LOCK_ITEM)
check("Trial 02 locked by chapter before Ch01 done", status(m, p, "trial_02").lock == Q.LOCK_CHAPTER)
check("Trial 03 locked by chapter", status(m, p, "trial_03").lock == Q.LOCK_CHAPTER)
# Items 02/03 cannot be recorded early
m.handle("secret_item_found", Q.SECRET_ITEM_CLAW)
m.handle("secret_item_found", Q.SECRET_ITEM_DUNGEON)
check("Secret Items 02/03 are NOT recorded while their chapter is closed", m.secret_items == 0)
m.handle("secret_trial_done", "trial_02")
m.handle("secret_trial_done", "trial_03")
check("Trials 02/03 completion events ignored while their chapter is closed", m.secret_trials == 0 and not m.memory_fragments)
# Chapter 1
m.handle("secret_item_found", "reverse_gear")      # alias
check("Reverse Gear alias recorded as Secret Item 01", m.has_secret_item(Q.SECRET_ITEM_RETRO_RACER) and m.secret_items == 1)
p.spend_tokens(p.tokens); p.spend_tickets(p.tickets)
check("Trial 01: no currency requirement, available with an empty wallet", status(m, p, "trial_01").code == "available" and p.tokens == 0 and p.tickets == 0)
check("Chapter 02 still closed until Trial 01 is done", not m.chapter_unlocked(2))
m.handle("secret_trial_done", "trial_01")
check("Chapter 02 opens after item 01 + trial 01", m.chapter_unlocked(2) and m.has_memory_fragment("trial_01") and m.memory_fragments == 1)
# earnings: Trial 02 15 tokens / 150 tickets
check("Trial 02 requires 15 tokens + 150 tickets", Q.trial_earnings("trial_02") == (15, 150))
check("Trial 03 requires 30 tokens + 300 tickets", Q.trial_earnings("trial_03") == (30, 300))
check("Trial 02 locked by earnings (0/0)", status(m, p, "trial_02").lock == Q.LOCK_EARNINGS)
p.add_tokens(14)
p.add_tickets(149)
check("Trial 02 still locked at 14/149", status(m, p, "trial_02").code == "locked")
p.add_tokens(1)
p.add_tickets(1)
check("Trial 02 available at 15/150", status(m, p, "trial_02").code == "available")
p.spend_tokens(p.tokens)
p.spend_tickets(p.tickets)
check("Spending everything does not close Trial 02", status(m, p, "trial_02").code == "available" and p.tokens == 0 and p.tickets == 0)
# refunds do not count as earned
before = Q.lifetime_earnings(p)
p.spend_tokens(0)
p.add_tokens(3)
p.spend_tokens(3)
p.refund_tokens(3)
check("Refunds do not raise lifetime tokens earned", Q.lifetime_earnings(p)[0] == before[0] + 3)
# Chapter 2
m.handle("secret_item_found", Q.SECRET_ITEM_CLAW)
check("Chapter 03 closed with item 02 but no trial 02", not m.chapter_unlocked(3))
m.handle("secret_trial_done", "trial_02")
check("Chapter 03 opens after item 02 + trial 02", m.chapter_unlocked(3) and m.memory_fragments == 2)
# Chapter 3
check("Trial 03 locked: item (Grey Pixel) missing", status(m, p, "trial_03").lock == Q.LOCK_ITEM)
m.handle("secret_item_found", Q.SECRET_ITEM_DUNGEON)
check("Trial 03 locked by earnings (<30/300)", status(m, p, "trial_03").lock == Q.LOCK_EARNINGS)
check("EXIT PROTOCOL still locked with 3/3 items but 2/3 trials", Q.exit_status(m)[0] is False and not m.finale_unlocked)
p.add_tokens(30 - p.lifetime_tokens_earned if p.lifetime_tokens_earned < 30 else 0)
p.add_tickets(300 - p.lifetime_tickets_received if p.lifetime_tickets_received < 300 else 0)
check("Trial 03 available at 30/300 lifetime", status(m, p, "trial_03").code == "available")
p.spend_tokens(p.tokens)
p.spend_tickets(p.tickets)
check("Spending does not close Trial 03", status(m, p, "trial_03").code == "available")
# Terminal reads the same numbers
term = LegacyTerminalScene(g, g.session.primary)
term.index = 2
rows = term.detail_rows()
check("Legacy Terminal shows Trial 03 earnings rows from lifetime values", any("TOKENS EARNED" in r[0] for r in rows) and any("TICKETS EARNED" in r[0] for r in rows))
# Complete
m.handle("secret_trial_done", "trial_03")
check("Finale unlocked only with 3 items + 3 trials", m.finale_unlocked and m.secret_items == 3 and m.secret_trials == 3 and m.memory_fragments == 3)
fl = dict(m.state["flags"]); st = {k: list(v) if isinstance(v, list) else v for k, v in m.state["stats"].items()}
for _ in range(3):
    for it in Q.SECRET_ITEMS:
        m.handle("secret_item_found", it.key)
    for t in Q.TRIALS:
        m.handle("secret_trial_done", t.id)
check("Replaying events duplicates no item / trial / fragment", m.state["flags"] == fl and len(m.state["stats"]["secret_items"]) == 3 and len(m.state["stats"]["secret_trials"]) == 3)
check("Completed trials report done (replayable) and stay done with empty wallet",
      all(status(m, p, t.id).code == "done" and t.id in TRIAL_SCENES for t in Q.TRIALS))
check("Completed chapters stay complete", all(m.chapter_complete(n) for n in (1, 2, 3)) and m.current_chapter == 4)
check("Active quest is the final chapter; arcade_reopened has no handler yet",
      m.active is not None and m.active.id == "reopen_the_arcade")
# Easter eggs
snapshot = (list(m.state["stats"]["secret_items"]), list(m.state["stats"]["secret_trials"]), m.memory_fragments)
for egg in ("out_of_time", "kevin_developer_room", "cat_nap", "anything"):
    m.handle("easter_egg_found", egg)
check("Easter eggs set quiet flags only (no counters, items, fragments)",
      snapshot == (list(m.state["stats"]["secret_items"]), list(m.state["stats"]["secret_trials"]), m.memory_fragments)
      and m.egg_found("out_of_time"))
# Finale event guard
g2, p2, m2 = fresh()
m2.handle("arcade_reopened")
check("arcade_reopened is ignored before all six are done", m2.active.id != "reopen_the_arcade" and "reopen_the_arcade" not in m2.completed_ids)
m.handle("arcade_reopened")
check("arcade_reopened alone (no finale milestones) does not complete the final quest", m.active is not None)
for flag in Q.FINALE_STEPS:
    m.handle(flag)
m.handle("arcade_reopened")
check("arcade_reopened after the finale milestones completes the final quest", m.active is None)
# Old-profile compatibility
old = PlayerProfile.from_dict(p.to_dict())
check("Profile round-trips with identical story", old.story == p.story)
legacy = PlayerProfile(profile_id="old", display_name="OLD", total_games_played=5, lifetime_tickets_earned=400)
gl = Game(session=LocalSession(legacy))
ml = gl.hub.story.manager
check("Pre-story ('veteran') profile skips the tutorial, Chapters closed", ml.opening_done and not ml.chapter_unlocked(1))
for gg in (g, g2, gl):
    gg.quit()
failed = [n for n, ok in results if not ok]
print(f"{len(results) - len(failed)}/{len(results)} passed")
for n in failed:
    print("FAILED:", n)
sys.exit(1 if failed else 0)
