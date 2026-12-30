#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
python build.py tts
python build.py video
python build.py stills 4,24
python youtube.py
python diagrams.py
python thumbnail.py
echo "ALL DONE $(date +%T)"
