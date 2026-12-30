"""Generate per-scene narration (en-US-AndrewNeural) and SRT captions with edge-tts."""
import asyncio
import pathlib
import sys

import edge_tts

from scenes import SCENES

VOICE = "en-US-AndrewNeural"
OUT = pathlib.Path("audio")


async def _stream(say, mp3, sub):
    comm = edge_tts.Communicate(say, VOICE, rate="-2%")
    with open(mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                sub.feed(chunk)


async def synth(scene, attempts=8):
    mp3, srt = OUT / f"{scene['id']}.mp3", OUT / f"{scene['id']}.srt"
    if srt.exists() and mp3.exists():
        return
    for i in range(attempts):
        try:
            sub = edge_tts.SubMaker()
            await asyncio.wait_for(_stream(scene["say"], mp3, sub), timeout=90)
            srt.write_text(sub.get_srt())
            print("ok", scene["id"], flush=True)
            return
        except Exception as exc:  # the service closes connections intermittently
            print("retry", scene["id"], i, type(exc).__name__, flush=True)
            mp3.unlink(missing_ok=True)
            await asyncio.sleep(3 + 3 * i)
    sys.exit(f"failed {scene['id']}")


async def main():
    sem = asyncio.Semaphore(3)

    async def one(scene):
        async with sem:
            await synth(scene)

    await asyncio.gather(*(one(s) for s in SCENES))


asyncio.run(main())
