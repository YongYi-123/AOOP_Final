"""Build AOOP_Final_Presentation_V0.1.pptx / .pdf and PNG previews.

Run with an interpreter that has python-pptx, Pillow and PyMuPDF:
    python docs/presentation/slides/build_deck.py
Screenshots come from review_screenshots/ and docs/assets/readme/ (copied into slides/assets/); algorithm
figures are computed by calling the repository's real solver code (algo_data.py).
"""
import os
import re
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)                      # docs/presentation/slides
sys.path.insert(0, HERE)
import deck_engine as E                       # noqa: E402
import algo_data                              # noqa: E402
from deck_engine import Slide                 # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ASSETS = os.path.join(BASE, "assets")
PREVIEW = os.path.join(BASE, "preview")
MEDIA = os.path.join(BASE, "media")
os.makedirs(ASSETS, exist_ok=True)
os.makedirs(PREVIEW, exist_ok=True)

# palette (taken from the game's neon / lofi look)
BG, PANEL, PANEL2 = "#0B0A1E", "#15123A", "#1D1850"
CYAN, MAG, YEL, GRN = "#19F0FF", "#FF3DCB", "#FFD84A", "#5CFF9D"
TXT, DIM, WARN = "#EDEBFF", "#9C97C9", "#FF9A5C"
CODEBG = "#0E0C26"
KEY, STR, CMT, NUM = MAG, GRN, "#7C77A8", YEL
TOTAL_MAIN = 8


# ---------------------------------------------------------------------------------------------------------------
# assets
def make_assets():
    from PIL import Image as I
    R = os.path.join(ROOT, "review_screenshots")
    G = os.path.join(ROOT, "docs", "assets", "readme")
    shots = {"title": "single_player_tour/01_title.png", "home": "single_player_tour/03_home.png",
             "arcade": "single_player_tour/04_arcade_floor.png", "plaza": "single_player_tour/31_prize_plaza.png",
             "racer_menu": "single_player_tour/04_arcade_floor.png",
             "catmaze_title": "neon_cat_maze/1_title_screen.png", "catmaze": "neon_cat_maze/2_gameplay.png",
             "territory": "games/cat_territory_playing.png", "counter": "single_player_tour/32_plaza_prize_counter_0.png",
             "finale": "finale/16_title_card.png", "fuse": "golden_age/08_circuit_solved.png",
             "volley_menu": "games/cat_volleyball_playing.png"}
    for k, rel in shots.items():
        I.open(os.path.join(R, rel)).convert("RGB").save(os.path.join(ASSETS, k + ".png"))
    gifs = {"dungeon": ("game_dungeon.gif", 0.375), "brawl": ("game_brawl.gif", 0.375),
            "racer": ("game_racer.gif", 0.875), "maze": ("game_maze.gif", 0.375),
            "volley": ("game_volleyball.gif", 0.5), "starfall": ("game_starfall.gif", 0.5)}
    for k, (name, frac) in gifs.items():
        g = I.open(os.path.join(G, name))
        g.seek(int(g.n_frames * frac))
        g.convert("RGB").save(os.path.join(ASSETS, k + ".png"))
    # territory screenshot for the card (clean one from the readme set)
    I.open(os.path.join(G, "game_territory.png")).convert("RGB").save(os.path.join(ASSETS, "territory_clean.png"))
    # background: dark gradient + faint synthwave grid
    w, h = int(E.W_IN * E.PX), int(E.H_IN * E.PX)
    bg = I.new("RGB", (w, h), E.tup(BG))
    d = ImageDraw.Draw(bg)
    for y in range(h):
        k = y / h
        d.line([(0, y), (w, y)], fill=(int(11 + 14 * k), int(10 + 6 * k), int(30 + 26 * k)))
    horizon = int(h * 0.86)
    for i in range(-14, 15):
        d.line([(w / 2 + i * 40, horizon), (w / 2 + i * 190, h)], fill=(40, 22, 80), width=1)
    for j in range(1, 7):
        y = horizon + (h - horizon) * (j / 6) ** 2
        d.line([(0, y), (w, y)], fill=(40, 22, 80), width=1)
    d.rectangle([0, 0, w, 6], fill=E.tup(MAG))
    bg.save(os.path.join(ASSETS, "bg.png"))


POSTER_AT = {"trailer": 4.3, "scene_transition": 4.6, "reward_flow": 9.0, "minigame_integration": 11.0,
             "bfs_demo": 9.5, "cat_territory": 6.0, "puzzle_maze": 8.5, "story_finale": 25.5, "retro_racer": 11.0,
             "backup_demo": 33.0}


def poster(clip):
    """A poster frame (PNG) taken from the real clip with ffmpeg; also used for the PDF."""
    import subprocess
    import imageio_ffmpeg
    out = os.path.join(ASSETS, f"poster_{clip}.png")
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-v", "error", "-ss", str(POSTER_AT[clip]), "-i",
                    os.path.join(MEDIA, clip + ".mp4"), "-frames:v", "1", out], check=True)
    return out


def vid(s, clip, x, y, w, h=None, border=CYAN):
    """Embed media/<clip>.mp4 (4:3 game footage); height follows the 4:3 ratio unless given."""
    h = h or w * 0.75
    s.video(os.path.join(MEDIA, clip + ".mp4"), x, y, w, h, poster(clip), border=border)


def asset(n):
    return os.path.join(ASSETS, n + ".png")


# ---------------------------------------------------------------------------------------------------------------
# helpers
KEYWORDS = {"def", "class", "if", "return", "with", "for", "in", "not", "None", "True", "False", "self", "from",
            "import", "and", "or", "while", "yield", "raise", "else", "try", "except", "finally", "lambda"}


def hl(line):
    """Cheap Python highlighter -> list of runs."""
    runs = []
    for m in re.finditer(r'(#.*$)|("[^"]*"|\'[^\']*\')|([A-Za-z_][A-Za-z_0-9]*)|(\d+)|(\s+|.)', line):
        t = m.group(0)
        if m.group(1):
            runs.append((t, {"color": CMT}))
        elif m.group(2):
            runs.append((t, {"color": STR}))
        elif m.group(3) and t in KEYWORDS:
            runs.append((t, {"color": KEY}))
        elif m.group(4):
            runs.append((t, {"color": NUM}))
        else:
            runs.append((t, {"color": TXT}))
    return runs


def code(s, x, y, w, lines, size=14, title=None, h=None):
    ln = [hl(l) for l in lines]
    th = 0.3 if title else 0
    h = h or (len(lines) * size * 1.3 / 72 + 0.22 + th)
    s.rect(x, y, w, h, fill=CODEBG, line="#3A3470", lw=1.2, radius=0.08)
    if title:
        s.text(x + 0.18, y + 0.08, w - 0.3, 0.26, title, size=12, color=DIM, font="mono", wrap=False, lh=1.2)
    s.text(x + 0.18, y + 0.14 + th, w - 0.3, h - 0.2 - th, ln, size=size, font="mono", wrap=False, lh=1.3)
    return h


def header(s, n, kicker, title, backup=False):
    tag = "BACKUP" if backup else f"{n:02d} / {TOTAL_MAIN:02d}"
    s.text(0.6, 0.32, 9.5, 0.3, f"{tag}  ·  {kicker}", size=14, color=CYAN if not backup else YEL, bold=True,
           font="mono", wrap=False, lh=1.2)
    s.text(0.6, 0.66, 12.1, 0.62, title, size=30, color=TXT, bold=True, lh=1.15)
    s.rect(0.6, 1.3, 1.2, 0.05, fill=MAG)
    s.text(0.6, 7.08, 8, 0.25, "NEON CORNER ARCADE  ·  AOOP Final  ·  V0.1 DRAFT", size=11, color=DIM, font="mono",
           wrap=False, lh=1.2)


def panel(s, x, y, w, h, line=CYAN, fill=PANEL, lw=1.6):
    s.rect(x, y, w, h, fill=fill, line=line, lw=lw, radius=0.09)


def box(s, x, y, w, h, title, sub=None, color=CYAN, tsize=16, ssize=13, fill=PANEL):
    panel(s, x, y, w, h, line=color, fill=fill)
    if sub:
        s.text(x + 0.08, y + 0.08, w - 0.16, 0.34, title, size=tsize, bold=True, color=color, align="c", font="mono",
               wrap=False, lh=1.15)
        s.text(x + 0.1, y + 0.44, w - 0.2, h - 0.5, sub, size=ssize, color=TXT, align="c", lh=1.2)
    else:
        s.text(x + 0.08, y, w - 0.16, h, title, size=tsize, bold=True, color=color, align="c", anchor="m",
               font="mono", lh=1.15)


def pill(s, x, y, w, text, color, size=14):
    s.rect(x, y, w, 0.34, fill=PANEL2, line=color, lw=1.4, radius=0.17)
    s.text(x, y, w, 0.34, text, size=size, color=color, bold=True, align="c", anchor="m", wrap=False, lh=1.1)


def note(purpose, secs, who, script, bridge, src):
    return (f"【目的】{purpose}\n【時間】{secs}\n【負責】{who}\n\n【講稿】\n{script}\n\n"
            f"【銜接】{bridge}\n【原始碼（Q&A 備查）】\n{src}")


SLIDES = []


def new(title, notes="", backup=False):
    s = Slide(title, notes, backup)
    SLIDES.append(s)
    return s


# ===============================================================================================================
def slide_title():
    s = new("Title", note(
        "開場：讓老師知道作品名稱與主題。", "0:10", "A（或 B，待定）",
        "大家好，我們是（組員姓名）。這是 Neon Corner Arcade：用物件導向蓋一座會長大的街機。接下來 8 分鐘，我們會用實際遊戲畫面說明它怎麼被設計出來。",
        "下一頁先看這座街機有多大。", "arcade_lobby/game.py（主程式），main.py（入口）"))
    s.image(asset("title"), 7.35, 1.2, 5.4, 4.05, border=CYAN, lw=2.5)
    s.text(0.6, 0.5, 6, 0.3, "AOOP FINAL PROJECT  ·  V0.1 DRAFT", size=14, color=CYAN, bold=True, font="mono",
           wrap=False)
    s.text(0.6, 1.5, 6.6, 1.9, ["NEON", "CORNER ARCADE"], size=48, color=MAG, bold=True, font="mono", lh=1.1)
    s.rect(0.6, 3.5, 1.6, 0.06, fill=CYAN)
    s.text(0.6, 3.75, 6.5, 1.2, ["用物件導向蓋一座", "會長大的街機"], size=30, color=TXT, bold=True, lh=1.25)
    s.text(0.6, 5.2, 6.4, 0.8, ["組員 A：[姓名待填]", "組員 B：[姓名待填]"], size=20, color=TXT, lh=1.4)
    s.text(0.6, 6.2, 6.4, 0.6, "Python · pygame-ce · 兩人團隊 · 單人街機大廳", size=16, color=DIM, lh=1.3)
    s.text(7.35, 5.4, 5.4, 0.3, "（封面為遊戲實際標題畫面）", size=12, color=DIM, wrap=False, lh=1.2)
    s.text(0.6, 7.08, 8, 0.25, "NEON CORNER ARCADE  ·  AOOP Final  ·  V0.1 DRAFT", size=11, color=DIM, font="mono",
           wrap=False, lh=1.2)


def slide_overview():
    s = new("Project Overview", note(
        "讓老師一眼看懂：這是一個完整的遊戲世界，不是一堆獨立小遊戲。先播 18 秒預告片，再用一句話點出共用平台。", "0:35", "A",
        "（手動播放預告片，約 18 秒，無聲；邊播邊講。）這是一個三個房間相連的街機大廳。玩家用 Token 玩七款自製小遊戲、賺 Ticket、"
        "到 Prize Plaza 換獎品，每天有任務，也藏著一條三章主線、三個密室和一個終章。重點是：預告片裡的所有畫面，"
        "全部跑在同一個平台上，共用場景、玩家資料、經濟與存檔。",
        "那它是怎麼組起來的？下一頁看架構。",
        "media/trailer.mp4（由 scripts/make_trailer.py 以真實遊戲錄影剪成，無特效）；arcade_lobby/room_scene.py（RoomHub, BaseRoomScene）、"
        "scenes.py:121（MINIGAME_SCENES，七款遊戲）、quests.py（QUESTS/CHAPTERS）、finale_scene.py（終章）"))
    header(s, 2, "PROJECT OVERVIEW", "一座完整的街機世界，不是一堆小遊戲")
    vid(s, "trailer", 0.6, 1.6, 5.6, border=MAG)
    s.text(0.6, 5.88, 5.6, 0.3, "▶ 18 秒預告片（真實遊戲錄影，點擊播放）", size=13, color=DIM, wrap=False, lh=1.1)
    s.text(6.6, 1.55, 6.1, 0.3, "7 款自製小遊戲（各為獨立 package）", size=16, color=TXT, bold=True, wrap=False, lh=1.2)
    games = [("racer", "Retro Racer"), ("maze", "Neon Cat Maze"), ("volley", "Cat Volleyball"),
             ("territory_clean", "Cat Territory"), ("starfall", "Starfall Assault"), ("dungeon", "Puzzle Maze"),
             ("brawl", "Neon Brawl")]
    for i, (k, name) in enumerate(games):
        gx, gy = 6.6 + (i % 4) * 1.55, 1.95 + (i // 4) * 1.55
        s.image(asset(k), gx, gy, 1.45, 1.09, border=MAG, lw=1.4)
        s.text(gx - 0.05, gy + 1.12, 1.55, 0.26, name, size=11, color=TXT, align="c", wrap=False, lh=1.1)
    items = [("經濟", "Token → 玩遊戲 → Ticket → 換獎品", YEL), ("任務", "每日任務 + 三章主線", GRN),
             ("密室", "3 個 Trial 關卡", MAG), ("終章", "THE LOST SIGNAL", CYAN)]
    for i, (t, d_, c) in enumerate(items):
        px, py = 6.6 + (i % 2) * 3.1, 5.15 + (i // 2) * 0.62
        panel(s, px, py, 3.0, 0.52, line=c, fill=PANEL)
        s.text(px + 0.1, py, 2.85, 0.52, [[(t + "  ", {"color": c, "bold": True}), (d_, {})]], size=12, anchor="m",
               lh=1.1)
    s.rect(0.6, 6.45, 12.1, 0.5, fill=PANEL2, line=MAG, lw=1.4, radius=0.08)
    s.text(0.6, 6.45, 12.1, 0.5, "它們共用同一套 Scene、玩家資料、經濟、存檔與任務系統", size=18, color=TXT, bold=True,
           align="c", anchor="m", lh=1.1)


def slide_arch():
    s = new("System Architecture", note(
        "展示整體架構，並點出繼承、多型、抽象、組合各自出現在哪裡。", "0:40", "A",
        "Game 擁有一個 SceneManager，它只管理一疊 BaseScene。房間、小遊戲、過場和選單都是 BaseScene 的子類別，"
        "所以 SceneManager 每一幀只對最上面那個物件呼叫 update、draw、handle_event，完全不知道它是房間還是賽車──這是多型。"
        "三個房間由 RoomHub 持有；每個小遊戲是 MinigameScene 的子類別，它『擁有』真正的遊戲 package，這是組合，不是繼承。"
        "誠實說明：我們用基底類別與覆寫表達抽象，沒有用 abc 模組。",
        "接著看小遊戲到底怎麼被接進這個架構。",
        "arcade_lobby/scene_base.py:11 BaseScene、:42 SceneManager、:125 update；minigame.py:36 MinigameScene；"
        "room_scene.py:107 BaseRoomScene、:824 RoomHub；game.py:61 self.scenes = SceneManager()；"
        "neon_brawl_scene.py（adapter 擁有 BrawlGame）"))
    header(s, 3, "SYSTEM ARCHITECTURE", "SceneManager 不需要知道畫面是什麼")
    # diagram
    box(s, 0.6, 1.6, 1.9, 0.8, "Game", None, CYAN)
    box(s, 3.3, 1.6, 2.5, 0.8, "SceneManager", "scene stack", CYAN)
    s.line(1.0 + 1.5, 2.0, 3.3, 2.0, CYAN, 2, head="diamond", tail="open")
    s.text(2.55, 1.62, 0.75, 0.3, "has-a", size=12, color=DIM, wrap=False, lh=1.1)
    box(s, 3.3, 3.05, 2.5, 0.95, "BaseScene", "update · draw · handle_event", MAG, fill=PANEL2)
    s.line(4.55, 2.4, 4.55, 3.05, CYAN, 2, head="diamond", tail="open")
    s.text(4.68, 2.55, 1.2, 0.3, "stack of", size=12, color=DIM, wrap=False, lh=1.1)
    box(s, 0.6, 3.05, 2.2, 0.95, "RoomHub", "3 rooms · Story", CYAN)
    box(s, 0.6, 4.75, 2.3, 0.9, "BaseRoomScene", "HOME · ARCADE · PLAZA", GRN, ssize=12)
    box(s, 3.3, 4.75, 2.5, 0.9, "MinigameScene", "7 adapters", GRN, ssize=13)
    box(s, 6.2, 4.75, 2.4, 0.9, "CineScene", "MenuScene …", GRN, ssize=13)
    for x1 in ((2.5, 3.6), (4.55, 4.55), (7.4, 5.35)):
        s.line(x1[0], 4.75, x1[1], 4.0, MAG, 2, tail="tri")
    s.line(1.2, 4.0, 1.2, 4.75, CYAN, 2, head="diamond", tail="open")
    s.text(1.32, 4.2, 1.2, 0.3, "has-a ×3", size=12, color=DIM, wrap=False, lh=1.1)
    box(s, 3.3, 6.1, 2.5, 0.72, "puzzle_maze / …", "遊戲 package", WARN, ssize=12)
    s.line(4.55, 5.65, 4.55, 6.1, WARN, 2, head="diamond", tail="open")
    s.text(4.68, 5.72, 1.0, 0.3, "owns", size=12, color=DIM, wrap=False, lh=1.1)
    box(s, 6.2, 6.1, 2.4, 0.72, "PlayerProfile", None, YEL)
    s.line(5.8, 5.4, 6.55, 6.1, YEL, 2, dash=True, tail="open")
    s.text(6.35, 5.72, 2.2, 0.3, "participants", size=12, color=DIM, wrap=False, lh=1.1)
    # legend
    s.text(0.6, 6.15, 2.6, 0.9, [[("▲ ", {"color": MAG}), "extends（繼承）"], [("◆ ", {"color": CYAN}), "has-a（組合）"],
                                   [("→ ", {"color": YEL}), "uses（關聯 / 依賴）"]], size=12, color=DIM, lh=1.25)
    # concept cards
    cards = [("INHERITANCE + POLYMORPHISM", MAG, "約 50 個 Scene 子類別；Manager 每幀只對最上層呼叫 update / draw"),
             ("ABSTRACTION", CYAN, "MinigameScene 契約（基底類別，未使用 abc）"),
             ("COMPOSITION", GRN, "RoomHub 持有房間；adapter 擁有遊戲，而非繼承它")]
    y = 1.55
    for t, c, d_ in cards:
        panel(s, 9.0, y, 3.75, 1.02, line=c)
        s.text(9.15, y + 0.07, 3.5, 0.28, t, size=12, color=c, bold=True, font="mono", wrap=False, lh=1.1)
        s.text(9.15, y + 0.38, 3.5, 0.62, d_, size=13, lh=1.2)
        y += 1.1
    vid(s, "scene_transition", 9.45, 4.9, 2.6, border=MAG)
    s.text(9.0, 6.88, 3.75, 0.22, "▶ 場景切換（真實錄影）→ 多型", size=11, color=DIM, wrap=False, lh=1.1)


def slide_minigame():
    s = new("Extensible Minigame Architecture", note(
        "展示『平台』與擴充性：不同 package 的遊戲怎麼用同一份契約接進來。這是全場論點的核心。", "0:40", "B",
        "每款遊戲原本是獨立 package，有自己的主迴圈和選單。我們不改它們，而是為每一款寫一個 adapter，繼承 MinigameScene，"
        "裡面『擁有』那個遊戲物件。大廳只需要兩個方法：遊戲結束時問 get_result 或 get_reward。"
        "註冊在 MINIGAME_SCENES 這個字典，create_minigame_scene 用機台的 game_id 查表建立對應的 scene。"
        "所以新增第八款遊戲：寫一個 adapter、字典加一行、機台資料加一筆，房間、經濟、存檔不用改。"
        "NeonBrawlScene 整個檔案不到 40 行。",
        "遊戲接進來之後，一枚代幣會經過哪些物件？下一頁。",
        "arcade_lobby/scenes.py:121 MINIGAME_SCENES、:138 create_minigame_scene；minigame.py:36 MinigameScene；"
        "neon_brawl_scene.py（整個 adapter）；retro_racer_scene.py:29 load_retro_racer（sys.modules 技巧，限制之一）；media/minigame_integration.mp4。"
        "誠實：機台版面是否容得下第八台未驗證。"))
    header(s, 4, "MINIGAME INTEGRATION", "換一款遊戲，不用改平台")
    box(s, 0.6, 1.65, 3.8, 1.1, "MinigameScene", "get_reward() · get_result()\nfailed", MAG, fill=PANEL2)
    box(s, 0.6, 3.4, 1.8, 0.6, "NeonBrawlScene", None, GRN, tsize=12)
    box(s, 2.6, 3.4, 1.8, 0.6, "RetroRacerScene", None, GRN, tsize=12)
    s.line(1.5, 3.4, 1.9, 2.75, MAG, 2, tail="tri")
    s.line(3.5, 3.4, 3.1, 2.75, MAG, 2, tail="tri")
    s.text(2.6, 4.05, 1.8, 0.3, "…共 7 個 adapter", size=12, color=DIM, wrap=False, lh=1.1)
    box(s, 0.6, 4.6, 1.8, 0.75, "BrawlGame", "獨立 package", WARN, tsize=13, ssize=12)
    s.line(1.5, 4.0, 1.5, 4.6, WARN, 2, head="diamond", tail="open")
    s.text(1.62, 4.2, 0.6, 0.3, "owns", size=12, color=DIM, wrap=False, lh=1.1)
    s.text(2.6, 4.6, 1.85, 0.8, "adapter 擁有遊戲（組合），不是繼承它", size=12, color=DIM, lh=1.2)
    box(s, 0.6, 5.75, 3.8, 1.05, "MINIGAME_SCENES", "game_id → scene class（registry）", CYAN, ssize=13)
    code(s, 4.7, 1.65, 4.75, [
        "MINIGAME_SCENES = {",
        '    "neon_brawl":  NeonBrawlScene,',
        '    "retro_racer": RetroRacerScene,',
        "    # ... 7 entries in total",
        "}",
        "scene_cls = MINIGAME_SCENES.get(",
        "    machine.game_id, MinigamePlaceholderScene)",
    ], size=12, title="scenes.py（節錄，已縮短）")
    panel(s, 4.7, 4.0, 4.75, 2.85, line=YEL)
    s.text(4.9, 4.08, 4.4, 0.6, ["新增第 8 款遊戲", "→ 房間、經濟、存檔都不用改"], size=15, color=YEL, bold=True, lh=1.25)
    s.text(4.9, 4.95, 4.4, 1.8, [[("1  ", {"color": YEL}), "寫一個 adapter（繼承 MinigameScene）"],
                                 [("2  ", {"color": YEL}), "MINIGAME_SCENES 加一行"],
                                 [("3  ", {"color": YEL}), "機台資料加一筆"]], size=16, lh=1.35)
    vid(s, "minigame_integration", 9.7, 1.65, 3.05, border=MAG)
    s.text(9.7, 4.1, 3.05, 1.4, ["▶ 三台不同的機台，同一條進入流程：走近 → E → PLAY? → 進入遊戲（真實錄影）。",
                                 "對照左圖：同一份 MinigameScene 契約。"], size=12, color=DIM, lh=1.25, after=6)


def slide_token():
    s = new("One Token, Multiple Collaborating Objects", note(
        "用一枚代幣的生命週期，一次說清楚封裝、物件協作、Observer 與只結算一次。", "0:50", "A",
        "按下 E 投幣：房間呼叫機台的 start_play，機台請 PlayerProfile 扣款。錢包是私有欄位，只能透過 spend_tokens 這種會檢查的方法改變，買不起就回傳 False、什麼都不改。"
        "付得起才建立 PlaySession，並進入小遊戲。遊戲結束後，房間問 get_result，交給 PlaySession 結算。"
        "PlaySession 有一個 _settled 旗標，第二次呼叫直接回傳 None——所以遊戲被關兩次、或崩潰重試，錢也不會算兩次。"
        "它在一個 batch 裡呼叫 RewardService 發獎，PlayerProfile 每次變動都會通知訂閱者：HUD 更新、存檔、任務前進，這些模組彼此不認識。"
        "注意：只結算一次的保護，現場 Demo 看不到，這頁就是證據，測試在 test_rewards.py。",
        "接下來看我們課堂上學的演算法，用在哪些遊戲。",
        "machine.py:270 start_play；player_profile.py:538 spend_tokens、:571 add_tickets、:814 subscribe、:828 batch、:845 _notify；"
        "rewards.py:31 PlaySession、:108 RewardService；room_scene.py:327 _end_play；test_rewards.py:211 test_play_session_settle_saves_once"))
    header(s, 5, "ENCAPSULATION · OBSERVER", "一枚代幣，六個物件協作，只結算一次")
    cols = [("RoomHub", 0.6), ("ArcadeMachine", 2.38), ("PlayerProfile", 4.16), ("PlaySession", 5.94),
            ("MinigameScene", 7.72), ("RewardService", 9.5), ("Observers", 11.28)]
    cx = {}
    for nm, x in cols:
        w = 1.62
        c = YEL if nm == "PlayerProfile" else (CYAN if nm != "Observers" else GRN)
        panel(s, x, 1.55, w, 0.5, line=c)
        s.text(x, 1.55, w, 0.5, nm, size=13, bold=True, color=c, align="c", anchor="m", font="mono", wrap=False,
               lh=1.1)
        s.line(x + w / 2, 2.05, x + w / 2, 4.7, "#3A3470", 1.2, dash=True)
        cx[nm] = x + w / 2
    s.text(11.2, 2.07, 1.7, 0.3, "HUD·Save·Quest", size=11, color=DIM, align="c", wrap=False, lh=1.1)
    msgs = [("RoomHub", "ArcadeMachine", "start_play()", False),
            ("ArcadeMachine", "PlayerProfile", "spend_tokens(cost)", False),
            ("ArcadeMachine", "PlaySession", "PlaySession(...)", False),
            ("RoomHub", "MinigameScene", "play → get_result()", False),
            ("RoomHub", "PlaySession", "settle_result(r)", False),
            ("PlaySession", "RewardService", "grant(profile, bundle)", False),
            ("RewardService", "PlayerProfile", "add_tickets(n)", False),
            ("PlayerProfile", "Observers", "_notify(change)", False)]
    y = 2.35
    for a, b, lab, _ in msgs:
        x1, x2 = cx[a], cx[b]
        s.line(x1, y + 0.18, x2, y + 0.18, TXT if lab != "settle_result(r)" else MAG, 2, tail="tri")
        lx = min(x1, x2)
        s.text(lx + 0.05, y - 0.08, abs(x2 - x1) + 1.3, 0.26, lab, size=12, color=YEL if "settle" in lab else TXT,
               font="mono", wrap=False, lh=1.1, bold="settle" in lab)
        y += 0.29
    code(s, 0.6, 4.8, 6.35, [
        "def settle_result(self, player_result):",
        "    if self._settled:",
        "        return None",
        "    self._settled = True",
        "    with self.profile.batch():",
        "        RewardService.grant(",
        "            self.profile, player_result.reward)",
        "    return player_result",
    ], size=12, title="arcade_lobby/rewards.py（節錄）")
    vid(s, "reward_flow", 7.15, 4.8, 2.7, border=GRN)
    s.text(7.15, 6.85, 2.7, 0.22, "▶ 投幣→結算（真實錄影）", size=11, color=DIM, wrap=False, lh=1.1)
    panel(s, 10.05, 4.8, 2.7, 2.0, line=YEL)
    s.text(10.18, 4.88, 2.5, 1.9, [
        [("封裝  ", {"color": YEL, "bold": True}), "錢包只能經檢查過的方法改"],
        [("Observer  ", {"color": GRN, "bold": True}), "HUD、存檔、任務自動更新"],
        [("只結算一次  ", {"color": MAG, "bold": True}), "現場看不到，用測試證明"]],
        size=12, lh=1.25, after=4)


def slide_algos():
    s = new("Algorithms in Action", note(
        "展示課堂學過的資料結構與演算法，在真實遊戲裡的用法。", "0:35", "B",
        "三個例子。Neon Cat Maze 裡機器人追貓：用 BFS 從目標出發算出整張地圖的距離場，之後每個機器人只要往距離小的格子走，結果還會快取。"
        "Cat Territory 每列放一隻貓：用回溯法逐列嘗試，遇到欄、顏色區域或相鄰衝突就退回；找到第二個解就停，用來驗證謎題只有唯一解。"
        "Puzzle Maze 的推箱子房間：把『玩家可到達區域加箱子位置』當成狀態，在狀態空間做 BFS，並剪掉箱子被推進死角的狀態，用來驗證房間有解。"
        "另外 repo 還有 Dijkstra（Miao 路徑）和二分搜尋（賽車賽道），但我們不在這裡展開。",
        "說完設計與演算法，直接看實際遊戲怎麼運作。",
        "neon_cat_maze/pathing.py:7 distance_field（deque）；cat_territory/solver.py:6 TerritorySolver.solutions（回溯、limit=2）；"
        "puzzle_maze/solver.py:5 solve_boxes（deque、region 洪水填充 DFS、死角剪枝）；miao_meow.py:252 find_path（heapq）；"
        "retro_racer/tracks.py:9 bisect_right"))
    header(s, 6, "ALGORITHMS IN ACTION", "把課堂演算法用在真實遊戲裡")
    xs = [0.6, 4.7, 8.8]
    W = 3.95
    heads = [("Neon Cat Maze", "BFS distance field", CYAN), ("Cat Territory", "Backtracking + 唯一解", MAG),
             ("Puzzle Maze", "State-space BFS", YEL)]
    shots = ["maze", "territory_clean", "dungeon"]
    caps = [["從目標做一次 BFS，得到每格的步數；", "機器人只要走向步數更小的格子。", "（以 (maze, target) 快取）"],
            ["逐列放貓；欄、區域、相鄰衝突就回溯。", "找到第 2 個解即停止：用來驗證", "謎題恰有一個解。"],
            ["狀態 = (玩家可達區域, 箱子位置)。", "BFS 搜尋推動序列，並剪掉", "箱子被推進死角的狀態。"]]
    refs = ["neon_cat_maze/pathing.py", "cat_territory/solver.py", "puzzle_maze/solver.py"]
    clips = ["bfs_demo", "cat_territory", "puzzle_maze"]
    for i, x in enumerate(xs):
        t, sub, c = heads[i]
        panel(s, x, 1.55, W, 5.4, line=c)
        vid(s, clips[i], x + 0.15, 1.7, 1.9, border=c)
        s.text(x + 2.2, 1.68, W - 2.35, 0.7, t, size=16, bold=True, color=c, lh=1.15)
        s.text(x + 2.2, 2.45, W - 2.35, 0.7, sub, size=12, color=TXT, lh=1.2)
        s.text(x + 2.2, 3.0, W - 2.35, 0.3, "▶ 真實錄影", size=11, color=DIM, wrap=False, lh=1.1)
        s.text(x + 0.15, 5.4, W - 0.3, 1.1, caps[i], size=14, lh=1.25)
        s.text(x + 0.15, 6.62, W - 0.3, 0.26, refs[i], size=11, color=DIM, font="mono", wrap=False, lh=1.1)
    # --- BFS figure (numbers come from the real distance_field)
    rows, target, field = algo_data.bfs_field()
    cell, ox, oy = 0.3, 0.6 + 0.15, 3.72
    mx = max(field.values())
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            px, py = ox + x * cell, oy + y * cell
            if ch == "#":
                s.rect(px, py, cell, cell, fill="#2A2560")
            else:
                d_ = field[(x, y)]
                k = d_ / mx
                col = "#%02X%02X%02X" % (int(25 + 220 * k), int(240 - 180 * k), int(255 - 50 * k))
                s.rect(px, py, cell, cell, fill=col if (x, y) != target else YEL)
                s.text(px, py, cell, cell, str(d_), size=12, color="#0B0A1E", bold=True, align="c", anchor="m",
                       font="mono", wrap=False, lh=1.0)
    s.text(ox + 7 * cell + 0.15, oy, 1.6, 1.5, ["黃 = 目標", "數字 =", "到目標的步數"], size=12, color=DIM, lh=1.2)
    # --- Territory figure (puzzle + solution found by the real TerritorySolver)
    regions, sol = algo_data.territory()
    palette = ["#3B6DFF", "#2BB673", "#C94BD1", "#E0A82E", "#E0553D"]
    n, cell = 5, 0.3
    ox, oy = 4.7 + 0.15, 3.72
    for r in range(n):
        for c in range(n):
            s.rect(ox + c * cell, oy + r * cell, cell, cell, fill=palette[regions[r][c]], line="#0B0A1E", lw=0.6)
    for r, c in enumerate(sol):
        s.text(ox + c * cell, oy + r * cell, cell, cell, "C", size=12, bold=True, color="#0B0A1E",
               align="c", anchor="m", font="mono", wrap=False, lh=1.0)
    s.text(ox + n * cell + 0.15, oy, 2.1, 1.55,
           ["C = 貓（每列、每欄、", "每區域各一隻）", [("solutions(limit=2)", {"color": MAG})],
            [("→ 只有 1 個解", {"color": GRN})]], size=12, color=DIM, lh=1.2)
    # --- Sokoban figure (push count from the real solve_boxes)
    tiles, room, path = algo_data.sokoban()
    cell = 0.25
    ox, oy = 8.8 + 0.15, 3.72
    for y, row in enumerate(tiles):
        for x, ch in enumerate(row):
            fill = "#2A2560" if ch == "#" else "#1D1850"
            s.rect(ox + x * cell, oy + y * cell, cell, cell, fill=fill, line="#0B0A1E", lw=0.6)
    s.rect(ox + 6 * cell + 0.03, oy + 1 * cell + 0.03, cell - 0.06, cell - 0.06, fill=None, line=CYAN, lw=2.5)
    s.rect(ox + 3 * cell + 0.04, oy + 2 * cell + 0.04, cell - 0.08, cell - 0.08, fill=YEL)
    s.line(ox + 3.5 * cell, oy + 2.5 * cell, ox + 6.4 * cell, oy + 2.5 * cell, MAG, 2, tail="tri")
    s.text(ox + 8 * cell + 0.12, oy, 1.7, 1.5, ["黃 = 箱子", "青框 = 壓板", f"BFS 找到 {len(path)} 次推動"], size=12,
           color=DIM, lh=1.2)
    s.text(0.75, 5.18, 11.7, 0.2, "", size=10)


def slide_demo():
    s = new("Live Demo", note(
        "Demo 過渡頁：讓觀眾知道接下來會看到什麼、每一步對應哪個物件導向概念。", "0:05 + Demo 2:50", "A 操作 / B 旁白",
        "接下來用賽車看這些物件怎麼合作。我們從大廳走到 Arcade Floor，投幣玩賽車、離開，任務自動前進，"
        "再看 Cat Maze 的標題畫面，最後到 Prize Plaza 買一張免費遊玩券。Puzzle Maze 與終章無法現場完整展示，用下面的畫面補充。"
        "（切換到事先開好的遊戲視窗，存檔 DEMO-LIVE，停在 HOME。）",
        "Demo 結束後 Alt+Tab 回到簡報，最後一頁收尾。",
        "docs/presentation/DEMO_SCRIPT.md（逐步操作、驗證表、備案）；docs/presentation/prepare_demo_save.py（建立 DEMO-LIVE 存檔）。"
        "注意：Retro Racer 要 ESC → Q 離開；中途離開 0 張 Ticket；Cat Maze 標題畫面 ESC 直接離開。"))
    header(s, 7, "LIVE DEMO", "Demo：看這些物件怎麼合作（約 2:50）")
    steps = [("D1", "0:25", "大廳走到 Arcade Floor", "房間切換 · Scene 多型", CYAN),
             ("D2", "0:20", "走到 Retro Racer 投幣", "Token 50→49 · 封裝", YEL),
             ("D3", "0:50", "載入、開 20–25 秒，ESC → Q 離開", "Adapter（組合）", MAG),
             ("D4", "0:15", "任務 Tracker 變 1/3", "Observer", GRN),
             ("D5", "0:25", "Cat Maze 標題畫面，ESC 離開 → 2/3", "第二款遊戲 · 同一契約", MAG),
             ("D6", "0:35", "Prize Plaza 買 Free Play Coupon", "Tickets 60→48；買不起不變", YEL)]
    y = 1.6
    for sid, t, what, oop, c in steps:
        panel(s, 0.6, y, 8.1, 0.62, line=c)
        s.text(0.72, y, 0.55, 0.62, sid, size=16, bold=True, color=c, anchor="m", font="mono", wrap=False, lh=1.1)
        s.text(1.3, y, 0.7, 0.62, t, size=13, color=DIM, anchor="m", font="mono", wrap=False, lh=1.1)
        s.text(2.1, y, 3.9, 0.62, what, size=14, anchor="m", lh=1.15)
        s.text(6.0, y, 2.6, 0.62, oop, size=13, color=c, bold=True, anchor="m", lh=1.15)
        y += 0.72
    s.text(0.6, 5.98, 8.1, 0.55, "現場不會看到：Ticket 增加（中途離開為 0 張）、「只結算一次」的保護 → 見第 5 頁與測試。",
           size=13, color=WARN, lh=1.25)
    s.text(9.05, 1.55, 3.7, 0.3, "補充素材（真實錄影，點擊播放）", size=15, color=CYAN, bold=True, wrap=False, lh=1.1)
    for i, (k, lab) in enumerate((("puzzle_maze", "Puzzle Maze 機關房與戰鬥"), ("story_finale", "NPC · Trial 01 · 終章入口（無劇透）"),
                                  ("backup_demo", "完整備用 Demo（現場失敗才播）"))):
        yy = 1.95 + i * 1.62
        vid(s, k, 9.05, yy, 2.0, border=MAG)
        s.text(11.15, yy + 0.3, 1.6, 1.0, lab, size=12, lh=1.2)


def slide_wrap():
    s = new("Testing, Contributions & Conclusion", note(
        "收尾：測試成果、分工（待確認）、學習成果與 AI 揭露，並留下三個記憶點。", "0:45", "A + B",
        "測試方面，run_tests 跑 346 個測試全過，另外終章有 22 項 bot 驗證，不過這些主要是回歸與煙霧測試，不代表沒有任何問題。"
        "分工：A 主要負責大廳、經濟、故事與部分遊戲，B 主要負責 Puzzle Maze、Neon Brawl 和 Cat Territory 等（待我們確認）。"
        "我們使用 AI 輔助開發（說明待組員確認後填寫）。最後記住三件事：這是一個可擴充的平台、我們用物件導向解決整合問題、課堂的演算法用在真實遊戲。"
        "也承認缺點：PlayerProfile 太大，Retro Racer 用 sys.modules 技巧整合。謝謝，歡迎提問。",
        "Q&A：準備 adapter 為何用組合、PlaySession 為何只結算一次、各自做了什麼。",
        "run_tests.py（-j 4：arcade_lobby 232 + packages 114 = 346）；verify_finale.py（22/22）；"
        "docs/presentation/TEAM_CONTRIBUTIONS.md、PRESENTATION_QA.md"))
    header(s, 8, "TESTING · CONTRIBUTIONS · CONCLUSION", "三件事，請你們記住")
    # three takeaways top
    tk = [("1", "完整、可擴充的 Arcade 平台", "不只是一堆獨立小遊戲", CYAN),
          ("2", "用 AOOP 設計解決整合問題", "場景、遊戲、玩家資料、經濟與任務", MAG),
          ("3", "課堂演算法用在真實遊戲", "BFS · 回溯 · 狀態空間搜尋", YEL)]
    for i, (n, t, d_, c) in enumerate(tk):
        x = 0.6 + i * 4.1
        panel(s, x, 1.55, 3.95, 1.25, line=c)
        s.text(x + 0.15, 1.6, 0.6, 1.15, n, size=40, bold=True, color=c, anchor="m", font="mono", wrap=False,
               lh=1.0)
        s.text(x + 0.8, 1.68, 3.05, 1.1, [[(t, {"bold": True})], [(d_, {"color": DIM})]], size=15, lh=1.25, after=3)
    # columns
    panel(s, 0.6, 3.05, 3.95, 3.4, line=GRN)
    s.text(0.78, 3.12, 3.6, 0.3, "TESTING", size=14, bold=True, color=GRN, font="mono", wrap=False, lh=1.1)
    s.text(0.78, 3.5, 3.6, 3.35, [
        [("346", {"color": GRN, "bold": True}), " 個自動化測試通過"],
        "arcade_lobby 232 + 各遊戲 package 114",
        [("22/22", {"color": GRN, "bold": True}), " Finale bot 驗證"],
        [("限制：", {"color": WARN, "bold": True}), "以回歸 / 煙霧測試為主；Finale 前置進度為狀態設定；"
                                                  "不代表所有功能都沒有問題。"]], size=16, lh=1.3, after=8)
    panel(s, 4.7, 3.05, 4.05, 3.4, line=CYAN)
    s.text(4.88, 3.12, 3.7, 0.3, "CONTRIBUTIONS（待確認）", size=14, bold=True, color=CYAN, font="mono", wrap=False,
           lh=1.1)
    s.text(4.88, 3.5, 3.75, 3.35, [
        [("A  ", {"color": CYAN, "bold": True}), "大廳 / 經濟 / 故事 / 音訊 / Trial / Lucky Corner / Neon Cat Maze / Starfall（初稿）"],
        [("B  ", {"color": MAG, "bold": True}), "Puzzle Maze / Neon Brawl / Cat Territory / Volleyball（共同）/ 整合測試（初稿）"],
        [("依 git 紀錄整理，須兩位確認", {"color": WARN})]], size=15, lh=1.28, after=8)
    panel(s, 8.9, 3.05, 3.85, 3.4, line=YEL)
    s.text(9.08, 3.12, 3.5, 0.3, "LEARNED & AI USE", size=14, bold=True, color=YEL, font="mono", wrap=False, lh=1.1)
    s.text(9.08, 3.5, 3.55, 3.35, [
        [("學到：", {"color": YEL, "bold": True}), "把『契約』放對位置，比多寫程式更重要。"],
        [("缺點：", {"color": WARN, "bold": True}), "PlayerProfile 過大（約 1,000 行）；Retro Racer 以 sys.modules 整合。"],
        [("AI-assisted development：", {"color": YEL, "bold": True}), "[待組員確認後填寫]"]],
        size=15, lh=1.28, after=8)


# ---------------------------------------------------------------------------------------------------------------
# BACKUP slides
def bk(title, n, sub, notes_src, purpose):
    s = new(title, note(purpose, "不計時（Q&A 備用）", "回答者", "（依提問回答，見 PRESENTATION_QA.md）", "—", notes_src),
            backup=True)
    header(s, n, sub, title, backup=True)
    return s


def b_classdiagram():
    s = bk("Detailed Class Diagram", 0, "SCENE LAYER",
           "scene_base.py:11/42；room_scene.py:107/824；minigame.py:36；finale_scene.py:72；menu_kit.py:57 與 menus.py:60（兩個 MenuScene）",
           "Q&A：被問到類別關係或 Scene 繼承時使用。")

    def cls(x, y, w, name, members, color):
        h = 0.5 + 0.27 * len(members)
        panel(s, x, y, w, h, line=color)
        s.text(x + 0.08, y + 0.06, w - 0.16, 0.3, name, size=14, bold=True, color=color, align="c", font="mono",
               wrap=False, lh=1.1)
        s.line(x + 0.1, y + 0.42, x + w - 0.1, y + 0.42, color, 1)
        s.text(x + 0.12, y + 0.48, w - 0.2, h - 0.5, members, size=12, font="mono", wrap=False, lh=1.15)
        return h
    cls(0.6, 1.6, 3.2, "SceneManager", ["stack: list[BaseScene]", "push(scene) / pop()", "replace(scene) / reset(scene)",
                                         "update(dt) / draw(...)", "handle_event(e)  # 轉場中忽略"], CYAN)
    cls(4.4, 1.6, 3.4, "BaseScene", ["update(dt)", "draw(surface)", "handle_event(event)", "on_resume / on_quit"], MAG)
    s.line(3.8, 2.4, 4.4, 2.4, CYAN, 2, head="diamond", tail="open")
    cls(8.4, 1.6, 4.35, "MinigameScene", ["machine, participants", "get_reward() → RewardResult",
                                          "get_result() → MiniGameResult", "failed"], GRN)
    s.line(8.4, 2.3, 7.8, 2.3, MAG, 2, tail="tri")
    cls(0.6, 4.4, 3.2, "BaseRoomScene", ["_start_game() / _end_play()", "Home / ArcadeFloor /", "PrizePlaza"], GRN)
    s.line(2.2, 4.4, 5.0, 3.18, MAG, 2, tail="tri")
    cls(4.4, 4.4, 3.4, "CineScene", ["generator 腳本引擎", "（Finale 過場）"], GRN)
    s.line(6.1, 4.4, 6.1, 3.18, MAG, 2, tail="tri")
    cls(8.4, 4.1, 4.35, "7 個 adapter", ["NeonBrawlScene · RetroRacerScene", "CatMazeScene · CatTerritoryScene",
                                          "PixelVolleyballScene · GalaxyDefenderScene", "PuzzleMazeScene"], GRN)
    s.line(10.5, 4.1, 10.5, 3.18, MAG, 2, tail="tri")
    s.text(0.6, 6.1, 12.1, 0.8, [[("注意：", {"color": WARN, "bold": True}),
                                  "repo 裡有兩個同名 MenuScene（menu_kit.py、menus.py）；RoomHub 不是 Scene，它持有三個房間。"
                                  "圖為簡化，只列主要成員。"]], size=14, lh=1.3)


def b_stations():
    s = bk("Station Inheritance Hierarchy", 0, "ROOM PROPS",
           "stations.py:26 Station、:90 DailyBoard、:141 LuckyCabinet、:161/173/183/193 子類別、:250 PrizeCounter、:273 Seat；room.py:101 Prop",
           "Q&A：房間內可互動物件的繼承階層。")

    def b(x, y, w, t, c):
        box(s, x, y, w, 0.6, t, None, c, tsize=14)
    b(5.2, 1.6, 2.9, "Prop (room.py)", DIM)
    b(5.2, 2.7, 2.9, "Station", MAG)
    s.line(6.65, 2.7, 6.65, 2.2, MAG, 2, tail="tri")
    kids = [("DailyBoard", 0.6), ("LuckyCabinet", 3.1), ("PrizeCounter", 5.8), ("Seat", 8.3)]
    for t, x in kids:
        b(x, 4.0, 2.3, t, GRN)
        s.line(x + 1.15, 4.0, 6.65, 3.3, MAG, 2, tail="tri")
    for t, x in (("ChanceStation", 0.9), ("Neon21Station", 3.0), ("CoinPusherStation", 5.1), ("PinballStation", 7.2)):
        b(x, 5.4, 2.0, t, YEL)
        s.line(x + 1.0, 5.4, 4.25, 4.6, MAG, 2, tail="tri")
    s.text(9.4, 5.2, 3.3, 1.2, "Station 提供 [E] 提示；子類別各自覆寫 interact()。", size=14, color=DIM, lh=1.3)
    s.text(0.6, 6.4, 12.1, 0.4, "圖中只列出 stations.py 內的類別；ArcadeMachine（machine.py:216）另繼承 AnimatedSprite。",
           size=13, color=DIM, lh=1.2)


def b_observer():
    s = bk("Observer Implementation", 0, "PLAYERPROFILE",
           "player_profile.py:814 subscribe、:822 subscribe_save、:828 batch、:845 _notify、:334 subscribe_events；hud.py:76；"
           "quests.py:448-449；profile_manager.py:198",
           "Q&A：資料變動如何通知 HUD / 存檔 / 任務。")
    code(s, 0.6, 1.6, 7.0, [
        "def subscribe(self, callback):",
        "    self._listeners.append(callback)",
        "",
        "@contextmanager",
        "def batch(self):",
        "    self._batch_depth += 1",
        "    try:",
        "        yield self",
        "    finally:",
        "        self._batch_depth -= 1",
        "        if self._batch_depth == 0 and self._dirty:",
        "            self._request_save()",
        "",
        "def _notify(self, field, delta, value):",
        "    change = ProfileChange(field, delta, value)",
        "    for callback in list(self._listeners):",
        "        callback(change)",
        "    self._dirty = True",
        "    if self._batch_depth == 0:",
        "        self._request_save()",
    ], size=13, title="arcade_lobby/player_profile.py（節錄）")
    s.text(7.9, 1.6, 4.85, 0.3, "訂閱者（互不認識）", size=16, bold=True, color=CYAN, wrap=False, lh=1.1)
    rows = [("CurrencyHUD", "subscribe → 動畫更新 (hud.py:76)"), ("QuestManager", "subscribe + subscribe_events (quests.py:448)"),
            ("ProfileManager", "subscribe_save → 存檔 (profile_manager.py:198)")]
    y = 2.05
    for a, b_ in rows:
        panel(s, 7.9, y, 4.85, 0.8, line=GRN)
        s.text(8.05, y + 0.05, 4.6, 0.3, a, size=14, bold=True, color=GRN, font="mono", wrap=False, lh=1.1)
        s.text(8.05, y + 0.4, 4.6, 0.35, b_, size=12, color=TXT, wrap=False, lh=1.1)
        y += 0.92
    s.text(7.9, 4.95, 4.85, 1.9, [
        "兩條通道：subscribe 聽每次變動；subscribe_save 只在需要存檔時（batch 結束才一次）。",
        [("限制：", {"color": WARN, "bold": True}), "事件以字串傳遞（stringly-typed）；PlayerProfile 約 1,000 行，職責偏多。"]],
        size=14, lh=1.3, after=6)


def b_exactly_once():
    s = bk("Exactly-once Settlement", 0, "PLAYSESSION",
           "rewards.py:31 PlaySession；room_scene.py:327 _end_play；test_rewards.py:211 test_play_session_settle_saves_once、:261/:269 coupon 測試；"
           "test_essentials.py:82",
           "Q&A：為什麼不會重複發獎或重複退款。")
    box(s, 0.6, 1.8, 2.6, 0.9, "created", "_settled = False", CYAN)
    box(s, 5.0, 1.5, 2.6, 0.8, "settled", "_settled = True", GRN, ssize=12)
    box(s, 5.0, 2.6, 2.6, 0.8, "refunded", "_settled = True", YEL, ssize=12)
    s.line(3.2, 2.1, 5.0, 1.9, GRN, 2, tail="tri")
    s.line(3.2, 2.4, 5.0, 3.0, YEL, 2, tail="tri")
    s.text(3.4, 1.55, 1.5, 0.3, "settle()", size=13, color=GRN, font="mono", wrap=False, lh=1.1)
    s.text(3.4, 3.05, 1.5, 0.3, "refund()", size=13, color=YEL, font="mono", wrap=False, lh=1.1)
    s.text(7.9, 1.6, 4.85, 1.9, [
        "任一邊先發生，之後所有呼叫都被忽略：",
        "• settle / settle_result 第二次 → None",
        "• refund 第二次或結算後 → False"], size=14, lh=1.3, after=3)
    code(s, 0.6, 3.75, 7.2, [
        "def refund(self):",
        "    if self._settled:",
        "        return False",
        "    self._settled = True",
        "    if self.coupon:",
        "        RewardService.grant_item(self.profile, FREE_PLAY_COUPON)",
        "    else:",
        "        self.profile.refund_tokens(self.cost, self.name)",
        "    return True",
    ], size=13, title="arcade_lobby/rewards.py（節錄）")
    panel(s, 8.1, 3.75, 4.65, 2.8, line=MAG)
    s.text(8.28, 3.85, 4.4, 2.6, [
        [("同時有第二道防線", {"color": MAG, "bold": True})],
        "房間的 _end_play 先把 active_play 清成 None，才開始結算；即使被重複呼叫也直接 return。",
        [("測試：", {"color": YEL, "bold": True}), "test_play_session_settle_saves_once（一次結算只存檔一次）、coupon 結算與退款各只能一次。"]],
        size=13, lh=1.3, after=5)


def b_puzzle_solver():
    s = bk("Puzzle Maze Solver", 0, "PUZZLE MAZE",
           "puzzle_maze/solver.py:5 solve_boxes；integrity.py、dependencies.py（validators）；"
           "注意：驗證器檔頭註明不模擬每個敵人的軌跡",
           "Q&A：Puzzle Maze 的可解性驗證。")
    code(s, 0.6, 1.6, 7.6, [
        "initial = tuple(start or room['spawn'])",
        "queue = deque([(initial, boxes, [])])",
        "seen = {(min(region(initial, boxes)), boxes)}",
        "while queue:",
        "    player, stones, path = queue.popleft()",
        "    if goals <= stones:",
        "        return path",
        "    reachable = region(player, stones)  # DFS flood fill",
        "    for x, y in sorted(stones):",
        "        for dx, dy in directions:",
        "            # push (x, y) one step if allowed;",
        "            # skip pushes into a static corner",
        "            state = (min(region((x, y), next_stones)),",
        "                     next_stones)",
        "            if state in seen: continue",
        "            seen.add(state)",
        "            queue.append((...))",
    ], size=13, title="puzzle_maze/solver.py（節錄，`...` 為省略）")
    s.text(8.5, 1.6, 4.25, 4.9, [
        [("狀態 ", {"color": YEL, "bold": True}), "= (玩家可達區域的代表格, 箱子集合)，避免為每個玩家位置展開一個狀態。"],
        [("剪枝 ", {"color": YEL, "bold": True}), "箱子被推進靜態死角（且不在壓板）就丟棄。"],
        [("驗證層 ", {"color": YEL, "bold": True}), "DungeonIntegrityValidator 組合多個 validator（資源、依賴、可達性）。"],
        [("限制 ", {"color": WARN, "bold": True}), "驗證器不模擬每個敵人的軌跡，不能說「保證可通關」；另有通關測試。"]],
        size=14, lh=1.3, after=8)


def b_territory():
    s = bk("Cat Territory Solver", 0, "CAT TERRITORY",
           "cat_territory/solver.py:6 TerritorySolver.solutions、:35 count；generator.py（TerritoryGenerator）；logic.py",
           "Q&A：回溯與唯一解驗證。")
    code(s, 0.6, 1.6, 7.6, [
        "def visit(row, columns, colors, chosen):",
        "    if len(found) >= limit:",
        "        return",
        "    if row == size:",
        "        found.append(tuple(chosen))",
        "        return",
        "    for column in range(size):",
        "        color = regions[row][column]",
        "        if column in columns or color in colors:",
        "            continue",
        "        if chosen and abs(column - chosen[-1]) <= 1:",
        "            continue",
        "        visit(row + 1, columns | {column},",
        "              colors | {color}, chosen + [column])",
    ], size=13, title="cat_territory/solver.py（節錄；省略 fixed / blocked 處理）")
    s.text(8.5, 1.6, 4.25, 4.9, [
        [("回溯 ", {"color": MAG, "bold": True}), "逐列放貓；欄、色區域重複或與上一列相鄰就放棄這條分支。"],
        [("唯一解 ", {"color": MAG, "bold": True}), "limit=2：找到第二個解就停；count() == 1 表示謎題唯一。"],
        [("相關 ", {"color": MAG, "bold": True}), "generator 產生謎題，logic 處理遊戲規則；另有回退用的固定謎題。"]],
        size=14, lh=1.3, after=8)


def b_story():
    s = bk("Story & Finale Architecture", 0, "STORY SYSTEM",
           "local_session.py:118 dispatch；quests.py:426 QuestManager；story.py:394 StoryDirector；finale_scene.py:72 CineScene；legacy_terminal.py:51 TRIAL_SCENES",
           "Q&A：主線如何不依賴任何一款小遊戲。")
    chain = [("小遊戲 / 房間", CYAN), ("GameEvent", YEL), ("LocalSession.dispatch", CYAN), ("EVENT_HANDLERS", GRN),
             ("QuestManager", MAG)]
    x = 0.6
    for t, c in chain:
        w = 2.2
        box(s, x, 1.7, w, 0.8, t, None, c, tsize=13)
        if x > 0.6:
            s.line(x - 0.18, 2.1, x, 2.1, TXT, 2, tail="tri")
        x += 2.48
    s.text(0.6, 2.85, 12.1, 3.9, [
        [("資料驅動 ", {"color": YEL, "bold": True}), "QUESTS / CHAPTERS / TRIALS / SECRET_ITEMS 是資料表；章節進度由擁有的物品推導，不另存。"],
        [("StoryDirector ", {"color": YEL, "bold": True}), "由 RoomHub 建立，負責開場、對話與房間內的劇情反應。"],
        [("Trial ", {"color": YEL, "bold": True}), "TRIAL_SCENES 登錄表把關卡對應到 Scene 類別（與小遊戲 registry 同一種做法）。"],
        [("Finale ", {"color": YEL, "bold": True}), "CineScene 以 generator 當腳本引擎逐步產出動作；FinaleDirector 管終章流程。"],
        [("限制 ", {"color": WARN, "bold": True}), "事件型別為字串；劇情內容含劇透，簡報不放符號順序與結局台詞。"]],
        size=16, lh=1.3, after=9)


def b_save():
    s = bk("Save System", 0, "PERSISTENCE",
           "save_io.py:11 write_json_atomic；save_lock.py:34 SaveLock、:125 SaveLockedError；profile_manager.py:39-51 例外階層、:95 ProfileManager",
           "Q&A：存檔安全與例外處理。")
    code(s, 0.6, 1.6, 6.9, [
        "def write_json_atomic(path, data, ...):",
        "    tmp = path + \".tmp\"",
        "    with open(tmp, \"w\", encoding=\"utf-8\") as f:",
        "        json.dump(data, f, indent=indent)",
        "    os.replace(tmp, path)",
    ], size=14, title="arcade_lobby/save_io.py（節錄）")
    s.text(0.6, 3.55, 6.9, 0.3, "例外階層（profile_manager.py）", size=16, bold=True, color=CYAN, wrap=False, lh=1.1)
    code(s, 0.6, 3.95, 6.9, [
        "ProfileError(ValueError)",
        "  ├─ InvalidNameError",
        "  ├─ DuplicateNameError",
        "  └─ UnknownProfileError(ProfileError, KeyError)",
    ], size=14)
    s.text(7.9, 1.6, 4.85, 5.0, [
        [("原子寫入 ", {"color": YEL, "bold": True}), "先寫 .tmp 再 os.replace，崩潰時不會留下半個存檔。"],
        [("SaveLock ", {"color": YEL, "bold": True}), "避免兩個程序同時寫同一個存檔，衝突時丟出 SaveLockedError。"],
        [("多存檔 ", {"color": YEL, "bold": True}), "ProfileManager 管理多個 profile；profile 的 subscribe_save 綁到各自的存檔。"],
        [("錯誤處理 ", {"color": YEL, "bold": True}), "I/O 以 except OSError 包住；RewardService.grant 永不丟例外。"]],
        size=14, lh=1.3, after=8)


def b_testing():
    s = bk("Testing Strategy", 0, "QUALITY",
           "run_tests.py；arcade_lobby/test_*.py（11 個測試模組）；各 package 內測試；verify_main_story.py / verify_endgame.py / verify_finale.py",
           "Q&A：測試做了什麼、沒做什麼。")
    for i, (n, l, c) in enumerate((("346", "測試通過（run_tests.py -j 4，約 101 秒）", GRN),
                                   ("232 + 114", "arcade_lobby + 各遊戲 package", CYAN),
                                   ("22 / 22", "verify_finale.py bot 檢查（真實按鍵事件）", MAG))):
        panel(s, 0.6 + i * 4.1, 1.6, 3.95, 1.5, line=c)
        s.text(0.75 + i * 4.1, 1.7, 3.65, 0.7, n, size=34, bold=True, color=c, font="mono", wrap=False, lh=1.1)
        s.text(0.75 + i * 4.1, 2.45, 3.65, 0.6, l, size=14, lh=1.25)
    s.text(0.6, 3.45, 12.1, 3.4, [
        [("做了 ", {"color": GRN, "bold": True}), "headless 執行（SDL dummy）、PlaySession / RewardService / 存檔 / 任務 / 各 adapter 的整合測試、劇情路線 bot。"],
        [("沒做 ", {"color": WARN, "bold": True}), "coverage 報告、CI（repo 沒有 .github）、完整的人工彩排與視覺測試。"],
        [("要說清楚 ", {"color": WARN, "bold": True}), "多為回歸 / 煙霧測試；bot 驗證的前置進度是用狀態設定，不是人工試玩；通過不代表沒有 bug。"]],
        size=16, lh=1.3, after=9)


def b_backup_demo():
    s = bk("Backup Demo Video", 0, "FALLBACK",
           "media/backup_demo.mp4（scripts/clips_games.py: backup_demo；與 DEMO_SCRIPT.md D1–D6 同一路線）",
           "現場遊戲無法啟動或操作失誤時，直接播放並繼續講解。")
    vid(s, "backup_demo", 0.6, 1.6, 6.6, border=YEL)
    s.text(7.5, 1.6, 5.25, 0.3, "同 Live Demo 路線（真實遊戲、bot 操作）", size=16, bold=True, color=YEL, wrap=False, lh=1.1)
    steps = ["D1  大廳走到 Arcade Floor（場景切換）", "D2  Retro Racer 投幣：Token 50 → 49", "D3  載入、遊玩、ESC → Q 離開",
             "D4  任務 Tracker 變 1/3", "D5  Cat Maze 標題畫面，離開後 2/3", "D6  Prize Plaza：買 Free Play Coupon（Tickets 60 → 48），再試一次買不起（不變）"]
    s.text(7.5, 2.1, 5.25, 3.3, steps, size=14, lh=1.3, after=6)
    s.text(7.5, 5.7, 5.25, 1.1, "此影片由 bot 以真實遊戲錄製，無聲；時間比人工操作略長。若在 PowerPoint 無法播放，直接開 media/backup_demo.mp4。",
           size=12, color=DIM, lh=1.3)


def b_limits():
    s = bk("Current Limitations & Future Improvements", 0, "HONESTY",
           "player_profile.py（約 1,002 行）；retro_racer_scene.py:29 load_retro_racer；menu_kit.py:57 / menus.py:60；puzzle_maze/puzzles.py",
           "Q&A：被問到缺點與改進方向時使用。")
    rows = [("PlayerProfile 約 1,000 行", "把錢包、物品、任務、統計拆成獨立物件，由 Profile 組合。"),
            ("Retro Racer 以 sys.modules 載入", "整合既有專案的權宜做法；改成正式 package 與明確入口。"),
            ("事件是字串（stringly-typed）", "改成 enum 或 dataclass 事件型別。"),
            ("兩個同名 MenuScene", "合併，或改名以避免混淆。"),
            ("PuzzleObject 的多型只是部分", "有些子類別只是標記型別；管理器仍有 isinstance 判斷（如光線追蹤）。"),
            ("測試偏回歸 / 煙霧；無 CI", "加入 coverage 與 CI；補單元測試。")]
    y = 1.6
    for a, b_ in rows:
        panel(s, 0.6, y, 12.15, 0.78, line="#3A3470", lw=1.2)
        s.text(0.8, y, 4.6, 0.78, a, size=15, bold=True, color=WARN, anchor="m", lh=1.2)
        s.text(5.5, y, 7.1, 0.78, b_, size=14, anchor="m", lh=1.25)
        y += 0.88


# ---------------------------------------------------------------------------------------------------------------
def main():
    make_assets()
    for fn in (slide_title, slide_overview, slide_arch, slide_minigame, slide_token, slide_algos, slide_demo,
               slide_wrap, b_classdiagram, b_stations, b_observer, b_exactly_once, b_puzzle_solver, b_territory,
               b_story, b_save, b_testing, b_limits, b_backup_demo):
        fn()
    bg = asset("bg")
    for i, s in enumerate(SLIDES, 1):
        s.ops.append(("text", 12.0, 7.08, 0.73, 0.25, [str(i)], 11, DIM, False, "mono", "r", "t", 1.2, 0, False))
    for f in os.listdir(PREVIEW):
        os.remove(os.path.join(PREVIEW, f))
    pngs = []
    for i, s in enumerate(SLIDES, 1):
        p = os.path.join(PREVIEW, f"slide_{i:02d}.png")
        E.render_png(s, bg, p, i, s.title)
        pngs.append(p)
    pptx = os.path.join(BASE, "AOOP_Final_Presentation_V0.1.pptx")
    E.build_pptx(SLIDES, bg, pptx, None)
    import fitz
    doc = fitz.open()
    for p in pngs:
        im = Image.open(p)
        page = doc.new_page(width=E.W_IN * 72, height=E.H_IN * 72)
        jp = p[:-4] + ".jpg"
        im.convert("RGB").save(jp, quality=90)
        page.insert_image(page.rect, filename=jp)
        os.remove(jp)
    doc.save(os.path.join(BASE, "AOOP_Final_Presentation_V0.1.pdf"))
    print("slides:", len(SLIDES))
    print("overflow warnings:", len(E.OVERFLOWS))
    for o in E.OVERFLOWS:
        print("  ", o)


if __name__ == "__main__":
    main()
