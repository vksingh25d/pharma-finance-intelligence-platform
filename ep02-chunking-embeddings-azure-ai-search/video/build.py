"""Build Episode 2: TTS narration -> timeline -> parallel scene rendering -> final MP4 + chapters.

usage: python build.py tts | stills [i,j,..] | video
"""
import asyncio
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np

import engine
from engine import FPS, H, W
from scenes_ep2 import SCENES

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "build")
VOICE, RATE, SR = "en-US-AndrewNeural", "+5%", 24000
LEAD, GAP, TAIL = 0.6, 0.35, 0.9
os.makedirs(f"{OUT}/audio", exist_ok=True)
os.makedirs(f"{OUT}/scenes", exist_ok=True)
os.makedirs(f"{OUT}/stills", exist_ok=True)


def seg_path(i, j):
    import hashlib
    h = hashlib.md5(SCENES[i]["say"][j].encode()).hexdigest()[:8]
    return f"{OUT}/audio/s{i:02d}_{j:02d}_{h}.mp3"


async def _tts():
    import edge_tts
    sem = asyncio.Semaphore(2)

    async def one(text, path):
        if os.path.exists(path) and os.path.getsize(path) > 2000:
            return
        async with sem:
            for attempt in range(40):
                try:
                    await edge_tts.Communicate(text, VOICE, rate=RATE).save(path + ".part")
                    os.replace(path + ".part", path)
                    return
                except Exception as exc:  # network hiccups
                    print("retry", os.path.basename(path), str(exc)[:40], flush=True)
                    await asyncio.sleep(min(5 + 3 * attempt, 40))
            raise RuntimeError(path)
    await asyncio.gather(*(one(s["say"][j], seg_path(i, j)) for i, s in enumerate(SCENES) for j in range(len(s["say"]))))


def pcm(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768


def _clip(i, j):
    p = seg_path(i, j)
    if os.environ.get("NO_TTS") and (not os.path.exists(p) or os.path.getsize(p) < 2000):
        return np.zeros(int(len(SCENES[i]["say"][j].split()) / 2.6 * SR), dtype=np.float32)
    return pcm(seg_path(i, j))


def timeline():
    if not os.environ.get("NO_TTS"):
        asyncio.run(_tts())
    tl, start = [], 0.0
    for i, s in enumerate(SCENES):
        clips = [_clip(i, j) for j in range(len(s["say"]))]
        t, starts = s.get("lead", LEAD), []
        for c in clips:
            starts.append(t)
            t += len(c) / SR + s.get("pause", GAP)
        dur = t - s.get("pause", GAP) + s.get("tail", TAIL)
        frames = math.ceil(dur * FPS)
        tl.append({"start": start, "frames": frames, "seg_starts": starts, "clips": clips})
        start += frames / FPS
    return tl, start


def music(n):
    """Soft ambient pad (Am - F - C - G), generated so there are no licensing questions."""
    t = np.arange(n) / SR
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 261.63, 329.63], [196.0, 246.94, 293.66]]
    out = np.zeros(n, dtype=np.float32)
    seg = 8 * SR
    for k in range(0, n, seg):
        idx = slice(k, min(n, k + seg + SR))
        tt = t[idx] - t[k]
        env = np.clip(tt / 2.0, 0, 1) * np.clip((9.0 - tt) / 2.0, 0, 1)
        for f in chords[(k // seg) % 4]:
            out[idx] += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)) * env / 6
    return out


def audio(tl, total):
    n = int(math.ceil(total * SR)) + SR
    voice = np.zeros(n, dtype=np.float32)
    for sc in tl:
        for st, c in zip(sc["seg_starts"], sc["clips"]):
            o = int((sc["start"] + st) * SR)
            voice[o:o + len(c)] += c
    bed = music(n) * 0.05
    bed[: 3 * SR] *= np.linspace(2.0, 1.0, 3 * SR)
    mixf = np.clip(voice * 0.95 + bed, -1, 1)
    path = f"{OUT}/narration_mix.wav"
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mixf * 32767).astype(np.int16).tobytes())
    return path


def render_scene(args):
    i, sc, total = args
    scene = engine.make_scene(SCENES[i])
    scene.finalize(sc["seg_starts"], sc["frames"] / FPS)
    path = f"{OUT}/scenes/s{i:02d}.mp4"
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                             "-pix_fmt", "yuv420p", "-r", str(FPS), path], stdin=subprocess.PIPE)
    for f in range(sc["frames"]):
        t = f / FPS
        proc.stdin.write(scene.frame(t, sc["start"] + t, total).tobytes())
    proc.stdin.close()
    proc.wait()
    return i


def still(i, sc, total, at=None):
    scene = engine.make_scene(SCENES[i])
    dur = sc["frames"] / FPS
    scene.finalize(sc["seg_starts"], dur)
    t = dur - 0.05 if at is None else at
    path = f"{OUT}/stills/s{i:02d}.png"
    scene.frame(t, sc["start"] + t, total).save(path)
    return path


def fmt(sec):
    sec = int(sec)
    return f"{sec // 60:02d}:{sec % 60:02d}" if sec < 3600 else f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def chapters(tl):
    out, last = [], None
    for s, sc in zip(SCENES, tl):
        if s["chapter"] != last:
            out.append(f"{fmt(sc['start'])} {s['chapter']}")
            last = s["chapter"]
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "video"
    tl, total = timeline()
    print(f"{len(SCENES)} scenes, total {fmt(total)} ({total:.1f}s)")
    json.dump({"total": total, "scenes": [{"title": s.get("title") or s["type"], "chapter": s["chapter"], "start": round(t["start"], 2),
               "frames": t["frames"]} for s, t in zip(SCENES, tl)], "chapters": chapters(tl)},
              open(f"{OUT}/timeline.json", "w"), indent=1)
    if mode == "tts":
        print("\n".join(chapters(tl)))
        return
    if mode == "stills":
        idx = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(len(SCENES))
        with Pool(8) as pool:
            for p in pool.starmap(still, [(i, tl[i], total) for i in idx]):
                print(p)
        return
    order = sorted(range(len(SCENES)), key=lambda i: -tl[i]["frames"])
    with Pool(8) as pool:
        for i in pool.imap_unordered(render_scene, [(i, tl[i], total) for i in order]):
            print("rendered scene", i, flush=True)
    wav = audio(tl, total)
    with open(f"{OUT}/concat.txt", "w") as f:
        f.writelines(f"file 'scenes/s{i:02d}.mp4'\n" for i in range(len(SCENES)))
    final = f"{OUT}/Episode02_Document_Processing_Chunking_Embeddings_Azure_AI_Search.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/concat.txt", "-i", wav,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest",
                    "-movflags", "+faststart", final], check=True)
    print("final:", final)


if __name__ == "__main__":
    main()
