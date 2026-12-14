<div align="center">

<img src="docs/assets/readme/miao_meow.gif" alt="Miao Meow, the arcade's little black cat with a golden crown" width="120">

# NEON CORNER ARCADE
### The Lost Signal

**Play. Explore. Discover. Remember.**

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Pygame CE](https://img.shields.io/badge/Pygame--CE-2.5%2B-2EA44F)
![Pixel Art](https://img.shields.io/badge/Art-Pixel%20Art-ff4fa3)
![Single Player](https://img.shields.io/badge/Mode-Single%20Player-8a5cf6)
![AOOP Project](https://img.shields.io/badge/AOOP%20Project-0a7ea4)

A single-player pixel-art arcade adventure built with Python and pygame-ce for the Advanced Object-Oriented Programming course at National Yang Ming Chiao Tung University (NYCU).

<img src="docs/assets/readme/arcade_showcase.gif" alt="Gameplay from HOME, the Arcade Floor, a minigame, the Prize Plaza and the Neon Claw" width="640">

*Real gameplay from the arcade and its minigames.*

</div>

## Contents

- [About the Game](#about-the-game)
- [Main Story](#main-story)
- [Explore the Arcade](#explore-the-arcade)
- [Minigames](#minigames)
- [Gameplay Videos](#gameplay-videos)
- [Quick Start](#quick-start)
- [How to Play](#how-to-play)
- [Code Architecture](#code-architecture)
- [Testing](#testing)
- [Team and Documentation](#team-and-documentation)

## About the Game

> You wake up inside a mysterious arcade with no obvious way out. With Miao Meow as your guide, explore its rooms, play its cabinets, collect prizes, and uncover the secrets behind its glowing machines.

Neon Corner Arcade is a top-down adventure about exploring a lively arcade. Move between **HOME**, the **ARCADE FLOOR**, and the **PRIZE PLAZA**; spend Tokens to play games, earn Tickets, and trade them for prizes. Build your collection, customize your room, and follow the story at your own pace.

| What you can do | What to expect |
| --- | --- |
| Explore | Visit three connected rooms filled with interactive furniture, cabinets, cats, and characters. |
| Play | Take on seven arcade minigames, each with its own rules and records. |
| Collect | Earn Tickets, trade for prizes, pull capsules, or try the Lucky Corner and Neon Claw. |
| Customize | Change outfits, decorate HOME, and complete daily challenges. |
| Discover | Follow a spoiler-free story with environmental clues and secrets across the arcade. |

## Main Story

The main quest follows the player, Miao Meow, and the arcade's forgotten history across three secret trials and a finale. Read the [Traditional Chinese story script](docs/THE_LOST_SIGNAL_SCRIPT.md) for a spoiler-filled, code-checked narrative adaptation of the current game—not a translation of the reference screenplay.

## Explore the Arcade

<table>
  <tr>
    <td width="33%" valign="top"><img src="docs/assets/readme/room_home.png" alt="HOME" width="280"></td>
    <td width="33%" valign="top"><img src="docs/assets/readme/room_arcade_floor.png" alt="ARCADE FLOOR" width="280"></td>
    <td width="33%" valign="top"><img src="docs/assets/readme/room_prize_plaza.png" alt="PRIZE PLAZA" width="280"></td>
  </tr>
  <tr>
    <td align="center" valign="top"><b>HOME</b><br>Your lounge, wardrobe, decorations, collection, and daily board.</td>
    <td align="center" valign="top"><b>ARCADE FLOOR</b><br>Spend Tokens at the cabinets and earn Tickets by playing.</td>
    <td align="center" valign="top"><b>PRIZE PLAZA</b><br>Trade Tickets, open capsules, and visit the Lucky Corner and Neon Claw.</td>
  </tr>
</table>

### Meet the locals

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/assets/readme/miao_meow.gif" alt="Miao Meow" width="110"><br>
      <b>Miao Meow</b><br>
      Your energetic guide to the arcade and its mysteries.
    </td>
    <td align="center" width="50%">
      <img src="docs/assets/readme/mochi.gif" alt="Mochi" width="110"><br>
      <b>Mochi</b><br>
      The practical shopkeeper of the Prize Plaza.
    </td>
  </tr>
</table>

## Minigames

Each cabinet has its own rules and records. Press `F2` inside a cabinet to see its on-screen control guide.

<table>
  <tr>
    <td width="33%" align="center" valign="top"><img src="docs/assets/readme/game_racer.gif" alt="Retro Racer gameplay" width="240"><br><b>Retro Racer</b><br><sub>Race from a behind-the-car view across tracks or try endless mode.</sub></td>
    <td width="33%" align="center" valign="top"><img src="docs/assets/readme/game_maze.gif" alt="Neon Cat Maze gameplay" width="240"><br><b>Neon Cat Maze</b><br><sub>Collect fish, dodge security robots, and use catnip to turn the tables.</sub></td>
    <td width="33%" align="center" valign="top"><img src="docs/assets/readme/game_volleyball.gif" alt="Cat Volleyball gameplay" width="240"><br><b>Cat Volleyball</b><br><sub>Jump, receive, and spike a yarn ball against the CPU.</sub></td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top"><img src="docs/assets/readme/game_territory.png" alt="Cat Territory gameplay" width="240"><br><b>Cat Territory</b><br><sub>Place one cat per colour, row, and column without cats touching.</sub></td>
    <td width="33%" align="center" valign="top"><img src="docs/assets/readme/game_starfall.gif" alt="Starfall Assault gameplay" width="240"><br><b>Starfall Assault</b><br><sub>Hold the line against waves of descending invaders.</sub></td>
    <td width="33%" align="center" valign="top"><img src="docs/assets/readme/game_dungeon.gif" alt="Puzzle Maze gameplay" width="240"><br><b>Puzzle Maze</b><br><sub>Explore a dungeon with levers, keys, bombs, and puzzle rooms.</sub></td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top"><img src="docs/assets/readme/game_brawl.gif" alt="Neon Brawl gameplay" width="240"><br><b>Neon Brawl</b><br><sub>Pick a fighter, chain attacks, and battle through the lab.</sub></td>
    <td width="33%" align="center" valign="top"><img src="docs/assets/readme/game_claw.gif" alt="Neon Claw gameplay" width="240"><br><b>Neon Claw</b><br><sub>Line up the claw and try to win a plush prize.</sub></td>
    <td align="center" valign="middle"><b>Lucky Corner</b><br><sub>Bonus games include NEON 21, high-low, a lucky wheel, a coin pusher, and pinball.</sub></td>
  </tr>
</table>

## Gameplay Videos

These clips are real gameplay recordings. The trailer and selected demos are spoiler-free:

- [Gameplay trailer](docs/presentation/slides/media/trailer.mp4)
- [Room transitions](docs/presentation/slides/media/scene_transition.mp4)
- [Minigame integration](docs/presentation/slides/media/minigame_integration.mp4)
- [Token and Ticket reward flow](docs/presentation/slides/media/reward_flow.mp4)
- [Retro Racer](docs/presentation/slides/media/retro_racer.mp4)
- [Cat Territory](docs/presentation/slides/media/cat_territory.mp4)
- [Puzzle Maze](docs/presentation/slides/media/puzzle_maze.mp4)
- [Neon Cat Maze enemy movement](docs/presentation/slides/media/bfs_demo.mp4)

## Quick Start

Requirements: **Python 3.10 or later** (developed on Python 3.12) and [pygame-ce](https://pyga.me/) 2.5 or later. Do not install pygame-ce alongside the original `pygame` package.

Clone the repository:

```bash
git clone https://github.com/YongYi-123/AOOP_Final.git
cd AOOP_Final
```

### Ubuntu or WSL

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python arcade_lobby/main.py
```

### Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe arcade_lobby\main.py
```

To select a visual style, add `--style neon_lofi`, `--style lofi`, or `--style neon` to the launch command. The default is `neon_lofi`.

The title screen lets you create a profile or continue an existing one. Each profile saves its own progress automatically in `arcade_lobby/saves/`. If **SAVE FAILED** appears, press `F12` to retry.

## How to Play

1. Create a profile or continue from the title screen.
2. Explore **HOME**, meet Miao Meow, and open the Quest Log with `Q`.
3. Visit the **ARCADE FLOOR** and play cabinets to earn Tickets.
4. Spend Tickets at the **PRIZE PLAZA** and explore its bonus games.
5. Follow the story prompts and look for environmental clues.

| Key | Action |
| --- | --- |
| `W A S D` or arrow keys | Move and navigate menus |
| `E` or `Enter` | Interact, confirm, or advance dialogue |
| `Q` | Open the Quest Log |
| `Tab` | Toggle the quest tracker |
| `I` | Open the bag in arcade rooms |
| `T` | Emote |
| `F2` | Show controls in supported cabinets |
| `Esc` | Go back or close the current menu |
| `F4` | Open audio settings |
| `F6` / `F7` | Lower / raise music volume |
| `F8` / `F9` | Lower / raise effects volume |
| `M` | Mute or unmute |
| `F11` or `Alt+Enter` | Toggle fullscreen |
| `F12` | Retry a failed save |

## Code Architecture

The arcade hub in `arcade_lobby/` owns rooms, profiles, story progress, and the scene stack. Each full minigame is a separate package connected to the hub through a scene adapter. This keeps the hub's cabinet flow consistent while each game owns its own rules. The two diagrams below show major systems and core classes only.

### System flowchart

```mermaid
%%{init: {"htmlLabels": false, "flowchart": {"htmlLabels": false, "padding": 28}}}%%
flowchart TB
    Main(["main.py<br/>entry point"])

    subgraph Core["Core framework"]
        Game["Game<br/>main loop"]
        Scenes["SceneManager<br/>scene stack"]
        Shared["Shared services<br/>audio · display<br/>font · gfx · ui"]
    end

    subgraph Hub["Arcade hub"]
        RoomHub["RoomHub"]
        Rooms["Room scenes<br/>HOME<br/>ARCADE FLOOR<br/>PRIZE PLAZA"]
    end

    subgraph Games["Minigames and economy"]
        Adapters["MinigameScene<br/>adapters<br/>MINIGAME_SCENES"]
        Packages["Minigame<br/>packages<br/>retro_racer, ..."]
        Pay["PlaySession<br/>pay, settle<br/>or refund once"]
        Cabinets["Built-in<br/>cabinets<br/>claw, pinball, ..."]
    end

    subgraph Story["Quests and story"]
        Director["StoryDirector<br/>Miao Meow<br/>dialogue"]
        Quests["QuestManager<br/>chapters<br/>secret items"]
        Trials["Trial and<br/>finale scenes"]
    end

    Profile[("PlayerProfile<br/>wallet, inventory<br/>records, story<br/>saved by<br/>ProfileManager")]

    Main --> Game
    Game --> Scenes
    Game --> Shared
    Game --> RoomHub
    Scenes -.->|runs the top scene| Rooms
    RoomHub --> Rooms
    RoomHub --> Director
    Director --> Quests
    Rooms --> Adapters
    Adapters --> Packages
    Rooms --> Pay
    Rooms --> Cabinets
    Rooms -->|hidden terminals| Trials
    Adapters -.->|"GameEvent via<br/>LocalSession"| Quests
    Trials -.->|GameEvent| Quests
    Pay --> Profile
    Cabinets --> Profile
    Quests --> Profile
```

**What it shows.** `main.py` builds one `Game`, which owns the scene stack and the shared services. Once a profile is chosen from the saves that `ProfileManager` keeps, `Game` starts a `RoomHub`. The rooms open everything else: a paid machine goes through a `PlaySession` and an adapter scene, the Prize Plaza cabinets run inside the hub, and the trials sit behind hidden terminals. Solid arrows mean "creates, owns or writes to". Dotted arrows are runtime messages.

**Why it stays maintainable.** Systems change `PlayerProfile` only through its methods, so nothing edits the wallet or the story state directly. Minigames never call `QuestManager`. They post a `GameEvent` on the `LocalSession`, and the quest system decides what it means. Most game packages borrow nothing from the hub except small helpers such as `font` and `cat_voice`. Their adapter in `arcade_lobby/` handles input, audio and payment. `puzzle_maze` is the exception: it keeps its adapter inside the package and reuses the hub's dialogue and Miao Meow code for its story rooms.

### Core classes

```mermaid
%%{init: {"htmlLabels": false, "class": {"htmlLabels": false}}}%%
classDiagram
    direction TB

    class Game {
        +scenes: SceneManager
        +hub: RoomHub
        +start_session(session)
        +run()
    }
    class SceneManager {
        -stack: list
        +current: BaseScene
        +push(scene)
        +pop()
        +replace(scene) bool
    }
    class BaseScene {
        +full_resolution = False
        +on_enter()
        +on_exit()
        +on_resume()
        +handle_event(event)
        +update(dt)
        +draw(surf)
    }
    class RoomHub {
        -_rooms: dict
        +room(room_id) BaseRoomScene
        +travel(source, door) bool
    }
    class BaseRoomScene {
        +active_play
        -_start_game(machine)
        -_end_play(ran)
    }
    class MinigameScene {
        <<contract>>
        +machine: ArcadeMachine
        +own_audio = True
        +failed: bool
        +get_reward() RewardResult
        +get_result() MiniGameResult
    }
    class MiniGameResult {
        <<frozen dataclass>>
        +player_results: tuple
        +for_profile(profile_id)
    }
    class ArcadeMachine {
        +game_id
        +play_cost
        +can_afford(profile) bool
        +start_play(profile, use_coupon) PlaySession
    }
    class PlaySession {
        +cost
        +coupon: bool
        -_settled: bool
        +settle_result(result)
        +refund() bool
    }
    class PlayerProfile {
        -_tokens: int
        -_tickets: int
        +tokens: int
        +spend_tokens(amount) bool
        +add_tickets(amount)
        +subscribe(callback)
        +batch()
    }
    class Inventory {
        +add_item(item_id, quantity) int
    }
    class LocalSession {
        -_listeners: list
        +dispatch(event) bool
        +add_listener(callback)
    }
    class GameEvent {
        <<frozen dataclass>>
        +type: str
        +player_id: str
        +key: str
    }
    class StoryDirector {
        +on_room_enter(room)
    }
    class QuestManager {
        +handle(name, key)
        +on_change(callback)
    }

    Game *-- SceneManager
    Game *-- RoomHub
    Game o-- LocalSession
    SceneManager o-- BaseScene : stack

    BaseScene <|-- BaseRoomScene
    BaseScene <|-- MinigameScene
    BaseRoomScene <|-- HomeRoomScene
    BaseRoomScene <|-- ArcadeFloorScene
    BaseRoomScene <|-- PrizePlazaScene
    MinigameScene <|-- NeonBrawlScene
    MinigameScene <|-- CatMazeScene
    NeonBrawlScene *-- BrawlGame : neon_brawl
    CatMazeScene *-- CatMazeGame : neon_cat_maze

    RoomHub o-- BaseRoomScene : builds once, keeps
    RoomHub *-- StoryDirector
    StoryDirector *-- QuestManager
    StoryDirector *-- MiaoBrain
    StoryDirector ..> StoryDialogue : opens

    BaseRoomScene o-- ArcadeMachine : interactables
    BaseRoomScene ..> MinigameScene : launches
    MinigameScene --> ArcadeMachine
    MinigameScene ..> MiniGameResult : get_result
    ArcadeMachine ..> PlaySession : start_play
    PlaySession --> PlayerProfile : pays or refunds once

    CatMazeScene ..> GameEvent : clue found
    LocalSession ..> GameEvent : dispatch
    QuestManager ..> LocalSession : add_listener
    LocalSession o-- PlayerProfile
    PlayerProfile *-- Inventory
```

**What it shows.** Inheritance runs down from `BaseScene`, and composition runs across: `Game` owns the `SceneManager` and the `RoomHub`, `RoomHub` owns the `StoryDirector`, and `StoryDirector` owns the `QuestManager` and Miao Meow's `MiaoBrain`. `NeonBrawlScene` and `CatMazeScene` stand in for all seven adapters. Each one wraps the game object from its own package. Members are trimmed to the ones the points below rely on.

**Details worth a closer look**

- **One scene interface.** `SceneManager` drives every scene through the same calls: `handle_event`, `update` and `draw` each frame, plus the lifecycle hooks `on_enter`, `on_exit` and `on_resume` when the stack changes. A scene that needs the full window instead of the low-res pixel canvas sets `full_resolution = True`, as `RetroRacerScene` does. `replace()` returns `False` while a scene wipe is running, so a doorway can never trigger twice.
- **Rooms are built once.** `RoomHub.room()` builds each room the first time it is visited and keeps it, so a room is exactly as the player left it.
- **Pay exactly once.** `ArcadeMachine.start_play()` takes the tokens and returns a `PlaySession`. When the minigame closes, the room either settles it with the game's result or refunds it if `failed` is `True`. The private `_settled` flag makes every later call a no-op, so one token can never pay out twice.
- **Encapsulated wallet.** `PlayerProfile` keeps `_tokens` and `_tickets` private behind read-only properties. Changes go through checked methods such as `spend_tokens()`, which returns `False` instead of going negative. `subscribe()` lets the currency HUD react to every change straight away, while autosave listens on a separate `subscribe_save()` hook that `batch()` holds back until a whole payout is done, so one payout is one save.
- **Immutable messages.** `GameEvent` and `MiniGameResult` are frozen dataclasses. A minigame reports its outcome as a `MiniGameResult`, and a story moment as a `GameEvent`. For example, `CatMazeScene` posts a Chapter 02 clue event. `LocalSession.dispatch()` delivers each event to every listener registered with `add_listener()`, which is how `QuestManager` hears it. No minigame calls the quest system directly.

**How a minigame plugs in.** A new game needs three things: a `MinigameScene` subclass, an entry in `scenes.MINIGAME_SCENES`, and a `get_reward()` or `get_result()` method. No change to the hub, the economy or the story is needed.

The project applies core object-oriented design through encapsulated player profiles, shared scene interfaces, room-scene inheritance, polymorphic scene updates, and composition of the game managers. See the [Developer Guide](docs/DEVELOPER_GUIDE.md) for the detailed architecture and extension guide.

## Project Structure

```text
AOOP_Final/
├── arcade_lobby/       Arcade hub, rooms, profiles, story, and hub tests
├── retro_racer/        Retro Racer
├── neon_cat_maze/      Neon Cat Maze
├── pixel_volleyball/   Cat Volleyball
├── cat_territory/      Cat Territory
├── cat_minesweeper/    Shared board implementation
├── galaxy_defender/    Starfall Assault
├── puzzle_maze/        Puzzle Maze
├── neon_brawl/         Neon Brawl
├── docs/               Developer guide and README media
├── run_tests.py        Headless test runner
└── requirements.txt    Runtime dependency list
```

## Testing

Run the headless test suites from the repository root:

**Ubuntu or WSL:**

```bash
.venv/bin/python run_tests.py
.venv/bin/python run_tests.py arcade_lobby
```

**Windows PowerShell:**

```powershell
.\.venv\Scripts\python.exe run_tests.py
.\.venv\Scripts\python.exe run_tests.py arcade_lobby
```

The first command runs all suites; the second runs the arcade hub suite. Tests use temporary profiles and do not open real save files. See [Main Quest Testing](arcade_lobby/MAIN_QUEST_TESTING.md) for story and progression checks.

## Team and Documentation

Developed by [YongYi-123](https://github.com/YongYi-123) and [nora950817](https://github.com/nora950817) for NYCU Advanced Object-Oriented Programming.

- [Developer Guide](docs/DEVELOPER_GUIDE.md): architecture, saves, the economy, and how to add a minigame.
- [Main Quest Testing](arcade_lobby/MAIN_QUEST_TESTING.md): story playtesting and progression checks; contains spoilers.
- [Human-Orchestrated AI-Assisted Development](docs/presentation/HUMAN_ORCHESTRATED_AI_DEVELOPMENT.md): how human-led planning, specification-driven tasks, cross-AI collaboration, and iterative validation shaped the project.
- README media can be rebuilt with `docs/tools/make_readme_media.py`. Its optional Pillow dependency is listed in `docs/tools/requirements-media.txt`.

<div align="center">

<img src="docs/assets/readme/miao_meow.gif" alt="Miao Meow" width="100">

**Thanks for visiting Neon Corner!**<br>
*There's always another game waiting for you.*

</div>
