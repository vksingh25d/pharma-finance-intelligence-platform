"""Drawing primitives, theme and syntax highlighting for the Episode 4 renderer."""
import math
import random
import re

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 30
NAVY0, NAVY1 = (6, 16, 36), (12, 36, 72)
AZURE, CYAN, WHITE = (0, 120, 212), (80, 230, 255), (240, 246, 252)
MUTED, CARD, CARD2 = (150, 175, 200), (17, 38, 72), (24, 52, 96)
GREEN, AMBER, RED, PURPLE = (63, 185, 80), (255, 185, 0), (232, 17, 35), (180, 140, 255)
SERIES = "Enterprise GenAI & Agentic AI on Azure"

F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf"
F_MONOB = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf"
_fonts = {}


def font(size, bold=False, mono=False):
    path = (F_MONOB if bold else F_MONO) if mono else (F_BOLD if bold else F_SANS)
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def prog(t, t0, dur=0.6):
    return ease((t - t0) / dur)


def rgba(c, a):
    return (c[0], c[1], c[2], int(255 * max(0, min(1, a))))


def mix(c1, c2, k):
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))


def make_background():
    img = Image.new("RGB", (W, H))
    px = Image.linear_gradient("L").resize((W, H)).rotate(-20, expand=False)
    base = Image.composite(Image.new("RGB", (W, H), NAVY1), Image.new("RGB", (W, H), NAVY0), px)
    img.paste(base)
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=(80, 140, 220, 10))
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=(80, 140, 220, 10))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W - 700, -400, W + 300, 500], fill=(0, 120, 212, 60))
    gd.ellipse([-300, H - 400, 500, H + 300], fill=(80, 230, 255, 30))
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    img.paste(glow, (0, 0), glow)
    return img


random.seed(4)
PARTICLES = [(random.random() * W, random.random() * H, random.uniform(-12, 12), random.uniform(-20, -6),
              random.uniform(1.5, 3.5)) for _ in range(55)]


def particles(d, t):
    for x, y, vx, vy, r in PARTICLES:
        px, py = (x + vx * t) % W, (y + vy * t) % H
        a = 0.25 + 0.2 * math.sin(t * 1.3 + x)
        d.ellipse([px - r, py - r, px + r, py + r], fill=rgba(CYAN, a))


def circle_photo(path, size, ring=8):
    src = Image.open(path).convert("RGB")
    w, h = src.size
    side = min(w, h)
    top = max(0, int((h - side) * 0.15))
    sq = src.crop(((w - side) // 2, top, (w - side) // 2 + side, top + side)).resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size * 4 - 1, size * 4 - 1], fill=255)
    mask = mask.resize((size, size), Image.LANCZOS)
    out = Image.new("RGBA", (size + 2 * ring, size + 2 * ring), (0, 0, 0, 0))
    big = (size + 2 * ring) * 4
    ringm = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ringm)
    rd.ellipse([0, 0, big - 1, big - 1], fill=AZURE + (255,))
    rd.ellipse([ring * 2, ring * 2, big - 1 - ring * 2, big - 1 - ring * 2], fill=CYAN + (255,))
    out.alpha_composite(ringm.resize(out.size, Image.LANCZOS))
    out.paste(sq, (ring, ring), mask)
    return out


def wrap(text, fnt, maxw):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if fnt.getlength(trial) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text(d, xy, s, size=32, color=WHITE, a=1.0, bold=False, mono=False, anchor="la"):
    d.text(xy, s, font=font(size, bold, mono), fill=rgba(color, a), anchor=anchor)


def rbox(d, box, fill, a=1.0, r=18, outline=None, width=2):
    d.rounded_rectangle(box, radius=r, fill=rgba(fill, a),
                        outline=rgba(outline, a) if outline else None, width=width)


def arrow(d, p1, p2, color=CYAN, a=1.0, width=4, dashed=False, head=16, k=1.0):
    x1, y1 = p1
    x2, y2 = x1 + (p2[0] - x1) * k, y1 + (p2[1] - y1) * k
    if dashed:
        n = int(math.hypot(x2 - x1, y2 - y1) // 18)
        for i in range(0, n, 2):
            sx, sy = x1 + (x2 - x1) * i / max(n, 1), y1 + (y2 - y1) * i / max(n, 1)
            ex, ey = x1 + (x2 - x1) * (i + 1) / max(n, 1), y1 + (y2 - y1) * (i + 1) / max(n, 1)
            d.line([(sx, sy), (ex, ey)], fill=rgba(color, a), width=width)
    else:
        d.line([(x1, y1), (x2, y2)], fill=rgba(color, a), width=width)
    if k >= 0.98:
        ang = math.atan2(y2 - y1, x2 - x1)
        pts = [(x2, y2), (x2 - head * math.cos(ang - 0.45), y2 - head * math.sin(ang - 0.45)),
               (x2 - head * math.cos(ang + 0.45), y2 - head * math.sin(ang + 0.45))]
        d.polygon(pts, fill=rgba(color, a))


def flow_dot(d, p1, p2, t, speed=0.6, color=CYAN, a=1.0, r=7, phase=0.0):
    f = (t * speed + phase) % 1.0
    x, y = p1[0] + (p2[0] - p1[0]) * f, p1[1] + (p2[1] - p1[1]) * f
    d.ellipse([x - r - 4, y - r - 4, x + r + 4, y + r + 4], fill=rgba(color, 0.25 * a))
    d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(color, a))


KW = set("def class return if for in async await import from not and or else elif with as None True False raise lambda is try except while yield".split())
TOKEN = re.compile(r'(#.*$)|("""|f?"[^"]*"|\'[^\']*\')|(@\w+(?:\.\w+)*)|(\b\d+(?:\.\d+)?\b)|(\b\w+\b)|(\s+)|(.)')
C_DEF, C_KW, C_STR, C_COM = (212, 212, 212), (197, 134, 192), (206, 145, 120), (106, 153, 85)
C_FN, C_NUM, C_CLS, C_BLT = (220, 220, 170), (181, 206, 168), (78, 201, 176), (86, 156, 214)
BUILTINS = {"self", "print", "len", "sum", "all", "any", "sorted", "dict", "list", "str", "int", "round", "getattr", "range"}


def highlight(line, in_doc):
    """Return [(text, color)] tokens and whether we are inside a docstring afterwards."""
    if in_doc or line.strip().startswith('"""'):
        closes = line.count('"""')
        still = (in_doc and closes == 0) or (not in_doc and closes == 1)
        return [(line, C_STR)], still
    out, prev = [], ""
    for m in TOKEN.finditer(line):
        com, st, dec, num, word, ws, other = m.groups()
        if com:
            out.append((com, C_COM))
        elif st:
            out.append((st, C_STR))
        elif dec:
            out.append((dec, C_FN))
        elif num:
            out.append((num, C_NUM))
        elif word:
            if word in KW:
                col = C_KW if word not in ("None", "True", "False") else C_BLT
            elif prev in ("def",):
                col = C_FN
            elif prev in ("class",) or word[:1].isupper():
                col = C_CLS
            elif word in BUILTINS:
                col = C_BLT
            else:
                col = C_DEF
            out.append((word, col))
            prev = word
        else:
            out.append((ws or other, C_DEF))
    return out, False
