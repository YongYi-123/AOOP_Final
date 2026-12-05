# TA Meeting Brief — Neon Corner Arcade（AOOP Final Project）

> 給助教的 1–2 頁簡介。完整資料在 `docs/presentation/`，不需要全部閱讀。數據為 2026-12-05 本機實測。

## 1. 專案簡介

**Neon Corner Arcade** 是用 Python／pygame-ce 寫的單人像素街機大廳遊戲。玩家在三個相連房間（HOME、ARCADE FLOOR、PRIZE PLAZA）走動，用 Token 玩七台自製街機遊戲、賺 Ticket、換獎品、布置房間，並可發現一條隱藏主線（三章、三個密室關卡、終章）。
設計重點是「**平台**」：一套共用的場景管理、玩家資料、經濟、存檔與故事系統，讓多款獨立遊戲（各為獨立 package）以 adapter 掛進來。約 7.4 萬行非測試程式碼；兩位組員。

## 2. 目前完成的功能與測試結果

- **遊戲**：七台街機（Retro Racer、Neon Cat Maze、Cat Volleyball、Cat Territory、Starfall Assault、Puzzle Maze、Neon Brawl）＋Lucky Corner／夾娃娃機等內建小遊戲；多存檔 profile、商店、每日任務、角色與房間裝飾；三個密室關卡與終章已實作。
- **測試**：`python run_tests.py` → **346 個測試全數通過**（約 100 秒，headless）。另有以真實按鍵事件驅動 `Game.step()` 的 bot 驗證，終章 `verify_finale.py` 22/22 通過（前置進度為狀態設定，非人工試玩）。
- **尚未做**：完整的人工彩排、在報告用電腦上的驗證；沒有 coverage 報告與 CI。

## 3. 五個主要 AOOP 技術實作

| # | 實作 | 位置 | 一句話 |
| --- | --- | --- | --- |
| 1 | 多型：`BaseScene` / `SceneManager` | `arcade_lobby/scene_base.py` | 同一介面驅動房間、小遊戲、過場與密室；Manager 不知道畫面種類 |
| 2 | 抽象 + Adapter + registry：`MinigameScene` | `minigame.py`、`scenes.py`、`*_scene.py` | 新增遊戲只需一個 adapter 加一筆資料，不動 hub |
| 3 | 封裝：`PlayerProfile`、`PlaySession`、`RewardService` | `player_profile.py`、`rewards.py` | 錢只能經檢查過的方法改變；一次付費只能結算或退款一次 |
| 4 | Observer | `PlayerProfile.subscribe*`、`LocalSession.add_listener` | 資料變動驅動 HUD、自動存檔與主線事件 |
| 5 | 繼承＋資料驅動的故事系統 | `stations.py`（`Prop→Station→LuckyCabinet…`）、`quests.py` | 內容以資料定義；章節進度由擁有物推導而非另存 |

演算法：BFS 距離場（Cat Maze 追捕 AI）、回溯＋唯一解驗證（Cat Territory）、推箱子狀態 BFS（Puzzle Maze 驗證）。
我們**沒有**使用 `abc.ABC`，抽象以基底類別＋duck typing 表達。

## 4. 初步報告與 Demo 方向

- 報告以上述 1–4 點為技術主軸，不逐行講程式碼；準備了 5／10／15 分鐘三個版本，時間確認後選用。
- **Demo**：用預先建立的測試存檔，現場展示「投幣 → 小遊戲 → 結算 → HUD／任務自動更新 → 商店購買」，每一步對應一個 OOP 概念；終章與長關卡以**預錄影片**為主、現場為輔。
- 會使用我們既有的測試捷徑與預設存檔來跳過需數小時的主線（這點需要助教同意，見問題 4）。

## 5. 需要助教確認的問題（依重要性）

1. **報告時間限制**，Demo 是否含在內、Q&A 另計嗎？
2. **評分標準與 AOOP 概念的權重**，是否有指定必須展示的概念？
3. **是否需要展示原始碼；UML／架構圖是否必須**（我們的圖以 Mermaid 產生，可以嗎）？
4. **可否用預先準備的存檔與劇情測試捷徑做 Demo？**
5. **可否用預錄影片展示較長的劇情？**
6. **AI-assisted development 的揭露要求**（形式、位置、是否有限制）？
7. **最終繳交格式與必要文件**，截止時間與平台？
8. 是否需要特別展示演算法／資料結構與測試；兩人貢獻說明是否列入評分？

## 6. 目前最不確定是否符合評分要求的地方

- **完全不知道評分標準與時間限制**：repo 內沒有課程文件，簡報深度與結構目前是推測。
- **「物件導向」的呈現方式**：專案以 hub 層的 OOP 設計為主，小遊戲內部風格不一；不確定評分是否期待 interface／abstract class 等特定機制，或只看概念是否被正確運用。
- **規模與焦點**：專案範圍很大（七款遊戲＋主線），不確定評審更看重「完整度」還是「少量但設計精緻」。
- **AI 輔助的揭露與貢獻歸屬**：git 紀錄無法完整反映實際分工與工具使用，需要明確的揭露格式。
- **已知缺點**：`PlayerProfile` 過大（約 1,000 行）、Retro Racer 以 `sys.modules` 方式整合既有專案、事件為字串型別、測試偏回歸／煙霧，我們會在報告中主動說明。
