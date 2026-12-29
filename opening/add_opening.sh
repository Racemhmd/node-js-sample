#!/bin/bash
# usage: opening/add_opening.sh <episode.mp4> <result.mp4> [style] [seconds]
# Puts the channel opening (2.5 s) INSIDE a finished episode, after its first shocking scene. Styles: see THEMES in opening.js.
# seconds = where the first scene ends: the cut between the first and the second spoken line (about 3). 0 = at the very start.
# The last slash of the opening opens straight onto the next scene. Nothing is cut from the episode.
set -e; D="$(cd "$(dirname "$0")"; pwd)"; IN="$1"; OUT="$2"; STYLE="${3:-channel}"; AT="${4:?give the second where the first scene ends, or 0}"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FPS=$(ffprobe -v error -select_streams v -show_entries stream=r_frame_rate -of csv=p=0 "$IN"); [ "$(ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0 "$IN")" = 1080,1920 ] || { echo "episode must be 1080x1920"; exit 1; }
read F S A N <<<"$(python3 -c "from fractions import Fraction as f;x=float(f('$FPS'));n=round(2.5*x);a=round($AT*x);print(x,n/x,a/x,a)")"
node "$D/render.cjs" "$F" "$T/f" "$STYLE"; python3 "$D/sound.py" "$T/o.wav"
MS=$(python3 -c "print(round($S*1000))"); OV="scale=out_color_matrix=bt709:out_range=tv,format=yuva420p"
if [ "$N" = 0 ]; then G="[0:v]setpts=PTS-STARTPTS,tpad=start_duration=$S:start_mode=clone[b];[1:v]$OV[o];[b][o]overlay=eof_action=pass:format=yuv420,format=yuv420p[v];[0:a]aresample=48000,adelay=$MS:all=1[e];[e][2:a]amix=2:duration=first:normalize=0,alimiter=limit=0.84:level=0[a]"
else G="[0:v]split[x][y];[x]trim=end_frame=$N,setpts=PTS-STARTPTS,format=yuv420p[h];[y]trim=start_frame=$N,setpts=PTS-STARTPTS,tpad=start_duration=$S:start_mode=clone[b];[1:v]$OV[o];[b][o]overlay=eof_action=pass:format=yuv420,format=yuv420p[r];[h][r]concat=n=2:v=1[v];[0:a]aresample=48000,asplit[p][q];[p]atrim=end=$A,asetpts=PTS-STARTPTS,afade=t=out:st=$(python3 -c "print($A-.08)"):d=0.08[ph];[q]atrim=start=$A,asetpts=PTS-STARTPTS,afade=t=in:d=0.03,adelay=$MS:all=1[qd];[qd][2:a]amix=2:duration=first:normalize=0[m];[ph][m]concat=n=2:v=0:a=1,alimiter=limit=0.84:level=0[a]"; fi
ffmpeg -y -v error -i "$IN" -framerate "$FPS" -i "$T/f/%03d.png" -i "$T/o.wav" -filter_complex "$G" -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset medium -maxrate 12M -bufsize 24M -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart "$T/x.mp4"; mv "$T/x.mp4" "$OUT"
ffprobe -v error -show_entries format=duration,size -of compact "$OUT"
