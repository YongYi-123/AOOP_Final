"""Build AOOP_Final_Presentation_V0.2.pptx / .pdf and PNG previews (docs/presentation/slides/preview_v02/).

    python docs/presentation/slides/scripts/build_v02.py

Same engine as V0.1 (deck_engine.py).  V0.2: larger type (title 38, body 24-28, UML/labels 20-22, code 20), no
footer, algorithms moved to the Q&A backup, new OOP cases (Station / Template Method, Observer, data-driven story,
Trial 02 reusing NEON BRAWL by subclassing, Puzzle Maze enemy polymorphism) and new real-game clips (media/v02/).
"""
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import deck_engine as E            # noqa: E402
import algo_data                   # noqa: E402
from deck_engine import Slide      # noqa: E402
from build_deck import hl, make_assets, BG, PANEL, PANEL2, CYAN, MAG, YEL, GRN, TXT, DIM, WARN, CODEBG  # noqa: E402

ASSETS = os.path.join(BASE, "assets")
V2A = os.path.join(ASSETS, "v02")
MEDIA = os.path.join(BASE, "media")
PREVIEW = os.path.join(BASE, "preview_v02")
OUT = os.path.join(BASE, "AOOP_Final_Presentation_V0.2")
os.makedirs(PREVIEW, exist_ok=True)
os.makedirs(V2A, exist_ok=True)

TITLE, BODY, SUB, LABEL, CODE = 38, 26, 22, 20, 20
SLIDES = []
MAIN_TOTAL = 15


# ------------------------------------------------------------------------------------------------ helpers
def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def poster(path, t, name):
    out = os.path.join(V2A, f"poster_{name}.png")
    subprocess.run([ffmpeg(), "-y", "-v", "error", "-ss", str(t), "-i", path, "-frames:v", "1", out], check=True)
    return out


def vid(s, rel, t, x, y, w, h=None, border=CYAN):
    path = os.path.join(MEDIA, rel)
    h = h or w * 0.75
    s.video(path, x, y, w, h, poster(path, t, rel.replace("/", "_")[:-4]), border=border, lw=2.5)


def img(s, name, x, y, w, h=None, border=CYAN, lw=2.5):
    p = name if os.path.isabs(name) else os.path.join(V2A if not name.startswith("../") else ASSETS, name + ".png")
    if name.startswith("../"):
        p = os.path.join(ASSETS, name[3:] + ".png")
    h = h or w * 0.75
    s.image(p, x, y, w, h, border=border, lw=lw)


def crop(src, box, name):
    im = Image.open(os.path.join(V2A, src + ".png"))
    W, H = im.size
    l, t, r, b = box
    im.crop((int(l * W), int(t * H), int(r * W), int(b * H))).save(os.path.join(V2A, name + ".png"))
    return name


def new(title, notes, backup=False):
    s = Slide(title, notes, backup)
    SLIDES.append(s)
    return s


def header(s, kicker, title, backup=False, kcolor=None):
    s.text(0.6, 0.28, 12.1, 0.4, kicker, size=18, color=kcolor or (YEL if backup else CYAN), bold=True, font="mono",
           wrap=False, lh=1.1)
    s.text(0.6, 0.66, 12.1, 0.78, title, size=TITLE if not backup else 32, color=TXT, bold=True, lh=1.1, wrap=False)
    s.rect(0.6, 1.47, 1.2, 0.06, fill=MAG)


def panel(s, x, y, w, h, line=CYAN, fill=PANEL, lw=1.8):
    s.rect(x, y, w, h, fill=fill, line=line, lw=lw, radius=0.09)


def box(s, x, y, w, h, title, color=CYAN, size=LABEL, fill=PANEL, sub=None, ssize=18):
    panel(s, x, y, w, h, line=color, fill=fill)
    if sub:
        s.text(x + 0.05, y + 0.06, w - 0.1, 0.42, title, size=size, bold=True, color=color, align="c", font="mono",
               wrap=False, lh=1.1)
        s.text(x + 0.08, y + 0.5, w - 0.16, h - 0.55, sub, size=ssize, color=TXT, align="c", lh=1.15)
    else:
        s.text(x + 0.05, y, w - 0.1, h, title, size=size, bold=True, color=color, align="c", anchor="m", font="mono",
               lh=1.1)


def code(s, x, y, w, lines, size=CODE, title=None):
    th = 0.42 if title else 0
    h = len(lines) * size * 1.28 / 72 + 0.3 + th
    s.rect(x, y, w, h, fill=CODEBG, line="#3A3470", lw=1.4, radius=0.08)
    if title:
        s.text(x + 0.2, y + 0.1, w - 0.3, 0.34, title, size=16, color=DIM, font="mono", wrap=False, lh=1.1)
    s.text(x + 0.2, y + 0.15 + th, w - 0.3, h - 0.2 - th, [hl(l) for l in lines], size=size, font="mono", wrap=False,
           lh=1.28)
    return h


def tag(s, x, y, label, color, w=1.0):
    s.rect(x, y, w, 0.46, fill=PANEL2, line=color, lw=1.6, radius=0.23)
    s.text(x, y, w, 0.46, label, size=18, color=color, bold=True, align="c", anchor="m", wrap=False, lh=1.0)


def point(s, x, y, w, label, color, text, size=BODY, h=None, tagw=1.0):
    """A tagged statement: [問題] text."""
    tag(s, x, y + 0.04, label, color, tagw)
    s.text(x + tagw + 0.2, y, w - tagw - 0.2, h or 1.0, text, size=size, lh=1.2)


def note(purpose, secs, who, script, bridge, src, check=""):
    out = (f"【目的】{purpose}\n【時間】{secs}\n【負責】{who}（待兩位確認）\n\n【講稿】\n{script}\n\n"
           f"【銜接】{bridge}\n\n【原始碼 / 證據（Q&A 備查）】\n{src}")
    if check:
        out += f"\n\n【需人工確認】{check}"
    return out


def bnote(purpose, src, answer):
    return (f"【用途】Q&A 備用頁，不計入 8 分鐘。{purpose}\n\n【回答要點】\n{answer}\n\n【原始碼】\n{src}")


# ================================================================================================= MAIN
def s01_title():
    s = new("Title", note(
        "開場：作品名稱、主題、兩位組員。", "0:08", "A",
        "大家好，我們是（姓名）。這是 Neon Corner Arcade：我們用物件導向，把九個 package 接成一座可以走進去的街機世界。",
        "先看這個世界長什麼樣子。", "main.py → arcade_lobby/game.py（Game）"))
    img(s, "../title", 7.05, 1.25, 5.7, 4.28, border=CYAN, lw=3)
    s.text(0.6, 0.55, 6.4, 0.45, "AOOP FINAL PROJECT", size=20, color=CYAN, bold=True, font="mono", wrap=False)
    s.text(0.6, 1.35, 6.4, 1.8, ["NEON", "CORNER ARCADE"], size=48, color=MAG, bold=True, font="mono", lh=1.05)
    s.rect(0.6, 3.25, 1.6, 0.07, fill=CYAN)
    s.text(0.6, 3.5, 6.3, 1.4, ["用物件導向，把 9 個 package", "接成一座街機世界"], size=30, color=TXT, bold=True, lh=1.25)
    s.text(0.6, 5.2, 6.3, 1.0, ["組員 A：[姓名待填]", "組員 B：[姓名待填]"], size=24, color=TXT, lh=1.35)
    s.text(0.6, 6.4, 6.3, 0.5, "Python 3 · pygame-ce", size=22, color=DIM, wrap=False)


def s02_world():
    s = new("Project Overview", note(
        "讓老師一眼看到完成度：這是完整的遊戲世界。預告片邊播邊講。", "0:30（預告片 13 秒，邊播邊講）", "A",
        "（點擊播放預告片。）玩家在三個相連的房間裡走動，用 Token 玩七款我們自己寫的遊戲，賺 Ticket 到 Prize Plaza 換獎品。"
        "大廳裡還有 Lucky Corner、夾娃娃機和扭蛋；背後藏著三章主線、三個密室和一個終章。"
        "七款遊戲各自是獨立的 package，但全部跑在同一套場景、玩家資料、經濟和存檔系統上。",
        "這麼多東西要接在一起，我們遇到四個設計問題。",
        "media/fast/trailer.mp4（1.5 倍速，13.2 秒；原片 media/trailer.mp4 19.8 秒，由 scripts/make_trailer.py 以真實錄影剪成）。"
        "數字：settings.MACHINES 七台；quests.py CHAPTERS / TRIALS；run_tests.py 2026-12-06 實測 346 tests ALL PASSED。",
        "預告片在 PowerPoint 內是否能播放（點擊播放）。"))
    header(s, "PROJECT OVERVIEW", "一座可以走進去的街機世界")
    vid(s, "fast/trailer.mp4", 4.3, 0.6, 1.75, 6.9, border=MAG)
    rows = [("3", "個相連房間", "HOME · ARCADE · PLAZA", CYAN), ("7", "款自製遊戲", "各自獨立的 package", MAG),
            ("3+1", "章主線 · 密室 · 終章", "Quest / Trial / Finale", YEL), ("346", "個自動化測試", "全數通過（12/06）", GRN)]
    y = 1.8
    for big, t, sub, c in rows:
        s.text(7.8, y, 1.55, 1.0, big, size=40, bold=True, color=c, font="mono", wrap=False, anchor="m", lh=1.0)
        s.text(9.4, y + 0.02, 3.6, 0.5, t, size=24, bold=True, wrap=False, lh=1.1)
        s.text(9.4, y + 0.52, 3.6, 0.45, sub, size=20, color=DIM, wrap=False, lh=1.1)
        y += 1.27


def s03_problems():
    s = new("Design Problems", note(
        "用四個設計問題當整場報告的目錄：每個問題對應一個物件導向解法，後面逐頁證明。", "0:15", "A",
        "我們遇到四個問題：畫面和物件種類非常多；七款遊戲由兩個人分開寫、介面都不一樣；錢、任務和存檔必須永遠一致；"
        "內容一直在增加。右邊是我們對應的物件導向做法，接下來每一頁都會回答：問題是什麼、怎麼設計、好處是什麼、證據在哪裡。",
        "從第一個問題開始：畫面種類很多。", "（目錄頁，無程式碼）"))
    header(s, "WHAT WE HAD TO SOLVE", "兩個人、九個 package，怎麼變成一個世界？")
    rows = [("畫面與互動物件種類很多", "繼承 + 多型：Scene / Station", "4–5", CYAN),
            ("7 款遊戲各自寫、介面不同", "抽象契約 + Adapter + Registry", "6", MAG),
            ("錢、任務、存檔要永遠一致", "封裝 + 物件協作 + Observer", "7–8", YEL),
            ("內容一直增加、要重用", "資料驅動 + 繼承重用", "9–12", GRN)]
    y = 1.85
    for prob, ans, pg, c in rows:
        panel(s, 0.6, y, 12.15, 1.12, line=c)
        s.text(0.85, y, 5.3, 1.12, prob, size=BODY, bold=True, anchor="m", lh=1.15)
        s.text(6.2, y, 0.6, 1.12, "→", size=30, color=c, bold=True, anchor="m", align="c", wrap=False)
        s.text(6.9, y, 4.9, 1.12, ans, size=24, color=c, bold=True, anchor="m", lh=1.15)
        s.text(11.65, y, 0.95, 1.12, f"p.{pg}", size=20, color=DIM, anchor="m", align="r", wrap=False, font="mono")
        y += 1.27


def s04_scenes():
    s = new("Scene Stack", note(
        "SceneManager + BaseScene：繼承、多型、生命週期。", "0:25（影片 7 秒，邊播邊講）", "A",
        "大廳、小遊戲、選單、過場，全部都是 BaseScene 的子類別。SceneManager 只保存一疊 BaseScene，"
        "每一幀只對最上面那個呼叫 update 和 draw，它不知道那是房間還是格鬥遊戲，這就是多型。"
        "玩小遊戲時，遊戲被 push 到房間上面；離開時 pop，房間的 on_resume 被呼叫，就在這裡結算。"
        "所以新增一種畫面，只要寫一個子類別，SceneManager 一行都不用改。",
        "房間裡的物件也是同樣的想法。",
        "scene_base.py:11 BaseScene（on_enter/on_exit/on_resume/on_quit/handle_event/update/draw）、:42 SceneManager、"
        ":125 update；room_scene.py:288 on_resume → :295 self._end_play(ran=True)。BaseScene 直接子類別 17 個，MenuScene 子類別 18 個，"
        "MinigameScene 子類別 8 個（grep 計數）。影片：media/v02/scene_transition_cut.mp4（原片 3.2 秒後、1.5 倍速，剪掉開頭的每日獎勵彈窗）。"))
    header(s, "INHERITANCE · POLYMORPHISM", "SceneManager 只認得 BaseScene")
    point(s, 0.6, 1.8, 7.0, "問題", WARN, "房間、遊戲、選單、過場…都要疊在一起切換", size=24)
    # stack diagram
    sx, sy = 0.6, 3.0
    box(s, sx, sy, 3.3, 0.72, "NeonBrawlScene", GRN)
    box(s, sx, sy + 0.82, 3.3, 0.72, "ArcadeFloorScene", CYAN)
    box(s, sx, sy + 1.64, 3.3, 0.72, "TitleScene", DIM)
    s.text(sx, sy + 2.45, 3.6, 0.9, ["頂端 = current", "push / pop"], size=20, color=DIM, align="c", lh=1.15)
    code(s, 4.3, 3.0, 4.6, ["def update(self, dt):", "  if self.current:",
                            "    self.current.update(dt)"], size=CODE, title="SceneManager")
    s.text(4.3, 4.85, 4.5, 0.9, ["pop 回到房間 →", "on_resume() 在此結算"], size=22, color=YEL, lh=1.2)
    point(s, 0.6, 6.15, 8.3, "好處", GRN, "新增畫面＝寫一個子類別；Manager 不用改", size=24)
    vid(s, "v02/scene_transition_cut.mp4", 3.0, 9.0, 1.9, 3.75, border=CYAN)
    s.text(9.0, 4.85, 3.75, 0.8, ["真實錄影：房間切換", "掃描線轉場"], size=18, color=DIM, lh=1.2)


def s05_stations():
    s = new("Stations", note(
        "房間的互動物件：Station 繼承階層；Lucky Corner 的 Template Method。", "0:25", "A",
        "房間裡能按 E 的東西有幾十種：獎品櫃台、Miao、夾娃娃機、門、扭蛋機。它們都繼承 Station，各自覆寫 interact。"
        "房間只寫一行 target.interact(self)，不需要知道對方是什麼。"
        "Lucky Corner 更進一步：ChanceGame 這個基底類別把『扣費、派彩、離開時結算』寫死在 start 和 _resolve，"
        "子類別只負責自己的規則，所以任何一個小遊戲都不可能算錯錢。這是 Template Method。",
        "小遊戲本身又是怎麼接進來的？交給 B。",
        "stations.py:26 Station(Prop)（interact 預設 raise NotImplementedError）；直接子類別 13 個（DailyBoard、PrizeCounter、"
        "MiaoMeow、ClawStation、CapsuleStation、EntranceDoor…）；lucky_cabinets.py：LuckyCabinet → ChanceStation、CoinPusherStation、"
        "Neon21Station、PinballStation；room_scene.py:542 target.interact(self)（ArcadeMachine 另走 open_dialogue）；"
        "chance_game.py:37 ChanceGame（start / _resolve / finish；子類別 LuckyWheelGame、HighLowGame）。"))
    header(s, "INHERITANCE · TEMPLATE METHOD", "房間不知道你按 E 的是什麼")
    point(s, 0.6, 1.8, 7.3, "問題", WARN, "幾十種可互動物件：櫃台、NPC、門…", size=24)
    box(s, 2.2, 2.85, 2.6, 0.7, "Station", CYAN)
    s.text(4.95, 2.88, 3.0, 0.65, "interact(scene)", size=20, color=CYAN, font="mono", wrap=False, anchor="m")
    kids = [("PrizeCounter", 0.6), ("MiaoMeow", 2.55), ("LuckyCabinet", 4.5)]
    for name, x in kids:
        box(s, x, 4.15, 1.85, 0.62, name, GRN, size=18)
        s.line(x + 0.92, 4.15, 3.5, 3.55, MAG, 2, tail="tri")
    s.text(6.5, 4.15, 1.6, 0.62, "… 共 13 個", size=18, color=DIM, anchor="m", wrap=False)
    code(s, 0.6, 5.05, 4.6, ["target.interact(self)"], size=CODE, title="room_scene.py")
    panel(s, 5.5, 5.05, 3.0, 2.2, line=YEL)
    s.text(5.65, 5.1, 2.8, 2.1, [[("ChanceGame", {"color": YEL, "bold": True})], "基底類別守住扣費", "與派彩；子類別",
                                     "只寫規則：", [("LuckyWheel · HighLow", {"color": GRN})]], size=20, lh=1.18)
    img(s, "plaza", 8.85, 1.8, 3.9, border=MAG)
    s.text(8.85, 4.85, 3.9, 0.9, ["真實畫面：Prize Plaza", "櫃台 · 夾娃娃 · Lucky Corner"], size=18, color=DIM, lh=1.2)


def s06_minigames():
    s = new("Minigame Contract", note(
        "MinigameScene 抽象契約 + Adapter（組合）+ Registry；新增遊戲需要改什麼（誠實版）。", "0:30", "B",
        "七款遊戲是兩個人分別寫的獨立 package，介面都不一樣。我們定義一個契約 MinigameScene：大廳只會問 get_result()。"
        "每款遊戲用一個 adapter 接上去，例如 NeonBrawlScene 繼承 MinigameScene，但『擁有』一個 BrawlGame 物件，"
        "把它的結果翻譯成大廳看得懂的格式，這是組合，不是繼承。"
        "機台用 MINIGAME_SCENES 這個 registry 找到對應的 Scene 類別。右邊三台機台，進入流程完全相同。"
        "新增一款遊戲：寫一個 adapter、registry 加一行、settings.MACHINES 加一筆；但現在地板的 8 個槽位剛好滿了，第 9 台要先加槽位。",
        "遊戲結束後，Token 怎麼變成 Ticket？",
        "minigame.py:36 MinigameScene（get_reward / get_result、failed）；neon_brawl_scene.py（28 行，全檔）；scenes.py:121 MINIGAME_SCENES；"
        "arcade_layout.py:21 ARCADE_SLOTS（5 牆 + 3 島 = 8 格，第 8 格是劇情用的 BrokenCatCade，arcade_floor.py:124）；"
        "machine.py:270 start_play。截圖：Neon Brawl（media/v02/backup_demo_v02.mp4 11.2 秒）、Cat Maze 與 Starfall（media/minigame_integration.mp4 9 / 14 秒）。",
        "『新增第 8 款』只驗證了 registry 與 layout 程式碼，沒有實際加一台機台測試。"))
    header(s, "ABSTRACTION · ADAPTER · REGISTRY", "換一款遊戲，不用改大廳")
    point(s, 0.6, 1.8, 7.6, "問題", WARN, "7 款遊戲由兩人分開寫，介面都不一樣", size=24)
    box(s, 0.6, 2.75, 3.4, 0.95, "MinigameScene", MAG, sub="get_result()", ssize=18)
    box(s, 0.6, 4.35, 3.4, 0.7, "NeonBrawlScene", GRN)
    box(s, 4.85, 4.35, 2.5, 0.7, "BrawlGame", YEL)
    s.line(2.3, 4.35, 2.3, 3.7, MAG, 2, tail="tri")
    s.line(4.0, 4.7, 4.85, 4.7, YEL, 2, head="diamond")
    s.text(4.05, 4.0, 1.1, 0.4, "owns", size=18, color=YEL, wrap=False, font="mono")
    s.text(4.3, 2.8, 3.4, 1.0, ["繼承契約", "組合遊戲本體"], size=20, color=DIM, lh=1.2)
    code(s, 0.6, 5.3, 7.4, ['MINIGAME_SCENES = {', '    "neon_brawl": NeonBrawlScene, ...}'], size=CODE,
         title="scenes.py（registry）")
    for i, (name, c) in enumerate((("pop_brawl_11.2", GRN), ("pop_maze", CYAN), ("pop_starfall", MAG))):
        img(s, name, 8.45 + i * 0.28, 1.75 + i * 1.32, 4.0, 3.0 * 0.62, border=c)
    s.text(8.45, 6.65, 4.4, 0.45, "三台機台，同一個進入流程", size=18, color=DIM, wrap=False)


def s07_token():
    s = new("One Token", note(
        "封裝與物件協作：一枚 Token 變成 Ticket 的路徑；PlaySession 只結算一次（誠實說明保證範圍）。", "0:30", "A",
        "按下 PLAY，ArcadeMachine 請 PlayerProfile 扣一枚 Token；錢包的欄位是私有的，只能透過 spend_tokens，不夠就回傳 False，什麼都不改。"
        "扣款成功才建立一個 PlaySession，代表這一次付費。遊戲結束回到房間，房間把結果交給 PlaySession 結算，"
        "RewardService 發 Ticket。PlaySession 保證一次付費只會結算或退款一次。"
        "要誠實說：這個保證是在同一次執行裡；如果遊戲中途當掉，已扣的 Token 不會自動退回。",
        "Ticket 變了之後，畫面和存檔怎麼知道？",
        "machine.py:270 start_play；player_profile.py:538 spend_tokens、:571 add_tickets；rewards.py:31 PlaySession（_settled）、:68 settle_result、"
        ":83 refund、:108 RewardService.grant（以類別呼叫）；room_scene.py:327 _end_play。"
        "截圖：media/v02/backup_demo_v02.mp4 44.8 秒（GAME COMPLETE +20 TICKETS，Tokens 49、Tickets 80）。"
        "限制：_settled 只在記憶體；spend_tokens 會立即存檔，付費後、結算前崩潰時 Token 會遺失（不會重複給獎）。"))
    header(s, "ENCAPSULATION · OBJECT COLLABORATION", "一枚 Token 怎麼變成 Ticket")
    steps = [("ArcadeMachine", "start_play()", CYAN), ("PlayerProfile", "spend_tokens(1) → False 就停", YEL),
             ("PlaySession", "代表這一次付費", MAG), ("RoomHub", "pop 後 _end_play()", CYAN),
             ("RewardService", "grant() → add_tickets()", GRN)]
    y = 1.8
    for i, (o, m, c) in enumerate(steps):
        box(s, 0.6, y, 3.3, 0.66, o, c, size=LABEL)
        s.text(4.1, y, 4.7, 0.66, m, size=20, anchor="m", wrap=False, font="mono" if "(" in m else "ui")
        if i:
            s.line(2.25, y - 0.22, 2.25, y, DIM, 2, tail="tri")
        y += 0.88
    panel(s, 0.6, 6.25, 8.0, 0.85, line=YEL)
    s.text(0.8, 6.25, 7.7, 0.85, [[("封裝", {"color": YEL, "bold": True}), "  錢只能經檢查過的方法改；一次付費只結算一次"]],
           size=21, anchor="m", lh=1.1)
    img(s, "game_complete", 8.95, 1.8, 3.8, border=GRN)
    s.text(8.95, 4.75, 3.8, 1.4, ["真實畫面", "Token 50→49", "Ticket 60→80"], size=20, color=DIM, lh=1.25)
    s.text(8.95, 6.25, 3.8, 0.85, "崩潰後不自動退款（見備用頁）", size=18, color=WARN, anchor="m", lh=1.15)


def s08_observer():
    s = new("Observer", note(
        "Observer 與事件：資料改一次，HUD、存檔、任務各自更新；遊戲事件經 LocalSession 派送給故事系統。", "0:25", "A",
        "Ticket 一改，HUD 要跳數字、存檔要寫、任務要前進。但 PlayerProfile 不應該認識這些物件。"
        "所以 PlayerProfile 只維護一份訂閱者清單，資料改變時通知所有人；HUD、ProfileManager、QuestManager 各自訂閱。"
        "遊戲裡的事件，例如找到秘密道具，也是丟給 LocalSession 派送，故事系統只是其中一個聽眾。"
        "限制：通知是同步的，事件類型是字串。",
        "任務本身又是怎麼定義的？",
        "player_profile.py:814 subscribe、:822 subscribe_save、:828 batch()、:845 _notify(ProfileChange)；hud.py:76 profile.subscribe；"
        "profile_manager.py:198 subscribe_save；quests.py:448–449 subscribe_events / subscribe、:451 session.add_listener；"
        "local_session.py:37 EVENT_HANDLERS、:118 dispatch。截圖：同 p.7 畫面的右下角（HUD 與任務追蹤）。"))
    header(s, "OBSERVER · EVENT-DRIVEN", "改一次資料，大家自動知道")
    point(s, 0.6, 1.8, 7.7, "問題", WARN, "Ticket 改了，HUD、存檔、任務都要更新", size=24)
    box(s, 0.6, 3.15, 3.0, 0.8, "PlayerProfile", YEL)
    s.text(0.6, 4.05, 3.0, 0.5, "_notify(change)", size=19, color=YEL, font="mono", wrap=False, align="c")
    for i, (name, what) in enumerate((("HUD", "數字跳動"), ("ProfileManager", "自動存檔"), ("QuestManager", "任務前進"))):
        y = 2.55 + i * 0.95
        box(s, 4.6, y, 2.9, 0.72, name, GRN, size=19)
        s.text(7.65, y, 1.4, 0.72, what, size=20, anchor="m", wrap=False)
        s.line(3.6, 3.55, 4.6, y + 0.36, GRN, 2, tail="tri")
    code(s, 0.6, 5.45, 8.2, ["for callback in list(self._listeners):", "    callback(change)"], size=CODE,
         title="player_profile.py  _notify()")
    img(s, crop("game_complete", (0.5, 0.62, 1.0, 1.0), "hud_quest"), 9.2, 1.8, 3.55, 3.55 * 0.57, border=GRN)
    s.text(9.2, 4.65, 3.55, 1.0, ["同一畫面：", "Tickets 080 · 任務 1/3"], size=19, color=DIM, lh=1.2)
    panel(s, 9.2, 5.6, 3.55, 1.45, line=DIM)
    s.text(9.35, 5.65, 3.3, 1.35, ["遊戲事件也一樣：", "LocalSession.dispatch", "→ 故事系統收聽"], size=18, lh=1.2)


def s09_story():
    s = new("Data-driven Story", note(
        "Quest / Trial 以資料表描述；Trial 用 registry 對應 Scene；QuestManager 依 trigger 判斷完成。", "0:25", "A",
        "主線有三章、三個密室和終章，而且一直在加內容。所以我們把它們寫成資料：每個任務是一筆 QuestDef，每個密室是一筆 TrialDef，"
        "都是不可變的 dataclass。QuestManager 讀這些資料，聽事件，判斷條件有沒有達成。"
        "密室要開哪個畫面，用 TRIAL_SCENES 這個 registry，跟小遊戲同一種做法。右邊的終端機畫面，就是直接從 TRIALS 資料畫出來的。",
        "密室 Trial 02 是重用程式碼最好的例子，交給 B。",
        "quests.py:86 QuestDef、:237 TrialDef、TRIALS、:426 QuestManager、:985 _met（依 trigger 種類判斷；仍是 if 鏈）；"
        "legacy_terminal.py:51 TRIAL_SCENES；story.py:394 StoryDirector（由 RoomHub 建立，room_scene.py:842）。"
        "截圖：media/story_finale.mp4 37 秒（ARCADE LEGACY SYSTEM，未解鎖狀態，無劇透）。"))
    header(s, "DATA-DRIVEN DESIGN", "任務與密室寫成資料表")
    point(s, 0.6, 1.8, 7.7, "問題", WARN, "主線、密室、終章：內容一直增加", size=24)
    code(s, 0.6, 2.85, 7.9, ['TRIALS = (', '  TrialDef("trial_01", 1, "THE GOLDEN AGE", 1, ...),',
                             '  TrialDef("trial_02", 2, "THE UNBEATEN RECORD", 2),', '  ...)'], size=18,
         title="quests.py（frozen dataclass）")
    code(s, 0.6, 4.75, 7.9, ['TRIAL_SCENES = {', '    "trial_02": TournamentHallScene, ...}'], size=CODE,
         title="legacy_terminal.py（registry）")
    point(s, 0.6, 6.35, 8.0, "好處", GRN, "加內容＝加一筆資料", size=24)
    img(s, "legacy", 8.9, 1.8, 3.85, border=CYAN)
    s.text(8.9, 4.8, 3.85, 1.0, ["真實畫面：終端機", "清單由 TRIALS 資料產生"], size=18, color=DIM, lh=1.2)


def s10_trial02():
    s = new("Trial 02 Reuse", note(
        "跨 package、跨組員重用：Trial 02 以子類別擴充 Neon Brawl。", "0:30（影片 11 秒，邊播邊講）", "B",
        "Neon Brawl 是我寫的格鬥遊戲。A 做密室 Trial 02 時需要一場錦標賽，他沒有複製我的程式，而是繼承它："
        "TournamentBrawl 繼承 BrawlGame，從自己的選角畫面開始；TournamentBout 繼承 Campaign，只生一個對手，而且不發 Ticket；"
        "TournamentFighter 會防禦；TournamentRenderer 只改血條。四個類別都只覆寫需要不同的方法，其他戰鬥規則直接沿用。"
        "從 git 紀錄看，A 沒有修改 neon_brawl 的遊戲邏輯。",
        "Puzzle Maze 也是同樣的多型思路。",
        "arcade_lobby/unbeaten_bout.py:82 TournamentFighter(EnemyFighter)（damage / tick / think 覆寫）、:192 TournamentBout(Campaign)（spawn、tickets=0、update）、"
        ":247 TournamentRenderer(Renderer)（hud）、:285 TournamentBrawl(BrawlGame)（begin、handle_event）。"
        "git：neon_brawl/model.py 14 個 commit 全為 nora950817；YongYi-123 在 neon_brawl/ 只有 2 個 commit（測試清理、移除未用 import）。"
        "影片：media/v02/trial02_bout_fast.mp4（2 倍速；原片 trial02_bout.mp4 22 秒，bot 以真實按鍵打完 ROUND 01）。",
        "A / B 分工為 git 推論（unbeaten_* 為 YongYi-123、neon_brawl 為 nora950817），請兩位確認。"))
    header(s, "INHERITANCE · CROSS-PACKAGE REUSE", "密室 Trial 02 直接繼承 Neon Brawl")
    point(s, 0.6, 1.8, 7.9, "問題", WARN, "密室需要格鬥賽，引擎是另一位組員寫的", size=24)
    rows = [("BrawlGame", "TournamentBrawl", "自己的選角開場"), ("Campaign", "TournamentBout", "spawn()、不發票"),
            ("EnemyFighter", "TournamentFighter", "damage() 防禦"), ("Renderer", "TournamentRenderer", "hud() 對戰血條")]
    s.text(0.6, 2.72, 2.6, 0.4, "neon_brawl（B）", size=18, color=YEL, wrap=False, bold=True)
    s.text(3.55, 2.72, 3.0, 0.4, "Trial 02（A）", size=18, color=GRN, wrap=False, bold=True)
    y = 3.15
    for base, sub, what in rows:
        box(s, 0.6, y, 2.5, 0.62, base, YEL, size=18)
        s.line(3.1, y + 0.31, 3.55, y + 0.31, MAG, 2, head="tri")
        box(s, 3.55, y, 2.95, 0.62, sub, GRN, size=18)
        s.text(6.65, y, 2.0, 0.62, what, size=18, anchor="m", lh=1.05)
        y += 0.76
    point(s, 0.6, 6.35, 8.2, "好處", GRN, "只覆寫不同的部分，戰鬥規則全部沿用", size=24)
    vid(s, "v02/trial02_bout_fast.mp4", 3.0, 8.95, 1.8, 3.8, border=MAG)
    s.text(8.95, 4.75, 3.8, 1.0, ["真實錄影（2×）：", "Trial 02 ROUND 01"], size=18, color=DIM, lh=1.2)


def s11_enemies():
    s = new("Enemy Polymorphism", note(
        "Puzzle Maze 敵人：同一個 attack() 呼叫，不同子類別覆寫 receive_damage()，反應不同。", "0:30（影片 11.5 秒，邊播邊講）", "B",
        "Puzzle Maze 有十幾種敵人。戰鬥系統攻擊時，只對每個被打到的敵人呼叫 receive_damage，不需要知道它是誰。"
        "影片裡同一把劍：史萊姆和守衛扣血；裝甲甲蟲從正面被打會擋下來，血量不變。"
        "因為 ArmoredBeetle 覆寫了 receive_damage：從正面用劍攻擊就回傳 False，其他情況交給 super()。"
        "敵人物件則是依房間資料的 type，從 ENEMIES 這個 registry 建立。",
        "除了敵人，Puzzle Maze 的機關與存檔也是物件設計。",
        "puzzle_maze/combat.py:11 Enemy（receive_damage / special_update / interval / capture）、:39 Slime、:42 Bat、:48 Guardian、"
        ":53 ENEMIES、:63 ENEMIES[d['type']](d)、:120 attack → e.receive_damage(...,\"sword\",p)；enemies.py:41 ArmoredBeetle.receive_damage、"
        ":78 AncientGolem（phase 屬性）；:127 ENEMIES.update(...)。影片：media/v02/enemy_polymorphism.mp4（原速；字幕由錄影腳本依真實遊戲狀態寫入："
        "slime 2→1 hit、guardian 4→3 hit、armored_beetle 3→3 shield）。限制：combat.py:239 仍有依 kind 的特例判斷。",
        "投影片上的 ArmoredBeetle 程式為簡化節錄（原始碼為單行寫法）。"))
    header(s, "POLYMORPHISM · METHOD OVERRIDING", "同一次攻擊，不同敵人不同反應")
    point(s, 0.6, 1.8, 7.6, "問題", WARN, "十幾種敵人，戰鬥系統不能每種都寫特例", size=24)
    code(s, 0.6, 2.8, 7.7, ["for e in self.enemies:  # CombatManager", "    e.receive_damage(self, dmg, \"sword\", p)"],
         size=CODE)
    code(s, 0.6, 4.25, 7.7, ["class ArmoredBeetle(Guardian):", "    def receive_damage(self, m, n, kind, src):",
                             "        if kind == \"sword\" and front(src):", "            return False   # SHIELD",
                             "        return super().receive_damage(...)"], size=CODE, title="enemies.py（簡化節錄）")
    vid(s, "v02/enemy_polymorphism.mp4", 9.0, 8.5, 1.8, 4.35, border=YEL)
    s.text(8.5, 5.15, 4.35, 1.1, ["真實錄影：Slime 2→1、", "Guardian 4→3、Beetle 3→3"], size=19, color=DIM, lh=1.2)
    s.text(8.5, 6.3, 4.35, 0.8, "字幕依遊戲實際狀態產生", size=18, color=DIM, lh=1.1)


def s12_puzzle():
    s = new("Puzzle Maze Objects", note(
        "Puzzle Maze 的物件組合：機關物件、狀態快照、關卡驗證器。", "0:25", "B",
        "Puzzle Maze 的關卡是資料：每個房間的機關，例如門、壓板、開關、箱子、寶箱，從資料建立成 PuzzleObject 子類別，一共 28 種，"
        "由 PuzzleManager 組合管理。門只看它 requires 的其他機關有沒有啟動。"
        "存檔時每個物件用 capture() 交出自己的狀態，子類別先呼叫 super().capture() 再加上自己的欄位。"
        "內容那麼多，我們寫了驗證器在測試裡檢查每個房間：出口落點能不能走、寶箱有沒有觸發條件、flag 有沒有來源。",
        "接下來直接看 Demo。",
        "puzzle_maze/puzzles.py:43 PuzzleObject（直接子類別 28 個）、:103 PuzzleManager(CollisionManager)、:170 Door requires 判斷；"
        "combat.py:36 capture、enemies.py:57 dict(super().capture(), ...)；session.py:38 capture / :46 restore / :244 validate_snapshot；"
        "integrity.py:14 DungeonIntegrityValidator、dependencies.py PuzzleDependencyValidator / ChestValidator。"
        "限制：PuzzleManager.update 仍以 isinstance 分派部分機關（備用頁 Limitations）。截圖：media/puzzle_maze.mp4 12 秒（BOOTS TRIAL 房）。"))
    header(s, "COMPOSITION · VALIDATION", "Puzzle Maze：關卡是資料，物件管自己的狀態")
    items = [("28 種機關物件", "門、壓板、箱子…由資料建立", CYAN),
             ("組合管理", "PuzzleManager 擁有全部機關", MAG),
             ("capture()", "super().capture() 再加欄位", YEL),
             ("驗證器", "測試檢查出口、寶箱、flag", GRN)]
    y = 1.85
    for t, d_, c in items:
        panel(s, 0.6, y, 7.9, 1.1, line=c)
        s.text(0.85, y, 2.65, 1.1, t, size=22, bold=True, color=c, anchor="m", lh=1.1)
        s.text(3.55, y, 4.85, 1.1, d_, size=21, anchor="m", lh=1.15)
        y += 1.25
    img(s, "pm_room2", 8.85, 1.8, 3.9, border=YEL)
    s.text(8.85, 4.8, 3.9, 1.0, ["真實畫面：BOOTS TRIAL", "箱子 · 壓板 · 守衛 · 甲蟲"], size=18, color=DIM, lh=1.2)
    s.text(8.85, 6.05, 3.9, 1.0, "仍有部分 isinstance 判斷（見限制）", size=18, color=WARN, lh=1.15)


def s13_demo():
    s = new("Live Demo", note(
        "Live Demo：一枚 Token 的完整旅程（Token → 遊玩 → Ticket → 商店 → 背包），每一步對應一個前面講過的設計。",
        "0:05 + Demo 1:55", "A 操作 / B 旁白",
        "D1（0:10）從 HOME 走到 ARCADE：場景切換。\n"
        "D2（0:10）Neon Brawl 機台按 E → PLAY：Token 50 → 49，PlaySession 建立。\n"
        "D3（0:45）Enter 三次（標題、選角、操作說明）→ 打約 25 秒（方向鍵移動、J 攻擊、I 閃避；血太低就閃）→ 若出現 CHECKPOINT 按 Enter 繼續 → "
        "ESC → 下、下 → Enter（END RUN / RETURN）。\n"
        "D4（0:15）回到大廳：GAME COMPLETE +N TICKETS、右下 Tickets 增加、任務 0/3 → 1/3（Observer）。\n"
        "D5（0:25）走到 Prize Plaza → PRIZE COUNTER → Free Play Coupon，E、E：Tickets -12（封裝：買不起時什麼都不會變）。\n"
        "D6（0:10）按 I 開背包：Free Play Coupon ×1（Inventory），ESC 關閉。\n"
        "旁白重點：每一步只用一句話對應前面的頁碼，不要重講。",
        "Demo 結束回到簡報第 14 頁。",
        "實測（2026-12-06，bot 以真實按鍵、拋棄式存檔，scripts/clips_v02.py demo_v02）：Tokens 50→49；打 25 秒 score 3625、+20 Tickets（60→80）；"
        "任務 0/3→1/3；買 Coupon 80→68；背包開啟。另量測（measure_rewards.py）：Neon Brawl 20 秒 +15、30 秒 +24；Cat Maze 30 秒 +2、45 秒 +8；"
        "Starfall 60 秒 +2；Cat Volleyball 需打完整場才有獎勵。現場獲得的 Ticket 數依操作而不同。"
        "備案：備用頁 Backup Demo（media/v02/backup_demo_v02.mp4，73.5 秒，同路線 bot 錄影）。",
        "人工彩排與計時；確認 bot 打 25 秒時血量曾降到 10/140，真人要記得閃避；確認報告用電腦的存檔設定（Token 50、Ticket 60、任務 0/3）。"))
    header(s, "LIVE DEMO", "Demo：一枚 Token 的完整旅程（約 1:55）")
    rows = [("D1", "HOME → ARCADE", "Scene Stack", "p.4", CYAN), ("D2", "Neon Brawl 投幣：Token 50→49", "封裝", "p.7", YEL),
            ("D3", "打 25 秒 → ESC → END RUN", "Adapter", "p.6", MAG), ("D4", "+N Tickets · 任務 1/3", "Observer", "p.8", GRN),
            ("D5", "Prize Plaza 買 Coupon -12", "封裝", "p.7", YEL), ("D6", "按 I：背包裡多一張 Coupon", "Inventory", "", CYAN)]
    y = 1.8
    for d_, what, concept, pg, c in rows:
        panel(s, 0.6, y, 12.15, 0.78, line=c)
        s.text(0.8, y, 0.8, 0.78, d_, size=24, bold=True, color=c, anchor="m", font="mono", wrap=False)
        s.text(1.75, y, 6.9, 0.78, what, size=24, anchor="m", wrap=False)
        s.text(8.75, y, 2.9, 0.78, concept, size=22, color=c, bold=True, anchor="m", wrap=False)
        s.text(11.6, y, 1.0, 0.78, pg, size=18, color=DIM, anchor="m", align="r", wrap=False, font="mono")
        y += 0.88
    s.text(0.6, 7.0, 12.1, 0.4, "現場失敗 → 備用頁 Backup Demo（同路線真實錄影）", size=18, color=DIM, wrap=False)


def s14_quality():
    s = new("Quality & Limits", note(
        "工程品質與誠實的限制。", "0:20", "B",
        "我們有 346 個自動化測試，全部通過；另外有 bot 用真實按鍵跑完主線和終章。存檔先寫暫存檔再替換，避免寫到一半當掉；"
        "也有存檔鎖和自己的例外階層。也要誠實說還不夠好的地方：PlayerProfile 太大、事件是字串、Puzzle Maze 的管理器還有 isinstance 判斷，"
        "還有前面說的崩潰時不會自動退款。測試以回歸和煙霧測試為主，通過不代表沒有 bug。",
        "最後是分工與結論。",
        "run_tests.py（2026-12-06：arcade_lobby 232 + 各 package 114 = 346，89 秒，ALL PASSED）；verify_finale.py 22/22（2026-12-05，前置進度以狀態設定）；"
        "save_io.py:11 write_json_atomic；save_lock.py SaveLock / SaveLockedError；profile_manager.py:39 ProfileError 階層。"
        "限制：player_profile.py 約 1,000 行；local_session.py EVENT_HANDLERS 字串；puzzles.py PuzzleManager.update isinstance；"
        "rewards.py settle 與 settle_result 各自實作守衛；retro_racer_scene.py 以 sys.modules 載入。"))
    header(s, "TESTING · ROBUSTNESS · LIMITS", "它真的能動嗎？還有哪些不夠好")
    left = [("346", "個自動化測試全數通過", GRN), ("22/22", "終章 bot 以真實按鍵驗證", CYAN), ("atomic", "存檔：暫存檔 + os.replace", YEL)]
    y = 1.85
    for big, t, c in left:
        s.text(0.6, y, 2.4, 0.9, big, size=34, bold=True, color=c, font="mono", wrap=False, anchor="m")
        s.text(3.05, y, 3.4, 0.9, t, size=21, anchor="m", lh=1.15)
        y += 1.1
    s.text(0.6, 5.3, 6.0, 1.5, ["測試以回歸 / 煙霧為主；", "通過 ≠ 沒有 bug"], size=21, color=DIM, lh=1.25)
    panel(s, 6.8, 1.8, 5.95, 5.25, line=WARN)
    s.text(7.05, 1.9, 5.6, 0.5, "已知限制", size=24, bold=True, color=WARN, wrap=False)
    s.text(7.05, 2.55, 5.55, 4.4, ["PlayerProfile 約 1,000 行", "事件類型是字串", "PuzzleManager 仍有 isinstance",
                                   "崩潰時已扣 Token 不退", "沒有使用 abc / Protocol"], size=22, lh=1.25, after=10)


def s15_team():
    s = new("Team & Conclusion", note(
        "兩人分工、跨組員接點、結論、AI 使用揭露。", "0:20", "A + B",
        "A 負責大廳平台、經濟、存檔、故事與密室；B 負責 Puzzle Maze、Neon Brawl、Cat Territory 和大部分 adapter。"
        "兩個人的程式在三個地方接起來：MinigameScene 契約、事件系統、還有 Trial 02 繼承 Neon Brawl。"
        "我們最大的收穫是：把契約放在對的位置，兩個人的程式才接得起來。AI 工具的使用方式（待填）。謝謝大家。",
        "進入 Q&A（備用頁從第 16 頁開始）。",
        "docs/presentation/TEAM_CONTRIBUTIONS.md（依 git 紀錄推得，未經兩位確認）；git shortlog：YongYi-123 382、nora950817 239、Codex 16（Trial 03，2026-12-04）。",
        "分工內容、姓名、AI 揭露文字都必須由兩位確認後再填。"))
    header(s, "TEAM · CONCLUSION", "兩個人的程式，在契約上接起來")
    panel(s, 0.6, 1.8, 5.95, 2.6, line=CYAN)
    s.text(0.85, 1.9, 5.6, 2.45, [[("A  [姓名]", {"color": CYAN, "bold": True})], "大廳平台、Scene、經濟、存檔",
                                   "Quest / Story / Trial / Finale"], size=22, lh=1.3)
    panel(s, 6.8, 1.8, 5.95, 2.6, line=MAG)
    s.text(7.05, 1.9, 5.6, 2.45, [[("B  [姓名]", {"color": MAG, "bold": True})], "Puzzle Maze、Neon Brawl",
                                   "Cat Territory、多數 adapter"], size=22, lh=1.3)
    s.text(0.6, 4.55, 12.1, 0.5, "接點：MinigameScene 契約 · 事件系統 · Trial 02 繼承 Neon Brawl", size=22, color=YEL,
           wrap=False, bold=True)
    s.rect(0.6, 5.3, 12.15, 0.95, fill=PANEL2, line=GRN, lw=1.8, radius=0.09)
    s.text(0.6, 5.3, 12.15, 0.95, "把契約放在對的位置，兩個人的程式才接得起來", size=28, bold=True, align="c", anchor="m",
           wrap=False)
    s.text(0.6, 6.45, 12.1, 0.5, "分工依 git 紀錄整理（待確認）· AI 工具使用：[待填]", size=18, color=DIM, wrap=False)


# ================================================================================================= BACKUP
def bk(title, kicker, purpose, src, answer):
    s = new(title, bnote(purpose, src, answer), backup=True)
    header(s, "Q&A BACKUP  ·  " + kicker, title, backup=True)
    return s


def b_class():
    s = bk("Class Diagram（核心）", "UML", "被問到類別關係時。",
           "game.py:61；scene_base.py:11/42；room_scene.py:107 BaseRoomScene、:824 RoomHub、:842 StoryDirector；minigame.py:36；"
           "neon_brawl_scene.py；rewards.py:31/108；player_profile.py；inventory.py",
           "實線空心三角＝繼承；實心菱形＝組合（擁有、生命週期相同）；空心菱形＝聚合；箭頭＝關聯／呼叫。"
           "PlaySession 只『參考』PlayerProfile（關聯），不擁有；Inventory 由 PlayerProfile 擁有，Inventory.on_change 是回呼（依賴）。"
           "RewardService 以類別方法呼叫，是無狀態服務。")

    def c(x, y, w, name, color, members=()):
        h = 0.55 + 0.33 * len(members)
        panel(s, x, y, w, h, line=color)
        s.text(x, y + 0.06, w, 0.42, name, size=19, bold=True, color=color, align="c", font="mono", wrap=False)
        if members:
            s.text(x + 0.12, y + 0.5, w - 0.2, h - 0.5, list(members), size=17, color=TXT, font="mono", wrap=False, lh=1.2)
        return h
    c(0.6, 1.8, 2.0, "Game", CYAN)
    c(3.3, 1.8, 2.9, "SceneManager", CYAN, ["push / pop / replace"])
    s.line(2.6, 2.1, 3.3, 2.1, CYAN, 2, head="diamond")
    c(3.3, 3.25, 2.9, "BaseScene", MAG, ["update / draw", "on_resume"])
    s.line(4.75, 2.68, 4.75, 3.25, CYAN, 2, head="open")
    s.text(4.85, 2.75, 1.5, 0.35, "stack of", size=18, color=DIM, wrap=False)
    c(0.6, 5.0, 2.6, "BaseRoomScene", GRN)
    c(3.4, 5.0, 2.6, "MinigameScene", GRN, ["get_result()"])
    c(6.2, 5.0, 2.4, "CineScene", GRN)
    for x in (1.9, 4.7, 7.4):
        s.line(x, 5.0, 4.75, 4.43, MAG, 2, tail="tri")
    c(3.4, 6.45, 2.6, "NeonBrawlScene", GRN)
    s.line(4.7, 6.45, 4.7, 5.88, MAG, 2, tail="tri")
    c(6.6, 6.45, 2.0, "BrawlGame", YEL)
    s.line(6.0, 6.7, 6.6, 6.7, YEL, 2, head="diamond")
    c(9.0, 1.8, 3.7, "RoomHub", CYAN, ["rooms, story"])
    c(9.0, 3.25, 3.7, "PlayerProfile", YEL, ["_tokens, _tickets", "subscribe(cb)"])
    c(9.0, 5.0, 3.7, "PlaySession", MAG, ["profile, _settled"])
    s.line(10.85, 5.0, 10.85, 4.53, DIM, 2, tail="open")
    s.text(10.95, 4.6, 1.8, 0.35, "uses", size=18, color=DIM, wrap=False)
    c(9.0, 6.45, 3.7, "Inventory", GRN)
    s.line(12.75, 3.9, 12.75, 6.7, YEL, 2, head="diamond", tail="open")


def b_stations():
    s = bk("Station & Interactive Objects", "INHERITANCE", "被問到互動物件的繼承階層時。",
           "room.py:101 Prop；stations.py:26 Station；lucky_cabinets.py；chance_game.py；lucky_wheel.py:26；high_low.py:30；"
           "machine.py:216 ArcadeMachine(AnimatedSprite)；finale_flow.py:45 EntranceDoor",
           "Prop 是可深度排序、可碰撞、會發光的家具；Station 加上 [E] 提示與 interact()。"
           "ArcadeMachine 不繼承 Station（繼承 AnimatedSprite），房間對它另走 open_dialogue；這是一個不一致之處。"
           "ChanceGame：start() 只從 IDLE 扣一次費、_resolve() 只付一次、finish() 離開時結算未完成的回合。")
    box(s, 0.6, 1.8, 2.4, 0.65, "Prop", DIM)
    box(s, 0.6, 2.85, 2.4, 0.65, "Station", CYAN)
    s.line(1.8, 2.85, 1.8, 2.45, MAG, 2, tail="tri")
    kids = ["DailyBoard", "PrizeCounter", "MiaoMeow", "ClawStation", "CapsuleStation", "MagazineStation",
            "VendingMachine", "ShowcaseStation", "EntranceDoor", "BrokenCatCade", "Seat", "LuckyCabinet", "…"]
    for i, k in enumerate(kids):
        x, y = 3.4 + (i % 3) * 3.15, 1.8 + (i // 3) * 0.75
        box(s, x, y, 2.95, 0.58, k, GRN if k != "LuckyCabinet" else YEL, size=18)
    s.text(0.6, 5.65, 12.3, 0.5, "LuckyCabinet → ChanceStation · CoinPusherStation · Neon21Station · PinballStation", size=19,
           color=YEL, wrap=False, font="mono")
    s.text(0.6, 6.2, 12.1, 0.9, "ChanceGame（Template Method）：start() / _resolve() / finish() 在基底類別；LuckyWheelGame、HighLowGame 只寫 _begin()、_settle_unfinished()",
           size=19, lh=1.2)


def b_observer():
    s = bk("Observer Implementation", "OBSERVER", "被問到 Observer 怎麼實作、有幾條通知管道時。",
           "player_profile.py:334 subscribe_events、:814 subscribe、:822 subscribe_save、:828 batch、:845 _notify；local_session.py:118 dispatch、:130 add_listener；"
           "quests.py:448-451；hud.py:76；profile_manager.py:198",
           "共四條管道：ProfileChange（數值變化）、profile 事件（game_played 等）、存檔請求、LocalSession 的遊戲事件。"
           "全部同步呼叫；_notify 沒有 try/except 包住回呼；batch() 只把多次存檔合成一次，不是交易（沒有 rollback）。")
    code(s, 0.6, 1.8, 7.5, ["def _notify(self, field, delta, value):", "    change = ProfileChange(field, delta, value)",
                            "    for callback in list(self._listeners):", "        callback(change)", "    self._dirty = True",
                            "    if self._batch_depth == 0:", "        self._request_save()"], size=19,
         title="player_profile.py")
    rows = [("subscribe()", "ProfileChange → HUD、Quest"), ("subscribe_save()", "→ ProfileManager 寫檔"),
            ("subscribe_events()", "game_played → Quest"), ("add_listener()", "GameEvent → Quest（劇情）")]
    y = 1.8
    for a, b_ in rows:
        s.text(8.2, y, 4.6, 0.45, a, size=19, color=CYAN, font="mono", wrap=False, bold=True)
        s.text(8.2, y + 0.45, 4.6, 0.5, b_, size=19, wrap=False)
        y += 1.1
    s.text(0.6, 5.3, 12.1, 1.6, ["同步呼叫；事件類型是字串；回呼例外不會被吞掉。", "batch()：多個變更只存一次檔，但不是交易（沒有 rollback）。"],
           size=20, color=DIM, lh=1.3)


def b_settlement():
    s = bk("Reward Settlement（保證範圍）", "PLAYSESSION", "被問到『只結算一次』保證到什麼程度時。",
           "rewards.py:31 PlaySession、:48 settle、:68 settle_result、:83 refund；room_scene.py:288 on_resume、:301 on_quit、:327 _end_play；"
           "machine.py:270 start_play；save_io.py write_json_atomic",
           "保證：同一次執行中，一個 PlaySession 只會 settle 或 refund 一次（_settled 旗標；_end_play 先清 active_play）。"
           "關視窗（on_quit）時：遊戲已開始就結算、還在轉場就退款。"
           "不保證：_settled 不存檔；付費後、結算前程式崩潰，Token 已存檔扣掉、不會退回（不會重複給獎）。"
           "原子寫檔只防『半個檔案』，不防邏輯上的重複。settle() 與 settle_result() 各自實作同一個守衛，是重複程式碼。")
    code(s, 0.6, 1.8, 6.6, ["def settle_result(self, player_result):", "    if self._settled:", "        return None",
                            "    self._settled = True", "    with self.profile.batch():", "        ...  # record + grant",
                            "    return player_result"], size=19, title="rewards.py")
    rows = [("○ 保證", "同一次執行：一次付費只結算或退款一次", GRN), ("○ 關視窗", "已開始就結算；轉場中就退款", GRN),
            ("× 不保證", "付費後崩潰：Token 不會自動退回", WARN), ("× 不是交易", "batch() 只合併存檔，沒有 rollback", WARN)]
    y = 1.8
    for a, b_, c in rows:
        panel(s, 7.5, y, 5.25, 1.15, line=c)
        s.text(7.7, y + 0.05, 5.0, 0.45, a, size=20, color=c, bold=True, wrap=False)
        s.text(7.7, y + 0.52, 5.0, 0.6, b_, size=18, wrap=False)
        y += 1.3


def b_algorithms():
    s = bk("Algorithms（課堂演算法）", "BFS · BACKTRACKING · STATE-SPACE BFS", "被問到演算法時；正式報告只帶過。",
           "neon_cat_maze/pathing.py:7 distance_field；cat_territory/solver.py:6 TerritorySolver.solutions；puzzle_maze/solver.py:5 solve_boxes；"
           "miao_meow.py:252 find_path（Dijkstra / heapq）；retro_racer/tracks.py:9 bisect_right。小圖由 scripts/algo_data.py 呼叫真實函式產生（小例子，非遊戲關卡）。",
           "BFS 距離場：從目標做一次 BFS，機器人走向步數更小的格子；以 (maze, target) 快取。"
           "回溯：逐列放貓，欄 / 色區 / 相鄰衝突就退回；limit=2 找到第二個解就停，用來驗證唯一解。"
           "狀態空間 BFS：狀態 = (玩家可達區域代表格, 箱子集合)，剪掉推進死角的狀態。沒有做複雜度分析。")
    heads = [("Neon Cat Maze", "BFS 距離場", CYAN, "bfs_demo.mp4", 9.5), ("Cat Territory", "回溯 + 唯一解", MAG, "cat_territory.mp4", 6.0),
             ("Puzzle Maze", "狀態空間 BFS", YEL, "puzzle_maze.mp4", 8.5)]
    for i, (t, sub, c, clip, pt) in enumerate(heads):
        x = 0.6 + i * 4.1
        panel(s, x, 1.8, 3.95, 5.25, line=c)
        s.text(x + 0.2, 1.9, 3.6, 0.5, t, size=22, bold=True, color=c, wrap=False)
        s.text(x + 0.2, 2.42, 3.6, 0.45, sub, size=20, wrap=False)
        vid(s, clip, pt, x + 0.45, 3.0, 3.05, border=c)
    rows, target, field = algo_data.bfs_field()
    regions, sol = algo_data.territory()
    tiles, room, path = algo_data.sokoban()
    s.text(0.8, 5.5, 3.6, 1.4, ["數字＝到目標步數", "（真實 distance_field）"], size=18, color=DIM, lh=1.2)
    s.text(4.9, 5.5, 3.6, 1.4, ["solutions(limit=2)", "5×5 例子：恰 1 解"], size=18, color=DIM, lh=1.2)
    s.text(9.0, 5.5, 3.6, 1.4, ["solve_boxes()", f"例子：{len(path)} 次推動"], size=18, color=DIM, lh=1.2)


def b_code_solvers():
    s = bk("Solver Code", "ALGORITHMS", "被問到演算法程式時。",
           "puzzle_maze/solver.py:5；cat_territory/solver.py:6", "左：狀態空間 BFS（deque、seen 集合、死角剪枝）。右：回溯（找到 limit 個解就停）。")
    code(s, 0.5, 1.8, 6.35, ["queue = deque([(start, boxes, [])])", "while queue:", "    player, stones, path = queue.popleft()",
                             "    if goals <= stones:", "        return path", "    for push in pushes(player, stones):",
                             "        if dead_corner(push): continue", "        state = (region_id, new_stones)",
                             "        if state in seen: continue", "        seen.add(state)", "        queue.append(...)"],
         size=18, title="puzzle_maze/solver.py（簡化）")
    code(s, 6.95, 1.8, 5.9, ["def visit(row, cols, colors, chosen):", "    if len(found) >= limit:", "        return",
                             "    if row == size:", "        found.append(tuple(chosen))", "        return",
                             "    for col in range(size):", "        if conflict(row, col): continue",
                             "        visit(row + 1, ...)"], size=18, title="cat_territory/solver.py（簡化）")


def b_puzzle_arch():
    s = bk("Puzzle Maze Architecture", "PUZZLE MAZE", "被問到 Puzzle Maze 內部架構（B 的主要作品）時。",
           "puzzle_maze/session.py:15 GameSession（save_extension / load_extension 等擴充點）、dungeon.py:9 DungeonSession(GameSession)；"
           "puzzles.py:43 PuzzleObject、:103 PuzzleManager(CollisionManager)；combat.py:56 CombatManager；core.py TileMap / CollisionManager / Camera；"
           "migration*.py；integrity.py；dependencies.py；miao_adapter.py（重用大廳 Miao 的像素，不改素材）",
           "GameSession 持有 rooms、PuzzleManager、CombatManager（組合）；DungeonSession 繼承它加上炸彈、拾取等。"
           "存檔：capture() / restore() 與 validate_snapshot 驗證讀入的資料；舊版存檔以 migration 模組升級。"
           "限制：PuzzleManager.update 以 isinstance 分派部分機關；程式風格多為單行，可讀性待加強。")
    box(s, 0.6, 1.8, 3.4, 0.7, "GameSession", CYAN)
    box(s, 0.6, 3.0, 3.4, 0.7, "DungeonSession", GRN)
    s.line(2.3, 3.0, 2.3, 2.5, MAG, 2, tail="tri")
    for i, (n, c) in enumerate((("RoomManager", DIM), ("PuzzleManager", YEL), ("CombatManager", MAG), ("Player", CYAN))):
        box(s, 4.8 + (i % 2) * 4.0, 1.8 + (i // 2) * 1.0, 3.7, 0.7, n, c, size=19)
    s.line(4.0, 2.15, 4.8, 2.15, CYAN, 2, head="diamond")
    rows = [("PuzzleObject × 28", "Door · PressurePlate · Switch · Chest · PushableBox …"),
            ("Enemy × 12 種", "ENEMIES registry：type 字串 → 類別"),
            ("capture / restore", "物件與敵人各自交出狀態；載入時 validate_snapshot"),
            ("Validators", "DungeonIntegrity · PuzzleDependency · Chest · Door")]
    y = 4.1
    for a, b_ in rows:
        s.text(0.6, y, 3.7, 0.6, a, size=20, color=YEL, bold=True, font="mono", wrap=False)
        s.text(4.4, y, 8.4, 0.6, b_, size=19, wrap=False)
        y += 0.72


def b_story():
    s = bk("Story & Finale Architecture", "STORY · CUTSCENE ENGINE", "被問到劇情系統、終章怎麼做時（不談劇情內容）。",
           "local_session.py:37/118；quests.py:426 QuestManager（handle :857、_met :985、_settle :1002）；story.py:126 Timeline、:394 StoryDirector；"
           "finale_scene.py:72 CineScene（script() generator、_advance 解譯指令、log 供測試讀取）；legacy_terminal.py:51 TRIAL_SCENES",
           "事件 → LocalSession.dispatch → QuestManager.handle 更新計數 → _settle 依序完成任務（不會重複發獎）→ 通知 UI。"
           "CineScene：子類別的 script() 是 generator，yield ('wait'/'fade'/'music'/'do'…) 指令，引擎逐條解譯；跳過時不等待；log 讓測試檢查執行過什麼。"
           "誠實：QuestManager.handle 與 _met 是 if 鏈，若要更物件導向可改 Strategy。")
    chain = [("GameEvent", YEL), ("dispatch", CYAN), ("QuestManager", MAG), ("StoryDirector", GRN)]
    for i, (t, c) in enumerate(chain):
        box(s, 0.6 + i * 3.1, 1.8, 2.75, 0.7, t, c, size=19)
        if i:
            s.line(0.6 + i * 3.1 - 0.35, 2.15, 0.6 + i * 3.1, 2.15, TXT, 2, tail="tri")
    code(s, 0.6, 2.9, 6.6, ["def script(self):        # a generator", "    yield music(\"finale\")", "    yield view(self.v_terminal)",
                            "    yield fade(0, 1.0)", "    yield wait(0.4)"], size=19, title="CineScene 子類別（節錄）")
    s.text(7.5, 2.9, 5.3, 3.2, ["引擎 _advance()：", "逐條 next(gen) 解譯指令", "跳過時不等待", "log 供測試檢查"], size=20, lh=1.3)
    s.text(0.6, 5.85, 12.1, 1.0, "QuestManager 的條件判斷仍是 if 鏈（可改 Strategy）", size=20, color=WARN, wrap=False)


def b_save():
    s = bk("Save System & Exceptions", "PERSISTENCE", "被問到存檔與例外處理時。",
           "save_io.py:11 write_json_atomic；save_lock.py SaveLock、:125 SaveLockedError；profile_manager.py:39–51；inventory.py:81 from_dict",
           "原子寫檔：先寫 .tmp 再 os.replace。SaveLock：避免兩個程式同時寫同一份存檔。"
           "例外階層：ProfileError(ValueError) → InvalidNameError / DuplicateNameError / UnknownProfileError(ProfileError, KeyError)。"
           "Inventory.from_dict：丟棄壞資料、數量夾到上限、未知 id 保留（不遺失舊存檔的東西）。")
    code(s, 0.6, 1.8, 6.95, ["tmp = path + \".tmp\"", "with open(tmp, \"w\", encoding=\"utf-8\") as f:", "    json.dump(data, f)",
                            "os.replace(tmp, path)"], size=19, title="save_io.py write_json_atomic")
    code(s, 0.6, 4.1, 6.95, ["ProfileError(ValueError)", "├─ InvalidNameError", "├─ DuplicateNameError",
                            "└─ UnknownProfileError(ProfileError, KeyError)"], size=18, title="profile_manager.py")
    s.text(7.85, 1.8, 4.95, 5.0, [[("原子寫入", {"color": YEL, "bold": True})], "崩潰不會留下半個檔案",
                                 [("SaveLock", {"color": YEL, "bold": True})], "兩個程式不會同時寫",
                                 [("from_dict()", {"color": YEL, "bold": True})], "壞資料丟棄、未知 id 保留"], size=21, lh=1.3)


def b_testing():
    s = bk("Testing Strategy", "QUALITY", "被問到怎麼測試時。",
           "run_tests.py（SDL dummy driver、拋棄式存檔）；arcade_lobby/test_*.py；各 package tests/；verify_main_story.py / verify_finale.py",
           "2026-12-06 實測：arcade_lobby 232、retro_racer 7、cat_minesweeper 7、cat_territory 6、galaxy_defender 19、neon_brawl 17、"
           "neon_cat_maze 27、pixel_volleyball 7、puzzle_maze 24，共 346，89 秒，ALL PASSED。沒有 coverage 報告、沒有 CI。")
    s.text(0.6, 1.8, 4.0, 1.1, "346", size=60, bold=True, color=GRN, font="mono", wrap=False)
    s.text(0.6, 3.0, 4.0, 1.0, ["個測試全數通過", "（2026-12-06，89 秒）"], size=21, lh=1.25)
    rows = [("hub 232", "PlaySession、RewardService、存檔、任務、章節、終章"), ("package 114", "各遊戲的模型、計分、求解器、存檔遷移"),
            ("bot 驗證", "真實按鍵跑主線與終章（前置進度以狀態設定）"), ("沒做", "coverage、CI、完整人工彩排")]
    y = 1.8
    for a, b_ in rows:
        s.text(5.0, y, 2.6, 0.9, a, size=21, bold=True, color=CYAN, anchor="m", wrap=False)
        s.text(7.6, y, 5.2, 0.9, b_, size=19, anchor="m", lh=1.15)
        y += 1.15


def b_python():
    s = bk("Python OOP Features We Used", "PYTHON", "被問到 Python 特有的物件導向寫法時。",
           "rewards.py RewardResult / RewardBundle（frozen dataclass、__post_init__、from_config classmethod）；player_profile.py batch（@contextmanager）；"
           "finale_scene.py script()（generator）；puzzle_maze/combat.py EnemyState(str, Enum)；inventory.py from_dict（classmethod 工廠）；@property 多處",
           "沒有使用 abc.ABC / Protocol；抽象以基底類別與 raise NotImplementedError（Station.interact、ChanceGame.draw）表達。")
    rows = [("@dataclass(frozen=True)", "QuestDef、TrialDef、RewardResult：不可變資料"), ("@property", "PlaySession.settled、Golem.phase"),
            ("@contextmanager", "profile.batch()：多次變更只存一次"), ("generator", "CineScene.script()：過場腳本"),
            ("@classmethod 工廠", "Inventory.from_dict()、RewardBundle.from_config()"), ("class X(str, Enum)", "EnemyState、ChestPhase"),
            ("dict registry", "MINIGAME_SCENES、TRIAL_SCENES、ENEMIES")]
    y = 1.8
    for a, b_ in rows:
        s.text(0.6, y, 5.2, 0.65, a, size=20, color=CYAN, font="mono", bold=True, anchor="m", wrap=False)
        s.text(5.8, y, 7.1, 0.65, b_, size=20, anchor="m", wrap=False)
        y += 0.74


def b_limits():
    s = bk("Limitations & Future", "HONESTY", "被問到缺點與改進方向時。",
           "player_profile.py（約 1,002 行）；local_session.py EVENT_HANDLERS；quests.py:857 handle / :985 _met；puzzle_maze/puzzles.py PuzzleManager.update；"
           "rewards.py settle / settle_result；retro_racer_scene.py load_retro_racer（sys.modules）；machine.py:216 ArcadeMachine 不是 Station",
           "每一點都附改進方向；主動說缺點表示我們理解設計取捨。")
    rows = [("PlayerProfile 約 1,000 行", "拆成 Wallet、Stats、Story，由 Profile 組合"), ("事件類型是字串", "改成 Enum 或事件 dataclass"),
            ("任務條件是 if 鏈", "改成 Strategy：每種 trigger 一個類別"), ("PuzzleManager 用 isinstance", "把行為移進各 PuzzleObject 子類別"),
            ("settle / settle_result 重複", "共用一個守衛方法"), ("崩潰時 Token 不退", "存入未結算的 PlaySession，啟動時處理"),
            ("Retro Racer 用 sys.modules", "整理成正式 package 入口")]
    y = 1.8
    for a, b_ in rows:
        s.text(0.6, y, 5.6, 0.66, a, size=20, color=WARN, bold=True, anchor="m", wrap=False)
        s.text(6.3, y, 6.5, 0.66, b_, size=20, anchor="m", wrap=False)
        y += 0.74


def b_contrib():
    s = bk("Contributions（git 紀錄，待確認）", "TEAM", "被問到分工時；內容必須由兩位確認。",
           "docs/presentation/TEAM_CONTRIBUTIONS.md；git shortlog -sn --all（YongYi-123 382、nora950817 239、Codex 16、yongyi 2）",
           "commit 數不等於工作量。Codex 16 個 commit 為 AI 程式助理（Trial 03，2026-12-04），必須在 AI 揭露中說明。")
    panel(s, 0.6, 1.8, 5.95, 4.6, line=CYAN)
    s.text(0.85, 1.9, 5.6, 4.4, [[("A（YongYi-123）", {"color": CYAN, "bold": True})], "Game / Scene / 房間 / Station", "PlayerProfile / 經濟 / 存檔",
                                  "Quest / Story / Trial 01–03 / Finale", "Lucky Corner、Cat Maze、Starfall"], size=20, lh=1.35)
    panel(s, 6.8, 1.8, 5.95, 4.6, line=MAG)
    s.text(7.05, 1.9, 5.6, 4.4, [[("B（nora950817）", {"color": MAG, "bold": True})], "Puzzle Maze（約 13.7k 行）", "Neon Brawl",
                                  "Cat Territory / Minesweeper", "多數 adapter、Racer 擴充"], size=20, lh=1.35)
    s.text(0.6, 6.6, 12.1, 0.5, "共同：Retro Racer、Cat Volleyball、音訊 · AI：Codex（Trial 03）＋[待填]", size=19, color=DIM, wrap=False)


def b_backup_demo():
    s = bk("Backup Demo Video", "FALLBACK", "Live Demo 失敗時播放。",
           "media/v02/backup_demo_v02.mp4（73.5 秒，bot 以真實按鍵、拋棄式存檔錄製；scripts/clips_v02.py demo_v02）",
           "與 Live Demo 同路線：Token 50→49、Neon Brawl 25 秒、+20 Tickets、任務 1/3、買 Coupon 80→68、背包。無聲；請邊播邊口述。")
    vid(s, "v02/backup_demo_v02.mp4", 44.8, 0.6, 1.8, 6.9, border=YEL)
    s.text(7.85, 1.8, 4.9, 4.8, ["同 Live Demo 路線（真實遊戲、bot）", "Token 50 → 49", "Neon Brawl 25 秒", "+20 Tickets · 任務 1/3",
                                  "Coupon：Tickets 80 → 68", "背包：Coupon ×1"], size=21, lh=1.4)
    s.text(7.85, 6.45, 4.9, 0.6, "無聲 · 73.5 秒", size=18, color=DIM, wrap=False)


def b_more_clips():
    s = bk("More Gameplay Footage", "EVIDENCE", "被問到『這些真的能玩嗎』時，補充更多真實錄影。",
           "media/reward_flow.mp4（Cat Territory 解開整盤 +20 Tickets）；media/minigame_integration.mp4；media/story_finale.mp4（停在終端機，無結局）",
           "全部為 bot 以真實按鍵錄製的遊戲畫面，無特效、無聲。")
    for i, (clip, t, cap, c) in enumerate((("reward_flow.mp4", 9.0, "Cat Territory：解開 +20", GRN),
                                           ("minigame_integration.mp4", 11.0, "三台機台同一流程", CYAN),
                                           ("story_finale.mp4", 25.5, "NPC · Trial 01 · 終端機", MAG))):
        x = 0.6 + i * 4.1
        vid(s, clip, t, x, 1.9, 3.95, border=c)
        s.text(x, 5.0, 3.95, 0.5, cap, size=20, wrap=False)


# ================================================================================================= build
def main():
    if not os.path.exists(os.path.join(ASSETS, "bg.png")):
        make_assets()
    crop("game_complete", (0.5, 0.62, 1.0, 1.0), "hud_quest")
    for fn in (s01_title, s02_world, s03_problems, s04_scenes, s05_stations, s06_minigames, s07_token, s08_observer,
               s09_story, s10_trial02, s11_enemies, s12_puzzle, s13_demo, s14_quality, s15_team,
               b_class, b_stations, b_observer, b_settlement, b_puzzle_arch, b_story, b_algorithms, b_code_solvers, b_save,
               b_testing, b_python, b_limits, b_contrib, b_backup_demo, b_more_clips):
        fn()
    bg = os.path.join(ASSETS, "bg.png")
    nb = 0
    for i, s in enumerate(SLIDES, 1):
        label = str(i) if not s.backup else f"B{(nb := nb + 1)}"
        s.ops.append(("text", 11.9, 7.05, 0.85, 0.35, [label], 14, DIM, False, "mono", "r", "t", 1.1, 0, False))
    for f in os.listdir(PREVIEW):
        os.remove(os.path.join(PREVIEW, f))
    pngs = []
    for i, s in enumerate(SLIDES, 1):
        p = os.path.join(PREVIEW, f"slide_{i:02d}.png")
        E.render_png(s, bg, p, i, s.title)
        pngs.append(p)
    E.build_pptx(SLIDES, bg, OUT + ".pptx", None)
    import fitz
    doc = fitz.open()
    for p in pngs:
        page = doc.new_page(width=E.W_IN * 72, height=E.H_IN * 72)
        jp = p[:-4] + ".jpg"
        Image.open(p).convert("RGB").save(jp, quality=88)
        page.insert_image(page.rect, filename=jp)
        os.remove(jp)
    doc.save(OUT + ".pdf")
    print("slides:", len(SLIDES), "main:", sum(not s.backup for s in SLIDES))
    print("overflow warnings:", len(E.OVERFLOWS))
    for o in E.OVERFLOWS:
        print("  ", o)


if __name__ == "__main__":
    main()
