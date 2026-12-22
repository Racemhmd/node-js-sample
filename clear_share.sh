#!/bin/bash
# usage: ./clear_share.sh <repo_clone>   replaces the shared video by a one-line note
set -e; U=$(git -C "$1" remote get-url origin); cd "$(mktemp -d)"; git init -q; git checkout -q -b temp-video-upload; echo "Empty. Used for a few minutes when a video is sent to YouTube." > README.md; git add .; git -c user.name="$(git -C "$1" config user.name || echo claude)" -c user.email="$(git -C "$1" config user.email || echo noreply@anthropic.com)" commit -qm "Clear temporary file"; git push -q --force "$U" temp-video-upload; echo cleared
