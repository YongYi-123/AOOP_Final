# THE LOST SIGNAL: Finale Implementation Report

Date: 2026-12-05. Status: implemented, **uncommitted, unpushed**. No final boss, no combat, no new puzzle, no new currency
requirement. `FINALE_DESIGN_NOTES.md` and the PRE_FINALE report are marked superseded: no document says a boss is required.

## 1. Story sequence (all implemented)
1. **Unlock.** Three Secret Items + three Secret Trials (so three Memory Fragments; Trial 03's HUMAN CONSENT counts). The Legacy Terminal gains row `[04] THE LOST SIGNAL`; the restoration page shows SECRET ARTIFACTS 3/3, MEMORY FRAGMENTS 3/3, HUMAN CONSENT VERIFIED, SYSTEM INTEGRITY UNSTABLE, ORIGINAL DIRECTIVE RECOVERABLE, `[ RESTORE CORE ]`, ONE ARCHIVED MESSAGE DETECTED.
2. **CORE restoration**: exact Miao / Player / CORE dialogue (`finale_script.py`).
3. **Three flashbacks**: THE DREAM, THE JOY, THE CHOICE, composed from the real Trial 01/02/03 art.
4. **CORE understands**: RESTORATION COMPLETE panel, then the archived message.
5. **Kevin's recording** in the Trial 01 bedroom: animated Kevin sprite, CRT overlay, REC counter. Kevin is not dead and does not return.
6. **Miao remembers**: five flashbacks, no jokes or popups.
7. **HOME**: Mochi and Miao talk by the entrance; objective OPEN THE DOORS.
8. **Grand reopening**: the player opens the HOME entrance (a roll-up shutter in the bottom wall) and chooses OPEN THE DOORS / NOT YET; visitors walk in.
9. **Title card and credits** (cast, course, repository contributors taken from `git log`; no invented roles), then back in the reopened HOME, never the main menu.
10. **Post-game world**: bounded non-solid visitors (HOME 4, ARCADE FLOOR 6, PRIZE PLAZA 6), new Miao / Mochi / CORE lines, and a voluntary STEP OUTSIDE that returns to the title screen with the profile preserved.

## 2. Code map
| File | Role |
| --- | --- |
| `finale_script.py` (new) | all player-facing text, speakers CORE / KEVIN / VISITOR |
| `finale_art.py` (new) | Kevin, recording look, memory painters, terminal art, entrance sprite, visitor sheet |
| `finale_scene.py` (new) | `CineScene` (generator engine with skip), `LostSignalScene`, `ChoiceScene`, `ReopeningScene`, `EndingScene` |
| `finale_terminal.py` (new) | restoration page by stage; replay options afterwards |
| `finale_flow.py` (new) | `EntranceDoor`, `FinaleMochi`, `FinaleDirector`, `go_home` |
| `visitors.py` (new) | `Visitor`, `VisitorCrowd`, per-room casts |
| `quests.py`, `story.py`, `quest_ui.py`, `legacy_terminal.py`, `room_scene.py`, `home_room.py`, `prize_plaza.py`, `scene_base.py`, `game.py` | wiring (finale stage, anchors, crowd, Quest Log pages, `SceneManager.reset`, `Game.return_to_title`) |
| `puzzle_maze/secret45.py` | Dev Room Miao line softened (a feeling, not a memory) so the finale's recognition is not spent early |
| `final_challenge_scene.py`, `test_final_lock.py` | earlier fix (TAB notes) from the pre-finale audit |

## 3. Save state and old profiles
Milestones are story flags in `Profile.story` (`finale_core_restored`, `finale_recording_seen`, `finale_miao_remembers`, `finale_home_talk`, `finale_reopened`, quiet `finale_credits_seen`). `QuestManager.finale_stage` (0 locked, 1 restore, 2 message waiting, 3 Mochi waits, 4 doors ready, 5 open) is **derived**, so old profiles that already finished the six objectives simply see the finale; nothing needs migrating. Milestones are guarded to be ordered, ignored until the finale is unlocked, never pay Tokens or Tickets, and replaying a trial, the message or the restoration changes nothing saved. Quitting mid-scene resumes at the last saved checkpoint (CORE restored -> "PLAY ARCHIVED MESSAGE").
Skipping: ESC opens "SKIP THIS SCENE?", E skips to the next section while still running every milestone; ESC cancels.

## 4. Audio and assets
Only existing project tracks through `AudioManager` (neon_brawl_2, golden_age, lobby, neon_brawl_1, home, prize_plaza). **No new asset files**: all art is drawn in code.

## 5. Tests and verification
* `python run_tests.py`: **346 tests, ALL PASSED** (arcade_lobby 232, including 38 in the new `test_finale.py`).
* `arcade_lobby/verify_finale.py`: 22/22 checks on an isolated temporary profile with real key events (setup of the six prerequisites is **state-based and labelled**; everything from the terminal to the credits, a save, and a reload from disk is input-driven). Screenshots: `review_screenshots/finale/` (23 PNGs, git-ignored): terminal option, restore interface, CORE connection, fragments 01-03, CORE restored, Kevin recording, Miao flashbacks and remembering, Mochi HOME talk, OPEN THE DOORS objective, entrance before/opening, first visitor, title card, credits, reopened HOME / ARCADE FLOOR / PRIZE PLAZA, CORE's post-game dialogue, reopened arcade after save/load. I looked at all of them in contact sheets.
* Existing tests updated for the renamed final chapter (`test_chapters.py`), and a Dev Room line shortened to the bitmap-font budget.
* Bug found and fixed by the new tests: after the reopening cinematic the HOME room stayed frozen (`leaving` was re-set after the scene gave the room back).
* **Not done:** no human manual playtest, no real audio heard (dummy driver), F5 was never used, Grey Pixel (Secret Item 03's own mini-feature) is not claimed verified beyond its existing tests.

## 6. Known limitations / still needs a person
* Look and feel (timing of typed text, music mood, entrance art, crowd placement) were checked from screenshots only; please play it once.
* Era question (1988-91 photos vs NYCU), Mochi's pronoun (she/her in game) and CORE vs NEON CORE naming remain as in `STORY_BIBLE_CURRENT.md` section 14.
* Credits list repository contributors from `git log` plus the course name; adjust if the team wants other credit lines.
* `test_finale.py` takes about 80 s because every test starts a full game; it can be trimmed later.

## 7. Implemented vs proposed
Everything in section 1 is **implemented**. The boss options in `FINALE_DESIGN_NOTES.md` were **proposed and not adopted**.
