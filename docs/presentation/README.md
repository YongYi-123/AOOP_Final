# 期末報告與 Demo 準備文件（`docs/presentation/`）

AOOP Final Project — **Neon Corner Arcade**。這個資料夾是「把完成的專案變成一場期末報告」的整套規劃，由閱讀目前 `main`（`bd0b53a`）的實際程式碼整理而成。
**本次沒有修改任何遊戲程式碼、沒有刪除或清理任何檔案、沒有移除任何劇情測試捷徑。** 新增的只有本資料夾（10 份文件含 TA_MEETING_BRIEF、本 README、1 支 Demo 存檔輔助腳本）。

> ⚠️ 含劇情機關的文件（`DEMO_SCRIPT.md`）只給組員，不要投影。
> ⚠️ 標「待人工確認」的內容（特別是 `TEAM_CONTRIBUTIONS.md`、AI 揭露）必須由兩位組員確認後才能放進簡報。

## Executive Summary（一頁版）

**專案**：用 pygame-ce 寫的單人像素街機大廳（約 7.4 萬行非測試 Python）。三個房間（HOME / ARCADE FLOOR / PRIZE PLAZA）、七台自製街機遊戲（各為獨立 package）、Lucky Corner 與夾娃娃機等內建小遊戲、一條隱藏主線（三章＋三個密室關卡＋終章 THE LOST SIGNAL）。

**報告規則與主軸**：每組 8 分鐘 Presentation + Live Demo、2 分鐘 Q&A（12/14 或 12/21）。主題「用物件導向蓋一座會長大的街機」，以 OOP 為核心、作品為證據；演算法降為一句話與 Q&A 備用。

**技術核心（詳見 `AOOP_CONCEPTS.md`；8 分鐘版實際講四項：Scene 多型、小遊戲整合、封裝＋Observer、Puzzle Maze 繼承/多型/驗證）**
1. **Scene 堆疊＋多型**：`BaseScene` / `SceneManager`——同一介面撐起房間、小遊戲、過場與密室。
2. **小遊戲整合**：`MinigameScene` 契約＋Adapter＋`MINIGAME_SCENES` registry——新增遊戲不動 hub。
3. **封裝與「恰好一次」的結算**：`PlayerProfile` / `PlaySession` / `RewardService`。
4. **Observer**：Profile 變動驅動 HUD、自動存檔與主線事件。
5. **資料驅動的故事系統**：`GameEvent` → `QuestManager`；章節進度由擁有物推導。
（演算法亮點：BFS 距離場、回溯＋唯一解驗證、推箱子狀態 BFS。）

**實測狀態（2026-12-05）**
- ✅ `python run_tests.py -j 4`：**346 個測試全部通過**（101 秒）。
- ✅ `verify_finale.py`：**22/22** bot 檢查通過（真實按鍵事件；前置進度為狀態設定，非人工試玩）。
- ✅ 遊戲可啟動（headless）；Demo 存檔工具在 throw-away 資料夾驗證。
- ❓ **沒有人工完整彩排**、沒有在報告用電腦上驗證、課程評分標準**未知**（時間規則已公布：8+2 分鐘）。

**最大風險（皆為流程，不是程式）**：沒有彩排與凍結版本（目前其他 session 仍在修改工作樹）、存檔備份、AI 揭露內容未確認、Demo 的隨機性（Ticket 結果）。
**最該主動承認的缺點**：`PlayerProfile` 過大（1,002 行）、Retro Racer 以 `sys.modules` 整合、事件為字串、測試偏回歸/煙霧、無 CI。

## 閱讀順序

| 順序 | 文件 | 內容 | 誰要讀 |
| --- | --- | --- | --- |
| 1 | [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) | 專案概念、功能、玩家流程、規模、最值得展示的功能 | 全員 |
| 2 | [AOOP_CONCEPTS.md](AOOP_CONCEPTS.md) | **最重要**：每個 OOP 概念對應的程式碼、說法、Demo 方式；真/假 pattern 分辨；5 個技術核心 | 全員（必讀） |
| 3 | [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md) | Mermaid 架構圖 / class diagram / sequence diagram | 做簡報的人 |
| 4 | [PRESENTATION_OUTLINE.md](PRESENTATION_OUTLINE.md) | **8 分鐘版**（官方規則）：S1–S6 + Live Demo 的時間、分工、備用頁 | 全員 |
| 5 | [DEMO_SCRIPT.md](DEMO_SCRIPT.md) | 2:30 Demo（賽車＋Cat Maze 標題＋Plaza 購買）、準備、備案、影片清單、故障排除 | 操作者 |
| 6 | [TEAM_CONTRIBUTIONS.md](TEAM_CONTRIBUTIONS.md) | 依 git 整理的貢獻（需要兩人確認）、AI 揭露的已知事實 | 全員 |
| 7 | [DEMO_READINESS.md](DEMO_READINESS.md) | 實測結果、P0/P1/P2 問題、限制、素材與套件來源 | 全員 |
| 8 | [PRESENTATION_QA.md](PRESENTATION_QA.md) | 22 題可能的提問與參考答案、對應程式碼與追問 | 全員（背熟概念，不要背稿） |
| 9 | [QUESTIONS_FOR_TA.md](QUESTIONS_FOR_TA.md) | 週一問助教的六個優先問題＋記錄表（已公布的規則不再問） | 週一前 |
| 週一 | [TA_MEETING_BRIEF.md](TA_MEETING_BRIEF.md) | 給助教的 1–2 頁簡介＋問題清單（不需要讓助教讀其他文件） | 週一直接給助教 |
| — | [prepare_demo_save.py](prepare_demo_save.py) | **新增的輔助腳本**：建立 DEMO-LIVE / DEMO-FINALE profile（不改遊戲程式） | 操作者 |

## 建議的下一步（依序）

1. 週一問助教（QUESTIONS_FOR_TA Q1–Q6），把答案填回記錄表。
2. 兩位組員一起校對 TEAM_CONTRIBUTIONS，並補上 AI 使用的真實描述。
3. 在報告用電腦上：安裝、跑 `run_tests.py`、備份 `saves/`、`prepare_demo_save.py live`、**照 DEMO_SCRIPT 彩排兩次並計時**。
4. 依 8 分鐘版（PRESENTATION_OUTLINE）製作投影片，用 SYSTEM_ARCHITECTURE 的 Mermaid 圖匯出成圖片。
5. 錄備案影片；凍結版本（`git tag demo-freeze`）。

## 本次分析的方法與限制

- 讀了的內容：`scene_base.py`、`minigame.py`、`scenes.py`、`rewards.py`、`player_profile.py`（錢包/Observer 區段）、`machine.py`、`stations.py`、`room.py`、`room_scene.py`（`BaseRoomScene` 付費/結算區、`RoomHub`）、`local_session.py`、`game.py`、`quests.py`/`story.py`（核心 class）、`finale_scene.py`/`finale_flow.py`（結構）、`neon_brawl_scene.py`、`retro_racer_scene.py`（載入與輸入）、`neon_cat_maze/pathing.py`、`cat_territory/solver.py`、`puzzle_maze/solver.py`/`validator.py`（檔頭）、`docs/DEVELOPER_GUIDE.md`；以及 git 歷史的作者統計。
- **沒有逐檔讀完所有約 74k 行**；各遊戲內部規則（如 Retro Racer 物理、Puzzle Maze 地圖）只抽查結構。報告中引用的行號請在報告前再對一次（其他 session 仍可能修改檔案，行號已在寫作過程中漂移過一次）。
- 與 `docs/DEVELOPER_GUIDE.md` 不一致處：測試數（文件約 300，實測 346）。
- **Mermaid 圖沒有經過渲染測試**（本環境沒有 mermaid-cli）；只檢查了括號平衡與關係符號。貼到 mermaid.live 時若有語法錯誤，請依錯誤訊息微調。
- 沒有取得任何課程文件，因此**不引用任何評分標準**。
