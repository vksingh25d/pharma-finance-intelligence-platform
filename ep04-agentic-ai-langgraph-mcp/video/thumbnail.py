"""YouTube thumbnail 1280x720 with the round presenter photo and episode topic."""
import math
import os
import pathlib

from PIL import Image, ImageDraw, ImageFilter

import gfx
from gfx import AZURE, CYAN, MUTED, PURPLE, WHITE, AMBER, font

TW, TH = 1280, 720
img = gfx.make_background().resize((TW, TH))
d = ImageDraw.Draw(img, "RGBA")
for i in range(40):
    x, y = (i * 137) % TW, (i * 71) % TH
    d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(80, 230, 255, 90))
nodes = [(80, 600), (230, 660), (380, 610), (530, 670), (680, 620)]
for a, b in zip(nodes, nodes[1:]):
    d.line([a, b], fill=(80, 230, 255, 140), width=3)
for x, y in nodes:
    d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=AZURE, outline=CYAN, width=3)

cx, cy, r = 975, 360, 230
glow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse((cx - r - 40, cy - r - 40, cx + r + 40, cy + r + 40), fill=(0, 120, 212, 160))
glow = glow.filter(ImageFilter.GaussianBlur(40))
img.paste(glow, (0, 0), glow)
d = ImageDraw.Draw(img, "RGBA")
for i, col in enumerate([CYAN, AZURE, PURPLE]):
    rr = r + 22 + i * 14
    d.arc((cx - rr, cy - rr, cx + rr, cy + rr), 200 + i * 60, 320 + i * 60, fill=col, width=7)
photo = gfx.circle_photo(os.environ.get("EP_PHOTO", str(pathlib.Path(__file__).parent / "assets" / "avatar_round.png")), 2 * r - 24, ring=12)
img.paste(photo, (cx - photo.width // 2, cy - photo.height // 2), photo)

d.rounded_rectangle((60, 50, 330, 112), radius=31, fill=AZURE)
d.text((195, 81), "EPISODE 4", font=font(36, True), fill=WHITE, anchor="mm")
d.text((60, 140), "AGENTIC AI", font=font(104, True), fill=WHITE, stroke_width=3, stroke_fill=(6, 16, 36))
d.text((60, 265), "LangGraph + MCP", font=font(74, True), fill=CYAN, stroke_width=3, stroke_fill=(6, 16, 36))
d.rounded_rectangle((60, 375, 690, 445), radius=14, fill=(255, 185, 0, 235))
d.text((375, 410), "MULTI-AGENT ON AZURE", font=font(42, True), fill=(6, 16, 36), anchor="mm")
d.text((60, 480), "Enterprise GenAI & Agentic AI on Azure", font=font(30, True), fill=MUTED)
d.text((60, 520), "Python \u2022 Code \u2022 Architecture", font=font(28), fill=WHITE)
img.save("thumbnail_ep04.png")
print("saved", img.size)
