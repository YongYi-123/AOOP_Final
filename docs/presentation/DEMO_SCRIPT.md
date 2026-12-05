# DEMO_SCRIPT — 正式報告當天 Live Demo 逐步操作表

> ⚠️ 本文件含**劇情機關**（秘密輸入、Trial 流程）。**只給組員看，不要投影**。
> 驗證狀態：下方「已驗證」項目在 2026-12-05 於本機 headless 跑過（`run_tests.py` 346/346、`verify_finale.py` 22/22、`prepare_demo_save.py` 兩個 stage、「進機台→離開→任務進度前進」探針）。
> **沒有人實際用鍵盤＋螢幕走過完整 Demo 動線**（只有 bot 與 headless 檢查）。**請至少完整彩排兩次**，把「預期畫面」欄當成待確認的清單，不要當成保證。

## 0. Demo 設計原則

1. **Demo 的目的是讓老師看到架構**，所以每一個操作都對應一個要講的 OO 概念，不是為了玩遊戲。
2. **只選有「確定結果」的操作**：任務進度、HUD 數字、場景切換、購買。**避免依賴運氣的結果**（例如「一定要贏幾張 Ticket」）。
3. **主線用預先準備的存檔**（`prepare_demo_save.py`）跳過耗時內容；**終章用預錄影片為主**（現場為選配）。
4. **IDE 預先開好 3 個分頁**，Demo 中最多切 3 次、每次 ≤ 10 秒：
   - `arcade_lobby/scenes.py`（`MINIGAME_SCENES`，第 121 行附近）
   - `arcade_lobby/rewards.py`（`PlaySession`，第 31 行附近）
   - `arcade_lobby/quests.py`（`QuestManager`，第 426 行附近）

## 1. 事前準備（報告前一天 + 當天開機後）

| # | 工作 | 指令 / 說明 | 備註 |
| --- | --- | --- | --- |
| P1 | 確認環境 | `cd ~/AOOP_Final && source .venv/bin/activate && python -c "import pygame; print(pygame.version.ver)"` | 要用 `pygame-ce`（requirements.txt），不要同時裝 `pygame` |
| P2 | **備份真實存檔** | `cp -r arcade_lobby/saves arcade_lobby/saves.bak-$(date +%m%d)` | `saves/` 被 git 忽略，丟了沒有備份。**先備份再動** |
| P3 | 建立 Demo 存檔 | 關閉遊戲後：`python docs/presentation/prepare_demo_save.py live`（需要終章版再跑 `finale`） | **新增**輔助腳本，不改遊戲；用真實的 `ProfileManager` + 故事自己的事件；已存在同名 profile 會拒絕覆蓋；加 `--saves /tmp/x` 可先試跑 |
| P4 | 測試全過 | `python run_tests.py -j 4`（約 100 秒） | 2026-12-05：346 tests OK |
| P5 | **彩排兩次**（含計時） | 從 `cd arcade_lobby && python main.py` 開始（**不要**加 `--debug`） | 記錄每段實際秒數；對照 §3 的時間 |
| P6 | 錄備案影片 | 見 §6 | 螢幕錄影用 OBS 或 `Win+G`；遊戲視窗固定 4:3 |
| P7 | 首次進入的一次性事件先處理掉 | 啟動後在 HOME 會彈每日獎勵（`home_room._offer_daily_bonus`）；彩排時先領掉 | 報告當天如果跨日，會再出現一次 → 見 §4 風險 |
| P8 | 螢幕與音訊 | 外接投影機先接好再開遊戲；`F11` 全螢幕；`F4` 音訊設定；`M` 靜音 | 遊戲固定 4:3，兩側會有黑邊（正常） |
| P9 | 關閉所有舊遊戲視窗 | 否則 `SaveLock` 會跳「ARCADE IS ALREADY RUNNING」 | 殘留時：`pkill -f arcade_lobby/main.py` 或重開機 |

### Demo 存檔狀態

| 存檔 | 建立方式 | 狀態（已驗證） | 用途 |
| --- | --- | --- | --- |
| `DEMO-LIVE` | `prepare_demo_save.py live` | 開場與導覽已完成、前兩個教學任務已完成 → 目前任務 **TRY 3 MACHINES**、50 Tokens、60 Tickets | 主 Demo（任務會即時前進） |
| `DEMO-FINALE` | `prepare_demo_save.py finale` | 三個 Secret Item + 三個 Trial 完成 → `finale_stage == 1` | 終章選配 Demo |

> 「已驗證」指 `prepare_demo_save.py` 在 throw-away 資料夾輸出 `active quest=arcade_explorer, tokens=50` 與 `finale_stage=1`；**不代表**畫面的外觀你們看過。

## 2. 現有的劇情測試捷徑（全部保留，未被修改）

| 捷徑 | 指令（在 `arcade_lobby/` 下） | 用途 / 備註 |
| --- | --- | --- |
| `play_story.py <stage>` | `python play_story.py new\|vending\|ch1\|trial01\|ch2\|routes\|clues\|solved\|trial02 [--keep]` | 臨時存檔、`--debug` 開啟。**沒有 Trial 03 / 終章 stage** |
| `play_trial01.py` / `play_trial02.py` / `play_trial03.py` | `python play_trial03.py [--vending]`（01/02 有 `--fresh`、`--round`、`--ending`） | 直接進 Trial |
| `--debug` | `python main.py --debug` | F5 +10 Tokens、F6 下一天、F7 重置每日任務、F8/F9 測試道具；**Demo 不建議開**（F6–F9 變成除錯鍵，音量鍵會失效） |
| `verify_main_story.py` / `verify_endgame.py` / `verify_finale.py` | `python verify_finale.py [輸出資料夾]` | bot 以真實按鍵事件跑完，會輸出截圖（可當備案素材）。`verify_finale.py` 約 30 秒，22/22 通過；`verify_endgame.py` 約 15–25 分鐘 |
| `prepare_demo_save.py`（**新增**） | `python docs/presentation/prepare_demo_save.py live\|finale` | 為 Demo 建立 DEMO-LIVE / DEMO-FINALE |
| Legacy Terminal 秘密輸入 | 在 ARCADE FLOOR 的 NEON VEND-O-MATIC 輸入 `UP UP DOWN DOWN LEFT RIGHT LEFT RIGHT B A`（`secret_input.py`；A 是 `A` 鍵不是左） | 終章/Trial 都從這裡進入；**不要在報告中公開** |

## 3. 主 Demo 路線（`DEMO-LIVE`；15 分鐘版 3:30，10 分鐘版取 A1–A5 約 2:30，5 分鐘版取 A1、A3、A5 約 1:30）

> 預計時間是目標值，**以彩排實測為準**。

| 步驟 | 操作 | 預期畫面（待彩排確認） | 要說的話 | AOOP 概念 | 時間 | 可能問題 → 備用方案 |
| --- | --- | --- | --- | --- | --- | --- |
| **A1** | 在標題畫面選 `DEMO-LIVE`（Enter），進 HOME | HOME 房間；左上 HUD 顯示 50 Tokens／60 Tickets；右側 Quest Tracker 顯示「TRY 3 MACHINES ON THE ARCADE FLOOR」 | 「每個玩家有自己的 profile 存檔；現在畫面上的標題、選單、房間都是同一種 `BaseScene`。」 | 多型（BaseScene）、封裝（ProfileManager） | 0:20 | 每日獎勵彈窗擋住 → 按 E 領掉（彩排時先領完）。選錯 profile → ESC 回標題重選 |
| **A2** | 走到左門進 ARCADE FLOOR（WASD；靠近門自動切換） | 掃描線 wipe 轉場後進入街機大廳，7 台機台 + 高分牌 | 「轉場時 `SceneManager` 用 `replace()` 換掉最上層 scene；`RoomHub` 會保留房間狀態。轉場中輸入會被忽略。」 | 組合（RoomHub）、多型 | 0:20 | 貓咪擋路 → 繞開。轉場中連按鍵 → 不會壞（設計如此），但等 1 秒 |
| **A3** | 走到 **NEON CAT MAZE** 前按 E → 對話選付費開始 | 對話框詢問費用 → HUD Tokens 50→49 的動畫 → 進入遊戲 | 「按 E 觸發的是 `Station`/`ArcadeMachine`；付款由 `PlaySession` 處理，**小遊戲自己不知道 Token 的存在**。」（切 IDE：`rewards.py` 的 `PlaySession`，說明 `_settled`） | 封裝、物件協作 | 0:40 | 遊戲 2 秒載入 → 邊等邊講。**不要選 Retro Racer**（第一次載入約 2 秒且要處理兩個專案的模組衝突）。若沒有 Tokens → 「NOT ENOUGH TOKENS」其實也是好展示（沒有被扣款）|
| **A4** | 玩 ~15 秒（方向鍵），**ESC 離開** | 回到街機大廳；Quest Tracker 進度 +1（TRY 3 MACHINES 1/3 或等效顯示） | 「離開時 `SceneManager.pop()`，房間收到 `on_resume`，再呼叫 `scene.get_result()`；結算一次。這台遊戲的**分數與 Ticket 公式在自己的 package**（純函式，可以單獨測試）。」 | 抽象（MinigameScene 契約）、Template Method | 0:30 | 結果 `+0 TICKETS`（Cat Maze 需要 ≥450 分才有票）→ 順勢說明「Ticket 由遊戲規則決定，hub 只負責發放」。**不要承諾會拿到票** |
| **A5** | 再進 **CAT VOLLEYBALL**（或 STARFALL ASSAULT）→ 看到開場後立刻 ESC；再進第三台同樣做 | 不同遊戲、不同畫面，但付款→離開流程一模一樣；第三台後 Quest Banner 出現新任務（EARN YOUR REWARDS / 目標變成「WIN TICKETS」） | 「七款遊戲、七個 adapter，hub 不需要 `if game == ...`。」（切 IDE：`scenes.py` 的 `MINIGAME_SCENES`，停 5 秒）「進度是**事件**驅動：遊戲回報 `game_played`，`QuestManager` 聽到才前進。」 | Adapter、Registry、Observer、資料驅動 | 0:50 | Volleyball 的選單比較長 → 備用 Starfall。**注意**：進去立刻離開也會算「玩過」並收 1 Token（已驗證），這是現有行為，不要現場說「不玩也算」以免被追問（見 DEMO_READINESS P2） |
| **A6** | 回 HOME → 右門 → PRIZE PLAZA → 走到 PRIZE COUNTER（E） | 獎品選單；選便宜商品購買 → Tickets 60 → 減少；選買不起的 → 提示 | 「`spend_tickets` 買不起會回傳 False 且不改變任何東西；購買經 `RewardService.grant`，Inventory 嚴格、RewardService 寬容。」 | 封裝、責任分離 | 0:40 | 房間較遠 → 提前在彩排量時間，必要時略過 A6 的 PLAZA 往返，改在 A3 前先講。商品價目見 `prize_shop.py`（優惠券 12、貓咪貼紙 15…） |
| **A7**（選配） | 切到 IDE 或檔案管理員，展示 `saves/profiles/<id>.json` | 一個玩家一個 JSON | 「存檔是 `write_json_atomic`（寫暫存檔再 rename）；損毀檔改名 `.corrupt` 不刪。」 | 封裝、資料安全 | 0:15 | 不要打開真實玩家存檔含個資（本專案存檔只有遊戲資料，但仍建議展示 DEMO 的） |

**總計**：A1–A7 目標約 3:35；時間不夠時依序砍 A7、A6、A5 的第三台。

## 4. 終章與主線：預錄影片為主（選配 Live）

主線最有看頭的是終章，但**現場操作太長且劇透**。建議：

| 項目 | 建議 | 理由 |
| --- | --- | --- |
| 終章 THE LOST SIGNAL | **預錄影片 60–90 秒**（含 ESC→E 跳過演示：「同一個 generator 可以正常播也可以快轉」） | 完整過場數分鐘；現場需要關閉重開換存檔 |
| Trial 01 / 02 / 03 | 用 2–3 張截圖或 30 秒影片（`review_screenshots/golden_age/`、`unbeaten_record/`、`endgame/`） | 解謎需要時間，現場不可控 |
| PUZZLE MAZE / NEON BRAWL | 影片 20–30 秒各一段，或用 S3 的截圖 | 長遊戲，開場選單多 |
| 開場過場 / 導覽 | 跳過（`DEMO-LIVE` 已完成） | 耗時 |

### 選配：現場展示終章（只在 10/15 分鐘版且彩排順暢時）

| 步驟 | 操作 | 預期畫面 | 要說的話 | AOOP 概念 | 時間 | 風險 → 備案 |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | 事前：關閉遊戲，重開，選 `DEMO-FINALE`（或先錄影） | HOME | — | — | — | 換 profile 需重啟（`SaveLock` 同一資料夾只允許一個實例）→ 影片 |
| F2 | ARCADE FLOOR → 販賣機 → 秘密輸入 → Legacy Terminal | 終端機有第 **[04] THE LOST SIGNAL** | 「終章的解鎖條件不是儲存的旗標，而是**由三個道具和三個試煉推導**。」 | 資料驅動、推導狀態 | 0:20 | 輸入錯一個鍵會重來（`secret_input.py` 設計）→ 影片 |
| F3 | 選 [04] → `RESTORE CORE` → 看 10 秒後按 **ESC**，再按 **E** 跳過 | 過場被快轉到下一個 section | 「過場是 Python generator：`yield` 指令，**同一份腳本既能播放也能快轉**。」（IDE：`finale_scene.py:72 CineScene`） | Template Method、generator | 0:40 | 跳過鍵需要「ESC 然後 E」兩步（`finale_scene.py` SKIP） |
| F4 | 回到 HOME 後走到入口的鐵捲門，E → OPEN THE DOORS | 重新開幕、字幕；結束後 HOME 有訪客走動 | 「`VisitorCrowd` 是無碰撞的 NPC，只畫在三個房間；主線完成是 `arcade_reopened` 事件。」 | 事件驅動、組合 | 0:50 | 長 → 用影片。**所有 `verify_finale.py` 的 22 項檢查是 bot 通過，不是人工試玩**，請彩排 |
| F5 | （選）關閉遊戲再開，展示存檔仍是「已重新開幕」 | HOME 門已開、有訪客 | 「存檔包含終章狀態，重載後一致。」 | 資料持久化 | 0:20 | 影片或略過 |

## 5. 哪些內容直接跳過（避免浪費時間）

開場過場、角色創建、每日任務與每日獎勵細節、Lucky Corner 的 NEON 21 / Coin Pusher / Pinball（可 3 秒帶過說「同樣是 `LuckyCabinet` 子類別」）、扭蛋機、裝飾模式、衣櫃、賽車車庫、夾娃娃機、Dungeon Maze 全流程、三個 Trial 的解謎、音訊設定。

## 6. 預錄影片清單（備案）

| ID | 內容 | 長度 | 怎麼錄 |
| --- | --- | --- | --- |
| V0 | **Demo 全程備案**（A1–A6 的完整錄影，用 DEMO-LIVE） | ~3:30 | 正常彩排時一邊錄 |
| V1 | 終章（RESTORE CORE → 跳過演示 → 開門 → 字幕 → 訪客） | 60–90 秒 | 用 `DEMO-FINALE` 實際操作；bot 版截圖：`python verify_finale.py ../review_screenshots/finale`（23 張，備案用） |
| V2 | 一場完整遊戲 → `GAME COMPLETE +N TICKETS` → HUD 動畫（證明 Ticket 會增加） | 30–40 秒 | 選分數最容易拿高的遊戲（STARFALL ASSAULT 要 ≥600 分才有 Ticket） |
| V3 | Trial 01 房間探索片段 | 30 秒 | `python play_trial01.py` |
| V4 | PUZZLE MAZE / NEON BRAWL 各 20 秒 | 40 秒 | 從街機進入 |
| V5 | 單元測試輸出：`python run_tests.py -j 4` | 100 秒（可剪成 10 秒） | 證明 346 tests |

影片請放在投影片資料夾，**用本機播放器**（不要依賴網路），並確認有字幕或你們口述。

## 7. 可能出錯清單（現場速查）

| 問題 | 症狀 | 處理 |
| --- | --- | --- |
| 舊視窗沒關 | 「ARCADE IS ALREADY RUNNING」小視窗 | 關閉舊的；`pkill -f main.py` |
| 跨日 | HOME 又彈每日獎勵 / 每日任務重置 | 按 E 領取；彩排 P7 熟悉 |
| 找不到 `pygame` | `ModuleNotFoundError` | 啟動 `.venv`；`pip install -r requirements.txt`（pygame-ce） |
| 音訊裝置不存在 | 終端機印 `[audio] OFF` | 正常，遊戲靜音繼續 |
| 螢幕比例 | 左右黑邊 | 正常（4:3 letterbox）；F11 全螢幕 |
| 按鍵無反應 | 轉場 wipe 中輸入被忽略 | 等 ~1 秒；不要連按 |
| 遊戲載入慢 | Retro Racer 首次 ~2 秒 | Demo 避開它 |
| 結果 `+0 TICKETS` | Cat Maze 需 ≥450 分 | 當成講解機會；不要承諾票數 |
| 隨機 | 貓咪位置、AI 行為、掉落 | 不影響講解流程；不要讓 Demo 依賴勝負 |
| 存檔被改 | 彩排後 Tokens/Tickets 與預期不同 | 事前備份（P2），或重建 profile：`prepare_demo_save.py live --name DEMO-LIVE2` |
| 整台當機 | — | 立刻切到 V0 影片，繼續講「這是我們的完整流程」 |

## 8. Demo 的 AOOP 對照一覽（講完要回收）

| 你在 Demo 中看到的 | 背後的概念 |
| --- | --- |
| 標題 / 房間 / 小遊戲 / 過場使用同一套轉場 | 多型：`BaseScene` + `SceneManager` |
| 投幣 → HUD 數字跳動 | 封裝 `spend_tokens` + Observer `subscribe` |
| 離開遊戲 → 只結算一次 | `PlaySession._settled` |
| 七款不同遊戲，相同流程 | 抽象 `MinigameScene` + Adapter + Registry |
| 任務進度自己前進 | 事件驅動 `GameEvent` → `QuestManager`（Observer） |
| 關閉再開仍保留 | `ProfileManager` + 原子寫檔 |
| 終章可跳過 | generator 腳本引擎 `CineScene` |
