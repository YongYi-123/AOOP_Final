# DEMO_READINESS — 技術檢視與 Demo 準備度

> 檢視日期 2026-12-05，對象：`main` 分支（HEAD `bd0b53a`，本機 WSL2 / Python 3.12.3 / pygame-ce 2.5.8）。
> 本階段**只分析、不修改任何遊戲程式碼**；所有劇情測試捷徑原樣保留。本資料夾新增的 `prepare_demo_save.py` 是新工具，不屬於遊戲程式碼。
> 標籤：✅ 本次實際執行並看到結果 ｜ 📖 只讀程式碼/文件 ｜ ❓ 無法在此環境驗證（需要真人 / 真實硬體）

## 1. 已驗證的事實（我實際跑過的）

| 項目 | 結果 | 方法 |
| --- | --- | --- |
| 全部自動測試 | ✅ **346 tests 全數通過**（101 秒） | `.venv/bin/python run_tests.py -j 4`：arcade_lobby 232、retro_racer 7、cat_minesweeper 7、cat_territory 6、galaxy_defender 19、neon_brawl 17、neon_cat_maze 27、pixel_volleyball 7、puzzle_maze 24 |
| 終章端到端 | ✅ **22/22 檢查通過**、23 張截圖（30 秒） | `python verify_finale.py <tmp>`：用真實按鍵事件從 Legacy Terminal 跑到開門、片尾、存檔、重載；**前置六個目標是狀態設定，不是人工試玩**（腳本自己有註明） |
| 啟動 | ✅ `python main.py`（dummy 視訊/音訊）運行 8 秒無例外、無錯誤輸出（被 `timeout` 終止） | 只證明能啟動，**沒有人看過畫面** |
| 預備存檔工具 | ✅ `prepare_demo_save.py live` / `finale` 在 throw-away 資料夾建立 profile；重複建立會拒絕；真實 `saves/` 未被改動 | |
| 機台進出流程 | ✅ headless 探針：進入機台→立即離開，Token −1、遊玩次數 +1、教學任務由 `arcade_explorer` 前進到 `earn_some_rewards` | 見 DEMO_SCRIPT D2–D5。補充：賽車需 ESC→Q 離開，Cat Maze 遊玩中 ESC 只是暫停；中途離開 0 張 Ticket 但仍計一次遊玩 |
| 全部 7 台機台可建立 adapter | ✅ `create_minigame_scene` 對 7 個機台皆回傳真實 scene（`failed == False`）；Arcade Floor 沒有殘留的 `SOON` 空機台 | 探針 |
| 沒有未提交的遊戲程式碼 | ✅ `git status` 僅有 README、`docs/` 的未追蹤項目（不屬於我；是其他並行 session 或你們的工作） | 見 §3 P0-3 |

### ❓ 尚未驗證（務必由人完成）

- 在**實際報告用電腦**＋投影機上啟動、全螢幕、音量。
- 從標題畫面用鍵盤實際走一遍 DEMO_SCRIPT（沒人做過；預期畫面都是推測）。
- 各遊戲的手感、困難度、Retro Racer 載入時間。
- 真實存檔（`arcade_lobby/saves/` 內已有 5 個 profile）的狀態：未開啟、未測。
- 重新開幕後完整重載流程的「人工」觀感（bot 已通過）。

## 2. 核心流程完整度（📖+✅）

| 面向 | 狀態 | 依據 |
| --- | --- | --- |
| 啟動 → 標題 → 選 profile → HOME | 看起來完整 | `main.py`、`StartupFlow`；`test_essentials`（"the game starts"） |
| 七台機台付費/結算/退款 | 完整，有測試 | `test_essentials`、`test_rewards` |
| 主線 Ch01→Ch02→Ch03→終章 | 完整，有 bot 驗證 | `verify_main_story.py`、`verify_endgame.py`（15–25 分鐘）、`verify_finale.py`；Dungeon Maze 的 Grey Pixel 是**狀態直接設定**（腳本自己註明） |
| 存檔 / 讀檔 | 看起來穩健（原子寫檔、損毀檔改名、單實例鎖、遷移） | `save_io.py`、`profile_manager.py`、`test_profiles`、`test_save_lock` |
| 場景切換 | 有保護（轉場中忽略輸入、`travel` 拒絕重入） | `scene_base.py`、`room_scene.py:868`；`test_scene_wipe` |
| 未完成功能 | **未發現**明顯標示為未完成的功能（`TODO/FIXME` 僅 `unbeaten_art.py` 3 處，其他 package 0） | grep |

## 3. 問題清單

### P0 — 報告前必須處理（多數不是改程式，是流程/確認）

| # | 問題 | 為什麼重要 | 建議做法 |
| --- | --- | --- | --- |
| **P0-1** | **Demo 動線沒有真人完整彩排過**；`DEMO_SCRIPT.md` 的「預期畫面」是依程式碼與 bot 推測 | 現場出錯最大的風險 | 在報告用電腦上**照 DEMO_SCRIPT 完整彩排 ≥2 次並計時**，修正文件中不符的「預期畫面」 |
| **P0-2** | **在報告用電腦上啟動過嗎？**（WSL 開發，報告可能在 Windows/Mac/教室電腦） | 顯示/音訊/pygame-ce 版本差異 | 在目標機器 `pip install -r requirements.txt`、`python main.py`、`python run_tests.py`；備案：用自己的筆電 |
| **P0-3** | **凍結版本**：目前仍有其他並行 session 與未提交變更在改同一棵樹（例如 `README.md` 有大量修改、`docs/tools/`、`docs/assets/` 未追蹤） | 彩排與報告用的版本不同，就失去驗證意義 | 彩排前先 `git status` 確認乾淨；建一個 `git tag demo-freeze`（或專用分支）；之後只改文件，不改程式 |
| **P0-4** | **存檔備份與 Demo 存檔**：`saves/` 被 `.gitignore` 排除，沒有備份就沒有版本控制 | Demo 中任何操作都可能改動存檔 | DEMO_SCRIPT P2–P3：先備份、再用 `prepare_demo_save.py` 建立 DEMO profile；Demo 時只用 DEMO profile |
| **P0-5** | **AI 輔助開發與貢獻的揭露內容需由兩位組員確認**（git 中有 `Codex` 作者、`claude/` 分支名；其餘無紀錄） | 學術誠信；避免被質疑 | 完成 TEAM_CONTRIBUTIONS §6 的清單；依 TA 回覆調整格式 |
| **P0-6** | **向 TA 確認**：是否可用預設存檔/預錄影片、UML 與程式碼片段呈現方式、OOP 比例（時間 8+2 分鐘已公布） | 決定簡報與 Demo 策略 | 見 QUESTIONS_FOR_TA（週一） |

> 在已執行的所有檢查中，**沒有發現需要在報告前修改的程式 bug**（測試全綠、bot 流程全綠）。這不等於沒有 bug：手感、視覺、長時間遊玩未被檢查。

### P1 — 建議改善（時間允許再做；**不要在報告前一天大改**）

| # | 發現 | 位置 | 為何老師可能質疑 | 建議 |
| --- | --- | --- | --- | --- |
| P1-1 | **`PlayerProfile` 過大**（1,002 行）：錢包 + 每日任務 + 外觀/裝飾 + 各遊戲每日上限（`award_neon21_tickets`、`award_pusher_tickets`、`award_pinball`…）+ 故事 | `player_profile.py:153` | 單一職責；`award_*` 結構重複 | 報告時**主動承認**；未來可拆 `Wallet`、`DailyProgress`、`Cosmetics` |
| P1-2 | **兩個名為 `MenuScene` 的類別**，且都在使用：`menu_kit.py:57`（collection/capsule/claw_lock/mochi_chat…）與 `menus.py:60`（Title/ProfileSelect/CharacterCreator） | 見左 | 重複/命名混淆 | 若被問：「兩套 menu 基底，後者是較早的啟動流程」→ **是否真的重複實作待組員確認**；不要現在合併 |
| P1-3 | **模組同名與 `sys.modules` 手術**：`retro_racer` 與 hub 都有 `game.py`/`settings.py`/`main.py`，`load_retro_racer()` 暫時搬動 `sys.modules`；多處 `sys.path` 操作（16 處）；測試需設定 `PYTHONPATH` | `retro_racer_scene.py:29`、`scenes.py`、`run_tests.py` | 封裝/模組化的反例，可被視為 hack | 當成「整合既有獨立專案的代價」誠實說明（Q&A 有答案） |
| P1-4 | **套件並非完全獨立**：多個 `rendering.py` 依賴 `arcade_lobby.font`，`cat_minesweeper/audio.py` 依賴 `arcade_lobby.cat_voice`，`neon_brawl` 測試需要 hub 在 path | 見 AOOP_CONCEPTS §8 | 簡報若說「完全獨立」會被打臉 | 說「規則/模型不依賴 hub；繪圖與少數音訊共用 hub 工具」 |
| P1-5 | **雙人時代遺留**：`LocalSession` 的 `players/profiles/avatars` 皆為長度 1 的 list；`hasattr(scene, "attach_players")` 殘留防禦 | `local_session.py`、`room_scene.py:605` | 過度設計/殘留 | 見 Q&A（「早期雙人，保留相容介面」） |
| P1-6 | **字串事件與 `EVENT_HANDLERS`**：打錯字不會報錯（找不到 handler 回傳 False），很多 `lambda …: None` | `local_session.py:36` | 型別安全 | 可說明「簡單的 data-driven；成本是沒有型別檢查」 |
| P1-7 | **程式風格不一致**：`neon_brawl`、`puzzle_maze` 為密集單行風格（如 `def handle_event(self,event):`、多語句同行），hub 為標準風格 | `neon_brawl/*.py` | 可讀性與團隊規範 | 簡報不要現場展示這些檔案的原始碼；展示 hub 的檔案 |
| P1-8 | **repo 根目錄文件很多且互相重疊**：`FINALE_DESIGN_NOTES.md`（已標示被取代）、`PRE_FINALE_ACCEPTANCE_REPORT.md`、`FINALE_IMPLEMENTATION_REPORT.md`、`PERSONALITY_UPDATE_REPORT.md`、`VISUAL_POLISH_REPORT.md`、`STORY_BIBLE_CURRENT.md`；各 package 另有 README_V21/V3、`*_REPORT.md`（多為中文，部分描述舊版本） | 根目錄、`puzzle_maze/`、`neon_brawl/` | 評分者打開 repo 的第一印象；也含劇透 | **本次不清理**（你要求保留）；用本資料夾的 README 當入口；報告時只引導到 `docs/presentation/README.md` 與 `docs/DEVELOPER_GUIDE.md` |
| P1-9 | **`docs/DEVELOPER_GUIDE.md` 寫「約 300 個測試」**，實際 346 | `DEVELOPER_GUIDE.md` §10 | 數字不一致 | 簡報用 346；之後更新文件 |
| P1-10 | **`print` 當 log**（hub 非測試模組 44 處）與 9 處 `except Exception` | 例如 `rewards.py` 的 `[reward] …` | 可觀測性 | 簡報可說「錯誤處理策略：寬容不崩潰＋記錄」，同時承認尚未使用 `logging` |
| P1-11 | **`play_story.py` 沒有 Trial 03 / 終章 stage** | `play_story.py:32 STAGES` | Demo 準備不便 | 以 `prepare_demo_save.py` 代替（本資料夾）；是否把它整合進 `play_story` 留給未來 |
| P1-12 | **「進機台立刻離開」也算玩過並收費**（已驗證）；`arcade_explorer`（3 台）可用 0 分通過 | `PlaySession.settle*`、任務 `("played", 3)` | 看起來像 exploit，也會被問「為什麼」 | 這是刻意的「結算一次」規則（有玩過就算）；Demo 時不要刻意示範 |

### P2 — 可保留，當作 limitations / future work

| # | 項目 | 說明 |
| --- | --- | --- |
| P2-1 | 無課程提供的評分標準可比對 | 見 QUESTIONS_FOR_TA |
| P2-2 | 測試是**煙霧/回歸**為主（官方文件自述），非覆蓋率導向；曾由約 3,775 精簡到約 300（見 `DEVELOPER_GUIDE.md`），沒有 coverage 報告、沒有型別檢查、沒有 CI 設定（repo 內沒有 `.github/`） | 簡報要誠實 |
| P2-3 | Dungeon Maze（28 房間）無法被 bot 通關；`verify_endgame` 的 Grey Pixel 是直接設狀態 | 腳本已誠實標註 |
| P2-4 | 亂數：AI 行為、貓咪、遊戲內事件；`daily` 系統依真實日期（`GameClock`），跨日會出現每日彈窗 | Demo 避開依賴勝負；彩排時注意日期 |
| P2-5 | 無網路功能、僅單人（刻意） | |
| P2-6 | 美術與音樂皆程式生成/繪製（風格一致但非專業素材）；`assets/cats/`、`assets/ambience/` 的 README 說明可選用自備或 CC0 檔案，預設不附 | |
| P2-7 | 預設 `MinigamePlaceholderScene`（"PROTOTYPE MINIGAME SCREEN"）仍存在，但目前所有機台皆已註冊，不會被玩家看到 | |
| P2-8 | `puzzle_maze` 有自己的存檔機制（`puzzle_maze/profiles/`、`save_v4.json`）與 hub 的 profile 並存 | 解釋為「獨立遊戲保留自己的進度，再由 adapter 將事件回報給主線」；**是否有一致性問題待確認** |
| P2-9 | 沒有專用的錯誤回報/使用者提示給「缺少 pygame」之類環境問題（直接 Python traceback） | README 有安裝說明 |

## 4. 容易在 Demo 失敗的隨機/環境事件

| 事件 | 機率 | 處理 |
| --- | --- | --- |
| 勝負/得分不如預期（Ticket = 0） | 高 | 不依賴結果；DEMO-LIVE 已預存 60 Tickets |
| 每日獎勵彈窗（跨日） | 中（報告若在彩排隔天） | 彩排時先領；知道按 E |
| 貓咪或 Miao Meow 擋路 | 低~中 | 繞開 |
| 舊遊戲實例殘留（SaveLock） | 中 | 開機後先檢查 |
| 音訊裝置/音量（現場喇叭） | 中 | `M` 靜音；`F4` 設定 |
| 投影機解析度/縮放 | 中 | 固定 4:3；先接好再開 |
| 長載入（Retro Racer 首次） | 確定 | Demo 不用 Retro Racer |

## 5. 老師可能質疑的 AOOP 架構點（先準備答案）

| 質疑 | 事實 | 建議說法 |
| --- | --- | --- |
| 「這些遊戲真的是物件導向嗎？」 | 小遊戲內部規則多為 model/rendering 分離的類別；hub 層是明確的 OOP | 以 hub 為主展示；遊戲內部挑一款（Cat Maze 的 `Mover`→`Cat`/`Robot`）說明 |
| 「Interface 在哪？」 | 沒有 `abc.ABC` | 說明用基底類別＋ duck typing；`Station.interact` 用 `NotImplementedError` |
| 「`PlayerProfile` 是不是 God class？」 | 是，1,000 行 | 承認，並說明封裝仍然有效（不變條件在其中）；未來拆分 |
| 「為什麼 adapter 是組合而非繼承？」 | 因為原遊戲有自己的 loop/選單/輸入 | 見 AOOP_CONCEPTS §6 |
| 「Design pattern 你們用了哪些？」 | Adapter、Observer、Template Method、Registry | 只講真的有的；見 AOOP_CONCEPTS §9 |
| 「測試怎麼證明？」 | 346 tests + bot | 出示 `run_tests.py` 輸出 |

## 6. 素材來源、外部套件與 AI 揭露（需要在報告中說明的）

| 類別 | 現況（📖） | 待辦 |
| --- | --- | --- |
| 外部套件 | 只有 **pygame-ce ≥ 2.5**；其餘為 Python 標準庫（`requirements.txt`、`DEVELOPER_GUIDE.md`）。`retro_racer/requirements.txt`（`pygame-ce>=2.5`）、`puzzle_maze/requirements.txt`（`pygame-ce>=2.5,<3`）內容已檢視：都只有 pygame-ce | 版本上限不同（`<3`），統一以根目錄 `requirements.txt` 安裝即可 |
| 字型 | hub 使用自帶的像素字型（`font.py`）；`puzzle_maze/assets/fonts/DejaVu-LICENSE.txt` 顯示 puzzle_maze 附有 DejaVu 字型授權 | 確認哪些畫面使用 DejaVu；在致謝頁列出 |
| 音樂/音效 | 111 個 `.wav` 檔，由 `audio_synth.py`／各遊戲的 `build_audio.py` 程式合成；貓叫聲預設也是程式合成 | 在簡報註明「原創合成，無外部音檔」前，**確認** `neon_brawl/build_audio.py` 與 racer 的音檔來源 |
| 美術 | 以程式繪製的像素畫，輔以 `design_preview/` 的設計稿 | 確認沒有引用外部圖片 |
| AI 輔助 | git 上可見 `Codex` 的 16 個 commit、`claude/` 分支名；根目錄多份工具生成風格的報告 | 見 TEAM_CONTRIBUTIONS §6：由組員補完整揭露 |
| 劇情 / 角色 | 原創（含「Kevin」、Mochi、Miao Meow 等角色，見 `STORY_BIBLE_CURRENT.md`） | 若角色參考真實人物，需確認是否合適 |

## 7. 結論

- **以工程角度**：目前沒有已知的阻擋性 bug；測試與 bot 驗證是綠的。
- **以展示角度**：最大風險是**沒有人工彩排**、**環境/版本不確定**、**揭露內容尚未確認**，以及**現場隨機性**。這些都靠流程解決，不需要再動程式。
- **建議時程**：週一（問 TA）→ 週二彩排 #1（報告機器）→ 週三彩排 #2＋錄影片＋凍結版本 → 報告前一天只做背誦、不改程式。
