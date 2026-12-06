"""The main quest's screens: the corner objective tracker, the NEW MAIN QUEST / LEGACY PROTOCOL banner and the
Quest Log (Q). All pixel-art neon panels from ui.py, drawn on the same 400x300 canvas as the rooms.

* ObjectiveTracker  small, bottom-right, sitting just above the TOKENS / TICKETS box (so it never covers the wallet,
                    the controls box on the left, a machine prompt or the player). A little pulse when the objective
                    or its progress changes.
* QuestBanner       slides in from the top for a few seconds, one announcement after another, then leaves.
* QuestLogUI        a room modal: main quest, current objective, completed quests, Miao Meow's hint, secret items
                    and trials, the wallet. Q or ESC closes it. It never opens the quest system's own state: it only reads.
"""
from collections import deque

import pygame

from font import get_font
from gfx import scale_color
from hud import _ticket_icon, _token_icon
from miao_meow import miao_frame
from quests import (CH2_SYMBOLS, CHAPTERS, FINAL_CHAPTER_TITLE, SECRET_ITEM_CLAW, SECRET_ITEMS, SECRET_ITEMS_NEEDED,
                    SECRET_TRIALS_NEEDED, objective_text)
from symbol_art import symbol_image
from settings import BACK_KEYS, Col, VIEW_H, VIEW_W
from story_dialogue import framed_portrait, solid_panel
from ui import dim_screen, draw_text, wrap_text


def _key_chip(surf, key, pos, color=Col.CYAN):
    w = get_font().size(key)[0] + 6
    r = pygame.Rect(pos, (w, 11))
    pygame.draw.rect(surf, Col.PANEL, r)
    pygame.draw.rect(surf, color, r, 1)
    draw_text(surf, key, (r.x + 3, r.y + 2), color)
    return r


def _star(surf, cx, cy, color, size=3):
    for d in range(-size, size + 1):
        surf.set_at((cx + d, cy), color)
        surf.set_at((cx, cy + d), color)
    for d in (-1, 1):
        surf.set_at((cx + d, cy + d), scale_color(color, 0.7))
        surf.set_at((cx + d, cy - d), scale_color(color, 0.7))


SYMBOLS_QUEST = "ch2_secret_item"       # the quest step whose tracker counts Chapter 02's recovered symbols


# ------------------------------------------------------------------ objective tracker
class ObjectiveTracker:
    """A collapsible quest drawer on the right edge, just above the TOKENS / TICKETS box(es).

    Normally only a small tab shows (a "!" over the key that opens it, TAB). It slides out to the left when

      * a quest starts, or its progress / completion changes: it opens by itself for AUTO_TIME seconds, then folds away
      * the player presses TAB (the story director passes the key on): open until TAB again

    and it is hidden (fades away) while a cutscene, a dialogue, the Quest Log or any other window is open, and is simply
    not drawn while another scene (a minigame) is on top. The panel inside:

        MAIN QUEST                [Q]       <- small label on the left, the Q shortcut (Quest Log) alone in the right corner
        ------------------------------
        THE WAY OUT                         <- the title (wraps onto more rows when it is long)
        ITEMS 0/3    TRIALS 0/3             <- the objective, or the two secret counters
        TAB HIDE                            <- what the other key does

    It is as wide as its text needs (MIN_W..MAX_W, never wider than the free space between the controls box and the tab),
    has one border and no glow on the text, and never overflows: long titles and objectives wrap onto more rows."""
    PAD = 6                     # space between the border and the text
    GAP = 8                     # minimum space between two things on the same row
    ROW = 10                    # row pitch of wrapped text
    MIN_W, MAX_W = 118, 190
    TAB_SIZE = (21, 30)         # the always-visible handle
    AUTO_TIME = 3.0             # seconds it stays open by itself after a change
    SLIDE_TIME = 0.22           # seconds to slide fully open or shut
    FADE_TIME = 0.15            # seconds to fade away / back while a window is open

    def __init__(self, manager):
        self.manager = manager
        self.pulse = 0.0
        self.appear = 0.0       # 0..1: faded away .. shown (windows and cutscenes take it to 0)
        self.slide = 0.0        # 0..1: folded .. fully out
        self.pinned = False     # the player opened it with TAB and it stays open
        self.auto_left = 0.0    # seconds of automatic opening still to go (counted only while it is visible)
        self._cache = (None, None)
        self._icon = None
        manager.on_change(self._changed)

    # ------------------------------------------------------------ behaviour
    def _changed(self, kind):
        if kind in ("progress", "complete", "opening"):
            self.pulse = 1.0
            self.auto_left = self.AUTO_TIME

    @property
    def wants_open(self):
        return self.pinned or self.auto_left > 0

    def toggle(self):
        """TAB: if it is open (by hand or by itself) fold it; otherwise open it and keep it open."""
        if self.wants_open:
            self.pinned = False
            self.auto_left = 0.0
        else:
            self.pinned = True

    def update(self, dt, visible=True):
        """`visible`: no cutscene, dialogue or window is covering the screen. The automatic 3 seconds only run while it is."""
        shown = visible and self.manager.opening_done and self.manager.active is not None
        step_fade = dt / self.FADE_TIME
        self.appear = min(1.0, self.appear + step_fade) if shown else max(0.0, self.appear - step_fade)
        self.pulse = max(0.0, self.pulse - dt / 1.0)
        if shown:
            self.auto_left = max(0.0, self.auto_left - dt)
        target = 1.0 if (shown and self.wants_open) else 0.0
        step = dt / self.SLIDE_TIME
        self.slide = min(target, self.slide + step) if self.slide < target else max(target, self.slide - step)

    @property
    def eased(self):
        """The slide with a soft start and stop (smoothstep)."""
        s = self.slide
        return s * s * (3 - 2 * s)

    # ------------------------------------------------------------ layout (separate from drawing so it can be tested)
    def _detail(self):
        """The third line: the objective, or [(text, colour), ...] groups for the secret counters."""
        m, q = self.manager, self.manager.active
        if q.trigger[0] == "counters":
            return [(f"ITEMS {m.secret_items}/{SECRET_ITEMS_NEEDED}", Col.CYAN if m.secret_items < SECRET_ITEMS_NEEDED else Col.GREEN),
                    (f"TRIALS {m.secret_trials}/{SECRET_TRIALS_NEEDED}",
                     Col.PURPLE if m.secret_trials < SECRET_TRIALS_NEEDED else Col.GREEN)]
        earned = m.earnings_check(q)
        if earned and (earned[0] < earned[1] or earned[2] < earned[3]):           # guide the player to EARN enough first
            tk, need_k, tt, need_t = earned
            return [(m.hud_text(), Col.TEXT), (f"TOKENS EARNED {tk}/{need_k}", Col.GREEN if tk >= need_k else Col.YELLOW),
                    (f"TICKETS EARNED {tt}/{need_t}", Col.GREEN if tt >= need_t else Col.YELLOW)]
        if q.id == SYMBOLS_QUEST:                                               # Chapter 02: only the count, never the symbols
            found = m.clues_found
            return [(m.hud_text(), Col.TEXT),
                    (f"SYMBOLS {found}/{len(CH2_SYMBOLS)}", Col.GREEN if found >= len(CH2_SYMBOLS) else Col.YELLOW)]
        return [(m.hud_text(), Col.TEXT)]

    def layout(self, max_width=None):
        """Where everything in the panel goes: {"size", "label", "chip", "title": [(text, Rect)], "detail": [(text, colour, Rect)],
        "hint": Rect}. All rects are inside the panel with PAD to spare; none overlap. `max_width` caps the panel."""
        font = get_font()
        q = self.manager.active
        cap = min(self.MAX_W, max_width or self.MAX_W)
        inner_cap = cap - 2 * self.PAD
        label, chip_w = "MAIN QUEST", font.size("Q")[0] + 6
        header_w = font.size(label)[0] + self.GAP + chip_w
        title_rows = wrap_text(q.title.upper(), inner_cap)
        groups = self._detail()
        if len(groups) == 1:
            detail_rows = [[(row, groups[0][1])] for row in wrap_text(groups[0][0], inner_cap)]
        else:
            joined = sum(font.size(t)[0] for t, _ in groups) + self.GAP * 2 * (len(groups) - 1)
            detail_rows = [groups] if joined <= inner_cap else \
                [[(row, colour)] for text, colour in groups for row in wrap_text(text, inner_cap)]
        hint = "TAB HIDE"
        content_w = max([header_w, font.size(hint)[0]] + [font.size(r)[0] for r in title_rows]
                        + [sum(font.size(t)[0] for t, _ in row) + self.GAP * 2 * (len(row) - 1) for row in detail_rows])
        w = max(self.MIN_W, min(cap, content_w + 2 * self.PAD))
        y = self.PAD
        label_rect = pygame.Rect(self.PAD, y, font.size(label)[0], 7)
        chip_rect = pygame.Rect(w - self.PAD - chip_w, y - 1, chip_w, 11)
        y += 15                                                             # header row + a hairline + air
        title = []
        for row in title_rows:
            title.append((row, pygame.Rect(self.PAD, y, font.size(row)[0], 7)))
            y += self.ROW
        y += 2
        detail = []
        for row in detail_rows:
            x = self.PAD
            for text, colour in row:
                r = pygame.Rect(x, y, font.size(text)[0], 7)
                detail.append((text, colour, r))
                x = r.right + self.GAP * 2 if len(row) > 1 else r.right
            y += self.ROW
        hint_rect = pygame.Rect(self.PAD, y + 1, font.size(hint)[0], 7)
        h = hint_rect.bottom + self.PAD - 1
        return {"size": (w, h), "label": label_rect, "chip": chip_rect, "title": title, "detail": detail,
                "hint": hint_rect, "rule_y": self.PAD + 11}

    def _anchor(self, room):
        """(right edge, bottom edge) the drawer hangs from: the right margin, just above the wallet box(es)."""
        tops = [h.rect.top for h in room.huds if getattr(h, "rect", None) is not None]
        return VIEW_W - 4, (min(tops) if tops else VIEW_H - 34) - 3

    def tab_rect(self, room):
        right, bottom = self._anchor(room)
        w, h = self.TAB_SIZE
        return pygame.Rect(right - w, bottom - h, w, h)

    def _free_width(self, room):
        """The width the panel may use: from the tab back to the controls box (plus a gap)."""
        box = getattr(getattr(room, "instructions", None), "image", None)
        left = (4 + box.get_width() + 8) if box is not None else 0
        return self.tab_rect(room).left - 1 - max(left, 0)

    def panel_rect(self, room):
        """The panel when it is fully out (the tab sits against its right edge)."""
        size = self._image(room).get_size()
        tab = self.tab_rect(room)
        return pygame.Rect(tab.left - 1 - size[0], tab.bottom - size[1], *size)

    def rect(self, room, animated=True):
        """What is on screen right now: the tab plus however much of the panel has slid out. (animated=False: the tab plus
        the whole panel.)"""
        tab = self.tab_rect(room)
        s = self.eased if animated else 1.0
        if s <= 0:
            return tab
        panel = self.panel_rect(room)
        out = int(round(panel.w * s))
        return tab.union(pygame.Rect(tab.left - 1 - out, panel.top, out, panel.h))

    # ------------------------------------------------------------ drawing
    def _image(self, room=None):
        q = self.manager.active
        lit = self.pulse > 0 and int(self.pulse * 8) % 2 == 0
        free = self._free_width(room) if room is not None else self.MAX_W
        spec = self.layout(free)
        key = (q.id, tuple(t for t, _, _ in spec["detail"]), tuple(c for _, c, _ in spec["detail"]), lit, spec["size"])
        if self._cache[0] == key:
            return self._cache[1]
        w, h = spec["size"]
        img = solid_panel(w, h, Col.YELLOW if lit else Col.MAGENTA, None, 240)
        draw_text(img, "MAIN QUEST", spec["label"].topleft, scale_color(Col.MAGENTA, 0.95))
        _key_chip(img, "Q", spec["chip"].topleft, Col.CYAN)
        img.fill(scale_color(Col.MAGENTA, 0.45), (self.PAD, spec["rule_y"], w - 2 * self.PAD, 1))
        for text, rect in spec["title"]:
            draw_text(img, text, rect.topleft, Col.YELLOW)
        for text, colour, rect in spec["detail"]:
            draw_text(img, text, rect.topleft, colour)
        draw_text(img, "TAB HIDE", spec["hint"].topleft, scale_color(Col.TEXT_MUTED, 0.85))
        self._cache = (key, img)
        return img

    def _tab_image(self, lit):
        key = ("tab", lit)
        if self._icon is None or self._icon[0] != key:
            w, h = self.TAB_SIZE
            img = solid_panel(w, h, Col.YELLOW if lit else Col.MAGENTA, None, 240)
            draw_text(img, "!", (w // 2, 5), Col.YELLOW, 2, "midtop")
            draw_text(img, "TAB", (w // 2, h - 11), scale_color(Col.TEXT_MUTED, 0.95), anchor="midtop")
            self._icon = (key, img)
        return self._icon[1]

    def draw(self, surf, room):
        if self.appear <= 0 or not self.manager.opening_done or self.manager.active is None:
            return
        lit = self.pulse > 0 and int(self.pulse * 8) % 2 == 0
        tab = self.tab_rect(room)
        if self.slide > 0:                                                  # the panel slides out from behind the tab
            panel = self._image(room)
            x = tab.left - 1 - int(round(panel.get_width() * self.eased))
            panel.set_alpha(int(255 * self.appear))
            clip = surf.get_clip()
            surf.set_clip(pygame.Rect(0, 0, tab.left, VIEW_H))
            surf.blit(panel, (x, tab.bottom - panel.get_height()))
            surf.set_clip(clip)
        icon = self._tab_image(lit)
        icon.set_alpha(int(255 * self.appear))
        surf.blit(icon, tab)


# ------------------------------------------------------------------ banner
class QuestBanner:
    """NEW MAIN QUEST / LEGACY PROTOCOL ACTIVE, from the top edge, one at a time."""
    SLIDE = 0.35
    HOLD = {"quest": 3.4, "protocol": 4.6}

    def __init__(self):
        self.queue = deque()
        self.current = None
        self.age = 0.0
        self._images = {}

    @property
    def busy(self):
        return self.current is not None or bool(self.queue)

    def push(self, notification):
        self.queue.append(notification)

    def clear(self):
        self.queue.clear()
        self.current = None

    def update(self, dt):
        if self.current is None:
            if self.queue:
                self.current, self.age = self.queue.popleft(), 0.0
            return
        self.age += dt
        if self.age >= self.SLIDE * 2 + self.HOLD[self.current.kind]:
            self.current = None

    def _make(self, n):
        font = get_font()
        if n.kind == "protocol":
            w, h = 262, 52
            img = solid_panel(w, h, Col.GREEN, scale_color(Col.GREEN, 0.5), 246)
            draw_text(img, n.lines[0], (w // 2, 8), Col.GREEN, 1, "midtop", glow=(8, 60, 22))
            img.fill(scale_color(Col.GREEN, 0.5), (14, 20, w - 28, 1))
            draw_text(img, n.lines[1], (w // 2, 26), Col.TEXT, anchor="midtop")
            draw_text(img, n.lines[2], (w // 2, 37), Col.TEXT, anchor="midtop")
            return img
        q = n.quest
        w = max(236, font.size(q.title.upper())[0] * 2 + 28)
        rows = wrap_text("OBJECTIVE: " + objective_text(q).rstrip("."), w - 30)
        h = 46 + len(rows) * 10
        img = solid_panel(w, h, Col.MAGENTA, Col.YELLOW, 246)
        draw_text(img, "NEW MAIN QUEST", (w // 2, 7), Col.YELLOW, 1, "midtop", glow=scale_color(Col.MAGENTA, 0.9))
        img.fill(scale_color(Col.MAGENTA, 0.7), (14, 19, w - 28, 1))
        draw_text(img, q.title, (w // 2, 25), Col.CYAN, 2, "midtop", glow=scale_color(Col.CYAN, 0.4))
        for i, row in enumerate(rows):
            draw_text(img, row, (w // 2, 45 + i * 10), Col.TEXT_MUTED, anchor="midtop")
        for sx in (11, w - 12):
            _star(img, sx, 11, Col.YELLOW, 3)
        return img

    def draw(self, surf):
        if self.current is None:
            return
        n = self.current
        img = self._images.get(id(n))
        if img is None:
            img = self._images[id(n)] = self._make(n)
        total = self.SLIDE * 2 + self.HOLD[n.kind]
        k = min(1.0, self.age / self.SLIDE, (total - self.age) / self.SLIDE)
        ease = 1 - (1 - max(0.0, k)) ** 3
        y = int(-img.get_height() + (img.get_height() + 8) * ease)
        surf.blit(img, img.get_rect(midtop=(VIEW_W // 2, y)))


# ------------------------------------------------------------------ the quest log
def _gem_icon(index, found):
    s = pygame.Surface((16, 16), pygame.SRCALPHA)
    c = (Col.CYAN, Col.MAGENTA, Col.YELLOW)[index % 3]
    pygame.draw.rect(s, (8, 6, 20, 255), (0, 0, 16, 16), border_radius=2)
    pygame.draw.rect(s, c if found else (70, 60, 110), (0, 0, 16, 16), 1, border_radius=2)
    if found:
        pygame.draw.polygon(s, c, [(8, 2), (13, 7), (8, 13), (3, 7)])
        pygame.draw.polygon(s, tuple(int(v * 0.55) for v in c), [(8, 7), (13, 7), (8, 13)])
        s.set_at((6, 5), (255, 255, 255))
    else:
        for x, y in ((7, 4), (8, 4), (9, 5), (9, 6), (8, 7), (8, 8), (8, 10)):
            s.set_at((x, y), (86, 76, 130))
    return s


def _door_icon(done, locked):
    s = pygame.Surface((16, 16), pygame.SRCALPHA)
    border = Col.GREEN if done else ((70, 60, 110) if locked else Col.PURPLE)
    pygame.draw.rect(s, (8, 6, 20, 255), (0, 0, 16, 16), border_radius=2)
    pygame.draw.rect(s, border, (0, 0, 16, 16), 1, border_radius=2)
    pygame.draw.rect(s, (36, 26, 66), (4, 3, 8, 11))
    pygame.draw.rect(s, border, (4, 3, 8, 11), 1)
    if done:
        for x, y in ((5, 8), (6, 9), (7, 10), (8, 9), (9, 8), (10, 7), (11, 6)):
            s.set_at((x, y), Col.GREEN)
    else:
        pygame.draw.rect(s, (130, 120, 180), (6, 8, 4, 4))
        pygame.draw.rect(s, (130, 120, 180), (7, 6, 2, 3), 1)
    return s


class QuestLogUI:
    """The Quest Log modal (Q). Read-only view of the QuestManager plus one profile's wallet.

    Page 1 is the overview. Once Chapter 02 is open there is a second page (LEFT / RIGHT or A / D turns it):
    CHAPTER 02 THE FORGOTTEN GAMES, RECOVERED SYMBOLS, always in the lock's order I, II, III, a found symbol with the
    game it came from and an unknown one as ???. It stays readable after the chapter is over."""
    hides_hud = False
    PAGE_KEYS = {pygame.K_LEFT: -1, pygame.K_a: -1, pygame.K_RIGHT: 1, pygame.K_d: 1}

    def __init__(self, manager, profile, on_close=None):
        self.manager = manager
        self.profile = profile
        self.on_close = on_close
        self.closed = False
        self.time = 0.0
        self.page = 0
        self._hint_face = framed_portrait(miao_frame(eyes="happy", level=3), 2)

    @property
    def pages(self):
        """The page names, in order."""
        pages = ["OVERVIEW"]
        if self.manager.chapter_two_open:
            pages.append("CHAPTER 02")
        if self.manager.secret_items:
            pages.append("SECRET ITEMS")
        if self.manager.memory_fragments:
            pages.append("MEMORIES")
        return tuple(pages)

    def handle_event(self, event):
        if self.closed or event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_q or event.key in BACK_KEYS:
            self.close()
        elif event.key in self.PAGE_KEYS and len(self.pages) > 1:
            self.page = (self.page + self.PAGE_KEYS[event.key]) % len(self.pages)

    def symbol_rows(self):
        """[(numeral, shown symbol, source line)] for RECOVERED SYMBOLS: fixed order I, II, III; ??? until found."""
        return [(numeral, symbol or "???", f"FOUND IN {game}" if symbol else "NOT FOUND YET")
                for numeral, symbol, game in self.manager.recovered_symbols()]

    def close(self):
        if not self.closed:
            self.closed = True
            if self.on_close:
                self.on_close()

    def update(self, dt):
        self.time += dt

    def draw(self, surf):
        m = self.manager
        dim_screen(surf, 210)
        x, y, w, h = 20, 10, 360, 280
        surf.blit(solid_panel(w, h, Col.CYAN, Col.MAGENTA, 250), (x, y))
        draw_text(surf, "QUEST LOG", (x + w // 2, y + 8), Col.YELLOW, 2, "midtop", glow=scale_color(Col.MAGENTA, 0.9))
        surf.fill(scale_color(Col.CYAN, 0.6), (x + 12, y + 26, w - 24, 1))
        self.page = min(self.page, len(self.pages) - 1)
        if len(self.pages) > 1:
            draw_text(surf, f"< PAGE {self.page + 1}/{len(self.pages)} >", (x + w - 12, y + 11),
                      scale_color(Col.TEXT_MUTED, 0.95), anchor="topright")
        if self.pages[self.page] == "CHAPTER 02":
            self._symbols_page(surf, x, y, w, h)
            return
        if self.pages[self.page] == "SECRET ITEMS":
            self._items_page(surf, x, y, w, h)
            return
        if self.pages[self.page] == "MEMORIES":
            self._memories_page(surf, x, y, w, h)
            return
        q = m.active
        lx = x + 14

        # ---- main quest + current objective
        draw_text(surf, "MAIN QUEST", (lx, y + 33), Col.CYAN)
        draw_text(surf, (q.title if q else "ALL QUESTS DONE"), (lx, y + 44), Col.YELLOW, glow=scale_color(Col.YELLOW, 0.3))
        draw_text(surf, "CURRENT OBJECTIVE", (lx, y + 62), Col.CYAN)
        if q:
            for i, row in enumerate(wrap_text(m.objective_text(q), 190)[:3]):
                draw_text(surf, row, (lx + 8, y + 74 + i * 10), Col.TEXT)
            p = m.progress(q)
            earned = m.earnings_check(q)
            if earned:                                          # lifetime earnings against the milestone (never the wallet)
                tk, need_k, tt, need_t = earned
                draw_text(surf, f"TOKENS EARNED {tk}/{need_k}", (lx + 8, y + 103), Col.GREEN if tk >= need_k else Col.YELLOW)
                draw_text(surf, f"TICKETS EARNED {tt}/{need_t}", (lx + 8, y + 111), Col.GREEN if tt >= need_t else Col.YELLOW)
            elif q.id == SYMBOLS_QUEST:                       # only the count here; page 2 lists the symbols
                found = m.clues_found
                draw_text(surf, f"SYMBOLS {found}/{len(CH2_SYMBOLS)}", (lx + 8, y + 103),
                          Col.GREEN if found >= len(CH2_SYMBOLS) else Col.YELLOW)
                draw_text(surf, "RIGHT: RECOVERED SYMBOLS", (lx + 8, y + 111), scale_color(Col.TEXT_MUTED, 0.9))
            elif p:
                bar = pygame.Rect(lx + 8, y + 106, 120, 5)
                pygame.draw.rect(surf, (40, 30, 80), bar)
                pygame.draw.rect(surf, Col.CYAN, (bar.x, bar.y, int(bar.w * p[0] / p[1]), 5))
                pygame.draw.rect(surf, scale_color(Col.CYAN, 0.55), bar, 1)
                draw_text(surf, f"{p[0]}/{p[1]}", (bar.right + 6, bar.y - 1), Col.CYAN)
            surf.fill(Col.YELLOW, (lx, y + 75, 2, 2))
        if m.protocol_active:
            self._chapters(surf, lx, y + 122)
        else:
            self._completed(surf, lx, y + 122)
        self._right(surf, x, y, w, h)

    ITEM_TEXT = {"retro_racer_reverse_gear": "A little gear that only turns the other way.",
                 "claw_secret_reward": "A shining golden cat from the old claw machine. It waited a very long time for you.",
                 "dungeon_grey_pixel": "One grey pixel from the deepest maze. Smaller than it looks."}

    def item_rows(self):
        """[(slot, name, description or None)] for the SECRET ITEMS page. Story items: they can be read here, never used,
        sold or spent (the Golden Cat Plushie is also in the bag, where it is a collectible)."""
        out = []
        for item in SECRET_ITEMS:
            found = self.manager.has_secret_item(item.key)
            name = "GOLDEN CAT PLUSHIE" if item.key == "claw_secret_reward" else item.name
            out.append((item.slot, name if found else "???", self.ITEM_TEXT.get(item.key, "") if found else None))
        return out

    def _items_page(self, surf, x, y, w, h):
        m = self.manager
        lx = x + 20
        draw_text(surf, "SECRET ITEMS", (lx, y + 36), Col.YELLOW, glow=scale_color(Col.YELLOW, 0.3))
        draw_text(surf, f"{m.secret_items}/{SECRET_ITEMS_NEEDED}", (x + w - 20, y + 36),
                  Col.GREEN if m.secret_items == SECRET_ITEMS_NEEDED else Col.YELLOW, anchor="topright")
        for i, (slot, name, text) in enumerate(self.item_rows()):
            row = pygame.Rect(lx, y + 54 + i * 44, w - 40, 40)
            known = text is not None
            pygame.draw.rect(surf, (14, 9, 34), row)
            pygame.draw.rect(surf, scale_color(Col.CYAN if known else Col.TEXT_MUTED, 0.5), row, 1)
            surf.blit(_gem_icon(i, known), (row.x + 6, row.y + 12))
            draw_text(surf, f"{slot:02d}  {name}", (row.x + 30, row.y + 6), Col.TEXT if known else scale_color(Col.TEXT_MUTED, 0.8))
            for k, line in enumerate(wrap_text(text or "NOT FOUND YET.", row.w - 40)[:2]):
                draw_text(surf, line, (row.x + 30, row.y + 18 + k * 10), scale_color(Col.TEXT_MUTED, 0.95))
        draw_text(surf, "STORY ITEMS: READ THEM HERE. THEY CANNOT BE USED, SOLD OR SPENT.", (x + w // 2, y + h - 52),
                  scale_color(Col.TEXT_MUTED, 0.9), anchor="midtop")
        r = _key_chip(surf, "Q", (x + w // 2 - 54, y + h - 20), Col.CYAN)
        draw_text(surf, "/ ESC   CLOSE", (r.right + 5, y + h - 18), Col.TEXT_MUTED)

    def memory_rows(self):
        """[(number, title, [summary lines] or None)] for the MEMORIES page: only a Memory Fragment that is kept shows its
        story (THE DREAM / THE JOY / THE CHOICE); the others stay ???. Nothing here is an item or can be spent."""
        from finale_script import FRAGMENTS
        return [(f["number"], f["title"], f["summary"] if self.manager.has_memory_fragment(f["id"]) else None) for f in FRAGMENTS]

    def _memories_page(self, surf, x, y, w, h):
        m = self.manager
        lx = x + 20
        draw_text(surf, "MEMORY FRAGMENTS", (lx, y + 36), Col.YELLOW, glow=scale_color(Col.YELLOW, 0.3))
        draw_text(surf, f"{m.memory_fragments}/3", (x + w - 20, y + 36), Col.GREEN if m.memory_fragments == 3 else Col.YELLOW,
                  anchor="topright")
        for i, (number, title, summary) in enumerate(self.memory_rows()):
            row = pygame.Rect(lx, y + 54 + i * 44, w - 40, 40)
            known = summary is not None
            pygame.draw.rect(surf, (14, 9, 34), row)
            pygame.draw.rect(surf, scale_color(Col.CYAN if known else Col.TEXT_MUTED, 0.5), row, 1)
            draw_text(surf, f"{number:02d}", (row.x + 8, row.y + 14), Col.YELLOW if known else scale_color(Col.TEXT_MUTED, 0.8), 2)
            draw_text(surf, title if known else "???", (row.x + 42, row.y + 5), Col.TEXT if known else scale_color(Col.TEXT_MUTED, 0.8))
            for k, line in enumerate(summary or ("NOT RECOVERED YET.",)):
                draw_text(surf, line, (row.x + 42, row.y + 17 + k * 10), scale_color(Col.TEXT_MUTED, 0.95))
        draw_text(surf, "MEMORIES ARE KEPT, NOT COLLECTED. THEY CANNOT BE SPENT.", (x + w // 2, y + h - 52),
                  scale_color(Col.TEXT_MUTED, 0.9), anchor="midtop")
        r = _key_chip(surf, "Q", (x + w // 2 - 54, y + h - 20), Col.CYAN)
        draw_text(surf, "/ ESC   CLOSE", (r.right + 5, y + h - 18), Col.TEXT_MUTED)

    def _symbols_page(self, surf, x, y, w, h):
        """CHAPTER 02  THE FORGOTTEN GAMES / RECOVERED SYMBOLS, I II III in that order whatever order they were found."""
        m = self.manager
        lx = x + 20
        draw_text(surf, "CHAPTER 02  THE FORGOTTEN GAMES", (lx, y + 36), Col.YELLOW, glow=scale_color(Col.YELLOW, 0.3))
        draw_text(surf, "RECOVERED SYMBOLS", (lx, y + 52), Col.CYAN)
        found = m.clues_found
        draw_text(surf, f"{found}/{len(CH2_SYMBOLS)}", (x + w - 20, y + 52), Col.GREEN if found == len(CH2_SYMBOLS)
                  else Col.YELLOW, anchor="topright")
        for i, (numeral, symbol, source) in enumerate(self.symbol_rows()):
            row = pygame.Rect(lx, y + 66 + i * 34, w - 40, 30)
            known = symbol != "???"
            pygame.draw.rect(surf, (14, 9, 34), row)
            pygame.draw.rect(surf, scale_color(Col.CYAN if known else Col.TEXT_MUTED, 0.5), row, 1)
            draw_text(surf, numeral, (row.x + 8, row.y + 11), Col.YELLOW if known else scale_color(Col.TEXT_MUTED, 0.8))
            box = pygame.Rect(row.x + 28, row.y + 1, 28, 28)
            pygame.draw.rect(surf, (8, 6, 20), box)
            pygame.draw.rect(surf, scale_color(Col.CYAN if known else Col.TEXT_MUTED, 0.6), box, 1)
            if known:
                image = symbol_image(symbol, fit=26)
                surf.blit(image, image.get_rect(center=box.center))
            else:
                draw_text(surf, "?", box.center, scale_color(Col.TEXT_MUTED, 0.7), anchor="center")
            draw_text(surf, symbol, (box.right + 10, row.y + 6), Col.TEXT if known else scale_color(Col.TEXT_MUTED, 0.8))
            clue, _, _, game = CH2_SYMBOLS[i]
            detail = source if known else m.clue_status(clue)
            draw_text(surf, f"{game}  /  {detail}" if not known else detail,
                      (box.right + 10, row.y + 17), Col.CYAN if m.clue_due(clue) else Col.TEXT_MUTED)
        ty = y + 172
        if m.has_secret_item(SECRET_ITEM_CLAW):
            status, colour = "SECRET ITEM 02 FOUND", Col.GREEN
        elif m.riddle_solved:
            status, colour = "THE PRIZE LOCK IS OPEN. SOMETHING WAITS IN THE CLAW MACHINE.", Col.YELLOW
        elif found == len(CH2_SYMBOLS):
            status, colour = "ALL THREE FOUND. MOCHI MAY KNOW WHAT THEY ARE FOR.", Col.CYAN
        else:
            clue = m.next_clue()
            game = next(name for key, _, _, name in CH2_SYMBOLS if key == clue)
            status, colour = f"ARCADE FLOOR: {game}", Col.CYAN
            if m.clue_due(clue):
                status += " / RETURN TO EXPLORE"
        for i, row in enumerate(wrap_text(status, w - 40)[:2]):
            draw_text(surf, row, (lx, ty + i * 10), colour)
        surf.fill(scale_color(Col.CYAN, 0.45), (x + 12, y + h - 42, w - 24, 1))
        if m.last_clue_challenge is not None:
            clue, feedback = m.last_clue_challenge
            game = next(name for key, _, _, name in CH2_SYMBOLS if key == clue)
            draw_text(surf, f"LAST CHALLENGE: {game}", (lx, y + 204), Col.CYAN)
            draw_text(surf, feedback, (lx, y + 216), Col.TEXT_MUTED)
        draw_text(surf, "ASK MIAO FOR A HINT.", (x + w // 2, y + h - 35),
                  Col.TEXT_MUTED, anchor="midtop")
        r = _key_chip(surf, "Q", (x + w // 2 - 54, y + h - 20), Col.CYAN)
        draw_text(surf, "/ ESC   CLOSE", (r.right + 5, y + h - 18), Col.TEXT_MUTED)

    def chapter_rows(self):
        """[(label, title, state)] for the Quest Log's chapter list; state is "DONE", "NOW" or "LOCKED". A locked chapter
        shows only its name: nothing about where its secret hides or how it is found."""
        m = self.manager
        rows = []
        for ch in CHAPTERS:
            state = "DONE" if m.chapter_unlocked(ch.number) and m.chapter_complete(ch.number) else \
                "NOW" if m.chapter_unlocked(ch.number) else "LOCKED"
            rows.append((f"{ch.number:02d}", ch.title, state))
        rows.append(("FIN", FINAL_CHAPTER_TITLE, "DONE" if m.finale_stage >= 5 else "NOW" if m.finale_unlocked else "LOCKED"))
        return rows

    def _chapters(self, surf, lx, top):
        draw_text(surf, "CHAPTERS", (lx, top), Col.CYAN)
        for i, (label, title, state) in enumerate(self.chapter_rows()):
            oy = top + 12 + i * 10
            color = {"DONE": Col.GREEN, "NOW": Col.YELLOW, "LOCKED": scale_color(Col.TEXT_MUTED, 0.7)}[state]
            if state == "DONE":
                pygame.draw.rect(surf, Col.GREEN, (lx, oy, 7, 7), 1)
                for ox, dy in ((1, 3), (2, 4), (3, 3), (4, 2), (5, 1)):
                    surf.set_at((lx + ox, oy + dy), Col.GREEN)
            elif state == "NOW":
                draw_text(surf, ">", (lx + 1, oy), Col.YELLOW)
            draw_text(surf, f"{label} {title}", (lx + 12, oy), color)

    def _completed(self, surf, lx, top):
        m = self.manager
        y = top - 122
        draw_text(surf, "COMPLETED", (lx, y + 122), Col.CYAN)
        done = m.completed
        if not done:
            draw_text(surf, "NOTHING YET", (lx + 8, y + 134), scale_color(Col.TEXT_MUTED, 0.8))
        for i, quest in enumerate(done[-4:]):
            oy = y + 134 + i * 10
            pygame.draw.rect(surf, Col.GREEN, (lx, oy, 7, 7), 1)
            for ox, dy in ((1, 3), (2, 4), (3, 3), (4, 2), (5, 1)):
                surf.set_at((lx + ox, oy + dy), Col.GREEN)
            draw_text(surf, quest.title.upper(), (lx + 12, oy), scale_color(Col.TEXT_MUTED, 0.9))

    def _right(self, surf, x, y, w, h):
        m = self.manager
        lx = x + 14

        # ---- hint from Miao Meow
        rx = x + 214
        draw_text(surf, "HINT FROM MIAO MEOW", (rx, y + 33), Col.MAGENTA, glow=scale_color(Col.MAGENTA, 0.3))
        surf.blit(self._hint_face, (rx, y + 45))
        hint = m.current_hint()
        draw_text(surf, "TALK TO HER", (rx + 50, y + 90), scale_color(Col.TEXT_MUTED, 0.9))
        draw_text(surf, "FOR MORE HINTS", (rx + 50, y + 100), scale_color(Col.TEXT_MUTED, 0.9))
        box = pygame.Rect(rx, y + 114, 132, 56)
        pygame.draw.rect(surf, (246, 242, 255), box)
        pygame.draw.rect(surf, Col.OUTLINE, box, 1)
        pygame.draw.polygon(surf, (246, 242, 255), [(rx + 16, box.y), (rx + 22, box.y - 6), (rx + 28, box.y)])
        if hint:
            rows = wrap_text(hint, box.w - 10)[:6]
            for i, row in enumerate(rows):
                draw_text(surf, row, (box.x + 5, box.y + 4 + i * 8), Col.OUTLINE)

        # ---- secrets and wallet
        by = y + 186
        surf.fill(scale_color(Col.CYAN, 0.45), (x + 12, by - 6, w - 24, 1))
        unlocked = m.protocol_active
        dim = Col.CYAN if unlocked else scale_color(Col.TEXT_MUTED, 0.8)
        draw_text(surf, "SECRET ITEMS", (lx, by), dim)
        draw_text(surf, f"{m.secret_items}/{SECRET_ITEMS_NEEDED}", (lx + 78, by), dim)
        for i in range(SECRET_ITEMS_NEEDED):
            surf.blit(_gem_icon(i, i < m.secret_items), (lx + i * 22, by + 12))
        tx = x + 118
        dim2 = Col.PURPLE if unlocked else scale_color(Col.TEXT_MUTED, 0.8)
        draw_text(surf, "SECRET TRIALS", (tx, by), dim2)
        draw_text(surf, f"{m.secret_trials}/{SECRET_TRIALS_NEEDED}", (tx + 84, by), dim2)
        for i in range(SECRET_TRIALS_NEEDED):
            surf.blit(_door_icon(i < m.secret_trials, not unlocked), (tx + i * 22, by + 12))
        if not unlocked:
            draw_text(surf, "LOCKED", (lx, by + 32), scale_color(Col.TEXT_MUTED, 0.7))
        wx = x + 246
        draw_text(surf, "WALLET", (wx, by), Col.YELLOW)
        surf.blit(_token_icon(), (wx, by + 14))
        draw_text(surf, "TOKENS", (wx + 11, by + 14), Col.TEXT_MUTED)
        draw_text(surf, f"{self.profile.tokens:02d}", (wx + 96, by + 13), Col.YELLOW, glow=scale_color(Col.YELLOW, 0.4),
                  anchor="topright")
        surf.blit(_ticket_icon(), (wx, by + 27))
        draw_text(surf, "TICKETS", (wx + 11, by + 27), Col.TEXT_MUTED)
        draw_text(surf, f"{self.profile.tickets:03d}", (wx + 96, by + 26), Col.MAGENTA, glow=scale_color(Col.MAGENTA, 0.4),
                  anchor="topright")

        # ---- footer
        surf.fill(scale_color(Col.CYAN, 0.45), (x + 12, y + h - 42, w - 24, 1))
        if unlocked:
            draw_text(surf, "THREE CHAPTERS, IN ORDER. ONE SECRET ITEM AND ONE TRIAL EACH.",
                      (x + w // 2, y + h - 35), scale_color(Col.TEXT_MUTED, 0.95), anchor="midtop")
        else:
            draw_text(surf, "KEEP EXPLORING THE ARCADE WITH MIAO MEOW.", (x + w // 2, y + h - 35),
                      scale_color(Col.TEXT_MUTED, 0.95), anchor="midtop")
        r = _key_chip(surf, "Q", (x + w // 2 - 54, y + h - 20), Col.CYAN)
        draw_text(surf, "/ ESC   CLOSE", (r.right + 5, y + h - 18), Col.TEXT_MUTED)
