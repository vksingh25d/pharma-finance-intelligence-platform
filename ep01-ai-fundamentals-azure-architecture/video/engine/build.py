"""Render an episode: male neural TTS narration -> animated HTML frames -> MP4 + SRT + chapters + diagrams."""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import importlib
import json
import math
import random
import os
import re
import subprocess
import wave
from dataclasses import dataclass, field
from pathlib import Path

import edge_tts
import numpy as np
from playwright.async_api import async_playwright

ENGINE = Path(__file__).resolve().parent
ASSETS = ENGINE.parent / "assets"
FPS, SR = 30, 24000
VOICE, RATE = "en-US-AndrewNeural", "+2%"
GAP, LEAD, WORKERS = 0.5, 0.7, 4
CHROME = os.getenv("CHROME_PATH")
LAUNCH = {"executable_path": CHROME, "args": ["--no-sandbox"]} if CHROME else {}


@dataclass
class Scene:
    id: str
    chip: str
    body: str
    says: list[str]
    chapter: str | None = None
    holds: dict[int, float] = field(default_factory=dict)
    avatar: bool = True


JS = """
const S = new WeakMap();
const isBg = a => { const el = a.effect && a.effect.target; return !!(el && (el.closest('#bg') || el.closest('#avatar'))); };
const key = a => (a.animationName || 'anim') + '|' + (a.effect && a.effect.pseudoElement || '');
const startOf = a => { const el = a.effect && a.effect.target; const m = el && S.get(el); return m ? m[key(a)] : undefined; };
window.reveal = (k, t) => {
  document.querySelectorAll(`[data-step="${k}"]`).forEach(e => e.classList.add('in'));
  document.querySelectorAll(`[data-gone="${k}"]`).forEach(e => e.classList.add('gone'));
  document.querySelectorAll(`[data-dim="${k}"]`).forEach(e => e.classList.add('dim'));
  document.body.offsetHeight;
  let end = 0;
  for (const a of document.getAnimations()) {
    a.pause();
    if (startOf(a) !== undefined) continue;
    const el = a.effect.target;
    if (!S.has(el)) S.set(el, {});
    S.get(el)[key(a)] = isBg(a) ? 0 : t;
    if (!isBg(a)) { const ct = a.effect.getComputedTiming(); if (isFinite(ct.endTime)) end = Math.max(end, ct.endTime); }
  }
  return end;
};
window.seek = (t, p) => {
  for (const a of document.getAnimations()) { const s = startOf(a); if (s !== undefined) { a.pause(); a.currentTime = Math.max(0, t - s); } }
  document.getElementById('progress').style.width = (p * 100).toFixed(3) + '%';
};
"""


def page_html(meta: dict, chip: str, body: str, wipe: bool = True, avatar: bool = True) -> str:
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="{(ENGINE / 'theme.css').as_uri()}"></head><body>
<div id="bg"><div class="grid"></div><div class="blob b1"></div><div class="blob b2"></div></div>
<div id="topbar"><div class="brand"><div class="logo">AI</div><div>{meta['series']}<small>{meta['episode']}</small></div></div>
<div class="chip">{chip}</div></div>
<div id="stage">{body}</div>
<div id="footer">{meta['footer']}</div>
<div id="avatar" style="{'' if avatar else 'display:none'}"><div class="ring"></div><img src="{(ASSETS / 'avatar_round.png').as_uri()}"></div>
<div id="progress" style="width:0"></div>{'<div class="wipe"></div>' if wipe else ''}
<script>{JS}</script></body></html>"""


def _hash(text: str) -> str:
    return hashlib.sha1(f"{VOICE}|{RATE}|{text}".encode()).hexdigest()[:16]


async def synth(text: str, out_dir: Path, sem: asyncio.Semaphore) -> Path:
    wav = out_dir / f"{_hash(text)}.wav"
    if wav.exists():
        return wav
    mp3 = wav.with_suffix(".mp3")
    async with sem:
        for attempt in range(10):
            try:
                await edge_tts.Communicate(text, VOICE, rate=RATE).save(str(mp3))
                if mp3.stat().st_size > 0:
                    break
            except Exception:  # the TTS service closes connections when rate limited; back off and retry
                if attempt == 9:
                    raise
            await asyncio.sleep(4 + attempt * 4 + random.random() * 3)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-ac", "1", "-ar", str(SR), str(wav)],
                   check=True)
    return wav


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768


def ambient_pad(n: int) -> np.ndarray:
    t = np.arange(n) / SR
    chords = [[130.81, 196.00, 246.94, 329.63], [110.00, 164.81, 261.63, 329.63],
              [87.31, 174.61, 220.00, 329.63], [98.00, 146.83, 246.94, 293.66]]
    out = np.zeros(n, dtype=np.float32)
    seg = 8.0
    for i, chord in enumerate(chords * int(math.ceil(n / SR / seg / 4) + 1)):
        start, end = i * seg, (i + 1) * seg + 2
        mask = (t >= start) & (t < end)
        if not mask.any():
            break
        tt = t[mask] - start
        env = np.clip(tt / 2.0, 0, 1) * np.clip((end - start - tt) / 2.0, 0, 1)
        for f in chord:
            out[mask] += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)) * env / len(chord)
    return out * (0.6 + 0.4 * np.sin(2 * np.pi * t / 23.0) ** 2)


def srt_time(s: float) -> str:
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def chunks(text: str, limit: int = 84) -> list[str]:
    out = []
    for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
        words, cur = sentence.split(), ""
        for w in words:
            if len(cur) + len(w) + 1 > limit and cur:
                out.append(cur)
                cur = w
            else:
                cur = f"{cur} {w}".strip()
        if cur:
            out.append(cur)
    return out


def two_lines(text: str, width: int = 44) -> str:
    if len(text) <= width:
        return text
    mid = len(text) // 2
    cut = min((i for i, c in enumerate(text) if c == " "), key=lambda i: abs(i - mid))
    return text[:cut] + "\n" + text[cut + 1:]


async def render_scenes(scenes, timeline, meta, work: Path, total_frames: int) -> list[tuple[str, int]]:
    frames_dir = work / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    results: dict[int, list[tuple[str, int]]] = {}
    queue = list(range(len(scenes)))

    async def worker(browser):
        page = await browser.new_page(viewport={"width": 1920, "height": 1080})
        while queue:
            si = queue.pop(0)
            sc = scenes[si]
            html_path = work / f"scene_{si:03d}.html"
            html_path.write_text(page_html(meta, sc.chip, sc.body, wipe=si > 0, avatar=sc.avatar))
            await page.goto(html_path.as_uri())
            await page.evaluate("document.fonts.ready")
            await page.wait_for_timeout(150)
            entries = []
            for k, step in enumerate(timeline[si]):
                start_ms = step["frame"] * 1000 / FPS
                end_ms = await page.evaluate(f"reveal({k}, {start_ms})")
                n_anim = max(1, min(step["frames"], math.ceil(end_ms / 1000 * FPS) + 1))
                for f in range(n_anim):
                    t = start_ms + f * 1000 / FPS
                    await page.evaluate(f"seek({t}, {(step['frame'] + f) / total_frames})")
                    path = frames_dir / f"{si:03d}_{k:02d}_{f:04d}.jpg"
                    await page.screenshot(path=str(path), type="jpeg", quality=90)
                    entries.append((str(path), 1))
                entries[-1] = (entries[-1][0], step["frames"] - n_anim + 1)
            results[si] = entries
            print(f"  rendered scene {si + 1}/{len(scenes)} {sc.id}", flush=True)
        await page.close()

    async with async_playwright() as p:
        browser = await p.chromium.launch(**LAUNCH)
        await asyncio.gather(*(worker(browser) for _ in range(WORKERS)))
        await browser.close()
    return [e for si in range(len(scenes)) for e in results[si]]


async def screenshot_html(html: str, out: Path, width: int, height: int, scale: float = 1.0) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".html")
    tmp.write_text(html)
    async with async_playwright() as p:
        browser = await p.chromium.launch(**LAUNCH)
        page = await browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=scale)
        await page.goto(tmp.as_uri())
        await page.evaluate("document.fonts.ready")
        await page.wait_for_timeout(300)
        await page.screenshot(path=str(out))
        await browser.close()
    tmp.unlink()


STATIC_CSS = ("<style>[data-step]{opacity:1!important;animation:none!important}html,body{width:auto;height:auto}"
              ".dg svg path.e{stroke-dashoffset:0!important}body{padding:70px 40px 40px}</style>")


async def export_diagrams(diagrams, out_dir: Path) -> None:
    from video.engine import diagram as dgm
    out_dir.mkdir(parents=True, exist_ok=True)
    for d in diagrams:
        is_seq = isinstance(d, dgm.Sequence)
        body = dgm.seq_html(d) if is_seq else dgm.to_html(d)
        xml = dgm.seq_drawio(d) if is_seq else dgm.to_drawio(d)
        (out_dir / f"{d.name}.drawio").write_text(xml)
        w = d.w + 80
        h = (110 + d.gap * (len(d.messages) + 1) if is_seq else d.h) + 130
        html = (f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" '
                f'href="{(ENGINE / "theme.css").as_uri()}">{STATIC_CSS}</head><body style="background:#081229">'
                f'<div style="position:absolute;left:40px;top:18px;font-size:28px;font-weight:800">{d.title}</div>'
                f'{body}</body></html>')
        await screenshot_html(html, out_dir / f"{d.name}.png", w, h, scale=1.5)
        print(f"  diagram {d.name}: .png + .drawio")


async def main_async(episode: str, out: Path, skip_video: bool, only: str = "") -> None:
    mod = importlib.import_module(f"video.{episode}.script")
    scenes, meta = mod.SCENES, mod.META
    if only:
        scenes = [s for s in scenes if s.id in only.split(",")]
    work = out / "work"
    (work / "tts").mkdir(parents=True, exist_ok=True)

    print("diagrams ...")
    await export_diagrams(mod.DIAGRAMS, out / "diagrams")
    print("thumbnail ...")
    await screenshot_html(mod.THUMBNAIL, out / f"{episode}_thumbnail.png", 1280, 720)
    if skip_video:
        return

    print("narration (TTS) ...")
    sem = asyncio.Semaphore(int(os.getenv("TTS_CONCURRENCY", "2")))
    texts = sorted({s for sc in scenes for s in sc.says if s})
    wavs = dict(zip(texts, await asyncio.gather(*(synth(t, work / "tts", sem) for t in texts))))
    audio = {t: read_wav(p) for t, p in wavs.items()}

    timeline, frame = [], 0
    for sc in scenes:
        steps = []
        for k, say in enumerate(sc.says):
            lead = LEAD if k == 0 else 0.0
            dur = (len(audio[say]) / SR + GAP if say else 0.0) + lead + sc.holds.get(k, 0.0)
            n = max(int(round(max(dur, 1.2) * FPS)), 1)
            steps.append({"frame": frame, "frames": n, "lead": lead, "say": say})
            frame += n
        timeline.append(steps)
    total = frame
    print(f"duration {total / FPS / 60:.1f} min, {sum(len(s) for s in timeline)} steps")

    track = np.zeros(int(total / FPS * SR) + SR, dtype=np.float32)
    srt, chapters, idx = [], [], 1
    for sc, steps in zip(scenes, timeline):
        if sc.chapter:
            chapters.append((steps[0]["frame"] / FPS, sc.chapter))
        for st in steps:
            if not st["say"]:
                continue
            start = st["frame"] / FPS + st["lead"]
            clip = audio[st["say"]]
            a = int(start * SR)
            track[a:a + len(clip)] += clip
            parts, dur = chunks(st["say"]), len(clip) / SR
            total_chars, t0 = sum(len(p) for p in parts), start
            for part in parts:
                t1 = t0 + dur * len(part) / total_chars
                srt.append(f"{idx}\n{srt_time(t0)} --> {srt_time(t1)}\n{two_lines(part)}\n")
                idx, t0 = idx + 1, t1
    pad = ambient_pad(len(track))
    env = np.full(len(track), 0.035, dtype=np.float32)
    intro_end = int(timeline[0][-1]["frame"] / FPS * SR)
    outro_start = int(timeline[-1][0]["frame"] / FPS * SR)
    env[:intro_end] = 0.09
    env[outro_start:] = 0.09
    env = np.convolve(env, np.ones(SR) / SR, mode="same")
    mix = np.clip(track * 0.95 + pad * env, -1, 1)
    audio_path = work / "narration_mix.wav"
    with wave.open(str(audio_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())

    print("rendering frames ...")
    entries = await render_scenes(scenes, timeline, meta, work, total)
    concat = work / "frames.txt"
    lines = []
    for path, n in entries:
        lines += [f"file '{path}'", f"duration {n / FPS:.6f}"]
    lines.append(f"file '{entries[-1][0]}'")
    concat.write_text("\n".join(lines) + "\n")

    mp4 = out / f"{episode}.mp4"
    print("encoding ...")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat),
                    "-i", str(audio_path), "-vsync", "cfr", "-r", str(FPS), "-c:v", "libx264", "-preset", "medium",
                    "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
                    "-movflags", "+faststart", str(mp4)], check=True)
    (out / f"{episode}.srt").write_text("\n".join(srt))
    (out / "chapters.txt").write_text("\n".join(f"{int(t // 60)}:{int(t % 60):02d} {name}" for t, name in chapters))
    (out / "timeline.json").write_text(json.dumps({"total_seconds": total / FPS, "chapters": chapters}, indent=2))
    print(f"done -> {mp4}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("episode", help="package under video/, e.g. ep01")
    parser.add_argument("--out", type=Path, default=Path("build"))
    parser.add_argument("--assets-only", action="store_true", help="only diagrams and thumbnail")
    parser.add_argument("--only", default="", help="comma-separated scene ids, for quick previews")
    args = parser.parse_args()
    out = args.out / (f"{args.episode}_preview" if args.only else args.episode)
    asyncio.run(main_async(args.episode, out, args.assets_only, args.only))


if __name__ == "__main__":
    main()
