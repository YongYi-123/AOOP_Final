# SLIDE_REVIEW — AOOP Final Presentation V0.1（討論版）

> 這是給兩位組員檢視、週一（12/7）帶去與助教討論的版本，**不是最終繳交版**。
> 檔案：`AOOP_Final_Presentation_V0.1.pptx`（可編輯，含講者備註與 **9 支嵌入影片**，約 34 MB）、`AOOP_Final_Presentation_V0.1.pdf`（預覽版，影片以海報畫格呈現，文字不可選取）、`preview/slide_01..19.png`、`media/*.mp4`（影片原檔）、`scripts/`（生成與錄影腳本）。
> 結構：8 張正式頁 + 11 張備用頁（B1–B10 + B11 備用 Demo 影片；Q&A，不計時）。尚未 commit。

## 1. 我實際做了哪些檢查（與沒做的）

| 項目 | 狀態 |
| --- | --- |
| PPTX 可被 python-pptx 重新開啟：19 頁、16:9（13.333 × 7.5 in）、每頁都有 Speaker Notes | ✅ 已做 |
| 解壓 PPTX 確認 `ppt/media/media1..9.mp4` 共 9 支、32.5 MB，各影片掛在 Slide 2/3/4/5/6(×3)/7(×3)/19 | ✅ 已做 |
| 預覽圖逐頁目視檢查（共 19 頁）：文字溢出、重疊、字太小、亂碼 | ✅ 已做；修正過 Slide 4/5/6/8 與備用頁的重疊、亂碼 |
| 自動溢出檢查（文字高度 / 不換行寬度，量測含 4% 安全邊界） | ✅ 最後一次 0 筆警告 |
| **在真正的 PowerPoint 或 Keynote 裡開啟檢視、實際播放影片** | ❌ **沒做**。本機沒有 LibreOffice / PowerPoint。影片是否能播、解碼、換到別台電腦是否仍在，都**未驗證** |
| 在報告用電腦上檢查字型與排版 | ❌ 沒做 |
| 投影機實測、離遠距離閱讀 | ❌ 沒做 |

**重要限制**：預覽圖是我用 Pillow 自己畫的近似渲染（用 Microsoft JhengHei / Consolas 量測），不是 PowerPoint 的渲染結果。PowerPoint 的換行與行高可能略有不同，請**先在真正的 PowerPoint 開一次**，看有沒有文字跑出方框。
字型假設：簡報用 **Microsoft JhengHei**（內文）與 **Consolas**（程式碼 / 標籤）。Windows 通常有；Mac 或沒有這兩個字型的電腦會改用替代字型，版面可能偏移。PDF 版沒有這個問題，可當備案。

## 1b. 嵌入的遊戲影片（全部為真實遊戲錄影）

做法：用 `scripts/gamerec.py` 以真實的 `Game.step()` 與真實 KEYDOWN/KEYUP 事件驅動遊戲（bot 走路、bot 玩小遊戲），headless 擷取 `game.screen`，H.264（yuv420p、faststart）、30 fps、最近鄰 2× 放大（像素不糊）。使用拋棄式存檔，**未修改遊戲程式碼、未動真實存檔、未用劇情捷徑跳過內容**（存檔進度是建立測試 profile）。無聲。影片只能證明「可觀察的行為」，**不能證明程式結構**；結構主張仍以程式碼與測試為準。

| 檔案 | 長度 / 大小 | 放在 | 對應概念（觀察到什麼） |
| --- | --- | --- | --- |
| `trailer.mp4` | ~18 s / 2.8 MB | S2（手動點擊播放） | 無劇透預告：大廳→各遊戲→任務→Trial 入口。終章只放到入口畫面 |
| `scene_transition.mp4` | 1.9 MB | S3 | 房間切換（Scene 多型的外顯行為） |
| `minigame_integration.mp4` | 5.1 MB | S4 | 三台不同機台走同一條「走近→E→PLAY?→進入」流程 |
| `reward_flow.mp4` | 1.8 MB | S5 | 投幣→Cat Territory 解開→結算畫面 **+20 TICKETS**→HUD 更新 |
| `bfs_demo.mp4` | 0.5 MB | S6 | Cat Maze 敵人追逐（BFS 距離場） |
| `cat_territory.mp4` | 0.13 MB | S6 | Cat Territory 放貓／解題 |
| `puzzle_maze.mp4` | 0.43 MB | S6、S7 | Puzzle Maze 機關房與戰鬥 |
| `story_finale.mp4` | 2.6 MB | S7 | NPC、Trial 01、終章入口（停在 Legacy Terminal 介面，**不含結局**） |
| `backup_demo.mp4` | 131 s / 17.3 MB | B11 | 與 Live Demo 同路線 D1–D6 的備用錄影 |
| `retro_racer.mp4` | 7.2 MB | **未嵌入** | 僅保留原檔 |

備用 Demo 影片已逐段核對（log 與畫面）：Token 50→49、任務 Tracker 1/3→2/3、Tickets 60→48、再試買不起仍為 48。Demo 為 bot 操作，時間比人工略長。

重要說明：
- Cat Territory 解開整盤會給 +20 Tickets（`reward_flow`）。先前文件寫的「短時間遊玩為 0 張」指中途離開，兩者不矛盾。
- 影片以 python-pptx `add_movie` 嵌入（mp4、含海報畫格、**點擊播放**）。**自動播放／循環沒有設定**，若要，需在 PowerPoint「播放」索引標籤手動設定。
- 時間影響：S2 預告片 ~18 s 為手動播放，**若現場播放，講解時間會超過 4:30，需彩排決定要不要播**；S3–S7 的短片建議只在需要時點一下，或不播。
- PDF 版只有海報畫格。

### 影片相關還需要人工確認
1. 在真正的 PowerPoint（報告用電腦）開啟：影片能不能播、有沒有聲音/黑畫面、點擊是否有效。
2. 想要自動播放／循環時手動設定；測試簡報模式下播放不會卡住講稿節奏。
3. 複製到另一台電腦（或存成 `.pptx` 後）確認影片仍嵌入（本機已確認 zip 內含 9 支 mp4）。
4. 字型（Microsoft JhengHei / Consolas）在報告電腦上是否存在。
5. 預錄影片在現場使用是否需說明（見助教問題 5）。

## 2. 時間分配（目標 4:30 講解 + 2:50 Demo + 0:40 緩衝）

| # | 頁面 | 訊息（一頁一個） | 時間 | 誰（建議，待定） |
| --- | --- | --- | --- | --- |
| 1 | Title | 作品名稱與主題 | 0:10 | A |
| 2 | Project Overview | 完整的街機世界，不是一堆小遊戲 | 0:35 | A |
| 3 | System Architecture | SceneManager 不需要知道畫面是什麼（繼承、多型、抽象、組合） | 0:40 | A |
| 4 | Minigame Architecture | 換一款遊戲，不用改平台（契約、adapter、registry） | 0:40 | B |
| 5 | One Token… | 一枚代幣，六個物件協作，只結算一次（封裝、Observer） | 0:50 | A |
| 6 | Algorithms in Action | BFS 距離場、回溯＋唯一解、狀態空間 BFS | 0:35 | B |
| 7 | Live Demo | Demo 路線與每步對應的概念 | 0:05 + 2:50 | A 操作 / B 旁白 |
| 8 | Testing / Contributions / Conclusion | 三件事、測試、分工（待確認）、AI 揭露（待確認） | 0:45 | A + B |
| | 合計講解 | | 4:30 | |
| | Demo | | 2:50 | |
| | 緩衝 | | 0:40 | |

時間是**預估**，尚未計時彩排。Slide 5 與 Slide 3 資訊最密，最可能超時；若超時優先刪 Slide 6 的口述（只講圖）。
備用頁（B1–B10；B11 為備用 Demo 影片）：Detailed Class Diagram、Station Inheritance、Observer Implementation、Exactly-once Settlement、Puzzle Maze Solver、Cat Territory Solver、Story & Finale、Save System、Testing Strategy、Limitations & Future。

## 3. 每頁設計目的、待確認事項

| # | 設計目的 | 待確認 / 風險 |
| --- | --- | --- |
| 1 | 用遊戲真實標題畫面建立風格 | **兩位組員姓名為 placeholder**（`[姓名待填]`）；沒有放日期、課名（尚未確認格式） |
| 2 | 3 個房間 + 7 款遊戲縮圖 + 經濟 / 任務 / 密室 / 終章 | 七款遊戲的縮圖來自 `docs/assets/readme/` 的 GIF 截取一格與舊截圖，**請確認畫面是最新版本** |
| 3 | 架構圖 + 四個 OOP 概念卡 | 「約 50 個 Scene 子類別」是 grep 直接繼承者的數字；明講**沒有使用 `abc`**（以基底類別與覆寫表達抽象）。圖為簡化，只畫主要關聯 |
| 4 | 契約 + registry + 新增第 8 款遊戲三步驟 | 「機台資料加一筆」與版面是否容得下第八台機台**未實際驗證**（只驗證了註冊表與工廠）；程式碼為節錄並對齊排版 |
| 5 | Sequence diagram + `settle_result` 節錄 | 圖中的呼叫順序是從 `machine.py`、`room_scene.py`、`rewards.py` 讀出的；sequence 為簡化（略過 `batch()` 細節與 coupon 分支）。「只結算一次」**現場 Demo 看不到**，已在頁面與備註說明 |
| 6 | 三個演算法用真實遊戲圖 + 真實 solver 產生的小圖 | 小圖（距離數字、5×5 謎題、4 次推動）是**呼叫 repo 的 `distance_field`、`TerritorySolver`、`solve_boxes` 產生**（見 `algo_data.py`），不是手畫；但謎題與房間是我為簡報造的小例子，不是遊戲裡的真實關卡，頁面已標註 |
| 7 | Demo 路線 6 步（對應 `DEMO_SCRIPT.md` D1–D6） | 目前 Demo 腳本是 **2:30**，這裡依你指定的 **2:50** 把各步時間拉長（D1 0:25、D2 0:20、D3 0:50、D4 0:15、D5 0:25、D6 0:35）；**尚未人工彩排**。第二款遊戲是 Cat Maze 的標題畫面（已驗證 ESC 可離開並使 Tracker 前進），若要真的玩一小段需另外彩排（遊玩中 ESC 是暫停，離開要 ESC → DOWN → DOWN → Enter） |
| 8 | 三件事 + 測試 + 分工 + 學習 + AI 揭露 | **分工是依 git 紀錄的初稿，須兩位確認**；`yongyi` / `YongYi-123` 是否同一人仍待確認；**AI 揭露內容留白**，必須依事實填寫；346 個測試與 22/22 是 2026-12-05 本機實測，已註明以回歸／煙霧測試為主，不代表所有功能無誤 |

## 4. 與先前文件的差異（請知悉）

- 這一版**遵循你這次指定的 8 頁結構**。先前 `PRESENTATION_OUTLINE.md` 的「Puzzle Maze 的機關與怪物」（繼承 / 多型 / 驗證）獨立一頁在這一版被**拿掉**，Puzzle Maze 只剩 Slide 6 的狀態空間 BFS、Slide 7 的補充畫面與備用頁 B5。若老師重視 B 的 OOP 貢獻，建議週一討論後再決定是否補回一頁。
- 演算法占一整頁（Slide 6），與先前「演算法降為一句話」的策略不同；這是依你這次的指示。若助教說不需要，可把 Slide 6 縮成備用頁。
- `PRESENTATION_OUTLINE.md`、`DEMO_SCRIPT.md` 尚未依這份 PPT 回頭同步（例如 Demo 2:30 vs 2:50）。

## 5. 畫面素材狀態

| 項目 | 說明 |
| --- | --- |
| 影片補拍 | 已完成（見 §1b）；Puzzle Maze 機關／戰鬥、Trial、Demo 備案皆已有真實錄影 |
| Finale 結局 | **刻意不放**（劇透）；`story_finale` 停在 Legacy Terminal 介面，且未含 Kevin 的存檔錄音 |
| 縮圖與舊截圖 | `review_screenshots/` 與 `docs/assets/readme/` 為別的 session / 舊流程產物；只複製到 `slides/assets/`，未改原檔。Cat Volleyball / Cat Territory 舊截圖請確認沒有舊版多人 UI 殘留 |
| 封面 | 使用遊戲標題畫面 |

## 6. 週一需要助教確認的問題

（完整版見 `../QUESTIONS_FOR_TA.md`；這是與本 PPT 直接相關的）

1. OOP 為主軸、約 4.5 分鐘講解 + 2.5–3 分鐘 Demo 的比例是否符合期待？
2. 評分依哪些課堂概念？我們**沒有用 `abc` / `Protocol`**，這頁（Slide 3）會被扣分嗎？
3. 演算法放一整頁（Slide 6）合適嗎？需不需要複雜度分析？（repo 沒有動態規劃、手寫排序、複雜度分析）
4. 簡化 UML ＋投影片程式碼節錄（不現場切 IDE）可以嗎？備用頁能不能事先放？
5. 預備存檔與劇情捷徑、預錄短片能不能用？是否要在現場說明？
6. AI-assisted development 要怎麼揭露？兩人貢獻要不要講？主動說缺點（`PlayerProfile` 過大等）有沒有影響？

## 7. 還沒做、你們要做的事

1. **在 PowerPoint 開啟檢查排版**（最重要），確認字型與換行。
2. 填入兩位姓名；確認分工與 AI 揭露文字。
3. 照 `DEMO_SCRIPT.md` 在報告用電腦彩排並計時，修正時間分配。
4. 決定哪些影片現場要播（影響時間）；必要時在 PowerPoint 設定自動播放。
5. 確認 Slide 5 / Slide 6 的口述能否在時間內講完。

## 8. 如何重新生成

```bash
python3 -m venv /tmp/deckvenv && /tmp/deckvenv/bin/pip install python-pptx pillow pymupdf imageio imageio-ffmpeg pygame-ce
/tmp/deckvenv/bin/python docs/presentation/slides/scripts/build_deck.py      # 重建 PPTX / PDF / preview
/tmp/deckvenv/bin/python docs/presentation/slides/scripts/record_clips.py    # 重錄影片（SDL dummy driver，拋棄式存檔）
/tmp/deckvenv/bin/python docs/presentation/slides/scripts/make_trailer.py    # 由片段剪出預告片
```

預覽只影響 preview/PDF，不影響 PPTX 內容。需要 `/mnt/c/Windows/Fonts/` 的 Microsoft JhengHei 與 Consolas。腳本會呼叫 repo 的 `distance_field`、`TerritorySolver`、`solve_boxes`；若程式碼再被修改，行號、節錄與錄影需重新核對。
