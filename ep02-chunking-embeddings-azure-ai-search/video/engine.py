"""Pillow-based animated slide engine for the 'Enterprise GenAI & Agentic AI on Azure' series."""
import math
import os
import random
import re
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter, ImageFont
from pygments import lex
from pygments.lexers import PythonLexer
from pygments.token import Token

W, H, FPS = 1920, 1080, 25
HERE = os.path.dirname(os.path.abspath(__file__))
PHOTO = os.environ.get("EP_PHOTO", os.path.join(HERE, "assets", "avatar_round.png"))
SERIES = "ENTERPRISE GENAI & AGENTIC AI ON AZURE"
EPISODE = "EPISODE 2"

NAVY, NAVY2 = (5, 12, 30), (8, 30, 74)
AZURE, SKY, CYAN = (0, 120, 212), (90, 175, 255), (0, 205, 255)
WHITE, GREY, DIM = (255, 255, 255), (172, 188, 214), (112, 130, 164)
GREEN, ORANGE, RED, PURPLE, PINK = (70, 222, 150), (255, 178, 64), (255, 92, 92), (172, 126, 255), (255, 110, 190)
PANEL, PANEL2, LINE = (13, 27, 58), (19, 40, 84), (40, 70, 130)


@lru_cache(None)
def F(weight: str, size: int):
    return ImageFont.truetype(f"{HERE}/fonts/Inter-{weight}.ttf", size)


@lru_cache(None)
def M(size: int, bold: bool = False):
    return ImageFont.truetype(f"{HERE}/fonts/JetBrainsMono-{'Bold' if bold else 'Regular'}.ttf", size)


def ease(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def rgba(c, a=255):
    return (c[0], c[1], c[2], a)


def mix(a, b, f):
    return tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3))


# ---------------------------------------------------------------- text helpers
def wrap(text, font, maxw):
    lines, cur = [], ""
    for word in text.split():
        cand = f"{cur} {word}".strip()
        if font.getlength(cand.replace("{", "").replace("}", "")) <= maxw:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def rich(d, x, y, text, font, bold, color=WHITE, hl=CYAN, maxw=1600, lh=None):
    """Draw wrapped text; words inside {braces} are highlighted. Returns bottom y."""
    lh = lh or int(font.size * 1.38)
    words, on = [], False
    for tok in re.split(r"(\{|\})", text):
        if tok == "{":
            on = True
        elif tok == "}":
            on = False
        else:
            words += [(w, on) for w in tok.split()]
    cx, cy = x, y
    space = font.getlength(" ")
    for w, h in words:
        f = bold if h else font
        wl = f.getlength(w)
        if w[0] in ".,:;!?)" and cx > x:
            cx -= space
        if cx > x and cx + wl > x + maxw:
            cx, cy = x, cy + lh
        d.text((cx, cy), w, font=f, fill=hl if h else color)
        cx += wl + space
    return cy + lh


def pill(d, x, y, text, font, fill, fg=WHITE, padx=18, pady=8, outline=None):
    w = font.getlength(text)
    h = font.size + pady * 2
    d.rounded_rectangle((x, y, x + w + padx * 2, y + h), radius=h // 2, fill=fill, outline=outline, width=2)
    d.text((x + padx, y + pady - 2), text, font=font, fill=fg)
    return x + w + padx * 2


def grad_bar(img, x, y, w, h, c1=AZURE, c2=CYAN, radius=None):
    bar = Image.new("RGBA", (max(int(w), 1), h))
    bd = ImageDraw.Draw(bar)
    for i in range(int(w)):
        bd.line([(i, 0), (i, h)], fill=rgba(mix(c1, c2, i / max(w - 1, 1))))
    mask = Image.new("L", bar.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, bar.size[0] - 1, h - 1), radius=radius or h // 2, fill=255)
    img.paste(bar, (int(x), int(y)), mask)


@lru_cache(None)
def progress_strip():
    im = Image.new("RGB", (W, 6))
    d = ImageDraw.Draw(im)
    for i in range(W):
        d.line([(i, 0), (i, 6)], fill=mix(AZURE, CYAN, i / W))
    return im


# ---------------------------------------------------------------- background + avatar
@lru_cache(None)
def background():
    base = Image.new("RGB", (W, H), NAVY)
    px = base.load()
    for yy in range(0, H, 2):
        for xx in range(0, W, 2):
            g1 = math.exp(-(((xx - 1650) / 900) ** 2 + ((yy - 80) / 650) ** 2))
            g2 = math.exp(-(((xx - 150) / 700) ** 2 + ((yy - 1050) / 500) ** 2))
            c = mix(NAVY, NAVY2, min(1, g1 * 0.95 + g2 * 0.6))
            px[xx, yy] = c
            if xx + 1 < W:
                px[xx + 1, yy] = c
            if yy + 1 < H:
                px[xx, yy + 1] = c
                if xx + 1 < W:
                    px[xx + 1, yy + 1] = c
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid)
    for gx in range(0, W, 80):
        gd.line([(gx, 0), (gx, H)], fill=(90, 150, 255, 10))
    for gy in range(0, H, 80):
        gd.line([(0, gy), (W, gy)], fill=(90, 150, 255, 10))
    base.paste(grid, (0, 0), grid)
    return base


@lru_cache(None)
def particles():
    rnd = random.Random(7)
    tile = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    for _ in range(90):
        x, y, r = rnd.randrange(W), rnd.randrange(H), rnd.choice([1, 1, 2, 2, 3])
        c = rnd.choice([SKY, CYAN, WHITE])
        d.ellipse((x - r, y - r, x + r, y + r), fill=rgba(c, rnd.randrange(50, 140)))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for _ in range(6):
        x, y, r = rnd.randrange(W), rnd.randrange(H), rnd.randrange(40, 110)
        gd.ellipse((x - r, y - r, x + r, y + r), fill=(0, 140, 255, 28))
    glow = glow.filter(ImageFilter.GaussianBlur(40))
    tile = Image.alpha_composite(glow, tile)
    big = Image.new("RGBA", (W * 2, H * 2))
    for ox in (0, W):
        for oy in (0, H):
            big.paste(tile, (ox, oy))
    return big


def bg_frame(t):
    frame = background().copy()
    ox, oy = int(t * 14) % W, int(t * 7) % H
    layer = particles().crop((ox, oy, ox + W, oy + H))
    frame.paste(layer, (0, 0), layer)
    return frame


@lru_cache(None)
def avatar(diameter):
    src = Image.open(PHOTO).convert("RGB")
    s = min(src.size)
    top = max(0, int((src.size[1] - s) * 0.25))
    left = (src.size[0] - s) // 2
    sq = src.crop((left, top, left + s, top + s)).resize((diameter, diameter), Image.LANCZOS)
    mask = Image.new("L", (diameter * 4, diameter * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, diameter * 4 - 1, diameter * 4 - 1), fill=255)
    mask = mask.resize((diameter, diameter), Image.LANCZOS)
    out = Image.new("RGBA", (diameter, diameter))
    out.paste(sq, (0, 0), mask)
    return out


def draw_avatar(img, cx, cy, r, t=0.0, ring=8, glow=True):
    d = ImageDraw.Draw(img, "RGBA")
    if glow:
        for i in range(4):
            rr = r + ring + 6 + i * 7
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(0, 170, 255, 60 - i * 14), width=3)
    rr = r + ring
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=rgba(AZURE))
    a = int(t * 90) % 360
    d.arc((cx - rr, cy - rr, cx + rr, cy + rr), a, a + 120, fill=rgba(CYAN), width=ring)
    d.arc((cx - rr, cy - rr, cx + rr, cy + rr), a + 180, a + 250, fill=rgba(WHITE, 220), width=ring)
    av = avatar(2 * r)
    img.paste(av, (cx - r, cy - r), av)


# ---------------------------------------------------------------- elements
class El:
    def __init__(self, draw_fn, seg=0, delay=0.0, anim="fade_up", dur=0.6):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_fn(ImageDraw.Draw(layer, "RGBA"), layer)
        box = layer.getbbox() or (0, 0, 1, 1)
        self.img, self.pos = layer.crop(box), (box[0], box[1])
        self.seg, self.delay, self.anim, self.dur, self.at = seg, delay, anim, dur, 0.0

    def render(self, frame, p):
        p = ease(p)
        im, (x, y) = self.img, self.pos
        if self.anim == "wipe":
            w = max(1, int(im.size[0] * p))
            im = im.crop((0, 0, w, im.size[1]))
        elif self.anim == "grow":
            h = max(1, int(im.size[1] * p))
            im = im.crop((0, im.size[1] - h, im.size[0], im.size[1]))
            y += self.img.size[1] - h
        elif self.anim == "pop":
            s = 0.6 + 0.4 * p
            nw, nh = max(1, int(im.size[0] * s)), max(1, int(im.size[1] * s))
            x, y = x + (im.size[0] - nw) // 2, y + (im.size[1] - nh) // 2
            im = im.resize((nw, nh), Image.BILINEAR)
            im = fade(im, p)
        else:
            y += int((1 - p) * 34)
            im = fade(im, p)
        frame.paste(im, (int(x), int(y)), im)


def fade(im, f):
    if f >= 0.999:
        return im
    im = im.copy()
    a = im.getchannel("A").point([int(i * f) for i in range(256)])
    im.putalpha(a)
    return im


# ---------------------------------------------------------------- scene base
class Scene:
    chrome = True

    def __init__(self, spec):
        self.spec = spec
        self.title = spec.get("title", "")
        self.chapter = spec.get("chapter", "")
        self.segments = spec["say"]
        self.els: list[El] = []
        self._cache = {}

    def build(self):  # subclasses append to self.els
        pass

    def static(self, d, img):  # chrome drawn once
        if not self.chrome:
            return
        d.text((80, 44), SERIES, font=F("Bold", 20), fill=SKY)
        x = 80 + F("Bold", 20).getlength(SERIES) + 18
        d.text((x, 44), f"{EPISODE}  ·  {self.chapter.upper()}", font=F("SemiBold", 20), fill=DIM)
        d.text((80, 92), self.title, font=F("Bold", 58), fill=WHITE)
        grad_bar(img, 82, 172, 150, 7)
        d.text((80, H - 62), "Contoso Pharma  ·  R&D + Finance Intelligence Platform", font=F("Medium", 21), fill=DIM)

    def live(self, frame, t):
        pass

    def finalize(self, seg_starts, duration):
        self.duration = duration
        self.build()
        for e in self.els:
            e.at = seg_starts[min(e.seg, len(seg_starts) - 1)] + e.delay
        self.els.sort(key=lambda e: e.at)
        base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.static(ImageDraw.Draw(base, "RGBA"), base)
        self.base = base

    def frame(self, t, gt, total):
        frame = bg_frame(gt)
        done = tuple(i for i, e in enumerate(self.els) if t >= e.at + e.dur)
        if done not in self._cache:
            layer = self.base.copy()
            for i in done:
                self.els[i].render(layer, 1.0)
            self._cache = {done: layer}
        layer = self._cache[done]
        if t < 0.45:
            layer = fade(layer, ease(t / 0.45))
        frame.paste(layer, (0, 0), layer)
        for e in self.els:
            if e.at <= t < e.at + e.dur:
                e.render(frame, (t - e.at) / e.dur)
        self.live(frame, t)
        if self.chrome:
            draw_avatar(frame, W - 112, H - 112, 64, gt, ring=6, glow=False)
        d = ImageDraw.Draw(frame)
        d.rectangle((0, H - 6, W, H), fill=(10, 24, 52))
        pw = int(W * min(1, gt / total))
        if pw > 2:
            frame.paste(progress_strip().crop((0, 0, pw, 6)), (0, H - 6))
        return frame


# ---------------------------------------------------------------- scene types
class TitleScene(Scene):
    chrome = False

    def static(self, d, img):
        pass

    def build(self):
        s = self.spec
        self.els.append(El(lambda d, im: None, 0))
        def chip(d, im):
            pill(d, 820, 250, EPISODE, F("ExtraBold", 30), AZURE, padx=24, pady=12)
            pill(d, 1040, 250, s.get("level", "INTERMEDIATE"), F("Bold", 26), None, CYAN, padx=20, pady=14, outline=CYAN)
        self.els.append(El(chip, 0, 0.3, "pop"))
        for i, line in enumerate(s["lines"]):
            self.els.append(El(lambda d, im, i=i, line=line: d.text((816, 335 + i * 104), line, font=F("Black", 88), fill=WHITE), 0, 0.6 + i * 0.35, "wipe", 0.8))
        y0 = 335 + len(s["lines"]) * 104 + 18
        self.els.append(El(lambda d, im: d.text((820, y0), s["subtitle"], font=F("Bold", 46), fill=CYAN), 0, 1.6, "fade_up"))
        self.els.append(El(lambda d, im: grad_bar(im, 822, y0 + 78, 520, 8), 0, 1.9, "wipe"))
        def tags(d, im):
            x = 820
            for tg in s["tags"]:
                x = pill(d, x, y0 + 120, tg, F("SemiBold", 24), PANEL2, WHITE, outline=LINE) + 14
        self.els.append(El(tags, 0, 2.2, "fade_up"))
        self.els.append(El(lambda d, im: d.text((820, H - 120), SERIES, font=F("Bold", 28), fill=GREY), 0, 2.5, "fade_up"))

    def live(self, frame, t):
        r = int(215 * (0.85 + 0.15 * ease(t / 0.8)))
        draw_avatar(frame, 420, 540, r, t, ring=12)


class BulletScene(Scene):
    """items: list of (text, sub) ; numbered or icon bullets; optional side box."""

    def build(self):
        s = self.spec
        items, side = s["items"], s.get("side")
        maxw = 1000 if side else 1600
        y = s.get("y", 240)
        gap = s.get("gap", 26)
        segs = s.get("segs") or [i + 1 for i in range(len(items))]
        for i, it in enumerate(items):
            text, sub = (it, None) if isinstance(it, str) else it
            color = s.get("colors", [AZURE, CYAN, GREEN, ORANGE, PURPLE, PINK, SKY])[i % 7]
            f, fb = F("Medium", s.get("size", 36)), F("Bold", s.get("size", 36))
            nl = len(wrap(text, f, maxw - 90))
            subl = len(wrap(sub, F("Regular", 26), maxw - 90)) if sub else 0
            h = int(nl * f.size * 1.38 + subl * 36 + (8 if sub else 0))

            def draw(d, im, y=y, text=text, sub=sub, color=color, i=i):
                d.rounded_rectangle((80, y + 2, 80 + 52, y + 54), radius=14, fill=rgba(color, 235))
                lab = str(i + 1) if s.get("numbered", True) else "•"
                d.text((106, y + 28), lab, font=F("Bold", 28), fill=WHITE, anchor="mm")
                yy = rich(d, 160, y + 2, text, f, fb, WHITE, CYAN, maxw - 90)
                if sub:
                    rich(d, 160, yy + 4, sub, F("Regular", 26), F("SemiBold", 26), GREY, SKY, maxw - 90, 36)
            self.els.append(El(draw, segs[i], 0.0))
            y += max(h, 58) + gap
        if side:
            self.els.append(El(lambda d, im: side_box(d, im, side), side.get("seg", 0), 0.2, "pop"))


def side_box(d, im, side, x=1180, y=240, w=600):
    if side["kind"] == "stat":
        d.rounded_rectangle((x, y, x + w, y + 380), radius=28, fill=rgba(PANEL, 235), outline=rgba(AZURE), width=3)
        d.text((x + w // 2, y + 140), side["value"], font=F("Black", 130), fill=CYAN, anchor="mm")
        yy = y + 240
        for ln in wrap(side["label"], F("SemiBold", 30), w - 80):
            d.text((x + w // 2, yy), ln, font=F("SemiBold", 30), fill=WHITE, anchor="mm")
            yy += 42
    else:
        lines = side["lines"]
        hgt = 110 + sum(len(wrap(l, F("Regular", 27), w - 70)) * 38 + 14 for l in lines)
        d.rounded_rectangle((x, y, x + w, y + hgt), radius=24, fill=rgba(PANEL, 240), outline=rgba(side.get("color", AZURE)), width=3)
        d.rounded_rectangle((x, y, x + w, y + 70), radius=24, fill=rgba(side.get("color", AZURE)))
        d.rectangle((x, y + 46, x + w, y + 70), fill=rgba(side.get("color", AZURE)))
        d.text((x + 32, y + 16), side["title"], font=F("Bold", 32), fill=WHITE)
        yy = y + 96
        for l in lines:
            yy = rich(d, x + 34, yy, l, F("Regular", 27), F("Bold", 27), WHITE, CYAN, w - 70, 38) + 14


class CardScene(Scene):
    """cards: list of dict(title, body, tag?, color?) in a grid."""

    def build(self):
        s = self.spec
        cards, cols = s["cards"], s.get("cols", 3)
        gx, gy = 28, 26
        x0, y0 = 80, s.get("y", 230)
        cw = (W - 160 - gx * (cols - 1)) // cols
        rows = math.ceil(len(cards) / cols)
        ch = s.get("h", (H - 150 - y0 - gy * (rows - 1)) // rows)
        segs = s.get("segs") or [i + 1 for i in range(len(cards))]
        palette = [AZURE, CYAN, GREEN, ORANGE, PURPLE, PINK, SKY, RED]
        tf, bf = F("Bold", s.get("tsize", 31)), F("Regular", s.get("bsize", 24))
        for i, c in enumerate(cards):
            r, k = divmod(i, cols)
            x, y = x0 + k * (cw + gx), y0 + r * (ch + gy)
            color = c.get("color", palette[i % len(palette)])

            def draw(d, im, x=x, y=y, c=c, color=color):
                d.rounded_rectangle((x, y, x + cw, y + ch), radius=22, fill=rgba(PANEL, 238), outline=rgba(mix(color, NAVY, 0.35)), width=2)
                d.rounded_rectangle((x, y, x + 10, y + ch), radius=5, fill=rgba(color))
                d.text((x + 34, y + 22), c["title"], font=tf, fill=WHITE)
                if c.get("tag"):
                    tw = F("Bold", 19).getlength(c["tag"]) + 28
                    pill(d, x + cw - tw - 18, y + 24, c["tag"], F("Bold", 19), rgba(color, 60), color, padx=14, pady=6)
                rich(d, x + 34, y + 22 + tf.size + 18, c["body"], bf, F("SemiBold", bf.size), GREY, CYAN, cw - 60, int(bf.size * 1.4))
            self.els.append(El(draw, segs[i], 0.0, s.get("anim", "fade_up")))


class DiagramScene(Scene):
    """nodes: {id: (x, y, w, h, title, sub, color)}, edges: [(a, b, label)], order: [[ids...] per seg]."""

    def build(self):
        s = self.spec
        self.nodes, self.edges = s["nodes"], s["edges"]
        for seg, group in enumerate(s["order"]):
            for j, item in enumerate(group):
                if item in self.nodes:
                    self.els.append(El(lambda d, im, n=self.nodes[item]: node(d, *n), seg, j * 0.25, "pop", 0.5))
                else:
                    e = self.edges[item]
                    self.els.append(El(lambda d, im, e=e: edge(d, self.nodes, *e), seg, j * 0.25, "wipe", 0.5))
        self.edge_seg = {}
        for seg, group in enumerate(s["order"]):
            for j, item in enumerate(group):
                if isinstance(item, int):
                    self.edge_seg[item] = seg
        if s.get("note"):
            self.els.append(El(lambda d, im: rich(d, 80, H - 150, s["note"], F("Medium", 28), F("Bold", 28), GREY, CYAN, 1560), s.get("note_seg", 0), 0.4))

    def live(self, frame, t):
        d = ImageDraw.Draw(frame, "RGBA")
        for idx, e in enumerate(self.edges):
            el_at = [el.at for el in self.els]
            seg = self.edge_seg.get(idx)
            if seg is None:
                continue
            start = self.seg_starts[min(seg, len(self.seg_starts) - 1)] + 0.6
            if t < start:
                continue
            (x1, y1), (x2, y2) = anchors(self.nodes, e[0], e[1])
            for k in range(3):
                f = ((t - start) * 0.45 + k / 3) % 1
                px, py = x1 + (x2 - x1) * f, y1 + (y2 - y1) * f
                d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=rgba(CYAN, 230))
                d.ellipse((px - 13, py - 13, px + 13, py + 13), outline=rgba(CYAN, 80), width=3)

    def finalize(self, seg_starts, duration):
        self.seg_starts = seg_starts
        super().finalize(seg_starts, duration)


def node(d, x, y, w, h, title, sub, color):
    tf0 = F("Bold", 26 if w > 230 else 23)
    need = 40 + len(wrap(title, tf0, w - 24)) * (tf0.size + 6) + (len(wrap(sub, F("Regular", 20), w - 24)) * 26 + 4 if sub else 0)
    h = max(h, need)
    d.rounded_rectangle((x + 6, y + 8, x + w + 6, y + h + 8), radius=20, fill=(0, 0, 0, 90))
    d.rounded_rectangle((x, y, x + w, y + h), radius=20, fill=rgba(PANEL2, 250), outline=rgba(color), width=3)
    d.rounded_rectangle((x, y, x + w, y + 12), radius=6, fill=rgba(color))
    tf = F("Bold", 26 if w > 230 else 23)
    lines = wrap(title, tf, w - 24)
    yy = y + 26
    for ln in lines:
        d.text((x + w / 2, yy), ln, font=tf, fill=WHITE, anchor="ma")
        yy += tf.size + 6
    if sub:
        for ln in wrap(sub, F("Regular", 20), w - 24):
            d.text((x + w / 2, yy + 4), ln, font=F("Regular", 20), fill=GREY, anchor="ma")
            yy += 26


def anchors(nodes, a, b):
    ax, ay, aw, ah = nodes[a][:4]
    bx, by, bw, bh = nodes[b][:4]
    acx, acy, bcx, bcy = ax + aw / 2, ay + ah / 2, bx + bw / 2, by + bh / 2
    if abs(bcx - acx) * ah >= abs(bcy - acy) * aw:
        p1 = (ax + aw, acy) if bcx > acx else (ax, acy)
        p2 = (bx, bcy) if bcx > acx else (bx + bw, bcy)
    else:
        p1 = (acx, ay + ah) if bcy > acy else (acx, ay)
        p2 = (bcx, by) if bcy > acy else (bcx, by + bh)
    return p1, p2


def edge(d, nodes, a, b, label=""):
    (x1, y1), (x2, y2) = anchors(nodes, a, b)
    d.line([(x1, y1), (x2, y2)], fill=rgba(SKY, 210), width=4)
    ang = math.atan2(y2 - y1, x2 - x1)
    for s in (-1, 1):
        d.line([(x2, y2), (x2 - 20 * math.cos(ang + s * 0.45), y2 - 20 * math.sin(ang + s * 0.45))], fill=rgba(SKY), width=4)
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        f = F("SemiBold", 19)
        tw = f.getlength(label)
        if abs(x2 - x1) >= abs(y2 - y1):
            my -= 24
        else:
            mx += tw / 2 + 22
        d.rounded_rectangle((mx - tw / 2 - 10, my - 16, mx + tw / 2 + 10, my + 14), radius=12, fill=rgba(NAVY, 235), outline=rgba(LINE), width=1)
        d.text((mx, my - 1), label, font=f, fill=CYAN, anchor="mm")


TOKEN_COLORS = [
    (Token.Comment, (106, 170, 100)), (Token.Literal.String, (230, 160, 120)), (Token.Literal.Number, (181, 220, 168)),
    (Token.Keyword, (200, 140, 255)), (Token.Name.Function, (240, 225, 150)), (Token.Name.Class, (78, 214, 190)),
    (Token.Name.Builtin, (78, 214, 190)), (Token.Name.Decorator, (240, 225, 150)), (Token.Operator, (215, 215, 230)),
    (Token.Name.Namespace, (120, 200, 255)),
]


def tok_color(tt):
    for base, c in TOKEN_COLORS:
        if tt in base:
            return c
    return (220, 230, 250)


class CodeScene(Scene):
    """code: str ; groups: [(first_line, last_line, seg)] ; notes: [(seg, title, text)]."""
    terminal = False

    def build(self):
        s = self.spec
        lines = s["code"].strip("\n").split("\n")
        notes = s.get("notes", [])
        self.x0, self.y0 = 80, 220
        self.pw = 1110 if notes else W - 160
        fsz = s.get("fsize", 23 if notes else 25)
        self.lh = int(fsz * 1.45)
        self.font = M(fsz)
        ph = 70 + len(lines) * self.lh + 24
        self.ph = ph
        x0, y0, pw = self.x0, self.y0, self.pw

        def panel(d, im):
            d.rounded_rectangle((x0 + 8, y0 + 10, x0 + pw + 8, y0 + ph + 10), radius=18, fill=(0, 0, 0, 110))
            d.rounded_rectangle((x0, y0, x0 + pw, y0 + ph), radius=18, fill=(10, 16, 34, 250), outline=rgba(LINE), width=2)
            d.rounded_rectangle((x0, y0, x0 + pw, y0 + 52), radius=18, fill=rgba((22, 34, 66)))
            d.rectangle((x0, y0 + 34, x0 + pw, y0 + 52), fill=rgba((22, 34, 66)))
            for k, c in enumerate([RED, ORANGE, GREEN]):
                d.ellipse((x0 + 22 + k * 28, y0 + 18, x0 + 38 + k * 28, y0 + 34), fill=rgba(c))
            d.text((x0 + 130, y0 + 14), s.get("file", ""), font=F("SemiBold", 22), fill=GREY)
        self.els.append(El(panel, 0, 0.0, "fade_up", 0.5))
        groups = s.get("groups") or [(1, len(lines), 0)]
        for a, b, seg in groups:
            def draw(d, im, a=a, b=b):
                for n in range(a, b + 1):
                    y = y0 + 66 + (n - 1) * self.lh
                    line = lines[n - 1]
                    if self.terminal:
                        color = GREEN if line.startswith("$") else (CYAN if line.startswith(">>") else (215, 225, 245))
                        d.text((x0 + 28, y), line, font=M(self.font.size, line.startswith("$")), fill=color)
                        continue
                    d.text((x0 + 18, y), f"{n:>2}", font=self.font, fill=(80, 98, 135))
                    x = x0 + 70
                    for tt, val in lex(line, PythonLexer()):
                        val = val.rstrip("\n")
                        if val:
                            d.text((x, y), val, font=self.font, fill=tok_color(tt))
                            x += self.font.getlength(val)
            self.els.append(El(draw, seg, 0.15, "wipe", s.get("wipe", 1.0)))
        self.groups = groups
        ny = 220
        for seg, title, text in notes:
            hgt = 84 + len(wrap(text, F("Regular", 26), 470)) * 37

            def nd(d, im, ny=ny, title=title, text=text, hgt=hgt):
                d.rounded_rectangle((1225, ny, 1225 + 530, ny + hgt), radius=20, fill=rgba(PANEL, 240), outline=rgba(AZURE), width=2)
                d.text((1255, ny + 20), title, font=F("Bold", 28), fill=CYAN)
                rich(d, 1255, ny + 66, text, F("Regular", 26), F("Bold", 26), WHITE, CYAN, 470, 37)
            self.els.append(El(nd, seg, 0.3, "fade_up"))
            ny += hgt + 20

    def live(self, frame, t):
        if self.terminal or not self.spec.get("highlight", True):
            return
        cur = None
        for a, b, seg in self.groups:
            st = self.seg_starts[min(seg, len(self.seg_starts) - 1)]
            if t >= st:
                cur = (a, b)
        if cur and len(self.groups) > 1:
            d = ImageDraw.Draw(frame, "RGBA")
            ya = self.y0 + 62 + (cur[0] - 1) * self.lh
            yb = self.y0 + 62 + cur[1] * self.lh
            d.rectangle((self.x0 + 4, ya, self.x0 + 9, yb), fill=rgba(CYAN))
            d.rectangle((self.x0 + 10, ya, self.x0 + self.pw - 4, yb), fill=(0, 160, 255, 22))

    def finalize(self, seg_starts, duration):
        self.seg_starts = seg_starts
        super().finalize(seg_starts, duration)


class TerminalScene(CodeScene):
    terminal = True


class TableScene(Scene):
    """header: [...], rows: [[...]], widths: [...], hl: set(row idx), segs per row."""

    def build(self):
        s = self.spec
        header, rows, widths = s["header"], s["rows"], s["widths"]
        x0, y0, rh = 80, s.get("y", 235), s.get("rh", 62)
        fsz = s.get("fsize", 25)
        tw = sum(widths)

        def hdr(d, im):
            d.rounded_rectangle((x0, y0, x0 + tw, y0 + rh), radius=14, fill=rgba(AZURE))
            x = x0
            for c, w in zip(header, widths):
                d.text((x + 20, y0 + rh / 2), c, font=F("Bold", fsz), fill=WHITE, anchor="lm")
                x += w
        self.els.append(El(hdr, 0, 0.1))
        segs = s.get("segs") or [1] * len(rows)
        for i, r in enumerate(rows):
            y = y0 + rh * (i + 1) + 4

            def draw(d, im, y=y, r=r, i=i):
                hl = i in s.get("hl", ())
                fill = rgba((18, 70, 60), 245) if hl else rgba(PANEL if i % 2 == 0 else PANEL2, 240)
                d.rectangle((x0, y, x0 + tw, y + rh - 4), fill=fill)
                x = x0
                for j, (c, w) in enumerate(zip(r, widths)):
                    f = F("SemiBold" if j == 0 else "Regular", fsz)
                    d.text((x + 20, y + (rh - 4) / 2), str(c), font=f, fill=GREEN if hl and j == 0 else WHITE, anchor="lm")
                    x += w
            self.els.append(El(draw, segs[i], 0.12 * (i if len(set(segs)) == 1 else 0)))
        if s.get("note"):
            ny = y0 + rh * (len(rows) + 1) + 30
            self.els.append(El(lambda d, im: rich(d, 80, ny, s["note"], F("Medium", 28), F("Bold", 28), GREY, CYAN, 1580), s.get("note_seg", 1), 0.3))


class BarScene(Scene):
    """bars: [(label, value)], max, fmt, best index set, segs."""

    def build(self):
        s = self.spec
        bars = s["bars"]
        x0, y0, bh, gap = 80, s.get("y", 250), s.get("bh", 52), s.get("gap", 18)
        lw, maxw = 360, s.get("maxw", 1000)
        segs = s.get("segs") or [1] * len(bars)
        self.els.append(El(lambda d, im: d.text((x0, y0 - 52), s["metric"], font=F("SemiBold", 28), fill=GREY), 0))
        for i, (label, val) in enumerate(bars):
            y = y0 + i * (bh + gap)
            best = i in s.get("best", ())
            color = GREEN if best else (AZURE if i % 2 == 0 else SKY)
            self.els.append(El(lambda d, im, y=y, label=label: d.text((x0 + lw - 20, y + bh / 2), label, font=F("SemiBold", 28), fill=WHITE, anchor="rm"), segs[i], 0.1 * i if len(set(segs)) == 1 else 0))

            def bar(d, im, y=y, val=val, color=color):
                w = max(8, int(maxw * val / s["max"]))
                d.rounded_rectangle((x0 + lw, y, x0 + lw + w, y + bh), radius=10, fill=rgba(color))
                d.text((x0 + lw + w + 18, y + bh / 2), s.get("fmt", "{:.2f}").format(val), font=F("Bold", 28), fill=WHITE, anchor="lm")
            self.els.append(El(bar, segs[i], 0.1 * i + 0.1 if len(set(segs)) == 1 else 0.1, "wipe", 0.9))
        if s.get("side"):
            self.els.append(El(lambda d, im: side_box(d, im, s["side"], x=1500, y=240, w=340), s["side"].get("seg", 2), 0.2, "pop"))


class StatementScene(Scene):
    def build(self):
        s = self.spec
        y = s.get("y", 330)
        segs = s.get("segs") or list(range(len(s["lines"])))
        for i, ln in enumerate(s["lines"]):
            size = s.get("size", 64)
            self.els.append(El(lambda d, im, y=y, ln=ln: rich(d, 80, y, ln, F("Bold", size), F("Black", size), WHITE, CYAN, 1700), segs[i], 0.1, "fade_up", 0.7))
            y += int(size * 1.5) * len(wrap(ln, F("Bold", size), 1700))


class OutroScene(Scene):
    chrome = False

    def build(self):
        s = self.spec
        self.els.append(El(lambda d, im: d.text((W / 2, 470), "Thanks for watching!", font=F("Black", 80), fill=WHITE, anchor="mm"), 0, 0.4, "pop"))
        self.els.append(El(lambda d, im: d.text((W / 2, 545), s.get("sub", SERIES.title()), font=F("SemiBold", 34), fill=CYAN, anchor="mm"), 0, 0.8))
        btns = [("LIKE", AZURE, "thumb"), ("SUBSCRIBE", (230, 33, 23), None), ("BELL", ORANGE, "bell"), ("SHARE", GREEN, "share"), ("COMMENT", PURPLE, "chat")]
        bw, gap = 290, 30
        x = (W - (bw * len(btns) + gap * (len(btns) - 1))) / 2
        self.btn_boxes, self.btn_els = [], []
        for i, (lab, col, icon) in enumerate(btns):
            box = (x, 640, x + bw, 740)
            self.btn_boxes.append((box, lab, col))

            def draw(d, im, box=box, lab=lab, col=col, icon=icon):
                x1, y1, x2, y2 = box
                d.rounded_rectangle((x1 + 5, y1 + 8, x2 + 5, y2 + 8), radius=50, fill=(0, 0, 0, 100))
                d.rounded_rectangle(box, radius=50, fill=rgba(col))
                cx = x1 + 58
                cy = (y1 + y2) / 2
                icon_draw(d, icon or "play", cx, cy)
                d.text((x1 + 100, cy), lab if lab != "BELL" else "NOTIFY", font=F("ExtraBold", 30), fill=WHITE, anchor="lm")
            el = El(draw, s.get("btn_segs", [1, 1, 2, 2, 2])[i], 0.25 * i, "pop", 0.5)
            self.els.append(el)
            self.btn_els.append(el)
            x += bw + gap
        if s.get("footer"):
            self.els.append(El(lambda d, im: d.text((W / 2, 860), s["footer"], font=F("Medium", 30), fill=GREY, anchor="mm"), s.get("footer_seg", 3), 0.2))

    def live(self, frame, t):
        draw_avatar(frame, W // 2, 245, 140, t, ring=10)
        d = ImageDraw.Draw(frame, "RGBA")
        sub_at = self.btn_els[1].at + 1.2
        (x1, y1, x2, y2), _, _ = self.btn_boxes[1]
        if t > sub_at:
            k = min(1, (t - sub_at) / 0.6)
            cx, cy = x2 + 80 - (x2 - x1) * 0.45 * k, y2 + 90 - 60 * k
            if k >= 1:
                d.rounded_rectangle((x1, y1, x2, y2), radius=50, fill=(70, 78, 96, 255))
                icon_draw(d, "check", x1 + 58, (y1 + y2) / 2)
                d.text((x1 + 100, (y1 + y2) / 2), "SUBSCRIBED", font=F("ExtraBold", 27), fill=WHITE, anchor="lm")
                if t - sub_at < 1.4:
                    rr = 40 + (t - sub_at - 0.6) * 160
                    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(255, 255, 255, max(0, int(200 - (t - sub_at) * 140))), width=4)
            pts = [(cx, cy), (cx, cy + 46), (cx + 12, cy + 35), (cx + 24, cy + 58), (cx + 32, cy + 54), (cx + 21, cy + 31), (cx + 36, cy + 31)]
            d.polygon(pts, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))


def icon_draw(d, kind, cx, cy):
    wcol = (255, 255, 255, 255)
    if kind == "thumb":
        d.rounded_rectangle((cx - 22, cy - 4, cx - 12, cy + 22), radius=3, fill=wcol)
        d.rounded_rectangle((cx - 8, cy - 6, cx + 22, cy + 22), radius=6, fill=wcol)
        d.polygon([(cx - 8, cy - 4), (cx + 2, cy - 26), (cx + 10, cy - 22), (cx + 6, cy - 4)], fill=wcol)
    elif kind == "bell":
        d.pieslice((cx - 20, cy - 24, cx + 20, cy + 16), 180, 360, fill=wcol)
        d.rectangle((cx - 20, cy - 4, cx + 20, cy + 12), fill=wcol)
        d.polygon([(cx - 26, cy + 16), (cx + 26, cy + 16), (cx + 20, cy + 8), (cx - 20, cy + 8)], fill=wcol)
        d.ellipse((cx - 7, cy + 16, cx + 7, cy + 28), fill=wcol)
    elif kind == "share":
        for px, py in [(cx + 16, cy - 16), (cx - 16, cy), (cx + 16, cy + 16)]:
            d.ellipse((px - 8, py - 8, px + 8, py + 8), fill=wcol)
        d.line([(cx + 16, cy - 16), (cx - 16, cy), (cx + 16, cy + 16)], fill=wcol, width=4)
    elif kind == "chat":
        d.rounded_rectangle((cx - 24, cy - 20, cx + 24, cy + 12), radius=8, fill=wcol)
        d.polygon([(cx - 12, cy + 10), (cx - 14, cy + 26), (cx + 2, cy + 10)], fill=wcol)
    elif kind == "check":
        d.line([(cx - 16, cy), (cx - 4, cy + 13), (cx + 18, cy - 13)], fill=wcol, width=7)
    else:
        d.rounded_rectangle((cx - 26, cy - 18, cx + 26, cy + 18), radius=10, fill=wcol)
        d.polygon([(cx - 8, cy - 10), (cx - 8, cy + 10), (cx + 10, cy)], fill=(230, 33, 23, 255))


TYPES = {"title": TitleScene, "bullets": BulletScene, "cards": CardScene, "diagram": DiagramScene, "code": CodeScene,
         "terminal": TerminalScene, "table": TableScene, "bars": BarScene, "statement": StatementScene, "outro": OutroScene}


def make_scene(spec):
    return TYPES[spec["type"]](spec)
