> **更新（2026-12-05）：** 本文件第 10 節的 final boss 提案（A/B/C）**已被取代，並未採用**。終章已改為無戰鬥、無 boss 的故事流程 THE LOST SIGNAL，詳見 `FINALE_IMPLEMENTATION_REPORT.md`。文中「未實作任何 boss」現在表示「也不需要 boss」。

# 結局前驗收報告（Trial 03 + 主線端到端）

日期：2026-12-05　基準：`main` @ `37b4cdc`（Trial 03 已合併）　未 commit、未 push。
相關文件：`STORY_BIBLE_CURRENT.md`（現行故事）、`FINALE_DESIGN_NOTES.md`（終章設計準備，**未實作任何 boss**）。

---

## 0. 一頁摘要

* 完整測試：**308 個全過**（修改前 307；新增 1 個）。
* 主線端到端自動遊玩（真實按鍵事件，一格一格餵給 `Game.step`）：`verify_endgame.py` **72/72 檢查通過**，涵蓋 新檔案 → 開場 → Miao → 導覽 → Konami → Chapter 01 → Trial 01 → Chapter 02 → Trial 02（含三場 NEON BRAWL 真打）→ Chapter 03 → Trial 03 → 最終狀態 → 重新載入。
* **唯一的人工注入**：Dungeon Maze 的 Grey Pixel（見 §3 的「阻礙」）。
* 狀態式規則測試 `verify_progression.py`：35/35（章節順序、收入門檻、花錢不鎖、重複事件、彩蛋、舊存檔）。
* 修了 1 個真實可用性問題（Trial 03 的 TAB 證據板關掉後不回到原謎題）；其餘發現只列報告，沒擅自改設計。
* **沒有進行任何「人坐在真實視窗前」的手動遊玩**；全部是 headless（dummy video/audio）自動化。

---

## 1. 驗證方式標示（誠實聲明）

| 項目 | 方式 |
|---|---|
| 單元／整合測試 `run_tests.py` | Unit + Integration（headless） |
| `verify_main_story.py`（既有，40 checks） | Automated gameplay（真實鍵盤事件 + 行走 bot + 小遊戲 bot），headless 渲染；用了 F5 debug 鍵 +10 Tokens 共 **1 次** |
| `verify_endgame.py`（新增，72 checks） | Automated gameplay，headless；Trial 02 用 `HallDriver` + 戰鬥 bot 真打；Trial 03 用新寫的 `Trial3Driver` 沿場景碰撞盒走路、按真實鍵；為補收入門檻另用 F5 +10 Tokens **2 次**（共 3 次） |
| Grey Pixel（Secret Item 03） | **直接狀態設定**：進入 Dungeon Maze 機台（真實操作），再設 `maze.session.grey_pixel = True`，由 lobby 轉接器自己的 `sync_story()` 發出真實 `secret_item_found` 事件 |
| `verify_progression.py` | State-based：直接呼叫 `QuestManager.handle`，**不是**遊玩 |
| Dungeon Maze Grey Pixel／Developer Room 截圖 | 官方 `PreviewGame`（`persistent=False`，不寫存檔）headless 渲染 |
| 實際互動視窗遊玩 | **未進行** |

自動化細節：行走 bot 在房間碰撞盒上 BFS 找路再按住 W/A/S/D；小遊戲 bot 只按各遊戲自己的鍵；Trial 01 謎題用 `golden_age_testing.Driver`；Trial 03 謎題的每一步（掃描、對時、結論、線路、拉桿、守護者、出門再進門、同意）都是按鍵。沒有直接設旗標、發道具或碎片（Grey Pixel 除外）。

---

## 2. 現況盤點（存在／部分／僅計畫）

| 項目 | 狀態 |
|---|---|
| 開場過場、Miao 初見、導覽三段 | **存在**（驗證通過） |
| Mochi 對話、Retro Racer 故事／提示 | **存在** |
| 販賣機 Konami 秘密介面（↑↑↓↓←→←→BA） | **存在** |
| Legacy Terminal | **存在**；底部仍印 `THE REOPENING ITSELF IS NOT BUILT YET.`（佔位字串） |
| Secret Item 01 Reverse Gear / 02 Golden Cat / 03 Grey Pixel | **存在** |
| Trial 01 / 02 / 03 | **存在**（Trial 03 為隊友剛完成） |
| Memory Fragment 01–03 | **部分**：只是 story 旗標 + 完成卡 + Terminal 一行字；**沒有任何內容文字**，不在背包／收藏／任務日誌 |
| Quest Log、HUD 追蹤 | **存在** |
| `reopen_the_arcade` 任務 + `arcade_reopened` 事件 | **部分**：任務與事件掛好，**沒有任何東西會觸發它**；沒有終章場景 |
| Kevin 的最後訊息 | **不存在**（程式碼中沒有） |
| Miao 對 Kevin 的完整認出 | **不存在**（Trial 02 只有「可能很親近」；選配 Developer Room 有一句 "I know that blanket"） |
| 主入口／街道／新訪客／永久重開狀態／片尾字幕 | **不存在** |
| Back to the Future 彩蛋（OUT OF TIME 88 MPH） | **存在**，只寫 `egg_out_of_time` 靜默旗標；**無測試**、我的跑法未觸發 |
| Miao Meow 布偶謎題（Trial 01 貓鈴鐺，sit→sleep→play） | **存在**（選配，只給 OLD CAT SKETCH） |
| NEON CORE 之名 | **不存在**：遊戲內只叫 `CORE`；Brawl 的 `NULL` / "AOOP DEVELOPMENT CORE" 是另一個小遊戲的設定 |

---

## 3. 主線 37 步端到端驗證

（✔＝本次自動遊玩以真實輸入通過；△＝見備註）

| # | 步驟 | 結果 |
|---|---|---|
| 1 | 開場過場 | ✔ |
| 2 | 遇見 Miao | ✔ |
| 3 | 導覽（HOME/ARCADE/PLAZA，含 Mochi） | ✔ |
| 4 | 早期任務（3 機台、贏票） | ✔ |
| 5–6 | Konami → 秘密介面 | ✔ |
| 7 | Chapter 01 啟動 | ✔ |
| 8 | Mochi 的 Retro Racer 提示 | ✔ |
| 9–10 | Reverse Gear／Forgotten Highway | ✔ |
| 11–17 | Trial 01：電路、摩斯、櫃子、書架、照片板、HAPPY BREAKOUT.EXE、Memory Fragment 01 | ✔（`golden_age_testing.Driver`） |
| 18 | Chapter 02 啟動 | ✔ |
| 19 | 扭蛋提示卡（20 抽取齊 3 張、無重複） | ✔ |
| 20–22 | I STAR（Cat Maze）／II MOON（Starfall）／III PAW（Volleyball） | ✔ |
| 23–24 | Miao 提示、Mochi 維修記錄、符號鎖（STAR→MOON→PAW） | ✔ |
| 25–26 | Golden Cat、Secret Item 02（只一隻） | ✔ |
| 27–30 | Trial 02：謎題 + 三場真實戰鬥 + 慶祝 + 系統異常（"One more game?"）+ Fragment 02 | ✔ |
| 31 | Chapter 03 啟動（需 item 02 + trial 02） | ✔ |
| 32–33 | Dungeon Maze 秘密、Secret Item 03 | △ **直接狀態設定**（見下） |
| 34 | 進入 Trial 03（30 Tokens/300 Tickets 終身） | ✔ |
| 35 | Trial 03 全部謎題 | ✔ |
| 36 | Memory Fragment 03 | ✔ |
| 37 | 終章解鎖條件（3 item + 3 trial） | ✔，任務變為 `reopen_the_arcade` |

**阻礙（Grey Pixel）**：Dungeon Maze 是 28 房的動作冒險戰役，bot 無法通關；需要炸牆、取地圖、炸開 r24 異色接縫、開隱藏寶箱。我沒有假裝玩過它；該步用直接設定並已標明。官方預覽（`--dev-preview grey-pixel`）截圖在 `review_screenshots/endgame/m1`–`m5`。

### 收入門檻實測（真實紀錄）
* Trial 02 進場時：終身 15 Tokens / 223 Tickets（需 15/150）→ available。
* Trial 03 進場前：15 / 223 → **locked（NEED EARNINGS）**，補打真實 Cat Maze 後達到 30/300 → available；**把錢包花到 0/0 後仍 available**；進出 Trial 03 錢包不變。
* ⚠ **自動化用了 F5 debug 鍵**（+10 Tokens，且 `add_tokens` 會把它算進終身收入）：玩家純玩 Arcade Floor 只拿 Tickets、還要花 Tokens，終身 Tokens 的來源只剩 Lucky Corner、Neon21、彈珠、每日獎勵等。見 §7 風險。

---

## 4. Trial 03「THE FINAL LOCK」驗收

### 4.1 房間設計
兩個房間，都用 400×300 hub 畫布與 Trial 02 的 NPC 繪製元件：
* **TOURNAMENT HALL（比賽後的大廳）**：舞台、記分台（SCORE DESK）、相機台（CAMERAS）、外套架、零食車、右下 FOYER 玻璃；解開事件後右牆出現 SERVICE 門。
* **SERVICE WALK（維修走道）**：緊急工作台（EMERGENCY BENCH）、工具台、配線圖、馬達標籤、繼電器、手動釋放拉桿、GUARDIAN SLOT、EXIT 閘門。
進入：Legacy Terminal 第 3 列；需 Chapter 03 開啟 + Grey Pixel + 終身 30/300。入口對話：Miao *"The tournament's over. Someone left their coat." / "I was standing by that door when the last photo was taken."*

### 4.2 完整謎題序列與解答
| 步 | 內容 | 解答／線索位置 |
|---|---|---|
| 1 | 閱讀 SCOREKEEPER'S SLIP、CAMERA SERVICE NOTE | 記分台、相機台（slip 說清空賽程表把「空名單」送給 CORE） |
| 2 | **掃描玄關**（FOYER，15.5 秒錄影，Space 暫停、ESC 跳過） | 右下玻璃；看見閃光、有人揮手走向門、鐵捲門落下、把手不動 |
| 3 | **對時兩台相機** | 兩條時間軸上的琥珀色 PHOTO FLASH 點要對齊：舞台記錄器 tick 2、玄關相機偏移 **+3**；必須先有玄關錄影與相機筆記 |
| 4 | 播放服務走道錄影 | "CORE: ROSTER EMPTY. CHECKING OCCUPANCY." → "CORE: HOLD EXIT. KEEP THE PLAYERS INSIDE." → "KEVIN: THERE HAS TO BE A MANUAL RELEASE." |
| 5 | 與 Miao 對話取得 MIAO'S MEMORY | 她在大廳；**結論步驟需要這條** |
| 6 | **還原封鎖原因** | TRIGGER = **ROSTER CLEARED**；ISSUED BY = **CORE**（預設值是 PLAYERS EXITED / REFEREE，需 slip + Miao + 錄影痕跡三條證據才接受） |
| 7 | **隔離安全迴路** | SUPPLY = **BATTERY**、CONTROL = **ISOLATED**、MOTOR = **REVERSE**（錯誤各有說明："HOUSE POWER REBOOTS CORE" / "CORE STILL HOLDS THE RELAY" / "THE MOTOR PULLS THE LATCH TIGHTER"）；線索：配線圖、馬達標籤（"FORWARD TIGHTENS THE SHUTTER. REVERSE LIFTS IT."） |
| 8 | 手動釋放拉桿 → 鐵捲門升起 | 需先完成 7 |
| 9 | 在玄關裝入 GUARDIAN | 需先完成 8 |
| 10 | **走出閘門再走回來** | 往下走到 y≥272 再往上到 y≤244 |
| 11 | 最終協定選擇 | *ALLOW AN ENDING*（*CONTINUE FOREVER* 只會得到一段回應，不會完成） |

選配（不算證據、不影響進度）：POPCORN RECEIPT、COAT POCKET、KEVIN'S MUG 標籤、SPARE PARTS TAG。

### 4.3 難度與公平性
* 難度：偏低到中，是「閱讀 + 對照」型而非操作型。每個謎題都能由場內文字邏輯推出，錯誤訊息會說明為什麼錯（對時、迴路都是）。
* **可推論性**：✔ 三個謎題都有唯一解且有可讀證據。
* **玩家可能漏掉必要資訊的地方**：
  1. **Miao 的記憶**是結論的必要證據，但只能透過「TALK TO MIAO」取得；結論畫面的錯誤訊息會提示 "COMPARE THE SCORE SLIP, MIAO'S ACCOUNT AND THE SERVICE TRACE." → 不會卡死，但第一次可能繞路（回頭再看錄影）。
  2. 對時畫面不告訴玩家「要把游標停在閃光那一格」，只靠失敗訊息 "FIND A MOMENT THAT BOTH CAMERAS RECORDED."。可解，但略隱晦。
  3. 守護者之後要出門再進門，只由 Miao 一句 "Go outside, then come back if you want to." 與 slot 的 notice 提示。
* **三個 Secret Item 在場內只是敘事用途**（掃描標籤寫 GREY PIXEL、拉桿＝Reverse Gear、插槽＝Golden Cat），沒有檢查背包也不消耗，因為入場條件已保證擁有。

### 4.4 可能的 softlock
經讀碼與自動遊玩：**未發現**。
* 結論面板被關掉後，再與相機台互動會**重播 15 秒錄影**才回到結論面板（可繼續，只是有點慢）。
* 存檔點：`foyer_seen / aligned / service_seen / deduced / isolated / released / guarded`，version 2；舊版本進度會被丟棄（只影響進行中的檔）。
* 「出門再進門」的偵測只在 `guarded` 之後生效；PORTAL 在此之前是實心牆，不可能提早走出。
* 中途離開再進入：從 hall 起點開始，所有檢查點保留，`outside/verified` 重置但再走一次即可。

### 4.5 UI／互動問題
* **已修**：在對時／結論／迴路面板按 TAB 看證據，再按 ESC 會關掉整個面板，必須重新與物件互動（Trial 02 是回到原謎題）。現在 ESC 回到原面板、保留游標；從場景開啟的證據仍回場景。新增測試 `test_evidence_notes_return_to_the_puzzle_they_were_opened_from`。
* 未改：服務走道的 E 提示框會壓到「EMERGENCY BENCH」標籤（截圖 `t3_17`），純外觀。
* 未改：路徑面板沒有標示「目前哪一列對應哪條線索」，靠玩家自己對照。

### 4.6 存檔、重玩
* 存檔／讀檔：✔（`verify_endgame` 完成後重新載入：6 項、3 碎片、finale 解鎖、背包不變）。
* 重玩：✔ 完成後從 Legacy Terminal 再進，從頭開始（無進度、無證據），**不改 story 狀態**，不重發碎片或獎勵。
* 重複完成事件不會產生第二個 trial/fragment/item（`secret_trial_done` 冪等）。

### 4.7 故事與對話品質
優點：把 Trial 02 結尾的 "One more game?" 解釋為「清空名單→CORE 以為所有人已離開、占用數卻非零→HOLD EXIT」，CORE 是**善意但判斷錯誤**；「走出去又回來」的設計把主題（再見是選擇）直接寫成玩法；Kevin 與 Miao 都只以「紀錄」出現。
風險：見 §6。

### 4.8 Trial 03 的確切結局
1. 玩家選 **ALLOW AN ENDING**：CORE *"You left. Then you came back. No one had to call you."* → PLAYER *"We can say goodbye and still want to see each other again."* → CORE *"Then let the next goodbye open the door, too."*
2. 面板 **HUMAN CONSENT VERIFIED — "GOODBYE IS A CHOICE. FINAL PROTOCOL AVAILABLE."**，按 E 結束。
3. 黑畫面 **MEMORY FRAGMENT 03 RECOVERED. / TRIAL 03 COMPLETE.**，卡片（REWARD: MEMORY FRAGMENT 03）選 RETURN TO ARCADE。
4. 回到 Terminal：3/3 items、3/3 trials、**EXIT PROTOCOL: UNLOCKED**，"FINAL CHAPTER OPEN. THE REOPENING ITSELF IS NOT BUILT YET."；任務 = REOPEN THE ARCADE；Miao："We did it! Everything is ready. The Legacy Terminal is waiting for us."

---

## 5. 進度與經濟（`verify_progression.py`，狀態式；同時對照真實遊玩）

全部通過：
* 章節嚴格順序：Chapter *n+1* 需要 *n* 的 **Secret Item 與 Trial 都完成**；Item 02/03、Trial 02/03 的事件在其章節未開時被忽略（不記錄）。
* Trial 01 無金額需求；Trial 02 = 15/150；Trial 03 = 30/300；14/149 仍鎖、15/150 開；**花光後不會重新上鎖**；退款不算收入。
* 3 items + 2 trials 時 EXIT PROTOCOL 仍鎖；六項齊全才 `finale_unlocked`；`arcade_reopened` 在六項完成前被忽略。
* Secret Item、Memory Fragment、trial 完成事件重播 3 次不會重複；Golden Cat 只有 1 隻（自動遊玩實測）。
* 已完成章節／trial 保持完成、可重玩、可用空錢包進入。
* 彩蛋（`out_of_time`、`kevin_developer_room` 等）只寫靜默旗標，不改變任何計數。
* 舊存檔：profile 往返序列化相同；「pre-story veteran」存檔略過教學且章節保持關閉。
* **Quest Log 與 Legacy Terminal 顯示一致**（截圖 `e14` vs `e19`：3/3、3/3、FINAL CHAPTER）。
* **Inventory／Collection**：只有 Golden Cat（與選配 OLD CAT SKETCH）是背包物品；Secret Item 01/03 與 Memory Fragment **不在背包／收藏**（只在 Quest Log／Terminal）。背包與收藏一致（`verify_main_story` 檢查 19）。

---

## 6. 角色與敘事連續性

**Miao Meow**
* Trial 01：臥室「很舒服」，布偶像她；不知房主是誰。✔ 符合預期。
* Trial 02：NPC 說 Kevin 創辦；玩家與 Miao 推論 Kevin＝房主；她覺得「我們可能真的很親近」，沒有真正想起來。✔ 符合預期。
* Trial 03（實際內容）：恢復的是**那一夜玄關的記憶**（有人揮手、拉門把兩次）；**沒有**直呼 Kevin、沒有認出他。✔ 沒有洩漏過多。
* ⚠ **Dungeon Maze 的 Developer Room（選配）**：Miao 說 *"I know that blanket. He always folded it twice. I never asked him to. He just noticed."* ——比 Trial 03 強烈得多，且在 Chapter 03 就能看到。可能提前消耗終章的情感回報。**建議**：保持選配但在終章前不要再加強；或把這句改成較模糊的版本／移入終章。
* 她的完整情感認出仍然完整保留給終章。

**Kevin**（玩家目前知道的）：夢想＝「一個沒人需要很強的遊戲場所」（Trial 01 日記 NOV 20）；臥室＝Trial 01；創辦街機＝Trial 02 NPC；封鎖當夜**在場並尋找手動釋放**（Trial 03 錄影）；與 Miao 的關係＝選配工作室（為她縫墊子、"I should build her a bed"）；參與 Secret Items：Reverse Gear 由他裝（"KEVIN LEFT A REVERSE GEAR SOCKET"）、Grey Pixel 由他留下（"Leave a way back. Always."）。**未知**：他的下場、為何關店、他自己的最後訊息。**他的最後訊息不存在於現有內容**，可完整留給終章。

**Mochi**：公開文本一律 **she/her**（你的任務描述寫 him，請確認）。是貓店長、舊街機歷史的見證者、手持維修記錄的隱藏資訊來源；沒有參與 Chapter 03。終章機會見 `FINALE_DESIGN_NOTES.md` §6（開 Prize Plaza 鐵捲門、保管最後的物件）。

**CORE（不是 "NEON CORE"）**：
* 目的：從未明說。
* 對快樂的詮釋：隱含於 "I thought I could keep everyone if I held the door."、"One more game?"、"SESSION EXTENSION: ENABLED"。
* 控制權：能鎖出口、計算占用、"EXIT CONTROL: OVERRIDE REQUESTED"。
* 異常行為：機台自己開機、不可能的分數、音樂失真。
* 強制關機：**未呈現**（只呈現一次封鎖）。
* 目前狀態：不明；以 Legacy Terminal（"THE ARCADE REMEMBERS."）存續。
* 剩餘權限／安全限制：手動釋放、隔離迴路、「人類同意」協定。
* 沒有被寫成通用邪惡 AI ✔。

---

## 7. 發現的問題與修正

| # | 問題 | 類型 | 處置 |
|---|---|---|---|
| 1 | Trial 03 內按 TAB 看證據，ESC 後不回原謎題（對時／結論／迴路被關閉） | 可用性 | **已修** + 新測試 |
| 2 | Legacy Terminal 顯示 "THE REOPENING ITSELF IS NOT BUILT YET."（玩家可見的佔位文字） | 內容 | 報告；終章時替換 |
| 3 | `arcade_reopened` 無人觸發，任務卡在 REOPEN THE ARCADE | 預期缺口 | 報告 |
| 4 | Memory Fragment 無內容、不在背包／任務日誌 | 缺口 | 報告 |
| 5 | Secret Item 01／03 不是背包物品 | 不一致 | 報告 |
| 6 | 終身 Tokens 會計入 `--debug` F5 與 Lucky Corner 的**毛**收益（`chance_game._resolve` 以 payout 計入，未扣本金） | 經濟 | 報告；是「所有贏得的都算」的既定設計，但 30 Tokens 對只玩 Arcade Floor 的玩家可能是隱形牆（Arcade Floor 只付 Tickets 還要收 Tokens） |
| 7 | `verify_main_story` 為補餘額使用 F5（算進終身 Tokens） | 測試手法 | 已在報告標示 |
| 8 | 對時謎題需把游標停在閃光 tick，介面沒提示 | UX | 報告（建議加一行提示，非必要） |
| 9 | 服務走道 E 提示壓住標籤 | 外觀 | 報告 |

測試未做的：OUT OF TIME 彩蛋實際觸發、Trial 01 貓鈴鐺選配謎題（程式存在，我的跑法沒有觸發）。

---

## 8. 剩餘敘事不一致

1. **年代**：Trial 02 照片牆 1988／1989／'90、"PRINTED 03/91"，但 Kevin 是 NYCU 學生（NYCU 2021 年才成立）且有泡麵、群組訊息。
2. Miao 在 Trial 03 的錄影字幕寫 *"I THOUGHT HE WAS WAITING FOR SOMEONE"*，而存入證據的是 *"someone / they"*。
3. Developer Room 的 Miao 認出強度 > Trial 03（見 §6）。
4. Mochi 的代名詞（she）與需求文字（him）。
5. "CORE" vs "NEON CORE"。
6. Dungeon Maze 工作室裡的 "my agent"（AI 助理笑話）可能被誤認為 CORE。
7. Memory Fragment 的存在感（卡片／Terminal 字行）與其重要性不成比例。

## 9. 未解的故事問題
PLAYER_000 是誰？Kevin 後來怎麼了？為何整家店關閉（不只一次封鎖）？玩家為何在此、如何回去？Miao 與 Mochi 是什麼？CORE 現在是否仍運作？三個 Memory Fragment 的內容？Kevin 的最後訊息？

## 10. Final boss 設計建議（詳見 `FINALE_DESIGN_NOTES.md`）
三案：A 傳統多階段 Boss（用 NEON BRAWL 的 `BossBrain`／`TournamentBout`）、B 動作＋謎題混合（Trial 03 場景骨架 + STARFALL 風格彈幕，三個 Secret Item／Fragment 各解除 CORE 的一條錯誤規則，最後是「同意」選擇）、C 純敘事。
**建議 B**：最貼合現有架構（Trial 03 已有雙房間、面板、出門再進門驗證、同意選擇）、主題對應「快樂與自由」、CORE 保持悲劇而非邪惡。**在你批准方向之前不加入任何 boss 機制。**

## 11. 修改／新增檔案
* 修改：`arcade_lobby/final_challenge_scene.py`（`resume` / `close_panel`）、`arcade_lobby/test_final_lock.py`（+1 測試）
* 新增：`arcade_lobby/verify_endgame.py`（端到端到 Trial 03）、`arcade_lobby/verify_progression.py`（狀態式規則）、`STORY_BIBLE_CURRENT.md`、`FINALE_DESIGN_NOTES.md`、`PRE_FINALE_ACCEPTANCE_REPORT.md`（本檔）
* 未動：真實 `arcade_lobby/saves/`、`puzzle_maze/profiles/`（驗證只用臨時資料夾，已刪）。
* 未 commit、未 push。

## 12. 測試結果
| 項目 | 結果 |
|---|---|
| `python3 run_tests.py`（全部） | **308 tests ALL PASSED**（arcade_lobby 194、retro_racer 7、cat_minesweeper 7、cat_territory 6、galaxy_defender 19、neon_brawl 17、neon_cat_maze 27、pixel_volleyball 7、puzzle_maze 24） |
| Trial 03：`test_final_lock` + `test_final_challenge` | 4 tests 通過 |
| `verify_main_story.py` | 40/40 |
| `verify_endgame.py`（含上者） | 72/72 |
| `verify_progression.py` | 35/35 |

## 13. 截圖位置
`review_screenshots/endgame/`（共 110 張，已被 git 忽略）
* 主線：`00`–`35`（標題、開場、導覽、販賣機、Chapter 01/02、Trial 01、符號、鎖、Golden Cat、背包、收藏）
* Trial 02：`e1`–`e9`
* Chapter 03 與門檻：`e10`–`e13`、Dungeon Maze 預覽 `m1`–`m5`（Grey Pixel 掃描／取得、Developer Room、Miao 入場、Kevin 待辦）
* **Trial 03**：`t3_01`–`t3_36`（大廳、各證據、對時前後、兩段錄影、結論、服務走道、配線、馬達、迴路各種錯誤、拉桿、守護者、出門／進門、選擇、同意、完成黑畫面與卡片）
* 最終狀態：`e14`（Legacy Terminal）、`e15`–`e17`（三個 trial 完成列）、`e18`（重玩）、`e19`–`e22`（Quest Log／HUD）、`e23`（背包）、`e24`（收藏）、`e25`（Miao 終章前對話）、`e26`（重載後）
* 三個 Secret Item 畫面：`11_reverse_gear`、`29_claw_golden_cat_won`、`m2_grey_pixel_recovered`
* 三個 Memory Fragment 卡：`15_trial01_complete`、`e8_trial02_complete_card`、`t3_36_trial3_complete_card`

重新產生：
```
cd arcade_lobby && python3 verify_endgame.py        # 約 7–8 分鐘，headless
python3 verify_progression.py                        # 數秒
```
