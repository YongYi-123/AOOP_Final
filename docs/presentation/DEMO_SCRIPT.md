# DEMO_SCRIPT — 8 分鐘報告版 Live Demo（約 2:30）

> ⚠️ 本文件含**劇情機關**（秘密輸入、Trial 流程）。**只給組員看，不要投影。**
> 本版取代先前的 5/10/15 分鐘 Demo 規劃。正式規則：每組 8 分鐘 Presentation + Live Demo，另有 2 分鐘 Q&A，可用自己的電腦。
> 整體結構（以物件導向為主軸）：S1 世界拼貼 → S2 Scene 繼承樹 → S3 小遊戲整合 → S4 一枚代幣的旅程 → S5 Puzzle Maze → **本文件的 Demo（約 2:30）** → S6 收尾。

## 0. 驗證狀態（請先讀）

**已用 headless 真實按鍵事件實測**（2026-12-05；不是人工操作，沒有看過畫面）：

| 事實 | 結果 |
| --- | --- |
| 進入機台 | 立即扣 1 Token（50→49）；**任務進度與「玩過」次數在離開（結算）時才更新**，遊玩中仍是 0/3 |
| TRY 3 MACHINES | 計算的是**不同機台**（`stats["played"]` 去重）；重玩同一台不會前進。依序離開賽車、Cat Maze 後為 1/3、2/3 |
| Retro Racer 載入 | 首次進入約 1.2 秒（本機）；之後同一次執行內有快取 |
| Retro Racer 流程 | 要按 **Enter 四次**（模式 → 賽道 → 車輛 → 倒數）才開始跑；**遊玩中 ESC 只是暫停**，暫停時按 **Q** 才離開大廳 |
| Retro Racer 離開後 | 算玩過；**0 Ticket、沒有分數**（中途離開算 abandoned）。要跑完整場才有票，現場拿不到 |
| Cat Maze | 在**標題畫面**按 ESC 直接離開；**開始玩之後 ESC 是暫停**（要 ESC → ↓ ↓ → Enter 選 RETURN TO LOBBY）。所以本 Demo 只「看標題畫面就離開」 |
| 結算只發生一次 | 離開後對同一個 `PlaySession` 再呼叫 `settle` 回傳 `None`、`refund()` 回傳 `False`，Token 與次數都不變 ——**但現場看不到**，只能靠 S4 的圖與測試名稱說明 |
| Prize Counter | 第一個分頁 FREE PLAY 的第一項是 Free Play Coupon（12 張）：**E → 再按一次 E 確認**，Tickets 60→48；買不起（例如 COLLECT 分頁第 4 項 `golden_token`，50 張）時，Tickets 與道具都不變 |

**尚未驗證**（務必人工彩排）：每個畫面的實際外觀、對話框、HUD 動畫、暫停畫面是否提示 Q 鍵、Prize Plaza 往返要走多久、音量。

## 1. 事前準備

| # | 工作 | 指令 / 說明 | 備註 |
| --- | --- | --- | --- |
| P1 | 確認環境 | `cd ~/AOOP_Final && source .venv/bin/activate && python -c "import pygame; print(pygame.version.ver)"` | 用 `pygame-ce`（`requirements.txt`），不要同時裝 `pygame` |
| P2 | **備份真實存檔** | `cp -r arcade_lobby/saves arcade_lobby/saves.bak-$(date +%m%d)` | `saves/` 被 git 忽略，沒有版本控制 |
| P3 | 建立 Demo 存檔 | 關閉遊戲後：`python docs/presentation/prepare_demo_save.py live` | 新增輔助腳本，不改遊戲；同名 profile 會拒絕覆蓋；加 `--saves /tmp/x` 可先試跑 |
| P4 | 測試全過 | `python run_tests.py -j 4`（約 100 秒） | 2026-12-05：346 tests OK |
| P5 | **每次彩排後重建存檔** | 彩排會改動 Token、Tickets、任務與道具。用 `prepare_demo_save.py live --name DEMO-LIVE2`（改名）或還原備份 | 正式報告前務必是乾淨的 DEMO-LIVE |
| P6 | 彩排 ≥ 2 次並計時 | `cd arcade_lobby && python main.py`（**不要**加 `--debug`） | 記錄 D1–D6 的實際秒數 |
| P7 | 預先領掉每日獎勵 | HOME 可能彈每日獎勵（`home_room._offer_daily_bonus`） | 跨日會再出現；報告當天開機後先進一次 HOME 領掉再退出重開 |
| P8 | 音量 | `F4` 音訊設定；`M` 靜音 | 賽車有引擎聲，先調好 |
| P9 | 錄影備案 | 見 §5 | |
| P10 | 螢幕 | `F11` 全螢幕；遊戲固定 4:3，左右黑邊正常 | 外接投影機先接好再開遊戲 |
| P11 | 關閉所有舊遊戲視窗 | 否則 `SaveLock` 跳「ARCADE IS ALREADY RUNNING」 | `pkill -f arcade_lobby/main.py` |

### Demo 存檔狀態（`prepare_demo_save.py live`）

| 項目 | 值 |
| --- | --- |
| profile 名稱 | `DEMO-LIVE` |
| 目前任務 | **TRY 3 MACHINES ON THE ARCADE FLOOR**（0/3） |
| 錢包 | 50 Tokens、60 Tickets |
| 已完成 | 開場、導覽、前兩個教學任務 |

## 2. 現有的劇情測試捷徑（全部保留，未被修改）

| 捷徑 | 指令（在 `arcade_lobby/` 下） | 用途 / 備註 |
| --- | --- | --- |
| `play_story.py <stage>` | `python play_story.py new\|vending\|ch1\|trial01\|ch2\|routes\|clues\|solved\|trial02 [--keep]` | 臨時存檔、`--debug` 開啟。**沒有 Trial 03 / 終章 stage** |
| `play_trial01.py` / `play_trial02.py` / `play_trial03.py` | `python play_trial03.py [--vending]`（01/02 有 `--fresh`、`--round`、`--ending`） | 直接進 Trial（可用來錄影） |
| `--debug` | `python main.py --debug` | F5 +10 Tokens、F6 下一天、F7 重置每日任務、F8/F9 測試道具。**Demo 不要開**（F6–F9 變成除錯鍵，音量鍵失效） |
| `verify_finale.py` | `python verify_finale.py [輸出資料夾]` | 約 30 秒，22/22 通過；輸出 23 張終章截圖，可當拼貼／備案素材（需自行確認不劇透） |
| `verify_main_story.py` / `verify_endgame.py` | 同目錄 | 前者可輸出主線截圖；後者約 15–25 分鐘 |
| `prepare_demo_save.py`（**新增**） | `python docs/presentation/prepare_demo_save.py live\|finale` | `finale` 建立三道具＋三試煉完成的存檔，用於錄製終章影片 |
| Legacy Terminal 秘密輸入 | ARCADE FLOOR 的 NEON VEND-O-MATIC 輸入 `UP UP DOWN DOWN LEFT RIGHT LEFT RIGHT B A`（`secret_input.py`；A 是 `A` 鍵不是左） | 錄影用；**報告中不要公開** |

## 3. 主 Demo 路線（目標 2:30；以 `DEMO-LIVE` 從 HOME 開始，計時從進入 HOME 起算）

> 預計時間是目標值，**以彩排實測為準**。每一步的「要說的話」只有一句，操作者不講話，旁白不碰鍵盤。

| 步驟 | 時間 | 操作 | 預期畫面（待彩排確認） | 要說的話 | AOOP 概念 | 可能問題 → 備用方案 |
| --- | --- | --- | --- | --- | --- | --- |
| **D1** | 0:00–0:20 | 在 HOME 往左門走，進 ARCADE FLOOR；沿路帶過貓咪與七台機台 | HOME → 掃描線轉場 → 街機大廳；左上 HUD 50 Tokens / 60 Tickets；右側 Tracker：TRY 3 MACHINES 0/3 | 「畫面切換由 `SceneManager` 負責，它不知道現在是房間還是遊戲，這是多型。」 | 多型（`BaseScene`/`SceneManager`）、組合（`RoomHub`） | 每日獎勵彈窗 → 按 E 領掉（P7）。轉場中連按鍵無效，等 1 秒 |
| **D2** | 0:20–0:35 | 走到 **RETRO RACER** 前按 E，選付費開始 | 對話框詢問費用 → HUD Tokens 50→49 | 「付款在 `PlaySession`；小遊戲自己不知道有代幣。」 | 封裝（`spend_tokens`、`PlaySession`） | 對話選項不同 → 以彩排為準。沒有 Token 時顯示 NOT ENOUGH TOKENS（也是好示範） |
| **D3** | 0:35–1:25 | 載入卡片 → **Enter ×4**（模式 → 賽道 → 車輛 → 倒數）→ 按住 ↑ 開 20–25 秒（左右轉向）→ **ESC（暫停）→ Q** 回大廳 | `LOADING...` 約 1 秒 → 賽車標題與選單 → 倒數 → 賽道（AI 車手可見）→ 暫停 → 回到街機大廳 | 「賽車是獨立的 package，有自己的選單；我們的 adapter 擁有它，並把結果翻譯成 hub 的 `PlayerResult`。」 | 組合（adapter 擁有遊戲）、Adapter、抽象（`MinigameScene`） | **ESC 只是暫停，一定要再按 Q**。忘了 → 再按 ESC 解除暫停、再 ESC、Q。載入失敗 → 房間會自動退款（有測試）。引擎聲太大 → `M`。Enter 太快漏掉 → 看畫面再按 |
| **D4** | 1:25–1:40 | 回大廳，看 Tracker | Tracker 變 **1/3**；Token 仍 49 | 「任務進度是事件觸發的：離開遊戲的瞬間才計入，賽車完全不知道任務存在。」 | Observer、事件驅動、資料驅動 | 若沒更新 → 稍等 1 秒；仍沒有 → 備案：直接講並切到備案影片 V0 |
| **D5** | 1:40–1:55 | 走到 **NEON CAT MAZE** 按 E 付費 → 標題畫面**直接按 ESC** 離開 | 另一個 package 的標題畫面（`START / HOW TO PLAY`）→ 回大廳；Tracker **2/3**；Token 48 | 「第二款、完全不同的 package，同一套流程。」 | 多型、Registry（`MINIGAME_SCENES`） | **千萬不要先按開始再 ESC**（開始後 ESC 是暫停）。若不小心開始了：ESC → ↓ ↓ → Enter（RETURN TO LOBBY）。不要提「進去就算玩過」以免被追問 |
| **D6** | 1:55–2:30 | 經 HOME 走到 PRIZE PLAZA，在 PRIZE COUNTER 按 E → 第一項 Free Play Coupon：**E，再 E 確認** → **→ ×3** 到 COLLECT → **↓ ×3**（`golden_token`）→ **E、E** | 獎品櫃台視窗；Tickets 60→48，出現 `FREE PLAY COUPON` 提示；買不起時 Tickets 仍 48、沒有道具 | 「買不起時什麼都不會改，這是封裝；發獎也是同一條 `RewardService` 路徑。」 | 封裝、責任分離（`RewardService`） | 往返兩次轉場加走路約 15–20 秒，**最容易超時**。超時就只做買 Coupon 的第一步，略過「買不起」。確認兩次 E 之間間隔 >0.25 秒（確認框會忽略太快的按鍵） |

**預估**：彩排前的合理估計是 2:30–2:50。超時時的砍法（依序）：D6 的「買不起」→ D5 → D1 的貓咪帶過。**D2–D4（賽車＋Tracker）是最低保留。**

## 4. 與簡報的銜接

| 時間點 | 簡報 | 說什麼 |
| --- | --- | --- |
| S5 結束 → Demo | S5（Puzzle Maze）最後一句 | 「接下來用賽車看這些物件怎麼合作。」切到遊戲視窗（遊戲事先開在 HOME、DEMO-LIVE） |
| Demo → S6 | D6 結束 | 回到投影片，S6 先講缺點與分工，再用「加第八款遊戲要改幾處」收尾 |
| 不切 IDE | — | 代表性程式碼都放在 S3／S4（`MINIGAME_SCENES`、`PlaySession`）；完整程式碼留到 Q&A |

## 5. 預錄素材清單（供投影片與備案）

| ID | 內容 | 長度 | 用途 | 怎麼錄 |
| --- | --- | --- | --- | --- |
| V0 | **Demo 全程備案**（D1–D6） | ~2:30 | 現場出狀況時切過去 | 正式彩排時順便錄；用乾淨的 DEMO-LIVE |
| V1 | **S1 世界拼貼**（5–8 個各 2–3 秒片段：Puzzle Maze、Trial 房間、Finale、Lucky Corner、Neon Brawl、賽車） | 10–15 秒 | S1 | 不要拍到謎題解答／終章結局台詞；請兩人確認 |
| V2 | **S5 Puzzle Maze 剪輯**（機關與裝甲怪） | ~12 秒 | S5 | 從街機進入 Puzzle Maze 錄；內容待確認不劇透 |
| V3 | 一場完整比賽拿到 Ticket 的片段 | 15–20 秒 | 補足「現場看不到票增加」 | 賽車跑完一場，或 STARFALL / 其他遊戲拿到 Ticket |
| V4 | 終章片段（選配） | 15–20 秒 | S1 拼貼或 Q&A 備用 | 用 `prepare_demo_save.py finale` 存檔錄 |
| V5 | `python run_tests.py -j 4` 全綠輸出 | 剪成 5–10 秒 | S6 或 Q&A | |

影片放在簡報資料夾，用**本機播放器**（不要依賴網路）；內嵌影片在 PowerPoint 的相容性風險高，每支都另備 PNG 截圖。

## 6. 哪些內容直接不展示

終章與 Trial 的現場操作、Dungeon Maze 本體、Cat Territory / Starfall / Volleyball / Neon Brawl（只在 S1 拼貼、S3 截圖條出現）、Lucky Corner、夾娃娃機、扭蛋、衣櫃、裝飾、每日任務、開場過場、角色創建、音訊設定。

## 7. 可能出錯清單（現場速查）

| 問題 | 症狀 | 處理 |
| --- | --- | --- |
| 舊視窗沒關 | 「ARCADE IS ALREADY RUNNING」小視窗 | 關閉舊的；`pkill -f main.py` |
| 跨日 | HOME 彈每日獎勵 | 按 E 領取；P7 先領掉 |
| ESC 沒有離開賽車 | 畫面只是暫停 | 再按 Q（賽車暫停時）；Cat Maze 開始後則 ESC → ↓ ↓ → Enter |
| 賽車載入失敗 | 錯誤卡片 `COULD NOT START RETRO RACER` | 按 ESC 回大廳（會自動退款）；直接改播 V0 |
| 音訊裝置不存在 | 終端機印 `[audio] OFF` | 正常，靜音繼續 |
| 按鍵無反應 | 轉場 wipe 中輸入被忽略 | 等 ~1 秒；不要連按 |
| Tracker 沒更新 | 看起來停在 0/3 | 進度在離開遊戲後才更新；多等 1 秒 |
| 存檔已被改 | Token/Tickets 與預期不同 | 重建 profile（P5） |
| 整台當機 | — | 立刻切 V0，繼續講；Q&A 再說明 |
| 結果 `+0 TICKETS` | 賽車中途離開必為 0 | 本來就預期；不要承諾票數，用 V3 補 |

## 8. Demo 的 AOOP 對照（講完要回收）

| 你在 Demo 中看到的 | 背後的概念 |
| --- | --- |
| 房間／遊戲／選單共用同一種轉場 | 多型：`BaseScene` + `SceneManager` |
| 投幣 → HUD 跳動、買不起不改任何東西 | 封裝：`spend_tokens`、`RewardService` |
| 賽車與 Cat Maze 同一套離開流程 | 抽象 + Adapter + Registry（`MinigameScene`、`MINIGAME_SCENES`） |
| Tracker 在離開時自己前進 | Observer + 事件驅動（`GameEvent` → `QuestManager`） |
| 賽車有自己的選單，hub 不管 | 組合：adapter 擁有遊戲物件，遊戲保有自己的 UI |
| （看不到，但要說）只結算一次 | `PlaySession._settled`；測試 `test_rewards.py` |
