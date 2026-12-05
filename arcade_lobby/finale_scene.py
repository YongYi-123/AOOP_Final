"""THE LOST SIGNAL's cinematic scenes.

    CineScene          a tiny scripting engine: a scene's story is a Python generator that yields commands (wait, say,
                       fade, view, do, section, music, tween, sfx). The same generator drives normal play AND skipping:
                       skipping (ESC, then E to confirm) runs the generator at once up to the next `section` marker, so
                       every `do` (the saved milestones, the state changes) still happens and nothing essential is lost.
    LostSignalScene    part A (restore CORE: the terminal, the arcade powering down, the three Memory Fragments) and part B
                       (the archived message: Kevin's recording, Miao remembers, Kevin's farewell).
    ReopeningScene     part D: the doors of HOME open, the first visitors walk in (plays over the real HOME room).
    EndingScene        the title card and the credits.
    ChoiceScene        a two-button question over whatever is below it (open the doors / leave for now).

Every picture comes from finale_art.py and every word from finale_script.py. Music uses the game's existing tracks only
(audio_manager.MUSIC_FILES): nothing new was composed or imported.
"""
import math

import pygame

import finale_art as FA
import finale_script as FS
from font import get_font
from gfx import scale_color
from miao_meow import miao_frame
from quests import (FINALE_CORE_RESTORED, FINALE_CREDITS_SEEN, FINALE_EVENT, FINALE_MIAO_REMEMBERS, FINALE_RECORDING_SEEN)
from scene_base import BaseScene
from settings import CONFIRM_KEYS, VIEW_H, VIEW_W, Col
from story_dialogue import StoryDialogue, solid_panel
from ui import draw_text, wrap_text

GREEN = (110, 255, 170)
SKIP_KEYS = (pygame.K_ESCAPE,)


# ------------------------------------------------------------------ commands
def wait(seconds):
    return ("wait", seconds)


def say(lines, top=False, on_line=None):
    return ("say", tuple(lines), top, on_line)


def do(fn):
    return ("do", fn)


def fade(to, dur=0.6):
    return ("fade", to, dur)


def view(fn):
    return ("view", fn)


def section(name):
    return ("section", name)


def music(theme, duck=None):
    return ("music", theme, duck)


def sfx(name, volume=1.0):
    return ("sfx", name, volume)


def tween(attr, to, dur):
    return ("tween", attr, to, dur)


class CineScene(BaseScene):
    """Runs `script()`, a generator of commands, with a dialogue box, black fades and a skip prompt."""
    music_duck = None

    def __init__(self, game, players=None):
        super().__init__(game)
        self.players = list(players) if players is not None else list(getattr(getattr(game, "hub", None), "avatars", []))
        self.t = 0.0
        self.vt = 0.0
        self.view_fn = None
        self.fade_a = 1.0                       # 0 clear .. 1 black (every scene starts black and fades in)
        self.fading = None                      # (from, to, duration, elapsed)
        self.waiting = 0.0
        self.dialogue = None
        self.tweens = []
        self.theme = None
        self.skipping = False
        self.skip_prompt = False
        self.finished = False
        self.gen = None
        self.section_name = None
        self.sections_seen = []
        self.log = []                           # (kind, detail): what ran, in order (the tests read it)

    # ------------------------------------------------------------ script hooks
    def script(self):
        return iter(())

    def on_finished(self):
        """The script ran out."""

    def on_enter(self):
        self.gen = self.script()
        self._advance()

    @property
    def music_override(self):
        return self.theme

    # ------------------------------------------------------------ engine
    def _play(self, name, volume=1.0):
        audio = getattr(self.game, "audio", None)
        if audio is not None and not self.skipping:
            audio.play(name, volume) if volume != 1.0 else audio.play(name)

    def _advance(self):
        """Run commands until one has to wait (or the script ends). While skipping nothing waits."""
        while not self.finished:
            try:
                cmd = next(self.gen)
            except StopIteration:
                self.finished = True
                self.on_finished()
                return
            kind = cmd[0]
            self.log.append((kind, cmd[1] if kind in ("section", "music", "sfx") else None))
            if kind == "do":
                cmd[1]()
            elif kind == "view":
                self.view_fn, self.vt = cmd[1], 0.0
            elif kind == "section":
                self.section_name = cmd[1]
                self.sections_seen.append(cmd[1])
                self.skipping = False
            elif kind == "music":
                self.theme = cmd[1]
                if len(cmd) > 2 and cmd[2] is not None:
                    self.music_duck = cmd[2]
            elif kind == "sfx":
                self._play(cmd[1], cmd[2])
            elif kind == "tween":
                _, attr, to, dur = cmd
                if self.skipping or dur <= 0:
                    setattr(self, attr, to)
                else:
                    self.tweens.append([attr, getattr(self, attr), to, dur, 0.0])
            elif kind == "fade":
                _, to, dur = cmd
                if self.skipping or dur <= 0:
                    self.fade_a, self.fading = float(to), None
                else:
                    self.fading = (self.fade_a, float(to), dur, 0.0)
                    return
            elif kind == "wait":
                if not self.skipping:
                    self.waiting = cmd[1]
                    return
            elif kind == "say":
                if self.skipping:
                    continue
                _, lines, top, on_line = cmd
                self.dialogue = StoryDialogue(lines, {"players": self.players}, play_sound=self._play, top=top, on_line=on_line)
                return

    def _begin_skip(self):
        self.skip_prompt = False
        self.skipping = True
        self.dialogue, self.waiting, self.fading = None, 0.0, None
        self.fade_a = 0.0
        for attr, _start, to, _dur, _el in self.tweens:
            setattr(self, attr, to)
        self.tweens = []
        self._advance()

    # ------------------------------------------------------------ frame
    def update(self, dt):
        if self.finished and self.dialogue is None:
            return
        self.t += dt
        self.vt += dt
        for tw in self.tweens[:]:
            tw[4] += dt
            k = min(1.0, tw[4] / tw[3])
            setattr(self, tw[0], tw[1] + (tw[2] - tw[1]) * k)
            if k >= 1.0:
                self.tweens.remove(tw)
        if self.skip_prompt:
            return
        if self.dialogue is not None:
            self.dialogue.update(dt)
            if self.dialogue.closed:
                self.dialogue = None
                self._advance()
        elif self.fading is not None:
            a, b, dur, el = self.fading
            el += dt
            self.fade_a = a + (b - a) * min(1.0, el / dur)
            self.fading = (a, b, dur, el)
            if el >= dur:
                self.fade_a, self.fading = b, None
                self._advance()
        elif self.waiting > 0:
            self.waiting -= dt
            if self.waiting <= 0:
                self._advance()

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN or self.finished:
            return
        if self.skip_prompt:
            if event.key == pygame.K_ESCAPE or event.key == pygame.K_n:
                self.skip_prompt = False
            elif event.key in CONFIRM_KEYS:
                self._begin_skip()
            return
        if event.key in SKIP_KEYS and self.can_skip():
            self.skip_prompt = True
            return
        if self.dialogue is not None:
            self.dialogue.handle_event(event)

    def can_skip(self):
        return self.section_name is not None

    # ------------------------------------------------------------ drawing
    def draw_view(self, surf):
        if self.view_fn is not None:
            self.view_fn(surf, self.vt)
        else:
            surf.fill((0, 0, 0))

    def draw_extra(self, surf):
        """Hook: drawn over the picture, under the fade (captions, system text)."""

    def draw(self, surf):
        self.draw_view(surf)
        self.draw_extra(surf)
        if self.fade_a > 0:
            veil = pygame.Surface((VIEW_W, VIEW_H), pygame.SRCALPHA)
            veil.fill((0, 0, 0, int(255 * min(1.0, self.fade_a))))
            surf.blit(veil, (0, 0))
        if self.dialogue is not None:
            self.dialogue.draw(surf)
        if self.can_skip() and not self.skip_prompt and self.fade_a < 0.6 and not self.finished:
            draw_text(surf, "ESC SKIP", (VIEW_W - 6, VIEW_H - 9), scale_color(Col.TEXT_MUTED, 0.7), anchor="topright") \
                if self.dialogue is None else None
        if self.skip_prompt:
            dim = pygame.Surface((VIEW_W, VIEW_H), pygame.SRCALPHA)
            dim.fill((0, 0, 0, 150))
            surf.blit(dim, (0, 0))
            w, h = 232, 56
            x, y = (VIEW_W - w) // 2, (VIEW_H - h) // 2
            surf.blit(solid_panel(w, h, Col.CYAN, Col.MAGENTA, 250), (x, y))
            draw_text(surf, "SKIP THIS SCENE?", (x + w // 2, y + 10), Col.YELLOW, 1, "midtop")
            draw_text(surf, "NOTHING IS LOST. THE STORY STILL COUNTS.", (x + w // 2, y + 24), Col.TEXT_MUTED, anchor="midtop")
            draw_text(surf, "[E] SKIP      [ESC] KEEP WATCHING", (x + w // 2, y + 38), Col.TEXT, anchor="midtop")


# ------------------------------------------------------------------ helpers shared by the finale scenes
def typed(surf, text, pos, t, color=Col.TEXT, rate=46.0, glow=None, anchor=None):
    """`text` revealed `rate` characters per second after time `t` has passed; returns whether it is complete."""
    shown = max(0, int(t * rate))
    part = text[:shown]
    if part:
        draw_text(surf, part, pos, color, glow=glow) if anchor is None else draw_text(surf, part, pos, color, anchor=anchor)
    return shown >= len(text)


def centered(surf, text, y, color, scale=1, glow=None, alpha=255):
    if alpha <= 0:
        return
    if alpha >= 255:
        draw_text(surf, text, (VIEW_W // 2, y), color, scale, "midtop", glow=glow)
        return
    img = pygame.Surface((VIEW_W, 7 * scale + 8), pygame.SRCALPHA)
    draw_text(img, text, (VIEW_W // 2, 2), color, scale, "midtop", glow=glow)
    img.set_alpha(alpha)
    surf.blit(img, (0, y - 2))


# ------------------------------------------------------------------ KEVIN'S FACE, line by line
KEVIN_FACE = {
    "Hey! Is this thing": dict(eyes="open", brow=1, gaze=0),
    "Oh, okay.": dict(eyes="open", base="smile", brow=0),
    "If you're watching": dict(eyes="open", base="smile", brow=0, gaze=1),
    "Honestly": dict(eyes="happy", base="smile", brow=1, gaze=0),
    "I probably should": dict(eyes="open", base="smile", arm=1, brow=-1, gaze=-1),
    "When I first started": dict(eyes="open", base="neutral", arm=0, gaze=-1, brow=0),
    "I just wanted": dict(eyes="happy", base="smile", gaze=0),
    "And somehow": dict(eyes="open", base="smile", gaze=1),
    "It was everything": dict(eyes="open", base="smile", gaze=-1),
    "But somewhere": dict(eyes="open", base="neutral", brow=-1, gaze=-1),
    "I wanted people": dict(eyes="open", base="neutral", brow=-1, gaze=0),
    "I never wanted": dict(eyes="open", base="neutral", brow=-1, gaze=0),
    "So if you've": dict(eyes="open", base="smile", brow=0, gaze=0),
    "Really.": dict(eyes="happy", base="smile", brow=0, gaze=0),
    "You've given": dict(eyes="happy", base="smile", brow=1, gaze=0),
    "Oh, and Miao?": dict(eyes="open", base="smile", brow=1, gaze=1),
    "If you're watching this with": dict(eyes="open", base="smile", brow=0, gaze=1),
    "I hope you've": dict(eyes="happy", base="smile", brow=1, gaze=0),
    "Actually, knowing": dict(eyes="happy", base="smile", brow=0, gaze=0),
    "Still sleeping": dict(eyes="happy", base="smile", brow=1, gaze=0),
    "Still pretending": dict(eyes="happy", base="smile", brow=1, gaze=0),
    "And you still have": dict(eyes="open", base="smile", brow=-1, gaze=0),
    "I'm sorry": dict(eyes="open", base="neutral", brow=-1, gaze=0),
    "But I don't want": dict(eyes="open", base="smile", brow=-1, gaze=0),
    "There's a whole": dict(eyes="open", base="smile", brow=0, gaze=1),
    "And I'm sure": dict(eyes="happy", base="smile", brow=1, gaze=0),
    "So, Miao": dict(eyes="open", base="smile", brow=0, gaze=0),
    "Do me one": dict(eyes="open", base="smile", brow=0, gaze=0),
    "Open the doors": dict(eyes="happy", base="smile", brow=1, gaze=0),
}


class LostSignalScene(CineScene):
    """Parts A and B of the finale. mode: "full" (restore CORE, then the archived message), "restore" (part A alone: a
    replay) or "message" (part B alone: the first time after a quit, or a replay). `first` is True only when the story
    has not yet gone past the message: only then do the saved milestones matter and does the end lead to HOME."""
    PART_A_MUSIC = ("neon_brawl_2", 0.45)

    def __init__(self, game, owner=None, mode="full", first=None):
        super().__init__(game)
        self.owner = owner
        self.mode = mode
        self.manager = game.hub.story.manager
        self.first = (self.manager.finale_stage <= 2) if first is None else first
        self.done_callback = None
        # terminal state
        self.power, self.warm = 1.0, 0.0
        self.eye, self.eye_x = None, 300.0
        self.term_lines, self.header, self.progress = [], None, None
        self.complete_rows, self.archive = 0, False
        self.fragment_index = None
        # Kevin
        self.k = dict(eyes="open", base="neutral", brow=0, gaze=0, arm=0)
        self.laugh_until = -1.0
        self.subtitle = None
        self.miao_pose = dict(eyes="open", ear=0, tilt=False, level=3, gaze=(0, 1), glow=0.0)
        self.memory_index = 0
        self.memory_label = None
        self.recording_t0 = 0.0
        self.blank_until = 0.0

    # ------------------------------------------------------------ the story
    def script(self):
        if self.mode in ("full", "restore"):
            yield from self.part_a()
        if self.mode in ("full", "message"):
            yield from self.part_b()
        yield fade(1, 0.8)
        yield wait(0.4)

    # ---- helpers the script uses
    def _line(self, text, color=Col.TEXT):
        self.term_lines.append((text, color, self.t))

    def _clear(self):
        self.term_lines, self.header, self.progress = [], None, None

    def _set(self, **kw):
        for key, value in kw.items():
            setattr(self, key, value)

    def _milestone(self, flag):
        if self.first or self.mode == "full":
            self.manager.handle(flag)

    # ------------------------------------------------------------ PART A
    def part_a(self):
        yield music(*self.PART_A_MUSIC)
        yield section("connect")
        yield view(self.v_terminal)
        yield do(lambda: self._set(power=1.0, warm=0.0, eye=None, term_lines=[], header=None, progress=None))
        yield fade(0, 1.0)
        for i, text in enumerate(FS.CONNECT_LINES):
            yield do(lambda text=text: self._line(text, GREEN if "VERIFIED" in text or "ESTABLISHED" in text else Col.TEXT))
            yield sfx("vend_select", 0.5)
            yield wait(1.0 if i < 3 else 0.8)
        yield do(lambda: self._set(eye="calm"))
        yield wait(0.9)
        yield sfx("vend_hum", 0.9)
        yield tween("power", 0.0, 5.0)                                 # the machines go quiet, one by one
        yield wait(5.2)
        yield do(self._clear)
        yield say(FS.POWER_DOWN)
        yield tween("eye_x", 200.0, 1.2)
        yield do(lambda: self._set(eye="alert"))
        yield say(FS.CORE_OPENING)
        yield say(FS.CORE_QUESTION)
        yield do(lambda: self._set(eye="calm"))
        for fragment in FS.FRAGMENTS:
            yield from self.fragment(fragment)
        yield section("understand")
        yield view(self.v_terminal)
        yield music("home", 0.6)
        yield fade(0, 0.8)
        yield do(lambda: self._set(eye="warm", power=0.0, warm=0.0))
        yield say(FS.CORE_UNDERSTANDS[:3])
        yield tween("warm", 1.0, 3.0)                                  # the neon comes back, warm
        yield tween("power", 1.0, 3.0)
        yield say(FS.CORE_UNDERSTANDS[3:])
        yield do(lambda: self._set(complete_rows=0, eye=None))
        yield sfx("token", 0.9)
        for n in range(1, len(FS.RESTORATION_COMPLETE[1]) + 1):
            yield do(lambda n=n: self._set(complete_rows=n))
            yield sfx("token", 0.6)
            yield wait(0.8)
        yield do(lambda: self._set(complete_rows=len(FS.RESTORATION_COMPLETE[1]) + 1))
        yield do(lambda: self._milestone(FINALE_CORE_RESTORED))
        yield wait(1.8)
        if self.mode == "full":
            yield do(lambda: self._set(archive=True, complete_rows=0))
            yield do(lambda: self._clear())
            for text in FS.ARCHIVE_LINES:
                yield do(lambda text=text: self._line(text, GREEN if "FOUND" in text else Col.TEXT))
                yield sfx("vend_select", 0.5)
                yield wait(1.3)
            yield wait(0.6)
            yield fade(1, 1.0)

    def fragment(self, fragment):
        fid = fragment["id"]
        yield section(f"fragment_{fragment['number']:02d}")
        yield do(lambda: self._set(fragment_index=fragment["number"] - 1, header=fragment["header"], progress=0.0, eye=None))
        yield view(self.v_terminal)
        yield tween("progress", 1.0, 1.8)
        yield sfx("vend_hum", 0.6)
        yield wait(2.0)
        yield fade(1, 0.5)
        yield do(lambda: self._set(header=None, progress=None, eye=None))
        yield music({"trial_01": "golden_age", "trial_02": "lobby", "trial_03": "neon_brawl_1"}[fid],
                    {"trial_01": 0.55, "trial_02": 0.4, "trial_03": 0.35}[fid])
        yield view(lambda surf, t: self.v_fragment(surf, t, fragment))
        yield fade(0, 0.7)
        yield wait(FA.FRAGMENT_LENGTH[fid] - (1.0 if fid != "trial_03" else 0.2))
        yield say(fragment["core"], top=True)
        yield wait(0.6)
        yield fade(1, 0.6)
        yield music(*self.PART_A_MUSIC)
        yield view(self.v_terminal)
        yield do(lambda: self._set(eye="calm"))
        yield fade(0, 0.5)
        yield wait(0.5)

    # ------------------------------------------------------------ PART B
    def part_b(self):
        yield section("recording")
        yield do(lambda: self._set(complete_rows=0, archive=False, term_lines=[], eye=None, header=None))
        yield music("golden_age", 0.55)
        yield do(lambda: self.k.update(eyes="open", base="neutral", brow=0, gaze=0, arm=0))
        yield view(self.v_kevin)
        yield do(lambda: setattr(self, "recording_t0", self.t))
        yield fade(0, 1.2)
        yield wait(1.4)
        yield say(FS.KEVIN_FIRST, on_line=self._kevin_line)
        yield do(lambda: self._laugh(1.7))
        yield wait(2.0)
        yield say(FS.KEVIN_STORY, on_line=self._kevin_line)
        yield wait(1.8)                                                  # (a pause)
        yield do(lambda: self._milestone(FINALE_RECORDING_SEEN))
        yield section("miao")
        yield say(FS.KEVIN_TO_MIAO, on_line=self._kevin_line)
        yield music("golden_age", 0.2)
        yield fade(1, 0.35)
        yield view(self.v_miao)
        yield do(lambda: self.miao_pose.update(eyes="surprised", ear=1, tilt=False, glow=0.0))
        yield fade(0, 0.5)
        yield wait(0.7)
        yield say(FS.MIAO_HUH)
        yield fade(1, 0.35)
        yield view(self.v_kevin)
        yield fade(0, 0.35)
        yield say(FS.KEVIN_CROWN, on_line=self._kevin_line)
        yield fade(1, 0.5)
        yield view(self.v_miao)
        yield do(lambda: self.miao_pose.update(eyes="open", ear=0, tilt=True, glow=0.0))
        yield fade(0, 0.6)
        yield tween("miao_glow", 1.0, 3.2)                               # she looks down at her bell; it begins to shine
        yield wait(3.6)
        for i, (title, _caption) in enumerate(FS.MIAO_MEMORIES):
            yield do(lambda i=i, title=title: self._set(memory_index=i, memory_label=title))
            yield fade(1, 0.45)
            yield view(self.v_memory)
            yield fade(0, 0.55)
            yield wait((5.0, 5.6, 5.0, 5.0, 6.2)[i])
        yield fade(1, 0.8)
        yield view(self.v_miao)
        yield do(lambda: self.miao_pose.update(eyes="sleepy", ear=0, tilt=True, glow=1.0))
        yield music("golden_age", 0.1)
        yield fade(0, 1.2)
        yield wait(2.0)                                                  # let it breathe
        yield say(FS.MIAO_REMEMBERS)
        yield wait(2.2)
        yield say(FS.MIAO_SPOKEN_AFTER)
        yield do(lambda: self._milestone(FINALE_MIAO_REMEMBERS))
        yield wait(2.4)
        yield section("farewell")
        yield music("golden_age", 0.5)
        yield fade(1, 0.8)
        yield view(self.v_kevin)
        yield do(lambda: self.k.update(eyes="open", base="smile", brow=0, gaze=0, arm=0))
        yield fade(0, 1.0)
        yield wait(0.8)
        yield say(FS.KEVIN_FAREWELL, on_line=self._kevin_line)
        yield do(lambda: self.k.update(eyes="happy", base="smile", brow=1, gaze=0))
        yield wait(2.6)
        yield do(lambda: setattr(self, "blank_until", self.t + 99))      # the recording ends: static, then the tape stops
        yield sfx("vend_drop", 0.5)
        yield wait(1.4)
        yield fade(1, 1.2)
        yield wait(0.6)

    # ------------------------------------------------------------ Kevin's animation
    miao_glow = 0.0

    def _kevin_line(self, index, line):
        if line.speaker != FS.KEVIN:
            return
        for key, face in KEVIN_FACE.items():
            if line.text.startswith(key):
                self.k.update(dict(arm=0, brow=0, gaze=0), **face)
                break

    def _laugh(self, seconds):
        self.laugh_until = self.t + seconds
        self.subtitle = ("(laughs)", self.t + seconds)

    def _kevin_state(self):
        t = self.t
        k = dict(self.k)
        eyes, mouth = k.get("eyes", "open"), k.get("base", "neutral")
        if t < self.laugh_until:
            eyes, mouth = "happy", "laugh"
            k["arm"] = k.get("arm", 0)
        elif self.dialogue is not None and self.dialogue.line.speaker == FS.KEVIN and not self.dialogue.done_typing:
            mouth = "open" if int(t * 9) % 2 else ("tiny" if mouth != "smile" else "smile")
        if eyes == "open" and (t % 3.4) < 0.13:
            eyes = "closed"
        bob = int(round(math.sin(t * 1.6) * 1.0)) + (int(math.sin(t * 30) * 1.2) if t < self.laugh_until else 0)
        lean = int(round(math.sin(t * 0.7) * 2.0))
        return dict(eyes=eyes, mouth=mouth, arm=k.get("arm", 0), brow=k.get("brow", 0), gaze=k.get("gaze", 0), bob=bob, lean=lean)

    # ------------------------------------------------------------ views
    def v_terminal(self, surf, t):
        FA.draw_terminal(surf, self.t, self.power, self.warm)
        screen = FA.TERMINAL_SCREEN
        y = screen.y + 8
        for text, color, t0 in self.term_lines:
            typed(surf, text, (screen.x + 10, y), self.t - t0, color)
            y += 11
        if self.header:
            draw_text(surf, self.header, (screen.x + 10, screen.y + 10), Col.YELLOW)
            bar = pygame.Rect(screen.x + 10, screen.y + 26, screen.w - 20, 7)
            pygame.draw.rect(surf, (16, 22, 40), bar)
            pygame.draw.rect(surf, FA.CYAN, (bar.x, bar.y, int(bar.w * (self.progress or 0)), bar.h))
            pygame.draw.rect(surf, scale_color(FA.CYAN, 0.6), bar, 1)
            if self.fragment_index is not None:
                f = FS.FRAGMENTS[self.fragment_index]
                draw_text(surf, f["title"], (screen.centerx, screen.y + 46), Col.TEXT, 2, "midtop")
                draw_text(surf, f["scene"], (screen.centerx, screen.y + 70), scale_color(Col.TEXT_MUTED, 0.9), anchor="midtop")
        if self.eye:
            FA.core_eye(surf, (int(self.eye_x), screen.centery + 4), self.t, self.eye, 1.4 if self.eye_x < 250 else 1.0)
        if self.complete_rows:
            title, rows = FS.RESTORATION_COMPLETE
            draw_text(surf, title, (screen.centerx, screen.y + 10), GREEN, 2, "midtop", glow=(20, 80, 50))
            for i, (label, value) in enumerate(rows[:max(0, self.complete_rows)]):
                ry = screen.y + 36 + i * 13
                draw_text(surf, label, (screen.x + 40, ry), Col.TEXT)
                dots = "." * max(2, 22 - len(label) - len(value))
                draw_text(surf, dots, (screen.x + 40 + get_font().size(label)[0] + 4, ry), scale_color(Col.TEXT_MUTED, 0.8))
                draw_text(surf, value, (screen.right - 40, ry), GREEN, anchor="topright")
        if self.complete_rows and self.term_lines:
            pass

    def v_fragment(self, surf, t, fragment):
        fid = fragment["id"]
        surf.blit(FA.FRAGMENT_PAINTERS[fid](t), (0, 0))
        FA.memory_grade(surf, t)
        band = pygame.Surface((VIEW_W, 32), pygame.SRCALPHA)
        band.fill((4, 6, 16, 200))
        surf.blit(band, (0, 0))
        surf.fill(scale_color(FA.CYAN, 0.5), (0, 32, VIEW_W, 1))
        draw_text(surf, fragment["header"].replace("RESTORING ...", "RESTORED"), (10, 6), scale_color(FA.CYAN, 0.9))
        draw_text(surf, f"{fragment['title']}  -  {fragment['scene']}", (10, 18), scale_color(Col.TEXT, 0.9))
        a = int(255 * max(0.0, min(1.0, (t - 1.2) / 0.8)))
        if t > 1.2:
            veil = pygame.Surface((VIEW_W, 20), pygame.SRCALPHA)
            veil.fill((0, 0, 0, int(a * 0.55)))
            surf.blit(veil, (0, VIEW_H - 76 - 10))
            centered(surf, fragment["motto"], VIEW_H - 76 - 6, FA.GOLD, 1, (60, 40, 10), a)

    def v_kevin(self, surf, t):
        state = self._kevin_state()
        if self.t >= self.blank_until > 0:
            surf.fill((10, 10, 12))
            FA.crt_overlay(surf, self.t, "END OF RECORDING", rec=False, noise=6.0)
            return
        surf.blit(FA.kevin_recording(self.t, state), (0, 0))
        FA.crt_overlay(surf, self.t, "ARCHIVED RECORDING")
        stamp = int(self.t - self.recording_t0) if self.recording_t0 else 0
        draw_text(surf, f"00:{stamp // 60:02d}:{stamp % 60:02d}", (10, 29), (230, 220, 200))
        if self.subtitle and self.t < self.subtitle[1]:
            draw_text(surf, self.subtitle[0], (VIEW_W // 2, 40), (240, 232, 214), 1, "midtop")

    def v_miao(self, surf, t):
        """Miao Meow, close up, in front of the old recording: her ears, her eyes, the little bell on her collar."""
        surf.fill((6, 6, 14))
        pose = self.miao_pose
        frame = miao_frame("sit", pose["eyes"], gaze=pose["gaze"], ear=pose["ear"], tilt=pose["tilt"], level=3)
        big = pygame.transform.scale(frame, (frame.get_width() * 8, frame.get_height() * 8))
        rect = big.get_rect(center=(VIEW_W // 2, 118))
        aura = pygame.Surface((VIEW_W, VIEW_H), pygame.SRCALPHA)
        for r, a in ((120, 20), (90, 30), (60, 42)):
            pygame.draw.circle(aura, (255, 200, 110, int(a * (0.4 + 0.6 * self.miao_glow))), rect.center, r)
        surf.blit(aura, (0, 0))
        # a faint TV light from above, the recording still playing
        light = pygame.Surface((VIEW_W, 90), pygame.SRCALPHA)
        for i in range(90):
            light.fill((120, 180, 200, int(26 * (1 - i / 90))), (0, i, VIEW_W, 1))
        surf.blit(light, (0, 0))
        surf.blit(big, rect)
        coin = self._coin_spot(frame, rect)
        if self.miao_glow > 0:
            glow = FA.GA.tinted_light(int(18 + 34 * self.miao_glow), (255, 214, 120), 0.35 + 0.5 * self.miao_glow, 1.0)
            surf.blit(glow, glow.get_rect(center=coin), special_flags=pygame.BLEND_RGB_ADD)
            if self.miao_glow > 0.5 and int(self.t * 10) % 3 == 0:
                surf.fill((255, 255, 255), (coin[0] - 2, coin[1] - 2, 4, 4))
        surf.blit(FA._scan_overlay(), (0, 0))

    @staticmethod
    def _coin_spot(frame, rect):
        """Where the coin-shaped bell is in the big picture: the gold pixels below the crown, magnified."""
        pts = [(x, y) for y in range(7, frame.get_height()) for x in range(frame.get_width())
               if frame.get_at((x, y))[3] and frame.get_at((x, y))[0] > 200 and frame.get_at((x, y))[1] > 150 and frame.get_at((x, y))[2] < 150]
        if not pts:
            return rect.center
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        scale = rect.width / frame.get_width()
        return int(rect.x + (cx + 0.5) * scale), int(rect.y + (cy + 0.5) * scale)

    def v_memory(self, surf, t):
        i = self.memory_index
        surf.blit(FA.FLASHBACKS[i](t), (0, 0))
        surf.blit(FA._scan_overlay(), (0, 0))
        warm = pygame.Surface((VIEW_W, VIEW_H), pygame.SRCALPHA)
        warm.fill((255, 200, 120, 18))
        surf.blit(warm, (0, 0))
        a = int(255 * max(0.0, min(1.0, t / 0.8, (6.2 - t) / 0.6)))
        centered(surf, self.memory_label or "", 12, (255, 232, 190), 1, (80, 50, 20), a)
        pygame.draw.rect(surf, (20, 12, 8), (0, 0, VIEW_W, 5))
        pygame.draw.rect(surf, (20, 12, 8), (0, VIEW_H - 5, VIEW_W, 5))

    # ------------------------------------------------------------ the end
    def on_finished(self):
        if self.done_callback is not None:
            self.done_callback(self)
        elif self.first and self.mode in ("full", "message"):
            from finale_flow import go_home
            go_home(self.game)
        else:
            self.game.scenes.pop()


# ------------------------------------------------------------------ a two-button question
class ChoiceScene(BaseScene):
    """A small question over the scene below (the room stays visible). choices[0] is the default; ESC picks the last."""

    def __init__(self, game, question, choices, on_pick, note=None):
        super().__init__(game)
        self.question, self.choices, self.on_pick, self.note = question, tuple(choices), on_pick, note
        self.index = 0
        self.time = 0.0
        self.picked = None

    def update(self, dt):
        self.time += dt

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN or self.picked is not None:
            return
        if event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_UP, pygame.K_w):
            self.index = (self.index - 1) % len(self.choices)
        elif event.key in (pygame.K_RIGHT, pygame.K_d, pygame.K_DOWN, pygame.K_s, pygame.K_TAB):
            self.index = (self.index + 1) % len(self.choices)
        elif event.key in CONFIRM_KEYS:
            self._pick(self.index)
        elif event.key == pygame.K_ESCAPE:
            self._pick(len(self.choices) - 1)

    def _pick(self, index):
        self.picked = index
        self.game.scenes.pop(fade=False)
        self.on_pick(index)

    def draw(self, surf):
        under = self.game.scenes.stack[-2] if len(self.game.scenes.stack) > 1 else None
        if under is not None:
            under.draw(surf)
        dim = pygame.Surface((VIEW_W, VIEW_H), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 120))
        surf.blit(dim, (0, 0))
        rows = wrap_text(self.question, 250)
        note_rows = wrap_text(self.note, 250) if self.note else []
        w, h = 280, 54 + len(rows) * 11 + len(note_rows) * 10
        x, y = (VIEW_W - w) // 2, (VIEW_H - h) // 2
        surf.blit(solid_panel(w, h, Col.CYAN, Col.MAGENTA, 250), (x, y))
        yy = y + 10
        for row in rows:
            draw_text(surf, row, (x + w // 2, yy), Col.YELLOW, 1, "midtop")
            yy += 11
        for row in note_rows:
            draw_text(surf, row, (x + w // 2, yy), Col.TEXT_MUTED, anchor="midtop")
            yy += 10
        bw = (w - 30) // len(self.choices)
        for i, label in enumerate(self.choices):
            box = pygame.Rect(x + 12 + i * (bw + 6), y + h - 28, bw - 6, 18)
            sel = i == self.index
            pygame.draw.rect(surf, (40, 120, 90) if sel else (24, 20, 48), box)
            pygame.draw.rect(surf, GREEN if sel else scale_color(Col.CYAN, 0.6), box, 1)
            draw_text(surf, label, box.center, Col.TEXT if sel else Col.TEXT_MUTED, anchor="center")


# ------------------------------------------------------------------ part D: the doors open
class ReopeningScene(CineScene):
    """The player opened the doors. Played OVER the real HOME room: the shutter rises, warm light comes in, the sign turns to
    OPEN, Miao runs to the entrance and the first visitors walk in; then a short look at the other rooms, and the title card."""
    HOME_TO = ((120, 236), (160, 214), (250, 232), (300, 214), (110, 196), (280, 196))

    def __init__(self, game, room, players=None):
        super().__init__(game, players)
        self.room = room
        self.manager = game.hub.story.manager
        self.beat = None
        self.montage = None                 # (room id, t0)
        self.mochi_on = True
        self.fade_a = 0.0

    def on_enter(self):
        room = self.room
        room.edit_mode = True               # the room draws itself alone: no prompts, HUD or tags
        room.leaving = True                 # nobody walks while the doors open
        room.crowd.force = True
        room.crowd.reset_positions()
        for v in room.crowd.members:
            v.visible = False
            v.scripted = True
        room.entrance.set_state(0.0, False)
        super().on_enter()

    def on_exit(self):
        room = self.room
        room.edit_mode = False
        room.leaving = False
        room.entrance.release()
        room.crowd.force = False
        for v in room.crowd.members:
            v.release()

    @property
    def music_override(self):
        return self.theme

    def script(self):
        room = self.room
        brain = room.hub.story.brain
        yield section("doors")
        yield music("home", 0.5)
        yield do(lambda: brain.place("home", (170, 238), "right"))
        yield wait(0.6)
        yield do(lambda: setattr(self, "beat", (FS.REOPEN_BEATS[0][0], self.t)))
        yield sfx("machine")
        yield wait(1.3)
        yield do(lambda: setattr(self, "beat", (FS.REOPEN_BEATS[1][0], self.t)))
        yield sfx("vend_drop", 0.8)
        yield wait(1.3)
        yield do(lambda: setattr(self, "beat", (FS.REOPEN_BEATS[2][0], self.t)))
        yield sfx("vend_hum", 0.9)
        yield do(lambda: room.entrance.open_to(1.0, 3.4))
        yield wait(3.6)
        yield do(lambda: setattr(self, "beat", None))
        yield music("lobby", 0.55)
        yield do(lambda: room.entrance.set_sign(True))
        yield sfx("rainbow", 0.7)
        yield wait(0.9)
        yield do(lambda: self.manager.handle(FINALE_EVENT))                # the arcade is OPEN (saved here, permanently)
        yield do(lambda: (brain.script_walk((178, 262)), setattr(brain, "script_speed", 70.0)))
        yield wait(1.4)
        yield do(lambda: room.crowd.members[0].walk_in(((200, 300), (200, 268)), (186, 250)))
        yield wait(2.6)
        yield say(FS.REOPEN_DIALOGUE[:1])
        yield do(lambda: (room.crowd.members[1].walk_in(((200, 300), (200, 268)), self.HOME_TO[0]),
                          room.crowd.members[2].walk_in(((200, 300), (200, 268)), self.HOME_TO[1])))
        yield say(FS.REOPEN_DIALOGUE[1:])
        yield do(lambda: [v.walk_in(((200, 300), (200, 268)), self.HOME_TO[3 + i]) for i, v in enumerate(room.crowd.members[3:4])])
        yield wait(2.6)
        yield section("montage")
        for room_id in ("home", "arcade_floor", "prize_plaza"):
            yield do(lambda room_id=room_id: self._show(room_id))
            yield wait(2.8 if room_id != "home" else 2.0)
        yield fade(1, 1.2)
        yield do(lambda: self._show(None))

    def _show(self, room_id):
        self.montage = None if room_id in (None, "home") else (room_id, self.t)
        if room_id in ("arcade_floor", "prize_plaza"):
            target = self.game.hub.room(room_id)
            target.crowd.force = True
            target.edit_mode = True

    def update(self, dt):
        super().update(dt)
        self.room.update(dt)
        if self.montage is not None:
            target = self.game.hub.room(self.montage[0])
            target.renderer.update(dt)
            target.crowd.update(dt)
            for prop in target.props:
                prop.update(dt)
        if not self.finished:               # (on_finished already gave the room back)
            self.room.leaving = True

    def draw_view(self, surf):
        if self.montage is not None:
            self.game.hub.room(self.montage[0]).draw(surf)
            return
        self.room.draw(surf)

    def draw_extra(self, surf):
        if self.beat is not None:
            text, t0 = self.beat
            typed(surf, text, (VIEW_W // 2 - get_font().size(text)[0] // 2, 36), self.t - t0, FA.GOLD, 40.0)

    def on_finished(self):
        for room_id in ("arcade_floor", "prize_plaza"):
            self.game.hub.room(room_id).edit_mode = False
        self.game.scenes.replace(EndingScene(self.game, self.room), fade=False)


# ------------------------------------------------------------------ part D: title card and credits
class EndingScene(CineScene):
    """NEON CORNER ARCADE / THE LOST SIGNAL / NOW OPEN, then the credits. Skippable; afterwards the player is back in the
    reopened arcade (the scene below on the stack), never at the main menu."""

    def __init__(self, game, room=None, replay=False):
        super().__init__(game)
        self.room = room
        self.replay = replay
        self.manager = game.hub.story.manager
        self.stars = [(((i * 97) % 389) + 4, ((i * 53) % 281) + 4, (i * 7) % 5) for i in range(64)]
        self.credit_scroll = 0.0
        self.credit_speed = 18.0
        self.credit_height = 0

    @property
    def music_override(self):
        return self.theme

    def script(self):
        yield section("title")
        yield music("home", 0.9)
        yield view(self.v_card)
        yield fade(0, 1.4)
        yield wait(9.0)
        yield fade(1, 1.0)
        yield section("credits")
        yield music("prize_plaza", 0.7)
        yield do(lambda: setattr(self, "credit_scroll", 0.0))
        yield view(self.v_credits)
        yield fade(0, 0.8)
        yield wait(self._credits_seconds())
        yield fade(1, 1.2)
        yield do(lambda: self.manager.handle(FINALE_CREDITS_SEEN))

    def _credits_seconds(self):
        lines = sum(len(items) + 2 for _, items in FS.CREDITS)
        return (lines * 12 + 240) / self.credit_speed + 1.0

    def v_stars(self, surf, t, tint=(255, 226, 150)):
        surf.fill((8, 6, 24))
        for y in range(0, VIEW_H, 4):
            k = y / VIEW_H
            surf.fill((int(10 + 40 * k), int(8 + 14 * k), int(30 + 30 * k)), (0, y, VIEW_W, 4))
        for i, (x, y, p) in enumerate(self.stars):
            tw = 0.5 + 0.5 * math.sin(t * (1.0 + p * 0.3) + i)
            c = scale_color(tint if i % 3 else (190, 230, 255), 0.35 + 0.65 * tw)
            surf.fill(c, (x, y, 1 + (i % 11 == 0), 1))
            if tw > 0.92 and i % 4 == 0:
                surf.fill(c, (x - 1, y, 3, 1))
                surf.fill(c, (x, y - 1, 1, 3))
        for i in range(14):                                                 # slow lights drifting up like lanterns
            x = (i * 61 + 20) % VIEW_W + int(math.sin(t * 0.6 + i) * 8)
            y = VIEW_H - ((t * (9 + i % 4 * 3) + i * 41) % (VIEW_H + 20))
            surf.fill(scale_color(FA.GOLD, 0.7), (x, int(y), 2, 2))
            surf.fill(scale_color(FA.GOLD, 0.3), (x - 1, int(y), 4, 1))

    def v_card(self, surf, t):
        self.v_stars(surf, self.t)
        a1 = int(255 * max(0.0, min(1.0, (t - 0.6) / 1.2)))
        a2 = int(255 * max(0.0, min(1.0, (t - 2.2) / 1.2)))
        a3 = int(255 * max(0.0, min(1.0, (t - 4.0) / 1.0)))
        a4 = int(255 * max(0.0, min(1.0, (t - 5.6) / 1.2)))
        a5 = int(255 * max(0.0, min(1.0, (t - 7.0) / 1.0)))
        pulse = 0.85 + 0.15 * math.sin(t * 2.4)
        centered(surf, FS.TITLE_LINES[0], 54, scale_color(Col.CYAN, pulse), 3, scale_color(Col.CYAN, 0.35), a1)
        centered(surf, FS.TITLE_LINES[1], 92, scale_color(FA.GOLD, pulse), 2, (90, 60, 10), a2)
        centered(surf, "- - -", 118, scale_color(FA.GOLD, 0.6), 1, None, a2)
        centered(surf, FS.TITLE_LINES[2], 134, scale_color((255, 150, 200), pulse), 3, (90, 30, 70), a3)
        centered(surf, FS.TITLE_QUOTE, 186, (236, 230, 255), 1, None, a4)
        centered(surf, FS.TITLE_THANKS, 224, scale_color(FA.GOLD, 0.9), 1, (80, 50, 10), a5)
        surf.blit(self._neon_edge(), (0, 0))

    @staticmethod
    def _neon_edge():
        key = ("edge",)
        img = FA._cache.get(key)
        if img is None:
            img = pygame.Surface((VIEW_W, VIEW_H), pygame.SRCALPHA)
            pygame.draw.rect(img, (*FA.CYAN, 120), (6, 6, VIEW_W - 12, VIEW_H - 12), 1)
            pygame.draw.rect(img, (*FA.MAGENTA, 70), (9, 9, VIEW_W - 18, VIEW_H - 18), 1)
            for x, y in ((6, 6), (VIEW_W - 8, 6), (6, VIEW_H - 8), (VIEW_W - 8, VIEW_H - 8)):
                pygame.draw.rect(img, (*FA.GOLD, 255), (x, y, 2, 2))
            FA._cache[key] = img
        return img

    def v_credits(self, surf, t):
        self.v_stars(surf, self.t, (190, 230, 255))
        self.credit_scroll = t * self.credit_speed
        y = VIEW_H + 10 - self.credit_scroll
        for heading, items in FS.CREDITS:
            if -12 < y < VIEW_H:
                centered(surf, heading, int(y), FA.GOLD, 1, (80, 50, 10))
            y += 16
            for item in items:
                if -12 < y < VIEW_H:
                    centered(surf, item, int(y), Col.TEXT)
                y += 12
            y += 22
        surf.blit(self._neon_edge(), (0, 0))

    def on_finished(self):
        self.game.scenes.pop()
