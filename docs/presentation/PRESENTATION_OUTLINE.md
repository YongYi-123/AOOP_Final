# PRESENTATION_OUTLINE — 8 分鐘版簡報規劃（以物件導向為主軸）

> 正式規則（老師公布）：每組 **8 分鐘 Presentation + Live Demo**，另有 **2 分鐘 Q&A**；報告日為 12/14 或 12/21（依組別）；需準備 PPT 與 Demo 所需檔案；可用自己的電腦。
> 本版**取代**先前的 5/10/15 分鐘版本與 16 張投影片庫。**目前仍是規劃，尚未製作 PPT。** 週一（12/7）與助教討論後再調整。
> 組員代號：**A = YongYi-123**、**B = nora950817**（git 名稱；貢獻歸屬待兩位確認，見 TEAM_CONTRIBUTIONS）。

## 1. 主題與主張

- **主題**：用物件導向蓋一座會長大的街機。
- **一句話主張**：**換一款遊戲、加一條劇情，不用改引擎，因為每一層只依賴契約。**
- **策略**：以物件導向為核心、作品為證據。每一個吸引人的東西，都用一個 OOP 概念解釋它為什麼做得到。不強調行數，強調系統整合、擴充性、實際功能與測試成果（346 個測試全過）。
- 這是策略 C（AOOP 技術融入 Demo）加上前段簡短的心智模型。技術核心（5 選 4）：小遊戲整合（抽象 + Adapter + registry）、封裝與 Observer（一枚代幣的旅程）、Scene 繼承與多型、Puzzle Maze 的繼承 / 多型 / 驗證。演算法降級為一句話與 Q&A 備用。

## 2. 時間表（7:25 + 0:35 緩衝 = 8:00）

| 順序 | 頁面 | 概念 | 時間 | 累計 | 誰 |
| --- | --- | --- | --- | --- | --- |
| 1 | S1 世界拼貼 | 抽象（引出主張） | 0:40 | 0:40 | A |
| 2 | S2 一棵長滿遊戲的樹 | 繼承、多型 | 0:40 | 1:20 | A |
| 3 | S3 七款遊戲怎麼接進來 | 抽象、組合、Adapter、registry | 1:00 | 2:20 | B |
| 4 | S4 一枚代幣的旅程 | 封裝、Observer | 1:00 | 3:20 | A |
| 5 | S5 Puzzle Maze 的機關與怪物 | 繼承、多型、驗證 | 1:00 | 4:20 | B |
| 6 | **LIVE DEMO**（見 DEMO_SCRIPT） | 融入多型 / 封裝 / Observer | 2:30 | 6:50 | A 操作 / B 旁白 |
| 7 | S6 收尾 | 限制、分工、AI 揭露、反問 | 0:35 | 7:25 | A + B |
| — | 緩衝（Demo 一定會超時） | — | 0:35 | 8:00 | — |

> 時間是目標值，**以彩排實測為準**。最先犧牲的是 Demo D6 的「買不起」，其次 D5（見 DEMO_SCRIPT §3）。

## 3. 逐頁規劃

### S1 世界拼貼（A，0:40）
- **目的**：先震撼，再揭露原因。
- **內容**：10–15 秒剪輯或截圖拼貼（Puzzle Maze、Trial 房間、Finale、Lucky Corner、Neon Brawl、賽車）。文字只有標題與一句主張：「這些全部跑在同一個 `BaseScene` 上。」
- **素材**：`review_screenshots/` 內已有 `finale`、`golden_age`、`unbeaten_record`、`endgame`、`puzzle_maze_cabinet` 等資料夾（作者只確認過資料夾名稱，圖片內容與品質待你們確認）；或錄影片 V1（見 DEMO_SCRIPT §5）。**避開謎題解答與終章結局台詞。**
- **怎麼講**：「我們是兩個人，做了一座街機：七款遊戲、一條主線、三個密室、一個終章。這一頁的所有畫面，其實都是同一種物件。」
- **圖**：拼貼 + 一行主張。**不放行數。**

### S2 一棵長滿遊戲的樹（A，0:40）
- **目的**：用一張圖讓老師看到繼承與多型。
- **內容**：`BaseScene` 的繼承樹，每個分支節點放一張縮圖（房間、小遊戲 adapter、過場、密室）。約 50 個 Scene 子類別（只計直接繼承 `BaseScene`／`MenuScene`／`MinigameScene`／`BaseRoomScene`／`CineScene` 的 class，作者以 grep 數出）。
- **程式碼（選放，≤6 行）**：`SceneManager.update` 只呼叫 `self.current.update(dt)`，`scene_base.py`。
- **怎麼講**：「`SceneManager` 不知道現在是房間還是賽車，它只對最上面那個物件呼叫 `update` 和 `draw`。」
- **圖**：SYSTEM_ARCHITECTURE §2（精簡到 6–8 個 class，並加縮圖）。

### S3 七款遊戲怎麼接進來（B，1:00）
- **目的**：展示「平台」與擴充性，是全場論點的核心。
- **內容**：`MinigameScene` 契約（`get_result()`、`failed`）、`MINIGAME_SCENES` registry（**約 7 行程式碼放上投影片**）、adapter「擁有」遊戲而非繼承（原遊戲有自己的 loop 與選單）、`neon_brawl_scene.py` 整個檔案不到 40 行。七款遊戲截圖條（取代 Demo 中沒有展示的遊戲）。
- **怎麼講**：「新增第八款遊戲：寫一個 adapter、在 registry 加一行、在機台資料加一筆。房間、經濟、存檔都不用改。」
- **圖**：SYSTEM_ARCHITECTURE §5 整合圖。
- **誠實備註**：版面空位（slot）是否夠放第八台，作者沒驗證過；被問到時照實說（見 PRESENTATION_QA Q4）。

### S4 一枚代幣的旅程（A，1:00）
- **目的**：封裝與 Observer，一次說清楚。
- **內容**：sequence diagram（SYSTEM_ARCHITECTURE §4.2）+ `PlaySession.settle_result` 約 8 行（`_settled` 旗標）+ `spend_tokens` 回傳 False。一句話講 `with profile.batch():` 與 Observer（`subscribe`、`subscribe_save`）。
- **鉤子**：「如果小遊戲被關兩次、或崩潰後重試，錢會算兩次嗎？不會，這被封裝在 `PlaySession` 裡。」並指出測試：`test_rewards.py`。
- **注意**：「只結算一次」**現場 Demo 看不到**，所以這頁就是它的證據。
- **怎麼講**：「錢包不是 public 欄位，只能透過會檢查的方法改；資料變動時，HUD、自動存檔、任務自己會知道。」

### S5 Puzzle Maze 的機關與怪物（B，1:00）
- **目的**：展示 B 的大型系統，並提供「繼承 / 多型」最強的遊戲內部證據。
- **內容**：約 12 秒剪輯（機關與裝甲怪，素材待錄 V2）；`PuzzleObject.interact` 由 Switch、Door、Chest、Reflector 等子類別覆寫；`Enemy → Guardian → ArmoredBeetle` 覆寫 `receive_damage`（正面擋劍、炸彈破甲）；`DungeonIntegrityValidator` 組合多個 validator，用資料驅動的 JSON 關卡（28 房間）驗證；一句話帶 Cat Territory：「謎題由回溯求解器驗證唯一解」。
- **程式碼（選放）**：`ArmoredBeetle.receive_damage` 重排成易讀版（原檔為密集單行風格，投影片上要重排並標示 excerpt）。
- **怎麼講**：「每個機關自己決定被互動時會怎樣，管理器只呼叫 `interact`。」
- **誠實備註（先備好答案）**：`PuzzleObject` 有二三十個子類別，但不少只是標記型別（例如 `class Brazier(PuzzleObject):pass`），管理器裡仍有 `isinstance` 判斷（光線追蹤）。只能說「部分多型」。驗證器檔頭自己寫明不模擬每個敵人的軌跡，所以不要說「保證可通關」，只說「資源、依賴、可達性被驗證，另有通關測試」。

### Live Demo（A 操作 / B 旁白，2:30）
詳見 [DEMO_SCRIPT.md](DEMO_SCRIPT.md)：大廳走動 → 賽車（付費、載入、Enter×4、開 20–25 秒、ESC → Q）→ Tracker 1/3 → Cat Maze 標題畫面 → ESC → 2/3 → Plaza 買 Free Play Coupon，再試一次買不起。**不切 IDE**；所有代表性程式碼都已在 S3–S5。

### S6 收尾（A + B，0:35）
- **內容（4 點）**：① 最大缺點：`PlayerProfile` 過大（約 1,000 行）、Retro Racer 以 `sys.modules` 整合既有專案；② 分工（待兩位確認的版本）；③ AI 揭露（內容必須與事實一致，見 TEAM_CONTRIBUTIONS §6）；④ **反問收尾**：「加第八款遊戲要改幾處？三處。」
- **怎麼講**：先承認缺點再收尾，評審通常接受；若重做，會先拆小 `PlayerProfile`。

## 4. 簡報與 Demo 的銜接

- S5 最後一句：「接下來用賽車看這些物件怎麼合作。」切到事先開好的遊戲視窗（DEMO-LIVE，停在 HOME）。
- Demo 結束（Plaza 購買）→ 回到 PPT S6。
- 兩個畫面之間用 Alt+Tab 或雙螢幕；先彩排切換。**不切 IDE。**
- 操作者不講話、旁白不碰鍵盤。

## 5. 備用頁（附錄，不計時，Q&A 用）

`Station` 繼承階層（SYSTEM_ARCHITECTURE §3）、章節進度推導（§6.3）、存檔安全（§7）、`CineScene` generator 腳本引擎、BFS 距離場（`neon_cat_maze/pathing.py`）、Cat Territory 回溯求解（`cat_territory/solver.py`）、Retro Racer B-spline 賽道 + `bisect`、Miao 的 Dijkstra 路徑規劃（`miao_meow.find_path`）、例外處理階層（`profile_manager.py`）。**是否允許附錄頁尚未確認。**

## 6. Q&A（2 分鐘，約 2–3 題）

先準備三題：**為什麼 adapter 用組合而不是繼承？**、**`PlaySession` 為什麼只能結算一次？**、**你們各自做了什麼？**（見 [PRESENTATION_QA.md](PRESENTATION_QA.md) Q2–Q4、Q11、Q13）。AI 使用方式（Q12）也要兩人先對好。

## 7. 簡報製作準則（待製作時用）

1. 一頁一概念；標題直接寫結論（例如「`SceneManager` 不需要知道畫面是什麼」）。
2. 程式碼最多 ≤12 行，字大；重排成可讀版並標示 excerpt。
3. 圖用 Mermaid 匯出成 PNG/SVG；Mermaid 尚未經渲染測試，匯出前先確認語法。
4. 不劇透：不放符號順序、謎題解法、終章台詞。
5. 每支影片都另備 PNG 備份（PowerPoint 內嵌影片相容性風險高）。
6. 版面不放「7.4 萬行」；用 7 款遊戲、同一流程、346 測試、存檔重開仍在當證據。

## 8. 待週一確認、會改變本案的事

見 [QUESTIONS_FOR_TA.md](QUESTIONS_FOR_TA.md)：以 OOP 為主軸的比例是否合適、課堂教過的概念清單、是否能用附錄頁、UML／程式碼片段的要求、預備存檔與預錄剪輯是否可用、AI 與貢獻說明的格式。
