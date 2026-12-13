"""Build AOOP_Final_Presentation_V0.3.pptx / .pdf and PNG previews (docs/presentation/slides/preview_v03/).

    python docs/presentation/slides/scripts/build_v03.py

V0.3 = V0.2 with a precise last pass: new overview gallery and system-architecture slide, corrected Token / Observer /
story slides, a Puzzle Maze collaboration diagram, a shorter quality slide, a fuller team slide, plainer wording and a
7:00-7:20 script.  Helpers and most Q&A backup slides are reused from build_v02.py.  Text boxes are written without
auto-fit (deck_engine.FIXED_BOXES) so LibreOffice keeps them where PowerPoint puts them, and every no-wrap line is also
checked against a wider fallback monospace font (0.61 em per character) in case Consolas is missing.
"""
import os
import re
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import deck_engine as E            # noqa: E402
import build_v02 as V              # noqa: E402
from build_v02 import (new, header, panel, box, code, img, vid, crop, note, bk,  # noqa: E402
                       BG, PANEL, PANEL2, CYAN, MAG, YEL, GRN, TXT, DIM, WARN, CODE, LABEL)

BASE = V.BASE
PREVIEW = os.path.join(BASE, "preview_v03")
OUT = os.path.join(BASE, "AOOP_Final_Presentation_V0.3")
os.makedirs(PREVIEW, exist_ok=True)
E.FIXED_BOXES = True
E.MEASURE_MARGIN = 1.08            # preview wraps a little early: slack for other fonts / renderers


def lead(s, text, y=1.75, w=8.2, size=24, color=TXT):
    s.text(0.6, y, w, 0.8, text, size=size, color=color, lh=1.2)


# ================================================================================================= MAIN
def s01_title():
    s = new("Title", note(
        "開場。", "0:07", "A",
        "大家好，我們是＿＿和＿＿，這是我們的期末專題 Neon Corner Arcade。",
        "先看看它長什麼樣子。", "main.py → arcade_lobby/game.py（Game）"))
    img(s, "../title", 7.05, 1.25, 5.7, 4.28, border=CYAN, lw=3)
    s.text(0.6, 0.55, 6.4, 0.45, "AOOP FINAL PROJECT", size=20, color=CYAN, bold=True, font="mono", wrap=False)
    s.text(0.6, 1.35, 6.4, 1.8, ["NEON", "CORNER ARCADE"], size=48, color=MAG, bold=True, font="mono", lh=1.05)
    s.rect(0.6, 3.25, 1.6, 0.07, fill=CYAN)
    s.text(0.6, 3.5, 6.3, 1.4, ["一座用物件導向", "接起來的像素街機"], size=30, color=TXT, bold=True, lh=1.25)
    s.text(0.6, 5.2, 6.3, 1.0, ["組員 A：[姓名待填]", "組員 B：[姓名待填]"], size=24, color=TXT, lh=1.35)
    s.text(0.6, 6.4, 6.3, 0.5, "Python 3 · pygame-ce", size=22, color=DIM, wrap=False)


def s02_world():
    s = new("Project Overview", note(
        "讓老師一眼看懂這是什麼：三個房間、七款自製遊戲、經濟與劇情。預告片邊播邊講。", "0:25（預告片 13 秒，邊播邊講）", "A",
        "（點播預告片）玩家在三個房間裡走動，投 Token 玩右邊這七款我們自己寫的遊戲，贏 Ticket 再去 Prize Plaza 換獎品。"
        "大廳還有 Lucky Corner 和夾娃娃機，背後有三章主線、三個密室和一個終章。",
        "這些東西是怎麼接在一起的？先看整體架構。",
        "media/fast/trailer.mp4（1.5 倍速，13.2 秒）。七款遊戲 = arcade_lobby/settings.py MACHINES："
        "retro_racer、puzzle_drop（Neon Cat Maze）、pixel_volleyball（Cat Volleyball）、cat_minesweeper（Cat Territory）、"
        "galaxy_defender（Starfall Assault）、puzzle_maze、neon_brawl。截圖為 V0.1 錄影時的真實遊戲畫面（assets/）。",
        "預告片在 PowerPoint 內是否能播放（點擊播放）。"))
    header(s, "PROJECT OVERVIEW", "Neon Corner Arcade：可以走進去的街機")
    vid(s, "fast/trailer.mp4", 4.3, 0.6, 1.75, 5.6, 4.2, border=MAG)
    s.text(0.6, 6.08, 5.7, 1.2, [[("3", {"color": CYAN, "bold": True}), " 個房間 · ", ("7", {"color": MAG, "bold": True}),
                                  " 款自製遊戲"],
                                 "Token 玩遊戲 → Ticket 換獎品",
                                 [("3", {"color": YEL, "bold": True}), " 章主線 · ", ("3", {"color": YEL, "bold": True}),
                                  " 個密室 · 終章"]], size=21, lh=1.18)
    cells = [("../racer", "Retro Racer", MAG), ("../catmaze", "Neon Cat Maze", CYAN), ("../volley", "Cat Volleyball", MAG),
             ("../territory_clean", "Cat Territory", MAG), ("../starfall", "Starfall", CYAN), ("../dungeon", "Puzzle Maze", YEL),
             ("brawl_fight", "Neon Brawl", GRN), ("plaza", "Prize Plaza", DIM), ("../home", "HOME", DIM)]
    for i, (pic, name, c) in enumerate(cells):
        x, y = 6.55 + (i % 3) * 2.1, 1.75 + (i // 3) * 1.75
        img(s, pic, x, y, 2.0, 1.3, border=c, lw=2)
        room = c == DIM
        s.text(x - 0.04, y + 1.34, 2.08, 0.36, name + ("（房間）" if room and name == "HOME" else ""), size=18,
               color=CYAN if room else TXT, align="c", wrap=False, lh=1.1)


def s03_arch():
    s = new("System Architecture", note(
        "整體架構：畫面、規則、資料三層，八個主要部分的關係。設計問題在這裡口頭帶過。", "0:25", "A",
        "我們要解決的是：畫面很多、遊戲各自寫、錢和任務要一致、內容一直增加。所以分成三層。"
        "最上面是畫面，SceneManager 管理大廳、小遊戲和密室。中間是規則：投幣結算歸經濟，任務劇情歸 StoryDirector。"
        "最下面是資料：PlayerProfile 和存檔。",
        "從最上面的 SceneManager 開始。",
        "scene_base.py:42 SceneManager；room_scene.py:107 BaseRoomScene、:824 RoomHub（HOME / ARCADE / PLAZA）、:842 StoryDirector；"
        "minigame.py:36 MinigameScene、scenes.py:121 MINIGAME_SCENES；legacy_terminal.py:51 TRIAL_SCENES；finale_scene.py:72 CineScene；"
        "machine.py:270 start_play、rewards.py PlaySession / RewardService；quests.py:426 QuestManager；player_profile.py；"
        "profile_manager.py:198 subscribe_save；save_io.py write_json_atomic。箭頭為主要呼叫 / 通知方向，不是完整 UML（完整類別圖見備用頁 B1）。"))
    header(s, "SYSTEM ARCHITECTURE", "整個 Arcade 是怎麼接起來的")
    for label, y in (("畫面", 1.95), ("規則", 3.85), ("資料", 5.65)):
        s.text(0.6, y, 1.25, 1.05, label, size=24, bold=True, color=DIM, anchor="m", wrap=False)
    box(s, 1.9, 1.95, 2.75, 1.05, "SceneManager", CYAN, size=20, sub="Scene 堆疊")
    s.line(4.65, 2.47, 5.1, 2.47, CYAN, 2, tail="tri")
    for x, t, sub, c in ((5.1, "Arcade Hub", "3 個房間", CYAN), (7.65, "Minigames", "7 個 adapter", MAG),
                         (10.2, "Trials/Finale", "3 密室 + 終章", GRN)):
        box(s, x, 1.95, 2.45, 1.05, t, c, size=20, sub=sub)
    box(s, 1.9, 3.75, 5.6, 1.25, "Economy", YEL, size=20, sub=["ArcadeMachine · PlaySession", "RewardService"])
    box(s, 8.05, 3.75, 4.6, 1.25, "Quest & Story", GRN, size=20, sub=["StoryDirector", "QuestManager"])
    box(s, 1.9, 5.65, 5.6, 1.05, "PlayerProfile", YEL, size=20, sub="Tokens · Tickets · Inventory")
    box(s, 8.05, 5.65, 4.6, 1.05, "Save System", CYAN, size=20, sub="ProfileManager · 原子寫檔")
    s.line(6.3, 3.0, 5.6, 3.75, YEL, 2, tail="tri")                # hub -> economy (pay / settle)
    s.line(8.6, 3.0, 7.1, 3.75, YEL, 2, tail="tri")                # minigames -> economy (get_result)
    s.text(8.7, 3.12, 2.1, 0.4, "get_result()", size=18, color=DIM, font="mono", wrap=False)
    s.line(4.7, 5.0, 4.7, 5.65, YEL, 2, tail="tri")                # economy -> profile
    s.text(4.85, 5.1, 2.9, 0.4, "扣 Token / 加 Ticket", size=18, color=DIM, wrap=False)
    s.line(7.5, 6.17, 8.05, 6.17, CYAN, 2, tail="tri")             # profile -> save
    s.line(7.5, 5.8, 8.6, 5.0, GRN, 2, tail="tri")                 # profile -> quest (events)
    s.text(8.75, 5.1, 1.6, 0.4, "事件通知", size=18, color=DIM, wrap=False)
    s.line(11.4, 3.75, 11.4, 3.0, GRN, 2, tail="tri")              # quest -> trials (unlock)
    s.text(11.55, 3.12, 1.2, 0.4, "解鎖", size=18, color=DIM, wrap=False)
    s.text(0.6, 6.85, 11.0, 0.4, "箭頭＝主要的呼叫與通知方向（完整類別圖在 Q&A 備用頁）", size=18, color=DIM, wrap=False)


def s04_scenes():
    s = new("Scene Stack", note(
        "SceneManager + BaseScene：繼承、多型、生命週期。", "0:22（影片 7 秒，邊播邊講）", "A",
        "房間、小遊戲、選單、過場都是 BaseScene 的子類別。SceneManager 只保存一疊 Scene，每一幀只更新最上面那個，不管它是什麼，這就是多型。"
        "玩遊戲時 push 上去，結束 pop 回房間，房間的 on_resume 負責結算。",
        "房間裡的物件也是同樣的想法。",
        "scene_base.py:11 BaseScene（on_enter / on_exit / on_resume / on_quit / handle_event / update / draw）、:42 SceneManager、:125 update"
        "（投影片為簡化節錄，原始碼還有轉場處理）；room_scene.py:288 on_resume → :295 self._end_play(ran=True)。"
        "影片：media/v02/scene_transition_cut.mp4（原片 3.2 秒後、1.5 倍速，剪掉每日獎勵彈窗）。"))
    header(s, "INHERITANCE · POLYMORPHISM", "SceneManager 只認得 BaseScene")
    lead(s, "房間、小遊戲、選單、過場都是 BaseScene 的子類別", w=8.5)
    sx, sy = 0.6, 2.75
    box(s, sx, sy, 3.1, 0.66, "NeonBrawlScene", GRN)
    box(s, sx, sy + 0.76, 3.1, 0.66, "ArcadeFloorScene", CYAN)
    box(s, sx, sy + 1.52, 3.1, 0.66, "TitleScene", DIM)
    s.text(sx, sy + 2.3, 3.1, 0.45, "最上面＝current", size=20, color=DIM, align="c", wrap=False)
    code(s, 4.0, 2.75, 4.95, ["def update(self, dt):", "  if self.current:", "    self.current.update(dt)"],
         size=CODE, title="SceneManager（節錄）")
    s.text(4.0, 4.85, 4.95, 0.95, ["遊戲結束 pop 回房間", "房間的 on_resume() 負責結算"], size=22, color=YEL, lh=1.25)
    s.text(0.6, 6.15, 12.1, 0.9, "多一種畫面＝多寫一個子類別，SceneManager 不用改", size=24, lh=1.2)
    vid(s, "v02/scene_transition_cut.mp4", 3.0, 9.2, 1.9, 3.55, 2.66, border=CYAN)
    s.text(9.2, 4.7, 3.55, 0.8, ["真實錄影：房間切換", "掃描線轉場"], size=18, color=DIM, lh=1.2)


def s05_stations():
    s = new("Stations", note(
        "房間的互動物件：Station 繼承階層；Lucky Corner 的 Template Method。", "0:20", "A",
        "能按 E 的東西都繼承 Station、各自覆寫 interact，房間只要呼叫 target.interact(self)。"
        "Lucky Corner 用 Template Method：扣費、開局、派彩的流程寫在 ChanceGame，子類別只寫規則，"
        "少寫重複的結算程式，也比較不容易出錯。",
        "七款小遊戲又是怎麼接進來的？交給 B。",
        "stations.py:26 Station(Prop)（interact 預設 raise NotImplementedError）；直接子類別 13 個（DailyBoard、PrizeCounter、"
        "MiaoMeow、ClawStation、CapsuleStation、EntranceDoor…）；lucky_cabinets.py：LuckyCabinet → ChanceStation、CoinPusherStation、"
        "Neon21Station、PinballStation；room_scene.py:542 target.interact(self)（ArcadeMachine 不是 Station，另走 open_dialogue）；"
        "chance_game.py:37 ChanceGame（start 只從 IDLE 扣一次費、_resolve 只付一次、finish 結算未完成的回合；子類別 LuckyWheelGame、HighLowGame 實作 _begin 等規則）。"
        "措辭：Template Method 統一共用流程、降低重複實作與結算錯誤的風險；不宣稱「不可能算錯」。"))
    header(s, "INHERITANCE · TEMPLATE METHOD", "房間不用知道你按 E 的是什麼")
    lead(s, "房間裡能按 E 的東西，都繼承 Station")
    box(s, 2.2, 2.75, 2.6, 0.7, "Station", CYAN)
    s.text(4.95, 2.78, 3.4, 0.65, "interact(scene)", size=20, color=CYAN, font="mono", wrap=False, anchor="m")
    for name, x in (("PrizeCounter", 0.6), ("MiaoMeow", 2.55), ("LuckyCabinet", 4.5)):
        box(s, x, 4.0, 1.85, 0.62, name, GRN, size=18)
        s.line(x + 0.92, 4.0, 3.5, 3.45, MAG, 2, tail="tri")
    s.text(6.5, 4.0, 2.0, 0.62, "… 共 13 個", size=18, color=DIM, anchor="m", wrap=False)
    code(s, 0.6, 4.95, 4.6, ["target.interact(self)"], size=CODE, title="room_scene.py")
    panel(s, 5.45, 4.95, 3.2, 1.85, line=YEL)
    s.text(5.6, 5.02, 2.95, 1.75, [[("ChanceGame", {"color": YEL, "bold": True})], "共用流程寫在基底：",
                                  "扣費 → 開局 → 派彩", "子類別只寫規則"], size=20, lh=1.25)
    img(s, "plaza", 8.95, 1.8, 3.8, border=MAG)
    s.text(8.95, 4.75, 3.8, 0.9, ["真實畫面：Prize Plaza", "櫃台 · 夾娃娃 · Lucky Corner"], size=18, color=DIM, lh=1.2)


def s06_minigames():
    s = new("Minigame Contract", note(
        "MinigameScene 抽象契約 + Adapter（組合）+ Registry；分清楚「程式架構」與「機台版面」。", "0:25", "B",
        "七款遊戲是我們分開寫的，介面都不一樣。大廳只認 MinigameScene，只會問 get_result()。"
        "每款遊戲用一個 adapter 接上來，像 NeonBrawlScene 裡面擁有一個 BrawlGame。機台再用 MINIGAME_SCENES 查表建立 Scene。"
        "所以加遊戲不用改大廳的程式；只是地板的機台位置已經滿了，要先改版面。",
        "遊戲結束後，Token 怎麼變成 Ticket？交回給 A。",
        "minigame.py:36 MinigameScene（get_reward / get_result、failed）；neon_brawl_scene.py（28 行）；scenes.py:121 MINIGAME_SCENES、"
        ":139 create_minigame_scene；settings.MACHINES（7 台）。版面：arcade_layout.py:21 ARCADE_SLOTS（5 牆 + 3 島 = 8 格，"
        "第 8 格是劇情用的 BrokenCatCade，arcade_floor.py:124）。截圖：Neon Brawl（backup_demo_v02.mp4 11.2 秒）、Cat Maze 與 Starfall（minigame_integration.mp4）。",
        "「新增第 8 款遊戲」只讀過 registry 與 layout 程式碼，沒有實際加一台機台測試。"))
    header(s, "ABSTRACTION · ADAPTER · REGISTRY", "接上一款新遊戲，不用改大廳")
    lead(s, "七款遊戲是兩個人分開寫的，介面都不一樣", w=7.8)
    box(s, 0.6, 2.55, 3.4, 0.95, "MinigameScene", MAG, sub="get_result()", ssize=18)
    box(s, 0.6, 4.05, 3.4, 0.7, "NeonBrawlScene", GRN)
    box(s, 4.85, 4.05, 2.5, 0.7, "BrawlGame", YEL)
    s.line(2.3, 4.05, 2.3, 3.5, MAG, 2, tail="tri")
    s.line(4.0, 4.4, 4.85, 4.4, YEL, 2, head="diamond")
    s.text(4.05, 3.65, 1.1, 0.4, "owns", size=18, color=YEL, wrap=False, font="mono")
    s.text(4.3, 2.6, 3.6, 0.9, ["繼承大廳的契約", "擁有遊戲本體"], size=20, color=DIM, lh=1.2)
    code(s, 0.6, 5.0, 7.5, ['MINIGAME_SCENES = {', '    "neon_brawl": NeonBrawlScene, ...}'], size=CODE,
         title="scenes.py（registry）")
    s.text(0.6, 6.5, 7.8, 0.8, [[("程式：", {"color": GRN, "bold": True}), "adapter + 登記一行，大廳不用改"],
                                [("版面：", {"color": WARN, "bold": True}), "地板 8 個機台位置已滿，要先改版面"]],
           size=20, lh=1.15)
    for i, (name, c) in enumerate((("pop_brawl_11.2", GRN), ("pop_maze", CYAN), ("pop_starfall", MAG))):
        img(s, name, 8.45 + i * 0.28, 1.75 + i * 1.32, 4.0, 3.0 * 0.62, border=c)
    s.text(8.45, 6.65, 4.4, 0.45, "三台機台，同一個進入流程", size=18, color=DIM, wrap=False)


def s07_token():
    s = new("One Token", note(
        "封裝與物件協作：一枚 Token 變成 Ticket 的實際呼叫順序；PlaySession 防重複結算的範圍。", "0:27", "A",
        "按 PLAY 時，ArcadeMachine 請 PlayerProfile 扣一枚 Token，不夠就什麼都不改。扣成功才建立 PlaySession，代表這一次付費。"
        "遊戲結束回到房間，_end_play 把結果交給 PlaySession，再由 RewardService 發 Ticket。"
        "PlaySession 用一個旗標，讓同一次付費不會被結算或退款兩次；但它不是交易，程式當掉的話 Token 不會自動退。",
        "Ticket 變了之後，誰會知道？",
        "實際順序（ArcadeFloorScene 即 BaseRoomScene）：room_scene.py:603 先用 create_minigame_scene 建好遊戲 Scene（扣費前）→ "
        ":609 machine.start_play(profile)（machine.py:270）→ player_profile.py:538 spend_tokens（不足回傳 False，什麼都不改，start_play 回傳 None）→ "
        "建立 PlaySession（rewards.py:31）→ room 記下 active_play 並 SceneManager.push(scene) → 遊戲結束 pop → on_resume（:288）→ "
        "_end_play（:327）：先清 active_play、scene.get_result()、session.settle_result(pr) → rewards.py:68 settle_result：_settled 守衛，"
        "profile.batch() 內 record_game_played、record_score、RewardService.grant（:108，以類別呼叫）→ add_tickets（:571）。"
        "保證範圍：單一程序、正常執行下，一個 PlaySession 只 settle 或 refund 一次（_settled 在記憶體）。不是交易、不保證崩潰復原："
        "spend_tokens 會立即存檔，付費後、結算前崩潰，Token 不會退回（也不會重複給獎）。截圖：backup_demo_v02.mp4 44.8 秒。"))
    header(s, "ENCAPSULATION · OBJECT COLLABORATION", "一枚 Token 怎麼變成 Ticket")
    steps = [("ArcadeMachine", "start_play()", CYAN), ("PlayerProfile", "spend_tokens(1)：不夠就停", YEL),
             ("PlaySession", "代表這一次付費", MAG), ("BaseRoomScene", "pop 後 _end_play()", CYAN),
             ("PlaySession", "settle_result()", MAG), ("RewardService", "grant() → add_tickets()", GRN)]
    y = 1.8
    for i, (o, m, c) in enumerate(steps):
        box(s, 0.6, y, 3.1, 0.6, o, c, size=19)
        s.text(3.9, y, 4.85, 0.6, m, size=20, anchor="m", wrap=False, font="mono" if "(" in m else "ui")
        if i:
            s.line(2.15, y - 0.2, 2.15, y, DIM, 2, tail="tri")
        y += 0.8
    s.text(0.6, 6.65, 8.3, 0.5, "錢包欄位是私有的，只能透過這些方法修改", size=20, color=DIM, wrap=False)
    img(s, "game_complete", 9.0, 1.8, 3.75, border=GRN)
    s.text(9.0, 4.68, 3.75, 0.9, ["真實畫面：Token 50→49", "Ticket 60→80"], size=19, color=DIM, lh=1.2)
    panel(s, 9.0, 5.6, 3.75, 1.36, line=YEL)
    s.text(9.15, 5.64, 3.5, 1.3, [[("只結算一次的範圍", {"color": YEL, "bold": True})], "同一個 PlaySession、",
                                  "程式正常執行時", "不是交易，當機不會退款"], size=18, lh=1.2)


def s08_observer():
    s = new("Observer", note(
        "Observer：PlayerProfile 的三種訂閱，加上 LocalSession 的遊戲事件；釐清任務是被哪個事件推進。", "0:25", "A",
        "PlayerProfile 不認識 HUD 或存檔，它只通知訂閱者，而且分三種：subscribe 給 HUD 更新數字，subscribe_save 給 ProfileManager 存檔，"
        "subscribe_events 傳 game_played 這類事件。「試玩三台機台」就是靠 game_played 推進，不是看 Ticket。劇情事件則走 LocalSession 的 add_listener。",
        "任務和劇情本身怎麼串起來？",
        "player_profile.py:814 subscribe（ProfileChange）、:822 subscribe_save、:334 subscribe_events、:845 _notify、:780 record_game_played → "
        ":772 _task_event('game_played')；hud.py:76 profile.subscribe(self.on_change)；profile_manager.py:198 subscribe_save → save_profile；"
        "quests.py:448 subscribe_events(_on_profile_event)、:449 subscribe(_on_profile_change)、:451 session.add_listener(_on_session_event)；"
        ":838 game_played → handle → stats['played']（:862）→ QuestDef arcade_explorer trigger ('played', 3)（:178）；"
        ":842 _on_profile_change 只在 tickets 增加且 lifetime 累積上升時送 tickets_earned（給其他任務用）；local_session.py:118 dispatch。"
        "全部同步呼叫；事件類型是字串。"))
    header(s, "OBSERVER · EVENT-DRIVEN", "資料一變，誰會收到通知？")
    rows = [("subscribe()", "HUD", "Token / Ticket 數字更新"),
            ("subscribe()", "QuestManager", "累積賺到的 Ticket"),
            ("subscribe_save()", "ProfileManager", "寫入存檔"),
            ("subscribe_events()", "QuestManager", "game_played → 試玩 3 台"),
            ("add_listener()", "QuestManager", "秘密道具、密室完成")]
    ys = [1.8 + i * 0.85 for i in range(4)] + [1.8 + 4 * 0.85 + 0.25]
    box(s, 0.6, ys[0], 2.5, ys[3] + 0.62 - ys[0], "PlayerProfile", YEL, size=20)
    box(s, 0.6, ys[4], 2.5, 0.62, "LocalSession", CYAN, size=19)
    for (method, who, what), y in zip(rows, ys):
        s.line(3.1, y + 0.31, 3.35, y + 0.31, DIM, 2)
        s.text(3.4, y, 3.0, 0.62, method, size=19, color=CYAN, font="mono", anchor="m", wrap=False, bold=True)
        s.line(6.35, y + 0.31, 6.65, y + 0.31, GRN, 2, tail="tri")
        box(s, 6.65, y, 2.55, 0.62, who, GRN, size=18)
        s.text(9.4, y, 3.4, 0.62, what, size=19, anchor="m", lh=1.05)
    s.text(0.6, 6.4, 12.1, 0.7, [[("TRY 3 MACHINES", {"color": YEL, "bold": True}),
                                  " 靠 game_played 事件推進（結算時記錄），不是看 Ticket 變多"]], size=20, lh=1.2)


def s09_story():
    s = new("Story Pipeline", note(
        "主線如何把 NPC、任務、秘密道具、密室和終章串起來；哪些是資料、哪些仍要寫程式。", "0:24", "A",
        "主線這樣串：Miao 依目前的任務給提示；任務帶玩家去遊戲裡找秘密道具；條件達成，密室才開；三個密室都破了才進終章。"
        "章節、任務、密室寫成 dataclass 資料，密室畫面用 TRIAL_SCENES 對應。不過新的觸發條件或密室玩法，還是要寫程式。",
        "Trial 02 是重用程式最好的例子，交給 B。",
        "quests.py:86 QuestDef（trigger、hints、miao_anchor）、:118 ChapterDef（item、trial）、:129 CHAPTERS、:237 TrialDef（needs_items）、:248 TRIALS、"
        "LOCK_CHAPTER / LOCK_ITEM / LOCK_EARNINGS（前一章、道具、累積賺到的點數）；:518 finale_unlocked（三個道具 + 三個密室）；"
        "story.py:394 StoryDirector（擁有 QuestManager、MiaoBrain、ObjectiveTracker、QuestBanner；:479 Miao 依 q.miao_anchor 站位）；"
        "legacy_terminal.py:51 TRIAL_SCENES（GoldenAgeScene、TournamentHallScene、FinalChallengeScene）；finale_scene.py:72 CineScene。"
        "QuestManager.handle / _met 是 if 鏈：新增 trigger 種類要改程式。截圖：story_finale.mp4 37 秒（終端機，未解鎖）。",
        "程式碼框為節錄（CHAPTERS / TRIALS 省略參數）。"))
    header(s, "DATA-DRIVEN DESIGN", "主線怎麼串起 NPC、任務、密室和終章")
    chain = [("Miao Meow", "依任務給提示", CYAN), ("QuestDef", "任務與觸發條件", MAG), ("Secret Item", "在遊戲裡找到", YEL),
             ("TrialDef", "條件達成才開", GRN), ("Finale", "三個密室都破", MAG)]
    for i, (t, sub, c) in enumerate(chain):
        x = 0.6 + i * 2.5
        box(s, x, 1.8, 2.15, 1.1, t, c, size=19, sub=sub, ssize=18)
        if i:
            s.line(x - 0.35, 2.35, x, 2.35, TXT, 2, tail="tri")
    code(s, 0.6, 3.25, 8.15, ['CHAPTERS = (ChapterDef(1, ..., "trial_01"), ...)', 'TRIALS   = (TrialDef("trial_01", ...), ...)',
                             'TRIAL_SCENES = {', '    "trial_02": TournamentHallScene, ...}'],
         size=19, title="quests.py · legacy_terminal.py（節錄）")
    s.text(0.6, 5.5, 8.1, 0.8, ["StoryDirector 擁有 QuestManager 和 MiaoBrain", "QuestManager 聽事件、判斷任務完成"],
           size=20, lh=1.2)
    s.text(0.6, 6.5, 8.0, 0.5, "資料決定順序和條件；新的觸發種類或玩法仍要寫程式", size=19, color=WARN, wrap=False)
    img(s, "legacy", 8.95, 3.25, 3.8, border=CYAN)
    s.text(8.95, 6.2, 3.8, 0.8, ["真實畫面：終端機", "密室清單來自 TRIALS"], size=18, color=DIM, lh=1.2)


def s10_trial02():
    s = new("Trial 02 Reuse", note(
        "跨 package、跨組員重用：Trial 02 以子類別擴充 Neon Brawl。", "0:25（影片 11 秒，邊播邊講）", "B",
        "Neon Brawl 是我寫的格鬥遊戲。A 做 Trial 02 需要一場錦標賽，沒有複製程式，而是繼承："
        "TournamentBrawl 換自己的開場，TournamentBout 只出一個對手、不發 Ticket，TournamentFighter 會防禦，TournamentRenderer 只改血條。"
        "其他戰鬥規則全部沿用。",
        "Puzzle Maze 也是同樣的多型思路。",
        "arcade_lobby/unbeaten_bout.py:82 TournamentFighter(EnemyFighter)（damage / tick / think）、:192 TournamentBout(Campaign)（spawn、tickets=0、update）、"
        ":247 TournamentRenderer(Renderer)（hud）、:285 TournamentBrawl(BrawlGame)（begin、handle_event）。"
        "git：neon_brawl/model.py 14 個 commit 全為 nora950817；YongYi-123 在 neon_brawl/ 只有 2 個 commit（測試清理、移除未用 import），沒有改遊戲邏輯。"
        "影片：media/v02/trial02_bout_fast.mp4（2 倍速；原片 trial02_bout.mp4 22 秒，bot 以真實按鍵打 ROUND 01）。",
        "A / B 分工為 git 推論（unbeaten_* 為 YongYi-123、neon_brawl 為 nora950817），請兩位確認。"))
    header(s, "INHERITANCE · CROSS-PACKAGE REUSE", "密室 Trial 02 直接繼承 Neon Brawl")
    lead(s, "密室要一場格鬥賽，但格鬥引擎是另一位組員寫的", w=8.3)
    rows = [("BrawlGame", "TournamentBrawl", "自己的選角開場"), ("Campaign", "TournamentBout", "spawn()、不發票"),
            ("EnemyFighter", "TournamentFighter", "damage() 防禦"), ("Renderer", "TournamentRenderer", "hud() 對戰血條")]
    s.text(0.6, 2.62, 2.6, 0.4, "neon_brawl（B）", size=18, color=YEL, wrap=False, bold=True)
    s.text(3.55, 2.62, 3.0, 0.4, "Trial 02（A）", size=18, color=GRN, wrap=False, bold=True)
    y = 3.1
    for base, sub, what in rows:
        box(s, 0.6, y, 2.5, 0.62, base, YEL, size=18)
        s.line(3.1, y + 0.31, 3.55, y + 0.31, MAG, 2, head="tri")
        box(s, 3.55, y, 3.0, 0.62, sub, GRN, size=18)
        s.text(6.7, y, 2.1, 0.62, what, size=18, anchor="m", lh=1.05)
        y += 0.76
    s.text(0.6, 6.3, 8.3, 0.6, "只覆寫不一樣的方法，戰鬥規則全部沿用", size=24, lh=1.2)
    vid(s, "v02/trial02_bout_fast.mp4", 3.0, 8.95, 1.8, 3.8, border=MAG)
    s.text(8.95, 4.75, 3.8, 1.0, ["真實錄影（2×）：", "Trial 02 ROUND 01"], size=18, color=DIM, lh=1.2)


def s11_enemies():
    s = new("Enemy Polymorphism", note(
        "Puzzle Maze 敵人：同一個攻擊呼叫，不同子類別覆寫 receive_damage()，反應不同。", "0:25（影片 11.5 秒，邊播邊講）", "B",
        "Puzzle Maze 有十幾種敵人。CombatManager 攻擊時只對敵人呼叫 receive_damage，不管它是哪一種。"
        "影片裡同一把劍，史萊姆和守衛扣血，裝甲甲蟲從正面擋下來，因為它覆寫了 receive_damage。敵人則是依房間資料的 type，從 ENEMIES 表建立。",
        "機關也是同樣的物件設計。",
        "puzzle_maze/combat.py:11 Enemy（receive_damage / special_update / interval / capture）、:39 Slime、:42 Bat、:48 Guardian、"
        ":53 ENEMIES、:63 ENEMIES[d['type']](d)、:120 attack → e.receive_damage(...,\"sword\",p)；enemies.py:41 ArmoredBeetle.receive_damage、"
        ":78 AncientGolem（phase 屬性）；:127 ENEMIES.update(...)。影片：media/v02/enemy_polymorphism.mp4（原速；字幕由錄影腳本依真實遊戲狀態寫入："
        "slime 2→1 hit、guardian 4→3 hit、armored_beetle 3→3 shield）。限制：combat.py:239 仍有依 kind 的特例判斷。",
        "投影片上的 ArmoredBeetle 程式為簡化節錄（原始碼為單行寫法）。"))
    header(s, "POLYMORPHISM · METHOD OVERRIDING", "同一次攻擊，不同敵人不同反應")
    lead(s, "十幾種敵人，戰鬥系統不想為每一種寫特例", w=7.8)
    code(s, 0.6, 2.7, 8.1, ["for e in self.enemies:  # CombatManager", "    e.receive_damage(self, dmg, \"sword\", p)"],
         size=CODE)
    code(s, 0.6, 4.2, 8.1, ["class ArmoredBeetle(Guardian):", "    def receive_damage(self, m, n, kind, src):",
                            "        if kind == \"sword\" and front(src):", "            return False   # SHIELD",
                            "        return super().receive_damage(...)"], size=CODE, title="enemies.py（簡化節錄）")
    vid(s, "v02/enemy_polymorphism.mp4", 9.0, 8.9, 1.8, 3.85, border=YEL)
    s.text(8.9, 4.8, 3.85, 1.1, ["真實錄影：Slime 2→1、", "Guardian 4→3、Beetle 3→3"], size=19, color=DIM, lh=1.2)
    s.text(8.9, 6.0, 3.85, 0.8, "字幕依遊戲實際狀態產生", size=18, color=DIM, lh=1.1)


def s12_puzzle():
    s = new("Puzzle Maze Objects", note(
        "Puzzle Maze 機關：資料 → FACTORY 建物件 → PuzzleManager 管理；壓板、箱子、開關、門如何互動。", "0:22", "B",
        "機關也是物件。PuzzleManager 依房間資料，用 FACTORY 表建出門、壓板、開關、箱子，全部由它管理。"
        "箱子推上壓板，壓板就啟動；門只看它 requires 的機關是不是全都啟動。按 E 時，管理器呼叫那個物件自己的 interact。",
        "接下來看 Demo。",
        "puzzle_maze/puzzles.py:43 PuzzleObject（interact 預設回傳 False）、:59 PushableBox(blocking)、:62 PressurePlate、:65 Switch.interact（切換）、"
        ":72 Door；:101 FACTORY（advanced_puzzles.py 等再 FACTORY.update 擴充，共 28 個直接子類別）；:103 PuzzleManager(CollisionManager)、"
        ":108 FACTORY[d['type']](d)；move() 推箱子；update()：:163 壓板＝玩家或箱子在上面、:170 Door powered＝requires 全部 active（非計時門會 latch）；"
        "blocked() 擋住未開的門。interact 呼叫：:150 附近 obj.interact(self, player, pulse)。"
        "限制：update 以 isinstance 處理壓板、門、鑰匙（備用頁 Limitations）。存檔：各物件 capture()，session.py validate_snapshot；驗證器見備用頁。"
        "截圖：media/puzzle_maze.mp4 12 秒（BOOTS TRIAL 房）。"))
    header(s, "COMPOSITION · FACTORY", "Puzzle Maze：機關物件怎麼互相配合")
    box(s, 0.6, 1.8, 2.4, 0.75, "房間資料", DIM, size=20)
    s.line(3.0, 2.17, 3.45, 2.17, TXT, 2, tail="tri")
    s.text(3.5, 1.8, 2.75, 0.75, "FACTORY[type](d)", size=19, color=CYAN, font="mono", anchor="m", wrap=False)
    s.line(6.2, 2.17, 6.45, 2.17, TXT, 2, tail="tri")
    box(s, 6.45, 1.8, 2.3, 0.75, "PuzzleManager", MAG, size=19)
    s.line(7.6, 2.55, 7.6, 3.0, MAG, 2, head="diamond")
    s.rect(0.45, 3.0, 8.45, 3.25, fill=None, line=MAG, lw=1.4, radius=0.09, dash=True)
    s.text(0.65, 3.05, 6.0, 0.4, "objects：PuzzleObject 子類別（共 28 種）", size=18, color=DIM, wrap=False)
    box(s, 0.8, 3.6, 2.3, 0.65, "PushableBox", YEL, size=18)
    box(s, 3.45, 3.6, 2.55, 0.65, "PressurePlate", GRN, size=18)
    box(s, 6.35, 3.6, 2.3, 0.65, "Switch", GRN, size=18)
    box(s, 3.45, 5.3, 2.55, 0.65, "Door", CYAN, size=18)
    s.line(3.1, 3.92, 3.45, 3.92, YEL, 2, tail="tri")
    s.text(0.8, 4.3, 2.3, 0.4, "玩家推上去", size=18, color=DIM, align="c", wrap=False)
    s.text(6.1, 4.3, 2.8, 0.4, "按 E：interact()", size=18, color=DIM, align="c", wrap=False)
    s.line(4.72, 4.25, 4.72, 5.3, GRN, 2, tail="tri")
    s.line(7.5, 4.72, 6.0, 5.45, GRN, 2, tail="tri")
    s.text(4.85, 4.6, 1.6, 0.4, "requires", size=18, color=GRN, font="mono", wrap=False)
    s.text(6.15, 5.3, 2.7, 0.65, "全部啟動就開門", size=18, anchor="m", wrap=False)
    s.text(0.6, 6.45, 8.3, 0.5, "誠實說：update() 裡還有 isinstance 判斷（見 Q&A）", size=18, color=WARN, wrap=False)
    img(s, "pm_room2", 9.15, 1.8, 3.6, border=YEL)
    s.text(9.15, 4.6, 3.6, 0.8, ["真實畫面：BOOTS TRIAL", "箱子 · 壓板 · 守衛 · 甲蟲"], size=18, color=DIM, lh=1.2)
    s.text(9.15, 5.6, 3.6, 1.2, ["每個物件用 capture()", "交出自己的存檔狀態"], size=19, lh=1.2)


def s13_demo():
    s = new("Live Demo", note(
        "Live Demo：一枚 Token 的完整旅程（Token → 遊玩 → Ticket → 商店 → 背包），每一步對應前面一頁。",
        "0:05 + Demo 1:40", "A 操作 / B 旁白",
        "（A：接下來 Demo，看一枚 Token 的完整旅程。）\n"
        "D1（0:08）從 HOME 走到 ARCADE：場景切換。\n"
        "D2（0:08）Neon Brawl 機台按 E → PLAY：Token 50 → 49。\n"
        "D3（0:40）Enter 三次（標題、選角、操作說明）→ 打約 20 秒（方向鍵移動、J 攻擊、I 閃避；血太低就閃）→ 若出現 CHECKPOINT 按 Enter → "
        "ESC → 下、下 → Enter（END RUN / RETURN）。\n"
        "D4（0:10）回到大廳：GAME COMPLETE +N TICKETS、右下 Tickets 增加、任務 0/3 → 1/3。\n"
        "D5（0:25）走到 Prize Plaza → PRIZE COUNTER → Free Play Coupon，E、E：Tickets -12。\n"
        "D6（0:09）按 I 開背包：Free Play Coupon ×1，ESC 關閉。\n"
        "B 旁白：每一步一句話，對應頁碼，不重講。",
        "Demo 結束回到簡報第 14 頁（交給 B）。",
        "實測（2026-12-06，bot 以真實按鍵、拋棄式存檔，scripts/clips_v02.py demo_v02）：Tokens 50→49；打 25 秒 score 3625、+20 Tickets（60→80）；"
        "任務 0/3→1/3；買 Coupon 80→68；背包開啟。measure_rewards.py：Neon Brawl 20 秒 +15、30 秒 +24。現場 Ticket 數依操作而不同，"
        "只要 ≥12 就能買 Coupon（起始 60 張，本來就夠）。備案：備用頁 Backup Demo（media/v02/backup_demo_v02.mp4，73.5 秒）。",
        "人工彩排計時（目標 1:40）；bot 曾被打到 10/140，真人記得閃避；確認報告用電腦的存檔（Token 50、Ticket 60、任務 0/3）。"))
    header(s, "LIVE DEMO", "Demo：一枚 Token 的完整旅程（約 1:40）")
    rows = [("D1", "HOME → ARCADE", "Scene Stack", "p.4", CYAN), ("D2", "Neon Brawl 投幣：Token 50→49", "封裝", "p.7", YEL),
            ("D3", "打約 20 秒 → ESC → END RUN", "Adapter", "p.6", MAG), ("D4", "+N Tickets · 任務 1/3", "Observer", "p.8", GRN),
            ("D5", "Prize Plaza 買 Coupon（-12）", "封裝", "p.7", YEL), ("D6", "按 I：背包裡多一張 Coupon", "Inventory", "", CYAN)]
    y = 1.8
    for d_, what, concept, pg, c in rows:
        panel(s, 0.6, y, 12.15, 0.78, line=c)
        s.text(0.8, y, 0.8, 0.78, d_, size=24, bold=True, color=c, anchor="m", font="mono", wrap=False)
        s.text(1.75, y, 6.9, 0.78, what, size=24, anchor="m", wrap=False)
        s.text(8.75, y, 2.9, 0.78, concept, size=22, color=c, bold=True, anchor="m", wrap=False)
        s.text(11.6, y, 1.0, 0.78, pg, size=18, color=DIM, anchor="m", align="r", wrap=False, font="mono")
        y += 0.88
    s.text(0.6, 7.0, 11.0, 0.4, "現場出問題 → 備用頁 Backup Demo（同路線真實錄影）", size=18, color=DIM, wrap=False)


def s14_quality():
    s = new("Quality", note(
        "工程品質：測試成果、存檔安全；只講一個最有代表性的限制，其餘留給 Q&A。", "0:20", "B",
        "我們有 346 個自動化測試，全部通過。終章另外有 bot 用真實按鍵檢查 22 個步驟，但前面的進度是直接設定的，不是完整通關。"
        "存檔先寫暫存檔再替換，也有存檔鎖。最大的限制是：付費後程式如果當掉，Token 不會自動退回。",
        "最後是分工。",
        "run_tests.py（2026-12-06：arcade_lobby 232 + 各 package 114 = 346，89 秒，ALL PASSED）；verify_finale.py 22/22（2026-12-05，"
        "前置進度以狀態設定，bot 以真實按鍵走終章流程；不是人工完整通關）；save_io.py:11 write_json_atomic；save_lock.py SaveLock / SaveLockedError；"
        "profile_manager.py:39 ProfileError 階層；inventory.py:81 from_dict（壞資料丟棄、未知 id 保留）。其他限制（PlayerProfile 偏大、事件字串、"
        "QuestManager if 鏈、PuzzleManager isinstance、settle 重複守衛）在備用頁 Limitations。沒有使用 abc / Protocol 是寫法選擇，不列為缺點。"))
    header(s, "TESTING · SAVE SAFETY", "它真的能動嗎？")
    rows = [("346", "個自動化測試全部通過", "（12/06，89 秒）", GRN),
            ("22/22", "終章 bot 以真實按鍵檢查", "前置進度直接設定，不是人工通關", CYAN),
            ("atomic", "存檔先寫暫存檔再替換", "加上存檔鎖，避免寫壞或同時寫", YEL)]
    y = 1.85
    for big, t, sub, c in rows:
        s.text(0.6, y, 2.6, 1.1, big, size=36, bold=True, color=c, font="mono", wrap=False, anchor="m")
        s.text(3.3, y + 0.08, 4.6, 0.5, t, size=22, wrap=False, lh=1.1)
        s.text(3.3, y + 0.6, 4.6, 0.5, sub, size=19, color=DIM, wrap=False, lh=1.1)
        y += 1.45
    panel(s, 8.4, 1.85, 4.35, 2.75, line=WARN)
    s.text(8.6, 1.95, 4.0, 0.5, "最主要的限制", size=24, bold=True, color=WARN, wrap=False)
    s.text(8.6, 2.6, 4.0, 2.8, ["付費後、結算前當機，", "已扣的 Token 不會自動退回", "（結算旗標只存在記憶體）"], size=20, lh=1.3)
    s.text(8.4, 4.8, 4.35, 0.8, ["其他限制與改進方向", "→ Q&A 備用頁"], size=19, color=DIM, lh=1.2)


def s15_team():
    s = new("Team & Conclusion", note(
        "兩人分工（依 git 紀錄，待確認）與心得。", "0:22", "A + B",
        "A 負責大廳平台、經濟存檔、主線和密室，也寫了 Cat Maze、Starfall、Lucky Corner 和夾娃娃機；"
        "B 負責 Puzzle Maze、Neon Brawl、Cat Territory 和多數 adapter；Retro Racer 和排球是兩個人一起做的。"
        "我們的心得是：先把介面定好，分開寫的程式才接得起來。謝謝大家。",
        "進入 Q&A（備用頁從第 16 頁開始）。",
        "git shortlog（HEAD）：neon_cat_maze 9 / galaxy_defender 8 全為 YongYi-123；lucky_cabinets.py、claw_machine.py、miao_meow.py、prize_plaza.py 以 YongYi-123 為主；"
        "puzzle_maze 111 nora950817 / 6 YongYi-123 / 1 Codex；neon_brawl 41 / 2；cat_territory 8 / 2；cat_minesweeper 2 / 1；"
        "retro_racer 32 nora950817 / 20 YongYi-123；pixel_volleyball 15 YongYi-123 / 11 nora950817。Codex 16 個 commit（Trial 03，2026-12-04）。"
        "commit 數不等於工作量。",
        "分工內容、姓名、AI 使用揭露文字都必須由兩位確認後再填；Retro Racer / Cat Volleyball 的分工比例待確認。"))
    header(s, "TEAM · CONCLUSION", "分工與心得")
    panel(s, 0.6, 1.8, 5.95, 3.6, line=CYAN)
    s.text(0.85, 1.9, 5.6, 3.45, [[("A  [姓名]", {"color": CYAN, "bold": True})], "大廳平台：Scene、房間、Station",
                                   "經濟與存檔、主線 Quest / Story", "密室 Trial 01–03、終章",
                                   "Neon Cat Maze、Starfall Assault", "Lucky Corner、夾娃娃機、Miao"], size=20, lh=1.3)
    panel(s, 6.8, 1.8, 5.95, 3.6, line=MAG)
    s.text(7.05, 1.9, 5.6, 3.45, [[("B  [姓名]", {"color": MAG, "bold": True})], "Puzzle Maze（敵人、機關、存檔）",
                                   "Neon Brawl", "Cat Territory", "多數小遊戲的 adapter"], size=20, lh=1.3)
    s.text(0.6, 5.55, 12.1, 0.45, "一起做：Retro Racer、Cat Volleyball（比例待確認）", size=20, color=YEL, wrap=False)
    s.text(0.6, 6.1, 12.1, 0.55, "心得：先把介面定好，兩個人分開寫的程式才接得起來", size=24, bold=True, wrap=False)
    s.text(0.6, 6.75, 11.0, 0.4, "分工依 git 紀錄整理（待確認）· AI 工具使用：[待填]", size=18, color=DIM, wrap=False)


# ================================================================================================= BACKUP (changed)
def b_contrib():
    s = bk("Contributions（git 紀錄，待確認）", "TEAM", "被問到分工時；內容必須由兩位確認。",
           "git shortlog -sn HEAD -- <path>（見第 15 頁備註）；docs/presentation/TEAM_CONTRIBUTIONS.md",
           "commit 數不等於工作量。Codex 16 個 commit 為 AI 程式助理（Trial 03，2026-12-04），必須在 AI 揭露中說明。")
    panel(s, 0.6, 1.8, 5.95, 4.6, line=CYAN)
    s.text(0.85, 1.9, 5.6, 4.4, [[("A（YongYi-123）", {"color": CYAN, "bold": True})], "Game / Scene / 房間 / Station",
                                  "PlayerProfile / 經濟 / 存檔", "Quest / Story / Trial 01–03 / Finale",
                                  "Neon Cat Maze、Starfall Assault", "Lucky Corner、NEON CLAW、Miao"], size=20, lh=1.35)
    panel(s, 6.8, 1.8, 5.95, 4.6, line=MAG)
    s.text(7.05, 1.9, 5.6, 4.4, [[("B（nora950817）", {"color": MAG, "bold": True})], "Puzzle Maze（111 commits）", "Neon Brawl（41）",
                                  "Cat Territory / Minesweeper", "多數 adapter、Retro Racer（32）"], size=20, lh=1.35)
    s.text(0.6, 6.6, 12.1, 0.5, "共同：Retro Racer、Cat Volleyball · AI：Codex（Trial 03）＋[待填]", size=19, color=DIM, wrap=False)


def b_limits():
    s = bk("Limitations & Future", "HONESTY", "被問到缺點與改進方向時。",
           "player_profile.py（約 1,002 行）；local_session.py EVENT_HANDLERS；quests.py:857 handle / :985 _met；puzzle_maze/puzzles.py PuzzleManager.update；"
           "rewards.py settle / settle_result；retro_racer_scene.py load_retro_racer（sys.modules）；machine.py:216 ArcadeMachine 不是 Station",
           "每一點都附改進方向。沒有使用 abc / Protocol 是寫法選擇（以基底類別 + NotImplementedError 表達抽象），不列為缺點。")
    rows = [("崩潰時 Token 不退", "存入未結算的 PlaySession，啟動時處理"), ("PlayerProfile 約 1,000 行", "拆成 Wallet、Stats、Story，由 Profile 組合"),
            ("事件類型是字串", "改成 Enum 或事件 dataclass"), ("任務條件是 if 鏈", "改成 Strategy：每種 trigger 一個類別"),
            ("PuzzleManager 用 isinstance", "把行為移進各 PuzzleObject 子類別"), ("settle / settle_result 重複", "共用一個守衛方法"),
            ("Retro Racer 用 sys.modules", "整理成正式 package 入口")]
    y = 1.8
    for a, b_ in rows:
        s.text(0.6, y, 5.6, 0.66, a, size=20, color=WARN, bold=True, anchor="m", wrap=False)
        s.text(6.3, y, 6.5, 0.66, b_, size=20, anchor="m", wrap=False)
        y += 0.74


# ================================================================================================= checks
CJK = re.compile(r"[⺀-鿿　-〿＀-￯]")


def plain(p):
    if isinstance(p, str):
        return p
    return "".join(r if isinstance(r, str) else r[0] for r in p)


def fallback_check(slides):
    """No-wrap text must still fit if Consolas / JhengHei are replaced by wider fallback fonts:
    mono 0.61 em per Latin character, UI 0.58 em, CJK 1.0 em (every common fallback is at most this wide)."""
    out = []
    for s in slides:
        for op in s.ops:
            if op[0] != "text":
                continue
            _, x, y, w, h, paras, size, color, bold, fam, align, anchor, lh, after, wrap = op
            if wrap:
                continue
            per = 0.61 if fam == "mono" else 0.58
            for p in paras:
                t = plain(p)
                em = sum(1.0 if CJK.match(ch) else per for ch in t)
                need = em * size / 72
                if need > w + 0.02:
                    out.append(f"[{s.title}] fallback width {need:.2f}in > {w:.2f}in :: {t[:50]}")
    return out


def fit_backups(slides):
    """Q&A backup slides only: shrink a no-wrap line (never below 15 pt) until it also fits the fallback-font width."""
    log = []
    for s in slides:
        if not s.backup:
            continue
        for i, op in enumerate(s.ops):
            if op[0] != "text" or op[14]:
                continue
            w, size, fam = op[3], op[6], op[9]
            per = 0.61 if fam == "mono" else 0.58
            need = max(sum(1.0 if CJK.match(ch) else per for ch in plain(p)) for p in op[5]) * size / 72
            if need > w:
                new_size = max(15, int(size * w / need))
                s.ops[i] = op[:6] + (new_size,) + op[7:]
                log.append(f"[{s.title}] {size}->{new_size} pt :: {plain(op[5][0])[:40]}")
    return log


# ================================================================================================= build
def main():
    V.crop("game_complete", (0.5, 0.62, 1.0, 1.0), "hud_quest")
    for fn in (s01_title, s02_world, s03_arch, s04_scenes, s05_stations, s06_minigames, s07_token, s08_observer,
               s09_story, s10_trial02, s11_enemies, s12_puzzle, s13_demo, s14_quality, s15_team,
               V.b_class, V.b_stations, V.b_observer, V.b_settlement, V.b_puzzle_arch, V.b_story, V.b_algorithms,
               V.b_code_solvers, V.b_save, V.b_testing, V.b_python, b_limits, b_contrib, V.b_backup_demo, V.b_more_clips):
        fn()
    slides = V.SLIDES
    for line in fit_backups(slides):
        print("   shrunk:", line)
    bg = os.path.join(V.ASSETS, "bg.png")
    nb = 0
    for i, s in enumerate(slides, 1):
        label = str(i) if not s.backup else f"B{(nb := nb + 1)}"
        s.ops.append(("text", 11.9, 7.05, 0.85, 0.35, [label], 14, DIM, False, "mono", "r", "t", 1.1, 0, False))
    for f in os.listdir(PREVIEW):
        os.remove(os.path.join(PREVIEW, f))
    pngs = []
    for i, s in enumerate(slides, 1):
        p = os.path.join(PREVIEW, f"slide_{i:02d}.png")
        E.render_png(s, bg, p, i, s.title)
        pngs.append(p)
    E.build_pptx(slides, bg, OUT + ".pptx", None)
    import fitz
    doc = fitz.open()
    for p in pngs:
        page = doc.new_page(width=E.W_IN * 72, height=E.H_IN * 72)
        jp = p[:-4] + ".jpg"
        Image.open(p).convert("RGB").save(jp, quality=88)
        page.insert_image(page.rect, filename=jp)
        os.remove(jp)
    doc.save(OUT + ".pdf")
    print("slides:", len(slides), "main:", sum(not s.backup for s in slides))
    print("overflow warnings:", len(E.OVERFLOWS))
    for o in E.OVERFLOWS:
        print("  ", o)
    fb = fallback_check(slides)
    print("fallback-font warnings:", len(fb))
    for o in fb:
        print("  ", o)


if __name__ == "__main__":
    main()
