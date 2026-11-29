#!/bin/bash
# Render keenam MP4 (butuh Node + Playwright + ffmpeg). Jalankan dari folder ini.
set -e
python3 audio.py
for v in R1 R3 N4; do
  node render.mjs video YYS29-$v.html r916 out/YYS29-$v-9x16.mp4 30 audio/$v.wav &
  node render.mjs video YYS29-$v.html r45  out/YYS29-$v-4x5.mp4  30 audio/$v.wav &
  wait
done
