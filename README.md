<div align="center">

<img src="docs/assets/readme/miao_meow.gif" alt="Miao Meow, the arcade's little black cat with a golden crown" width="120">

# NEON CORNER ARCADE
### The Lost Signal

**Play. Explore. Discover. Remember.**

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Pygame CE](https://img.shields.io/badge/Pygame--CE-2.5%2B-2EA44F)
![Pixel Art](https://img.shields.io/badge/Art-Pixel%20Art-ff4fa3)
![Single Player](https://img.shields.io/badge/Mode-Single%20Player-8a5cf6)
![NYCU AOOP Project](https://img.shields.io/badge/NYCU-AOOP%20Project-0a7ea4)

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
- [Architecture](#architecture)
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

## Architecture

The arcade hub in `arcade_lobby/` owns rooms, profiles, story progress, and the scene stack. Each full minigame is a separate package connected to the hub through a scene adapter. This keeps the hub's cabinet flow consistent while each game owns its own rules.

```mermaid
flowchart TB
    Main["main.py"] --> Game["Game loop"]
    Game --> SceneManager["SceneManager"]
    Game --> ProfileManager["ProfileManager"]
    ProfileManager --> Profiles["Player profiles and saves"]
    Game --> Hub["RoomHub"]
    Hub --> Rooms["HOME / ARCADE FLOOR / PRIZE PLAZA"]
    Hub --> Story["Story and quests"]
    SceneManager --> Adapters["Minigame scene adapters"]
    Adapters --> Games["Minigame packages"]
    Adapters --> Rewards["PlaySession and RewardService"]
    Rewards --> Profiles
```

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
