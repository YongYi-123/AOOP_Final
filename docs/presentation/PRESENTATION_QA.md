# PRESENTATION_QA — 老師／助教可能的提問與參考答案

> 答案都對應到實際程式碼。**請用自己的話說，不要背誦**；每題先給一句話答案，再補細節。
> 「追問」是老師可能繼續挖的方向；「備用頁」指簡報附錄可翻出的圖（見 PRESENTATION_OUTLINE）。
> 行號為 2026-12-05 的 `main`；實際報告前請再對一次。

---

## Q1. 為什麼選擇這樣的架構？

**一句話**：我們想做「一個平台容納很多遊戲」，所以把「畫面」「遊戲規則」「玩家資料」「故事」分開。

- 專案開始時，已有多款可以獨立執行的遊戲（賽車、排球、貓咪領地…）。與其重寫，我們讓每款遊戲維持自己的 package，**用 adapter 掛進 hub**（`arcade_lobby/*_scene.py`）。
- Hub 提供共用服務：錢包與結算（`PlayerProfile`、`PlaySession`）、存檔（`ProfileManager`）、音訊、故事（`QuestManager`）。
- 所以加新遊戲 = 加一個 adapter + 一筆資料，不動 hub 其他部分。

**追問**：「為什麼不用一個大的 `Game` 類別？」→ 單一類別會同時知道賽車的車速與商店的價格；我們用 `SceneManager` 讓每個畫面只管自己。
**對應**：SYSTEM_ARCHITECTURE §1、§2。

## Q2. 你們如何使用封裝、繼承、多型與抽象？

| 概念 | 一句話 | 例子（檔案:行） |
| --- | --- | --- |
| 封裝 | 錢包只能透過檢查過的方法改變 | `PlayerProfile.spend_tokens`（`player_profile.py:538`）；`PlaySession._settled`（`rewards.py:31`） |
| 繼承 | 共同行為寫一次 | `Prop→Station→LuckyCabinet→Neon21Station`（`stations.py:26,141,173`）；`BaseScene→MinigameScene→各 adapter` |
| 多型 | 用同一介面對待不同畫面 | `SceneManager` 呼叫 `self.current.update(dt)`（`scene_base.py:125`）；`TRIAL_SCENES`（`legacy_terminal.py:51`） |
| 抽象 | 契約隱藏細節 | `MinigameScene.get_result()`、`ControlScheme`（actions 而非按鍵碼）、`GameSoundBus` |

**追問**：「Python 沒有 interface，你們怎麼做抽象？」→ 基底類別＋預設實作＋ duck typing；有些方法用 `raise NotImplementedError`（`Station.interact`，`stations.py:55`）。**我們沒有用 `abc.ABC`。**
**追問**：「繼承會不會太深？」→ 最深約 4 層（`BaseScene→BaseRoomScene→…`、`Prop→Station→LuckyCabinet→Neon21Station`）；adapter 與遊戲內部用**組合**。
**對應**：AOOP_CONCEPTS §2–§6。

## Q3. 不同小遊戲如何整合？

**一句話**：每款遊戲有一個「adapter scene」，繼承 `MinigameScene`，內部**擁有**遊戲物件。

- 流程：機台資料（`settings.MACHINES`）→ `create_minigame_scene`（`scenes.py:138`）→ `MINIGAME_SCENES[game_id]`（`scenes.py:121`）→ adapter。
- Adapter 做三件事：把 hub 的 action 轉成遊戲按鍵（`RACER_KEYS`，`retro_racer_scene.py:57`）、把 hub 的 mixer 交給遊戲（`GameSoundBus`）、把遊戲結果包成 `PlayerResult`（`neon_brawl_scene.py: get_result`）。
- 付款與結算不在遊戲內：`BaseRoomScene._start_game/_end_play`（`room_scene.py:588,327`）。

**追問**：「Retro Racer 為什麼比較特別？」→ 它原本是獨立專案，與 hub 都有 `game.py`、`settings.py`；`load_retro_racer()`（`retro_racer_scene.py:29`）暫時調整 `sys.modules` 載入，這是整合既有專案的代價，也是我們承認的技術債。
**對應**：SYSTEM_ARCHITECTURE §5。

## Q4. 如何新增一款小遊戲？

5 步（`docs/DEVELOPER_GUIDE.md` §7）：
1. 寫 `class MyScene(MinigameScene)`，建構子 `(game, machine)`。
2. 覆寫 `get_reward()`（回 `RewardResult(machine.id, tickets, score)`）或 `get_result()`（必須冪等）。
3. 離開時 `self.game.scenes.pop()`，設旗標避免重複處理。
4. `on_exit/on_quit` 停聲音。
5. 在 `scenes.MINIGAME_SCENES` 註冊 `game_id`，在 `settings.MACHINES` 加一筆資料。

**不需要改**：`BaseRoomScene`、`PlaySession`、`PlayerProfile`、存檔格式。
**追問**：「機台怎麼擺放？」→ `arcade_layout.py` 的 slot；本專案 Arcade Floor 目前滿了（7 台），新增需要新 slot（未驗證：這是我們目前的限制）。

## Q5. 各個系統如何共享玩家資料？

**一句話**：全部透過同一個 `PlayerProfile` 實例；變動由 Observer 通知。

- `ProfileManager.load_profile` 對同一個 id 回傳**同一個實例**（`profile_manager.py:95`），`save_profile` 拒絕別的物件，所以不會有兩份資料互相覆蓋。
- 訂閱者：`CurrencyHUD`（畫面）、`subscribe_save`（自動存檔）、`subscribe_events`（`QuestManager`）。
- 小遊戲拿不到 profile（只有 adapter 的 `participants`），它們只回報結果。

**追問**：「如果同時兩個系統改同一個欄位？」→ 單執行緒的 game loop，沒有並行；`batch()` 把一次獎勵的多項變動合成一次存檔（`player_profile.py:828`）。
**追問**：「`PlayerProfile` 是不是太大？」→ 是（1,002 行），這是我們認為最該重構的地方（見 Q10）。

## Q6. 如何管理不同場景的狀態？

- **Scene 堆疊**：`SceneManager.stack`，只有最上層收事件與更新（`scene_base.py`）。小遊戲 `push`、離開 `pop`，房間收到 `on_resume`。
- **房間**：`RoomHub.room()` 第一次建立後保留（`room_scene.py:852`），所以回到房間時狀態還在。
- **跨場景資料**：不放在場景裡，放在 `PlayerProfile`（持久）與 `StoryDirector/QuestManager`（故事）。
- **轉場安全**：wipe 期間輸入被忽略；`replace/reset` 在已有 pending 時回傳 False（`scene_base.py:67-90`）；`travel` 在付費遊戲進行中拒絕換房（`room_scene.py:868`）。

**追問**：「為什麼房間用 replace 而不是 push？」→ 房間之間是平級的，不需要返回堆疊；小遊戲/對話才是「疊在上面」。

## Q7. 如何避免不同系統過度耦合？

| 做法 | 實際例子 |
| --- | --- |
| 小遊戲不知道錢與故事 | 只回報 `PlayerResult`；Ticket 公式是 `settlement.tickets_for` 純函式（可無視窗測試） |
| 故事不控制玩法 | 玩家行為 → `GameEvent`（`local_session.py:26`）→ `QuestManager`；小遊戲只 dispatch 事件，不 import 故事（例：`puzzle_maze/lobby_scene.py` 內才 import `quests`，在 adapter，不在遊戲規則） |
| UI 不 import 資料層的細節 | HUD 訂閱 `ProfileChange` |
| 資料驅動 | `MACHINES`、`ITEM_REGISTRY`、`QUESTS` |

**誠實**：不是零耦合。`rendering.py` 共用 `arcade_lobby.font`；`PlayerProfile` 知道各遊戲的每日上限（`award_*`）；`scenes.py` 一次 import 所有 adapter。我們把規則/模型與 hub 隔開，但沒有做到完美。

## Q8. 使用了哪些演算法或資料結構？

| 位置 | 內容 |
| --- | --- |
| `neon_cat_maze/pathing.py` | **BFS 距離場**（`collections.deque`），以 `(maze.name, target)` 快取；機器人用 `best_option`（追）/`farthest_option`（逃）；固定方向順序打破平手，所以 seeded RNG 可重現整場 |
| `cat_territory/solver.py` | **回溯搜尋**：每行一隻貓、行列與區域不重複且不相鄰；`limit=2` 提早終止來判斷**唯一解**；`generator.py` 用它驗證謎題 |
| `puzzle_maze/solver.py`、`validator.py` | 推箱子房間的**狀態空間 BFS**（以玩家連通區域正規化避免爆炸）；整個地下城的「資源狀態搜尋」驗證可通關 |
| `quests.py` | 章節進度由擁有物推導（遞迴 `chapter_unlocked`），不存冗餘狀態 |
| 多處 | `dict` registry、`lru_cache` 快取美術與文字、`deque` 通知佇列、`dataclass(frozen=True)` 值物件 |
| `retro_racer/ai.py` | 規則式 AI（前瞻、換道、彎道減速、人為失誤）；註解明確說沒有 path finding |

**追問**：「BFS 的複雜度？」→ O(V+E)，每個 (maze, target) 只算一次然後查表，每次決策 O(鄰居數)。
**追問**：「回溯的複雜度？」→ 最壞指數，但棋盤 8×8 且 `limit=2` 提早停止，實際很快（我們沒有量測過上界，請勿宣稱）。

## Q9. 如何測試與處理錯誤？

**測試**（✅ 2026-12-05 實測）：
- `python run_tests.py`：**346 個測試、101 秒、全部通過**（hub 232、各 package 114），使用 SDL dummy driver（無視窗無聲音）。
- 測試重點是「壞了最痛的」：啟動、機台投幣只扣一次只發一次、無 Token 不扣款、退款、存檔遷移/損毀、章節鎖定、終章流程。
- **End-to-end bot**：`verify_finale.py`（22/22 ✅）、`verify_main_story.py`、`verify_endgame.py`——用真實按鍵事件驅動 `Game.step()`。（腳本自己標示哪些是「狀態設定」，不是人工試玩。）
- 我們**沒有**：覆蓋率報告、型別檢查、CI（`.github/` 不存在）。

**錯誤處理**：
- 遊戲啟動失敗（例如 Racer 載入例外）→ adapter 設 `failed` → 房間**退款**（`_end_play`，`room_scene.py:327`），有測試（`test_rewards.py` 的 `BrokenGame`）。
- `RewardService.grant` 永不丟例外，未知道具會略過並記錄。
- 存檔：原子寫入、損毀檔改名 `.corrupt`、單實例鎖。
- 沒有音訊裝置 → 靜音繼續。

## Q10. 目前系統有哪些限制？（主動說）

1. `PlayerProfile` 太大、`award_*` 重複。
2. 同名模組衝突靠 `sys.modules` 手術處理（Retro Racer）。
3. 事件是字串，缺型別檢查。
4. 測試偏煙霧/回歸；沒有 coverage、沒有 CI。
5. Dungeon Maze 無法被 bot 通關；Grey Pixel 步驟以狀態設定驗證。
6. 單人遊戲（雙人模式被移除，留下 list-of-one API）。
7. 程式風格在不同 package 不一致。
8. 沒有 logging 系統（用 `print`）。

**對應**：DEMO_READINESS P1/P2。**先承認缺點，再說「如果重做會怎樣」，評審通常接受。**

## Q11. 兩位組員如何分工？

（**請依 TEAM_CONTRIBUTIONS 確認後再回答，以下為依 git 的暫定描述**）
- A（`YongYi-123`）：hub 平台、經濟與存檔、故事/任務/終章、音訊、Trial 01/02、Lucky Corner 與夾娃娃機、Neon Cat Maze、Starfall Assault、Retro Racer 引擎（待確認）。
- B（`nora950817`）：PUZZLE MAZE、NEON BRAWL、CAT TERRITORY/MINESWEEPER、Cat Volleyball、Retro Racer 擴充（結果/場景/解鎖）、各 adapter 的整合測試。
- 共同：整合與結算規則、測試、文件。
- **不要**用 commit 數量回答（約 356 vs 220 是非合併 commit 數，不代表工作量）。

## Q12. AI 在開發過程中扮演什麼角色？

**這題必須兩位組員一起誠實回答**（git 能證實的只有：`Codex` 署名 16 個 commit、`claude/` 分支名；其餘須由你們補充）。建議結構：
1. 用了哪些工具、用在什麼（寫程式？除錯？文件？測試？）。
2. **哪些決策是我們做的**：架構（hub + adapter）、經濟規則、故事設計與範圍。
3. **我們如何驗證**：自己讀、改、跑 346 個測試與 bot；不是直接信任。
4. 學到什麼／限制：AI 產生的程式需要審查（例如一致性、重複程式碼）。
> 不要說「AI 只是幫忙格式化」除非屬實；也不要把 AI 產生的段落說成原創設計。若 TA 對揭露有格式要求，依其要求。

---

## 額外高機率問題

### Q13. `PlaySession` 為什麼要存在？不能直接 `profile.add_tickets` 嗎？
可以，但小遊戲可能被結束兩次（例如 `on_exit` 與 `on_quit` 都被呼叫、崩潰後重試）。`PlaySession` 把「付費 → 結算或退款，只能一次」變成物件的不變條件（`rewards.py:31-96`），測試證明：`test_rewards.py`。

### Q14. 為什麼 `get_result()` 要「冪等」？
房間在 `pop` 後會呼叫它一次，但 adapter 也可能在 `on_exit` 被觀察；冪等讓同一次拜訪重複詢問結果也不會多算。規則：「一次拜訪只付最佳一次」（DEVELOPER_GUIDE §7）。

### Q15. Observer 在哪裡？跟 Python 的事件系統有何不同？
`PlayerProfile.subscribe/subscribe_save/subscribe_events`（`player_profile.py:814-840`）與 `LocalSession.add_listener`（`local_session.py:130`）。就是 callback list；`_notify` 先通知再標記 dirty、`batch()` 控制存檔頻率。

### Q16. 為什麼章節進度「推導」而不是存？
避免不一致：道具和試煉才是真相來源，章節只是它們的函式（`QuestManager.chapter_complete/chapter_unlocked`，`quests.py`）。舊存檔不需要另外遷移章節欄位。

### Q17. 腳本引擎（`CineScene`）是什麼？
場景的劇情是 `script()` generator：`yield say(...)`、`yield fade(...)`…；引擎每幀推進。跳過時用同一個 generator 一次跑到下一個 `section`。好處：劇情寫成順序程式，不用狀態機；缺點：除錯時 stack 不直觀。（`finale_scene.py:72`）

### Q18. 為什麼單人遊戲還留 `LocalSession` 與 list？
早期雙人，後來移除（`DEVELOPER_GUIDE.md` §4）；保留 list 介面避免一次大改所有呼叫處。這是我們承認的殘留。

### Q19. 安全性/資料損毀？
`write_json_atomic`：寫臨時檔再 `os.replace`；壞檔改名保留；`SaveLock` 防止兩個實例互蓋；`test_profiles.py`/`test_save_lock.py`。

### Q20. 你們最滿意與最不滿意的設計？
- 最滿意：`MinigameScene` 契約 + registry（加遊戲不動 hub）、`PlaySession` 的「恰好一次」。
- 最不滿意：`PlayerProfile` 過大、Retro Racer 的模組載入方式。

### Q21. 為什麼 Cat Territory 的機台 id 是 `cat_minesweeper`，Neon Cat Maze 是 `puzzle_drop`？
為了舊存檔（高分、每日任務以 id 為 key）相容；`settings.py:293` 的註解說明 `puzzle_drop` 保留舊 id。這也說明「id 是穩定的存檔鍵」是設計決策。

### Q22. 隨機性/可重現？
Cat Maze 的 AI 用固定方向順序打破平手，seeded RNG 可完整重現一次 run（`ai.py` 文件字串）；其餘遊戲有一般隨機。測試使用固定 seed 或純函式。
