"""Verify every code line shown in the video exists in the real source files."""
from pathlib import Path

from scenes_ep2 import SCENES

ROOT = Path(__file__).resolve().parents[1]
src = set()
for folder in ("src", "scripts", "tests", "data"):
    for f in (ROOT / folder).rglob("*.py"):
        src |= {ln.strip() for ln in f.read_text().splitlines()}
bad = []
for i, s in enumerate(SCENES):
    if s["type"] == "code":
        for ln in s["code"].strip("\n").split("\n"):
            if ln.strip() and ln.strip() not in src:
                bad.append((i, ln))
print("missing lines:", bad or "none")
