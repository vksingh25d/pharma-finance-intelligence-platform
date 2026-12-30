"""YouTube thumbnail (1280x720) with the round presenter photo."""
from PIL import Image, ImageDraw

import engine as e

img = e.bg_frame(3.0).resize((1280, 720), Image.LANCZOS)
d = ImageDraw.Draw(img, "RGBA")
for i in range(5):
    r = 250 + i * 14
    d.ellipse((330 - r, 380 - r, 330 + r, 380 + r), outline=(0, 170, 255, 70 - i * 13), width=4)
e.draw_avatar(img, 330, 380, 215, 0.6, ring=12, glow=False)
e.pill(d, 640, 92, "EPISODE 2", e.F("ExtraBold", 34), e.AZURE, padx=24, pady=12)
d.text((636, 170), "CHUNKING", font=e.F("Black", 104), fill=e.WHITE)
d.text((636, 285), "+ EMBEDDINGS", font=e.F("Black", 76), fill=e.CYAN)
d.text((640, 390), "Azure AI Search Vector Index", font=e.F("Bold", 40), fill=e.WHITE)
e.grad_bar(img, 642, 450, 540, 9)
x = 640
for tag in ["Python", "RAG", "Azure OpenAI"]:
    x = e.pill(d, x, 488, tag, e.F("Bold", 28), e.PANEL2, e.WHITE, outline=e.LINE) + 14
d.text((640, 640), "ENTERPRISE GENAI & AGENTIC AI ON AZURE", font=e.F("Bold", 24), fill=e.GREY)
img.save("build/Episode02_thumbnail.png")
print("saved build/Episode02_thumbnail.png")
