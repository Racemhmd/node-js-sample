#!/bin/bash
# usage: opening/add_opening.sh <episode.mp4> <result.mp4> [channel|star_ninja|nullshift]   puts the channel opening in front of a finished episode (adds 1.3 s)
# The last slash of the opening opens straight onto the episode, which starts under it. Nothing is cut from the episode.
set -e; D="$(cd "$(dirname "$0")"; pwd)"; IN="$1"; OUT="$2"; STYLE="${3:-channel}"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FPS=$(ffprobe -v error -select_streams v -show_entries stream=r_frame_rate -of csv=p=0 "$IN"); [ "$(ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0 "$IN")" = 1080,1920 ] || { echo "episode must be 1080x1920"; exit 1; }
F=$(python3 -c "from fractions import Fraction as f;print(float(f('$FPS')))"); read S MS <<<"$(python3 -c "n=round(1.3*$F);print(n/$F,round(n/$F*1000))")"
node "$D/render.cjs" "$F" "$T/f" "$STYLE"; python3 "$D/sound.py" "$T/o.wav"
ffmpeg -y -v error -i "$IN" -framerate "$FPS" -i "$T/f/%03d.png" -i "$T/o.wav" -filter_complex "[0:v]setpts=PTS-STARTPTS,tpad=start_duration=$S:start_mode=clone[b];[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[o];[b][o]overlay=eof_action=pass:format=yuv420,format=yuv420p[v];[0:a]aresample=48000,adelay=$MS:all=1[e];[e][2:a]amix=2:duration=first:normalize=0,alimiter=limit=0.84:level=0[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset medium -maxrate 12M -bufsize 24M -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart "$T/x.mp4"; mv "$T/x.mp4" "$OUT"
ffprobe -v error -show_entries format=duration,size -of compact "$OUT"
