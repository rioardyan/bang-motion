#!/bin/bash
# Render MP4 versi 4:5 (butuh Node + Playwright + ffmpeg). Jalankan dari folder ini.
set -e
python3 audio.py
for v in R1 R3 N4; do
  node render.mjs video YYS29-$v.html r45 out/YYS29-$v-4x5.mp4 30 audio/$v.wav &
done
wait

# Versi ber-VO (R1): musik latar 34 dtk + VO, lalu render 4:5
# python3 audio.py r1vo
# ffmpeg -y -i vo/YYS29-R1-VO.mp3 -i audio/R1-bed.wav -filter_complex "[0:a]aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=11,apad=whole_dur=34[v];[1:a]volume=0.22[m];[v][m]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.89[o]" -map "[o]" -ac 2 -ar 48000 audio/R1-mix.wav
# node render.mjs video YYS29-R1.html r45 out/YYS29-R1-4x5.mp4 30 audio/R1-mix.wav

# Versi ber-VO (R3): 40,2 dtk
# python3 audio.py r3vo
# ffmpeg -y -i vo/YYS29-R3-VO.mp3 -i audio/R3-bed.wav -filter_complex "[0:a]aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=11,apad=whole_dur=40.2[v];[1:a]volume=0.22[m];[v][m]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.89[o]" -map "[o]" -ac 2 -ar 48000 audio/R3-mix.wav
# node render.mjs video YYS29-R3.html r45 out/YYS29-R3-4x5.mp4 30 audio/R3-mix.wav

# Versi ber-VO (N4): 41,4 dtk
# python3 audio.py n4vo
# ffmpeg -y -i vo/YYS29-N4-VO.mp3 -i audio/N4-bed.wav -filter_complex "[0:a]aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=11,apad=whole_dur=41.4[v];[1:a]volume=0.24[m];[v][m]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.89[o]" -map "[o]" -ac 2 -ar 48000 audio/N4-mix.wav
# node render.mjs video YYS29-N4.html r45 out/YYS29-N4-4x5.mp4 30 audio/N4-mix.wav
