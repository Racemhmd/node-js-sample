#!/bin/bash
# usage: ./new_video.sh <name>   -> videos/<name>, starting from the beaver example
set -e; K="$(cd "$(dirname "$0")"; pwd)"; V="$K/videos/$1"; mkdir -p "$V"/{audio,st,out,fonts}
cp "$K"/engine/{rig.js,base.js,host.mjs,caps.py,check.py,sheet.py,package.json} "$V"/; ln -sfn "$K/engine/node_modules" "$V/node_modules"; cp "$K"/fonts/* "$V/fonts/"; cp "$K"/audio/*.py "$V/audio/"; cp "$K/examples/beavers/mix.py" "$V/audio/mix.py"; cp "$K/examples/beavers/film.js" "$V/film.js"; echo "$V"
