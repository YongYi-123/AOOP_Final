# SYSTEM_ARCHITECTURE — 系統架構與 UML（Mermaid）

> 所有圖都可直接貼進 [mermaid.live](https://mermaid.live)、VS Code Mermaid 外掛或 GitHub 預覽。
> 關係符號依實際程式碼：`<|--` 繼承、`*--` 組合（生命週期綁定）、`o--` 聚合/持有、`-->` 關聯、`..>` 相依（使用）。
> 每張圖下方的「依據」欄列出你可以在程式碼中指出的位置。每張圖刻意只放**講得清楚的 6–12 個 class**。
> 簡報建議：§1 + §2 + §4 + §6 是必放；§3、§5、§7 視時間。

---

## 1. Overall System Architecture（整體分層）

```mermaid
flowchart TB
    subgraph ENTRY["進入點"]
        MAIN["main.py<br/>SaveLock + ProfileManager"]
    end

    subgraph HUB["arcade_lobby (Hub)"]
        direction TB
        GAME["Game<br/>game loop · 視窗 · 音訊"]
        SM["SceneManager<br/>scene stack + wipe"]
        ROOMS["RoomHub<br/>HOME · ARCADE FLOOR · PRIZE PLAZA"]
        STORY["StoryDirector<br/>QuestManager · Miao · Finale"]
        SESSION["LocalSession<br/>GameEvent dispatch"]
        PROFILE["PlayerProfile<br/>wallet · inventory · story state"]
        REWARD["PlaySession · RewardService"]
        TRIALS["Trial scenes<br/>GoldenAge · Tournament · FinalLock"]
    end

    subgraph ADAPTERS["Adapter scenes (MinigameScene)"]
        AD["RetroRacerScene · CatMazeScene · PixelVolleyballScene<br/>CatTerritoryScene · GalaxyDefenderScene<br/>NeonBrawlScene · PuzzleMazeScene"]
    end

    subgraph PKGS["獨立遊戲 packages（規則 + 繪圖 + 自己的測試）"]
        P["retro_racer · neon_cat_maze · pixel_volleyball<br/>cat_territory (+cat_minesweeper) · galaxy_defender<br/>puzzle_maze · neon_brawl"]
    end

    subgraph PERSIST["持久化"]
        PM["ProfileManager<br/>profiles.json + profiles/&lt;id&gt;.json"]
        IO["save_io.write_json_atomic"]
    end

    MAIN --> GAME
    GAME --> SM
    GAME --> SESSION
    GAME --> ROOMS
    ROOMS --> STORY
    SM -->|push/pop/replace| ROOMS
    SM -->|push/pop| AD
    SM -->|push| TRIALS
    AD -->|composition| P
    ROOMS -->|start_play| REWARD
    REWARD --> PROFILE
    SESSION --> PROFILE
    SESSION -.GameEvent.-> STORY
    PROFILE -.subscribe_save.-> PM
    PM --> IO
    AD -.get_result.-> ROOMS
```

**依據**：`main.py`（`SaveLock`→`ProfileManager`→`Game(...).run()`）；`game.py:27 Game.__init__`；`room_scene.py:824 RoomHub`；`story.py:394 StoryDirector`；`local_session.py:75 LocalSession`；`scenes.py:121 MINIGAME_SCENES`。
**講法（30 秒）**：「最上層是 `Game`，它只持有 `SceneManager`；畫面全是 Scene。Hub 管錢、故事、存檔；每款遊戲放在自己的 package，透過 adapter 掛進來。」

---

## 2. Scene Management Architecture（場景管理 + 繼承）

```mermaid
classDiagram
    class Game {
        +scenes : SceneManager
        +session : LocalSession
        +hub : RoomHub
        +audio : AudioManager
        +step(events, dt)
        +start_session(session)
        +return_to_title()
    }
    class SceneManager {
        -stack : list~BaseScene~
        +current : BaseScene
        +push(scene)
        +pop()
        +replace(scene)
        +reset(scene)
        +update(dt)
        +draw(canvas, screen)
    }
    class BaseScene {
        +full_resolution : bool
        +on_enter()
        +on_exit()
        +on_resume()
        +on_quit()
        +handle_event(event)
        +update(dt)
        +draw(surf)
    }
    class BaseRoomScene {
        +active_play
        +travel(door)
        +interact(station)
        -_start_game(machine)
        -_end_play(ran)
    }
    class HomeRoomScene
    class ArcadeFloorScene
    class PrizePlazaScene
    class MinigameScene {
        +machine
        +participants
        +failed : bool
        +get_reward()
        +get_result()
    }
    class CineScene {
        +script() generator
        +on_finished()
    }
    class RoomHub {
        +room(room_id)
        +travel(source, door)
        +story : StoryDirector
    }
    Game *-- SceneManager
    Game o-- RoomHub
    SceneManager o-- BaseScene : stack
    BaseScene <|-- BaseRoomScene
    BaseScene <|-- MinigameScene
    BaseScene <|-- CineScene
    BaseScene <|-- GoldenAgeScene
    BaseScene <|-- TournamentHallScene
    BaseScene <|-- FinalChallengeScene
    BaseRoomScene <|-- HomeRoomScene
    BaseRoomScene <|-- ArcadeFloorScene
    BaseRoomScene <|-- PrizePlazaScene
    MinigameScene <|-- RetroRacerScene
    MinigameScene <|-- NeonBrawlScene
    MinigameScene <|-- CatMazeScene
    CineScene <|-- LostSignalScene
    CineScene <|-- EndingScene
    RoomHub o-- BaseRoomScene : 3 rooms (lazy)
```

**驗證過的事實**：
- `Game.scenes = SceneManager()`（`game.py` `__init__`）→ 組合。
- `SceneManager.stack` 是 list，只有最上層收 input/update（`scene_base.py:125` 起）；`push/pop/replace/reset` 會先跑掃描線 wipe，轉場期間 `handle_event` 被忽略（`scene_base.py:handle_event` 的 `not self.transitioning`）→ 避免「一個按鍵 pop 兩次」。
- 房間之間用 `replace`（不是 push），小遊戲/對話用 `push`；`RoomHub.room()` 以 lazy 方式建立並**保留**房間實例。
- `RoomHub` 的 `RoomHub.room` 持有 `registry[room_id](self.game, self)`，所以 `RoomHub` 對房間是聚合（`o--`），不是組合：房間關閉後不會被銷毀。
- 為了精簡，圖中省略了其他 Scene 子類別（`MenuScene`→`TitleScene`/`VendingScene`、Neon21Scene 等直接繼承 `BaseScene`）。

**講法**：「`SceneManager` 是一個堆疊：房間在最下面、小遊戲 push 在上面，離開時 pop，房間會收到 `on_resume`。」（可搭配 Demo：走進機台 → 轉場 → 離開）

---

## 3. Station / Prop 階層（房間裡的可互動物件）

```mermaid
classDiagram
    class Prop {
        +sprite
        +footprint : Rect
        +solid : bool
        +sort_y
        +update(dt)
        +draw(surf)
    }
    class Station {
        +prompt_label
        +zone : Rect
        +highlight : bool
        +activate()
        +interact(scene)
    }
    class LuckyCabinet {
        +kind
        +draw(surf)
    }
    class Neon21Station
    class CoinPusherStation
    class PinballStation
    class ChanceStation
    class PrizeCounter
    class VendingMachine
    class ClawStation
    class MiaoMeow
    class EntranceDoor
    class ArcadeMachine {
        +id
        +game_id
        +play_cost
        +can_play(profile)
        +start_play(profile)
    }
    Prop <|-- Station
    Station <|-- LuckyCabinet
    LuckyCabinet <|-- Neon21Station
    LuckyCabinet <|-- CoinPusherStation
    LuckyCabinet <|-- PinballStation
    LuckyCabinet <|-- ChanceStation
    Station <|-- PrizeCounter
    Station <|-- VendingMachine
    Station <|-- ClawStation
    Station <|-- MiaoMeow
    Station <|-- EntranceDoor
    ArcadeMachine ..> PlaySession : creates
```

**注意（誠實）**：`ArcadeMachine` 繼承 `AnimatedSprite`（`machine.py:216`），**不是** `Station`；房間以相同的「有 `zone`/`highlight`/`activate`」方式處理兩者（duck typing，見 `BaseRoomScene._candidates` `room_scene.py:750`）。要在簡報講「多型」，講 `Station.interact(scene)`；講 `ArcadeMachine` 時說它是「資料驅動的機台」。

---

## 4. Player Profile and Economy System（資料/經濟）

### 4.1 Class diagram

```mermaid
classDiagram
    class PlayerProfile {
        -_tokens
        -_tickets
        +tokens (read-only)
        +tickets (read-only)
        +spend_tokens(n) bool
        +add_tickets(n)
        +award_prize_tickets(n)
        +refund_tokens(n)
        +subscribe(cb)
        +subscribe_save(cb)
        +subscribe_events(cb)
        +batch()
        +to_dict()
        +from_dict()
    }
    class Inventory {
        +add_item(id, qty) int
        +remove_item(id, qty) bool
    }
    class ItemRegistry
    class ArcadeMachine {
        +play_cost
        +start_play(profile)
    }
    class PlaySession {
        -_settled
        +settle_result(player_result)
        +refund()
    }
    class RewardService {
        <<static>>
        +grant(profile, bundle)
        +grant_item(profile, id, qty)
    }
    class RewardBundle {
        <<frozen dataclass>>
        tokens, tickets, items, reason
    }
    class MinigameScene {
        +get_result()
    }
    class MiniGameResult {
        <<frozen dataclass>>
    }
    class PlayerResult {
        <<frozen dataclass>>
        profile_id, score, reward
    }
    class ProfileManager {
        +create_profile(name)
        +load_profile(id)
        +save_profile(profile)
    }
    class CurrencyHUD
    PlayerProfile *-- Inventory
    Inventory --> ItemRegistry
    ArcadeMachine ..> PlaySession : creates
    PlaySession --> PlayerProfile
    PlaySession ..> RewardService : delegates payout
    RewardService ..> PlayerProfile : add_tokens / add_tickets / add_item
    RewardService ..> RewardBundle
    MinigameScene ..> MiniGameResult : returns
    MiniGameResult *-- PlayerResult
    PlayerResult *-- RewardBundle
    ProfileManager o-- PlayerProfile : one shared instance per id
    PlayerProfile ..> CurrencyHUD : notifies (Observer)
    PlayerProfile ..> ProfileManager : autosave (Observer)
```

### 4.2 Sequence：投幣 → 玩 → 結算（Demo §A 對應）

```mermaid
sequenceDiagram
    actor P as Player
    participant R as BaseRoomScene
    participant M as ArcadeMachine
    participant PF as PlayerProfile
    participant S as PlaySession
    participant SM as SceneManager
    participant G as MinigameScene (adapter)
    participant RS as RewardService
    participant HUD as CurrencyHUD / autosave

    P->>R: 按 E（靠近機台）
    R->>R: _start_game(machine)
    R->>G: create_minigame_scene() — 先建場景，再收費
    R->>M: start_play(profile)
    M->>PF: spend_tokens(cost)
    PF-->>HUD: notify(TOKEN, -1)
    M-->>R: PlaySession
    R->>SM: push(scene)
    P->>G: 遊玩
    G->>SM: pop()
    SM-->>R: on_resume() → _end_play(ran)
    R->>G: get_result()
    R->>S: settle_result(player_result)
    S->>PF: batch(): record_game_played / record_score
    S->>RS: grant(profile, bundle)
    RS->>PF: add_tickets(n)
    PF-->>HUD: notify(TICKET, +n) → HUD 動畫 · batch 結束才存檔一次
    Note over S: 第二次 settle / refund 一律被忽略 (_settled)
```

**依據**：`room_scene.py:588 _start_game`、`:327 _end_play`；`machine.py:270 start_play`；`rewards.py:48,68,83 settle/settle_result/refund`、`:132 grant`；`player_profile.py:538,571,828 spend_tokens/add_tickets/batch`。
**經濟規則**（`settings.py`）：起始 `STARTING_TOKENS = 10`、`STARTING_TICKETS = 0`、預設 `DEFAULT_PLAY_COST = 1` Token；遊戲 Ticket 公式在各 package 的 `settlement.py`（例：`galaxy_defender.settlement.tickets_for`：`min(cap, waves_cleared*per_wave + score//per_score)`，分數 0 → 0 張）。
**Ticket 的三種來源**（`PlayerProfile` 方法註解中明確區分，故事里程碑讀這些計數器）：`add_tickets`（Arcade Floor，計入 earned）、`award_*`（Lucky Corner/夾娃娃，計入 won）、`refund_*`（退款，不計入）。

---

## 5. Minigame Integration Architecture

```mermaid
flowchart LR
    subgraph HUB["Hub 側（穩定）"]
        MACH["settings.MACHINES<br/>（資料：id, name, play_cost…）"]
        REG["scenes.MINIGAME_SCENES<br/>game_id → scene class"]
        FAC["create_minigame_scene()"]
        MS["MinigameScene 契約<br/>get_reward / get_result / failed"]
        ROOM["BaseRoomScene<br/>收費 / 結算 / 退款"]
    end
    subgraph ADAPT["Adapter（每款一個，薄）"]
        A1["NeonBrawlScene"]
        A2["CatMazeScene"]
        A3["RetroRacerScene"]
    end
    subgraph PKG["遊戲 package（可獨立執行）"]
        G1["neon_brawl<br/>BrawlGame · Campaign · Fighter"]
        G2["neon_cat_maze<br/>CatMazeGame · Run · Maze"]
        G3["retro_racer<br/>Game · Race · AIDriver"]
    end
    MACH --> ROOM
    ROOM --> FAC
    FAC --> REG
    REG --> A1 & A2 & A3
    A1 -->|has-a| G1
    A2 -->|has-a| G2
    A3 -->|has-a| G3
    A1 & A2 & A3 -.is-a.-> MS
    A1 & A2 & A3 -.get_result.-> ROOM
```

**責任表（講「如何整合」用）**

| 層 | 負責 | 不負責 |
| --- | --- | --- |
| 遊戲 package | 規則、渲染、自己的選單、分數與 Ticket 公式 | 扣款、發獎、存檔、讀 hub 的 profile 檔 |
| Adapter (`*_scene.py`) | 把 hub 的 `action` 轉成遊戲鍵；把 hub 的 mixer 提供給遊戲；把遊戲結果包成 `PlayerResult`；離開時 `scenes.pop()` | 規則 |
| Hub (`BaseRoomScene` / `PlaySession`) | 收費、結算一次、失敗退款、HUD、存檔 | 遊戲細節 |

**新增第 8 款遊戲的步驟**（精確對應 `docs/DEVELOPER_GUIDE.md` §7）：
1. 寫 `MinigameScene` 子類別（建構子 `(game, machine)`）。
2. 覆寫 `get_reward()` 或 `get_result()`（必須**冪等**；一次拜訪只付最佳一次）。
3. 離開時 `self.game.scenes.pop()`，設 `leaving` 旗標。
4. `on_exit` / `on_quit` 停掉自己的聲音。
5. 在 `scenes.MINIGAME_SCENES` 註冊 `game_id`，並在 `settings.MACHINES` 加一筆資料。
（完全不用改 `BaseRoomScene` / `PlaySession` / `PlayerProfile`。沒有註冊的機台會顯示 `MinigamePlaceholderScene`。）

---

## 6. Quest and Story Progression System（事件驅動）

### 6.1 Class diagram

```mermaid
classDiagram
    class LocalSession {
        +dispatch(GameEvent) bool
        +add_listener(cb)
        +primary : LocalPlayer
    }
    class GameEvent {
        <<frozen dataclass>>
        type, player_id, amount, key, game_id
    }
    class PlayerProfile {
        +story : dict
        +subscribe_events(cb)
    }
    class QuestManager {
        +state : dict
        +active : QuestDef
        +current_chapter
        +chapter_complete(n)
        +chapter_unlocked(n)
        +finale_stage
        +handle(event, key)
    }
    class QuestDef {
        <<dataclass>>
        id, title, trigger, hints, chapter
    }
    class ChapterDef {
        <<dataclass>>
        number, item, trial
    }
    class SecretItemDef
    class StoryDirector {
        +manager : QuestManager
        +brain : MiaoBrain
        +tracker : ObjectiveTracker
        +banner : QuestBanner
        +finale : FinaleDirector
    }
    class FinaleDirector
    class LegacyTerminalScene {
        +TRIAL_SCENES
    }
    class RoomHub
    LocalSession ..> GameEvent : dispatch
    QuestManager ..> LocalSession : add_listener
    QuestManager ..> PlayerProfile : subscribe / subscribe_events / story state
    QuestManager o-- QuestDef : QUESTS
    QuestManager ..> ChapterDef : CHAPTERS
    QuestManager ..> SecretItemDef : SECRET_ITEMS
    StoryDirector *-- QuestManager
    StoryDirector *-- FinaleDirector
    RoomHub *-- StoryDirector
    LegacyTerminalScene ..> QuestManager : unlock check
```

### 6.2 主線資料流

```mermaid
flowchart LR
    A["玩家行為<br/>(玩遊戲/摸貓/找到線索/完成 Trial)"] --> B["GameEvent"]
    B --> C["LocalSession.dispatch"]
    C --> D["EVENT_HANDLERS → PlayerProfile<br/>（計數、紀錄）"]
    C --> E["listeners → QuestManager._on_session_event"]
    D -.profile.subscribe.-> E
    E --> F["推進 QuestDef / 設 story flag / 通知"]
    F --> G["Notification 佇列"]
    G --> H["QuestBanner · ObjectiveTracker · Quest Log"]
    F --> I["PlayerProfile.set_story → autosave"]
```

### 6.3 章節進度「推導，不儲存」

```text
chapter_complete(n)  = has_secret_item(CHAPTERS[n-1].item) AND trial_done(CHAPTERS[n-1].trial)
chapter_unlocked(1)  = secret_interface_unlocked        # 販賣機隱藏輸入
chapter_unlocked(n)  = chapter_unlocked(n-1) AND chapter_complete(n-1)
finale_unlocked      = chapter_unlocked(4)               # 三道具 + 三試煉
```

（`quests.py` `QuestManager.chapter_complete / chapter_unlocked / current_chapter / finale_unlocked`）
**好處**：不會出現「狀態說 Chapter 2，但道具其實沒拿」的不一致；舊存檔也能遷移。

### 6.4 終章腳本引擎（選講）

```mermaid
classDiagram
    class BaseScene
    class CineScene {
        +script() generator
        +skipping : bool
        +section markers
        +on_finished()
    }
    class LostSignalScene
    class ReopeningScene
    class EndingScene
    class ChoiceScene
    class FinaleDirector
    class VisitorCrowd
    BaseScene <|-- CineScene
    CineScene <|-- LostSignalScene
    CineScene <|-- ReopeningScene
    CineScene <|-- EndingScene
    BaseScene <|-- ChoiceScene
    FinaleDirector ..> LostSignalScene : push
    FinaleDirector ..> ChoiceScene : OPEN THE DOORS?
    ChoiceScene ..> ReopeningScene
    ReopeningScene ..> EndingScene
    VisitorCrowd ..> BaseRoomScene : 重新開幕後在各房間
```

> 精確性提醒：`ChoiceScene` 直接繼承 `BaseScene`（`finale_scene.py:667`），其他三個繼承 `CineScene`。`FinaleDirector` → 各場景的具體呼叫路徑（誰 push 誰）請以 `finale_flow.py:181 FinaleDirector` 為準；上圖只表達「流程順序」，簡報若要放請再對一次程式碼。

---

## 7. 存檔與資料安全（選講）

```mermaid
flowchart TB
    PF["PlayerProfile<br/>每次變動 → _notify"] -->|subscribe_save| PM["ProfileManager.save_profile"]
    PM -->|"拒絕不是自己管理的 profile"| X["❌ 不能覆蓋別人的檔"]
    PM --> W["save_io.write_json_atomic<br/>temp file → os.replace"]
    W --> F["saves/profiles/&lt;id&gt;.json"]
    IDX["saves/profiles.json (index v2)"]
    PM --> IDX
    LOCK["SaveLock<br/>一個資料夾一個執行中的遊戲"] -.main.py.-> PM
    CORRUPT["讀檔失敗 → 改名 .corrupt（不刪）"] -.-> PM
    MIG["舊 save_data.json → 第一個 profile<br/>（保留 .migrated）"] -.-> PM
```

**依據**：`save_io.py:11`、`profile_manager.py:95`、`save_lock.py`、`player_profile.py:828 batch()`、`DEVELOPER_GUIDE.md` §5。
**測試**：`test_profiles.py`（新增/讀取/遷移/損毀）、`test_save_lock.py`。

---

## 8. 簡報用圖建議

| 簡報頁 | 圖 | 備註 |
| --- | --- | --- |
| 系統總覽 | §1 | 最多 9 個框；可把 PERSIST 拿掉 |
| Scene / 多型 | §2（可刪到 6 個 class） | 與 Demo 轉場同頁 |
| 小遊戲整合 | §5 | 搭配「新增小遊戲 5 步」 |
| 經濟 + 封裝 | §4.2 sequence | 一張圖講完「投幣玩一次」 |
| 故事 | §6.2 flowchart | 不用 §6.1，太密 |
| 備用（Q&A 用） | §3、§6.3、§7 | |
