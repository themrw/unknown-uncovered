#!/usr/bin/env bash
# One-time setup of the open-source animation toolkit in the cloud workspace (CPU only; apt is blocked here).
set -e
mkdir -p /home/claude/animtools && cd /home/claude/animtools
# 1) Skia (anti-aliased vector 2D, SVG, gradients, blur) + python-lottie, in a Python 3.11 venv
[ -d /home/claude/animenv ] || uv venv /home/claude/animenv --python 3.11 -q
VIRTUAL_ENV=/home/claude/animenv uv pip install -q skia-python pycairo numpy pillow "lottie[PNG]" cairosvg
# 2) Rhubarb Lip Sync (MIT): mouth shapes A-H/X from any voice wav (use -r phonetic for Hindi)
[ -x Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb ] || { curl -sL -o rhubarb.zip https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.14.0/Rhubarb-Lip-Sync-1.14.0-Linux.zip && unzip -q -o rhubarb.zip && chmod +x Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb; }
# 3) OpenMoji SVG icons (CC BY-SA 4.0, credit "OpenMoji" on screen)
[ -d openmoji ] || { curl -sL -o openmoji.zip https://github.com/hfg-gmuend/openmoji/releases/download/15.1.0/openmoji-svg-color.zip && mkdir -p openmoji && unzip -q -o openmoji.zip -d openmoji; }
# 4) Remotion + three.js (React video; real-time 3D toon scenes rendered by headless Chrome on CPU)
mkdir -p remotion && cp -r /home/claude/unknown-uncovered/tools/anim/remotion/* remotion/ && cd remotion && npm i --silent
echo "Render 3D demo: cd /home/claude/animtools/remotion && npx remotion render src/index.ts ToonRocket out/toon_rocket.mp4 --browser-executable=/usr/bin/google-chrome --gl=swangle --concurrency=2"
