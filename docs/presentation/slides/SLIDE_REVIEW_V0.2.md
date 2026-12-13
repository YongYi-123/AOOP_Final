# AOOP Final Presentation V0.2 / V0.3: Review Notes

Date: 2026-12-06.

## V0.3 (final precise pass)

V0.3 is built by `scripts/build_v03.py`. It writes `AOOP_Final_Presentation_V0.3.pptx` and `.pdf`, plus previews in `preview_v03/`. V0.2 and Large_Text are unchanged. It reuses the V0.2 helpers, videos and most of the Q&A backups.

| # | Change in V0.3 | Time | Speaker |
|---|---|---|---|
| 1 | Title (subtitle reworded) | 0:07 | A |
| 2 | Trailer plus a 3×3 gallery: 7 games, Prize Plaza and HOME | 0:25 | A |
| 3 | **New: system architecture.** Three layers: 畫面 (SceneManager, Hub, Minigames, Trials/Finale); 規則 (Economy, Quest & Story); 資料 (PlayerProfile, Save). The design questions are spoken only. | 0:25 | A |
| 4 | More room for the code; 2-space indent so the code fits even with a wider fallback font; yellow note moved below the code box | 0:22 | A |
| 5 | Notes no longer claim the games "cannot miscount"; they now say Template Method unifies the shared flow and lowers duplication and settlement-error risk | 0:20 | A |
| 6 | Adds two lines that separate the code architecture from the floor layout (8 slots are full) | 0:25 | B |
| 7 | Call order checked against code: `BaseRoomScene` (not RoomHub) runs `_end_play`, then `settle_result`, then `RewardService.grant`. The scope box says one PlaySession, normal single-process run, not a transaction, no refund after a crash. | 0:27 | A |
| 8 | Redrawn: `subscribe` / `subscribe` / `subscribe_save` / `subscribe_events` / `LocalSession.add_listener`. TRY 3 MACHINES advances on the `game_played` event, not on a Ticket increase. | 0:25 | A |
| 9 | New chain: Miao Meow → QuestDef → Secret Item → TrialDef → Finale, plus a CHAPTERS / TRIALS / TRIAL_SCENES excerpt. States that new trigger kinds or puzzle mechanics still need code. | 0:24 | A |
| 10, 11 | Kept (videos, code, explanation); the 問題/好處 tags were replaced with plain sentences | 0:25 + 0:25 | B |
| 12 | New collaboration diagram: room data → `FACTORY[type](d)` → PuzzleManager → Box / Plate / Switch / Door (`requires`) | 0:22 | B |
| 13 | Same tested route; fight shortened to about 20 s (measured +15 Tickets), demo about 1:40 | 0:05 + 1:40 | A operates, B narrates |
| 14 | Tests, 22/22 (prior progress set by state, not a manual playthrough), atomic save. Shows one limitation; the others moved to Q&A. "No abc" is no longer listed as a flaw. | 0:20 | B |
| 15 | Fuller split. A also wrote Neon Cat Maze, Starfall, Lucky Corner, the claw machine and Miao. Retro Racer and Cat Volleyball are shared (ratio to be confirmed). | 0:22 | A + B |

**Timing:**
- The notes add up to **6:59**: 5:14 of talk plus 1:45 of demo (0:05 intro + 1:40).
- Allow about 0:15–0:20 for roughly six speaker handoffs and switching to and from the game.
- **Estimated total: about 7:15–7:20.** This has not been timed by a person.

**Rendering safeguards:**
- Text boxes no longer carry `spAutoFit` (`deck_engine.FIXED_BOXES`), so LibreOffice does not resize or shift them.
- The preview wraps 8% early.
- Every no-wrap line is also checked against a wider fallback font (mono 0.61 em, UI Latin 0.58 em, CJK 1 em).
- Main slides were laid out to pass this check with no shrinking.
- On Q&A backups only, a few no-wrap lines are shrunk to fit. The smallest results are the B1 UML member lines and the B8 solver code at 15–17 pt.

**Not verified:**
- LibreOffice was not run. Extracting the downloaded AppImage was blocked in this session.
- PowerPoint playback and fonts were not checked.
- To check yourself: `soffice --headless --convert-to pdf AOOP_Final_Presentation_V0.3.pptx`.

---

## Files (V0.2)

| File | What it is |
|---|---|
| `AOOP_Final_Presentation_V0.2.pptx` | Editable deck: 15 main slides and 15 Q&A backups. Videos are embedded and notes are on every slide. |
| `AOOP_Final_Presentation_V0.2.pdf` | Preview PDF, rendered from the PNG previews. Videos appear as poster frames. |
| `preview_v02/slide_01..30.png` | Render used for the per-slide check. |
| `scripts/build_v02.py` | Builds all three outputs. |
| `scripts/clips_v02.py` | Records the new V0.2 clips from the real game, using throw-away saves. |
| `scripts/measure_rewards.py` | Measures how many Tickets each game pays (Live Demo planning). |

These were not touched:
- `docs/AOOP_Final_Presentation_Large_Text.pptx` (still has its 11:06 timestamp)
- every original video in `media/`
- game code
- story test shortcuts

Nothing is committed.

## Main Talk (≤ 8:00)

| # | Slide | Time | Speaker | Proof on the slide |
|---|---|---|---|---|
| 1 | Title | 0:08 | A | none |
| 2 | 一座可以走進去的街機世界 | 0:30 | A | trailer (fast, 13 s) |
| 3 | 兩個人、九個 package (four problems → pages) | 0:15 | A | none |
| 4 | SceneManager 只認得 BaseScene | 0:25 | A | `update` code; `scene_transition_cut` (7 s) |
| 5 | Station 繼承 / ChanceGame Template Method | 0:25 | A | `interact` call; Prize Plaza still |
| 6 | MinigameScene contract + Adapter + Registry | 0:30 | B | `MINIGAME_SCENES`; three title screens |
| 7 | 一枚 Token 怎麼變成 Ticket | 0:30 | A | 5-object chain; GAME COMPLETE still |
| 8 | Observer | 0:25 | A | `_notify` code; HUD/quest crop |
| 9 | Quests / Trials as data | 0:25 | A | `TRIALS` / `TRIAL_SCENES`; terminal still |
| 10 | Trial 02 inherits Neon Brawl | 0:30 | B | 4 base→subclass rows; `trial02_bout_fast` (11 s) |
| 11 | Enemy polymorphism | 0:30 | B | `receive_damage` code; `enemy_polymorphism` (11.5 s) |
| 12 | Puzzle Maze objects / capture / validators | 0:25 | B | BOOTS TRIAL still |
| 13 | Live Demo D1–D6 | 0:05 + 1:55 | A operates, B narrates | live game |
| 14 | Quality & limits | 0:20 | B | none |
| 15 | Team & conclusion | 0:20 | A + B | none |

**Total:** talk 5:43 plus demo 1:55 gives **7:38**, leaving about 0:22 of buffer.

Videos play while the speaker talks, so they add no time.

**Speaker balance:** B leads slides 6, 10, 11, 12 and 14, and narrates the demo.

## What Changed From Large_Text

- **Algorithms:** BFS, backtracking and state-space BFS now live in backups B7 (with clips) and B8 (code). Slide 12 mentions validators and solvers only in passing.
- **New AOOP cases:**
  - Trial 02 reusing Neon Brawl through 4 subclass pairs
  - Puzzle Maze enemy polymorphism (`ENEMIES` registry, `receive_damage` overrides)
  - Station inheritance
  - ChanceGame Template Method
  - Data-driven `TRIALS`
- **Case format:** each case slide follows the same order: 問題 → OOP 解法 → 好處 → code and footage.
- **Fonts:**
  - Titles 38 pt.
  - Body 24–26 pt.
  - Labels and UML 18–22 pt.
  - Main-slide code 20 pt; some backup code is 18–19.
  - The only smaller text is the 14 pt slide number, plus 16 pt code-box titles and 17 pt UML member lists on B1.
  - Footers and decoration were removed. Details and file:line references moved to Speaker Notes.
- **Glyphs:** ▶ ◀ ⋯ − ✔ ✘ were removed because Microsoft JhengHei lacks them and they rendered as boxes.
- **Speaker notes:** every slide carries 【目的】【時間】【講者】 script, bridge, source and items to check.

## Videos

| Used where | File | Length | Why this version |
|---|---|---|---|
| Slide 2 | `media/fast/trailer.mp4` (1.5×) | 13.2 s | Overview only; speed is fine. |
| Slide 4 | `media/v02/scene_transition_cut.mp4` | 7.0 s | Starts after 3.2 s of the original, so the daily-bonus popup is cut; 1.5×. |
| Slide 10 | `media/v02/trial02_bout_fast.mp4` (2×) | 11.1 s | **New.** Real Trial 02 ROUND 01 via `HallDriver`. |
| Slide 11 | `media/v02/enemy_polymorphism.mp4` | 11.5 s | **New.** Real rooms r3/r9: Slime 2→1, Guardian 4→3, Beetle 3→3 SHIELD. Captions come from the game state. |
| B7 | `bfs_demo`, `cat_territory`, `puzzle_maze` (fast) | — | Algorithm evidence. |
| B14 | `media/v02/backup_demo_v02.mp4` | 73.5 s | Same route as the Live Demo; normal speed, so HUD numbers stay readable. |
| B15 | `reward_flow`, `minigame_integration`, `story_finale` (fast) | — | Extra footage. |

**Embedding:** the PPTX contains 11 mp4 parts (23.3 MB). They are click-to-play with poster frames. Originals in `media/` are kept.

## Live Demo Route (tested on the real game with a bot)

| Step | Action | Measured result |
|---|---|---|
| D1 | HOME → ARCADE | — |
| D2 | Neon Brawl, E then E | Tokens 50 → 49 |
| D3 | 25 s fight, then ESC → END RUN | score 3625 |
| D4 | back on floor | +20 Tickets (60 → 80); quest 0/3 → 1/3 |
| D5 | PRIZE COUNTER → Free Play Coupon | Tickets 80 → 68 |
| D6 | I | bag shows Coupon ×1 |

**Reward measurements** (`measure_rewards.py`, bot play):

| Game | Play time | Tickets |
|---|---|---|
| Neon Brawl | 20 s | +15 |
| Neon Brawl | 30 s | +24 |
| Cat Maze | 20 s | +1 |
| Cat Maze | 30 s | +2 |
| Cat Maze | 45 s | +8 |
| Starfall | 60 s | +2 |

Volleyball pays only after a full match. Cat Territory pays only when the board is solved. That is why the demo uses Neon Brawl.

## Technical Claims Checked Against Code (Honesty Notes in the Slides)

- **PlaySession settles only once.** The `_settled` flag lives only in memory. A crash after paying loses the Token; there is no refund. `settle` and `settle_result` duplicate the guard.
- **`batch()` is not a transaction.** It only merges saves and has no rollback. `_notify` is synchronous, with no try/except.
- **Event types are strings.** `QuestManager.handle` is an if-chain.
- **Not every interactable is a Station.** `ArcadeMachine` is not a Station; it goes through `open_dialogue`.
- **Some type checks remain.** `PuzzleManager` and `combat.py:239` still use isinstance or kind checks.
- **The ArmoredBeetle code on slide 11 is a simplified excerpt,** and is labelled as such.
- **No abc / Protocol is used.** Abstraction comes from base classes plus `NotImplementedError`.

## Needs Manual Confirmation

1. **Names and contributions.** Member names are `[姓名待填]`. Contributions are inferred from git authorship (B13, slide 15). The AI-tool disclosure is `[待填]` (Codex made 16 commits on Trial 03).
2. **PowerPoint playback was not tested.** The deck was checked only through python-pptx structure and the Pillow preview. Open it in PowerPoint on the presentation PC and check video playback, fonts (Microsoft JhengHei, Consolas) and line wrapping.
3. **No human rehearsal or timing yet.** The 7:38 total is an estimate from the script.
4. **Demo save state.** The presentation PC needs Tokens 50, Tickets 60 and quests at 0/3. The tested run used a throw-away profile (45 Tokens plus the daily bonus).
5. **Demo play is variable.** The bot's HP fell to 10/140, so dodge with I. The Tickets earned will vary; the slide says "+N".
6. **The "8th machine" story slot claim** (BrokenCatCade in `ARCADE_SLOTS`) was read from code and not exercised in play.
7. **Contribution split on B13** (B: Cat Territory / Minesweeper, etc.) should be confirmed by both members.

## Regenerate

```bash
cd docs/presentation/slides/scripts
/tmp/claude-1000/venv/bin/python build_v02.py   # PPTX + PDF + previews, prints overflow warnings
/tmp/claude-1000/venv/bin/python clips_v02.py   # re-record V0.2 clips (real game, throw-away saves)
```

The venv lives in `/tmp` and needs python-pptx, Pillow, PyMuPDF, imageio-ffmpeg and pygame-ce.
