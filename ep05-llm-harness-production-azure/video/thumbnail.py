"""YouTube thumbnail (1280x720) with the round presenter photo and the episode topic."""
import asyncio
import os
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent
HTML = """<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;width:1280px;height:720px;overflow:hidden;font-family:Inter,sans-serif;color:#fff;
background:radial-gradient(700px 500px at 80% 20%,#0f3a7a,transparent 60%),radial-gradient(600px 500px at 0% 100%,#06465e,transparent 60%),linear-gradient(150deg,#07102a,#0a1838)}
.grid{position:absolute;inset:0;background-image:linear-gradient(rgba(80,230,255,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(80,230,255,.07) 1px,transparent 1px);background-size:48px 48px}
.photo{position:absolute;right:58px;top:110px;width:400px;height:400px;border-radius:50%;padding:12px;background:conic-gradient(#50e6ff,#0078d4,#8661c5,#ffb900,#50e6ff);box-shadow:0 0 80px rgba(80,230,255,.6)}
.photo img{width:100%;height:100%;border-radius:50%;object-fit:cover;object-position:50% 25%;border:6px solid #07102a}
.ep{position:absolute;left:60px;top:52px;font:900 38px Montserrat;background:linear-gradient(90deg,#ffb900,#ff8c00);color:#1a1200;padding:10px 26px;border-radius:14px}
.series{position:absolute;left:60px;top:126px;font-size:24px;font-weight:700;letter-spacing:3px;color:#50e6ff;text-transform:uppercase}
h1{position:absolute;left:56px;top:168px;width:720px;margin:0;font:900 76px/1.02 Montserrat;text-shadow:0 6px 30px rgba(0,0,0,.5)}
h1 span{color:#50e6ff}
.tags{position:absolute;left:60px;bottom:58px;display:flex;gap:14px}
.tags b{font:800 30px Montserrat;padding:10px 20px;border-radius:12px;background:#ff3b5c}
.tags b.alt{background:#0078d4}.tags b.g{background:#12a37f}
</style></head><body><div class="grid"></div>
<div class="ep">EPISODE 5</div><div class="series">Enterprise GenAI &amp; Agentic AI on Azure</div>
<h1>LLM Harness &amp; <span>Production AI</span> on Azure</h1>
<div class="tags"><b>P95 / P99</b><b class="alt">SECURITY</b><b class="g">AZURE DEPLOY</b></div>
<div class="photo"><img src="assets/photo.png"></div></body></html>"""


async def main():
    (ROOT / "thumb.html").write_text(HTML)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME_PATH"))
        pg = await b.new_page(viewport={"width": 1280, "height": 720})
        await pg.goto((ROOT / "thumb.html").as_uri())
        await pg.evaluate("document.fonts.ready")
        (ROOT / "dist").mkdir(exist_ok=True)
        await pg.screenshot(path=str(ROOT / "dist" / "Ep05_thumbnail.png"))
        await b.close()
    (ROOT / "thumb.html").unlink()


asyncio.run(main())
