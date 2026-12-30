"""Write YouTube metadata (title, description with chapters, tags) and zip an episode's deliverables."""

from __future__ import annotations

import argparse
import importlib
import json
import shutil
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def youtube_markdown(meta: dict, chapters: list[tuple[float, str]]) -> str:
    stamps = "\n".join(f"{int(t // 60)}:{int(t % 60):02d} {name}" for t, name in chapters)
    return (f"# YouTube upload kit\n\n## Title\n{meta['title']}\n\n## Description\n{meta['description']}\n\n"
            f"Chapters\n{stamps}\n\n{meta['links']}\n\n{' '.join(meta['hashtags'])}\n\n"
            f"## Tags\n{', '.join(meta['tags'])}\n\n## Pinned comment\n{meta['pinned_comment']}\n\n"
            f"## Community post / promotion\n{meta['promo']}\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("episode")
    parser.add_argument("--out", type=Path, default=Path("build"))
    args = parser.parse_args()
    out = args.out / args.episode
    mod = importlib.import_module(f"video.{args.episode}.script")
    timeline = json.loads((out / "timeline.json").read_text())
    (out / "youtube.md").write_text(youtube_markdown(mod.YOUTUBE, timeline["chapters"]))

    zip_path = out.parent / f"{args.episode}_deliverables.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in [f"{args.episode}.mp4", f"{args.episode}.srt", f"{args.episode}_thumbnail.png", "youtube.md",
                     "chapters.txt"]:
            z.write(out / name, f"{args.episode}/{name}")
        for f in sorted((out / "diagrams").iterdir()):
            z.write(f, f"{args.episode}/diagrams/{f.name}")
        for f in sorted(REPO.rglob("*")):
            rel = f.relative_to(REPO)
            if f.is_file() and not any(p in rel.parts for p in ("__pycache__", ".git", ".pytest_cache", "build")):
                z.write(f, f"{args.episode}/source/{rel}")
    print(f"wrote {out / 'youtube.md'} and {zip_path} ({zip_path.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
