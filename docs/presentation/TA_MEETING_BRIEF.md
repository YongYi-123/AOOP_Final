# TA Meeting Brief — Neon Corner Arcade（AOOP Final Project）

> 給助教的 1–2 頁簡介（12/7 討論用）。完整資料在 `docs/presentation/`，不需要全部閱讀。數據為 2026-12-05 本機實測。
> 已知規則：8 分鐘 Presentation + Live Demo、2 分鐘 Q&A、需準備 PPT 與 Demo 檔案、可用自己的電腦。

## 1. 專案簡介

**Neon Corner Arcade** 是用 Python／pygame-ce 寫的單人像素街機大廳遊戲。玩家在三個相連房間（HOME、ARCADE FLOOR、PRIZE PLAZA）走動，用 Token 玩七台自製街機遊戲、賺 Ticket、換獎品，並可發現一條隱藏主線（三章、三個密室關卡、終章）。
設計重點是「**平台**」：共用的場景管理、玩家資料、經濟、存檔與故事系統，讓多款獨立遊戲（各為獨立 package）以 adapter 掛進來。兩位組員。

## 2. 目前完成的功能與測試結果

- **遊戲**：七台街機（Retro Racer、Neon Cat Maze、Cat Volleyball、Cat Territory、Starfall Assault、Puzzle Maze、Neon Brawl）＋Lucky Corner／夾娃娃機等內建小遊戲；多存檔 profile、商店、每日任務；三個密室關卡與終章已實作。
- **測試**：`python run_tests.py` → **346 個測試全數通過**（約 100 秒，headless）。另有以真實按鍵事件驅動 `Game.step()` 的 bot 驗證；終章 `verify_finale.py` 22/22 通過（前置進度為狀態設定，非人工試玩）。
- **尚未做**：人工完整彩排、在報告用電腦上的驗證；沒有 coverage 報告與 CI。

## 3. 報告主題與技術實作（以物件導向為主軸）

**主題**：用物件導向蓋一座會長大的街機。**主張**：換一款遊戲、加一條劇情，不用改引擎，因為每一層只依賴契約。

| # | 實作 | 位置 | 一句話 |
| --- | --- | --- | --- |
| 1 | 繼承與多型：`BaseScene` / `SceneManager` | `arcade_lobby/scene_base.py` | 約 50 個 Scene 子類別；Manager 不知道畫面種類 |
| 2 | 抽象 + Adapter + registry：`MinigameScene` | `minigame.py`、`scenes.py`、`*_scene.py` | 新增遊戲＝一個 adapter＋registry 一行＋機台資料一筆 |
| 3 | 封裝與 Observer：`PlayerProfile`、`PlaySession`、`RewardService` | `player_profile.py`、`rewards.py` | 錢只能經檢查過的方法改變；一次付費只能結算或退款一次；資料變動驅動 HUD／存檔／任務 |
| 4 | 繼承、多型與驗證：Puzzle Maze | `puzzle_maze/puzzles.py`、`combat.py`、`enemies.py`、`integrity.py` | 機關與怪物各自覆寫行為；關卡由組合的 validator 驗證 |

演算法（只用一句話帶過，其餘放 Q&A 備用）：Cat Territory 的回溯求解＋唯一解驗證；Cat Maze 的 BFS 距離場；Puzzle Maze 的推箱子狀態 BFS。
我們**沒有**使用 `abc.ABC`／`Protocol`；抽象以基底類別與 duck typing 表達。

## 4. 初步報告與 Demo 方向（共 8 分鐘，含 0:35 緩衝）

| 時間 | 內容 |
| --- | --- |
| 0:40 | S1 世界拼貼（10–15 秒剪輯／截圖：Puzzle Maze、Trial、終章…） |
| 0:40 | S2 Scene 繼承樹（每個節點放遊戲縮圖） |
| 1:00 | S3 小遊戲如何接進來（契約、registry、adapter 不到 40 行） |
| 1:00 | S4 一枚代幣的旅程（封裝、Observer、只結算一次） |
| 1:00 | S5 Puzzle Maze 的機關與怪物（繼承、多型、驗證） |
| 2:30 | **Live Demo**：大廳走動 → 賽車（付費、載入、遊玩、離開）→ 任務 Tracker 自動前進 → Cat Maze 標題畫面 → Plaza 買 Free Play Coupon、再試一次買不起 |
| 0:35 | S6 限制、分工、AI 揭露 |

- **Demo 不切 IDE**，代表性程式碼放在投影片；完整程式碼留到 Q&A。
- 使用預先建立的測試存檔（跳過數小時的主線）；無法現場操作的內容（Puzzle Maze、Trial、終章）用 10–15 秒預錄剪輯或截圖。
- 現場**不會**看到 Ticket 增加（賽車中途離開為 0 張），也看不到「只結算一次」的保護；兩者用圖與測試說明。

## 5. 需要助教確認的問題（依重要性）

1. **方向與比例**：以物件導向為主軸、作品當證據，重心與比例符合期待嗎？
2. **課堂概念清單**：評分依哪些具體概念？沒有使用 `abc`／`Protocol` 會影響嗎？
3. **演算法**：需要對應課堂教過的特定演算法嗎？一句話帶過可以嗎？需要複雜度分析嗎？
4. **UML 與程式碼**：簡化版 UML＋投影片上的程式片段（不切 IDE）可以嗎？附錄頁可以事先放嗎？
5. **Demo 方式**：預備存檔、劇情捷徑與預錄剪輯可以嗎？是否要在現場說明哪些是預錄？
6. **揭露與貢獻**：AI 輔助開發要如何揭露？兩位組員貢獻是否要說明、是否個別評分？主動說明設計缺點是否有影響？

## 6. 目前最不確定是否符合評分要求的地方

- **評分標準未知**：repo 內沒有課程文件，簡報重心與深度是推測。
- **物件導向的呈現方式**：專案以 hub 層的 OOP 設計為主，小遊戲內部風格不一；不確定評分是否期待 interface／抽象類別等特定機制。
- **規模與焦點**：七款遊戲加主線，不確定評審看重「完整度」還是「少量但設計精緻」。
- **AI 輔助的揭露與貢獻歸屬**：git 紀錄無法完整反映實際分工與工具使用。
- **已知缺點**：`PlayerProfile` 過大（約 1,000 行）；Retro Racer 以 `sys.modules` 整合既有專案；事件為字串型別；`PuzzleObject` 的多型只是部分（有些子類別是標記型別、管理器仍有 `isinstance`）；測試偏回歸／煙霧。
