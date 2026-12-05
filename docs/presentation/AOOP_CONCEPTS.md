# AOOP_CONCEPTS — AOOP 概念與實作對照

> 原則：只列**程式碼裡真的存在**的設計；「只是用了 class」與「真的在做 OO 設計」分開標示。
> 每個概念的欄位：**解釋 → 用在哪 → 位置 → 程式碼 → 為何這樣設計 → 沒有的話會怎樣 → 怎麼跟老師講 → 能否 Demo**。
> 行號是 2026-12-05 的 `main`；若之後檔案被改，以 class / method 名稱為準。

## 0. 先給結論：報告技術核心（挑 5 個）

| # | 技術核心 | 一句話 | 為什麼有說服力 | 主要位置 |
| --- | --- | --- | --- | --- |
| **A** | **Scene 堆疊 + 多型**（`BaseScene` / `SceneManager`） | 所有畫面（房間、小遊戲、過場、密室）都是同一個介面，`SceneManager` 只管堆疊 | 一個 `update/draw/handle_event` 介面撐起約 50 個 Scene 子類別（只計直接繼承 BaseScene、MenuScene、MinigameScene、BaseRoomScene、CineScene 的 class）；最容易 Demo | `scene_base.py:11,42` |
| **B** | **小遊戲整合：契約 + Adapter + Registry** | `MinigameScene` 是契約，7 個 package 各寫一個薄 adapter，`MINIGAME_SCENES` 一個 dict 決定誰是誰 | 回答「如何新增一款小遊戲」；有 7 個真實的 adapter（涵蓋 8 個遊戲 package）證明可行 | `minigame.py:36`、`scenes.py:121`、`*_scene.py` |
| **C** | **封裝：玩家資料與「恰好一次」的結算**（`PlayerProfile` / `PlaySession` / `RewardService`） | 錢只能經由有檢查的方法改變；一次付費只能結算或退款一次 | 有 bug 就會「多給票 / 吃票」，且有測試保證 | `player_profile.py:538`、`rewards.py:31,108` |
| **D** | **Observer：Profile → HUD / 自動存檔 / 故事** | 資料變了，訂閱者自己反應；`batch()` 把多次變動合併成一次存檔 | 玩家資料不認識 UI 與故事，卻能驅動兩者 | `player_profile.py:814-850`、`local_session.py:118` |
| **E** | **資料驅動的故事與 `Station` 繼承階層** | 任務/章節/道具是資料；可互動物件 `Prop → Station → 各種機台` | 展示「加內容不改引擎」與繼承+多型 | `quests.py`、`stations.py:26,141` |

> 備選第 5/6：`CineScene` 以 generator 實作腳本引擎（Template Method + coroutine，`finale_scene.py:72`）— 對「演算法/進階 Python」加分，但對 OOP 本身不如 A–E 直接，建議當「額外亮點」。

---

## 1. Classes and Objects

**解釋**：class 是型別藍圖，object 是帶有自己狀態的實例。
**真正的 OO vs 單純 class**：
- ✅ 真 OO（行為 + 狀態綁在一起、有不變條件）：`PlayerProfile`、`PlaySession`、`Inventory`、`SceneManager`、`QuestManager`、`ArcadeMachine`、`CatMaze` 的 `Run`/`Cat`/`Robot`、`neon_brawl` 的 `Fighter`。
- ⚠️ 只是資料容器（`@dataclass`，合理但不要吹成 OO）：`GameEvent`、`RewardBundle`、`RewardResult`、`QuestDef`、`ChapterDef`、`SecretItemDef`、`MiniGameResult`、`PlayerResult`（多數 `frozen=True`，是 value object）。
- ⚠️ 風格較程序式：`audio_synth.py`、各 `*_art.py`（大量函式 + 快取），這是合理選擇，報告不用強調它們是 OO。

**位置**：`rewards.py:31 PlaySession`、`inventory.py:11 Inventory`、`machine.py:216 ArcadeMachine`。

```python
# machine.py:270 — ArcadeMachine 知道自己的價格，也知道怎麼「付費開始一次遊玩」
def start_play(self, profile, use_coupon=False):
    name = self.name.upper()
    if use_coupon:
        if not profile.consume_item(FREE_PLAY_COUPON):
            return None
        return PlaySession(profile, self.game_id, 0, name, coupon=True)
    if not profile.spend_tokens(self.play_cost, name):
        return None
    return PlaySession(profile, self.game_id, self.play_cost, name)
```

**Demo**：投幣玩任一台機器（餘額 -1 → 結算 +Tickets）。

---

## 2. Encapsulation（封裝）

**解釋**：把狀態藏起來，只透過有規則的方法改變，維持不變條件（invariant）。

### 2.1 `PlayerProfile` 的錢包

- **位置**：`player_profile.py:153 PlayerProfile`；`spend_tokens` `:538`、`add_tickets` `:571`、`award_prize_tickets` `:579`、`refund_tokens` `:550`。
- 內部是 `self._tokens`、`self._tickets`（底線私有；外部只有 `@property tokens/tickets` 唯讀）。
- **不變條件**：餘額不為負；每次變動都記帳（`_log`）、通知訂閱者（`_notify`）、區分「earned / won / refunded」。

```python
# player_profile.py:538
def spend_tokens(self, amount, reason=None):
    """Take `amount` tokens. Returns False (and changes nothing) if the
    player cannot afford it."""
    if not self.can_afford_tokens(amount):
        return False
    if amount:
        self._tokens -= amount
        self._lifetime_tokens_spent += amount
        self._log(-amount, reason)
        self._notify(self.TOKEN, -amount, self._tokens)
    return True
```

### 2.2 `PlaySession`：只能結算一次

```python
# rewards.py:31（節錄）
class PlaySession:
    def __init__(self, profile, game_id, cost, name=None, coupon=False):
        ...
        self._settled = False

    def settle_result(self, player_result):
        if self._settled:          # 第二次呼叫直接忽略
            return None
        self._settled = True
        with self.profile.batch():
            self.profile.record_game_played(self.game_id)
            ...
            RewardService.grant(self.profile, player_result.reward)
        return player_result

    def refund(self):
        if self._settled:
            return False
        self._settled = True
        ...
```

- **為何**：小遊戲被關閉、崩潰、被 `on_quit` 與 `on_exit` 各呼叫一次時，都可能再度觸發結算；把「只能一次」放在物件自己身上，呼叫者就不用記得判斷。
- **沒有的話**：同一次投幣可能重複發票，或崩潰時吃掉代幣。
- **測試**：`test_rewards.py`（pay-once / refund-once）、`test_essentials.py`（「charges once and pays once」）。

### 2.3 `RewardService.grant`：永不丟例外

未知道具、錯誤數量會被略過並記錄，其餘照給（`rewards.py:132`）。「Inventory 嚴格（會 raise），RewardService 寬容」是刻意的分層。

### 2.4 存檔寫入

`save_io.write_json_atomic`（`save_io.py:11`）：寫臨時檔再原子 rename；`ProfileManager` 只接受自己管理的 profile 物件，避免一個 profile 蓋掉另一個的檔。

**怎麼跟老師講**：「金額不是 public 欄位，只能透過 `spend_tokens` 這種會檢查的方法改；而且一次付費的結算被封裝在 `PlaySession` 裡，所以不管小遊戲怎麼結束，錢都不會算兩次。」
**可 Demo**：✅ 餘額為 0 時按 E → 「NOT ENOUGH TOKENS / NOTHING WAS CHARGED」；`python run_tests.py arcade_lobby` 的 pay-once 測試。

**要誠實提的缺點**：`PlayerProfile` 有約 1,000 行、同時管錢包、每日任務、外觀、各小遊戲的每日上限（`award_neon21_tickets`、`award_pusher_tickets`、`award_pinball`…）— 這是「大類別」，見 [DEMO_READINESS.md](DEMO_READINESS.md) P1。

---

## 3. Abstraction（抽象）

**解釋**：讓使用者只依賴「做什麼」，不依賴「怎麼做」。

| 抽象 | 位置 | 隱藏了什麼 | 使用者 |
| --- | --- | --- | --- |
| `BaseScene` | `scene_base.py:11` | 這個畫面是房間、小遊戲還是過場 | `SceneManager`、`Game` |
| `MinigameScene` | `minigame.py:36` | 小遊戲內部規則、渲染、音訊 | `BaseRoomScene._end_play`、`create_minigame_scene` |
| `ControlScheme` / `PlayerInput` | `controls.py:26`、`input_router.py:20` | 實際按鍵碼（WASD / 方向鍵） | 所有場景與 adapter：讀 `action`，不讀 `key` |
| `GameSoundBus` | `audio_manager.py:792` | mixer、聲道、音量、靜音 | 嵌入的小遊戲 |
| `RewardBundle` | `rewards.py:162` | 獎勵如何被送進錢包/背包 | 任何要發獎的地方 |

```python
# minigame.py — hub 只認這個契約（節錄）
class MinigameScene(BaseScene):
    def get_reward(self): ...            # 一般：回傳 RewardResult(tickets, score)
    def get_result(self):                # 預設：用 get_reward() 包成 MiniGameResult
        ...
    @property
    def failed(self): return False       # True → 這次遊玩會被退款
```

**注意**：Python 沒有 `interface` 關鍵字，這裡用「基底類別 + 預設實作 + 文件」表達契約，**沒有使用 `abc.ABC`**。老師若問，直接說「我們用 duck typing + 基底類別；沒有用 ABC」，不要宣稱用了 abstract class。（`Station.interact()` 用 `raise NotImplementedError` 表達抽象方法，`stations.py:55`。）

**沒有的話**：hub 必須針對每款遊戲寫 `if game == "racer": ... elif ...`，加第八款就要改 hub。
**可 Demo**：✅ 玩不同遊戲看到同一套投幣/結算/回房間流程。

---

## 4. Inheritance（繼承）

**真正有意義的三條繼承鏈**（不是為了繼承而繼承）：

```text
BaseScene ─┬─ MinigameScene ─┬─ RetroRacerScene / CatMazeScene / PixelVolleyballScene /
           │                 │   CatTerritoryScene / GalaxyDefenderScene / NeonBrawlScene / PuzzleMazeScene
           │                 └─ MinigamePlaceholderScene（尚未註冊的機台）
           ├─ BaseRoomScene ─┬─ HomeRoomScene / ArcadeFloorScene / PrizePlazaScene
           ├─ CineScene ─┬─ LostSignalScene / ReopeningScene / EndingScene
           └─ GoldenAgeScene / TournamentHallScene / FinalChallengeScene / MenuScene → TitleScene, VendingScene, …

Prop ─ Station ─┬─ PrizeCounter / DailyBoard / VendingMachine / CapsuleStation / ClawStation / MiaoMeow / EntranceDoor …
                └─ LuckyCabinet ─ ChanceStation / Neon21Station / CoinPusherStation / PinballStation

Fighter ─┬─ PlayerFighter
         └─ EnemyFighter（neon_brawl/model.py:30,98,138）
```

```python
# stations.py:141 / 183 — 子類別只決定「按 E 要做什麼」，外觀與動畫由 LuckyCabinet 提供
class LuckyCabinet(Station):
    prompt_label = "PLAY"
    def __init__(self, pos, kind, label): ...
    def draw(self, surf):               # 動畫跑馬燈 + 螢幕
        super().draw(surf); ...

class Neon21Station(LuckyCabinet):
    def __init__(self, pos): super().__init__(pos, "neon21", "NEON 21")
    def interact(self, scene): scene.open_neon21()
```

- **為何**：房間每幀只做「找附近的 Station → 按 E → `station.interact(self)`」；所有「共同行為」（陰影、輪廓、高亮、互動閃光、觸發範圍）寫一次在 `Prop`/`Station`。
- **沒有的話**：29 個 Prop/Station 子類別各自複製繪製與互動範圍判斷。
- **誠實**：繼承深度 3–4 層，沒有過深；`HomeRoomScene` 的 `_HomeStation` 是「共同 prompt 行為」的中介類別（`home_stations.py:75`）。
- **Demo**：✅ 走到不同機台旁出現 `[E] PLAY …` 提示。

---

## 5. Polymorphism（多型）

**解釋**：以相同介面呼叫，不同實作產生不同行為。**全專案最強、最容易講清楚的概念。**

### 5.1 `SceneManager` 多型地驅動任何 Scene

```python
# scene_base.py:125 / 139（節錄）
def update(self, dt):
    ...
    if self.current:
        self.current.update(dt)             # 不管是房間、賽車、過場還是密室

def draw(self, canvas, screen):
    scene = self.current
    if scene and scene.full_resolution:     # 嵌入的 800×600 遊戲直接畫在視窗上
        scene.draw(screen)
    else:
        scene.draw(canvas); ... scale ...
```

### 5.2 房間不知道小遊戲是哪一款

```python
# scenes.py:138 — 一個 dict 查表，找不到就用 placeholder
def create_minigame_scene(game, machine, participants=None):
    scene_cls = MINIGAME_SCENES.get(machine.game_id, MinigamePlaceholderScene)
    scene = scene_cls(game, machine)
    ...
# room_scene.py:327 _end_play：results = scene.get_result()   # 每款遊戲各自算分
```

### 5.3 `station.interact(scene)`、`TRIAL_SCENES[trial_id]`

`legacy_terminal.py:51`：

```python
TRIAL_SCENES = {"trial_01": GoldenAgeScene, "trial_02": TournamentHallScene, "trial_03": FinalChallengeScene}
```

### 5.4 多型的第二個例子：`neon_cat_maze` 的 Mover

`Cat(Mover)`、`Robot(Mover)`（`neon_cat_maze/model.py:24,71,107`）共用移動邏輯，各自決定「在路口怎麼選方向」（`Cat.chooser` vs `ai.choose` 依 robot kind 的三種大腦）。

- **沒有的話**：`SceneManager` 要寫 `if isinstance(scene, RacerScene) ...`。
- **怎麼講**：「我們的 `SceneManager` 完全不知道現在在哪個畫面；它只對最上面那個物件呼叫 `update` 和 `draw`。賽車、房間、劇情過場全部都是 `BaseScene`。」
- **Demo**：✅ 走進機台（轉場 wipe）→ 離開，同一個 manager 切換。

---

## 6. Composition（組合）

**解釋**：「有一個」而非「是一個」；用物件拼出功能。

| 擁有者 | 擁有 | 位置 |
| --- | --- | --- |
| `Game` | `SceneManager`、`AudioManager`、`DisplayManager`、`LocalSession`、`RoomHub` | `game.py:27-` |
| `RoomHub` | 三個房間（lazy）、`CurrencyHUD`、`AmbienceManager`、`StoryDirector` | `room_scene.py:824` |
| `StoryDirector` | `QuestManager`、`MiaoBrain`、`ObjectiveTracker`、`QuestBanner`、`TourGuide`、`FinaleDirector` | `story.py:394` |
| `PlayerProfile` | `Inventory`（+ `ItemRegistry`）、每日任務、故事 dict | `player_profile.py:153` |
| 每個 adapter | **擁有**（不是繼承）該遊戲的 game 物件，例如 `NeonBrawlScene` 有 `self.brawl = BrawlGame(...)` | `neon_brawl_scene.py` |

**為何 adapter 用組合而非繼承**：小遊戲原本是獨立可執行的程式（有自己的 `main`、menu、loop）；若繼承，會把它的整個生命週期（自己開視窗、自己讀鍵盤）一併拖進來。用組合，adapter 就是「翻譯層」：把 hub 的 action 轉成遊戲的鍵、把遊戲的結果轉成 `PlayerResult`。
**例子**：`RetroRacerScene` 還要處理兩個專案都有 `game.py` / `settings.py` 同名模組的衝突（`load_retro_racer()`，`retro_racer_scene.py:29`，暫時調整 `sys.modules`）— 好用的故事，也是技術債（見 DEMO_READINESS）。
**Demo**：✅ 說明圖（SYSTEM_ARCHITECTURE §3）+ 啟動時顯示 `Game` 持有的物件。

---

## 7. Object Collaboration（物件協作）

「投幣玩一次」牽涉的物件鏈（完整 sequence diagram 見 [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md) §4）：

`Station/ArcadeMachine`（按 E）→ `BaseRoomScene._start_game`（`room_scene.py:588`）→ `create_minigame_scene` → `ArcadeMachine.start_play` → `PlayerProfile.spend_tokens` → `PlaySession` → `SceneManager.push(MinigameScene)` →（玩）→ `SceneManager.pop` → `BaseRoomScene._end_play` → `scene.get_result()` → `PlaySession.settle_result` → `RewardService.grant` → `PlayerProfile.add_tickets` → `_notify` → `CurrencyHUD` 動畫 + 自動存檔 + `QuestManager` 進度。

**協作中的責任切分**：
- 小遊戲：只決定分數與 Ticket 數（例：`galaxy_defender/settlement.py:tickets_for` 是純函式，可不開視窗測試）。
- 房間：決定何時付費、何時結算。
- Profile：只負責狀態不變條件。
- 故事：只聽事件，不控制玩法。

---

## 8. Modularity 與 Separation of Concerns

| 關注點 | 模組 |
| --- | --- |
| 規則（無 pygame 視窗也能跑） | `*/model.py`、`*/logic.py`、`*/settlement.py`、`cat_territory/solver.py` |
| 繪圖 | `*/rendering.py`、`*_art.py` |
| 輸入 | `controls.py`、`input_router.py`、`*/keyboard.py` |
| 內容（文字/資料） | `finale_script.py`、`golden_age_content.py`、`unbeaten_content.py`、`settings.MACHINES` |
| 儲存 | `save_io.py`、`profile_manager.py`、`save_lock.py` |
| 經濟 | `rewards.py`、`item_registry.py`、`player_profile.py` |

**證據**：`neon_cat_maze`、`galaxy_defender`、`cat_territory`、`pixel_volleyball`、`neon_brawl` 皆有 `model.py` / `rendering.py` / `game.py` / `settlement.py` 的分層；`tests/` 的核心測試只 import `model`/`settlement`，不開視窗。
**誠實**：獨立 package 並非完全獨立 — 多個 `rendering.py` 用 `from arcade_lobby.font import get_font`，`cat_minesweeper/audio.py` 用 `arcade_lobby.cat_voice`；`neon_brawl` 測試需要 `arcade_lobby/` 在 `PYTHONPATH`（`DEVELOPER_GUIDE.md` §2 有記載）。報告說「**低耦合**、依賴方向是 package → hub 的共用工具（字型、貓叫聲），規則本身不依賴 hub」，不要說「完全獨立」。

---

## 9. Design Patterns（真的有用到的）

| Pattern | 有？ | 位置 | 說明 / 誠實度 |
| --- | --- | --- | --- |
| **Adapter** | ✅ 明確 | `*_scene.py`（7 個） | 把 package 的 API 轉成 `MinigameScene`；最能站得住腳的 pattern |
| **Observer** | ✅ 明確 | `PlayerProfile.subscribe/subscribe_save/subscribe_events`（`:814-840`）、`LocalSession.add_listener`（`local_session.py:130`） | HUD、自動存檔、故事皆為訂閱者 |
| **Template Method** | ✅ | `BaseScene` 的 hook（`on_enter/on_exit/on_resume/on_quit`）、`MinigameScene.get_result()` 預設呼叫 `get_reward()`、`CineScene.script()` / `on_finished()` | 子類別覆寫 hook |
| **Registry / 簡單工廠** | ✅（輕量） | `scenes.MINIGAME_SCENES` + `create_minigame_scene`；`room_registry()`；`TRIAL_SCENES` | 是 dict 查表，不是 GoF Abstract Factory，勿吹大 |
| **Command（腳本）** | ⚠️ 類似 | `CineScene` 的指令（`say/fade/wait/music/tween`）由 generator yield | 可稱「以 generator 實作的腳本直譯器」，不要硬稱 Command pattern |
| **Strategy** | ⚠️ 弱 | `neon_cat_maze/ai.py` 三種 robot 策略、`neon_brawl/ai.py BossBrain`、`pixel_volleyball/ai.py VolleyAI` | 策略是以 `kind` 分支或獨立物件；非嚴格 Strategy 介面 |
| **Singleton** | ❌ 不要說 | `RetroRacerScene._racer` 是 class-level 快取（為了避免重建 2 秒），不是 Singleton 設計 | 還是技術債（共享可變狀態） |
| **MVC** | ⚠️ 近似 | `model.py` / `rendering.py` / `keyboard.py` 分檔 | 沒有正式 Controller class，說「model / view 分離」即可 |
| **Facade** | ⚠️ 輕量 | `RewardService.grant`、`StoryDirector`（房間只問它幾個問題） | 可提，但不用列為 pattern |

> **不要宣稱**：Abstract Factory、Builder、Decorator、Visitor（`visitors.py` 的 Visitor 是「訪客 NPC」，**不是** Visitor pattern）、State pattern（雖然有 `Screen(Enum)`、`MatchState`，是 enum + 分支，不是 State pattern 的類別）。

---

## 10. Data Structures and Algorithms

| 位置 | 內容 | 資料結構 / 演算法 | 備註 |
| --- | --- | --- | --- |
| `neon_cat_maze/pathing.py` | 機器人追捕 AI | **BFS 距離場**（`deque`），以 `(maze.name, target)` 快取 | 最適合 Demo；`best_option` / `farthest_option`（追與逃） |
| `cat_territory/solver.py` | 一隻貓/每行/每列/每區域、不相鄰 | **回溯搜尋（backtracking）**，`limit=2` 提早終止以檢查**唯一解** | `generator.py` 以此驗證出的謎題必為唯一解 |
| `puzzle_maze/solver.py` | 推箱子房間可解性 | **狀態空間 BFS**（以玩家連通區域正規化避免狀態爆炸） | `validator.py` 另有資源狀態搜尋 |
| `puzzle_maze/validator.py` | 整個地下城可通關 | 單調資源狀態搜尋（`deque`、`defaultdict`） | |
| `quests.py` | 章節是否完成 | **由擁有的物品推導**，遞迴 `chapter_unlocked(n)` | 不存冗餘狀態 → 不會不一致 |
| `retro_racer/ai.py` | AI 車手 | 規則式（前瞻、換道、彎道減速、人為失誤） | 註解明說「沒有 path finding」 |
| `pixel_volleyball/ai.py` | 排球 AI | 反應受限：每 180ms 重新瞄準、有誤差、每 4 球一次失神 | 「友善 AI」是設計 |
| `audio_synth.py` | 音樂合成 | 取樣波形合成 | |
| `settlement.py`（各遊戲） | Ticket 公式 | 純函式 + 上限（cap） | 可測試 |
| 多處 | `lru_cache` / `@cached` 美術快取、`font` 文字快取 | memoization | |

---

## 11. 「這樣做是不是過度包裝？」— 自我檢查（回答老師可能的質疑）

- **`EVENT_HANDLERS`（`local_session.py:36`）是字串 key 的 dict + lambda**，很多 handler 是 `lambda …: None`。優點：加事件不改 class；缺點：字串容易打錯、沒有型別。可說「這是簡單性與可擴充性的折衷」。
- **`hasattr(scene, "attach_players")`**（`room_scene.py:605`）說明 `_start_game` 對舊式 scene 做了相容；`MinigameScene` 已有這個方法，這個 `hasattr` 是殘留的防禦式程式碼。
- **有兩個 `MenuScene`**（`menu_kit.py:57`、`menus.py:60`）— 待確認是否重複實作（見 DEMO_READINESS P1）。
- **`LocalSession` 的 `players/profiles/avatars` 都是「長度為 1 的 list」**：重構前是雙人遊戲留下的相容層（`DEVELOPER_GUIDE.md` §4）。報告時如被問，誠實說：「早期支援雙人，後來改為單人；保留 list 介面避免大範圍改動」。
