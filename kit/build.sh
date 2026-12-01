#!/bin/bash
# Build one film of format standard v1, start to finish.
# usage:  cd <film folder holding script.json and scene.py> ; bash <kit>/build.sh [name]
#         REVOICE=1 bash <kit>/build.sh   -> speak the script again (after a script change)
# Result: out/<name>.mp4 (1080x1920, 60 fps, voice + effects, no music) and out/cs*.jpg to look at.
# Every number below is part of the locked format; change one only when the CEO says so.
set -e
KIT="$(cd "$(dirname "$0")" && pwd)"; export KIT
NAME=${1:-final}; mkdir -p out

# 1. voice: Kokoro am_echo at speed 1.2, then tempo-fit to 3.612 words/s; writes voice.wav + cues.json
if [ ! -f cues.json ] || [ -n "$REVOICE" ]; then python3 "$KIT/tts.py" script.json | tail -1; python3 "$KIT/fit.py"; fi

# 2. sound events from the picture itself (every label, stamp, counter, stream and camera move logs its own sound)
python3 scene.py events

# 3. picture: 60 fps, two halves in parallel (one file per half, joined without re-encoding)
N=$(python3 -c "import json;print(int(round(json.load(open('cues.json'))['duration']*30)))"); H=$((N/2))
rm -f out/p1.mp4 out/p2.mp4
(python3 scene.py part 0 $H out/p1.mp4 > out/p1.log 2>&1 & python3 scene.py part $H $N out/p2.mp4 > out/p2.log 2>&1 & wait)
[ -f out/p1.mp4 ] && [ -f out/p2.mp4 ] || { echo "render failed:"; tail -5 out/p1.log out/p2.log; exit 1; }
printf "file 'p1.mp4'\nfile 'p2.mp4'\n" > out/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -c copy out/video.tmp.mp4 && mv out/video.tmp.mp4 out/video.mp4

# 4. sound: effects only (no music bed), ducked 4 dB under the voice; then -15 LUFS target through a limiter
python3 "$KIT/sound.py" events.json voice.wav mix | tail -1
I=$(ffmpeg -hide_banner -nostats -i mix/premix.wav -af ebur128 -f null - 2>&1 | awk '/Summary/{s=1} s&&/I:/{print $2}')
G=$(python3 -c "print(round(-15.0-($I),2))")
ffmpeg -v error -y -i out/video.mp4 -i mix/premix.wav -map 0:v:0 -map 1:a:0 -c:v copy \
  -af "volume=${G}dB,alimiter=limit=0.7:level=false:attack=2:release=80" -c:a aac -b:a 192k -shortest out/$NAME.tmp.mp4
mv out/$NAME.tmp.mp4 out/$NAME.mp4

# 5. checks; then LOOK at out/cs*.jpg before sending anything
python3 "$KIT/qa.py" out/$NAME.mp4
