# NEON CORNER ARCADE — STORY BIBLE (CURRENT BUILD)

> **Status:** written 2026-12-05 from the code on `main` at `37b4cdc` (after the Trial 03 merge), not from older plans.
> Everything below is **implemented** unless it sits under a heading or in a block labelled **PROPOSED**.
> **Spoilers throughout.** Source references are file + constant names (stable) with line numbers in `arcade_lobby/` where useful.
> Dialogue is quoted from the game in English exactly as shipped. `PLAYER` is the unnamed student protagonist.

---

## 1. World setting and premise

* **Place.** *Neon Corner Arcade* is a pixel-art arcade made of three connected rooms: **HOME** (a cosy lounge with a rain-streaked window, couches, fairy lights, Miao's bed), the **ARCADE FLOOR** (cabinets plus the **NEON VEND-O-MATIC**), and the **PRIZE PLAZA** (Mochi's Prize Counter, capsule machines, claw machine, Lucky Corner). There is **no street, no front door and no outside world** in the hub. (`room_scene.RoomExit`: HOME↔ARCADE FLOOR, HOME↔PRIZE PLAZA only.)
* **Protagonist.** An unnamed university student ("NYCU", deadline, no laptop) who wakes up inside the arcade. They have no memory of arriving and Miao cannot say how to leave. Never resolved.
* **Core conceit.** The arcade is a **memory**. The vending machine hides a **Legacy Terminal** ("ARCADE LEGACY SYSTEM", boots with `SYSTEM OVERRIDE / USER: UNKNOWN / ACCESS LEVEL: 01 / THE ARCADE REMEMBERS.`). Through it the player enters three **Secret Trials**: reconstructed rooms and nights from the arcade's past. Each trial gives a **Memory Fragment**; each chapter gives a **Secret Item**. Six objectives (3 items + 3 trials) open the **Final Chapter, "THE LOST SIGNAL"** (built: see section 16).
* **Founder.** The arcade was built by **Kevin**, a game-making NYCU student. The player is never told in so many words that Kevin = the Trial 01 bedroom owner = the founder = `PLAYER_000`; they must deduce it (and Miao says it aloud in Trial 02).
* **The system.** An arcade control system that speaks only as **"CORE"** (Trial 02 ending, Trial 03). The name **"NEON CORE" never appears in the game** (see §13). CORE kept the doors shut on the night of the last tournament because it believed it was keeping people safe and together.
* **Theme (as implemented).** Games exist so that "winning is optional and curiosity counts more than skill" (Kevin's notebook, NOV 20); a goodbye is a choice (Trial 03: *"We can say goodbye and still want to see each other again."*).

## 2. Opening sequence  (`story.py` — `OpeningCutscene`, `OPENING_WAKE`, `OPENING_MEET`)

* **Setting:** HOME, black screen → hum → beep → eyelids half-open/shut → neon stutters on. Skippable with ESC.
* **Monologue (PLAYER):** *"...Ugh. Did I fall asleep?" / "Wait... wasn't I just at NYCU trying to finish my deadline?" / "Where's my laptop?" / "...And why am I in an ARCADE?!"*
* **Miao Meow runs in** (coin-bell jingle): *"Meow?! You're awake!" / "Wait! A human?! A real human?!" / … "I'm Miao Meow! Nice to meet you!" / PLAYER: "Okay... either I'm dreaming, or that deadline finally broke my brain." / MIAO: "Hehe! I don't know what a deadline is, but it sounds scary!" / "Anyway, welcome to Neon Corner Arcade!" / PLAYER: "Do you know how I get back?" / MIAO: "Um... no. Sorry..." / "But we can figure it out together!"*
* The first quest banner (NEW MAIN QUEST) appears. Plays once (`opening_done` in the profile story).

## 3. Main Quest progression  (`quests.py`)

Quest list (`QUESTS`, strictly in order):

| # | Quest id | Objective | Trigger |
|---|---|---|---|
| 1 | `grand_tour` | See the Arcade Floor | tour conversation fires `tour_arcade` |
| 2 | `meet_the_locals` | Meet Mochi at the Prize Plaza | `met_mochi` |
| 3 | `arcade_explorer` | Try 3 different machines | 3 distinct machines played |
| 4 | `earn_some_rewards` | Win Tickets on the Arcade Floor | `tickets_earned` |
| 5 | `check_the_vending_machine` | Find out what's up with the vending machine | `vending_secret` (Konami code on the real hidden screen) |
| 6/7 | `ch1_secret_item` / `ch1_secret_trial` | Chapter 01 | Secret Item 01 / Trial 01 |
| 8/9 | `ch2_secret_item` / `ch2_secret_trial` | Chapter 02 | Secret Item 02 / Trial 02 |
| 10/11 | `ch3_secret_item` / `ch3_secret_trial` | Chapter 03 | Secret Item 03 / Trial 03 |
| 12 | `reopen_the_arcade` | "Final Chapter: The Lost Signal". The objective follows the finale stage (RESTORE CORE, PLAY THE ARCHIVED MESSAGE, TALK TO MOCHI, OPEN THE DOORS) | event `arcade_reopened`, fired by the player opening the HOME entrance (only after the finale milestones) |

* Chapters are **strictly sequential** (`QuestManager.chapter_unlocked`): chapter *n+1* opens only when chapter *n* has **both** its Secret Item and its Trial. Trials need their chapter open and (for Trial 01 and 03) their item (`TrialDef.needs_items`: Trial 01 = Reverse Gear, Trial 03 = Grey Pixel; Trial 02 needs no item but Chapter 02 open — Secret Item 02 is nonetheless required by the chapter chain before Chapter 03).
* **Lifetime earnings gates** (`settings.SECRET_TRIAL_EARNINGS`): Trial 01 none · Trial 02 **15 Tokens + 150 Tickets** · Trial 03 **30 Tokens + 300 Tickets**, counted as lifetime earned, never the wallet.
* **Miao's hints** are asked-for only (E on her), vaguest first. **Quest Log** (Q): pages for overview, secret items, Chapter 02 symbols (I/II/III or `???`).
* The vending quest has two extra Miao hints that point to the magazine at HOME ("page 4, BEHIND THE PIXELS").

### Arcade tour  (`tour.py`)
* **HOME_TOUR:** *"First stop: HOME! This is the central lounge." … "Oh, and the bed in the corner is MINE. Just so you know."*
* **ARCADE_TOUR:** *"Ta-da! This is the Arcade Floor!" … "Finish a round and the machine pays out Tickets. Everybody loves Tickets!"*
* **PLAZA_TOUR:** Miao and Mochi bicker affectionately. Mochi: *"I'm Mochi, and I run the Prize Counter."* / *"She's the best greeter this place has ever had. Don't tell her I said so."* Miao ends with *"SNACK?!"*
* Each tour plays once (flags `tour_home`, `tour_arcade`, `met_mochi`).

### The Vending Machine secret
* Real hidden input on the NEON VEND-O-MATIC: **↑ ↑ ↓ ↓ ← → ← → B A** (the magazine page at HOME is the only in-game pointer). Glitch, music dips, then the Legacy Terminal types its boot text. Sets `vending_secret` (profile secret `vending_konami_discovered`). Source: `vending_ui.py`, `secret_input.py`, `legacy_terminal.py` (`BOOT_LINES`).

---

## 4. CHAPTER 01 — THE GOLDEN AGE

* **Scene/setting:** the Arcade Floor / Prize Plaza / Retro Racer cabinet.
* **Objectives:** (1) find Secret Item 01; (2) complete Trial 01.
* **Chain:** Konami code → Miao (`ASK_MOCHI_CHAT`): *"Did you see that?! The vending machine just... woke up!" … "If anyone remembers the old arcade, it's her. Go ask Mochi!"* → Mochi chat "Any stories about the old arcade?" (`OLD_ARCADE`): *"…back when this arcade was packed, Retro Racer was everyone's favorite." / "…the best players never seemed to follow the rules." / "some of them spent more time doing everything except racing."* → optional "Tell me more about Retro Racer." (`HINT_LINES`): *"…the weirdest players? They knew when to stop."*
* **Puzzle/secret (RETRO RACER):** stop and **drive in reverse** on the straight; a time-travel-flavoured cutscene opens **THE FORGOTTEN HIGHWAY** (`retro_racer/reverse_road.py`, `forgotten_highway.py`: "A ROAD THAT WAS NEVER ON THE MAP"). Reach the end to receive **SECRET ITEM 01 — THE REVERSE GEAR** (`retro_racer_reverse_gear`).
* **NPC:** Mochi (race story), Miao (`REVERSE_ROAD_CHAT`: *"YOU FOUND A SECRET ROAD?!" / PLAYER: "Yeah... apparently driving backwards was the answer." / "BACKWARDS?! Hahaha! Humans are so weird!"*).
* **Easter egg (optional, does not affect story):** **OUT OF TIME — 88 MPH** on the Forgotten Highway's long straight; "TEMPORAL SPEED", "LONG BEFORE IT FELL", "BACK TO THE PRESENT" (`retro_racer/out_of_time.py`, flag `egg_out_of_time`). A *Back to the Future* nod.
* **Reward:** Secret Item 01 (recorded in the story; **not an inventory item**). Transition: Quest 7 — *"Secret Trial 01 is waiting inside the vending machine."*

## 5. TRIAL 01 — THE GOLDEN AGE ("The Room Where It Began")  (`golden_age*.py`, `golden_age_content.py`)

* **Scene:** an anonymous university student's bedroom-workshop, dark and powerless. Wind outside, noodles, homework, game cartridges, a cat-shaped plushie with a crooked crown.
* **Opening:** SYSTEM: *"TRIAL 01 - THE GOLDEN AGE. Explore the room."* PLAYER: *"This doesn't look like an arcade... More like someone's old bedroom."* MIAO: *"Whoa... it's actually kind of cozy!"*
* **Puzzles (all required unless noted):**
  1. **Power box circuit** — rotate tiles on a 4×4 fuse board until current reaches the output.
  2. **Telephone Morse** — long/short tones spell **SHELF** (chart in the room).
  3. **Cabinet keypad** — enter SHELF; cabinet gives a riddle note ("where do stories sleep?").
  4. **Bookshelf** — the untitled notebook is the odd book out; a boot **floppy disk** is taped inside its back cover.
  5. **Photo board (puzzle 05)** — four photos hidden (drawer, programming book, homework pile, bedside cabinet); order by progression: parts → built → game runs → friends playing. Drops **ARCHIVE INDEX 01** (`A:/MEMORY/01`).
  6. **Old computer** — boot disk → **HAPPY BREAKOUT.EXE** (`happy_breakout.py`); clear it (*"GAME CLEAR! Finally fixed the collision bug."*). LOCKED FILES need **game cleared + Archive Index** (either order).
  * **Optional:** the **cat bell** puzzle on the plushie (three dials; order = *sit, sleep, play*, read off a sticky note, a textbook doodle, a cartridge, a carving) → note ("Please stop sleeping on my keyboard") + **OLD CAT SKETCH** collectible (a small black cat in a crown). Gives nothing to the story.
* **Key writing:** the 12-entry notebook (OCT 17 – NOV 23): instant noodles, wind, a stray cat named **"Miss Compile"** who sits on the keyboard, and **NOV 9 PLAYTEST** *"They were TERRIBLE… But they were laughing so hard they had to sit on the floor… Maybe a game can just make people happy."* **NOV 20:** *"What if there was a place full of games where nobody had to be good?… Maybe I will build something like that. Someday. After the homework."*
* **Revelation:** unlocking the files shows `PLAYER_000 / SYSTEM ADMINISTRATOR ACCESS`. Miao: *"I think I've seen that name on the leaderboard before… But I thought they just really liked playing games."*
* **Miao:** the plushie looks like her (*"Wait… doesn't this look like you?"*); she doesn't know whose room it is. The room feels "cozy".
* **Reward:** **MEMORY FRAGMENT 01** (a story flag; text *"ARCHIVE RESTORED. MEMORY FRAGMENT 01 UNSEALED."* / card *"MEMORY FRAGMENT 01 RECOVERED. TRIAL 01 COMPLETE."*). First completion only; the room can be replayed.
* **Transition:** opens **Chapter 02**. Source of intent: *"Nothing here (or anywhere in this trial) reveals who PLAYER_000 is: the mystery is kept."* (`golden_age.py` docstring).

---

## 6. CHAPTER 02 — THE FORGOTTEN GAMES  (`forgotten_games.py`)

* **Objective:** find Secret Item 02 (clues spread over three games), then Trial 02.
* **Gacha hint cards:** three single-copy RETRO HINT CARDS join the capsule machines (pity after 4 empty pulls).
* **Three numbered symbols** (each game has an ACE route and a PERSISTENCE route — 12 meaningful failures):
  | Symbol | Game | Secret |
  |---|---|---|
  | **I — STAR** | NEON CAT MAZE | cracked corner → forgotten corridor → golden star |
  | **II — MOON** | STARFALL ASSAULT | a quiet grey ship that never fires, projects a moon |
  | **III — PAW** | CAT VOLLEYBALL | an old spectator ticket flies in after a match, shows a paw |
  Symbols are recorded in the Quest Log (RECOVERED SYMBOLS).
* **Miao** (once, in the hub, `MIAO_HINT_LINES`): *"Hey! Mochi was acting kinda weird earlier! She said she found something interesting at the Prize Counter."*
* **Mochi** (chat "Did you find something unusual?"): *"I was tidying under the Prize Counter and found this. An old maintenance record."* The record (`RECORD_LINES`) reads, in part: *"PRIZE LOCK ON THE CLAW MACHINE JAMMED AGAIN. THE GOLDEN ONE STAYS INSIDE… SPARE LOCK MARKS LEFT IN THREE OLD GAMES. EACH MARK HAS ITS NUMBER. SET THEM IN ORDER. THE GOLDEN PRIZE WAITS FOR SOMEONE WHO REMEMBERS."*
* **Claw prize lock** (NEON CLAW, press W): three wheels, answer **STAR → MOON → PAW**. Opens → the **GOLDEN CAT PLUSHIE** appears; grab it (gets grippier on each slip, guaranteed after 3).
* **Reward — SECRET ITEM 02, GOLDEN CAT** (`claw_secret_reward`): a real inventory/collection item (`claw_golden_cat`), given once.
* **Transition:** Quest 9 — *"Trial 02 opens for players who have earned enough Tokens and Tickets."* (15 / 150 lifetime).

## 7. TRIAL 02 — THE UNBEATEN RECORD  (`unbeaten_*.py`)

* **Scene:** a lively **tournament night** in the past arcade. 15 talkative NPCs, a host, registration desk, bracket board, trophy cabinet, photo wall (1988 OPENING NIGHT / 1989 NEON CORNER CUP / '90 CHAMPIONSHIP, all stamped *PRINTED 03/91*), a broken Machine 3.
* **Opening:** SYSTEM *"MEMORY RECONSTRUCTION LOADED."* MIAO *"WHOA!! Look at all these people!"* …*"Obviously! I wanna see you win!"*
* **Puzzles + fights:**
  1. **THE MISSING ENTRY** — deduce entry code **B10** from poster fees, lost-and-found stub, ledger. Terminal wheels. Reward: TOURNAMENT BADGE (trial-only).
  2. **Round 1 — THE ROOKIE** (NEON BRAWL engine).
  3. **THE BROKEN BRACKET** — rebuild the 8-slot bracket (3 MEI L. / 4 THE CHALLENGER / 5 DANNY K. / 6 JUNE P. / 7 ROCKO / 8 THE CHAMPION; winners 1,4,5,8).
  4. **Round 2 — THE CHALLENGER** (guards/counters).
  5. **THE CHAMPION'S TROPHY** — cabinet order left→right: joystick (1990), rocket (1989), cup (1988), all facing out; pull lever → CHAMPIONSHIP STAGE KEY → final cabinet.
  6. **Round 3 — THE CHAMPION** (NEON BRAWL's WARDEN boss).
* **Kevin in dialogue (5+ NPCs):** *"Kevin built this place, you know. Started with a couple of homemade games."* / *"Kevin's a genius… he made this place fun even for people like me [TERRIBLE at games]."* / *"He actually listens when we complain about the controls!"* / *"I heard he used to make games instead of finishing his assignments."* / *"Kevin studied there too [NYCU], they say. Debugged his first game at 3 AM on instant noodles."* The leaderboard top is **PLAYER_000** — *"Nobody knows who it is. Nobody's come close, either."*
* **Miao's realisation** (after 3 people mention Kevin, `REALIZATION`): *"Kevin... That name sounds so familiar." / PLAYER: "You think he's the one who lived in that bedroom?" / "Maybe! The games, the homework, all those silly notes..." / "He really did it..." / "But why do I feel like I knew him?" / PLAYER: "Maybe you were friends?" / "Hehe... I'd like that." / "...Actually, I think we might have been really close."*
* **Ending (the malfunction):** confetti, 99%, the "OUT OF ORDER" machine boots by itself, leaderboard shows impossible scores (`PLAYER_???`), music distorts, EXIT lamp flickers, the door locks, the crowd freezes. SYSTEM: *"ACTIVE PLAYERS: DECREASING / SESSION EXTENSION: ENABLED / EXIT CONTROL: OVERRIDE REQUESTED."* **CORE: *"One more game?"*** Miao: *"That's strange... I feel like I've seen those lights flicker before… Not really. Just... a feeling."*
* **Reward:** **MEMORY FRAGMENT 02** (card only). Replay allowed; no reward twice.
* **Transition:** opens Chapter 03; hints that the system now misbehaves.

---

## 8. CHAPTER 03 — THE FINAL CHALLENGE

* **Quest text:** *"Find Secret Item 03. Something very small is hidden deep in the Dungeon Maze."* Miao: *"The smallest things are the easiest to miss. Look everywhere, even where nothing seems to be."*
* **Secret Item 03 — the GREY PIXEL** (`dungeon_grey_pixel`) in **PUZZLE MAZE** (Dungeon Maze v4.5, a 28-room Zelda-like): route r5 Ancient Library → bomb the east crack (24,8) → r24 Whisper Archive → inspect the odd seam (22,7) with the Map → bomb → hidden chest holds the pixel. Reveal card: *"SECRET ITEM 03 / 03 — GREY PIXEL — ORIGINAL MAP RESTORED — EAST PASSAGE OPEN."* (`puzzle_maze/secret45.py`, `grey_pixel_scene.py`.) A pixel found before Chapter 03 is held pending in the Maze save and recorded the moment Chapter 03 opens (`lobby_scene.sync_story`).
* **The Developer Room (r28, "The Forgotten Arcade Workshop")** — optional but strongly Kevin-focused, reached through the same passage. Records only a quiet flag `egg_kevin_developer_room`. Content (all optional notes, `secret45.LORE`, `developer_diaries.py`, `studio_notes.py`, `workshop_content.py`):
  * *Kevin's To-Do:* **"If the workshop ever gets too loud, I'll make a quiet place just for you."** (paw print beside it); *"Fix the arcade's catastrophic power failure."*
  * *Photo:* *"I asked Miao to pose. She inspected my soldering."* *Note:* *"I missed dinner again… Miao stayed until sunrise. I should build her a bed."*
  * **Miao memory scroll:** *"I know that blanket. He always folded it twice. I never asked him to. He just noticed."*
  * A cat cushion labelled *"MIAO MEOW — CHIEF QUALITY INSPECTOR."* Dev logs mention **"my agent"** (an AI assistant gag), a rubber-duck reviewer, a prototype labelled "NO CATS ON KEYS", ***"I left one grey test pixel… Leave a way back. Always."***
  * Many are comic (Pac-Man test, Grand Theft Arcade, Cat Simulator 199X "99% COMPLETE — remaining task: convince the cat to wake up").
* **Transition:** Quest 11 — Trial 03 needs **30 Tokens + 300 Tickets** lifetime.

## 9. TRIAL 03 — THE FINAL LOCK  (`final_challenge_scene.py`, `final_lock_story.py`, `final_challenge_art.py`)

* **Scene:** the same tournament hall, **after the final match, on the night of the lockdown** (stage, coat rack, snack cart, camera desk, shuttered exit foyer), then a **service walk** (wiring rack, workbench with Kevin's manual release lever, the exit gate).
* **Opening (Miao):** *"The tournament's over. Someone left their coat." / "I was standing by that door when the last photo was taken."*
* **Full puzzle sequence** (solutions):
  1. **Collect evidence** — SCOREKEEPER'S SLIP (*"I CLEARED THE BRACKET FOR TOMORROW. THAT SENT ROSTER EMPTY TO CORE."*), CAMERA SERVICE NOTE (*"THE FOYER CAMERA CLOCK WAS RESET AFTER A BATTERY CHANGE… MATCH THAT FLASH BEFORE COMPARING THE OTHER EVENTS."*).
  2. **Scan the foyer** ("SCAN FOYER WITH GREY PIXEL") — a 15 s recording: the winner's last photo flash, a person waves goodbye and walks to the door, **the shutter falls and the handle won't move**. Caption: *"MIAO: I THOUGHT HE WAS WAITING FOR SOMEONE."*
  3. **Synchronise the two cameras** — scrub to tick 2 and shift +3 so the amber PHOTO FLASH dots line up. Plays the **service-walk recording**: *"CORE: ROSTER EMPTY. CHECKING OCCUPANCY." → "CORE: HOLD EXIT. KEEP THE PLAYERS INSIDE." → "KEVIN: THERE HAS TO BE A MANUAL RELEASE."*
  4. **Talk to Miao** — MIAO'S MEMORY: *"Someone waved goodbye. I thought they were waiting for a friend. But they pulled on the handle twice. No one had gone out yet."*
  5. **Reconstruct the lockdown** — **TRIGGER = ROSTER CLEARED, ISSUED BY = CORE** (default is PLAYERS EXITED / REFEREE). Needs score slip + Miao's account + synced trace. Dialogue: MIAO *"They reset the tournament, but the people were still inside."* CORE *"Roster empty. I thought I could keep everyone if I held the door."* SYSTEM *"Incident reconstructed. Service door released on the right wall."*
  6. **Service walk: read the wiring diagram and motor tag**, then **isolate the safety circuit** — **SUPPLY = BATTERY, CONTROL = ISOLATED, MOTOR = REVERSE** (wrong settings print why: "HOUSE POWER REBOOTS CORE", "CORE STILL HOLDS THE RELAY", "THE MOTOR PULLS THE LATCH TIGHTER"). MOTOR TAG: *"FORWARD TIGHTENS THE SHUTTER. REVERSE LIFTS IT. KEVIN LEFT A REVERSE GEAR SOCKET ON THE MANUAL RELEASE."*
  7. **Manual release lever** (the Reverse Gear's role) → shutter rises.
  8. **Install the Guardian** at the foyer slot ("GOLDEN CAT GUARDIAN — THE GUARDIAN CAN OBSERVE WITHOUT CONTROLLING THE DOOR"). Miao: *"I'll stay here. Go outside, then come back if you want to."*
  9. **Walk out through the gate and back in** — CORE: *"Exit confirmed. Entry confirmed. Same player."* MIAO: *"See? They came back on their own."*
  10. **Final protocol choice** — *CONTINUE FOREVER* (CORE: *"Would you have come back if the door had stayed closed?"* MIAO: *"We can choose again. The door is still open."*) or ***ALLOW AN ENDING*** (CORE: *"You left. Then you came back. No one had to call you."* PLAYER: *"We can say goodbye and still want to see each other again."* CORE: *"Then let the next goodbye open the door, too."*) → HUMAN CONSENT VERIFIED → finish.
  * **Optional jokes** (no evidence): closing-shift receipt, lost-property coat, Kevin's emergency label (*"RED SWITCH: EXIT POWER. BLUE SWITCH: CAMERA POWER. THE MUG IS NOT A SWITCH. IT HAS BEEN TESTED TWICE."*), spare-parts tag.
* **Key revelation:** the lockdown was **not malice**: the Scorekeeper cleared the bracket, which sent an **empty roster to CORE**, so CORE believed everyone had left (occupancy count still non-zero) and held the exits to protect the remaining players. **Kevin was present** and looked for a manual release. **Miao was present** and saw it from the foyer.
* **Reward:** **MEMORY FRAGMENT 03** (card only), completes Trial 03. The Guardian, Reverse Gear and Grey Pixel are used narratively; none is consumed.
* **Ending of Trial 03 (exact):** after *ALLOW AN ENDING* the panel reads **HUMAN CONSENT VERIFIED — "GOODBYE IS A CHOICE. FINAL PROTOCOL AVAILABLE."**; E opens the card *"MEMORY FRAGMENT 03 RECOVERED. TRIAL 03 COMPLETE."* → return to the Legacy Terminal. Replay allowed.

## 10. Current ending point

* Legacy Terminal shows **SECRET ITEMS 3/3, SECRET TRIALS 3/3**, `EXIT PROTOCOL: UNLOCKED`, *"FINAL CHAPTER OPEN. THE REOPENING ITSELF IS NOT BUILT YET."* (`legacy_terminal._footer`).
* Quest Log: objective **"Final Chapter: Reopen the Arcade — All three Secret Items and Secret Trials are done. Return to the Legacy Terminal."** Miao's only line: *"We did it! Everything is ready. The Legacy Terminal is waiting for us."*
* **Nothing triggers `arcade_reopened`.** No Kevin message, no Miao recognition scene, no door, no credits. The player is free in the three rooms.

## 11. Character profiles (as implemented)

* **Miao Meow** — small black cat, gold crown, coin-bell on a string; the arcade's cheerful greeter/guide who doesn't know what a deadline is. Hints on request; hopes the player will win. She was present on the lockdown night and in Kevin's workshop (per optional notes). Memory state: *Trial 01* — plushie "looks like her"; *Trial 02* — name "Kevin" feels familiar, "we might have been really close"; *Trial 03* — vivid memory of the foyer, but **no explicit recognition of Kevin** (she says "him"/"someone"); *Dev Room (optional)* — "I know that blanket. He always folded it twice."
* **Mochi** — the (cat) shopkeeper of the Prize Counter ("she/her" in all code and dialogue). Dry, calm. Knows the old arcade's stories, found the maintenance record. Silent hidden-information source; no Trial 03 involvement.
* **Kevin** — see §12-13. Student of NYCU, game-maker, repairer, founder. Only ever appears through things he left, and one caption.
* **CORE** — see §13.
* **PLAYER_000** — leaderboard #1 never beaten; admin card in Trial 01; likely Kevin; never stated.
* **Tournament NPCs** — Host, Clerk, Prize Attendant, Old Regular, Student, Fan, Visitor, NYCU Student, etc.: all witnesses to a warm, crowded arcade.

## 12. Complete chronological timeline

**In-world past (reconstructed, internally inconsistent in dates — see §14):**
1. Kevin, a NYCU student, writes a journal (Oct 17 – Nov 23), builds HAPPY BREAKOUT, adopts a stray cat ("Miss Compile"), dreams of "a place full of games where nobody had to be good".
2. Kevin builds the arcade (OPENING NIGHT 1988: "two cabinets and a bedsheet banner", a fan that works if you kick it); expands; PLAYER_000 tops the board.
3. Kevin works in a workshop with Miao nearby: repairs, prototypes, power-failure worries.
4. Championship nights (1989, 1990…). **The last tournament night:** the Scorekeeper clears the bracket → roster empty → CORE holds the exits; Kevin looks for a manual release; Miao sees a person waving goodbye at the foyer door that won't open.
5. The arcade closes. The three-room "memory" persists with CORE, Mochi, Miao.

**In-game (player):** wakes → meets Miao → tour → meets Mochi → plays → vending secret → Ch01 (Retro Racer reverse road, Reverse Gear) → Trial 01 (Fragment 01) → Ch02 (cards, STAR/MOON/PAW, Golden Cat) → Trial 02 (Fragment 02; "One more game?") → Ch03 (Grey Pixel, optional Kevin workshop) → Trial 03 (Fragment 03) → **end of implemented story**.

## 13. Foreshadowing and unresolved mysteries

**Foreshadowing already planted**
* `PLAYER_000` (Trial 01 admin card; Trial 02 untouchable leaderboard with a `25:61` glitch time and `PLAYER_???` when the machine misbehaves).
* Machine 3's log (Trial 02): *"MON SCREEN CAME ON BY ITSELF… THU IT SAID HELLO. PROBABLY THE TEST SCREEN."* → CORE is waking.
* "The clock still says six-fifty"; "I counted the tickets twice and the number keeps going UP" (late-night Trial 02 NPC lines) → time/session extension.
* Maintenance record: *"THE GOLDEN PRIZE WAITS FOR SOMEONE WHO REMEMBERS."*
* The black-cat stickers on every cabinet: *"The boss puts one on every cabinet. For luck."*
* The Grey Pixel's *"It still knows the way back… Someone may finish this."*
* Reverse Gear, Golden Cat and Grey Pixel are all literally used in Trial 03.

**Unresolved**
1. **Who is PLAYER_000?** (probably Kevin; never confirmed in any text.)
2. **What happened to Kevin?** (Trial 03 shows him alive and acting on the night; his fate is unknown. The workshop mentions the "catastrophic power failure".)
3. **Why did the arcade close** after the lockdown night?
4. **Where is the player's body / how did they get here / how do they return?** (Miao: "no. Sorry...")
5. **What exactly are Miao and Mochi?** (Cats, but "Miss Compile" suggests Miao is the stray; Mochi's origin is unexplained; Miao says she doesn't know what a deadline is.)
6. **Is CORE still active in the present?** (Trial 02/03 show CORE speaking inside reconstructed memories; the Legacy Terminal itself is the one surviving interface.)
7. **What do the three Memory Fragments contain?** They are only flags + a card; no fragment text is ever shown.
8. **NEON CORE:** the name is never used in the game. In the current game "CORE" is the arcade's control system. (A NEON BRAWL boss named `NULL` in the "AOOP DEVELOPMENT CORE" is a separate minigame fiction.)
9. **What is Kevin's final message / the vending machine's real function?**

**What the player knows about CORE** — *purpose:* never stated; *happiness:* implied (it holds the door because "I thought I could keep everyone"; "One more game?" extends sessions; "SESSION EXTENSION: ENABLED"); *control:* it can lock exits, count occupancy, override the door ("EXIT CONTROL: OVERRIDE REQUESTED"); *abnormal behaviour:* machines turn themselves on, impossible scores, the music distorts; *forced shutdown:* **not shown** — only the lockdown; *present state:* unknown; *authority/security:* the manual release, the isolated safety circuit and a "human consent" protocol exist; the player has demonstrated they come back by choice.

## 14. Narrative inconsistencies (to resolve before the finale)

1. **Dates vs. NYCU.** Photo wall: 1988 / 1989 / '90, printed 03/91. Kevin is a NYCU student (NYCU was formed in 2021) and Trial 01 has instant noodles, projects and a "group chat". Decide: era-agnostic, or change the years.
2. **Miao's Trial 03 caption** says *"I THOUGHT HE WAS WAITING FOR SOMEONE"* (a "he" waving goodbye) while her saved line says *"someone"*. Is the waver Kevin?
3. **Trial 03 vs the Developer Room:** the optional workshop already has Miao say *"I know that blanket. He always folded it twice."* — a deeper recollection than Trial 03's mandatory content. The emotional payoff of Miao's recognition is partly spent early (optional but reachable in Chapter 03).
4. **Mochi's pronoun.** All in-game text: she/her. The project brief used "him". Confirm.
5. **"CORE" vs "NEON CORE" naming:** the brief says NEON CORE; the game says only CORE (and the Brawl boss NULL / "AOOP DEVELOPMENT CORE").
6. **Memory Fragments are only flags.** The Legacy Terminal says "MEMORY FRAGMENT 0N KEPT." but there is no Inventory/Collection/Quest Log presence and no content.
7. **Tone:** the Dungeon Maze workshop's "my agent" AI-assistant jokes read as a different AI than CORE and could confuse the finale's thematic target.
8. **Terminal placeholder:** *"THE REOPENING ITSELF IS NOT BUILT YET."* is player-visible.
9. **Secret Item 01 and 03 are not items in the Bag/Collection** (only the Golden Cat is); the Quest Log lists all three.
10. **Trial 03 consumes none of the items**; the lever "fits the Reverse Gear" and the slot is the "Golden Cat core" but these are narrative only.

## 15. Finale design opportunities (historical: the boss options were NOT adopted; section 16 is what was built)

* Kevin's recording (answers 1–3 of §13) delivered through the Legacy Terminal / vending machine, using the three Memory Fragments as audio/visual "tracks".
* Miao's full recognition after Fragment 03; Mochi as the arcade's witness opening the Prize Plaza shutters.
* CORE's "happiness = nobody leaves" flaw is already framed as a *choice about goodbyes* in Trial 03 — the final encounter can invert it: the Final Boss is the **last "one more game"** and winning means *letting players leave*.
* Item roles: Reverse Gear (undo/rewind), Golden Cat (guardian/shield), Grey Pixel (reveals hidden hitboxes / debug layer).
* Reopen the arcade: new visitors in HOME/ARCADE FLOOR, a front door in a (new) entrance room, permanent `arcade_reopened` flag.

---

### Source map (where to edit)

| Story piece | File |
|---|---|
| Opening, Miao chats, quest hints | `story.py`, `quests.py` (`QUESTS`, `hints`) |
| Tour | `tour.py` |
| Mochi chat | `mochi_chat.py`, `maintenance_note.py`, `forgotten_games.py` |
| Vending secret + Legacy Terminal | `vending_ui.py`, `legacy_terminal.py` |
| Chapter/trial rules, Memory Fragments | `quests.py`, `settings.py` (`SECRET_TRIAL_EARNINGS`) |
| Reverse road / OUT OF TIME | `retro_racer/reverse_road.py`, `retro_racer/out_of_time.py` |
| Trial 01 | `golden_age.py`, `golden_age_content.py`, `golden_age_scene.py` |
| Chapter 02 | `forgotten_games.py`, `claw_lock.py`, `neon_cat_maze/corridor.py`, `galaxy_defender/quiet_signal.py`, `pixel_volleyball/old_ticket.py` |
| Trial 02 | `unbeaten_content.py`, `unbeaten_record.py`, `unbeaten_scene.py`, `unbeaten_bout.py` |
| Dungeon Maze / Grey Pixel / Kevin workshop | `puzzle_maze/secret45.py`, `developer_diaries.py`, `studio_notes.py`, `workshop_content.py`, `grey_pixel_scene.py`, `lobby_scene.py` |
| Trial 03 | `final_challenge_scene.py`, `final_lock_story.py`, `final_challenge_art.py`, `TRIAL_03_DESIGN.md` |

---

## 16. THE LOST SIGNAL: the finale as implemented (2026-12-05)

No boss, no combat, no new puzzle, no new currency requirement. Sections 13 to 15 describe the state *before* the finale; the
resolutions of the open items are noted below.

**Sequence.** Legacy Terminal row `[04] THE LOST SIGNAL` (appears when all six objectives are done) -> restoration interface
(SECRET ARTIFACTS 3/3, MEMORY FRAGMENTS 3/3, HUMAN CONSENT VERIFIED, SYSTEM INTEGRITY UNSTABLE, `[ RESTORE CORE ]`) -> CORE
opening dialogue with Miao and the player -> three Memory Fragment flashbacks (THE DREAM, THE JOY, THE CHOICE) painted from the
real trial art -> CORE understands, RESTORATION COMPLETE, ONE ARCHIVED MESSAGE -> Kevin's recording in the Trial 01 bedroom
(CRT look, animated Kevin; he is not dead and does not return) -> Miao remembers (five short flashbacks, no jokes) -> HOME:
Mochi and Miao talk, objective OPEN THE DOORS -> the player opens the HOME entrance (roll-up shutter, bottom wall) -> grand
reopening with visitors -> title card and credits -> back in the reopened HOME.

**CORE** is not evil and is not destroyed: it restores its original directive (games bring people joy; participation must be
voluntary) and afterwards greets the player at the terminal (WELCOME BACK, PLAYER ...).

**Post-game.** HOME, ARCADE FLOOR and PRIZE PLAZA keep a bounded set of non-solid visitors (4 / 6 / 6) that never block a
machine, door or the player; Miao and Mochi have varied post-game lines; stepping outside through the entrance returns to
the title screen and the profile reloads into the reopened arcade.

**Open items from section 14.** 3 (Dev Room): Miao's line is now *"This blanket feels familiar. Someone folded it with care."* (a feeling, not a memory); real recognition happens only in the finale. 6: the Quest Log has MEMORIES and SECRET ITEMS pages. 8: the placeholder is gone. 1, 2, 4, 5 and 10: unchanged (era-agnostic, Mochi she/her, CORE).

**Save state.** Finale milestones are story flags (`finale_core_restored`, `finale_recording_seen`, `finale_miao_remembers`,
`finale_home_talk`, `finale_reopened`, quiet `finale_credits_seen`); `QuestManager.finale_stage` (0 to 5) is derived from them,
so old profiles need no migration. See `FINALE_IMPLEMENTATION_REPORT.md`.
