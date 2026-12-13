# PROJECT_OVERVIEW — Neon Corner Arcade 專案總覽

> 依據：repository 目前的實際程式碼（`main` 分支，`bd0b53a` 之後）。所有數字皆在 2026-12-05 於本機量測（見各節註記）。
> 標示「待人工確認」的項目表示 repo 無法證實，不要在報告中當成事實陳述。

## 1. 一句話

**Neon Corner Arcade** 是一款用 **pygame-ce** 寫成的單人、俯視角像素風「街機大廳」遊戲：玩家在三個相連的房間（HOME / ARCADE FLOOR / PRIZE PLAZA）之間走動，用 **Tokens** 玩八款街機小遊戲、賺 **Tickets**、換獎品、布置房間，並在過程中發現一條隱藏的主線故事（三章 + 三個「Secret Trial」密室 + 終章 THE LOST SIGNAL）。

課程脈絡：NYCU AOOP（Advanced Object-Oriented Programming）期末專題。repo 內**沒有**課程要求或評分標準文件（已搜尋 `*.md`），所以評分權重、概念清單、揭露格式（時間規則已公布：8 分鐘＋2 分鐘 Q&A）一律列入 [QUESTIONS_FOR_TA.md](QUESTIONS_FOR_TA.md)。

## 2. 設計理念

| 理念 | 在程式中的體現 |
| --- | --- |
| **「大廳（hub）+ 可插拔小遊戲」** | 一個 hub（`arcade_lobby/`）負責房間、玩家資料、經濟、故事；每款大型小遊戲是獨立 package，透過薄薄的 adapter scene 接進 hub。 |
| **小遊戲算分，hub 管錢** | 小遊戲只回報「分數與 Ticket 數」（`get_result()`），付款、發獎、存檔都在 hub（`PlaySession` / `RewardService` / `PlayerProfile`）。 |
| **經濟與故事資料化** | 機台在 `settings.MACHINES`、道具在 `item_registry.ITEM_REGISTRY`、任務在 `quests.QUESTS/CHAPTERS/TRIALS`，加內容是加資料，不是加 `if`。 |
| **事件驅動的主線** | 玩家做的事變成 `GameEvent`，`QuestManager` 監聽並推進故事；玩法本身不知道故事存在。 |
| **安全第一的存檔** | 原子寫檔、損毀檔案改名保留、單一實例鎖、舊版存檔遷移。 |

## 3. 規模（實測）

| 項目 | 數字 | 來源 |
| --- | --- | --- |
| 非測試 Python 程式碼 | 約 **74,000 行**（arcade_lobby 50,848 / puzzle_maze 7,279 / retro_racer 6,674 / neon_brawl 2,860 / neon_cat_maze 2,095 / galaxy_defender 1,684 / pixel_volleyball 1,175 / cat_territory 598 / cat_minesweeper 349） | `find … -name '*.py' ! -name 'test_*' ! -path '*/tests/*' | xargs cat | wc -l` |
| 自動測試 | **346 個 test，全部通過**，約 101 秒 | `.venv/bin/python run_tests.py -j 4`（arcade_lobby 232、retro_racer 7、cat_minesweeper 7、cat_territory 6、galaxy_defender 19、neon_brawl 17、neon_cat_maze 27、pixel_volleyball 7、puzzle_maze 24） |
| Git | 約 618 個 commit；分支與 PR 工作流（`feature/*` → PR → `main`） | `git log` |
| 音樂／音效 | 111 個 `.wav`，由 `audio_synth.py` 以程式合成（repo 內有 generator） | `arcade_lobby/assets/` |

> 注意：`DEVELOPER_GUIDE.md` 寫「約 300 個測試」，實測是 346。報告用 346（或「三百多個」）。

## 4. 目前已完成的主要功能

### 4.1 三個房間（`room_scene.py`、`home_room.py`、`arcade_floor.py`、`prize_plaza.py`）

- **HOME**：衣櫃（角色外觀）、房間裝飾、收藏、每日任務板與每日獎勵、雜誌、貓咪。
- **ARCADE FLOOR**：七台付費街機（見 4.2），每台有高分牌（`HighScorePlates`）。
- **PRIZE PLAZA**：獎品櫃台、賽車車庫櫃台、扭蛋（capsule）、**NEON CLAW** 夾娃娃機、展示櫃（showcase）、**Lucky Corner**（NEON 21、Coin Pusher、Lucky Cat Pinball、Spin、Hi-Lo）、自動販賣機。
- 房間只在第一次進入時建立並保留（`RoomHub.room()`，`room_scene.py:852`），所以房間狀態不會因轉場消失。

### 4.2 七台 Arcade Floor 街機（各為獨立 package）+ Hub 內建小遊戲

| 機台（`settings.MACHINES`） | adapter（`arcade_lobby/`） | 遊戲 package | 類型 |
| --- | --- | --- | --- |
| RETRO RACER (`retro_racer`) | `retro_racer_scene.RetroRacerScene` | `retro_racer/`（約 6.7k 行，偽 3D 賽車、AI 車手、車庫與賽道） | 賽車 |
| NEON CAT MAZE (`puzzle_drop`) | `cat_maze_scene.CatMazeScene` | `neon_cat_maze/`（BFS 追捕 AI） | Pac-Man 類 |
| CAT VOLLEYBALL | `pixel_volleyball_scene.PixelVolleyballScene` | `pixel_volleyball/`（反應受限的 AI） | 運動 vs CPU |
| CAT TERRITORY (`cat_minesweeper`) | `cat_territory_scene.CatTerritoryScene` | `cat_territory/`（重用 `cat_minesweeper/` 的棋盤與滑鼠輸入） | 邏輯謎題 |
| STARFALL ASSAULT | `galaxy_defender_scene.GalaxyDefenderScene` | `galaxy_defender/` | 射擊 |
| PUZZLE MAZE | `puzzle_maze.lobby_scene.PuzzleMazeScene` | `puzzle_maze/`（28 房間地下城、自有存檔） | 解謎冒險 |
| NEON BRAWL | `neon_brawl_scene.NeonBrawlScene` | `neon_brawl/`（橫向戰鬥、Boss 階段） | 動作 |

Hub 內建的小遊戲（不是獨立 package）：NEON 21（`neon21.py`/`neon21_scene.py`）、Coin Pusher、Lucky Cat Pinball、Spin/Hi-Lo（`chance_game.py`）、NEON CLAW（`claw_machine.py`/`claw_scene.py`）、扭蛋、以及 Trial 內的 HAPPY BREAKOUT.EXE。

### 4.3 玩家資料與經濟

- `PlayerProfile`（`player_profile.py:153`）：錢包（Tokens/Tickets）、背包、每日任務、紀錄、外觀、裝飾、故事狀態、終身收益計數器。
- `ProfileManager`（`profile_manager.py:95`）：多存檔、一個 profile 一個 JSON、索引檔、遷移、損毀檔案處理。
- `PlaySession` + `RewardService`（`rewards.py`）：付費一次、結算或退款**恰好一次**。
- 終身收益分「earned（街機遊戲）」與「won（Lucky Corner、夾娃娃）」兩種，故事里程碑只看這些計數器，不看錢包餘額（花錢不會讓進度倒退）。

### 4.4 故事系統

- **QuestManager / StoryDirector**（`quests.py:426`、`story.py:394`）：開場過場、導覽、教學任務、三章主線、秘密道具、Quest Log、貓咪嚮導 **Miao Meow**、Mochi 對話。
- **三個 Secret Trial（密室關卡）**，由 `legacy_terminal.TRIAL_SCENES`（`legacy_terminal.py:51`）分派：
  - Trial 01 THE GOLDEN AGE → `GoldenAgeScene`（`golden_age_scene.py`）
  - Trial 02 THE UNBEATEN RECORD → `TournamentHallScene`（`unbeaten_scene.py`，內含用 NEON BRAWL 子類別做的戰鬥）
  - Trial 03 THE FINAL LOCK → `FinalChallengeScene`（`final_challenge_scene.py`）
- **終章 THE LOST SIGNAL**：`finale_scene.py`（`CineScene` 腳本引擎）、`finale_flow.py`（`FinaleDirector`、HOME 入口）、`visitors.py`（重新開幕後的訪客人群）、`finale_terminal.py`、`finale_script.py`（全部文字）。

### 4.5 其他系統

音訊（`audio_manager.py`，含音樂切換、ducking、可存音量）、顯示（`display.py`，固定 4:3 加 letterbox、全螢幕）、輸入抽象（`controls.py`/`input_router.py`）、角色創建、貓咪群（`cat_colony.py`）、每日任務、扭蛋交換、裝飾模式。

## 5. 玩家流程（從開始到完成主線）

```text
啟動 main.py
 └─ TitleScene → ProfileSelectScene →（新 profile）CharacterCreatorScene
     └─ HOME（新遊戲：開場過場 OpeningCutscene）
         ├─ 教學任務：grand_tour → meet_the_locals → arcade_explorer → earn_some_rewards
         │   （逛房間、摸貓、玩任一街機、賺 Tickets）
         ├─ 自動販賣機隱藏輸入 → vending_secret → 「Secret Interface」解鎖（Chapter 01 開）
         ├─ CHAPTER 01 THE GOLDEN AGE
         │   Miao → Mochi 的故事 → Retro Racer 的 Reverse Road → Secret Item 01 REVERSE GEAR
         │   → Legacy Terminal 開 Trial 01（Golden Age 密室）→ Memory Fragment 1
         ├─ CHAPTER 02 THE FORGOTTEN GAMES
         │   扭蛋機提示卡 → 在 Cat Maze / Starfall / Volleyball 找到三個符號 I STAR、II MOON、III PAW
         │   → Mochi 的維修鎖 → NEON CLAW 的 Golden Cat（Secret Item 02）→ Trial 02（THE UNBEATEN RECORD）
         ├─ CHAPTER 03 THE FINAL CHALLENGE
         │   Dungeon Maze（PUZZLE MAZE）找到 Grey Pixel（Secret Item 03）→ Trial 03（THE FINAL LOCK）
         └─ 終章 THE LOST SIGNAL（三道具 + 三試煉齊備才開）
             Legacy Terminal 第 [04] 列 → RESTORE CORE → 三段回憶 → Kevin 的錄影 → Miao 想起來
             → HOME 入口與 Mochi/Miao 對話 → OPEN THE DOORS → 重新開幕、片尾字幕
             → 回到「重新開幕後」的 HOME（訪客在三個房間走動）；可 STEP OUTSIDE 回標題
```

來源：`quests.py` 的 `QUESTS`、`CHAPTERS`、`TRIALS`、`FINALE_STEPS`；`arcade_lobby/MAIN_QUEST_TESTING.md`；`FINALE_IMPLEMENTATION_REPORT.md`。
文件裡的故事解答（符號順序、謎題解法）屬劇透，**報告簡報不要寫解答**，Demo 時也不要把解答投影出來。

## 6. 與一般獨立小遊戲的技術差異

1. **多款獨立遊戲共用一個平台**：不是一個遊戲的多個 level，而是 8 個擁有各自規則、渲染、測試的遊戲，透過統一的 `MinigameScene` 契約與 `scenes.MINIGAME_SCENES` registry 掛載。
2. **「恰好一次」的結算保證**：`PlaySession` 與 `BaseRoomScene._end_play` 保證一次付費最多結算或退款一次；啟動失敗會自動退款（有測試）。
3. **跨系統事件匯流排**：`LocalSession.dispatch(GameEvent)` 讓小遊戲裡的行為（找到線索、完成 Trial）影響主線，而小遊戲不依賴故事模組。
4. **資料驅動的內容**：機台、道具、任務、章節、試煉皆為資料結構；主線順序用「由擁有的東西推導」而非另存狀態（`QuestManager.chapter_complete/current_chapter`）。
5. **用 Python generator 做的腳本引擎**：`CineScene.script()` 以 `yield` 發出指令（對話、淡入淡出、音樂、tween），**同一個 generator 既能正常播放也能快轉**（跳過到下一個 `section`）。
6. **工程化**：headless 測試（SDL dummy driver）、end-to-end 驗證 bot（`verify_main_story.py`、`verify_finale.py` 用真實按鍵事件驅動 `Game.step`）、原子存檔、存檔遷移。
7. **程式生成的美術與音樂**：像素美術多半在程式中繪製並快取，音樂音效由 `audio_synth.py` 合成。

## 7. 最值得在報告展示的功能（排序）

| 排序 | 功能 | 為什麼 | 對應 AOOP 重點 |
| --- | --- | --- | --- |
| 1 | **投幣 → 玩小遊戲 → 結算 Tickets → HUD 動畫**（任一款街機） | 一次操作串起 Station/Machine、PlaySession、MinigameScene、PlayerProfile、Observer | 多型、封裝、Adapter、Observer |
| 2 | **房間之間走動 + 場景轉場（掃描線 wipe）** | 可視的 SceneManager 堆疊與 RoomHub | 多型、組合 |
| 3 | **任務追蹤器 / Quest Log 隨玩家行為更新** | 看得到事件驅動的主線 | Observer、資料驅動 |
| 4 | **Legacy Terminal → Trial** | 同一個終端機用 `TRIAL_SCENES` 開啟三種完全不同的場景 | 多型、registry |
| 5 | **Finale（有跳過功能的過場）** | 腳本引擎的成果、完成度證明 | generator 當 coroutine、Template Method |
| 6 | 存檔：關閉再開仍保留（含終章後狀態） | 實際展示 `ProfileManager` | 封裝、資料持久化 |

## 8. 已知範圍外 / 未完成

- 沒有課程提供的 rubric 可比對（待問 TA）。
- 沒有為 Trial 03 或終章提供 `play_story` stage（`play_story.STAGES` 到 `trial02` 為止）；Trial 03 有 `play_trial03.py`，終章要用 `docs/presentation/prepare_demo_save.py`（本資料夾新增的輔助腳本，見 [DEMO_SCRIPT.md](DEMO_SCRIPT.md)）。
- 詳細風險見 [DEMO_READINESS.md](DEMO_READINESS.md)。
