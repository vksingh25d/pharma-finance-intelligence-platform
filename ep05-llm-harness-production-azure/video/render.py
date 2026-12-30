"""Episode renderer: scenes.py -> narration (edge-tts) + animated HTML frames (Playwright) -> MP4 + SRT + chapters.

python render.py            # full render
python render.py --only 3   # preview scene 3 frames only
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import edge_tts
from playwright.async_api import async_playwright
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

from scenes import META, SCENES

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
AUD, FRM, HTM = BUILD / "audio", BUILD / "frames", BUILD / "html"
VOICE, RATE = "en-US-AndrewNeural", "+4%"
FPS, ANIM_FRAMES, LEAD_IN = 30, 33, 0.35
CHROME = os.environ.get("CHROME_PATH")  # None uses the Playwright-managed browser
E = html.escape

CSS = (ROOT / "theme.css").read_text()
JS = r"""
let cur = [];
const KF = {
  up: [{opacity: 0, transform: 'translateY(46px)'}, {opacity: 1, transform: 'none'}],
  left: [{opacity: 0, transform: 'translateX(-70px)'}, {opacity: 1, transform: 'none'}],
  right: [{opacity: 0, transform: 'translateX(70px)'}, {opacity: 1, transform: 'none'}],
  zoom: [{opacity: 0, transform: 'scale(.82)'}, {opacity: 1, transform: 'none'}],
  pop: [{opacity: 0, transform: 'scale(.4)'}, {opacity: 1, transform: 'scale(1.08)', offset: .7}, {opacity: 1, transform: 'none'}],
  fade: [{opacity: 0}, {opacity: 1}],
  grow: [{opacity: 1, transform: 'scaleX(0)'}, {opacity: 1, transform: 'scaleX(1)'}],
  wipe: [{opacity: 1, clipPath: 'inset(0 100% 0 0)'}, {opacity: 1, clipPath: 'inset(0 0 0 0)'}],
};
function reveal(step) {
  cur.forEach(a => a.finish());
  cur = [];
  document.querySelectorAll('[data-until]').forEach(el => {
    if (+el.dataset.until < step) el.style.visibility = 'hidden';
  });
  document.querySelectorAll(`[data-step="${step}"]`).forEach((el, i) => {
    const a = el.animate(KF[el.dataset.anim || 'up'], {
      duration: 620, delay: Math.min(i, 7) * 70, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'both'});
    a.pause();
    cur.push(a);
  });
}
function seek(ms) { cur.forEach(a => a.currentTime = ms); }
function done() { cur.forEach(a => a.finish()); }
"""


def S(step, anim=None):
    return f' data-step="{step}"' + (f' data-anim="{anim}"' if anim else "")


def body(sc: dict) -> str:
    k = sc["kind"]
    t = f'<h1 class="title"{S(0, "left")}>{sc.get("title", "")}</h1>' if sc.get("title") else ""
    sub = f'<p class="subtitle"{S(0, "fade")}>{sc["subtitle"]}</p>' if sc.get("subtitle") else ""
    if k == "title":
        return f"""<div class="hero">
          <div class="hero-photo"{S(0, 'pop')}><img src="photo.png"></div>
          <div class="hero-text">
            <div class="kicker"{S(0, 'left')}>{META['series']}</div>
            <div class="ep-badge"{S(0, 'pop')}>EPISODE {META['episode']}</div>
            <h1 class="hero-title"{S(0, 'up')}>{sc['title']}</h1>
            <p class="hero-sub"{S(1, 'fade')}>{sc['subtitle']}</p>
            <div class="chips"{S(1, 'up')}>{''.join(f'<span>{c}</span>' for c in sc['chips'])}</div>
          </div></div>"""
    if k == "end":
        btns = "".join(f'<div class="cta {c}"{S(s, "pop")}><b>{icon}</b>{label}</div>' for s, c, icon, label in sc["ctas"])
        return f"""<div class="end"><div class="hero-photo big"{S(0, 'pop')}><img src="photo.png"></div>
          <h1 class="hero-title"{S(0, 'up')}>{sc['title']}</h1><p class="hero-sub"{S(0, 'fade')}>{sc['subtitle']}</p>
          <div class="ctas">{btns}</div></div>"""
    if k == "bullets":
        rows = "".join(f'<li{S(s, "left")}><span class="num">{i + 1}</span><div><b>{h}</b>'
                       f'{f"<small>{d}</small>" if d else ""}</div></li>' for i, (s, h, d) in enumerate(sc["items"]))
        side = f'<div class="side"{S(sc.get("side_step", 0), "zoom")}>{sc["side"]}</div>' if sc.get("side") else ""
        return f'{t}{sub}<div class="split"><ul class="bullets">{rows}</ul>{side}</div>'
    if k == "cards":
        cards = "".join(f'<div class="card c-{c}"{S(s, "zoom")}><span class="tag">{tag}</span><h3>{h}</h3><p>{d}</p></div>'
                        for s, tag, h, d, c in sc["items"])
        return f'{t}{sub}<div class="cards cols{sc.get("cols", 3)}">{cards}</div>'
    if k == "flow":
        parts = []
        for i, (s, label, small, c) in enumerate(sc["nodes"]):
            if i:
                parts.append(f'<div class="arrow"{S(s, "wipe")}></div>')
            parts.append(f'<div class="node c-{c}"{S(s, "pop")}><b>{label}</b><small>{small}</small></div>')
        note = "".join(f'<div class="note"{S(s, "up")}>{n}</div>' for s, n in sc.get("notes", []))
        return f'{t}{sub}<div class="flow {sc.get("layout", "")}">{"".join(parts)}</div><div class="notes">{note}</div>'
    if k == "arch":
        layers = "".join(
            f'<div class="layer"{S(s, "left")}><div class="lname c-{c}">{name}</div><div class="lnodes">'
            + "".join(f'<div class="anode c-{c}"><b>{n}</b><small>{d}</small></div>' for n, d in nodes)
            + "</div></div>" for s, name, c, nodes in sc["layers"])
        return f'{t}{sub}<div class="arch">{layers}</div>'
    if k == "code":
        lexer = get_lexer_by_name(sc.get("lang", "python"))
        hl = highlight(sc["code"].strip("\n"), lexer, HtmlFormatter(nowrap=True, style="github-dark"))
        lines, shown = hl.rstrip("\n").split("\n"), {}
        longest = max(len(x) for x in sc["code"].strip("\n").split("\n"))
        size = min(sc.get("size", 21), int(1095 / ((longest + 5) * 0.6)), int(735 / (len(lines) * 1.5)))
        for s, a, b in sc["ranges"]:
            for n in range(a, b + 1):
                shown.setdefault(n, s)
        code = "".join(f'<div class="ln"{S(shown.get(i + 1, 0), "wipe")}><i>{i + 1}</i>{l or " "}</div>'
                       for i, l in enumerate(lines))
        marks = "".join(f'<div class="mark" style="top:{(a - 1) * 1.5}em;height:{(b - a + 1) * 1.5}em"'
                        f'{S(s, "fade")} data-until="{s}"></div>' for s, a, b in sc["ranges"] if sc.get("marks", True))
        notes = "".join(f'<div class="cnote"{S(s, "right")}>{n}</div>' for s, n in sc.get("notes", []))
        return (f'{t}<div class="codewrap"><div class="code"><div class="file">{sc["file"]}</div>'
                f'<div class="lines" style="font-size:{size}px">{marks}{code}</div></div>'
                f'<div class="cnotes">{notes}</div></div>')
    if k == "terminal":
        out = "".join(f'<div class="tl {cls}"{S(s, "wipe")}>{E(line)}</div>' for s, line, cls in sc["lines"])
        notes = "".join(f'<div class="cnote"{S(s, "right")}>{n}</div>' for s, n in sc.get("notes", []))
        return (f'{t}<div class="codewrap"><div class="term"><div class="file">{sc.get("file", "bash")}</div>{out}</div>'
                f'<div class="cnotes">{notes}</div></div>')
    if k == "image":
        notes = "".join(f'<div class="cnote"{S(s, "right")}>{n}</div>' for s, n in sc.get("notes", []))
        return (f'{t}{sub}<div class="imgwrap"><img class="chart" src="{sc["src"]}"{S(0, "zoom")}>'
                f'<div class="cnotes">{notes}</div></div>')
    if k == "table":
        head = "".join(f"<th>{h}</th>" for h in sc["header"])
        rows = "".join(f'<tr class="{cls}"{S(s, "left")}>' + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"
                       for s, cells, cls in sc["rows"])
        notes = "".join(f'<div class="note"{S(s, "up")}>{n}</div>' for s, n in sc.get("notes", []))
        return f'{t}{sub}<table class="tbl"><tr{S(0, "fade")}>{head}</tr>{rows}</table><div class="notes">{notes}</div>'
    if k == "stats":
        items = "".join(f'<div class="stat c-{c}"{S(s, "pop")}><b>{v}</b><span>{l}</span></div>'
                        for s, v, l, c in sc["items"])
        notes = "".join(f'<div class="note"{S(s, "up")}>{n}</div>' for s, n in sc.get("notes", []))
        return f'{t}{sub}<div class="stats">{items}</div><div class="notes">{notes}</div>'
    if k == "quiz":
        qs = "".join(f'<li{S(s, "left")}><span class="num">Q{i + 1}</span><div>{q}</div></li>'
                     for i, (s, q) in enumerate(sc["items"]))
        return f'{t}{sub}<ul class="bullets quiz">{qs}</ul>'
    raise ValueError(k)


def wrap(sc: dict) -> str:
    b = body(sc)
    if sc["kind"] in ("title", "end"):
        return b
    m = re.match(r'(<h1 class="title".*?</h1>)?(<p class="subtitle".*?</p>)?(.*)', b, re.S)
    return f'{m[1] or ""}{m[2] or ""}<div class="content">{m[3]}</div>'


def page(sc: dict, idx: int) -> str:
    chrome = "" if sc["kind"] in ("title", "end") else f"""
      <header><div class="brand"><span class="logo">AI</span>{META['series']}</div>
      <div class="ep">EPISODE {META['episode']} &middot; {sc['chapter']}</div></header>
      <div class="avatar"><img src="photo.png"></div>
      <div class="progress"><div style="width:{(idx + 1) / len(SCENES) * 100:.1f}%"></div></div>"""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>
      <body class="k-{sc['kind']}"><div class="bg"><div class="glow g1"></div><div class="glow g2"></div><div class="gridbg"></div></div>
      {chrome}<main>{wrap(sc)}</main><script>{JS}</script></body></html>"""


async def tts_all() -> dict:
    AUD.mkdir(parents=True, exist_ok=True)
    sem, jobs = asyncio.Semaphore(2), []

    async def one(text: str, path: Path):
        async with sem:
            for attempt in range(8):
                try:
                    if not path.exists() or path.stat().st_size == 0:
                        await asyncio.wait_for(edge_tts.Communicate(text, VOICE, rate=RATE).save(str(path)), 90)
                    return
                except Exception:
                    path.unlink(missing_ok=True)
                    await asyncio.sleep(4 * (attempt + 1))
            raise RuntimeError(f"tts failed: {path}")

    paths = {}
    for i, sc in enumerate(SCENES):
        for j, text in enumerate(sc["steps"]):
            h = hashlib.sha1(f"{VOICE}{RATE}{text}".encode()).hexdigest()[:10]
            paths[(i, j)] = AUD / f"s{i:02d}_{j:02d}_{h}.mp3"
            jobs.append(one(text, paths[(i, j)]))
    await asyncio.gather(*jobs)
    return paths


def duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out)


async def frames_for(browser, i: int, sc: dict):
    pg = await browser.new_page(viewport={"width": 1920, "height": 1080})
    out = FRM / f"s{i:02d}"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    html_path = HTM / f"s{i:02d}.html"
    html_path.write_text(page(sc, i))
    await pg.goto(html_path.as_uri())
    await pg.evaluate("document.fonts.ready")
    await pg.wait_for_timeout(150)
    for j in range(len(sc["steps"])):
        await pg.evaluate(f"reveal({j})")
        for f in range(ANIM_FRAMES):
            await pg.evaluate(f"seek({f * 1000 / FPS})")
            await pg.screenshot(path=str(out / f"{j:02d}_{f:02d}.jpg"), type="jpeg", quality=92)
        await pg.evaluate("done()")
        await pg.screenshot(path=str(out / f"{j:02d}_hold.jpg"), type="jpeg", quality=92)
    await pg.close()


async def render_frames(indices):
    HTM.mkdir(parents=True, exist_ok=True)
    for asset in (ROOT / "assets").iterdir():
        shutil.copy(asset, HTM / asset.name)
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=CHROME)
        sem = asyncio.Semaphore(4)

        async def guarded(i):
            async with sem:
                await frames_for(browser, i, SCENES[i])
        await asyncio.gather(*(guarded(i) for i in indices))
        await browser.close()


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def assemble(audio: dict):
    vlist, alist, srt, chapters, t, n = [], [], [], [], 0.0, 1
    wav_dir = BUILD / "wav"
    wav_dir.mkdir(exist_ok=True)
    for i, sc in enumerate(SCENES):
        if not chapters or chapters[-1][1] != sc["chapter"]:
            chapters.append((t, sc["chapter"]))
        for j, text in enumerate(sc["steps"]):
            d = duration(audio[(i, j)])
            total = max(ANIM_FRAMES + 6, round((LEAD_IN + d + 0.55) * FPS))
            for f in range(ANIM_FRAMES):
                vlist += [f"file '{FRM / f's{i:02d}' / f'{j:02d}_{f:02d}.jpg'}'", f"duration {1 / FPS:.6f}"]
            vlist += [f"file '{FRM / f's{i:02d}' / f'{j:02d}_hold.jpg'}'", f"duration {(total - ANIM_FRAMES) / FPS:.6f}"]
            wav = wav_dir / f"{i:02d}_{j:02d}.wav"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(audio[(i, j)]), "-af",
                            f"adelay={int(LEAD_IN * 1000)}:all=1,apad", "-t", f"{total / FPS:.6f}",
                            "-ar", "48000", "-ac", "2", str(wav)], check=True)
            alist.append(f"file '{wav}'")
            sentences = [s for s in re.split(r"(?<=[.!?])\s+", text) if s]
            st = t + LEAD_IN
            for s in sentences:
                sd = d * len(s) / sum(len(x) for x in sentences)
                srt.append(f"{n}\n{srt_time(st)} --> {srt_time(st + sd)}\n{s}\n")
                st, n = st + sd, n + 1
            t += total / FPS
    vlist.append(vlist[-2])
    (BUILD / "video.txt").write_text("\n".join(vlist))
    (BUILD / "audio.txt").write_text("\n".join(alist))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(BUILD / "audio.txt"),
                    "-c", "pcm_s16le", str(BUILD / "audio.wav")], check=True)
    out = ROOT / "dist" / META["file"]
    out.parent.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(BUILD / "video.txt"),
                    "-i", str(BUILD / "audio.wav"), "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264",
                    "-preset", "medium", "-crf", "19", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-af", "loudnorm=I=-16:TP=-1.5",
                    "-movflags", "+faststart", "-shortest", str(out)], check=True)
    (out.with_suffix(".srt")).write_text("\n".join(srt))
    chap = [f"{int(c[0] // 60):02d}:{int(c[0] % 60):02d} {c[1]}" for c in chapters]
    (ROOT / "dist" / "chapters.txt").write_text("\n".join(chap) + "\n")
    print(f"video {out} {t / 60:.1f} min\n" + "\n".join(chap))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", type=int, nargs="*")
    ap.add_argument("--no-frames", action="store_true")
    a = ap.parse_args()
    if a.only is not None:
        asyncio.run(render_frames(a.only))
        return
    audio = asyncio.run(tts_all())
    if not a.no_frames:
        asyncio.run(render_frames(range(len(SCENES))))
    assemble(audio)


if __name__ == "__main__":
    main()
