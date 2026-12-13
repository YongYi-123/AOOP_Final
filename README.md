# Neon Corner Arcade
### The Lost Signal

A single-player pixel-art arcade adventure built with Python and pygame-ce for the Advanced Object-Oriented Programming course at National Yang Ming Chiao Tung University (NYCU).

You wake up inside a mysterious arcade with no obvious way out. With Miao Meow as your guide, explore the arcade, play its cabinets, collect prizes, and uncover the story behind **The Lost Signal**.

## Contents

- [Quick Start](#quick-start)
- [How to Play](#how-to-play)
- [Minigames](#minigames)
- [Object-Oriented Design](#object-oriented-design)
- [Testing](#testing)
- [Team and Documentation](#team-and-documentation)

## Quick Start

Use **Python 3.10 or later**. The project was developed on Python 3.12 and uses **pygame-ce 2.5 or later**. Create a fresh virtual environment to avoid conflicts with the original `pygame` package.

Clone the repository and open its root directory:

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

You can also launch from the lobby directory:

```bash
cd arcade_lobby
python main.py
```

Optional visual style:

```bash
python arcade_lobby/main.py --style neon_lofi
# Other choices: lo-fi and neon
# python arcade_lobby/main.py --style lofi
# python arcade_lobby/main.py --style neon
```

## How to Play

1. Create a profile or continue an existing one from the title screen.
2. Explore **HOME**, meet Miao Meow, and open the **Quest Log** with `Q` to check your current objective.
3. Visit **Arcade Floor**. Spend Tokens to play cabinets and earn Tickets based on your performance.
4. Take your Tickets to **Prize Plaza** to exchange them for prizes. You can also visit the Capsule Corner, Neon Claw, and Lucky Corner there.
5. Follow the story prompts and look for environmental clues to unlock hidden challenges and memories.

HOME also has a wardrobe, decorations, a collection, and a daily board. The game automatically saves each profile's progress in `arcade_lobby/saves/`. If **SAVE FAILED** appears, press `F12` to retry.

| Key | Arcade action |
| --- | --- |
| `W A S D` or arrow keys | Move or navigate menus |
| `E` or `Enter` | Interact, confirm, or advance dialogue |
| `Q` | Open the Quest Log |
| `Tab` | Toggle the quest tracker |
| `I` | Open the bag in arcade rooms |
| `F2` | Show controls while inside a cabinet and pause play |
| `Esc` | Go back or close the current menu |
| `F11` or `Alt+Enter` | Toggle fullscreen |
| `F12` | Retry a failed save |

Each minigame also has its own controls shown on screen.

## Minigames

| Cabinet | Gameplay |
| --- | --- |
| **Retro Racer** | Race from a behind-the-car view across tracks or try endless mode. |
| **Neon Cat Maze** | Collect fish, dodge security robots, and use catnip to turn the tables. |
| **Cat Volleyball** | Jump, receive, and smash a yarn ball against a CPU opponent. |
| **Cat Territory** | Solve a logic puzzle by placing one cat per color, row, and column without any cats touching. |
| **Cat Minesweeper** | Clear the board by uncovering safe tiles and marking the mines. |
| **Starfall Assault** | Shoot down waves of descending invaders. |
| **Puzzle Maze** | Explore a dungeon and solve rooms with levers, keys, and bombs. |
| **Neon Brawl** | Pick a fighter, chain attacks, and battle through the lab. |

## Object-Oriented Design

The arcade hub manages scenes, profiles, and story progress. Each cabinet runs through a scene adapter that connects the minigame to the hub. A typical session goes from selecting a cabinet to playing its minigame, settling the reward, and returning to the arcade.

| OOP concept | Implementation |
| --- | --- |
| **Encapsulation** | `PlayerProfile` stores Tokens and Tickets in private fields and updates balances through methods such as `spend_tokens` and `add_tokens`. |
| **Abstraction** | `MinigameScene` gives the hub a common interface for cabinet scenes. `MINIGAME_SCENES` maps cabinet IDs to scene classes. |
| **Inheritance** | `HomeRoomScene`, `ArcadeFloorScene`, and `PrizePlazaScene` extend `BaseRoomScene`. |
| **Polymorphism** | `SceneManager` updates and draws the active room, menu, cutscene, or minigame through the same scene interface. |
| **Composition** | `Game` owns the scene, audio, and display managers. `RoomHub` owns the `StoryDirector`, which coordinates quest progress. |

`arcade_lobby/` contains the game entry point, scene adapters, profiles, and story. The main minigames have their own packages. See the [Developer Guide](docs/DEVELOPER_GUIDE.md) for the full structure.

## Testing

Run the headless test suites from the repository root, using the virtual environment created above.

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

The first command runs all suites. The second runs the arcade hub suite. The [Main Quest Testing guide](arcade_lobby/MAIN_QUEST_TESTING.md) documents additional story and progression checks.

## Team and Documentation

Developed by [YongYi-123](https://github.com/YongYi-123) and [nora950817](https://github.com/nora950817) for NYCU Advanced Object-Oriented Programming.

- [Developer Guide](docs/DEVELOPER_GUIDE.md) covers architecture, saves, the economy, and how to add a minigame.
- [Main Quest Testing](arcade_lobby/MAIN_QUEST_TESTING.md) covers developer playtesting and contains story spoilers.
