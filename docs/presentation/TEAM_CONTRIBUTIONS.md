# TEAM_CONTRIBUTIONS — 組員貢獻整理

> **這份文件只根據 Git history 與 repo 中可見的檔案推得，不能代表真實工作量。** 無法由 repo 證實的項目一律標「**待人工確認**」。
> 請兩位組員一起看過、修正後再放進簡報。**不要用 commit 數量當成工作量比較**（見 §5）。
> 方法：`git shortlog`、`git log --author`、`git log --numstat`（不含 `.md/.json/.png`，不含 merge）、各檔案 `git log --format=%an -- <file>`。資料截止於 `main` 的 `bd0b53a`（2026-12-05）。

## 0. Git 作者名稱對照

| Git 作者 | 對應 | 備註 |
| --- | --- | --- |
| `YongYi-123`（373，含合併 5）＋ `yongyi`（2） | 組員 **A**（repo 擁有者；GitHub 為 `YongYi-123/AOOP_Final`） | 兩個名稱屬同一組 email domain，**推測是同一人用兩個 git config，待確認** |
| `nora950817`（239，含合併 19） | 組員 **B** | |
| `Codex`（16） | **AI 程式助理**（OpenAI Codex 的 commit 署名），全部在 2026-12-04，內容為 Trial 03 | 不是第三位組員；見 §6 |

非合併 commit：A 約 356、B 約 220、Codex 16。逐月（非合併）：2026-10 A 132 / B 113；2026-11 A 224 / B 107；2026-12 A 7 / Codex 16。

> ⚠️ 簡報裡的「A / B」請換成你們真實的姓名，並確認 GitHub handle 與真人的對應。

## 1. 以程式碼領域看貢獻（依 git 紀錄）

### 1.1 組員 A（YongYi-123）— Hub 平台、經濟、故事、音訊、四款遊戲

| 領域 | 證據（檔案 / 路徑） | git 訊號 |
| --- | --- | --- |
| **Hub 核心**：`Game`、`SceneManager`、`RoomHub`、`BaseRoomScene`、三個房間、`Station/Prop` | `game.py`、`scene_base.py`（9 commit 全為 A）、`room_scene.py`（22 vs B 1）、`room.py`、`stations.py` | 絕大多數 `arcade_lobby/` 提交（298 個觸及 `arcade_lobby/` 的 commit，B 有 42、Codex 有 15） |
| **玩家資料與經濟**：`PlayerProfile`、`ProfileManager`、`rewards.py`（`PlaySession`/`RewardService`）、`inventory`/`item_registry`、每日任務、`save_io`、`save_lock` | `player_profile.py`（20 vs B 1）、`rewards.py`（6）、`profile_manager.py`（3） | 專案最早的 commit（2026-10-05）即為「arcade currency foundation」 |
| **故事系統**：`quests.py`、`story.py`、`quest_ui.py`、Miao Meow、Mochi、導覽、Legacy Terminal、Trial 01（`golden_age_*`）、Trial 02（`unbeaten_*`）、終章 `finale_*`/`visitors.py` | `quests.py`（19 vs Codex 1）、`story.py`（8）、`golden_age_scene.py`（5）、`unbeaten_scene.py`（1）；終章至少 6 個 commit 於 2026-12-05 由 A 提交 | 終章的 **作者待人工確認**：commit 署名是 A，但可能使用 AI 輔助產生（見 §6） |
| **hub 內建小遊戲**：NEON 21、Coin Pusher、Pinball、Spin/Hi-Lo、NEON CLAW、扭蛋、HAPPY BREAKOUT.EXE | `neon21*.py`、`coin_pusher*.py`、`pinball*.py`、`claw_*.py`、`golden_age*`… | 主要為 A |
| **音訊**：`audio_manager.py`、`audio_synth.py`（程式合成 111 個 wav） | `audio_manager.py`（A 19、B 6）、`audio_synth.py`（A 13） | B 有參與音樂切換與音量控制（2026-10-10 的 commit 訊息） |
| **角色創建、貓咪群、顯示/輸入** | `character_creator.py`、`cat_colony.py`、`display.py`、`controls.py`… | 多為 A（`cat_colony.py` B 有 1） |
| **獨立遊戲 package**：`neon_cat_maze`（全為 A）、`galaxy_defender`（全為 A）、`retro_racer`（A +7.7k 行 / 20 commits）、`pixel_volleyball`（A +1.9k / 15 commits） | 見 §2 | |
| **測試與驗證工具**（hub 端）：`test_*.py`、`verify_main_story.py`、`play_story.py`、`run_tests.py`、「test-suite cut」整理（PR #15） | `run_tests.py`、`docs/DEVELOPER_GUIDE.md` | 作者待確認（可能含 AI 協助） |

### 1.2 組員 B（nora950817）— 解謎冒險、格鬥、整合 adapter、多款小遊戲

| 領域 | 證據 | git 訊號 |
| --- | --- | --- |
| **PUZZLE MAZE（Dungeon Maze）**整個 package | `puzzle_maze/`（+13.7k 行；111 個 commit；A 5、Codex 1）；含 JSON 地圖、`validator.py`/`solver.py`（BFS 驗證）、`session.py`、`migration*.py`、cozy studio / forgotten workshop / Dev Room（2026-11-15/16 的 `feature/kevin-cozy-studio`） | 最大單一 package；2026-10-12 起 |
| **NEON BRAWL** 整個 package | `neon_brawl/`（+4.5k 行；41 commit；A 2）、`neon_brawl_scene.py`（4 commit 全為 B）、Boss AI、戰鬥模型、district 場景、音樂、後續 Trial 02 內戰鬥的基礎 | 2026-11-15 起 |
| **CAT TERRITORY / CAT MINESWEEPER** | `cat_territory/`（+910）、`cat_minesweeper/`（+587）：生成器、回溯求解器（`solver.py`）、唯一解驗證 | 2026-10-10 |
| **CAT VOLLEYBALL** | `pixel_volleyball/`（B +1.4k／11 commit，A +1.9k／15 commit）；`ai.py`、`smash.py`、`old_ticket.py` 等；首個 commit 為 B「reuse standalone pixel volleyball in arcade expansion」→ **原始獨立版的作者待人工確認** | 兩人共同 |
| **RETRO RACER 擴充**：結果模型與防重複結算、賽道場景選擇、drift 效果、個人賽車解鎖與車庫（`racing_progression/`） | `retro_racer/`（B +2.2k／32 commit，A +7.7k／20 commit）；2026-10-10 一批 `feat/test: racer …` | **原始 Retro Racer 引擎的作者待人工確認**（第一個 retro_racer commit 是 A；B 的 commit 數更多但行數較少） |
| **Adapter 與整合**：`retro_racer_scene`、`pixel_volleyball_scene`、`cat_territory_scene`、`neon_brawl_scene`、`puzzle_maze.lobby_scene`；Secret Item 03 的 Grey Pixel 事件連結（`puzzle_maze/secret45.py`） | `retro_racer_scene.py`（A 10 / B 3）、`neon_brawl_scene.py`（B 4）、`cat_territory_scene.py`（A 3 / B 3） | 「exactly-once lobby settlement」測試由 B 的 commit 描述可見 |
| **彩蛋**：`idle_cat_nap.py`（貓咪聚集午睡） | commit `23debf1` | B |
| **各 package 的測試**（`puzzle_maze/tests` 181 次檔案異動、`neon_brawl/tests`…） | | B |
| **PR 流程**：在 GitHub 上合併了 19 個 merge commit（含 `#1`–`#17` 中的多個） | `git log --merges` | **合併者不一定是作者**（B 同時合併自己與 A 的分支），不可當成「審查貢獻」直接引用；是否有實質 code review → 待確認 |

### 1.3 共同 / 交叉項目

- **整合**：每款獨立遊戲的 adapter 與結算規則是 A（hub）與 B（遊戲/adapter）交界；兩人都修改過 `retro_racer_scene.py`、`cat_territory_scene.py`、`pixel_volleyball_scene.py`、`audio_manager.py`。
- **Secret Item / Chapter 的「謎題 hook」**：Secret 01（Retro Racer）、02（Claw）、03（Dungeon Maze）分別在不同 package 內觸發 `secret_item_found` 事件，由故事系統接收（A 的 `quests.py` + B 的 `puzzle_maze/secret45.py` 等）。
- **文件/驗證報告**：repo 根目錄與各 package 的 `*_REPORT.md`、`*_VERIFICATION.md`（多為中文，作者待確認）。

## 2. 小遊戲 × 作者對照（git 訊號；非權威）

| 遊戲 | 主要 git 訊號 | 判定 |
| --- | --- | --- |
| RETRO RACER | A 的 commit 首建（2026-10-05）；B 後續擴充（結果、場景選擇、drift、解鎖） | **共同；原始作者待人工確認** |
| NEON CAT MAZE | 全為 A（9 commit，+3.5k 行） | A |
| CAT VOLLEYBALL | 首建為 B「reuse standalone…」；A 15 commit、B 11 commit | **共同；待人工確認** |
| CAT TERRITORY / CAT MINESWEEPER | 主要為 B | B（A 少量） |
| STARFALL ASSAULT（galaxy_defender） | 全為 A | A |
| PUZZLE MAZE | 主要為 B（Codex 1、A 5） | B |
| NEON BRAWL | 主要為 B（A 2） | B |
| NEON 21 / Coin Pusher / Pinball / NEON CLAW / 扭蛋 | 全為 A | A |

## 3. 共同完成的系統與整合/測試工作

| 工作 | 內容 | 備註 |
| --- | --- | --- |
| 系統整合 | `MINIGAME_SCENES` registry、adapter、結算一次、音訊路由（`GameSoundBus`） | 兩人皆有 commit |
| 單人化重構 | 移除雙人模式、存檔遷移（`profiles.json.pre-single-player`） | A 為主；待確認 |
| 測試 | 全專案 346 tests（hub 232 + 各 package 114）；`run_tests.py` 統一入口；曾有 ~3,775 → ~300 的精簡（commit 為 A，PR #15 `chore/cleanup-and-test-cut`） | 見 DEMO_READINESS |
| Bot 端到端驗證 | `verify_main_story.py`、`verify_endgame.py`、`verify_finale.py` | 作者待確認 |

## 4. 建議的報告分工（給你們討論用，非定案）

| 段落（8 分鐘版，見 PRESENTATION_OUTLINE） | 建議 | 理由 |
| --- | --- | --- |
| S1 世界拼貼、S2 Scene 繼承樹、S4 一枚代幣的旅程（封裝/Observer） | A | 這些是 A 的核心系統（hub、經濟、存檔） |
| S3 小遊戲整合（Adapter/registry）、S5 Puzzle Maze | B | B 寫了 Puzzle Maze 與多數 adapter／整合測試 |
| Live Demo（2:30） | A 操作 / B 旁白（或反過來） | 操作者看螢幕、旁白者看評審 |
| S6 收尾（限制、分工、AI 揭露） | A + B | 各講自己的部分；歸屬須兩人確認 |

**兩位都必須能回答的核心架構問題**（見 [PRESENTATION_QA.md](PRESENTATION_QA.md)）：
1. 一次投幣玩遊戲，從按 E 到 Ticket 入帳，會經過哪些物件？（SYSTEM_ARCHITECTURE §4.2）
2. `MinigameScene` 與 adapter 是什麼？新增一款遊戲要改哪裡？
3. `PlaySession` 為什麼只能結算一次？
4. 玩家資料如何被 HUD / 自動存檔 / 故事共享？（Observer）
5. 主線如何不依賴任何一款小遊戲？（`GameEvent` + `QuestManager`）
6. 你們各自的系統有哪些已知缺點（避免被問倒）。

## 5. 為什麼不能只看 commit 數

- A 的 commit 較多（約 356 vs 220），但 B 的 `puzzle_maze`（約 13.7k 行）與 `neon_brawl`（約 4.5k 行）是兩個完整遊戲；A 有大量 hub 整合、UI 微調、除錯與重構 commit。
- 有些 commit 是 merge、文件、截圖、自動化重構（含 AI 輔助）— 不等於人力工作量。
- 行數（`numstat`）會被重寫、生成資料（JSON 地圖）、大型美術程式碼放大。
- **結論**：以「負責的系統」描述，而不是排名。

## 6. AI 輔助開發 — 目前能從 repo 證實的事（揭露用）

| 事實 | 證據 |
| --- | --- |
| 有 16 個 commit 的作者署名為 `Codex <codex@openai.com>`（全為 2026-12-04，Trial 03 THE FINAL LOCK 的設計、謎題、美術與流程） | `git log --author=Codex` |
| 有一個 PR 分支名稱含 `claude/`（`claude/cat-volleyball-smash-51cdeb`，PR #3，貓咪排球 smash） | `git log --merges` |
| `.claude/` 目錄的設定曾被提交（2 行）；專案根目錄的 `*_REPORT.md` / `FINALE_*` / `STORY_BIBLE_CURRENT.md` 等文件為工具生成風格 | `git log -- .claude`、檔案內容 |
| **無法從 repo 證實**：其他部分（包含終章 `finale_*`、hub 重構、文件）有多少由 AI 撰寫、由誰審查 | → **請兩位組員誠實列出**：使用的工具、用途、哪些程式碼由 AI 產生、你們如何審查與測試 |

> 報告時 S6（收尾）的 AI 揭露必須與上述事實一致，再加上你們真實的使用方式。**不要寫成「全部手寫」或「完全沒用 AI」**，也不要把 AI 產生的部分說成自己設計。是否需要特定揭露格式 → 問 TA（QUESTIONS_FOR_TA Q6）。
