"""Tiny slide layout engine: one description -> editable PPTX + PNG preview (for layout checking).

Units are inches on a 13.333 x 7.5 canvas.  The PNG preview is drawn by this file (Pillow), NOT by PowerPoint,
so it approximates real rendering; text is measured with ~4% safety margin and overflow is reported.
"""
import os
import re

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt
from lxml import etree

W_IN, H_IN = 13.333, 7.5
PX = 144                                 # preview pixels per inch (1920 x 1080)
FONT_DIR = "/mnt/c/Windows/Fonts"
UI_NAME, MONO_NAME = "Microsoft JhengHei", "Consolas"
FILES = {("ui", False): (f"{FONT_DIR}/msjh.ttc", 0), ("ui", True): (f"{FONT_DIR}/msjhbd.ttc", 0),
         ("mono", False): (f"{FONT_DIR}/consola.ttf", 0), ("mono", True): (f"{FONT_DIR}/consolab.ttf", 0)}
_cache = {}
MEASURE_MARGIN = 1.04
FIXED_BOXES = False     # True: text boxes keep their size (no spAutoFit), so LibreOffice does not resize / shift them
NO_LINE_START = set("，。、：；！？）】」』》〉,.:;!?)]}%")
OVERFLOWS = []


def font(family, bold, size_pt):
    key = (family, bold, round(size_pt * 2))
    if key not in _cache:
        path, idx = FILES[(family, bold)]
        _cache[key] = ImageFont.truetype(path, int(round(size_pt * PX / 72)), index=idx)
    return _cache[key]


def tl(f, t):
    if not t:
        return 0.0
    try:
        return f.getlength(t)
    except RuntimeError:
        print('MEASURE FAIL', repr(t))
        raise


def rgb(h):
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def tup(h):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def is_cjk(ch):
    return ord(ch) > 0x2E80


def tokens(text):
    """Break opportunities: after spaces, and around every CJK character (not before closing punctuation)."""
    out, cur = [], ""
    for ch in text:
        if ch == " ":
            cur += ch
            out.append(cur)
            cur = ""
        elif is_cjk(ch):
            if ch in NO_LINE_START and (cur or out):
                if cur:
                    cur += ch
                else:
                    out[-1] += ch
                continue
            if cur:
                out.append(cur)
            cur = ch
            out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


class Slide:
    def __init__(self, title, notes="", backup=False):
        self.title, self.notes, self.backup = title, notes, backup
        self.ops = []

    # ---- primitives -------------------------------------------------------------------------------------------
    def rect(self, x, y, w, h, fill=None, line=None, lw=1.5, radius=0.0, dash=False):
        self.ops.append(("rect", x, y, w, h, fill, line, lw, radius, dash))

    def line(self, x1, y1, x2, y2, color="#EDEBFF", lw=2.0, head=None, tail=None, dash=False):
        """head/tail: None | 'tri' | 'open' | 'diamond' (head at the start point, tail at the end point)."""
        self.ops.append(("line", x1, y1, x2, y2, color, lw, head, tail, dash))

    def video(self, path, x, y, w, h, poster, border=None, lw=2.0):
        self.ops.append(("video", path, x, y, w, h, poster, border, lw))

    def image(self, path, x, y, w, h, border=None, lw=2.0):
        self.ops.append(("image", path, x, y, w, h, border, lw))

    def text(self, x, y, w, h, paras, size=18, color="#EDEBFF", bold=False, font="ui", align="l", anchor="t",
             lh=1.3, after=0, wrap=True):
        """paras: str | list of (str | list of (text, {color,bold}))."""
        if isinstance(paras, str):
            paras = [paras]
        paras = [q for p in paras for q in (p.split("\n") if isinstance(p, str) else [p])]
        self.ops.append(("text", x, y, w, h, paras, size, color, bold, font, align, anchor, lh, after, wrap))


# ---------------------------------------------------------------------------------------------------------------
def _split_fam(text, fam):
    """Split text into (segment, family) so that glyphs Consolas lacks (CJK etc.) use the UI font."""
    out = []
    for ch in text:
        f = "ui" if (fam == "mono" and ord(ch) >= 0x2E80) else fam
        if out and out[-1][1] == f:
            out[-1] = (out[-1][0] + ch, f)
        else:
            out.append((ch, f))
    return out


def norm_para(p, color, bold, fam="ui"):
    runs = []
    if isinstance(p, str):
        p = [p]
    for r in p:
        if isinstance(r, str):
            txt, d = r, {"color": color, "bold": bold}
        else:
            txt, d = r[0], dict({"color": color, "bold": bold}, **r[1])
        for seg, f in _split_fam(txt, fam):
            runs.append((seg, dict(d, fam=f)))
    return runs


def layout_lines(para, family, size, width_in, wrap):
    """-> list of lines; each line = list of (text, style).  Width measured in pixels."""
    maxw = width_in * PX
    lines, cur, curw = [], [], 0.0
    for text, st in para:
        f = font(st.get("fam", family), st["bold"], size)
        for tok in tokens(text) if wrap else [text]:
            tw = tl(f, tok) * MEASURE_MARGIN
            if wrap and cur and curw + tw > maxw and tok.strip():
                lines.append(cur)
                cur, curw = [], 0.0
            if cur and cur[-1][1] is st:
                cur[-1] = (cur[-1][0] + tok, st)
            else:
                cur.append((tok, st))
            curw += tw
    lines.append(cur)
    return lines, curw


# ---------------------------------------------------------------------------------------------------------------
def render_png(slide, bg_path, out_path, sno, label):
    im = Image.open(bg_path).convert("RGB").resize((int(W_IN * PX), int(H_IN * PX)))
    d = ImageDraw.Draw(im)
    for op in slide.ops:
        kind = op[0]
        if kind == "rect":
            _, x, y, w, h, fill, line, lw, radius, dash = op
            box = [x * PX, y * PX, (x + w) * PX, (y + h) * PX]
            if radius:
                d.rounded_rectangle(box, radius=radius * PX, fill=tup(fill) if fill else None,
                                    outline=tup(line) if line else None, width=int(lw * 2))
            else:
                d.rectangle(box, fill=tup(fill) if fill else None, outline=tup(line) if line else None,
                            width=int(lw * 2))
        elif kind == "line":
            _, x1, y1, x2, y2, color, lw, head, tail, dash = op
            _draw_line(d, x1, y1, x2, y2, color, lw, head, tail, dash)
        elif kind == "image":
            _, path, x, y, w, h, border, lw = op
            pic = _cover(path, w, h)
            im.paste(pic, (int(x * PX), int(y * PX)))
            if border:
                d.rectangle([x * PX, y * PX, (x + w) * PX, (y + h) * PX], outline=tup(border), width=int(lw * 2))
        elif kind == "video":
            _, path, x, y, w, h, poster, border, lw = op
            im.paste(_cover(poster, w, h), (int(x * PX), int(y * PX)))
            cx, cy, r = (x + w - 0.3) * PX, (y + h - 0.3) * PX, 0.2 * PX     # a small play badge (PDF / preview only)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(11, 10, 30), outline=tup("#19F0FF"), width=3)
            d.polygon([(cx - r * .3, cy - r * .5), (cx - r * .3, cy + r * .5), (cx + r * .55, cy)], fill=tup("#19F0FF"))
            d.rectangle([x * PX, y * PX, (x + w) * PX, (y + h) * PX], outline=tup(border or "#19F0FF"), width=int(lw * 2))
        elif kind == "text":
            _draw_text(d, op, slide.title)
    im.save(out_path)
    return im


def _cover(path, w, h):
    pic = Image.open(path).convert("RGB")
    tw, th = int(round(w * PX)), int(round(h * PX))
    s = max(tw / pic.width, th / pic.height)
    pic = pic.resize((max(tw, int(pic.width * s + .5)), max(th, int(pic.height * s + .5))), Image.NEAREST
                     if pic.width <= 900 else Image.LANCZOS)
    l, t = (pic.width - tw) // 2, (pic.height - th) // 2
    return pic.crop((l, t, l + tw, t + th))


def _draw_line(d, x1, y1, x2, y2, color, lw, head, tail, dash):
    import math
    p1, p2 = (x1 * PX, y1 * PX), (x2 * PX, y2 * PX)
    L = math.hypot(p2[0] - p1[0], p2[1] - p1[1]) or 1
    ux, uy = (p2[0] - p1[0]) / L, (p2[1] - p1[1]) / L
    c, wpx = tup(color), max(1, int(lw * 2))
    a, b = list(p1), list(p2)
    size = 9 + lw * 3
    if head:
        a = [p1[0] + ux * size, p1[1] + uy * size]
    if tail:
        b = [p2[0] - ux * size, p2[1] - uy * size]
    if dash:
        n = int(L // 14)
        for i in range(0, n, 2):
            s = (p1[0] + ux * 14 * i, p1[1] + uy * 14 * i)
            e = (p1[0] + ux * 14 * (i + 1), p1[1] + uy * 14 * (i + 1))
            d.line([s, e], fill=c, width=wpx)
    else:
        d.line([tuple(a), tuple(b)], fill=c, width=wpx)

    def mark(px, py, dx, dy, kind):
        nx, ny = -dy, dx
        if kind == "diamond":
            pts = [(px, py), (px + dx * size / 2 + nx * size / 3, py + dy * size / 2 + ny * size / 3),
                   (px + dx * size, py + dy * size),
                   (px + dx * size / 2 - nx * size / 3, py + dy * size / 2 - ny * size / 3)]
        else:
            pts = [(px, py), (px + dx * size + nx * size / 2.2, py + dy * size + ny * size / 2.2),
                   (px + dx * size - nx * size / 2.2, py + dy * size - ny * size / 2.2)]
        d.polygon(pts, fill=c if kind != "open" else None, outline=c)
    if head:
        mark(p1[0], p1[1], ux, uy, head)
    if tail:
        mark(p2[0], p2[1], -ux, -uy, tail)


def _draw_text(d, op, title):
    _, x, y, w, h, paras, size, color, bold, fam, align, anchor, lh, after, wrap = op
    pitch = size * lh * PX / 72
    ys, blocks = 0.0, []
    for p in paras:
        para = norm_para(p, color, bold, fam)
        lines, _ = layout_lines(para, fam, size, w, wrap)
        blocks.append(lines)
        ys += pitch * len(lines) + after * PX / 72
    total = ys - after * PX / 72
    if wrap is False:
        widest = max((sum(tl(font(st.get("fam", fam), st["bold"], size), t) * MEASURE_MARGIN for t, st in ln)
                      for lines in blocks for ln in lines), default=0)
        if widest > w * PX + 1:
            OVERFLOWS.append(f"[{title}] nowrap line too wide: {widest / PX:.2f}in > {w:.2f}in")
    if total > h * PX + 2:
        OVERFLOWS.append(f"[{title}] text overflows height: {total / PX:.2f}in > {h:.2f}in :: "
                         f"{str(paras[0])[:40]}")
    top = y * PX + (0 if anchor == "t" else (h * PX - total) / 2)
    cy = top
    for lines in blocks:
        for ln in lines:
            widths = [tl(font(st.get("fam", fam), st["bold"], size), t) for t, st in ln]
            tw = sum(widths)
            sx = x * PX + {"l": 0, "c": (w * PX - tw) / 2, "r": w * PX - tw}[align]
            for (t, st), wd in zip(ln, widths):
                f = font(st.get("fam", fam), st["bold"], size)
                # baseline-ish placement: centre the glyph box in the line pitch
                asc, desc = f.getmetrics()
                d.text((sx, cy + (pitch - (asc + desc)) / 2), t, font=f, fill=tup(st["color"]))
                sx += wd
            cy += pitch
        cy += after * PX / 72


# ---------------------------------------------------------------------------------------------------------------
def build_pptx(slides, bg_path, out_path, footer_fn):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W_IN), Inches(H_IN)
    blank = prs.slide_layouts[6]
    for n, s in enumerate(slides, 1):
        sl = prs.slides.add_slide(blank)
        sl.shapes.add_picture(bg_path, 0, 0, prs.slide_width, prs.slide_height)
        for op in s.ops:
            _emit(sl, op, prs)
        if s.notes:
            sl.notes_slide.notes_text_frame.text = s.notes
    prs.save(out_path)


def _emit(sl, op, prs):
    kind = op[0]
    if kind == "rect":
        _, x, y, w, h, fill, line, lw, radius, dash = op
        shape = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                                    Inches(x), Inches(y), Inches(w), Inches(h))
        if radius:
            shape.adjustments[0] = min(0.5, radius / min(w, h))
        if fill:
            shape.fill.solid()
            shape.fill.fore_color.rgb = rgb(fill)
        else:
            shape.fill.background()
        if line:
            shape.line.color.rgb = rgb(line)
            shape.line.width = Pt(lw)
            if dash:
                from pptx.enum.dml import MSO_LINE
                shape.line.dash_style = MSO_LINE.DASH
        else:
            shape.line.fill.background()
        shape.shadow.inherit = False
        shape.text_frame.text = ""
    elif kind == "line":
        _, x1, y1, x2, y2, color, lw, head, tail, dash = op
        c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        c.line.color.rgb = rgb(color)
        c.line.width = Pt(lw)
        ln = c.line._get_or_add_ln()
        if dash:
            from pptx.enum.dml import MSO_LINE
            c.line.dash_style = MSO_LINE.DASH
        types = {"tri": "triangle", "open": "arrow", "diamond": "diamond"}
        for tag, kd in (("a:headEnd", head), ("a:tailEnd", tail)):
            if kd:
                e = etree.SubElement(ln, qn(tag))
                e.set("type", types[kd])
                e.set("w", "med")
                e.set("len", "med")
    elif kind == "video":
        _, path, x, y, w, h, poster, border, lw = op
        cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "_crops")
        os.makedirs(cache, exist_ok=True)
        pimg = os.path.join(cache, f"poster_{abs(hash((poster, w, h)))}.png")
        _cover(poster, w, h).save(pimg)
        if border:                      # drawn BEHIND the video, so it never intercepts the click that starts playback
            r = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x - 0.03), Inches(y - 0.03), Inches(w + 0.06),
                                    Inches(h + 0.06))
            r.fill.solid()
            r.fill.fore_color.rgb = rgb("#0B0A1E")
            r.line.color.rgb = rgb(border)
            r.line.width = Pt(lw)
            r.shadow.inherit = False
        sl.shapes.add_movie(path, Inches(x), Inches(y), Inches(w), Inches(h), poster_frame_image=pimg,
                            mime_type="video/mp4")
    elif kind == "image":
        _, path, x, y, w, h, border, lw = op
        tmp = _cover(path, w, h)
        cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "_crops")
        os.makedirs(cache, exist_ok=True)
        out = os.path.join(cache, f"{abs(hash((path, w, h)))}.png")
        tmp.save(out)
        sl.shapes.add_picture(out, Inches(x), Inches(y), Inches(w), Inches(h))
        if border:
            r = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
            r.fill.background()
            r.line.color.rgb = rgb(border)
            r.line.width = Pt(lw)
            r.shadow.inherit = False
    elif kind == "text":
        _, x, y, w, h, paras, size, color, bold, fam, align, anchor, lh, after, wrap = op
        tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.word_wrap = wrap
        if FIXED_BOXES:
            tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.vertical_anchor = MSO_ANCHOR.TOP if anchor == "t" else MSO_ANCHOR.MIDDLE
        for i, p in enumerate(paras):
            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            para.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
            para.line_spacing = Pt(size * lh)
            para.space_after = Pt(after)
            for text, st in norm_para(p, color, bold, fam):
                r = para.add_run()
                r.text = text
                f = r.font
                f.size = Pt(size)
                f.bold = st["bold"]
                f.color.rgb = rgb(st["color"])
                name = UI_NAME if st["fam"] == "ui" else MONO_NAME
                f.name = name
                rpr = r._r.get_or_add_rPr()
                for tag in ("a:ea", "a:cs"):
                    e = etree.SubElement(rpr, qn(tag))
                    e.set("typeface", UI_NAME)
