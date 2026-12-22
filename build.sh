#!/bin/bash
# usage: ./build.sh <project_dir> <Output_Name.mp4>   render + sound + captions + checks (about 5 minutes)
set -e; cd "$1"; N=$(cat total.json); node host.mjs video 0-$N out/pic.mp4 | tail -1; python3 caps.py >/dev/null; (cd audio; python3 mix.py | tail -3)
ffmpeg -y -v error -i out/pic.mp4 -i audio/mix.wav -vf "ass=caps.ass:fontsdir=fonts" -map 0:v -map 1:a -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart "$2"
python3 check.py "$2"; ls -la "$2"; ffprobe -v error -select_streams v -show_entries stream=width,height,nb_frames -of csv=p=0 "$2"
