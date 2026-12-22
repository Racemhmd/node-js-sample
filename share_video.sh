#!/bin/bash
# usage: ./share_video.sh <file.mp4> <repo_clone>   prints a public link YouTube can copy from.
# Uses ONE separate branch (temp-video-upload) that is overwritten each time, so the project does not grow.
set -e; F="$(realpath "$1")"; R="$2"; N="v$(date +%s).mp4"; T=$(mktemp -d); U=$(git -C "$R" remote get-url origin)
cd "$T"; git init -q; git checkout -q -b temp-video-upload; cp "$F" "$N"; git add "$N"; git -c user.name="$(git -C "$R" config user.name || echo claude)" -c user.email="$(git -C "$R" config user.email || echo noreply@anthropic.com)" commit -qm "Temporary file for a YouTube upload"
git push -q --force "$U" temp-video-upload; L="https://raw.githubusercontent.com/$(echo "$U" | sed -E 's#.*github.com/##; s#\.git$##')/temp-video-upload/$N"
curl -sIL "$L" | grep -iE "^HTTP/2|content-length"; echo "$L"
