> **SUPERSEDED (2026-12-05).** The boss proposals below (A, B, C and any "final boss" wording) were design options only and were
> NOT adopted. The finale was implemented as a non-combat story sequence, THE LOST SIGNAL: no boss, no combat, no new puzzle and
> no new currency requirement. See `FINALE_IMPLEMENTATION_REPORT.md` for what was built; nothing in this file is required by the game.

# FINALE DESIGN NOTES (readiness review — nothing here is implemented)

> Written 2026-12-05 against `main` @ `37b4cdc`. **No boss, ending, door, credits or Kevin recording has been built.**
> Everything under "Proposal" is a proposal awaiting approval. See `STORY_BIBLE_CURRENT.md` for what exists.

---

## 1. Where the story stands after Trial 03

**Resolved (as far as the player can tell)**
* The lockdown on the night of the last tournament: the Scorekeeper cleared the bracket → *empty roster sent to CORE* → CORE issued **HOLD EXIT** while people were still inside; Kevin searched for a manual release; Miao watched from the foyer.
* The player demonstrates, by walking out and back in, that people can leave **and** return freely. CORE: *"Exit confirmed. Entry confirmed. Same player."* Player consent unlocks the *final protocol*.

**Unresolved (finale must answer or deliberately leave open)**
1. Is CORE still running in the present, and what is it *now*? (Only seen inside reconstructed memories + the Legacy Terminal.)
2. Why did the arcade close? Trial 03 explains one lockdown, not a permanent closing.
3. Kevin's fate and his final personal message (nothing in the code contains it).
4. Miao's complete recognition of Kevin (her memories are fragments; the Dev Room line "I know that blanket" is the strongest).
5. Who/what is Mochi in this memory? Who is the player and how do they leave?
6. What the three **Memory Fragments** are. They are boolean flags only (`memory_fragment_01..03`); they have no content and no UI.
7. Who is `PLAYER_000`?
8. The pending quest `reopen_the_arcade` + event `arcade_reopened` (no listener beyond marking the quest done).

**What authority does the player have after six objectives?** Mechanically: `QuestManager.finale_unlocked == True`, `exit_status()` unlocked, Legacy Terminal footer "FINAL CHAPTER OPEN". Narratively: the **Human Consent** protocol (Trial 03 panel: *"GOODBYE IS A CHOICE. FINAL PROTOCOL AVAILABLE."*) — *the player* is the authority that CORE accepts for opening the door, not Kevin, not Miao. That is the hook the finale should use.

**Is NEON CORE still active?** The game never says. The cleanest reading, consistent with the existing texts: CORE persists as the Legacy System itself (*"THE ARCADE REMEMBERS"*), and its last standing instruction is HOLD EXIT / SESSION EXTENSION. Everything the player did in Trials 02–03 is a demonstration that this instruction is mistaken.

## 2. Existing systems the finale can reuse

| Need | Existing system | Notes |
|---|---|---|
| Real-time combat | **NEON BRAWL** (`neon_brawl/model.py`, `ai.py`, `data.py`) wrapped for Trial 02 by `arcade_lobby/unbeaten_bout.py` (`TournamentBout`, `TournamentFighter`, `TournamentBrawl`, `TournamentBoutScene`) | Player: move/J light/K heavy/L jump/U special/I dodge. Enemies and bosses with `BossBrain` patterns: `WARDEN` (charge/slam/barrage/wave), `RELAY` (dash/pulse/guard/orb/summon), **`NULL`** (3 phases: orb/barrage/wave/teleport/laser/strike/summon; phase 3 at 20 % HP with 0.8 defense). One opponent, one arena, result card (RETRY/BACK) already built and tested. |
| Projectiles, waves, boss bolts | **STARFALL ASSAULT** (`galaxy_defender/model.py`: `Bolt`, `Enemy`, `Boss`, `Run._boss_bolt`, `_enemy_volley`, `PowerUp`) | Self-contained 2-D shooter on 800×600 `full_resolution` scenes; boss already enrages. |
| Movement + collision in the hub | `Player` avatar + scene `solids` lists (every trial scene) | Trial 03 shows two-room walking, door fades, `Spot`/`Station` prompts. |
| Dialogue with portraits | `story_dialogue.StoryDialogue`, `Line`, `register_speaker` (CORE already has a red glitch-blip speaker) | |
| Scripted cutscenes | `story.Timeline` (named events on one clock; skippable) and `final_challenge_art.draw_memory` (two-camera replay with captions) | The opening and Trial 02's ending are built the same way (`unbeaten_scene` script of `("say"|"do"|"wait")`). |
| Puzzle panels | `golden_age_ui.nav`, `ConfirmPanel`, `CompletePanel`; Trial 03's option-wheel panels | Re-usable for a "logic fix" encounter. |
| Persistence | `QuestManager.state` (flags, stats, `trial_progress`); `PlayerProfile.set_story`; `Notification` banners; `Q` Quest Log | New flags are cheap; old saves need no migration (state is derived). |
| Sound / music | `audio_manager`, `audio_synth.py` (generated), `music_id` per scene, `music_duck` | A new "final" theme would be generated, not recorded. |
| Daily/economy | untouched by trials | Finale must not pay/charge Tokens or Tickets (Trial rules). |

**Not reusable / missing:** a front-door room, new-visitor NPC population, an ending/credits scene, a Kevin-recording player, content for the Memory Fragments, an inventory/collection presence for Secret Items 01/03 and Fragments, any "post-game" state flag, replayable-trial index UI beyond the terminal.

## 3. Meaningful mechanical roles for the three Secret Items and Fragments

| Item | Existing narrative role | Possible mechanical role in the finale (proposal) |
|---|---|---|
| **Reverse Gear** (01) | Trial 03 lever: REVERSE lifts the shutter | **Rewind**: once per phase, reverse CORE's last attack/state (undo a lock). In a brawl: a charged "reverse" counter that returns projectiles. |
| **Golden Cat** (02) | Trial 03 "Guardian" that observes without controlling the door | **Guardian shield / witness**: a protective aura that stops CORE's "hold" effects (immobilise, door-lock) from being applied. |
| **Grey Pixel** (03) | Trial 03 foyer scan; "debug layer"; "still knows the way back" | **Debug vision**: reveals CORE's real hit-boxes/hidden weak point; marks a safe path ("way back"). |
| **Memory Fragment 01** (Kevin's dream: "a place where nobody had to be good") | none yet | restores **the cabinets' fun**: disables "must win" scoring; arena fills with friendly attract-mode sprites. |
| **Memory Fragment 02** (the people and the tournament) | none yet | restores **the crowd**: allies/NPC cheers, heals, or a "crowd roar" ultimate. |
| **Memory Fragment 03** (the night of the lockdown) | none yet | restores **the exits**: unlocks the door/exit mechanic that ends the fight. |

These are proposals; today nothing consumes or checks any of the six (`FinalChallengeScene` never reads the inventory).

## 4. Three final-encounter proposals

All three keep these story beats: CORE is **not** evil — its goal was "keep everyone together and happy"; its error is *confusing staying with happiness*; the player's authority is **consent**; the end is the door opening because someone says goodbye *and* returns.

### A. Traditional multi-phase arcade boss ("ONE MORE GAME")

* **Gameplay.** Boss arena in the Legacy System: reuse the NEON BRAWL engine (side-view, J/K/L/U/I) with a new boss `CORE` built on `BossBrain`. HUD shows CORE's "SESSION TIMER".
* **Phases.** (1) **WELCOME BACK** (100–66 %): patterns from `RELAY` (dash/pulse/guard/orb) — the arcade "hosts" the player. (2) **SESSION EXTENSION** (66–33 %): adds `summon` (looping cabinets), `laser`, a "HOLD EXIT" lock that pins movement until you land a heavy hit. (3) **EXIT CONTROL OVERRIDE** (33–0 %): `NULL`'s teleport/strike/laser set; defence 0.8; item abilities (Reverse Gear parry, Guardian shield, Grey Pixel weak-point reveal) are required to break it. Defeat = CORE "powers down" instead of dying: *"Would you stay if I let go?"*
* **Story integration.** Fragments unlock one phase-skip each (restored memories weaken that pattern). Kevin's recording plays at the end as a victory scene.
* **Implementation work.** New boss data (`ENEMIES`, `BOSS_PATTERNS`, art) + new `TournamentBout` subclass with phase scripting and item abilities (≈ 3–4 days); tuning; cutscene + save flags.
* **Reusable.** `unbeaten_bout.py`, `neon_brawl/ai.py`, `StoryDialogue`, `CompletePanel`, `unbeaten_testing.HallDriver.fight` (bot) for automated tests.
* **Difficulty.** Medium-high; reuses fighter feel the player already learned in Trial 02. Needs an assist/easy retry (fight can be retried from the checkpoint at each phase — Trial 02 bouts already have RETRY).
* **Performance.** Low (single bout, existing renderer at 400×300 logic res).
* **Duration.** 8–12 min (plus 3–5 min cutscene).
* **Pros.** Most "genuine boss" feel with least new tech; matches the "final boss" request; testable with the existing bot.
* **Cons.** Risks making CORE a conventional villain (tone clash with "misguided, not evil"); story ideas (consent, goodbye) get expressed by cutscene rather than play.

### B. Hybrid action + puzzle encounter ("THE LAST DOOR")  — **recommended**

* **Gameplay.** A single arena (the exit foyer from Trial 03, expanded). CORE attacks with **door/lock mechanics** (HOLD EXIT shutters, "SESSION" bullet patterns reusing STARFALL's `Bolt` model, summoned "one more game" cabinets). The player cannot kill CORE; each round the player must **solve a short logic fix** that disables one of CORE's flawed rules (three rules, one per Secret Item/Fragment), then survive a short attack pattern, repeated for 3 rounds + a final consent choice.
  * Round 1 — *"A closed door is a kept promise"* (Fragment 01 / Reverse Gear): dodge patterns while rewinding the door rule (Reverse Gear: reverse the shutter sequence in a timed panel like Trial 03's `route`).
  * Round 2 — *"More players = more happiness"* (Fragment 02 / Golden Cat): protect the crowd (shield mechanic) while setting the Occupancy counter honestly (reuse the Roster/Occupancy evidence idea).
  * Round 3 — *"Nobody leaves = nobody is lost"* (Fragment 03 / Grey Pixel): use debug vision to find the one safe tile / hidden lever; walk **out through the gate and back in** (Trial 03's exit check) *during* the attack.
  * Finale: the **consent choice** (reused `choice` panel) — the player allows an ending.
* **Boss phases.** 3 rounds, each "attack → fix → rule disabled", then CORE yields (no HP bar, a "FLAW METER").
* **Story integration.** Directly dramatises the happiness/freedom message and uses the exact verbs of Trial 03 (reverse, guardian, exit, come back). Kevin's recording unlocks after round 3. Miao fully remembers at the consent step; Mochi opens the Prize Plaza shutters (new).
* **Implementation work.** New scene `FinalCoreScene` (like `FinalChallengeScene`): movement + simple projectile module (reuse `Bolt` maths, ≈ 150 lines), 3 panel puzzles built from Trial 03's option-wheel handler, art for the arena (reuse `final_challenge_art` palette), flags, and tests (≈ 5–7 days).
* **Reusable.** `FinalChallengeScene` structure (rooms, Spots, panels, film), `golden_age_ui.nav`, `galaxy_defender.model.Bolt`, `story.Timeline`, `StoryDialogue`, `CompletePanel`.
* **Difficulty.** Medium; skill + reading. Fail = restart the current round only; assist option can slow bullets.
* **Performance.** Low (hub-resolution 400×300 scene, ≤ 40 projectiles).
* **Duration.** 12–18 min.
* **Pros.** Best story fit and best use of previous trials/items; CORE stays tragic, not evil; moderate risk; testable by scripted driver like Trial 03.
* **Cons.** New projectile/arena code means new bugs; needs careful tuning so action doesn't overshadow the logic; puzzles must stay fair and deducible.

### C. Narrative boss encounter ("THE FLAW IN THE LOGIC")

* **Gameplay.** A dialogue/choice encounter. CORE states its rules ("Players inside = happy", "Closed door = safe", "More games = more joy") on screen; the player answers by *presenting evidence* (items/fragments/notes) and playing three tiny arcade minigames (reused: Cat Maze corner, Starfall quiet ship, Volleyball ticket) whose results contradict the rule. CORE's "confidence" meter drops.
* **Phases.** 3 contradictions + a closing monologue; no combat.
* **Story integration.** Strongest thematic purity; Kevin's message delivered inside the last contradiction; Miao and Mochi each testify.
* **Implementation work.** A single dialogue/evidence UI (extend Trial 03 `notes` panel and Trial 02's evidence tab) plus 3 short scripted scenes (≈ 3–4 days).
* **Reusable.** `StoryDialogue`, evidence panels (Trial 02/03), minigame scenes, `CompletePanel`.
* **Difficulty.** Low-medium (deduction only).
* **Performance.** Negligible.
* **Duration.** 6–10 min.
* **Pros.** Cheap, safe, perfectly on-theme.
* **Cons.** Does **not** meet "genuine final boss, not just another password or long cutscene" — it risks being exactly that.

## 5. Recommendation

**Proposal B (hybrid action + puzzle).** Reasons grounded in the codebase:
1. Trial 03 already built the exact two-room scene scaffold, option-wheel panels, door/gate verification and consent choice that B needs; only the arena actions and a small projectile module are new.
2. STARFALL's `Bolt` model is small and independent; no need to fold in the whole NEON BRAWL engine (which assumes fighters, health bars, 800×600 renderer paths).
3. It dramatises "happiness vs freedom": the *weapon* is understanding a rule, the *victory* is consent, and the Secret Items finally have a mechanical meaning.
4. It keeps CORE a misguided guardian, and keeps the test strategy (scripted real-key driver + headless screenshots) the same as for Trials 02–03.
5. If B runs over budget, **A** is the fallback (existing boss engine); **C** works as the epilogue after A or B but is too light as the fight itself.

**No boss mechanics will be added until you approve a direction.**

## 6. Ending readiness — what exists, what is missing

| Later feature | Existing support | Missing |
|---|---|---|
| **Kevin's final recording** | `StoryDialogue`, `Timeline`, `draw_memory` (2-camera replay with captions), `CompletePanel`, `register_speaker` (a `KEVIN` speaker is trivial to add) | Recording content; a "playback" scene; where Fragments are *stored/shown*; Kevin portrait/voice blip |
| **Miao recovers her memories** | `MiaoBrain` states/scripts (`brain.script_walk`, `release`), `story.StoryDirector.open_dialogue`, `Tour` for one-off Miao conversations after a flag | New dialogue + a persisted "recognised" flag; her hub dialogue after the finale (`talk_to_miao` uses quest hints only; a post-game table is needed) |
| **Player's final decision** | Trial 03 `choice` + `consent` panels; `ConfirmPanel` | Final-choice semantics (e.g. "stay / go home / reopen") and consequences |
| **Restoring arcade control** | `FINALE_EVENT = "arcade_reopened"` already wired to `reopen_the_arcade`; `local_session` has a no-op `arcade_reopened` handler | The event is fired by nothing; no CORE state flag; no door/lighting change |
| **Opening the main entrance** | HOME has a window, `RoomExit` links | **No entrance room or door exists.** Needs a new room (or a modified HOME wall), art and a `RoomExit` unlocked by the flag |
| **New visitors entering** | Trial 02's 15-NPC crowd (`unbeaten_scene` NPC system with skins, poses, phase-specific talk) and the hub `Companion` cats | The hub has no NPC population system; port of the crowd NPCs to the three rooms + spawning rules |
| **Permanent reopened state** | Story state is derived from owned/flags; no migration needed; `ambience`/room lighting hooks exist (`ambience.set_mix`, `arcade_style` palettes) | A post-game flag and per-room dressing: lights, music (`music_id`), banners |
| **Post-game free exploration** | The hub already is free exploration; Quest Log shows `active None` when all quests complete | A post-game quest/state ("Reopened"); a Miao/Mochi post-game dialogue pool |
| **Replaying previous trials and minigames** | Legacy Terminal replays all three trials (done = replayable, no extra rewards); minigames always replayable | Possibly a "Trial 04 / archive" entry and a replay gallery |
| **Credits / ending** | `Timeline`, `draw_memory`-style slide drawing, `audio_synth` | A credits scene and its data; a title-screen post-game option |

**Technical cautions for implementation**
* Any new flag must be written through `QuestManager.handle`/`state` and be idempotent (the rules in `quests.py` for once-only items and fragments are the pattern).
* The finale must not move the wallet (Trial rule) nor un-complete any trial; replay of trials must still pay nothing.
* Memory Fragments need an `ItemDefinition`-style or Quest Log presence if they are to be "restored" visually (currently only `Legacy Terminal: MEMORY FRAGMENT 0N KEPT.`).
* Add the finale to `verify_main_story` / `verify_endgame` as one more real-key stage.

## 7. Open questions for the team (need decisions before building)

1. Is Kevin's final message **a recording left for the player**, or **live** (CORE relaying it)? The current text suggests CORE held the door *because* Kevin was inside — which is the tragic reading.
2. What does it mean to **"reopen"**: a new entrance room, or the three rooms gaining a door and visitors?
3. Does the player **leave** the arcade at the end (return to NYCU), or does it stay a place they can visit?
4. Mochi's pronoun and role (she/her in the game; the brief says "him").
5. CORE's name: keep "CORE" or introduce "NEON CORE" (e.g. as the full system name on the final screen)?
6. Should the Developer Room's Miao line (*"I know that blanket"*) stay optional, or become part of Fragment 03?
