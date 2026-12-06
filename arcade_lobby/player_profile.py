"""The player's arcade wallet and stats (PlayerProfile) and its JSON save file
(ProfileStore).

Two currencies, never merged: TOKENS are spent to play (and won or lost in the
Lucky Corner), TICKETS are earned from minigames. All changes go through
PlayerProfile's methods - nothing else writes its fields. Every change is
announced to subscribers as a ProfileChange, which is how the HUD animates and
how ProfileStore autosaves.

A profile saved by a ProfileManager also carries its profile_id and
display_name (profile_manager.py); the ProfileStore here is the writer for one
profile file.

The profile also owns the daily login state (DailyRewardManager) and today's
daily tasks (DailyTaskManager), so one save file holds everything.
"""
import json
import random
import copy
from collections import deque, namedtuple
from contextlib import contextmanager
from dataclasses import replace

from avatar_style import BasicAppearance
from daily_rewards import DailyRewardManager
from daily_tasks import DailyTaskManager
from game_clock import GameClock
from inventory import Inventory
from rewards import RewardService
from save_io import archive_corrupt_save, write_json_atomic
from settings import (COIN_PUSHER_DAILY_TICKET_CAP, PINBALL_DAILY_TICKET_CAP, PINBALL_DAILY_TOKEN_CAP, NEON21_DAILY_TICKET_CAP, STARTING_TICKETS, STARTING_TOKENS,
                      TRANSACTION_HISTORY_SIZE)

# field: "tokens", "tickets", "games_played", "high_score", "daily", "tasks",
#        "chance_games", "cats_petted", "inventory", "decorations", "appearance", "basic_appearance", "collection", "showcase" or "capsule_stamps"
# delta: signed change (for "high_score": the new score); value: new total
ProfileChange = namedtuple("ProfileChange", "field delta value")

SAVE_VERSION = 2
MAX_CAPSULE_STAMPS = 999          # the Capsule Stamp book never holds more than this
STAFF_BALANCE_CAP = 9999          # a staff-panel grant never lifts a wallet past this (keeps the HUD readable)
SHOWCASE_SLOTS = ("car", "collectible", "trophy")   # what the Prize Plaza showcase can display


def _check_amount(amount):
    if isinstance(amount, bool) or not isinstance(amount, int) or amount < 0:
        raise ValueError(f"amount must be a non-negative int, got {amount!r}")


def _count(value, default):
    """A saved counter if it is a sane non-negative int, else the default."""
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        return default
    return value


LIFETIME_BASELINE_VERSION = 1   # a save carrying this "lifetime_baseline" version has had its lifetime totals settled


def _lifetime_migration(data, tokens, tickets, tickets_earned, history):
    """(lifetime_tokens_earned, lifetime_tickets_won, baseline) for a saved profile. Runs its migration ONCE: a save
    that already carries "lifetime_baseline" is read exactly as saved (idempotent; nothing grows on reload).

    For an older save:
      Tokens   lifetime_tokens_earned has been tracked since the first wallet, so a saved value is kept as it is. Only a
               save without it gets a baseline: the larger of the current balance and the positive, non-refund entries
               still in the (short) transaction history. Spending before that point cannot be reconstructed.
      Tickets  game-room winnings (NEON 21, Coin Pusher, Pinball) were never counted anywhere and there is no Ticket
               history. What can be recovered is each machine's saved count for its last day played; on top of that,
               any part of the current balance that lifetime_tickets_earned does not explain is taken as received
               (never zero for Tickets the player owns). Winnings already spent cannot be reconstructed, and the
               baseline cannot tell staff-panel Tickets apart from winnings.
    What was assumed is written into "lifetime_baseline" so it stays visible in the save."""
    tokens_saved = _count(data.get("lifetime_tokens_earned"), None)
    won_saved = _count(data.get("lifetime_tickets_won"), None)
    if isinstance(data.get("lifetime_baseline"), dict) and _count(data["lifetime_baseline"].get("version"), 0) >= LIFETIME_BASELINE_VERSION:
        return tokens_saved or 0, won_saved or 0, dict(data["lifetime_baseline"])
    note = {"version": LIFETIME_BASELINE_VERSION}
    if tokens_saved is None:
        in_history = sum(e["delta"] for e in history if e["delta"] > 0 and not e["reason"].upper().endswith("REFUND"))
        tokens_earned = max(tokens, in_history)
        note["tokens_earned_assumed"] = tokens_earned
    else:
        tokens_earned = tokens_saved
    recorded = 0
    for key in ("neon21", "coin_pusher", "pinball"):                  # each machine's Tickets for its last day played
        part = data.get(key)
        if isinstance(part, dict):
            recorded += _count(part.get("tickets"), 0)
    won = max(won_saved or 0, recorded, tickets - tickets_earned)
    if won > (won_saved or 0):
        note["tickets_won_recovered"] = min(won, recorded)
        if won > recorded:
            note["tickets_won_assumed"] = won - recorded
    return tokens_earned, won, note


STORY_MAX_ITEMS = 64            # a saved story never holds more than this many entries per list / dict


def _story_value(value, depth=0):
    """A JSON-safe copy of saved story data (str / int / bool / list / dict only); anything else is dropped."""
    if isinstance(value, bool) or isinstance(value, int):
        return value
    if isinstance(value, str):
        return value[:120]
    if depth < 4 and isinstance(value, list):
        return [_story_value(v, depth + 1) for v in value[:STORY_MAX_ITEMS]
                if isinstance(v, (str, int, bool, list, dict))]
    if depth < 4 and isinstance(value, dict):
        return {k: _story_value(v, depth + 1) for k, v in list(value.items())[:STORY_MAX_ITEMS]
                if isinstance(k, str) and isinstance(v, (str, int, bool, list, dict))}
    return None


def clean_story(data):
    """The saved main-story progress (see quests.py), validated: unknown or damaged data is dropped, never raised.
    {} means 'no story progress saved'."""
    if not isinstance(data, dict):
        return {}
    out = {}
    if data.get("opening_done") is True:
        out["opening_done"] = True
    done = data.get("completed")
    if isinstance(done, list):
        ids = []
        for q in done:
            if isinstance(q, str) and q and q not in ids:
                ids.append(q)
        if ids:
            out["completed"] = ids[:STORY_MAX_ITEMS]
    if isinstance(data.get("active"), str) and data["active"]:
        out["active"] = data["active"]
    for key in ("progress", "stats"):
        if isinstance(data.get(key), dict):
            value = _story_value(data[key])
            if value:
                out[key] = value
    flags = data.get("flags")
    if isinstance(flags, dict):
        flags = {k: True for k, v in flags.items() if isinstance(k, str) and v is True}
        if flags:
            out["flags"] = flags
    hints = data.get("hints")
    if isinstance(hints, dict):
        hints = {k: _count(v, 0) for k, v in hints.items() if isinstance(k, str) and _count(v, None) is not None}
        if hints:
            out["hints"] = hints
    return out


class PlayerProfile:
    TOKEN, TICKET = "tokens", "tickets"

    def __init__(self, tokens=STARTING_TOKENS, tickets=STARTING_TICKETS, high_scores=None,
                 total_games_played=0, lifetime_tickets_earned=0, lifetime_tokens_earned=0,
                 lifetime_tokens_spent=0, chance_games_played=0, cats_petted=0,
                 daily=None, daily_tasks=None, history=(), clock=None, inventory=None,
                 home_decorations=None, profile_id=None, display_name=None, racing_selection=None,
                 neon21=None, appearance=None, collection_display=None, basic_appearance=None,
                 secrets=None, coin_pusher=None, pinball=None, showcase=None, capsule_stamps=0,
                 cheats_used=False, story=None, lifetime_tickets_won=0, lifetime_baseline=None):
        # Who this profile is. The id is the save identity (never the name);
        # both are None for a bare profile that is not managed by a ProfileManager.
        self.profile_id = profile_id
        self.display_name = display_name
        self._tokens = tokens
        self._tickets = tickets
        self._high_scores = dict(high_scores or {})
        self._total_games_played = total_games_played
        self._lifetime_tickets_earned = lifetime_tickets_earned
        self._lifetime_tokens_earned = lifetime_tokens_earned
        self._lifetime_tokens_spent = lifetime_tokens_spent
        # Tickets paid as game-room WINNINGS (NEON 21, Coin Pusher, Pinball). Kept apart from lifetime_tickets_earned,
        # which the daily task and the early quest read as 'won by playing an Arcade Floor game'; the two never overlap.
        self._lifetime_tickets_won = lifetime_tickets_won
        # How the lifetime totals of a save from before they were all tracked were settled (done once, see from_dict).
        self._lifetime_baseline = dict(lifetime_baseline) if isinstance(lifetime_baseline, dict) else {"version": LIFETIME_BASELINE_VERSION}
        self._chance_games_played = chance_games_played
        self._cats_petted = cats_petted
        self.clock = clock or GameClock()
        self._daily = daily or DailyRewardManager()
        self._tasks = daily_tasks or DailyTaskManager()
        self._history = deque(history, maxlen=TRANSACTION_HISTORY_SIZE)
        self._listeners = []
        self._save_listeners = []
        self._save_failed = False
        self._batch_depth = 0
        self._dirty = False
        self._inventory = inventory or Inventory()
        self._inventory.on_change = lambda: self._notify("inventory", 0, 0)
        # HOME decoration slot id -> the decoration the player put there. Slots
        # not listed show their default (see decorations.HomeDecorationManager).
        self._home_decorations = dict(home_decorations or {})
        # What the avatar wears: slot -> cosmetic item id (see cosmetics.py). Missing
        # slots are the default outfit; ownership is checked when it is applied.
        self._appearance = {k: v for k, v in (appearance or {}).items()
                            if isinstance(k, str) and isinstance(v, str)}
        # The FREE look (skin, eyes, hair, shirt colour; see avatar_style.py). Needs no
        # ownership; an older save without it keeps the original look.
        self._basic = (basic_appearance if isinstance(basic_appearance, BasicAppearance)
                       else BasicAppearance.from_dict(basic_appearance))
        # Easter eggs this player found: {flag: True}. Pure bookkeeping for future story systems;
        # a flag never grants anything. Absent from the save until the first discovery.
        self._secrets = {k: True for k, v in (secrets or {}).items() if isinstance(k, str) and v is True}
        # The main story (opening seen, quests done, progress): see quests.py, which owns the shape and rules.
        # Plain data, validated by clean_story(); absent from the save until the story starts.
        self._story = clean_story(story)
        self._event_listeners = []
        # True once MOCHI'S STAFF PANEL has paid this profile (see grant_staff_currency). Pure bookkeeping:
        # it blocks nothing and unlocks nothing. Absent from the save until then.
        self._cheats_used = cheats_used is True
        # Collectible ids pinned on the HOME display shelf, in order.
        self._collection_display = [i for i in (collection_display or []) if isinstance(i, str)]
        # What the Prize Plaza showcase displays: {"car": racing car key, "collectible": item id,
        # "trophy": item id}. Ownership is checked when it is shown (see showcase.py), so a stale
        # entry just shows an empty pedestal. Absent from the save until the first pick.
        self._showcase = {k: v for k, v in (showcase if isinstance(showcase, dict) else {}).items()
                          if k in SHOWCASE_SLOTS and isinstance(v, str) and v}
        # CAPSULE STAMPS (Mochi's Capsule Exchange): earned only by recycling duplicate capsule
        # collectibles, spent only on exchange prizes. Never Tokens, Tickets or cash. Bad data is 0.
        self._capsule_stamps = min(_count(capsule_stamps, 0), MAX_CAPSULE_STAMPS)
        self._racing_selection = {k:v for k,v in (racing_selection or {}).items()
                                  if k in ("car","track","scenery","paint") and isinstance(v,str)}
        # NEON 21 state: tickets won per calendar day (the daily cap) and the
        # one wager that is paid but not yet settled (see neon21.py).
        neon21 = neon21 if isinstance(neon21, dict) else {}
        self._neon21_date = neon21.get("date") if isinstance(neon21.get("date"), str) else ""
        self._neon21_tickets = _count(neon21.get("tickets"), 0)
        pending = neon21.get("pending")
        self._neon21_pending = dict(pending) if isinstance(pending, dict) else None
        # NEON COIN PUSHER: tickets won per calendar day (the daily cap) plus this profile's own
        # machine board (see coin_pusher_table.py). The board is never shared between profiles.
        pusher = coin_pusher if isinstance(coin_pusher, dict) else {}
        self._pusher_date = pusher.get("date") if isinstance(pusher.get("date"), str) else ""
        self._pusher_tickets = _count(pusher.get("tickets"), 0)
        self._pusher_state = {k: copy.deepcopy(pusher[k]) for k in ("seed", "stock", "board")
                              if k in pusher} if isinstance(pusher.get("board"), dict) else None
        # LUCKY CAT PINBALL: Tickets / Tokens won per calendar day (the daily caps) plus the one paid
        # run that is not yet settled (see pinball_table.py). Absent from the save until first used.
        pin = pinball if isinstance(pinball, dict) else {}
        self._pinball_date = pin.get("date") if isinstance(pin.get("date"), str) else ""
        self._pinball_tickets = _count(pin.get("tickets"), 0)
        self._pinball_tokens = _count(pin.get("tokens"), 0)
        run = pin.get("run")
        self._pinball_run = ({"score": _count(run.get("score"), 0), "ball": max(1, _count(run.get("ball"), 1))}
                             if isinstance(run, dict) else None)
        self._tasks.ensure_current(self.clock.today(), eligible=self._task_eligible)

    # ------------------------------------------------------------ read-only
    @property
    def tokens(self):
        return self._tokens

    @property
    def tickets(self):
        return self._tickets

    @property
    def total_games_played(self):
        return self._total_games_played

    @property
    def lifetime_tickets_earned(self):
        return self._lifetime_tickets_earned

    @property
    def lifetime_tokens_earned(self):
        return self._lifetime_tokens_earned

    @property
    def lifetime_tokens_spent(self):
        return self._lifetime_tokens_spent

    @property
    def lifetime_tickets_won(self):
        return self._lifetime_tickets_won

    @property
    def lifetime_tickets_received(self):
        """Every Ticket this profile has ever legitimately received: game rewards plus game-room winnings. Spending
        never lowers it; refunds, staff-panel grants and loading a save never raise it."""
        return self._lifetime_tickets_earned + self._lifetime_tickets_won

    @property
    def lifetime_baseline(self):
        """{"version", and for a migrated save what had to be assumed}: see from_dict."""
        return dict(self._lifetime_baseline)

    @property
    def chance_games_played(self):
        return self._chance_games_played

    @property
    def cats_petted(self):
        return self._cats_petted

    @property
    def inventory(self):
        """The player's Inventory (change it with its add_item / remove_item;\n        the profile autosaves when it changes)."""
        return self._inventory

    @property
    def secrets(self):
        """Easter eggs found so far, as a copy: {flag: True}. Read with has_secret()."""
        return dict(self._secrets)

    def has_secret(self, flag):
        return self._secrets.get(flag) is True

    def discover_secret(self, flag):
        """Remember that this player found `flag`. Returns True only the first time (so a
        caller can tell a discovery from a revisit); it never changes anything else."""
        if not isinstance(flag, str) or not flag or flag in self._secrets:
            return False
        self._secrets[flag] = True
        self._notify("secrets", 0, 0)
        return True

    @property
    def story(self):
        """The main-story progress as a copy (see quests.py); {} before the story has started."""
        return copy.deepcopy(self._story)

    def set_story(self, data):
        """Replace the story progress (validated). Saves like any other change, and only when it really changed."""
        data = clean_story(data)
        if data == self._story:
            return False
        self._story = data
        self._notify("story", 0, 0)
        return True

    def subscribe_events(self, callback):
        """callback(event, key, game_id) hears the gameplay events the daily tasks use: game_played, machine_visited,
        cat_petted, coupon_used, high_score. (A second, richer door than subscribe(), which carries no keys.)"""
        self._event_listeners.append(callback)

    def unsubscribe_events(self, callback):
        if callback in self._event_listeners:
            self._event_listeners.remove(callback)

    @property
    def cheats_used(self):
        return self._cheats_used

    def grant_staff_currency(self, currency, amount):
        """MOCHI'S STAFF PANEL: add `amount` Tokens or Tickets to the balance and nothing else - no lifetime
        totals, no history, no daily-task progress, no daily caps. The balance never passes STAFF_BALANCE_CAP;
        the change and the `cheats_used` flag reach the save as ONE write. Returns how much was really added
        (0 when the wallet is already full)."""
        if currency not in (self.TOKEN, self.TICKET):
            raise ValueError(f"unknown currency {currency!r}")
        _check_amount(amount)
        balance = self._tokens if currency == self.TOKEN else self._tickets
        added = min(amount, max(0, STAFF_BALANCE_CAP - balance))
        if not added:
            return 0
        with self.batch():
            if currency == self.TOKEN:
                self._tokens += added
            else:
                self._tickets += added
            self._cheats_used = True
            self._notify(currency, added, balance + added)
        return added

    @property
    def home_decorations(self):
        return dict(self._home_decorations)  # a copy: edit through set_home_decoration()

    def set_home_decoration(self, slot_id, decoration_id):
        """Put `decoration_id` in a HOME slot (None puts the slot back to its
        default). Whether the decoration fits is the decoration manager's call."""
        if decoration_id is None:
            changed = self._home_decorations.pop(slot_id, None) is not None
        else:
            changed = self._home_decorations.get(slot_id) != decoration_id
            self._home_decorations[slot_id] = decoration_id
        if changed:
            self._notify("decorations", 0, len(self._home_decorations))
        return changed

    @property
    def appearance(self):
        return dict(self._appearance)  # a copy: edit through set_appearance()

    def set_appearance(self, slot, item_id):
        """Wear `item_id` in an avatar slot (None takes it off). Whether the
        item is owned and fits is the CosmeticService's call."""
        if item_id is None:
            changed = self._appearance.pop(slot, None) is not None
        else:
            changed = self._appearance.get(slot) != item_id
            self._appearance[slot] = item_id
        if changed:
            self._notify("appearance", 0, len(self._appearance))
        return changed

    @property
    def basic_appearance(self):
        """The free look: a BasicAppearance (immutable)."""
        return self._basic

    def set_basic_appearance(self, basic, field=None, option_id=None):
        """Replace the free look with `basic` (a BasicAppearance), or change one field
        (`field`, `option_id`). Returns True if anything changed. Always free."""
        new = basic.with_choice(field, option_id) if field else basic
        if new == self._basic:
            return False
        self._basic = new
        self._notify("basic_appearance", 0, 0)
        return True

    @property
    def collection_display(self):
        return list(self._collection_display)

    def set_collection_display(self, item_ids):
        item_ids = [i for i in item_ids if isinstance(i, str)]
        if item_ids != self._collection_display:
            self._collection_display = item_ids
            self._notify("collection", 0, len(item_ids))
            return True
        return False

    @property
    def showcase(self):
        return dict(self._showcase)  # a copy: edit through set_showcase()

    def set_showcase(self, slot, value):
        """Display `value` (a car key or an item id) in a showcase slot (None empties it).
        Whether the profile owns it is the ShowcaseService's call."""
        if slot not in SHOWCASE_SLOTS:
            raise ValueError("invalid showcase slot")
        if value is None:
            changed = self._showcase.pop(slot, None) is not None
        elif isinstance(value, str) and value:
            changed = self._showcase.get(slot) != value
            self._showcase[slot] = value
        else:
            raise ValueError("invalid showcase value")
        if changed:
            self._notify("showcase", 0, len(self._showcase))
        return changed

    @property
    def capsule_stamps(self):
        return self._capsule_stamps

    def add_capsule_stamps(self, amount):
        """Add Stamps (the exchange's recycling only). Never goes past MAX_CAPSULE_STAMPS: returns
        how many were really added (the exchange refuses a recycle that would not fit)."""
        _check_amount(amount)
        added = min(amount, MAX_CAPSULE_STAMPS - self._capsule_stamps)
        if added:
            self._capsule_stamps += added
            self._notify("capsule_stamps", added, self._capsule_stamps)
        return added

    def spend_capsule_stamps(self, amount):
        """Take `amount` Stamps. False (nothing changes) if the balance is too small."""
        _check_amount(amount)
        if self._capsule_stamps < amount:
            return False
        if amount:
            self._capsule_stamps -= amount
            self._notify("capsule_stamps", -amount, self._capsule_stamps)
        return True

    @property
    def racing_selection(self):
        return dict(self._racing_selection)

    def set_racing_selection(self, kind, key):
        if kind not in ("car", "track", "scenery", "paint") or not isinstance(key, str):
            raise ValueError("invalid racing selection")
        if self._racing_selection.get(kind) != key:
            self._racing_selection[kind] = key
            self._notify("racing", 0, 0)

    @property
    def high_scores(self):
        return dict(self._high_scores)  # a copy: edit through record_score()

    def high_score(self, game_id):
        return self._high_scores.get(game_id, 0)

    @property
    def last_login_date(self):
        return self._daily.last_login_date

    @property
    def daily_streak(self):
        return self._daily.streak

    @property
    def last_daily_reward_claimed(self):
        return self._daily.last_claimed

    @property
    def daily_tasks(self):
        """Today's DailyTask objects (read them; change them through the
        profile's record_* and claim_task())."""
        return list(self._tasks.tasks)

    @property
    def claimable_tasks(self):
        """Today's tasks that are finished but not yet claimed."""
        return self._tasks.claimable

    @property
    def daily_tasks_date(self):
        return self._tasks.date

    @property
    def history(self):
        """Recent token changes, oldest first: dicts with date/delta/reason."""
        return [dict(entry) for entry in self._history]

    def history_lines(self):
        """The history as readable lines, e.g. '+7 TOKEN  DAILY LOGIN'."""
        return [f"{e['delta']:+d} TOKEN  {e['reason']}" for e in self._history]

    # ------------------------------------------------------------ tokens
    def can_afford_tokens(self, amount):
        _check_amount(amount)
        return self._tokens >= amount

    def add_tokens(self, amount, reason=None):
        _check_amount(amount)
        if amount:
            self._tokens += amount
            self._lifetime_tokens_earned += amount
            self._log(amount, reason)
            self._notify(self.TOKEN, amount, self._tokens)

    def spend_tokens(self, amount, reason=None):
        """Take `amount` tokens. Returns False (and changes nothing) if the
        player cannot afford it."""
        if not self.can_afford_tokens(amount):
            return False
        if amount:
            self._tokens -= amount
            self._lifetime_tokens_spent += amount
            self._log(-amount, reason)
            self._notify(self.TOKEN, -amount, self._tokens)
        return True

    def refund_tokens(self, amount, reason=None):
        """Return tokens that were spent on something that never happened.
        Undoes the spend in the lifetime totals instead of counting as earned."""
        _check_amount(amount)
        if amount:
            self._tokens += amount
            self._lifetime_tokens_spent = max(0, self._lifetime_tokens_spent - amount)
            self._log(amount, f"{reason} REFUND" if reason else "REFUND")
            self._notify(self.TOKEN, amount, self._tokens)

    def _log(self, delta, reason):
        self._history.append({"date": self.clock.today().isoformat(), "delta": delta,
                              "reason": (reason or "OTHER").upper()})

    # ------------------------------------------------------------ items
    def consume_item(self, item_id, quantity=1):
        """Use up owned items. Returns False (and changes nothing) if fewer
        than `quantity` are owned."""
        return self._inventory.remove_item(item_id, quantity)

    # ------------------------------------------------------------ tickets
    def add_tickets(self, amount):
        _check_amount(amount)
        if amount:
            self._tickets += amount
            self._lifetime_tickets_earned += amount
            self._notify(self.TICKET, amount, self._tickets)
            self._task_event("tickets_earned", amount)

    def award_prize_tickets(self, amount):
        """Pay a Prize Plaza prize machine's Tickets (the NEON CLAW). They count in lifetime_tickets_received (through
        lifetime_tickets_won, like the game rooms' winnings) and toward the EARN TICKETS daily task, but NOT in
        lifetime_tickets_earned, which the story reads as 'won from an Arcade Floor game'. No daily cap."""
        _check_amount(amount)
        if amount:
            self._tickets += amount
            self._lifetime_tickets_won += amount
            self._notify(self.TICKET, amount, self._tickets)
            self._task_event("tickets_earned", amount)

    def spend_tickets(self, amount):
        _check_amount(amount)
        if self._tickets < amount:
            return False
        if amount:
            self._tickets -= amount
            self._notify(self.TICKET, -amount, self._tickets)
        return True

    def refund_tickets(self, amount):
        """Undo a failed purchase without counting a refund as earned rewards."""
        _check_amount(amount)
        if amount:
            self._tickets += amount
            self._notify(self.TICKET, amount, self._tickets)

    # ------------------------------------------------------------ NEON 21
    def neon21_tickets_today(self):
        """Tickets NEON 21 has paid this profile today (resets each calendar day)."""
        return self._neon21_tickets if self._neon21_date == self.clock.today().isoformat() else 0

    def neon21_ticket_room(self):
        return max(0, NEON21_DAILY_TICKET_CAP - self.neon21_tickets_today())

    def award_neon21_tickets(self, amount):
        """Pay Blackjack winnings in Tickets. Unlike add_tickets this is NOT
        'earned': it skips the lifetime-earned statistic and the EARN TICKETS
        daily task, and it counts against the daily NEON 21 cap. Returns False
        (paying nothing) if the cap would be exceeded."""
        _check_amount(amount)
        if amount > self.neon21_ticket_room():
            return False
        if amount:
            self._neon21_tickets = self.neon21_tickets_today() + amount
            self._neon21_date = self.clock.today().isoformat()
            self._tickets += amount
            self._lifetime_tickets_won += amount
            self._notify(self.TICKET, amount, self._tickets)
        return True

    @property
    def neon21_pending(self):
        """The saved unsettled round (a dict) or None."""
        return dict(self._neon21_pending) if self._neon21_pending else None

    def set_neon21_pending(self, data):
        """Record (or with None, clear) the open round so it survives a crash."""
        self._neon21_pending = dict(data) if data else None
        self._notify("neon21", 0, 0)

    # ------------------------------------------------------------ NEON COIN PUSHER
    def pusher_tickets_today(self):
        return self._pusher_tickets if self._pusher_date == self.clock.today().isoformat() else 0

    def pusher_ticket_room(self):
        return max(0, COIN_PUSHER_DAILY_TICKET_CAP - self.pusher_tickets_today())

    def award_pusher_tickets(self, amount):
        """Pay coin-pusher Tickets: like NEON 21's, these are winnings, not 'earned', and they count
        against the daily cap. False (nothing paid) if the cap would be exceeded."""
        _check_amount(amount)
        if amount > self.pusher_ticket_room():
            return False
        if amount:
            self._pusher_tickets = self.pusher_tickets_today() + amount
            self._pusher_date = self.clock.today().isoformat()
            self._tickets += amount
            self._lifetime_tickets_won += amount
            self._notify(self.TICKET, amount, self._tickets)
        return True

    @property
    def pusher_state(self):
        """This profile's saved machine board {seed, stock, board}, or None before the first visit."""
        return copy.deepcopy(self._pusher_state) if self._pusher_state else None

    def set_pusher_state(self, state):
        self._pusher_state = copy.deepcopy(state) if state else None
        self._notify("coin_pusher", 0, 0)

    # ------------------------------------------------------------ LUCKY CAT PINBALL
    def pinball_tickets_today(self):
        return self._pinball_tickets if self._pinball_date == self.clock.today().isoformat() else 0

    def pinball_tokens_today(self):
        return self._pinball_tokens if self._pinball_date == self.clock.today().isoformat() else 0

    def pinball_ticket_room(self):
        return max(0, PINBALL_DAILY_TICKET_CAP - self.pinball_tickets_today())

    def pinball_token_room(self):
        return max(0, PINBALL_DAILY_TOKEN_CAP - self.pinball_tokens_today())

    def award_pinball(self, tickets, tokens):
        """Pay a pinball run's winnings, each clipped to what is left of today's cap. Returns
        (tickets paid, tokens paid). Tickets are winnings, not 'earned' (like NEON 21's)."""
        _check_amount(tickets)
        _check_amount(tokens)
        tickets = min(tickets, self.pinball_ticket_room())
        tokens = min(tokens, self.pinball_token_room())
        if tickets or tokens:
            today = self.clock.today().isoformat()
            self._pinball_tickets = self.pinball_tickets_today() + tickets
            self._pinball_tokens = self.pinball_tokens_today() + tokens
            self._pinball_date = today
        if tickets:
            self._tickets += tickets
            self._lifetime_tickets_won += tickets
            self._notify(self.TICKET, tickets, self._tickets)
        if tokens:
            self.add_tokens(tokens, "LUCKY CAT PINBALL")
        return tickets, tokens

    @property
    def pinball_run(self):
        """The paid run that is not settled yet {score, ball}, or None."""
        return dict(self._pinball_run) if self._pinball_run else None

    def set_pinball_run(self, run):
        self._pinball_run = {"score": int(run["score"]), "ball": int(run["ball"])} if run else None
        self._notify("pinball", 0, 0)

    # ------------------------------------------------------------ daily login
    def daily_status(self, today=None):
        """DailyStatus for `today` (default: the clock's date)."""
        return self._daily.status(today or self.clock.today())

    def record_login(self):
        """Note that the arcade was opened today."""
        before = self._daily.last_login_date
        self._daily.record_login(self.clock.today())
        if self._daily.last_login_date != before:
            self._notify("daily", 0, self._daily.streak)

    def claim_daily_reward(self):
        """Claim today's login bonus. Returns the DailyClaim, or None if it
        was already claimed today. The tokens are paid exactly once."""
        today = self.clock.today()
        if not self._daily.can_claim(today):
            return None
        with self.batch():                                   # one save for state + payout
            claim = self._daily.claim(today)                 # marks today used first
            claim = replace(claim, grant=RewardService.grant(self, claim.bundle))
            self._notify("daily", claim.tokens, claim.streak)
        return claim

    # ------------------------------------------------------------ daily tasks
    def sync_daily_tasks(self):
        """Roll new tasks if the calendar date changed. Returns True if it did."""
        changed = self._tasks.ensure_current(self.clock.today(), eligible=self._task_eligible)
        if changed:
            self._notify("tasks", 0, 0)
        return changed

    def reset_daily_tasks(self):
        """Debug: replace today's tasks with a fresh random set."""
        self._tasks.reset(self.clock.today(), random.Random(), self._task_eligible)
        self._notify("tasks", 0, 0)

    def _task_eligible(self, spec):
        """Can this task be offered? (Not if it needs an item the player lacks.)"""
        return not spec.requires_item or self._inventory.has_item(spec.requires_item)

    def claim_task_reward(self, task_id):
        """Claim a finished task and deliver its RewardBundle through
        RewardService. Returns the RewardGrantResult, or None if the task is
        unknown, unfinished or already claimed (so it can never pay twice)."""
        self.sync_daily_tasks()
        with self.batch():
            bundle = self._tasks.claim(task_id)              # marks it claimed first
            if bundle is None:
                return None
            result = RewardService.grant(self, bundle)
            self._notify("tasks", bundle.tokens, len(self._tasks.claimable))
        return result

    def claim_task(self, task_id):
        """Like claim_task_reward() but returns just the tokens paid (0 if
        nothing was claimed)."""
        result = self.claim_task_reward(task_id)
        return result.tokens_granted if result else 0

    def _task_event(self, event, amount=1, key=None, game_id=None):
        self.sync_daily_tasks()
        if self._tasks.on_event(event, amount, key, game_id):
            self._notify("tasks", amount, len(self._tasks.claimable))
        for callback in list(self._event_listeners):
            callback(event, key, game_id)

    # ------------------------------------------------------------ stats
    def record_game_played(self, game_id=None):
        self._total_games_played += 1
        self._notify("games_played", 1, self._total_games_played)
        self._task_event("game_played", game_id=game_id)

    def record_chance_game_played(self):
        self._chance_games_played += 1
        self._notify("chance_games", 1, self._chance_games_played)

    def record_coupon_used(self):
        """A Free Play Coupon paid for a game that was played."""
        self._task_event("coupon_used")

    def record_cat_petted(self):
        self._cats_petted += 1
        self._notify("cats_petted", 1, self._cats_petted)
        self._task_event("cat_petted")

    def record_machine_visit(self, machine_id):
        self._task_event("machine_visited", key=machine_id)

    def record_score(self, game_id, score):
        """Keep `score` if it beats the stored best. Returns True if it did."""
        _check_amount(score)
        best = self._high_scores.get(game_id)
        if best is not None and score <= best:
            return False
        self._high_scores[game_id] = score
        self._notify("high_score", score, score)
        if score > 0:
            self._task_event("high_score", game_id=game_id)
        return True

    # ------------------------------------------------------------ observers
    def subscribe(self, callback):
        """callback(ProfileChange) is called after every change."""
        self._listeners.append(callback)

    def unsubscribe(self, callback):
        if callback in self._listeners:
            self._listeners.remove(callback)

    @property
    def save_failed(self):
        """Whether the latest snapshot could not be written to disk."""
        return self._save_failed

    def _record_save_result(self, succeeded):
        self._save_failed = not succeeded

    def retry_save(self):
        """Retry the current snapshot through autosave without replaying changes."""
        if self._save_failed and self._save_listeners:
            self._request_save()
        return not self._save_failed

    def subscribe_save(self, callback):
        """callback() is called when the profile needs saving: after every
        change, or once when a batch() of changes ends."""
        self._save_listeners.append(callback)

    @contextmanager
    def batch(self):
        """Group several changes (e.g. a mixed reward) into one save.
        Subscribers still hear every change straight away; only the save
        request waits until the outermost batch ends."""
        self._batch_depth += 1
        try:
            yield self
        finally:
            self._batch_depth -= 1
            if self._batch_depth == 0 and self._dirty:
                self._request_save()

    def _request_save(self):
        self._dirty = False
        for callback in list(self._save_listeners):
            callback()

    def _notify(self, field, delta, value):
        change = ProfileChange(field, delta, value)
        for callback in list(self._listeners):
            callback(change)
        self._dirty = True
        if self._batch_depth == 0:
            self._request_save()

    # ------------------------------------------------------------ (de)serialise
    def to_dict(self):
        identity = {}
        if self.profile_id is not None:
            identity = {"profile_id": self.profile_id, "display_name": self.display_name}
        return {
            "version": SAVE_VERSION,
            **identity,
            "tokens": self._tokens,
            "tickets": self._tickets,
            "total_games_played": self._total_games_played,
            "lifetime_tickets_earned": self._lifetime_tickets_earned,
            "lifetime_tokens_earned": self._lifetime_tokens_earned,
            "lifetime_tokens_spent": self._lifetime_tokens_spent,
            "lifetime_tickets_won": self._lifetime_tickets_won,
            "lifetime_baseline": dict(self._lifetime_baseline),
            "chance_games_played": self._chance_games_played,
            "cats_petted": self._cats_petted,
            "high_scores": dict(self._high_scores),
            **self._daily.to_dict(),
            "daily_tasks": self._tasks.to_dict(),
            "transaction_history": list(self._history),
            "inventory": self._inventory.to_dict(),
            "home_decorations": dict(self._home_decorations),
            "racing_selection": dict(self._racing_selection),
            "appearance": dict(self._appearance),
            "basic_appearance": self._basic.to_dict(),
            "collection_display": list(self._collection_display),
            **({"showcase": dict(self._showcase)} if self._showcase else {}),
            **({"capsule_stamps": self._capsule_stamps} if self._capsule_stamps else {}),
            **({"secrets": dict(self._secrets)} if self._secrets else {}),
            **({"cheats_used": True} if self._cheats_used else {}),
            **({"story": copy.deepcopy(self._story)} if self._story else {}),
            "neon21": {"date": self._neon21_date, "tickets": self._neon21_tickets,
                       **({"pending": dict(self._neon21_pending)} if self._neon21_pending else {})},
            **({"coin_pusher": {"date": self._pusher_date, "tickets": self._pusher_tickets,
                                **(copy.deepcopy(self._pusher_state) or {})}}
               if self._pusher_state or self._pusher_tickets else {}),
            **({"pinball": {"date": self._pinball_date, "tickets": self._pinball_tickets, "tokens": self._pinball_tokens,
                            **({"run": dict(self._pinball_run)} if self._pinball_run else {})}}
               if self._pinball_run or self._pinball_tickets or self._pinball_tokens else {}),
        }

    @classmethod
    def from_dict(cls, data, clock=None):
        """Build a profile from saved data; any missing or invalid field falls
        back to its default instead of failing. A version-1 save kept its
        tokens under "coins": they are carried over as tokens."""
        if not isinstance(data, dict):
            data = {}
        scores = data.get("high_scores")
        scores = {k: v for k, v in scores.items()
                  if isinstance(k, str) and _count(v, None) is not None} if isinstance(scores, dict) else {}
        tokens = _count(data.get("tokens"), None)
        if tokens is None:
            tokens = _count(data.get("coins"), STARTING_TOKENS)
        tickets = _count(data.get("tickets"), STARTING_TICKETS)
        history = data.get("transaction_history")
        history = [{"date": str(e.get("date", "")), "delta": e["delta"], "reason": str(e.get("reason", "OTHER"))}
                   for e in history if isinstance(e, dict) and isinstance(e.get("delta"), int)
                   and not isinstance(e["delta"], bool)] if isinstance(history, list) else []
        decorations = data.get("home_decorations")
        decorations = {k: v for k, v in decorations.items() if isinstance(k, str) and isinstance(v, str)
                       } if isinstance(decorations, dict) else {}
        tickets_earned = _count(data.get("lifetime_tickets_earned"), tickets)   # missing: assume all were earned
        tokens_earned, tickets_won, baseline = _lifetime_migration(data, tokens, tickets, tickets_earned, history)
        return cls(
            tokens=tokens,
            tickets=tickets,
            high_scores=scores,
            total_games_played=_count(data.get("total_games_played"), 0),
            lifetime_tickets_earned=tickets_earned,
            lifetime_tokens_earned=tokens_earned,
            lifetime_tickets_won=tickets_won,
            lifetime_baseline=baseline,
            lifetime_tokens_spent=_count(data.get("lifetime_tokens_spent"), 0),
            chance_games_played=_count(data.get("chance_games_played"), 0),
            cats_petted=_count(data.get("cats_petted"), 0),
            daily=DailyRewardManager.from_dict(data),
            daily_tasks=DailyTaskManager.from_dict(data.get("daily_tasks")),
            history=history,
            clock=clock,
            inventory=Inventory.from_dict(data.get("inventory")),
            home_decorations=decorations,
            racing_selection=data.get("racing_selection") if isinstance(data.get("racing_selection"),dict) else {},
            neon21=data.get("neon21"),
            coin_pusher=data.get("coin_pusher"),
            pinball=data.get("pinball"),
            appearance=data.get("appearance") if isinstance(data.get("appearance"), dict) else {},
            basic_appearance=BasicAppearance.from_dict(data.get("basic_appearance")),
            collection_display=data.get("collection_display") if isinstance(data.get("collection_display"), list) else [],
            showcase=data.get("showcase") if isinstance(data.get("showcase"), dict) else {},
            capsule_stamps=data.get("capsule_stamps"),
            cheats_used=data.get("cheats_used"),
            story=data.get("story") if isinstance(data.get("story"), dict) else {},
            secrets=data.get("secrets") if isinstance(data.get("secrets"), dict) else {},
            profile_id=data["profile_id"] if isinstance(data.get("profile_id"), str) else None,
            display_name=data["display_name"] if isinstance(data.get("display_name"), str) else None,
        )


class ProfileStore:
    """Loads/saves a PlayerProfile as JSON. Never raises on bad files: a
    missing file starts a new profile, a corrupted one is moved aside to
    `<file>.corrupt` and replaced by a new profile."""

    def __init__(self, path, clock=None):
        self.path = path
        self.clock = clock

    def load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                raise ValueError("save data is not a JSON object")
        except FileNotFoundError:
            profile = PlayerProfile(clock=self.clock)
            self.save(profile)          # create the file right away
            return profile
        except (OSError, ValueError) as e:  # JSONDecodeError/UnicodeDecodeError are ValueErrors
            print(f"[save] could not read {self.path} ({e}); starting a new profile")
            self._move_aside()
            profile = PlayerProfile(clock=self.clock)
            self.save(profile)
            return profile
        profile = PlayerProfile.from_dict(data, clock=self.clock)
        if data.get("version") != SAVE_VERSION or "coins" in data:
            self.save(profile)          # an older save: rewrite it in the new schema
        return profile

    def save(self, profile):
        """Write atomically (temp file + rename) so a crash mid-write cannot
        leave a half-written save. Returns False if the write failed."""
        try:
            write_json_atomic(self.path, profile.to_dict(), indent=4)
        except OSError as e:
            profile._record_save_result(False)
            print(f"[save] could not write {self.path}: {e}")
            return False
        profile._record_save_result(True)
        return True

    def autosave(self, profile):
        """Save `profile` after every change from now on."""
        profile.subscribe_save(lambda: self.save(profile))

    def _move_aside(self):
        try:
            archive_corrupt_save(self.path)
        except OSError:
            pass
