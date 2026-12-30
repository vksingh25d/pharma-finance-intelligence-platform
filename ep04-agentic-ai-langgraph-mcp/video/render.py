"""Render Episode 4 scenes to MP4 clips (PIL frames piped to ffmpeg), then concatenate."""
import json
import math
import os
import pathlib
import subprocess
import sys
from multiprocessing import Pool

from PIL import Image, ImageDraw

import gfx
from gfx import (AMBER, AZURE, CARD, CARD2, CYAN, FPS, GREEN, H, MUTED, PURPLE, RED, SERIES, W, WHITE,
                 arrow, ease, flow_dot, font, highlight, mix, prog, rbox, rgba, text, wrap)
from scenes import EP_SUB, EP_TITLE, SCENES

ROOT = pathlib.Path(__file__).parent
CODE = ROOT.parent
PHOTO = os.environ.get("EP_PHOTO", str(ROOT / "assets" / "avatar_round.png"))
LEAD, TAIL = 0.7, 1.1
BG = gfx.make_background()
AVATAR = gfx.circle_photo(PHOTO, 150, ring=7)
BIG_PHOTO = gfx.circle_photo(PHOTO, 360, ring=12)


def audio_len(sid):
    if not (ROOT / "audio" / f"{sid}.srt").exists():
        return len(next(s for s in SCENES if s["id"] == sid)["say"].split()) / 2.5
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          str(ROOT / "audio" / f"{sid}.mp3")], capture_output=True, text=True).stdout
    return float(out.strip())


def timeline():
    t, rows = 0.0, []
    for s in SCENES:
        a = audio_len(s["id"])
        dur = LEAD + a + TAIL + (1.5 if s["type"] == "outro" else 0)
        rows.append({"id": s["id"], "start": t, "dur": dur, "audio": a})
        t += dur
    return rows, t


# ---------------------------------------------------------------- chrome
def chrome(img, d, s, t, gstart, total, show_avatar=True):
    text(d, (60, 38), "EP 04", 24, AZURE, bold=True)
    rbox(d, (52, 30, 140, 70), AZURE, 0.0, 10, outline=AZURE)
    text(d, (160, 40), SERIES, 22, MUTED)
    label = s.get("chapter", "")
    w = font(22, True).getlength(label)
    rbox(d, (W - 90 - w, 28, W - 50, 72), (10, 30, 60), 0.85, 22, outline=CYAN, width=2)
    text(d, (W - 70 - w, 38), label, 22, CYAN, bold=True)
    p = (gstart + t) / total
    d.rectangle((0, H - 8, W, H), fill=rgba((20, 40, 70), 1))
    d.rectangle((0, H - 8, int(W * p), H), fill=rgba(AZURE, 1))
    d.rectangle((max(0, int(W * p) - 80), H - 8, int(W * p), H), fill=rgba(CYAN, 1))
    if show_avatar:
        pulse = 1 + 0.03 * math.sin(t * 2.2)
        r = int(92 * pulse)
        cx, cy = W - 118, H - 128
        d.ellipse((cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6), outline=rgba(CYAN, 0.35), width=3)
        img.paste(AVATAR, (cx - AVATAR.width // 2, cy - AVATAR.height // 2), AVATAR)


def heading(d, s, t, y=110):
    k = prog(t, 0.1, 0.7)
    text(d, (100 - 40 * (1 - k), y), s["heading"], 52, WHITE, k, bold=True)
    wlen = font(52, True).getlength(s["heading"])
    d.rectangle((100, y + 74, 100 + int(min(wlen, 520) * prog(t, 0.4, 0.9)), y + 80), fill=rgba(CYAN, 1))


def schedule(n, audio, first=1.4, frac=0.78):
    span = max(audio * frac - first, 1)
    return [LEAD + first + span * i / max(n, 1) for i in range(n)]


# ---------------------------------------------------------------- scene types
def sc_title(img, d, s, t, a):
    cx, cy = 1420, 520
    for i in range(4):
        rr = 230 + ((t * 70 + i * 90) % 360)
        alpha = max(0, 0.5 - (rr - 230) / 720)
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=rgba(CYAN, alpha), width=3)
    for i in range(3):
        start = (t * 60 * (1 + i * 0.4) + i * 120) % 360
        r = 222 + i * 16
        d.arc((cx - r, cy - r, cx + r, cy + r), start, start + 70, fill=rgba([AZURE, CYAN, PURPLE][i], 0.9), width=6)
    k = prog(t, 0.2, 1.0)
    ph = BIG_PHOTO.resize((int(BIG_PHOTO.width * (0.7 + 0.3 * k)),) * 2)
    img.paste(ph, (cx - ph.width // 2, cy - ph.height // 2), ph)
    x = 110
    text(d, (x, 210), SERIES.upper(), 30, CYAN, prog(t, 0.3), bold=True)
    k2 = prog(t, 0.6)
    rbox(d, (x, 270, x + 250, 330), AZURE, k2, 30)
    text(d, (x + 125, 300), "EPISODE 4", 30, WHITE, k2, bold=True, anchor="mm")
    lines = wrap(EP_TITLE, font(84, True), 900)
    for i, ln in enumerate(lines):
        kk = prog(t, 0.9 + 0.25 * i, 0.8)
        text(d, (x - 60 * (1 - kk), 370 + i * 100), ln, 84, WHITE, kk, bold=True)
    y = 370 + len(lines) * 100 + 20
    text(d, (x, y), EP_SUB, 44, CYAN, prog(t, 1.6), bold=True)
    text(d, (x, y + 80), "Contoso Pharma  \u2022  R&D + Finance Intelligence Platform", 30, MUTED, prog(t, 2.0))
    sweep = (t * 500) % (W + 600) - 300
    d.polygon([(sweep, 0), (sweep + 80, 0), (sweep - 220, H), (sweep - 300, H)], fill=(255, 255, 255, 8))


def sc_bullets(img, d, s, t, a):
    heading(d, s, t)
    times = schedule(len(s["bullets"]), a)
    for i, (b, t0) in enumerate(zip(s["bullets"], times)):
        k = prog(t, t0, 0.6)
        y = 250 + i * 118
        x = 120 + 60 * (1 - k)
        rbox(d, (x, y, x + 1480, y + 96), CARD, 0.9 * k, 20, outline=AZURE if i else CYAN)
        d.ellipse((x + 22, y + 20, x + 78, y + 76), fill=rgba(AZURE, k))
        text(d, (x + 50, y + 48), str(i + 1), 28, WHITE, k, bold=True, anchor="mm")
        if b.startswith("Purpose:"):
            text(d, (x + 105, y + 48), "PURPOSE", 26, AMBER, k, bold=True, anchor="lm")
            text(d, (x + 125 + font(26, True).getlength("PURPOSE"), y + 48), b[8:].strip(), 31, WHITE, k, anchor="lm")
        else:
            text(d, (x + 105, y + 48), b, 31, WHITE, k, anchor="lm")


def sc_cards(img, d, s, t, a):
    heading(d, s, t)
    cards = s["cards"]
    times = schedule(len(cards), a)
    if "highlight" in s:
        for i, ((tag, body), t0) in enumerate(zip(cards, times)):
            k = prog(t, t0)
            y = 240 + i * 150
            hi = i == s["highlight"]
            col = CYAN if hi else AZURE
            d.line((180, y + 60, 180, y + 210), fill=rgba(MUTED, 0.4 * k), width=4) if i < len(cards) - 1 else None
            d.ellipse((140, y + 20, 220, y + 100), fill=rgba(col, k))
            text(d, (180, y + 60), tag, 22, (6, 16, 36) if hi else WHITE, k, bold=True, anchor="mm")
            x = 260 + 50 * (1 - k)
            rbox(d, (x, y + 10, x + 1300, y + 110), CARD2 if hi else CARD, k, 18, outline=col, width=3 if hi else 2)
            text(d, (x + 30, y + 60), body, 32 if hi else 30, WHITE, k, bold=hi, anchor="lm")
        return
    cols = 4
    cw, ch = 400, 300
    for i, ((title, body), t0) in enumerate(zip(cards, times)):
        k = prog(t, t0)
        r, c = divmod(i, cols)
        x, y = 100 + c * (cw + 30), 250 + r * (ch + 40) + 40 * (1 - k)
        rbox(d, (x, y, x + cw, y + ch), CARD, k, 22, outline=AZURE)
        d.rectangle((x + 2, y + 2, x + cw - 2, y + 12), fill=rgba([CYAN, AZURE, PURPLE, GREEN][i % 4], k))
        text(d, (x + 30, y + 50), title, 32, CYAN, k, bold=True)
        for j, ln in enumerate(wrap(body, font(27), cw - 60)):
            text(d, (x + 30, y + 120 + j * 40), ln, 27, WHITE, k)


def sc_usecase(img, d, s, t, a):
    heading(d, s, t)
    text(d, (100, 230), "CONTOSO PHARMA  \u2022  synthetic projects Alpha \u2013 Foxtrot", 26, MUTED, prog(t, 0.6), bold=True)
    q = s["question"]
    n = int(len(q) * ease((t - 1.2) / 3.0))
    rbox(d, (100, 290, 1700, 490), CARD2, prog(t, 1.0), 26, outline=CYAN, width=3)
    text(d, (140, 315), "CONTROLLER ASKS", 22, AMBER, prog(t, 1.0), bold=True)
    for j, ln in enumerate(wrap(q[:n], font(44, True), 1500)):
        text(d, (140, 355 + j * 54), ln, 44, WHITE, 1, bold=True)
    times = schedule(len(s["facts"]), a, first=6.0, frac=0.7)
    for i, ((t1, t2), t0) in enumerate(zip(s["facts"], times)):
        k = prog(t, t0)
        x, y = 100 + i * 400, 550 + 40 * (1 - k)
        col = [CYAN, AZURE, AMBER, GREEN][i]
        rbox(d, (x, y, x + 370, y + 240), CARD, k, 22, outline=col, width=3)
        d.ellipse((x + 30, y + 30, x + 90, y + 90), fill=rgba(col, k))
        text(d, (x + 60, y + 60), "DFPA"[i], 28, (6, 16, 36), k, bold=True, anchor="mm")
        text(d, (x + 30, y + 120), t1, 32, WHITE, k, bold=True)
        for j, ln in enumerate(wrap(t2, font(26), 320)):
            text(d, (x + 30, y + 170 + j * 34), ln, 26, MUTED, k)
    k = prog(t, LEAD + a * 0.82)
    text(d, (100, 860), "One question \u2192 4 skills, 4 data sources, 1 audit trail \u2192 a team of agents", 34, CYAN, k, bold=True)


def sc_loop(img, d, s, t, a):
    heading(d, s, t)
    cx, cy, R = 600, 600, 270
    k0 = prog(t, 0.8)
    d.ellipse((cx - 120, cy - 120, cx + 120, cy + 120), fill=rgba(AZURE, k0), outline=rgba(CYAN, k0), width=4)
    for j, ln in enumerate(s["center"].split("\n")):
        text(d, (cx, cy - 20 + j * 44), ln, 36, WHITE, k0, bold=True, anchor="mm")
    n = len(s["steps"])
    times = schedule(n, a * 0.55, first=1.0, frac=1.0)
    pts = [(cx + R * math.cos(-math.pi / 2 + 2 * math.pi * i / n), cy + R * math.sin(-math.pi / 2 + 2 * math.pi * i / n))
           for i in range(n)]
    d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=rgba(MUTED, 0.35 * k0), width=3)
    ang = -math.pi / 2 + t * 1.2
    d.ellipse((cx + R * math.cos(ang) - 12, cy + R * math.sin(ang) - 12, cx + R * math.cos(ang) + 12,
               cy + R * math.sin(ang) + 12), fill=rgba(CYAN, k0))
    for i, ((px, py), t0) in enumerate(zip(pts, times)):
        k = prog(t, t0)
        w = font(28, True).getlength(s["steps"][i]) + 50
        rbox(d, (px - w / 2, py - 36, px + w / 2, py + 36), CARD2, k, 36, outline=CYAN, width=3)
        text(d, (px, py), s["steps"][i], 28, WHITE, k, bold=True, anchor="mm")
    times2 = schedule(len(s["side"]), a, first=a * 0.45, frac=0.85)
    for i, (b, t0) in enumerate(zip(s["side"], times2)):
        k = prog(t, t0)
        y = 300 + i * 130
        rbox(d, (1060 + 40 * (1 - k), y, 1640, y + 100), CARD, k, 20, outline=AZURE)
        text(d, (1100 + 40 * (1 - k), y + 50), b, 30, WHITE, k, anchor="lm")
    text(d, (1060, 860), "The model decides; your code limits what it may do.", 28, AMBER, prog(t, LEAD + a * 0.85), bold=True)


def sc_spectrum(img, d, s, t, a):
    heading(d, s, t)
    lv = s["levels"]
    times = schedule(len(lv), a, first=2.0, frac=0.7)
    base = 860
    for i, ((name, ex), t0) in enumerate(zip(lv, times)):
        k = prog(t, t0)
        x = 120 + i * 300
        h = (180 + i * 100) * k
        col = mix(AZURE, CYAN, i / 4)
        rbox(d, (x, base - h, x + 270, base), col, 0.85 * k, 16)
        text(d, (x + 135, base - h - 70), name, 27, WHITE, k, bold=True, anchor="mm")
        for j, ln in enumerate(wrap(ex, font(23), 250)):
            text(d, (x + 135, base - h + 40 + j * 30), ln, 23, (6, 16, 36), k, bold=True, anchor="mm")
    arrow(d, (120, 910), (1620, 910), MUTED, prog(t, 1.0), 4, k=prog(t, 1.0, 1.5))
    text(d, (120, 930), "less autonomy, more predictable", 24, MUTED, prog(t, 1.5))
    text(d, (1620, 930), "more autonomy, more risk & cost", 24, MUTED, prog(t, 1.5), anchor="ra")
    k = prog(t, LEAD + a * 0.8)
    rbox(d, (120, 205, 980, 255), (60, 40, 0), 0.8 * k, 12, outline=AMBER)
    text(d, (140, 230), "Compliance check stays deterministic code", 26, AMBER, k, bold=True, anchor="lm")


def sc_team(img, d, s, t, a):
    heading(d, s, t)
    cx, cy = 860, 600
    k0 = prog(t, 0.9)
    ag = s["agents"]
    times = schedule(len(ag), a, first=2.5, frac=0.85)
    pos = [(cx + 590 * math.cos(math.pi + math.pi * i / (len(ag) - 1)) * 1.0,
            cy + 300 * math.sin(math.pi + math.pi * i / (len(ag) - 1)) * -1 + 40) for i in range(len(ag))]
    pos = [(cx + 600 * math.cos(2 * math.pi * i / len(ag) - math.pi / 2), cy + 300 * math.sin(2 * math.pi * i / len(ag) - math.pi / 2) + 20)
           for i in range(len(ag))]
    for i, ((name, role), p, t0) in enumerate(zip(ag, pos, times)):
        k = prog(t, t0)
        if k > 0:
            arrow(d, (cx, cy), p, AZURE, 0.7 * k, 3, k=k, head=0)
            flow_dot(d, (cx, cy), p, t, 0.5, CYAN, k, 6, phase=i / 7)
    rbox(d, (cx - 160, cy - 70, cx + 160, cy + 70), AZURE, k0, 70, outline=CYAN, width=4)
    for j, ln in enumerate(s["hub"].split("\n")):
        text(d, (cx, cy - 20 + j * 40), ln, 32, WHITE, k0, bold=True, anchor="mm")
    for i, ((name, role), (px, py), t0) in enumerate(zip(ag, pos, times)):
        k = prog(t, t0)
        rbox(d, (px - 165, py - 55, px + 165, py + 55), CARD2, k, 20, outline=[CYAN, GREEN, AMBER, PURPLE][i % 4], width=3)
        text(d, (px, py - 16), name, 28, WHITE, k, bold=True, anchor="mm")
        text(d, (px, py + 22), role, 22, MUTED, k, anchor="mm")


GRAPH_NODES = {"START": (180, 560), "intent_agent": (450, 560), "rnd_agent": (780, 400), "finance_agent": (780, 720),
               "compliance_agent": (1080, 560), "report_agent": (1080, 860), "critic_agent": (750, 980),
               "human_approval": (420, 860), "END": (180, 980)}
GRAPH_EDGES = [("START", "intent_agent", 0), ("intent_agent", "rnd_agent", 1), ("intent_agent", "finance_agent", 1),
               ("rnd_agent", "compliance_agent", 0), ("finance_agent", "compliance_agent", 0),
               ("compliance_agent", "report_agent", 0), ("report_agent", "critic_agent", 0),
               ("critic_agent", "human_approval", 1), ("human_approval", "END", 0)]


def sc_graph(img, d, s, t, a):
    heading(d, s, t)
    order = list(GRAPH_NODES)
    times = schedule(len(order), a * 0.5, first=1.0, frac=1.0)
    appear = dict(zip(order, times))
    for (u, v, cond) in GRAPH_EDGES:
        k = prog(t, max(appear[u], appear[v]), 0.8)
        if k > 0:
            p1, p2 = GRAPH_NODES[u], GRAPH_NODES[v]
            arrow(d, p1, p2, PURPLE if cond else CYAN, k, 4, dashed=bool(cond), k=k)
            flow_dot(d, p1, p2, t, 0.45, CYAN, k * 0.9, 6, phase=hash(u + v) % 10 / 10)
    k = prog(t, appear["critic_agent"] + 0.6)
    if k > 0:
        d.arc((780, 820, 1060, 1020), 200, 340, fill=rgba(AMBER, k), width=4)
        text(d, (900, 790), "Command(goto=report_agent)", 20, AMBER, k, mono=True, anchor="mm")
    for n, (x, y) in GRAPH_NODES.items():
        k = prog(t, appear[n])
        w = 120 if n in ("START", "END") else font(26, mono=True).getlength(n) / 2 + 30
        col = GREEN if n in ("START", "END") else (AMBER if n == "human_approval" else AZURE)
        rbox(d, (x - w, y - 38, x + w, y + 38), CARD2, k, 38, outline=col, width=3)
        text(d, (x, y), n, 26, WHITE, k, mono=True, anchor="mm")
    text(d, (780, 280), "Send() fan-out: parallel", 22, PURPLE, prog(t, appear["rnd_agent"]), bold=True, anchor="mm")
    concepts = [("State", "typed dict + reducers"), ("Node", "an agent function"), ("Edge", "fixed next step"),
                ("Conditional edge", "route by code/LLM"), ("Send", "parallel fan-out"), ("Command", "update + goto"),
                ("Checkpointer", "persist every step"), ("interrupt()", "pause for a human")]
    ctimes = schedule(len(concepts), a, first=3.0, frac=0.9)
    for i, ((c1, c2), t0) in enumerate(zip(concepts, ctimes)):
        k = prog(t, t0)
        y = 215 + i * 86
        rbox(d, (1300, y, 1700, y + 76), CARD, k, 16, outline=CYAN if i % 2 == 0 else AZURE)
        text(d, (1325, y + 22), c1, 26, CYAN, k, bold=True, anchor="lm")
        text(d, (1325, y + 56), c2, 22, WHITE, k, anchor="lm")


def code_lines(s):
    src = (CODE / s["file"]).read_text().splitlines()
    i0 = next(i for i, l in enumerate(src) if l.startswith(s["start"]))
    i1 = len(src)
    if s["end"]:
        i1 = next(i for i, l in enumerate(src) if i > i0 and l.startswith(s["end"]))
        if "return graph.compile" in s["end"]:
            i1 += 1
    lines = src[i0:i1]
    while lines and not lines[-1].strip():
        lines.pop()
    return lines, i0 + 1


def sc_code(img, d, s, t, a):
    lines, first_no = s["_lines"]
    x0, y0, x1, y1 = 70, 110, 1620, 1010
    rbox(d, (x0 + 8, y0 + 10, x1 + 8, y1 + 10), (0, 0, 0), 0.35, 18)
    rbox(d, (x0, y0, x1, y1), (24, 26, 34), 1, 18, outline=(60, 70, 90))
    d.rounded_rectangle((x0, y0, x1, y0 + 56), radius=18, fill=(36, 40, 52))
    d.rectangle((x0, y0 + 40, x1, y0 + 56), fill=(36, 40, 52))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((x0 + 24 + i * 32, y0 + 18, x0 + 44 + i * 32, y0 + 38), fill=c)
    rbox(d, (x0 + 140, y0 + 8, x0 + 180 + font(22, mono=True).getlength(s["file"]), y0 + 56), (24, 26, 34), 1, 10)
    text(d, (x0 + 160, y0 + 32), s["file"], 22, CYAN, mono=True, anchor="lm")
    text(d, (x1 - 30, y0 + 30), "Python 3.12", 20, MUTED, anchor="rm")
    fs, lh = 23, 33
    visible = int((y1 - y0 - 90) / lh)
    type_end = LEAD + a * 0.62
    n_typed = len(lines) * ease((t - 0.6) / max(type_end - 0.6, 1)) if t > 0.6 else 0
    n_full = int(n_typed)
    scroll = max(0.0, n_typed - visible + 3) if len(lines) > visible else 0.0
    scroll = min(scroll, max(0, len(lines) - visible))
    ytop = y0 + 76
    fnt = font(fs, mono=True)
    in_doc = False
    for idx, ln in enumerate(lines):
        toks, in_doc = highlight(ln, in_doc)
        y = ytop + (idx - scroll) * lh
        if idx >= n_full + 1 or y < ytop - 2 or y > y1 - lh:
            continue
        if idx == n_full and t < type_end:
            frac = n_typed - n_full
            cut = int(len(ln) * frac)
        else:
            cut = len(ln)
        if idx == min(n_full, len(lines) - 1) and t < type_end + 0.5:
            d.rectangle((x0 + 2, y - 3, x1 - 2, y + lh - 6), fill=(40, 60, 100, 120))
        text(d, (x0 + 62, y), str(first_no + idx), fs, (90, 100, 120), mono=True, anchor="ra")
        x, used = x0 + 90, 0
        for tok, col in toks:
            if used >= cut:
                break
            part = tok[: cut - used]
            d.text((x, y), part, font=fnt, fill=col)
            x += fnt.getlength(part)
            used += len(tok)
        if idx == n_full and t < type_end and int(t * 3) % 2 == 0:
            d.rectangle((x + 2, y, x + 14, y + lh - 8), fill=CYAN)
    rbox(d, (1650, 140, 1890, 300), CARD, prog(t, 0.6), 16, outline=AZURE)
    text(d, (1770, 185), s["chapter"].split(":")[0], 22, MUTED, prog(t, 0.6), anchor="mm")
    title = s["chapter"].split(":")[-1].strip()
    for j, ln in enumerate(wrap(title, font(26, True), 220)):
        text(d, (1770, 225 + j * 34), ln, 26, CYAN, prog(t, 0.6), bold=True, anchor="mm")


def sc_mcp(img, d, s, t, a):
    heading(d, s, t)
    k1, k2, k3, k4 = (prog(t, LEAD + a * f) for f in (0.12, 0.22, 0.3, 0.62))
    rbox(d, (100, 260, 640, 840), CARD, k1, 24, outline=CYAN, width=3)
    text(d, (370, 300), "MCP HOST", 28, CYAN, k1, bold=True, anchor="mm")
    text(d, (370, 345), "Contoso LangGraph platform", 24, WHITE, k1, anchor="mm")
    servers = [("contoso-rnd", 320, ["search_research", "get_project"], "rnd://projects", "research_summary"),
               ("contoso-finance", 610, ["budget_vs_actual", "top_cost_drivers", "over_budget_projects"], "finance://policy", None)]
    for i, (name, y, tools, res, pr) in enumerate(servers):
        rbox(d, (150, y + 50, 590, y + 160), CARD2, k2, 18, outline=AZURE)
        text(d, (370, y + 105), f"MCP Client {i + 1}", 28, WHITE, k2, bold=True, anchor="mm")
        rbox(d, (1050, y - 30, 1640, y + 250), CARD, k3, 22, outline=GREEN, width=3)
        text(d, (1080, y - 5), f"MCP SERVER  {name}", 26, GREEN, k3, bold=True)
        rows = [("Tools", tools), ("Resources", [res]), ("Prompts", [pr or "\u2014"])]
        yy = y + 45
        for j, (lab, vals) in enumerate(rows):
            kk = prog(t, LEAD + a * (0.38 + 0.06 * j))
            text(d, (1080, yy), lab, 24, AMBER, kk, bold=True)
            for q, val in enumerate(vals):
                text(d, (1240, yy + 2 + q * 28), val, 21, WHITE, kk, mono=True)
            yy += max(1, len(vals)) * 28 + 22
        if k3 > 0:
            arrow(d, (590, y + 95), (1050, y + 95), CYAN, k3, 4, k=k3)
            arrow(d, (1050, y + 120), (590, y + 120), MUTED, k3 * 0.6, 3, k=k3, dashed=True)
            flow_dot(d, (590, y + 95), (1050, y + 95), t, 0.5, CYAN, k3, 7)
            text(d, (820, y + 65), "JSON-RPC \u2022 stdio / HTTP", 20, MUTED, k3, anchor="mm")
    text(d, (370, 805), "1 client per server", 22, MUTED, k2, anchor="mm")
    hosts = ["LangGraph", "Azure AI Foundry Agents", "GitHub Copilot / VS Code", "Microsoft Copilot Studio"]
    text(d, (100, 880), "Same servers, any MCP host:", 26, WHITE, k4, bold=True)
    x = 100
    for h_ in hosts:
        w = font(22, True).getlength(h_) + 40
        rbox(d, (x, 925, x + w, 975), AZURE, k4, 25)
        text(d, (x + w / 2, 950), h_, 22, WHITE, k4, bold=True, anchor="mm")
        x += w + 20


def sc_table(img, d, s, t, a):
    heading(d, s, t)
    cols, rows = s["cols"], s["rows"]
    widths = [430, 560, 560] if cols[0] == "" else [440, 560, 560]
    x0, y0, rh = 110, 250, 104
    k = prog(t, 0.8)
    x = x0
    for c, w in zip(cols, widths):
        rbox(d, (x, y0, x + w - 10, y0 + 80), AZURE, k, 14)
        text(d, (x + 25, y0 + 40), c, 30, WHITE, k, bold=True, anchor="lm")
        x += w
    times = schedule(len(rows), a, first=2.0, frac=0.85)
    for i, (row, t0) in enumerate(zip(rows, times)):
        kk = prog(t, t0)
        y = y0 + 95 + i * rh + 30 * (1 - kk)
        x = x0
        for j, (cell, w) in enumerate(zip(row, widths)):
            rbox(d, (x, y, x + w - 10, y + rh - 12), CARD2 if i % 2 else CARD, kk, 12)
            col = CYAN if j == 0 else (GREEN if j == len(row) - 1 and cols[0] == "" else WHITE)
            lines = wrap(cell, font(25, j == 0), w - 50)
            for q, ln in enumerate(lines[:2]):
                text(d, (x + 25, y + (rh - 12) / 2 + (q - (len(lines[:2]) - 1) / 2) * 32), ln, 25, col, kk,
                     bold=j == 0, anchor="lm")
            x += w


def sc_terminal(img, d, s, t, a):
    heading(d, s, t)
    out = (CODE / s["outfile"]).read_text().splitlines()
    x0, y0, x1, y1 = 100, 220, 1620, 1010
    rbox(d, (x0, y0, x1, y1), (8, 12, 20), 1, 16, outline=(60, 70, 90))
    d.rounded_rectangle((x0, y0, x1, y0 + 48), radius=16, fill=(30, 34, 44))
    d.rectangle((x0, y0 + 32, x1, y0 + 48), fill=(30, 34, 44))
    text(d, (x0 + 760, y0 + 24), "bash \u2014 contoso-ep04", 20, MUTED, anchor="mm")
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((x0 + 20 + i * 30, y0 + 15, x0 + 38 + i * 30, y0 + 33), fill=c)
    fs, lh = 21, 29
    prompt = "(.venv) contoso@ep04:~/ep04$ "
    cmd = s["cmd"]
    n = int(len(cmd) * ease((t - 0.8) / 1.2))
    y = y0 + 70
    text(d, (x0 + 24, y), prompt, fs, GREEN, mono=True, bold=True)
    text(d, (x0 + 24 + font(fs, True, True).getlength(prompt), y), cmd[:n], fs, WHITE, mono=True)
    wrapped = []
    for ln in out:
        while len(ln) > 108:
            wrapped.append(ln[:108])
            ln = "    " + ln[108:]
        wrapped.append(ln)
    shown = int(len(wrapped) * ease((t - 2.4) / max(a * 0.55, 1))) if t > 2.4 else 0
    visible = int((y1 - y - 40) / lh)
    start = max(0, shown - visible)
    for i, ln in enumerate(wrapped[start:shown]):
        col = WHITE
        if "PASSED" in ln or "passed" in ln or "Approved" in ln:
            col = GREEN
        elif "INTERRUPT" in ln or "Compliance" in ln:
            col = AMBER
        elif ln.strip() in ("TRACE", "REPORT") or ln.startswith("MCP tools"):
            col = CYAN
        elif "Evidence" in ln:
            col = (200, 220, 255)
        text(d, (x0 + 24, y + lh * (i + 1.3)), ln, fs, col, mono=True, bold=col in (CYAN, GREEN))


AZ_NODES = {
    "users": ("Users / Teams app", "", (170, 560), WHITE),
    "apim": ("API Management", "AI + MCP gateway", (470, 560), AZURE),
    "entra": ("Microsoft Entra ID", "OAuth 2.1, RBAC", (470, 290), CYAN),
    "aca": ("Container Apps", "LangGraph orchestrator", (820, 560), AZURE),
    "aoai": ("Azure OpenAI", "in Azure AI Foundry", (820, 290), PURPLE),
    "ckpt": ("PostgreSQL / Cosmos DB", "checkpoints & memory", (820, 840), GREEN),
    "mcp": ("MCP servers", "Container Apps", (1180, 560), GREEN),
    "search": ("Azure AI Search", "hybrid RAG (EP 3)", (1520, 330), CYAN),
    "sql": ("Azure SQL / Databricks", "finance + R&D data", (1520, 560), AZURE),
    "bus": ("Service Bus", "long-running jobs", (1180, 840), AMBER),
    "kv": ("Key Vault", "managed identity", (1180, 290), AMBER),
    "ai": ("App Insights", "OpenTelemetry traces", (1520, 820), PURPLE),
}
AZ_EDGES = [("users", "apim"), ("entra", "apim"), ("apim", "aca"), ("aca", "aoai"), ("aca", "ckpt"), ("aca", "mcp"),
            ("mcp", "search"), ("mcp", "sql"), ("aca", "bus"), ("kv", "mcp"), ("mcp", "ai")]


def sc_azure(img, d, s, t, a):
    heading(d, s, t)
    order = list(AZ_NODES)
    times = dict(zip(order, schedule(len(order), a, first=1.0, frac=0.85)))
    for u, v in AZ_EDGES:
        k = prog(t, max(times[u], times[v]), 0.8)
        if k > 0:
            arrow(d, AZ_NODES[u][2], AZ_NODES[v][2], AZURE, 0.8 * k, 4, k=k, head=0)
            flow_dot(d, AZ_NODES[u][2], AZ_NODES[v][2], t, 0.4, CYAN, k, 6, phase=(hash(u + v) % 7) / 7)
    for key, (name, sub, (x, y), col) in AZ_NODES.items():
        k = prog(t, times[key])
        w = 150
        rbox(d, (x - w, y - 62, x + w, y + 62), CARD2, k, 18, outline=col, width=3)
        d.rounded_rectangle((x - w + 16, y - 46, x - w + 64, y + 2), radius=10, fill=rgba(col, k))
        text(d, (x - w + 40, y - 22), name[:1], 26, (6, 16, 36), k, bold=True, anchor="mm")
        lines = wrap(name, font(23, True), 210)
        for j, ln in enumerate(lines[:2]):
            text(d, (x - w + 78, y - 34 + j * 28), ln, 23, WHITE, k, bold=True, anchor="lm")
        if sub:
            text(d, (x, y + 38), sub, 20, MUTED, k, anchor="mm")
    text(d, (100, 990), "Agents recommend; accountable humans approve regulated decisions.", 26, AMBER,
         prog(t, LEAD + a * 0.9), bold=True)


def draw_thumb(d, cx, cy, s_, col, a):
    d.rounded_rectangle((cx - 34 * s_, cy - 6 * s_, cx - 14 * s_, cy + 40 * s_), radius=4, fill=rgba(col, a))
    d.rounded_rectangle((cx - 8 * s_, cy - 10 * s_, cx + 38 * s_, cy + 40 * s_), radius=10, fill=rgba(col, a))
    d.polygon([(cx - 8 * s_, cy - 6 * s_), (cx + 4 * s_, cy - 44 * s_), (cx + 18 * s_, cy - 40 * s_), (cx + 14 * s_, cy - 6 * s_)],
              fill=rgba(col, a))


def draw_bell(d, cx, cy, s_, col, a, ang):
    dx = 10 * s_ * math.sin(ang)
    d.pieslice((cx - 34 * s_ + dx, cy - 40 * s_, cx + 34 * s_ + dx, cy + 30 * s_), 180, 360, fill=rgba(col, a))
    d.rectangle((cx - 34 * s_ + dx, cy - 6 * s_, cx + 34 * s_ + dx, cy + 22 * s_), fill=rgba(col, a))
    d.rounded_rectangle((cx - 44 * s_ + dx, cy + 18 * s_, cx + 44 * s_ + dx, cy + 30 * s_), radius=6, fill=rgba(col, a))
    d.ellipse((cx - 10 * s_ + dx * 1.4, cy + 30 * s_, cx + 10 * s_ + dx * 1.4, cy + 46 * s_), fill=rgba(col, a))


def sc_outro(img, d, s, t, a):
    cx, cy = W // 2, 330
    for i in range(3):
        rr = 210 + ((t * 60 + i * 70) % 210)
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=rgba(CYAN, max(0, 0.5 - (rr - 210) / 420)), width=3)
    k = prog(t, 0.2, 0.8)
    ph = BIG_PHOTO.resize((int(380 * (0.6 + 0.4 * k)),) * 2)
    img.paste(ph, (cx - ph.width // 2, cy - ph.height // 2), ph)
    text(d, (cx, 590), "Thanks for watching!", 64, WHITE, prog(t, 0.6), bold=True, anchor="mm")
    text(d, (cx, 655), f"Episode 4 \u2022 {EP_TITLE}", 30, CYAN, prog(t, 0.9), anchor="mm")
    t_like, t_sub, t_bell = LEAD + a * 0.18, LEAD + a * 0.28, LEAD + a * 0.42
    kl = prog(t, t_like)
    pop = 1 + 0.25 * math.sin(min(1, max(0, (t - t_like) / 0.5)) * math.pi)
    liked = t > t_like + 0.6
    rbox(d, (470, 730, 790, 840), (40, 50, 70) if not liked else AZURE, kl, 55)
    draw_thumb(d, 545, 790, 0.85 * pop, WHITE, kl)
    text(d, (600, 785), "LIKE", 40, WHITE, kl, bold=True, anchor="lm")
    ks = prog(t, t_sub)
    subbed = t > t_sub + 1.2
    rbox(d, (830, 730, 1240, 840), (90, 90, 100) if subbed else RED, ks, 55)
    text(d, (1035, 785), "SUBSCRIBED" if subbed else "SUBSCRIBE", 40, WHITE, ks, bold=True, anchor="mm")
    kb = prog(t, t_bell)
    rbox(d, (1280, 730, 1450, 840), (40, 50, 70), kb, 55)
    draw_bell(d, 1365, 780, 0.85, AMBER, kb, math.sin(max(0, t - t_bell) * 14) * math.exp(-max(0, t - t_bell) * 1.2))
    if t > t_sub + 0.3 and t < t_sub + 1.6:
        f = (t - t_sub - 0.3) / 1.3
        hx, hy = 1100 - 60 * (1 - f), 860 - 60 * (1 - f)
        d.polygon([(hx, hy), (hx + 14, hy + 44), (hx + 24, hy + 28), (hx + 42, hy + 40)], fill=WHITE)
    text(d, (cx, 900), "Comment which agent pattern you are building  \u2022  Share with your team", 30, MUTED,
         prog(t, LEAD + a * 0.6), anchor="mm")
    text(d, (cx, 960), SERIES, 26, CYAN, prog(t, LEAD + a * 0.7), bold=True, anchor="mm")


RENDERERS = {"title": sc_title, "bullets": sc_bullets, "cards": sc_cards, "usecase": sc_usecase, "loop": sc_loop,
             "spectrum": sc_spectrum, "team": sc_team, "graph": sc_graph, "code": sc_code, "mcp": sc_mcp,
             "table": sc_table, "terminal": sc_terminal, "azure": sc_azure, "outro": sc_outro}


def frame(s, t, row, total):
    img = BG.copy()
    d = ImageDraw.Draw(img, "RGBA")
    gfx.particles(d, row["start"] + t)
    RENDERERS[s["type"]](img, d, s, t, row["audio"])
    if s["type"] not in ("title", "outro"):
        chrome(img, d, s, t, row["start"], total)
    else:
        p = (row["start"] + t) / total
        d.rectangle((0, H - 8, int(W * p), H), fill=rgba(AZURE, 1))
    fade_in = min(1, t / 0.35)
    fade_out = min(1, (row["dur"] - t) / 0.35)
    f = max(0.0, min(fade_in, fade_out))
    if f < 1:
        img = Image.blend(Image.new("RGB", (W, H), (4, 10, 24)), img, f)
    return img


def render_scene(args):
    idx, row, total = args
    s = dict(SCENES[idx])
    if s["type"] == "code":
        s["_lines"] = code_lines(s)
    out = ROOT / "clips" / f"{idx:02d}_{s['id']}.mp4"
    nframes = int(round(row["dur"] * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-itsoffset", str(LEAD), "-i", str(ROOT / "audio" / f"{s['id']}.mp3"),
           "-map", "0:v", "-map", "1:a", "-af", f"apad,afade=t=out:st={row['dur'] - 0.4}:d=0.4",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-t", f"{nframes / FPS:.3f}", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(nframes):
        p.stdin.write(frame(s, f / FPS, row, total).tobytes())
    p.stdin.close()
    p.wait()
    return out.name


def main():
    rows, total = timeline()
    (ROOT / "clips").mkdir(exist_ok=True)
    only = sys.argv[1:]
    if only and only[0] == "--preview":
        for sid, tt in zip(only[1::2], only[2::2]):
            i = next(i for i, s in enumerate(SCENES) if s["id"] == sid)
            s = dict(SCENES[i])
            if s["type"] == "code":
                s["_lines"] = code_lines(s)
            frame(s, float(tt), rows[i], total).save(ROOT / "preview" / f"{sid}_{tt}.png")
        return
    jobs = [(i, rows[i], total) for i, s in enumerate(SCENES) if not only or s["id"] in only]
    with Pool(7) as pool:
        for name in pool.imap_unordered(render_scene, jobs):
            print("rendered", name, flush=True)
    json.dump({"rows": rows, "total": total}, open(ROOT / "timeline.json", "w"), indent=1)


if __name__ == "__main__":
    main()
